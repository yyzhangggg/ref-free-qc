from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class TestType(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Clinic(models.Model):
    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"
    STATUS_NEEDS_REVIEW = "needs_review"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_APPROVED, "Approved"),
        (STATUS_REJECTED, "Rejected"),
        (STATUS_NEEDS_REVIEW, "Needs Review"),
    ]

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=10, blank=True)
    province = models.CharField(max_length=2, default="QC")
    phone = models.CharField(max_length=30, blank=True)
    website = models.URLField(blank=True)
    email = models.EmailField(blank=True)
    source_url = models.URLField()
    scraped_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    reviewed_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL, related_name="reviewed_clinics"
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)
    admin_notes = models.TextField(blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.status == self.STATUS_APPROVED and self.pk:
            stale_threshold = timezone.now() - timezone.timedelta(days=90)
            if self.updated_at and self.updated_at < stale_threshold:
                self.status = self.STATUS_NEEDS_REVIEW
        super().save(*args, **kwargs)


class ClinicTest(models.Model):
    clinic = models.ForeignKey(Clinic, on_delete=models.CASCADE, related_name="clinic_tests")
    test_type = models.ForeignKey(TestType, on_delete=models.CASCADE, related_name="clinic_tests")
    price_cad = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    price_notes = models.CharField(max_length=255, blank=True)
    requires_referral = models.BooleanField(default=False)
    source_url = models.URLField(blank=True)
    last_verified = models.DateField(null=True, blank=True)

    class Meta:
        unique_together = ("clinic", "test_type")

    def __str__(self):
        return f"{self.clinic.name} — {self.test_type.name}"
