from django.urls import path
from .views import TriggerScrapeView

urlpatterns = [
    path('run/', TriggerScrapeView.as_view()),
]
