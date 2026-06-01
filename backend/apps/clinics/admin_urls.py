from django.urls import path
from .admin_views import (
    AcceptedListView,
    AcceptView,
    ClinicRawDetailView,
    ManualCreateView,
    PendingListView,
    RejectedListView,
    RejectView,
    ScrapeJobListView,
)

urlpatterns = [
    path('clinics/pending/',           PendingListView.as_view()),
    path('clinics/accepted/',          AcceptedListView.as_view()),
    path('clinics/rejected/',          RejectedListView.as_view()),
    path('clinics/manual/',            ManualCreateView.as_view()),
    path('clinics/<uuid:pk>/',         ClinicRawDetailView.as_view()),
    path('clinics/<uuid:pk>/accept/',  AcceptView.as_view()),
    path('clinics/<uuid:pk>/reject/',  RejectView.as_view()),
    path('jobs/',                      ScrapeJobListView.as_view()),
]
