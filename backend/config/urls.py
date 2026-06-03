from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse

from apps.clinics.views import PublicClinicSubmissionView, TestTypeListView


def api_index(request):
    return JsonResponse({
        'service': 'Reference-Free Health API',
        'status': 'ok',
        'routes': {
            'clinics': '/api/clinics/',
            'test_types': '/api/test-types/',
            'submit': '/api/submit/',
            'admin': '/admin/',
            'health': '/health/',
        },
    })


def healthcheck(request):
    return JsonResponse({'status': 'ok'})

urlpatterns = [
    path('', api_index, name='api-index'),
    path('health/', healthcheck, name='healthcheck'),
    path('admin/', admin.site.urls),
    path('api/test-types/', TestTypeListView.as_view()),
    path('api/submit/', PublicClinicSubmissionView.as_view()),
    path('api/auth/',    include('apps.accounts.urls')),
    path('api/clinics/', include('apps.clinics.urls')),
    path('api/admin/',   include('apps.clinics.admin_urls')),
    path('api/scraper/', include('apps.scraper.urls')),
    path('api/saved/',   include('apps.saved.urls')),
]
