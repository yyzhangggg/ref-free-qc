from django.contrib import admin
from .models import ClinicPublished, ClinicRaw, SavedClinic, ScrapeJob


@admin.register(ScrapeJob)
class ScrapeJobAdmin(admin.ModelAdmin):
    list_display  = ['id', 'triggered_by', 'status', 'new_urls', 'started_at', 'finished_at']
    list_filter   = ['status', 'triggered_by']
    readonly_fields = ['id', 'started_at']


@admin.register(ClinicRaw)
class ClinicRawAdmin(admin.ModelAdmin):
    list_display  = ['clinic_name', 'city', 'country', 'category', 'requires_referral', 'status', 'source', 'scraped_at']
    list_filter   = ['status', 'source', 'category', 'requires_referral', 'country']
    search_fields = ['clinic_name', 'city', 'address']
    readonly_fields = ['id', 'job', 'scraped_at', 'reviewed_by', 'reviewed_at']


@admin.register(ClinicPublished)
class ClinicPublishedAdmin(admin.ModelAdmin):
    list_display  = ['clinic_name', 'city', 'country', 'test_type', 'category', 'requires_referral', 'price_cad', 'is_active', 'published_at']
    list_filter   = ['category', 'requires_referral', 'country', 'is_active']
    search_fields = ['clinic_name', 'city']
    readonly_fields = ['id', 'raw', 'published_at']


@admin.register(SavedClinic)
class SavedClinicAdmin(admin.ModelAdmin):
    list_display  = ['user', 'clinic', 'saved_at']
    readonly_fields = ['id', 'saved_at']
