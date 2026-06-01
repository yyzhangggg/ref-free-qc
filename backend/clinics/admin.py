from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html
from .models import Clinic, ClinicTest, TestType


class ClinicTestInline(admin.TabularInline):
    model = ClinicTest
    extra = 0
    fields = ("test_type", "price_cad", "price_notes", "requires_referral", "last_verified")


@admin.register(Clinic)
class ClinicAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "status_badge", "test_count", "source_link", "scraped_at", "reviewed_by")
    list_filter = ("status", "city")
    search_fields = ("name", "address")
    inlines = [ClinicTestInline]
    readonly_fields = ("created_at", "updated_at", "reviewed_at", "reviewed_by")
    actions = ["approve_clinics", "reject_clinics", "flag_for_review"]

    fieldsets = (
        (None, {"fields": ("name", "name_en", "name_fr", "description", "description_en", "description_fr")}),
        ("Location", {"fields": ("address", "city", "postal_code", "province", "latitude", "longitude")}),
        ("Contact", {"fields": ("phone", "website", "email")}),
        ("Source", {"fields": ("source_url", "scraped_at", "submitted_at")}),
        ("Review", {"fields": ("status", "reviewed_by", "reviewed_at", "rejection_reason", "admin_notes")}),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )

    def status_badge(self, obj):
        colors = {
            "pending": "#f59e0b",
            "approved": "#10b981",
            "rejected": "#ef4444",
            "needs_review": "#6366f1",
        }
        color = colors.get(obj.status, "#6b7280")
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 8px;border-radius:4px;">{}</span>',
            color,
            obj.get_status_display(),
        )
    status_badge.short_description = "Status"

    def test_count(self, obj):
        return obj.clinic_tests.count()
    test_count.short_description = "Tests"

    def source_link(self, obj):
        if obj.source_url:
            return format_html('<a href="{}" target="_blank">Source</a>', obj.source_url)
        return "—"
    source_link.short_description = "Source"

    @admin.action(description="Approve selected clinics")
    def approve_clinics(self, request, queryset):
        now = timezone.now()
        queryset.update(status=Clinic.STATUS_APPROVED, reviewed_by=request.user, reviewed_at=now)

    @admin.action(description="Reject selected clinics")
    def reject_clinics(self, request, queryset):
        now = timezone.now()
        queryset.update(status=Clinic.STATUS_REJECTED, reviewed_by=request.user, reviewed_at=now)

    @admin.action(description="Flag for re-review")
    def flag_for_review(self, request, queryset):
        queryset.update(status=Clinic.STATUS_NEEDS_REVIEW)


@admin.register(TestType)
class TestTypeAdmin(admin.ModelAdmin):
    list_display = ("slug", "name")
    prepopulated_fields = {"slug": ("name",)}
