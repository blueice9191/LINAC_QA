from io import BytesIO
from tempfile import TemporaryDirectory
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied,ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image
from .branding import change_logo
from .models import OrganizationBranding,AuditEvent,WorkbookTemplate
from .workbook_services import private_path,latest_version,read_version
from .preparation_services import upload_marked,generate_prepared

class BrandingTests(TestCase):
    def setUp(self):
        self.storage=self.enterContext(TemporaryDirectory());self.enterContext(self.settings(WORKBOOK_TEMPLATE_ROOT=self.storage))
        U=get_user_model();self.admin=U.objects.create_superuser('admin');self.user=U.objects.create_user('user')
        out=BytesIO();Image.new('RGB',(100,40),'navy').save(out,format='PNG');self.image=out.getvalue()
    def test_admin_upload_login_preview_update_and_confirmed_remove(self):
        self.client.force_login(self.admin)
        response=self.client.post(reverse('manage_logo'),{'revision':1,'logo':SimpleUploadedFile('logo.png',self.image)})
        self.assertEqual(response.status_code,302);logo=OrganizationBranding.objects.get();self.assertTrue(logo.relative_path.startswith('Logo/'))
        self.assertEqual(self.client.get(reverse('organization_logo'))['Content-Type'],'image/png')
        self.client.logout();self.assertContains(self.client.get(reverse('login')),'Organization logo')
        old=logo.relative_path
        with self.assertRaises(ValidationError):change_logo(self.admin,revision=1,data=self.image)
        with self.captureOnCommitCallbacks(execute=True):change_logo(self.admin,revision=logo.revision,data=self.image)
        self.assertFalse(private_path(old).exists());logo.refresh_from_db()
        with self.assertRaises(ValidationError):change_logo(self.admin,revision=logo.revision)
        with self.captureOnCommitCallbacks(execute=True):change_logo(self.admin,revision=logo.revision,confirmed=True)
        self.assertEqual(self.client.get(reverse('organization_logo')).status_code,404)
        self.assertNotContains(self.client.get(reverse('login')),'alt="Organization logo"')
        self.assertEqual(AuditEvent.objects.filter(action='branding.removed').count(),1)
    def test_regular_cannot_mutate_and_non_images_rejected(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(reverse('manage_logo'),{'revision':1,'logo':SimpleUploadedFile('x.png',self.image)}).status_code,403)
        with self.assertRaises(PermissionDenied):change_logo(self.user,revision=1,data=self.image)
        for data in [b'<svg/>',b'not an image',b'x'*(5*1024*1024+1)]:
            with self.assertRaises(ValidationError):change_logo(self.admin,revision=1,data=data)
        self.assertFalse(OrganizationBranding.objects.exists())

    def test_independent_icon_slot_placement_and_protection(self):
        self.client.force_login(self.admin)
        named=change_logo(self.admin,revision=1,data=self.image)
        icon=change_logo(self.admin,revision=1,data=self.image,kind='icon')
        self.assertNotEqual(named.relative_path,icon.relative_path)
        self.assertEqual(icon.pk,2)
        login=self.client.get(reverse('login'))
        self.assertContains(login,'header-logo-icon')
        self.assertContains(login,'kind=icon&amp;v=2')
        self.assertContains(login,'login-logo')
        named_hash=named.sha256
        with self.assertRaises(ValidationError):change_logo(self.admin,revision=1,data=self.image,kind='icon')
        with self.assertRaises(ValidationError):change_logo(self.admin,revision=2,data=self.image,kind='bad')
        with self.assertRaises(PermissionDenied):change_logo(self.user,revision=2,confirmed=True,kind='icon')
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(reverse('manage_logo'),{'logo_kind':'icon','revision':2,'action':'remove','confirm':'on'}).status_code,403)
        self.assertNotContains(self.client.get(reverse('accounts')+'?logo_kind=icon'),'enctype="multipart/form-data"')
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('organization_logo')+'?kind=bad').status_code,404)
        self.assertContains(self.client.get(reverse('accounts')+'?logo_kind=icon'),'Logo Icon')
        self.assertContains(self.client.get(reverse('accounts')),'Organization Logo with Name')
        with self.captureOnCommitCallbacks(execute=True):change_logo(self.admin,revision=2,confirmed=True,kind='icon')
        named.refresh_from_db();self.assertEqual(named.sha256,named_hash)
        self.assertEqual(self.client.get(reverse('organization_logo')).status_code,200)
        self.assertEqual(self.client.get(reverse('organization_logo')+'?kind=icon').status_code,404)
        self.assertNotContains(self.client.get(reverse('login')),'header-logo-icon')
        self.assertTrue(AuditEvent.objects.filter(target='logo-icon',action='branding.removed').exists())
