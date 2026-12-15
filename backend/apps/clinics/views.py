from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics
from rest_framework.filters import SearchFilter
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .filters import ClinicFilter, NullsLastOrderingFilter
from .models import ClinicPublished
from .normalize import CATEGORIES
from .serializers import (
    ClinicPublishedSerializer,
    PublicClinicSubmissionSerializer,
    TestTypeSerializer,
)

class ClinicListView(generics.ListAPIView):
    serializer_class   = ClinicPublishedSerializer
    permission_classes = [AllowAny]
    filter_backends    = [DjangoFilterBackend, SearchFilter, NullsLastOrderingFilter]
    filterset_class    = ClinicFilter
    search_fields      = ['clinic_name', 'test_type', 'city']
    ordering_fields    = ['city', 'clinic_name', 'published_at', 'price_cad']

    def get_queryset(self):
        # The site promises "no referral needed", so these never show up in results.
        return ClinicPublished.objects.filter(is_active=True, requires_referral=False)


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
        in_use = set(
            ClinicPublished.objects
            .filter(is_active=True, requires_referral=False)
            .order_by()
            .values_list('category', flat=True)
            .distinct()
        )
        active = [{'slug': slug, 'name': name} for slug, name in CATEGORIES if slug in in_use]
        return Response(active)


class PublicClinicSubmissionView(generics.CreateAPIView):
    serializer_class   = PublicClinicSubmissionSerializer
    permission_classes = [AllowAny]
