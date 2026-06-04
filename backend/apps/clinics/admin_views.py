import re
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.accounts.permissions import IsAdminUser
from .models import ClinicPublished, ClinicRaw, ScrapeJob
from .serializers import ClinicRawAdminSerializer, ClinicRawCreateSerializer, ScrapeJobSerializer


def _parse_price(price_raw: str):
    if not price_raw:
        return None
    nums = re.findall(r'\d+(?:\.\d{1,2})?', price_raw)
    return float(nums[0]) if nums else None


class PendingListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class   = ClinicRawAdminSerializer

    def get_queryset(self):
        return ClinicRaw.objects.filter(status='pending')


class AcceptedListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class   = ClinicRawAdminSerializer

    def get_queryset(self):
        return ClinicRaw.objects.filter(status='accepted')


class RejectedListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class   = ClinicRawAdminSerializer

    def get_queryset(self):
        return ClinicRaw.objects.filter(status='rejected')


class ManualCreateView(generics.CreateAPIView):
    permission_classes = [IsAdminUser]
    serializer_class   = ClinicRawCreateSerializer


class ClinicRawDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAdminUser]
    serializer_class   = ClinicRawAdminSerializer
    queryset           = ClinicRaw.objects.all()
    http_method_names  = ['get', 'patch']


class AcceptView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        raw = get_object_or_404(ClinicRaw, pk=pk)
        raw.status      = 'accepted'
        raw.reviewed_by = request.user
        raw.reviewed_at = timezone.now()
        raw.save()
        ClinicPublished.objects.update_or_create(
            raw=raw,
            defaults={
                'clinic_name':          raw.clinic_name,
                'country':              raw.country,
                'region':               raw.region,
                'city':                 raw.city,
                'address':              raw.address,
                'lat':                  raw.lat,
                'lng':                  raw.lng,
                'test_type':            raw.test_type,
                'price':                raw.price_raw,
                'price_cad':            _parse_price(raw.price_raw),
                'policy':               raw.policy_raw,
                'url':                  raw.url,
                'path':                 raw.path,
                'restrictions_json':    raw.restrictions_json,
                'home_visit':           raw.home_visit,
                'consult_wait_minutes': raw.consult_wait_minutes,
                'results_hours':        raw.results_hours,
                'insurance_coverage':   raw.insurance_coverage,
                'notes_en':             raw.notes_en,
                'notes_fr':             raw.notes_fr,
                'notes_zh':             raw.notes_zh,
                'is_active':            True,
            },
        )
        return Response({'status': 'accepted'})


class RejectView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        raw = get_object_or_404(ClinicRaw, pk=pk)
        raw.status           = 'rejected'
        raw.reviewed_by      = request.user
        raw.reviewed_at      = timezone.now()
        raw.rejection_reason = request.data.get('rejection_reason', '')
        raw.save()
        return Response({'status': 'rejected'})


class ScrapeJobListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class   = ScrapeJobSerializer
    queryset           = ScrapeJob.objects.all()
