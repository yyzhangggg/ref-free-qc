from django.db import models


class ApiEvent(models.Model):
    EVENT_SEARCH = "search"
    EVENT_CLINIC_VIEW = "clinic_view"
    EVENT_SUBMIT_FORM = "submit_form"
    EVENT_CHOICES = [
        (EVENT_SEARCH, "Search"),
        (EVENT_CLINIC_VIEW, "Clinic View"),
        (EVENT_SUBMIT_FORM, "Submit Form"),
    ]

    event_type = models.CharField(max_length=20, choices=EVENT_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    search_query = models.CharField(max_length=255, blank=True)
    city_filter = models.CharField(max_length=100, blank=True)
    test_filter = models.CharField(max_length=100, blank=True)
    results_count = models.IntegerField(null=True, blank=True)
    clinic_id = models.IntegerField(null=True, blank=True)
    clinic_name = models.CharField(max_length=255, blank=True)
    lang = models.CharField(max_length=10, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.event_type} @ {self.created_at}"
