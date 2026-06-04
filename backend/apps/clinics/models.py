import uuid
from django.db import models
from apps.accounts.models import User

PATH_CHOICES = [(1, 'Direct'), (2, 'Virtual Consult'), (3, 'Out-of-Province')]


class ScrapeJob(models.Model):
    STATUS = [('running', 'Running'), ('done', 'Done'), ('error', 'Error')]

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    triggered_by = models.CharField(max_length=20, default='cron')
    status       = models.CharField(max_length=10, choices=STATUS, default='running')
    new_urls     = models.IntegerField(default=0)
    error_msg    = models.TextField(blank=True)
    started_at   = models.DateTimeField(auto_now_add=True)
    finished_at  = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f'{self.triggered_by} @ {self.started_at:%Y-%m-%d %H:%M} — {self.status}'


class ClinicRaw(models.Model):
    SOURCE = [('scraper', 'Scraper'), ('manual', 'Manual')]
    STATUS = [('pending', 'Pending'), ('accepted', 'Accepted'), ('rejected', 'Rejected')]

    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job         = models.ForeignKey(ScrapeJob, null=True, blank=True, on_delete=models.SET_NULL)
    source      = models.CharField(max_length=10, choices=SOURCE, default='scraper')
    status      = models.CharField(max_length=10, choices=STATUS, default='pending')

    clinic_name = models.CharField(max_length=300)
    country     = models.CharField(max_length=2)
    region      = models.CharField(max_length=100)
    city        = models.CharField(max_length=100)
    address     = models.CharField(max_length=300, blank=True)
    lat         = models.FloatField(null=True, blank=True)
    lng         = models.FloatField(null=True, blank=True)
    test_type   = models.CharField(max_length=200)
    price_raw   = models.CharField(max_length=200, blank=True)
    policy_raw  = models.TextField(blank=True)
    url         = models.URLField(max_length=500, blank=True)
    path                 = models.IntegerField(null=True, blank=True, choices=PATH_CHOICES)
    restrictions_json    = models.JSONField(default=list, blank=True)
    home_visit           = models.BooleanField(default=False)
    consult_wait_minutes = models.IntegerField(null=True, blank=True)
    results_hours        = models.IntegerField(null=True, blank=True)
    insurance_coverage   = models.CharField(max_length=200, blank=True)
    notes_en             = models.TextField(blank=True)
    notes_fr             = models.TextField(blank=True)
    notes_zh             = models.TextField(blank=True)
    admin_notes          = models.TextField(blank=True)
    rejection_reason     = models.TextField(blank=True)

    scraped_at  = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-scraped_at']

    def __str__(self):
        return f'{self.clinic_name} ({self.city}, {self.country}) — {self.status}'


class ClinicPublished(models.Model):
    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    raw         = models.OneToOneField(ClinicRaw, on_delete=models.CASCADE)
    clinic_name = models.CharField(max_length=300)
    country     = models.CharField(max_length=2)
    region      = models.CharField(max_length=100)
    city        = models.CharField(max_length=100)
    address     = models.CharField(max_length=300, blank=True)
    lat         = models.FloatField(null=True, blank=True)
    lng         = models.FloatField(null=True, blank=True)
    test_type   = models.CharField(max_length=200)
    price                = models.CharField(max_length=200, blank=True)
    price_cad            = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    policy               = models.TextField(blank=True)
    url                  = models.URLField(max_length=500, blank=True)
    path                 = models.IntegerField(null=True, blank=True, choices=PATH_CHOICES)
    restrictions_json    = models.JSONField(default=list, blank=True)
    home_visit           = models.BooleanField(default=False)
    consult_wait_minutes = models.IntegerField(null=True, blank=True)
    results_hours        = models.IntegerField(null=True, blank=True)
    insurance_coverage   = models.CharField(max_length=200, blank=True)
    notes_en             = models.TextField(blank=True)
    notes_fr             = models.TextField(blank=True)
    notes_zh             = models.TextField(blank=True)
    is_active            = models.BooleanField(default=True)
    published_at         = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['country', 'city', 'clinic_name']

    def __str__(self):
        return f'{self.clinic_name} ({self.city}, {self.country})'


class SavedClinic(models.Model):
    id       = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user     = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved')
    clinic   = models.ForeignKey(ClinicPublished, on_delete=models.CASCADE)
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'clinic')

    def __str__(self):
        return f'{self.user.email} → {self.clinic.clinic_name}'
