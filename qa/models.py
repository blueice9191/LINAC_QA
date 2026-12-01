from django.conf import settings
from django.db import models
from django.db.models.functions import Lower

class Site(models.Model):
    storage_folder = models.CharField(max_length=100, unique=True, null=True, blank=True)
    name = models.CharField(max_length=160)
    is_deleted = models.BooleanField(default=False)
    revision = models.PositiveIntegerField(default=1)
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='qa_sites')
    def __str__(self): return self.name

class Machine(models.Model):
    dicom_defaults = models.JSONField(default=dict,blank=True)
    mlc_type = models.CharField(max_length=20,blank=True,default="",choices=[("millennium120","Millennium 120 MLC"),("hd120","HD 120 MLC"),("agility160","Agility 160 MLC"),("synergy80","Synergy 80 MLC"),("dual_stack","Dual-Stack MLC"),("other","Other")])
    dicom_location = models.CharField(max_length=1000,blank=True,default="")
    site = models.ForeignKey(Site, on_delete=models.PROTECT)
    name = models.CharField(max_length=160)
    serial = models.CharField(max_length=80)
    is_deleted = models.BooleanField(default=False)
    revision = models.PositiveIntegerField(default=1)
    users = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='qa_machines')
    def __str__(self): return self.name

class GoldenTemplate(models.Model):
    name = models.CharField(max_length=160)
    frequency = models.CharField(max_length=10, choices=[('monthly', 'Monthly'), ('annual', 'Annual')])
    version = models.PositiveIntegerField(default=1)
    config = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

class BaselineVersion(models.Model):
    machine = models.ForeignKey(Machine, on_delete=models.PROTECT, related_name='baselines')
    template = models.ForeignKey(GoldenTemplate, on_delete=models.PROTECT)
    version = models.PositiveIntegerField()
    config = models.JSONField()
    reason = models.TextField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['machine', 'template', 'version'], name='unique_baseline_version')]

class TemplateWorkspace(models.Model):
    machine = models.OneToOneField(Machine,on_delete=models.PROTECT,related_name='template_workspace')
    relative_folder = models.CharField(max_length=240,unique=True)
    class Meta:
        constraints=[models.UniqueConstraint(Lower('relative_folder'),name='unique_template_folder_casefold')]

class WorkbookTemplate(models.Model):
    is_active = models.BooleanField(default=True)
    working_path = models.CharField(max_length=400,unique=True,null=True,blank=True)
    machine = models.ForeignKey(Machine,on_delete=models.PROTECT,null=True,blank=True,related_name='workbook_templates')
    name = models.CharField(max_length=160)
    frequency = models.CharField(max_length=10,choices=[('monthly','Monthly'),('annual','Annual')])
    revision = models.PositiveIntegerField(default=1)
    is_deleted = models.BooleanField(default=False)
    source_version = models.ForeignKey('WorkbookTemplateVersion',on_delete=models.PROTECT,null=True,blank=True,related_name='derived_templates')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

class WorkbookTemplateVersion(models.Model):
    template = models.ForeignKey(WorkbookTemplate,on_delete=models.PROTECT,related_name='versions')
    number = models.PositiveIntegerField()
    relative_path = models.CharField(max_length=400,unique=True)
    sha256 = models.CharField(max_length=64)
    size = models.PositiveIntegerField()
    original_filename = models.CharField(max_length=200)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['template','number'],name='unique_workbook_template_version')]

class QABook(models.Model):
    revision = models.PositiveIntegerField(default=1)
    machine = models.ForeignKey(Machine,on_delete=models.PROTECT,related_name='qa_books')
    label = models.CharField(max_length=64)
    relative_folder = models.CharField(max_length=400,unique=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints=[models.UniqueConstraint(Lower('label'),'machine',name='unique_qa_book_label_casefold')]
    def __str__(self):return self.label

class WorkbookQARecord(models.Model):
    book = models.ForeignKey(QABook,on_delete=models.PROTECT,null=True,blank=True,related_name="runs")
    frequency = models.CharField(max_length=10, default='monthly', choices=[('monthly','Monthly'),('annual','Annual')])
    working_path = models.CharField(max_length=400, blank=True, unique=True, null=True)
    initial_sha256 = models.CharField(max_length=64, blank=True)
    initial_mtime_ns = models.BigIntegerField(default=0)
    machine = models.ForeignKey(Machine,on_delete=models.PROTECT,related_name='workbook_runs')
    period = models.DateField()
    run_date = models.DateField()
    label = models.CharField(max_length=160)
    editor = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    source_version = models.ForeignKey(WorkbookTemplateVersion,on_delete=models.PROTECT,related_name='qa_runs')
    revision = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        constraints=[models.CheckConstraint(condition=models.Q(period__day=1),name='qa_workbook_period_first_day')]

class HistoricalWorkbookImport(models.Model):
    import uuid
    batch = models.UUIDField(default=uuid.uuid4)
    record = models.OneToOneField(WorkbookQARecord,on_delete=models.CASCADE,null=True,blank=True,related_name='historical_import')
    machine = models.ForeignKey(Machine,on_delete=models.PROTECT)
    template_version = models.ForeignKey(WorkbookTemplateVersion,on_delete=models.PROTECT)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    relative_path = models.CharField(max_length=400,unique=True)
    sha256 = models.CharField(max_length=64)
    size = models.PositiveIntegerField()
    original_filename = models.CharField(max_length=200)
    plan = models.JSONField()
    review = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

class DicomAnalysis(models.Model):
    import uuid
    id = models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    record = models.ForeignKey(WorkbookQARecord,on_delete=models.CASCADE,related_name='dicom_analyses')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    configuration = models.JSONField()
    source_folder = models.TextField()
    state = models.CharField(max_length=16,default='running')
    summary = models.JSONField(default=dict)
    pdf_sha256 = models.CharField(max_length=64,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True,blank=True)

class LegacyWorkbookArchive(models.Model):
    kind = models.CharField(max_length=20)
    legacy_id = models.PositiveBigIntegerField()
    record = models.ForeignKey(WorkbookQARecord,on_delete=models.PROTECT,null=True,blank=True)
    data = models.JSONField()
    class Meta:
        constraints=[models.UniqueConstraint(fields=['kind','legacy_id'],name='unique_legacy_workbook_archive')]

class TrendReportSnapshot(models.Model):
    machine = models.ForeignKey(Machine,on_delete=models.PROTECT,related_name='trend_reports')
    from_month = models.DateField()
    to_month = models.DateField()
    sections = models.JSONField(default=list)
    payload = models.JSONField()
    renderer_version = models.CharField(max_length=40,default='monthly-report-v1')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

class PreparationSource(models.Model):
    relative_path = models.CharField(max_length=400,unique=True)
    sha256 = models.CharField(max_length=64)
    size = models.PositiveIntegerField()
    original_filename = models.CharField(max_length=200)
    manifest = models.JSONField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

class PreparedWorkbook(models.Model):
    source = models.ForeignKey(PreparationSource,on_delete=models.PROTECT,related_name='outputs')
    number = models.PositiveIntegerField()
    relative_path = models.CharField(max_length=400,unique=True)
    sha256 = models.CharField(max_length=64)
    size = models.PositiveIntegerField()
    original_filename = models.CharField(max_length=200)
    manifest = models.JSONField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['source','number'],name='unique_prepared_workbook_output')]

class QASession(models.Model):
    machine = models.ForeignKey(Machine, on_delete=models.PROTECT, related_name='qa_sessions')
    baseline = models.ForeignKey(BaselineVersion, on_delete=models.PROTECT)
    editor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    frequency = models.CharField(max_length=10)
    period = models.DateField()
    qa_date = models.DateField(null=True,blank=True)
    state = models.CharField(max_length=12, default='draft')
    revision = models.PositiveIntegerField(default=1)
    snapshot = models.JSONField()
    participants = models.TextField(blank=True)
    second_signoff = models.CharField(max_length=160, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    locked_at = models.DateTimeField(null=True, blank=True)
    @property
    def state_label(self): return self.state.replace('_',' ').capitalize()

class SectionEntry(models.Model):
    session = models.ForeignKey(QASession, on_delete=models.PROTECT, related_name='entries')
    key = models.CharField(max_length=100)
    data = models.JSONField(default=dict)
    complete = models.BooleanField(default=False)
    measured_at = models.DateTimeField(null=True)
    instruments = models.JSONField(default=list)
    instrument_date = models.DateField(null=True,blank=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['session', 'key'], name='unique_session_section')]

class LockedRevision(models.Model):
    session = models.ForeignKey(QASession, on_delete=models.PROTECT, related_name='locked_revisions')
    revision = models.PositiveIntegerField()
    payload = models.JSONField()
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

class AuditEvent(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    action = models.CharField(max_length=80)
    target = models.CharField(max_length=160)
    before = models.JSONField(default=dict)
    after = models.JSONField(default=dict)
    reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-created_at', '-id']

class ArchivedStorageFile(models.Model):
    is_directory = models.BooleanField(default=False)
    relative_path = models.CharField(max_length=400,unique=True)
    sha256 = models.CharField(max_length=64)
    size = models.PositiveBigIntegerField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

class UserDirectoryState(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='directory_state')
    is_deleted = models.BooleanField(default=False)
    revision = models.PositiveIntegerField(default=1)

class AssignmentChangeRequest(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='assignment_requests')
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='+')
    baseline = models.JSONField()
    desired = models.JSONField()
    status = models.CharField(max_length=12,default='pending',choices=[('pending','Pending'),('approved','Approved'),('rejected','Rejected'),('superseded','Superseded'),('withdrawn','Withdrawn')])
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,null=True,blank=True,related_name='+')
    reviewed_at = models.DateTimeField(null=True,blank=True)
    review_note = models.TextField(blank=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['user'],condition=models.Q(status='pending'),name='one_pending_assignment_request')]

class OrganizationBranding(models.Model):
    relative_path = models.CharField(max_length=400, blank=True)
    sha256 = models.CharField(max_length=64, blank=True)
    size = models.PositiveIntegerField(default=0)
    content_type = models.CharField(max_length=40, blank=True)
    revision = models.PositiveIntegerField(default=1)

class SavedReportSource(models.Model):
    record = models.ForeignKey(WorkbookQARecord,on_delete=models.PROTECT,related_name='report_sources')
    relative_path = models.CharField(max_length=400,unique=True)
    sha256 = models.CharField(max_length=64)
    size = models.PositiveIntegerField()
    catalog = models.JSONField()
    payload = models.JSONField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)

class UserPreference(models.Model):
    background_motion = models.BooleanField(default=True)
    user = models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='qa_preferences')
    theme = models.CharField(max_length=10,default='charcoal',choices=[('silver','White / silver'),('creme','Crème'),('charcoal','Dark charcoal')])
