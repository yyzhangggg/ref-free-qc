from rest_framework import serializers
from .models import Clinic, ClinicTest, TestType


class TestTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestType
        fields = ("id", "slug", "name", "description")


class ClinicTestPublicSerializer(serializers.ModelSerializer):
    test_type = TestTypeSerializer(read_only=True)

    class Meta:
        model = ClinicTest
        fields = ("id", "test_type", "price_cad", "price_notes")


class ClinicListSerializer(serializers.ModelSerializer):
    test_count = serializers.SerializerMethodField()
    min_price = serializers.SerializerMethodField()
    tests = serializers.SerializerMethodField()

    class Meta:
        model = Clinic
        fields = ("id", "name", "city", "address", "postal_code", "latitude", "longitude",
                  "test_count", "min_price", "tests", "phone", "website")

    def get_test_count(self, obj):
        return obj.clinic_tests.filter(requires_referral=False).count()

    def get_min_price(self, obj):
        prices = obj.clinic_tests.filter(requires_referral=False, price_cad__isnull=False).values_list("price_cad", flat=True)
        return min(prices) if prices else None

    def get_tests(self, obj):
        tests = obj.clinic_tests.filter(requires_referral=False).select_related("test_type")[:3]
        return ClinicTestPublicSerializer(tests, many=True).data


class ClinicDetailSerializer(serializers.ModelSerializer):
    tests = serializers.SerializerMethodField()

    class Meta:
        model = Clinic
        fields = (
            "id", "name", "description", "address", "city", "postal_code", "province",
            "phone", "website", "email", "latitude", "longitude", "scraped_at", "submitted_at",
            "status", "reviewed_at", "tests",
        )

    def get_tests(self, obj):
        tests = obj.clinic_tests.filter(requires_referral=False).select_related("test_type")
        return ClinicTestPublicSerializer(tests, many=True).data
