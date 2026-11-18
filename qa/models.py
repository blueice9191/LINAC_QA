from django.conf import settings
from django.db import models

class Site(models.Model):
    name = models.CharField(max_length=160)
    is_deleted = models.BooleanField(default=False)
    revision = models.PositiveIntegerField(default=1)
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='qa_sites')
    def __str__(self): return self.name

class Machine(models.Model):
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

class Instrument(models.Model):
    site = models.ForeignKey(Site, on_delete=models.PROTECT)
    kind = models.CharField(max_length=20, choices=[('chamber', 'Ion chamber'), ('electrometer', 'Electrometer')])
    name = models.CharField(max_length=160)
    serial = models.CharField(max_length=100)
    active = models.BooleanField(default=True)
    revision = models.PositiveIntegerField(default=1)
    def __str__(self): return f'{self.name} · {self.serial}'

class CalibrationVersion(models.Model):
    instrument = models.ForeignKey(Instrument, on_delete=models.PROTECT, related_name='calibrations')
    date = models.DateField()
    due_date = models.DateField(null=True,blank=True)
    coefficients = models.JSONField(default=dict)
    reason = models.TextField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f'{self.instrument.name} · {self.instrument.serial} · {self.date}'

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
