from django.urls import path
from .views import SavedListView, SavedToggleView

urlpatterns = [
    path('',           SavedListView.as_view()),
    path('<uuid:pk>/', SavedToggleView.as_view()),
]
