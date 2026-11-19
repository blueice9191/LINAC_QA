import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from django.contrib.auth import get_user_model
from django.test import TestCase, SimpleTestCase
from django.urls import reverse

from .mapping_review import review_spec, source_grid


class SourceGridTests(SimpleTestCase):
    def test_readonly_parser_handles_strings_dates_errors_and_changed_source(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'fixture.xlsx'
            with ZipFile(path, 'w') as archive:
                archive.writestr('xl/workbook.xml', '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="A. Safety Tests" r:id="sheet1"/></sheets></workbook>')
                archive.writestr('xl/_rels/workbook.xml.rels', '<Relationships><Relationship Id="sheet1" Target="worksheets/sheet1.xml"/></Relationships>')
                archive.writestr('xl/worksheets/sheet1.xml', '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="3"><c r="B3"><v>46332</v></c></row><row r="9"><c r="A9" t="inlineStr"><is><t>Warning lights</t></is></c><c r="C9" t="str"><f>EXAMPLE()</f><v>PASS</v></c><c r="D9" t="e"><v>#VALUE!</v></c></row></sheetData></worksheet>')
            before = path.read_bytes(); digest = hashlib.sha256(before).hexdigest()
            rows = source_grid(path, review_spec('safety'), digest)
            cells = {cell['address']:cell for row in rows for cell in row['cells']}
            self.assertEqual(cells['A9']['display'], 'Warning lights')
            self.assertEqual(cells['C9']['display'], 'PASS')
            self.assertTrue(cells['C9']['formula']); self.assertTrue(cells['D9']['error'])
            self.assertEqual(cells['E9']['display'], '')
            self.assertNotEqual(cells['B3']['display'], '46332')
            self.assertEqual(path.read_bytes(), before)
            with self.assertRaises(ValueError): source_grid(path, review_spec('safety'), 'changed')


class MappingReviewTests(TestCase):
    def setUp(self):
        users = get_user_model()
        self.admin = users.objects.create_superuser('mapping-admin', password='ReviewTest!598')
        self.regular = users.objects.create_user('mapping-user', password='ReviewTest!598')
        self.url = reverse('mapping_review')

    def test_admin_only_and_no_write_endpoint(self):
        self.assertEqual(self.client.get(self.url).status_code, 302)
        self.client.force_login(self.regular)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(self.url, {'approve':'all'}).status_code, 405)
        self.assertEqual(self.client.get(self.url, {'sheet':'../../private'}).status_code, 404)

    @patch('qa.mapping_review.source_grid')
    def test_safety_fields_and_escaped_source_are_explicit_proposals(self, grid):
        grid.return_value = [{'number':9, 'cells':[dict(address='C9',display='<script>unsafe</script>',raw='<script>unsafe</script>')]}]
        self.client.force_login(self.admin)
        response = self.client.get(self.url)
        self.assertContains(response, 'A. Safety Tests')
        self.assertContains(response, 'Proposed · Not approved')
        self.assertContains(response, 'data-review-cells="C9"')
        self.assertContains(response, 'Warning lights')
        self.assertContains(response, '&lt;script&gt;unsafe&lt;/script&gt;')
        self.assertNotContains(response, '<script>unsafe</script>')
        self.assertEqual(len([x for x in response.context['spec']['fields'] if x['purpose']=='Recorded status']),4)

    @patch('qa.mapping_review.source_grid', side_effect=FileNotFoundError)
    def test_missing_source_is_not_shown_as_a_verified_mapping(self, grid):
        self.client.force_login(self.admin)
        response = self.client.get(self.url)
        self.assertContains(response, 'local source workbook is unavailable')
        self.assertNotContains(response, 'data-review-cells=')

    @patch('qa.mapping_review.source_grid', side_effect=ValueError)
    def test_changed_source_blocks_preview(self, grid):
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(self.url, {'sheet':'output'}), 'source workbook differs')
