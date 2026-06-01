from django.db.models import Q
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from analytics.models import ApiEvent
from .models import Clinic, TestType
from .serializers import ClinicListSerializer, ClinicDetailSerializer, TestTypeSerializer


def _log_event(event_type, **kwargs):
    try:
        ApiEvent.objects.create(event_type=event_type, **kwargs)
    except Exception:
        pass


class ClinicListView(generics.ListAPIView):
    serializer_class = ClinicListSerializer

    def get_queryset(self):
        qs = Clinic.objects.filter(status=Clinic.STATUS_APPROVED)
        q = self.request.query_params.get("search", "")
        city = self.request.query_params.get("city", "")
        test_type = self.request.query_params.get("test_type", "")
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(address__icontains=q))
        if city:
            qs = qs.filter(city__icontains=city)
        if test_type:
            qs = qs.filter(clinic_tests__test_type__slug=test_type, clinic_tests__requires_referral=False).distinct()
        province = self.request.query_params.get("province", "")
        if province:
            qs = qs.filter(province__iexact=province)
        min_price = self.request.query_params.get("min_price", "")
        max_price = self.request.query_params.get("max_price", "")
        if min_price:
            qs = qs.filter(clinic_tests__price_cad__gte=min_price, clinic_tests__requires_referral=False).distinct()
        if max_price:
            qs = qs.filter(clinic_tests__price_cad__lte=max_price, clinic_tests__requires_referral=False).distinct()
        return qs

    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        lang = request.headers.get("Accept-Language", "")[:5]
        _log_event(
            ApiEvent.EVENT_SEARCH,
            search_query=request.query_params.get("search", ""),
            city_filter=request.query_params.get("city", ""),
            test_filter=request.query_params.get("test_type", ""),
            results_count=response.data.get("count") if isinstance(response.data, dict) else len(response.data),
            lang=lang,
        )
        return response


class ClinicDetailView(generics.RetrieveAPIView):
    serializer_class = ClinicDetailSerializer
    queryset = Clinic.objects.filter(status=Clinic.STATUS_APPROVED)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        lang = request.headers.get("Accept-Language", "")[:5]
        _log_event(
            ApiEvent.EVENT_CLINIC_VIEW,
            clinic_id=instance.id,
            clinic_name=instance.name,
            lang=lang,
        )
        return super().retrieve(request, *args, **kwargs)


class TestTypeListView(generics.ListAPIView):
    serializer_class = TestTypeSerializer
    queryset = TestType.objects.all()


@api_view(["GET"])
@permission_classes([IsAdminUser])
def analytics_view(request):
    from datetime import timedelta
    from django.db.models import Count

    since = timezone.now() - timedelta(days=30)
    events = ApiEvent.objects.filter(created_at__gte=since)

    totals = {
        "searches": events.filter(event_type=ApiEvent.EVENT_SEARCH).count(),
        "clinic_views": events.filter(event_type=ApiEvent.EVENT_CLINIC_VIEW).count(),
        "submissions": events.filter(event_type=ApiEvent.EVENT_SUBMIT_FORM).count(),
    }

    top_searches = (
        events.filter(event_type=ApiEvent.EVENT_SEARCH)
        .exclude(search_query="")
        .values("search_query")
        .annotate(count=Count("id"))
        .order_by("-count")[:10]
    )

    top_clinics = (
        events.filter(event_type=ApiEvent.EVENT_CLINIC_VIEW)
        .values("clinic_id", "clinic_name")
        .annotate(count=Count("id"))
        .order_by("-count")[:10]
    )

    from .models import Clinic
    live_count = Clinic.objects.filter(status=Clinic.STATUS_APPROVED).count()
    pending_count = Clinic.objects.filter(status=Clinic.STATUS_PENDING).count()

    return Response({
        "totals": totals,
        "top_searches": list(top_searches),
        "top_clinics": list(top_clinics),
        "clinic_counts": {"live": live_count, "pending": pending_count},
    })
