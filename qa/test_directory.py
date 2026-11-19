from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from .models import Site, Machine, GoldenTemplate, BaselineVersion, UserDirectoryState, AuditEvent
from .services import start_session
from .directory import directory_url

class DirectoryTests(TestCase):
    def setUp(self):
        from tempfile import TemporaryDirectory
        storage=self.enterContext(TemporaryDirectory())
        self.enterContext(self.settings(WORKBOOK_TEMPLATE_ROOT=storage))
        U=get_user_model()
        self.admin=U.objects.create_superuser('admin',password='DirectoryTest!598')
        self.regular=U.objects.create_user('physicist',password='DirectoryTest!598',first_name='Primary physicist')
        self.other=U.objects.create_user('resident',password='DirectoryTest!598')
        self.site=Site.objects.create(name='North site');self.site.members.add(self.regular)
        self.foreign_site=Site.objects.create(name='South site')
        self.machine=Machine.objects.create(site=self.site,name='North linac',serial='101');self.machine.users.add(self.regular)
        self.foreign=Machine.objects.create(site=self.foreign_site,name='South linac',serial='202')
        self.client.force_login(self.admin)

    def url(self,action=None,**changes):
        args={'site':self.site.pk,'linac':self.machine.pk,'person':self.regular.pk}|changes
        return directory_url(args,action)

    def post(self,action,data,**changes): return self.client.post(self.url(action,**changes),data)

    def test_site_selection_filters_linacs_and_directory_is_open_to_regular(self):
        self.client.force_login(self.regular)
        response=self.client.get(self.url())
        self.assertContains(response,'Linac &amp; User')
        self.assertContains(response,'North linac')
        self.assertNotContains(response,'South linac')
        self.assertContains(response,'resident')
        self.assertContains(response,'South site')
        self.assertEqual(self.client.get(self.url(site=self.foreign_site.pk,linac=self.machine.pk)).status_code,404)

    def test_admin_add_edit_delete_site_and_stale_form(self):
        response=self.post('site_add',{'name':'West site'})
        self.assertEqual(response.status_code,302)
        self.assertContains(self.client.get(response['Location']),'No linacs at this site.')
        site=Site.objects.get(name='West site')
        self.assertEqual(self.post('site_edit',{'name':'West campus','revision':1},site=site.pk,linac=None).status_code,302)
        stale=self.post('site_edit',{'name':'Lost update','revision':1},site=site.pk,linac=None)
        self.assertContains(stale,'changed in another tab')
        site.refresh_from_db();self.assertEqual(site.name,'West campus')
        self.assertEqual(self.post('site_delete',{'confirm':'on','revision':2},site=site.pk,linac=None).status_code,302)
        site.refresh_from_db();self.assertTrue(site.is_deleted)
        self.assertTrue(AuditEvent.objects.filter(action='site.deleted',target=f'site:{site.pk}').exists())

    def test_regular_linac_permissions_and_creator_assignment(self):
        self.client.force_login(self.regular)
        self.assertEqual(self.post('linac_add',{'name':'New North','serial':'303'}).status_code,302)
        m=Machine.objects.get(name='New North')
        self.assertTrue(m.users.filter(pk=self.regular.pk).exists())
        self.assertEqual(self.post('linac_edit',{'name':'North renamed','serial':'111','revision':1}).status_code,302)
        self.machine.refresh_from_db();self.assertEqual(self.machine.name,'North renamed')
        self.assertEqual(self.post('linac_add',{'name':'Unauthorized','serial':'x'},site=self.foreign_site.pk,linac=self.foreign.pk).status_code,403)
        self.assertEqual(self.post('linac_edit',{'name':'Unauthorized','serial':'x','revision':1},site=self.foreign_site.pk,linac=self.foreign.pk).status_code,403)
        self.assertEqual(self.post('linac_delete',{'confirm':'on','revision':2}).status_code,403)
        for action in ['site_add','site_edit','site_delete']:
            self.assertEqual(self.post(action,{'name':'Unauthorized','confirm':'on','revision':1}).status_code,403)

    def test_deleted_linac_preserves_history_but_prevents_new_qa(self):
        t=GoldenTemplate.objects.create(name='Test',frequency='monthly',config={})
        b=BaselineVersion.objects.create(machine=self.machine,template=t,version=1,config={'sections':[]},reason='test',created_by=self.regular)
        s=start_session(self.regular,b,date.today(),[])
        self.assertEqual(self.post('linac_delete',{'confirm':'on','revision':1}).status_code,302)
        self.assertTrue(Machine.objects.get(pk=self.machine.pk).is_deleted)
        self.client.force_login(self.regular)
        self.assertEqual(self.client.get(f'/sessions/{s.pk}/report/').status_code,200)
        self.assertEqual(self.client.get(f'/machines/{self.machine.pk}/new/').status_code,403)
        self.assertNotContains(self.client.get('/'),'New QA')
        # Assignment editing preserves access to historical sessions for archived linacs.
        self.client.force_login(self.admin)
        self.assertEqual(self.post('user_assign',{'revision':1,'sites':[self.site.pk]},linac=None).status_code,302)
        self.assertTrue(self.regular.qa_machines.filter(pk=self.machine.pk).exists())

    def test_site_with_active_dependencies_cannot_be_deleted(self):
        self.assertContains(self.post('site_delete',{'confirm':'on','revision':1}),'still has active linacs')
        self.assertFalse(Site.objects.get(pk=self.site.pk).is_deleted)
        self.foreign.is_deleted=True;self.foreign.save()
        self.assertEqual(self.post('site_delete',{'confirm':'on','revision':1},site=self.foreign_site.pk,linac=None).status_code,302)
        self.assertTrue(Site.objects.get(pk=self.foreign_site.pk).is_deleted)

    def test_self_edit_and_password_change_do_not_grant_privileges(self):
        self.client.force_login(self.regular)
        response=self.post('user_edit',{'username':'physicist','first_name':'Updated name','last_name':'Staff','email':'staff@example.org','revision':1,'is_superuser':'on'})
        self.assertEqual(response.status_code,302)
        self.regular.refresh_from_db();self.assertEqual(self.regular.first_name,'Updated name');self.assertFalse(self.regular.is_superuser)
        wrong=self.post('user_password',{'old_password':'wrong','new_password1':'NewDirectory!598','new_password2':'NewDirectory!598','revision':2})
        self.assertContains(wrong,'old password was entered incorrectly')
        response=self.post('user_password',{'old_password':'DirectoryTest!598','new_password1':'NewDirectory!598','new_password2':'NewDirectory!598','revision':2})
        self.assertEqual(response.status_code,302)
        self.assertEqual(self.client.get(self.url()).status_code,200)
        self.regular.refresh_from_db();self.assertTrue(self.regular.check_password('NewDirectory!598'))
        self.assertNotIn('NewDirectory!',str(list(AuditEvent.objects.values('before','after'))))
        for action in ['user_edit','user_password','user_add','user_delete','user_terminate','user_role','user_assign']:
            person=self.other.pk if action in ['user_edit','user_password'] else self.regular.pk
            self.assertEqual(self.post(action,{'revision':1},person=person).status_code,403)

    def test_admin_user_lifecycle_and_last_admin_guard(self):
        create={'username':'newstaff','first_name':'New','last_name':'Staff','email':'new@example.org','password1':'DirectoryNew!723','password2':'DirectoryNew!723'}
        self.assertEqual(self.post('user_add',create).status_code,302)
        person=get_user_model().objects.get(username='newstaff')
        self.assertEqual(self.post('user_role',{'privilege':'admin','revision':1},person=person.pk).status_code,302)
        person.refresh_from_db();self.assertTrue(person.is_superuser)
        self.assertEqual(self.post('user_password',{'new_password1':'AdminReset!723','new_password2':'AdminReset!723','revision':2},person=person.pk).status_code,302)
        self.assertEqual(self.post('user_role',{'privilege':'regular','revision':3},person=person.pk).status_code,302)
        self.assertContains(self.post('user_role',{'privilege':'regular','revision':1},person=self.admin.pk),'At least one active administrator')
        self.assertEqual(self.post('user_terminate',{'confirm':'on','revision':4},person=person.pk).status_code,302)
        person.refresh_from_db();self.assertFalse(person.is_active)
        self.assertContains(self.client.get(self.url()),'newstaff')
        c=Client();self.assertFalse(c.login(username='newstaff',password='AdminReset!723'))
        self.assertEqual(self.post('user_delete',{'confirm':'on','revision':5},person=person.pk).status_code,302)
        self.assertTrue(UserDirectoryState.objects.get(user=person).is_deleted)
        self.assertNotContains(self.client.get(self.url()),'newstaff')
        self.assertTrue(get_user_model().objects.filter(pk=person.pk).exists())
        self.assertContains(self.post('user_delete',{'confirm':'on','revision':1},person=self.admin.pk),'current account')

    def test_linac_without_baseline_can_copy_golden_template(self):
        self.client.force_login(self.regular)
        self.post('linac_add',{'name':'Fresh linac','serial':'444'})
        m=Machine.objects.get(name='Fresh linac')
        t=GoldenTemplate.objects.create(name='Starter',frequency='monthly',version=1,config={'sections':[],'energies':[]})
        self.assertContains(self.client.get(f'/machines/{m.pk}/baseline/monthly/'),'Create machine baseline')
        self.assertEqual(self.client.post(f'/machines/{m.pk}/copy-template/',{'template_id':t.pk}).status_code,302)
        self.assertTrue(m.baselines.filter(template=t).exists())

    def test_admin_edits_assigns_and_reset_invalidates_existing_login(self):
        logged_in=Client()
        self.assertTrue(logged_in.login(username='resident',password='DirectoryTest!598'))
        edit={'username':'resident','first_name':'Resident','last_name':'Updated','email':'resident@example.org','revision':1}
        self.assertEqual(self.post('user_edit',edit,person=self.other.pk).status_code,302)
        self.other.refresh_from_db();self.assertEqual(self.other.last_name,'Updated')
        assignments={'sites':[self.site.pk],'machines':[self.machine.pk],'revision':2}
        self.assertEqual(self.post('user_assign',assignments,person=self.other.pk).status_code,302)
        self.assertTrue(self.other.qa_sites.filter(pk=self.site.pk).exists())
        self.assertTrue(self.other.qa_machines.filter(pk=self.machine.pk).exists())
        reset={'new_password1':'DifferentReset!723','new_password2':'DifferentReset!723','revision':3}
        self.assertEqual(self.post('user_password',reset,person=self.other.pk).status_code,302)
        self.assertEqual(logged_in.get('/configuration/accounts/').status_code,302)
        stale=self.post('user_role',{'privilege':'admin','revision':3},person=self.other.pk)
        self.assertContains(stale,'changed in another tab')
        self.other.refresh_from_db();self.assertFalse(self.other.is_superuser)
