import django_filters
from django.db.models import F, Q
from rest_framework.filters import OrderingFilter

from .models import ClinicPublished
from .normalize import CATEGORY_SLUGS, normalize_city, normalize_province


class ClinicFilter(django_filters.FilterSet):
    city       = django_filters.CharFilter(method='filter_city')
    province   = django_filters.CharFilter(method='filter_province')
    country    = django_filters.CharFilter(lookup_expr='iexact')
    test_type  = django_filters.CharFilter(method='filter_test_type')
    path       = django_filters.NumberFilter()
    min_price  = django_filters.NumberFilter(field_name='price_cad', lookup_expr='gte')
    max_price  = django_filters.NumberFilter(field_name='price_cad', lookup_expr='lte')
    home_visit = django_filters.BooleanFilter()

    class Meta:
        model  = ClinicPublished
        fields = ['city', 'country', 'province', 'test_type', 'path', 'home_visit', 'min_price', 'max_price']

    def filter_city(self, queryset, name, value):
        return queryset.filter(Q(city__icontains=value) | Q(city__iexact=normalize_city(value)))

    def filter_province(self, queryset, name, value):
        return queryset.filter(region__iexact=normalize_province(value))

    def filter_test_type(self, queryset, name, value):
        # Known slugs match the category exactly. Anything else is free text.
        slug = value.strip().lower()
        if slug in CATEGORY_SLUGS:
            return queryset.filter(category=slug)
        return queryset.filter(test_type__icontains=value)


class NullsLastOrderingFilter(OrderingFilter):
    """Keeps records without a value (e.g. no listed price) at the end."""

    def filter_queryset(self, request, queryset, view):
        ordering = self.get_ordering(request, queryset, view)
        if not ordering:
            return queryset
        terms = [
            F(field[1:]).desc(nulls_last=True) if field.startswith('-')
            else F(field).asc(nulls_last=True)
            for field in ordering
        ]
        return queryset.order_by(*terms, 'pk')  # pk keeps pages stable on ties
