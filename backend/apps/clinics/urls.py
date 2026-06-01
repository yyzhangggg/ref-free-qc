from django.urls import path
from .views import ClinicDetailView, ClinicListView

urlpatterns = [
    path('',           ClinicListView.as_view()),
    path('<uuid:pk>/', ClinicDetailView.as_view()),
]
