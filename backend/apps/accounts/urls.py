from django.urls import path
from .views import AdminTokenView, MeView, RegisterView, TokenRefreshView, UserTokenView

urlpatterns = [
    path('token/',         UserTokenView.as_view()),
    path('token/refresh/', TokenRefreshView.as_view()),
    path('register/',      RegisterView.as_view()),
    path('admin/token/',   AdminTokenView.as_view()),
    path('me/',            MeView.as_view()),
]
