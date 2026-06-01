from django.urls import path
from .views import ClinicListView, ClinicDetailView, TestTypeListView, analytics_view
from submissions.views import PublicSubmissionCreateView

urlpatterns = [
    path("clinics/", ClinicListView.as_view(), name="clinic-list"),
    path("clinics/<int:pk>/", ClinicDetailView.as_view(), name="clinic-detail"),
    path("test-types/", TestTypeListView.as_view(), name="test-type-list"),
    path("submit/", PublicSubmissionCreateView.as_view(), name="submit"),
    path("admin/analytics/", analytics_view, name="analytics"),
]
