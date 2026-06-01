from django.contrib import admin
from django.utils import timezone
from .models import PublicSubmission
from clinics.models import Clinic


@admin.register(PublicSubmission)
class PublicSubmissionAdmin(admin.ModelAdmin):
    list_display = ("clinic_name", "submitter_name", "status", "created_at", "reviewed_by")
    list_filter = ("status",)
    search_fields = ("clinic_name", "submitter_name", "submitter_email")
    readonly_fields = ("created_at", "updated_at", "reviewed_by", "converted_to")
    actions = ["convert_to_clinic", "reject_submissions"]

    @admin.action(description="Convert to clinic (status=pending)")
    def convert_to_clinic(self, request, queryset):
        for sub in queryset.filter(status=PublicSubmission.STATUS_NEW):
            clinic = Clinic.objects.create(
                name=sub.clinic_name,
                address=sub.address or "",
                city="",
                phone=sub.phone or "",
                website=sub.website or "",
                source_url=sub.source_url or sub.website or "https://unknown",
                submitted_at=timezone.now(),
                status=Clinic.STATUS_PENDING,
            )
            sub.status = PublicSubmission.STATUS_CONVERTED
            sub.reviewed_by = request.user
            sub.converted_to = clinic
            sub.save()

    @admin.action(description="Reject selected submissions")
    def reject_submissions(self, request, queryset):
        queryset.update(status=PublicSubmission.STATUS_REJECTED, reviewed_by=request.user)
