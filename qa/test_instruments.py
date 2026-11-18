from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase,SimpleTestCase
from django.urls import reverse
from .models import Site,Machine,Instrument,CalibrationVersion,GoldenTemplate,BaselineVersion,SectionEntry,AuditEvent
from .instrument_forms import InstrumentForm
from .instrument_services import calibration_status,calibration_snapshot,save_instrument
from .services import start_session

class CalibrationDateTests(SimpleTestCase):
    def test_calendar_month_boundaries_and_due_day(self):
        due=date(2027,3,31)
        for on,level in [(date(2027,2,27),'normal'),(date(2027,2,28),'yellow'),(due,'yellow'),(date(2027,4,1),'red')]:
            self.assertEqual(calibration_status(due,on)['level'],level)
        self.assertEqual(calibration_status(date(2028,3,31),date(2028,2,29))['level'],'yellow')
        self.assertEqual(calibration_status(date(2027,1,31),date(2026,12,30))['level'],'normal')
        self.assertEqual(calibration_status(date(2027,1,31),date(2026,12,31))['level'],'yellow')
        self.assertEqual(calibration_status(None,date(2026,11,17))['level'],'unknown')

class InstrumentTests(TestCase):
    def setUp(self):
        U=get_user_model()
        self.user=U.objects.create_user('physicist',password='InstrumentTest!598')
        self.other=U.objects.create_user('other',password='InstrumentTest!598')
        self.admin=U.objects.create_superuser('administrator',password='InstrumentTest!598')
        self.site=Site.objects.create(name='Assigned calibration site');self.site.members.add(self.user)
        self.foreign=Site.objects.create(name='Hidden calibration site');self.foreign.members.add(self.other)
        self.machine=Machine.objects.create(site=self.site,name='Test linac',serial='101');self.machine.users.add(self.user)
        self.client.force_login(self.user)
        self.chamber=self.create('chamber','Assigned chamber')
        self.meter=self.create('electrometer','Assigned electrometer')
        self.hidden=self.create('chamber','Hidden chamber',self.foreign,self.other)
        config={'sections':[{'key':'output','name':'Output','implemented':True},{'key':'energy','name':'Energy','implemented':False}],
            'energies':[{'id':'6x','name':'6X','active':True,'raw':'1','tg51':'1','depth':'10 cm'}],
            'output':{'temperature':'20','pressure':'760','tolerance':'0.02'},'calculation_version':'monthly-output-v1'}
        for frequency in ['monthly','annual']:
            t=GoldenTemplate.objects.create(name=frequency,frequency=frequency,config=config)
            BaselineVersion.objects.create(machine=self.machine,template=t,version=1,config=config,reason='Test',created_by=self.user)

    def payload(self,kind='chamber',name='New instrument'):
        d={'kind':kind,'name':name,'serial':'SERIAL','date':'2026-01-01','due_date':'2026-11-30','reason':'Calibration certificate'}
        if kind=='chamber':d.update(chamber_factor='5.234',chamber_radius='0.3')
        else:
            for key,factor in [('charge_1','1.001'),('charge_2','1.002'),('current_1','1.003'),('current_2','1.004')]:
                d.update({key+'_label':key.replace('_',' ').title(),key+'_factor':factor,key+'_unit':'dimensionless'})
        return d

    def create(self,kind,name,site=None,user=None):
        form=InstrumentForm(self.payload(kind,name))
        assert form.is_valid(),form.errors
        return save_instrument(user or self.user,site or self.site,form.cleaned_data)

    def latest(self,i):return i.calibrations.order_by('-created_at','-pk').first()

    def inventory(self,**params):
        from urllib.parse import urlencode
        return reverse('instrument_catalog')+'?'+urlencode({'site':self.site.pk}|params)

    def session(self):
        b=self.machine.baselines.filter(template__frequency='monthly').first()
        return start_session(self.user,b,date(2026,11,1),[calibration_snapshot(self.latest(self.chamber)),calibration_snapshot(self.latest(self.meter),'charge_1')],date(2026,11,17))

    def choice(self,s,key='current_2',on='2026-12-01',revision=None):
        s.refresh_from_db()
        return {'chamber':self.latest(self.chamber).pk,'electrometer':self.latest(self.meter).pk,
            'electrometer_range':f'{self.latest(self.meter).pk}:{key}','qa_date':on,'revision':revision or s.revision}

    def test_inventory_and_direct_requests_never_disclose_foreign_site(self):
        response=self.client.get(reverse('instrument_catalog'))
        self.assertContains(response,'Assigned calibration site');self.assertNotContains(response,'Hidden calibration site');self.assertNotContains(response,'Hidden chamber')
        for url in [reverse('instruments',args=[self.foreign.pk]),reverse('instrument',args=[self.foreign.pk,self.hidden.pk]),reverse('instrument_catalog')+f'?site={self.foreign.pk}']:
            self.assertEqual(self.client.get(url).status_code,403)
            self.assertEqual(self.client.post(url,self.payload()).status_code,403)
        self.assertEqual(self.client.get(self.inventory(action='edit',instrument=self.hidden.pk)).status_code,404)
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse('instrument_catalog')+f'?site={self.foreign.pk}'),'Hidden chamber')

    def test_add_edit_delete_and_history_preserve_qa_snapshot(self):
        s=self.session();original=s.snapshot['instruments'][0]
        data=self.payload('chamber','Updated chamber');data.update(revision=1,chamber_factor='6.5')
        self.assertEqual(self.client.post(self.inventory(action='edit',instrument=self.chamber.pk),data).status_code,302)
        self.assertEqual(self.chamber.calibrations.count(),2)
        s.refresh_from_db();self.assertEqual(s.snapshot['instruments'][0],original)
        stale=self.client.post(self.inventory(action='edit',instrument=self.chamber.pk),data)
        self.assertContains(stale,'changed in another tab')
        response=self.client.post(self.inventory(action='delete',instrument=self.chamber.pk),{'confirm':'on','revision':2,'reason':'Retired'})
        self.assertEqual(response.status_code,302)
        self.chamber.refresh_from_db();self.assertFalse(self.chamber.active)
        self.assertContains(self.client.get(reverse('report',args=[s.pk])),'Assigned chamber')
        self.assertTrue(AuditEvent.objects.filter(action='instrument.deleted').exists())

    def test_factor_range_and_date_validation(self):
        data=self.payload('electrometer');form=InstrumentForm(data);self.assertTrue(form.is_valid(),form.errors)
        self.assertEqual(len(form.cleaned_data['coefficients']['ranges']),4)
        data['charge_1_factor']='-1';self.assertFalse(InstrumentForm(data).is_valid())
        data['charge_1_factor']='NaN';self.assertFalse(InstrumentForm(data).is_valid())
        data=self.payload('chamber');data['due_date']='2025-12-31';self.assertFalse(InstrumentForm(data).is_valid())
        data=self.payload('chamber');data['chamber_radius']='';self.assertFalse(InstrumentForm(data).is_valid())
        data=self.payload('electrometer');data['charge_2_label']=data['charge_1_label'];self.assertFalse(InstrumentForm(data).is_valid())
        data={'kind':'electrometer','name':'empty','serial':'x','date':'2026-01-01','due_date':'2026-11-30','reason':'test'}
        self.assertFalse(InstrumentForm(data).is_valid())

    def test_monthly_and_annual_use_actual_qa_date_and_allow_past_due(self):
        cal=self.latest(self.meter)
        for frequency in ['monthly','annual']:
            response=self.client.post(reverse('new_session',args=[self.machine.pk]),{'frequency':frequency,'period':'2026-12-20','qa_date':'2026-12-01',
                'chamber':self.latest(self.chamber).pk,'electrometer':cal.pk,'electrometer_range':f'{cal.pk}:current_2'})
            self.assertEqual(response.status_code,302)
            page=self.client.get(response['Location'])
            self.assertContains(page,'Past due');self.assertContains(page,'Current 2');self.assertContains(page,'1.004')
            self.assertContains(page,'Dec 1, 2026')
            self.assertTrue(page.context['measured_at'].startswith('2026-12-01T'))
        from .models import QASession
        annual=QASession.objects.filter(frequency='annual').first()
        self.assertEqual(annual.period,date(2026,1,1));self.assertEqual(annual.qa_date,date(2026,12,1))

    def test_worksheet_selection_is_independent_and_warns_by_worksheet_date(self):
        s=self.session()
        url=reverse('worksheet_instruments',args=[s.pk,'energy'])
        self.assertEqual(self.client.post(url,self.choice(s)).status_code,302)
        entry=s.entries.get(key='energy');self.assertEqual(entry.instruments[1]['selected_range']['key'],'current_2')
        self.assertEqual(s.snapshot['instruments'][1]['selected_range']['key'],'charge_1')
        self.assertContains(self.client.get(reverse('section',args=[s.pk,'energy'])),'Past due')
        output=self.client.get(reverse('section',args=[s.pk,'output']))
        self.assertContains(output,'Due within one month');self.assertNotContains(output,'Past due</span>')
        self.assertEqual(self.client.post(url,self.choice(s,key='charge_2',revision=1)).status_code,200)

    def test_foreign_range_mismatch_and_locked_or_other_editor_cannot_select(self):
        s=self.session();url=reverse('worksheet_instruments',args=[s.pk,'output'])
        data=self.choice(s);data['chamber']=self.latest(self.hidden).pk
        self.assertEqual(self.client.post(url,data).status_code,200);self.assertFalse(s.entries.exists())
        another=self.create('electrometer','Other meter')
        data=self.choice(s);data['electrometer_range']=f'{self.latest(another).pk}:charge_1'
        self.assertContains(self.client.post(url,data),'belonging to the selected electrometer')
        self.machine.users.add(self.other);self.site.members.add(self.other);self.client.force_login(self.other)
        self.assertEqual(self.client.get(url).status_code,403)
        self.client.force_login(self.user);s.state='locked';s.save()
        self.assertEqual(self.client.post(url,self.choice(s)).status_code,302);self.assertFalse(s.entries.exists())

    def test_reselection_requires_explicit_measurement_reset(self):
        from .services import save_section
        from django.utils import timezone
        s=self.session()
        save_section(self.user,s.pk,s.revision,'output',{'temperature':'20','pressure':'760','6x_0':'1'},True,timezone.make_aware(__import__('datetime').datetime(2026,11,17,12)))
        url=reverse('worksheet_instruments',args=[s.pk,'output'])
        data=self.choice(s,key='charge_2',on='2026-11-17')
        self.assertContains(self.client.post(url,data),'Confirm their reset')
        self.assertTrue(s.entries.get(key='output').complete)
        data['reset_measurements']='on';self.assertEqual(self.client.post(url,data).status_code,302)
        entry=s.entries.get(key='output');self.assertFalse(entry.complete);self.assertEqual(entry.data,{})
        self.assertEqual(entry.instruments[1]['selected_range']['key'],'charge_2')

    def test_legacy_due_dates_are_unknown_not_fabricated(self):
        legacy=Instrument.objects.create(site=self.site,kind='chamber',name='Legacy instrument',serial='old')
        CalibrationVersion.objects.create(instrument=legacy,date='2026-01-01',coefficients={'note':'Old record'},reason='Legacy',created_by=self.user)
        response=self.client.get(reverse('instrument_catalog'))
        self.assertContains(response,'Due date not recorded')
        self.assertContains(response,'Calibration details need updating')

    def test_chamber_parameters_zero_radius_and_historical_units(self):
        from .instrument_forms import calibration_initial
        for radius in ['0','0.305']:
            data=self.payload('chamber');data.update(chamber_radius=radius,chamber_unit='forged units')
            form=InstrumentForm(data);self.assertTrue(form.is_valid(),form.errors)
            instrument=save_instrument(self.user,self.site,form.cleaned_data)
            cal=self.latest(instrument);parameter=cal.coefficients['chamber']
            self.assertEqual(parameter['parameter'],'N_D,W_60');self.assertEqual(parameter['unit'],'cGy/nC')
            self.assertEqual(parameter['r_cav'],radius)
            self.assertEqual(calibration_initial(instrument,cal)['chamber_radius'],radius)
            s=self.session()
            from .instrument_services import select_worksheet_instruments
            select_worksheet_instruments(self.user,s.pk,s.revision,'output',[calibration_snapshot(cal),calibration_snapshot(self.latest(self.meter),'charge_1')],date(2026,11,17))
            self.assertContains(self.client.get(reverse('report',args=[s.pk])),f'r_cav: {radius} cm')
        for invalid in ['', '-0.1','NaN','Infinity']:
            data=self.payload('chamber');data['chamber_radius']=invalid
            self.assertFalse(InstrumentForm(data).is_valid())
        legacy=CalibrationVersion.objects.create(instrument=self.chamber,date='2026-01-01',due_date='2026-11-30',coefficients={'schema':3,'chamber':{'parameter':'P_elec','factor':'5.2','unit':'nC/reading','r_cav':'0','r_cav_unit':'cm'}},reason='Historical',created_by=self.user)
        initial=calibration_initial(self.chamber,legacy)
        self.assertNotIn('chamber_factor',initial);self.assertEqual(initial['chamber_radius'],'0')
        old=calibration_snapshot(legacy)['selected_range']
        self.assertEqual(old['unit'],'nC/reading');self.assertEqual(old['parameter'],'P_elec');self.assertEqual(old['r_cav'],'0')
        page=self.client.get(self.inventory(action='add',kind='chamber'))
        self.assertContains(page,'N_D,W_60:');self.assertNotContains(page,'N_D,W_60 (cGy/nC)')
        self.assertContains(page,'chamber-factor-row')
        self.assertContains(page,'value="cGy/nC"')
