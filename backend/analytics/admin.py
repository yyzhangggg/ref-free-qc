from django.contrib import admin
from .models import ApiEvent


@admin.register(ApiEvent)
class ApiEventAdmin(admin.ModelAdmin):
    list_display = ("event_type", "search_query", "city_filter", "test_filter", "results_count", "lang", "created_at")
    list_filter = ("event_type", "lang")
    readonly_fields = (
        "event_type", "created_at", "search_query", "city_filter",
        "test_filter", "results_count", "clinic_id", "clinic_name", "lang",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
