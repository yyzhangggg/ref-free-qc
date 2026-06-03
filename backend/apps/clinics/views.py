import django_filters
from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .models import ClinicPublished
from .serializers import (
    ClinicPublishedSerializer,
    PublicClinicSubmissionSerializer,
    TestTypeSerializer,
)


class ClinicFilter(django_filters.FilterSet):
    city     = django_filters.CharFilter(lookup_expr='icontains')
    province = django_filters.CharFilter(field_name='region', lookup_expr='iexact')
    country  = django_filters.CharFilter(lookup_expr='iexact')
    test_type = django_filters.CharFilter(lookup_expr='iexact')

    class Meta:
        model  = ClinicPublished
        fields = ['city', 'country', 'province', 'test_type']


class ClinicListView(generics.ListAPIView):
    serializer_class   = ClinicPublishedSerializer
    permission_classes = [AllowAny]
    filterset_class    = ClinicFilter
    search_fields      = ['clinic_name', 'test_type', 'city']
    ordering_fields    = ['city', 'clinic_name', 'published_at']

    def get_queryset(self):
        return ClinicPublished.objects.filter(is_active=True)


class ClinicDetailView(generics.RetrieveAPIView):
    serializer_class  = ClinicPublishedSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return ClinicPublished.objects.filter(is_active=True)


class TestTypeListView(generics.ListAPIView):
    serializer_class = TestTypeSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def list(self, request, *args, **kwargs):
        names = (
            ClinicPublished.objects
            .filter(is_active=True)
            .exclude(test_type='')
            .values_list('test_type', flat=True)
            .distinct()
            .order_by('test_type')
        )
        serializer = self.get_serializer(
            [{'slug': name, 'name': name} for name in names],
            many=True,
        )
        return Response(serializer.data)


class PublicClinicSubmissionView(generics.CreateAPIView):
    serializer_class = PublicClinicSubmissionSerializer
    permission_classes = [AllowAny]
