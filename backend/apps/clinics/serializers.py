from rest_framework import serializers
from .models import ClinicPublished, ClinicRaw, ScrapeJob


class ClinicPublishedSerializer(serializers.ModelSerializer):
    class Meta:
        model  = ClinicPublished
        fields = [
            'id', 'clinic_name', 'country', 'region', 'city',
            'address', 'lat', 'lng', 'test_type', 'price',
            'policy', 'url', 'published_at',
        ]


class ClinicRawAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model  = ClinicRaw
        fields = '__all__'
        read_only_fields = ['id', 'job', 'source', 'scraped_at', 'reviewed_by', 'reviewed_at']


class ClinicRawCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = ClinicRaw
        fields = [
            'clinic_name', 'country', 'region', 'city', 'address',
            'test_type', 'price_raw', 'policy_raw', 'url', 'admin_notes',
        ]

    def create(self, validated_data):
        return ClinicRaw.objects.create(
            source='manual',
            status='pending',
            **validated_data,
        )


class ScrapeJobSerializer(serializers.ModelSerializer):
    class Meta:
        model  = ScrapeJob
        fields = '__all__'
