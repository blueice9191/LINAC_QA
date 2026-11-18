from django.contrib.auth import get_user_model
from django.test import TestCase
from . import test_directory as directory_fixtures
from .models import AssignmentChangeRequest, UserDirectoryState, Site, Machine, AuditEvent

class AssignmentApprovalTests(TestCase):
    setUp=directory_fixtures.DirectoryTests.setUp
    url=directory_fixtures.DirectoryTests.url
    post=directory_fixtures.DirectoryTests.post

    def edit(self,sites,machines,revision=1):
        return {'username':self.regular.username,'first_name':'Updated profile','last_name':'','email':'',
            'revision':revision,'assignment_picker':'1','sites':sites,'machines':machines}

    def submit(self,revision=1):
        self.client.force_login(self.regular)
        response=self.post('user_edit',self.edit([self.foreign_site.pk],[self.foreign.pk],revision))
        self.assertEqual(response.status_code,302)
        return AssignmentChangeRequest.objects.get(user=self.regular,status='pending')

    def decision(self,request,action='user_approve',**extra):
        self.client.force_login(self.admin)
        revision=UserDirectoryState.objects.get(user=self.regular).revision
        return self.post(action,{'request_id':request.pk,'revision':revision,'confirm':'on','note':'Reviewed'}|extra)

    def test_admin_add_and_edit_include_grouped_multi_site_assignments(self):
        create={'username':'multisite','first_name':'Multi','last_name':'Site','email':'',
            'password1':'DirectoryMulti!928','password2':'DirectoryMulti!928','assignment_picker':'1',
            'sites':[self.site.pk,self.foreign_site.pk],'machines':[self.machine.pk,self.foreign.pk]}
        response=self.post('user_add',create)
        self.assertEqual(response.status_code,302)
        person=get_user_model().objects.get(username='multisite')
        self.assertSetEqual(set(person.qa_sites.values_list('pk',flat=True)),{self.site.pk,self.foreign_site.pk})
        self.assertSetEqual(set(person.qa_machines.values_list('pk',flat=True)),{self.machine.pk,self.foreign.pk})
        form_page=self.client.get(self.url('user_edit',person=person.pk))
        self.assertContains(form_page,'data-assignment-site',count=2)
        self.assertContains(form_page,'North linac')
        self.assertContains(form_page,'South linac')
        self.assertSetEqual(set(form_page.context['form']['sites'].value()),{self.site.pk,self.foreign_site.pk})
        edit={'username':'multisite','first_name':'Edited','last_name':'Site','email':'','revision':1,
            'assignment_picker':'1','sites':[self.foreign_site.pk],'machines':[self.foreign.pk]}
        self.assertEqual(self.post('user_edit',edit,person=person.pk).status_code,302)
        self.assertEqual(list(person.qa_machines.values_list('pk',flat=True)),[self.foreign.pk])
        self.assertFalse(AssignmentChangeRequest.objects.filter(user=person).exists())

    def test_self_request_preserves_access_until_admin_approval(self):
        request=self.submit()
        self.regular.refresh_from_db()
        self.assertEqual(self.regular.first_name,'Updated profile')
        self.assertEqual(list(self.regular.qa_machines.values_list('pk',flat=True)),[self.machine.pk])
        self.assertEqual(self.client.get(f'/machines/{self.foreign.pk}/new/').status_code,403)
        response=self.client.get(self.url('user_edit'))
        self.assertEqual(response.context['form']['machines'].value(),[self.foreign.pk])
        self.assertContains(response,'require administrator approval')
        self.assertEqual(self.decision(request).status_code,302)
        request.refresh_from_db();self.assertEqual(request.status,'approved')
        self.assertEqual(list(self.regular.qa_machines.values_list('pk',flat=True)),[self.foreign.pk])
        self.client.force_login(self.regular)
        self.assertEqual(self.client.get(f'/machines/{self.foreign.pk}/new/').status_code,200)
        self.assertContains(self.client.get(self.url()),'latest assignment request was approved')

    def test_rejection_and_unauthorized_decisions_do_not_grant_access(self):
        request=self.submit()
        for action in ['user_approve','user_reject']:
            self.assertEqual(self.post(action,{'request_id':request.pk,'revision':2,'confirm':'on'}).status_code,403)
        self.assertEqual(self.decision(request,'user_reject').status_code,302)
        request.refresh_from_db();self.assertEqual(request.status,'rejected')
        self.assertFalse(self.regular.qa_machines.filter(pk=self.foreign.pk).exists())
        self.client.force_login(self.regular)
        self.assertContains(self.client.get(self.url()),'latest assignment request was rejected')

    def test_parent_validation_and_failed_form_preserve_selection(self):
        self.client.force_login(self.regular)
        response=self.post('user_edit',self.edit([self.site.pk],[self.foreign.pk]))
        self.assertContains(response,'Select the parent site')
        self.assertEqual(response.context['form']['machines'].value(),[str(self.foreign.pk)])
        self.assertFalse(AssignmentChangeRequest.objects.exists())
        self.regular.refresh_from_db();self.assertNotEqual(self.regular.first_name,'Updated profile')

    def test_new_submission_supersedes_old_and_replay_cannot_approve(self):
        first=self.submit()
        response=self.post('user_edit',self.edit([self.site.pk,self.foreign_site.pk],[self.machine.pk,self.foreign.pk],2))
        self.assertEqual(response.status_code,302)
        first.refresh_from_db();self.assertEqual(first.status,'superseded')
        newer=AssignmentChangeRequest.objects.get(user=self.regular,status='pending')
        self.assertEqual(self.decision(first).status_code,200)
        newer.refresh_from_db();self.assertEqual(newer.status,'pending')
        self.assertFalse(self.regular.qa_machines.filter(pk=self.foreign.pk).exists())
        self.assertEqual(self.decision(newer).status_code,302)
        self.assertTrue(AuditEvent.objects.filter(action='assignment_request.superseded').exists())

    def test_deleted_linac_and_changed_assignments_block_approval(self):
        request=self.submit()
        self.foreign.is_deleted=True;self.foreign.save()
        self.assertContains(self.decision(request),'no longer available')
        request.refresh_from_db();self.assertEqual(request.status,'pending')
        self.foreign.is_deleted=False;self.foreign.save()
        self.regular.qa_sites.add(self.foreign_site)
        self.assertContains(self.decision(request),'Current assignments changed')
        self.assertFalse(self.regular.qa_machines.filter(pk=self.foreign.pk).exists())
        # Resubmitting the same desired access must refresh a stale starting point.
        self.client.force_login(self.regular)
        self.assertEqual(self.post('user_edit',self.edit([self.foreign_site.pk],[self.foreign.pk],2)).status_code,302)
        request.refresh_from_db();self.assertEqual(request.status,'superseded')
        fresh=AssignmentChangeRequest.objects.get(user=self.regular,status='pending')
        self.assertEqual(self.decision(fresh).status_code,302)

    def test_admin_assignment_save_supersedes_pending(self):
        request=self.submit()
        self.client.force_login(self.admin)
        data=self.edit([self.site.pk],[self.machine.pk],2)
        self.assertEqual(self.post('user_edit',data).status_code,302)
        request.refresh_from_db();self.assertEqual(request.status,'superseded')
        self.assertFalse(self.regular.qa_machines.filter(pk=self.foreign.pk).exists())
        self.assertEqual(self.decision(request).status_code,404)

    def test_restore_current_selection_withdraws_pending_and_stale_form_is_rejected(self):
        request=self.submit()
        stale=self.post('user_edit',self.edit([],[],1))
        self.assertContains(stale,'changed in another tab')
        self.assertEqual(self.post('user_edit',self.edit([self.site.pk],[self.machine.pk],2)).status_code,302)
        request.refresh_from_db();self.assertEqual(request.status,'withdrawn')
        self.assertFalse(AssignmentChangeRequest.objects.filter(status='pending').exists())

    def test_terminated_user_request_cannot_be_approved(self):
        request=self.submit()
        self.client.force_login(self.admin)
        self.assertEqual(self.post('user_terminate',{'revision':2,'confirm':'on'}).status_code,302)
        request.refresh_from_db();self.assertEqual(request.status,'superseded')
        self.assertFalse(self.regular.qa_machines.filter(pk=self.foreign.pk).exists())

    def test_request_payload_and_completed_decision_are_immutable(self):
        from django.db import DatabaseError, transaction
        request=self.submit()
        with self.assertRaises(DatabaseError), transaction.atomic():
            AssignmentChangeRequest.objects.filter(pk=request.pk).update(desired={'sites':[],'machines':[]})
        self.assertEqual(self.decision(request,'user_reject').status_code,302)
        with self.assertRaises(DatabaseError), transaction.atomic():
            AssignmentChangeRequest.objects.filter(pk=request.pk).update(review_note='Changed after review')
        with self.assertRaises(DatabaseError), transaction.atomic():
            AssignmentChangeRequest.objects.filter(pk=request.pk).delete()
