from rest_framework import generics
from rest_framework.permissions import AllowAny
from .models import ClinicPublished
from .serializers import ClinicPublishedSerializer


class ClinicListView(generics.ListAPIView):
    serializer_class  = ClinicPublishedSerializer
    permission_classes = [AllowAny]
    filterset_fields  = ['country', 'city', 'region', 'test_type']
    search_fields     = ['clinic_name', 'test_type', 'city']
    ordering_fields   = ['city', 'clinic_name', 'published_at']

    def get_queryset(self):
        return ClinicPublished.objects.filter(is_active=True)


class ClinicDetailView(generics.RetrieveAPIView):
    serializer_class  = ClinicPublishedSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return ClinicPublished.objects.filter(is_active=True)
