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

CANONICAL_TEST_TYPES = [
    {'slug': 'blood',       'name': 'Blood Tests'},
    {'slug': 'thyroid',     'name': 'Thyroid Panel'},
    {'slug': 'sti',         'name': 'STI / Sexual Health'},
    {'slug': 'vitamin',     'name': 'Vitamin D'},
    {'slug': 'cholesterol', 'name': 'Cholesterol Panel'},
    {'slug': 'hormone',     'name': 'Hormone Panel'},
    {'slug': 'heavy',       'name': 'Heavy Metals'},
    {'slug': 'allergy',     'name': 'Food Allergy Panel'},
]


class ClinicFilter(django_filters.FilterSet):
    city      = django_filters.CharFilter(lookup_expr='icontains')
    province  = django_filters.CharFilter(field_name='region', lookup_expr='iexact')
    country   = django_filters.CharFilter(lookup_expr='iexact')
    test_type = django_filters.CharFilter(lookup_expr='icontains')
    path      = django_filters.NumberFilter()
    min_price = django_filters.NumberFilter(method='filter_min_price')
    max_price = django_filters.NumberFilter(method='filter_max_price')
    home_visit = django_filters.BooleanFilter()

    class Meta:
        model  = ClinicPublished
        fields = ['city', 'country', 'province', 'test_type', 'path', 'home_visit', 'min_price', 'max_price']

    def filter_min_price(self, queryset, name, value):
        return queryset.filter(price_cad__isnull=False, price_cad__gte=value)

    def filter_max_price(self, queryset, name, value):
        return queryset.filter(price_cad__isnull=False, price_cad__lte=value)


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
    serializer_class   = TestTypeSerializer
    permission_classes = [AllowAny]
    pagination_class   = None

    def list(self, request, *args, **kwargs):
        active = []
        for ct in CANONICAL_TEST_TYPES:
            if ClinicPublished.objects.filter(
                is_active=True,
                test_type__icontains=ct['slug'],
            ).exists():
                active.append(ct)
        return Response(active)


class PublicClinicSubmissionView(generics.CreateAPIView):
    serializer_class   = PublicClinicSubmissionSerializer
    permission_classes = [AllowAny]
