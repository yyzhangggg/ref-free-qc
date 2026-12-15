from rest_framework import serializers
from .models import ClinicPublished, ClinicRaw, ScrapeJob


class ClinicPublishedSerializer(serializers.ModelSerializer):
    min_price = serializers.SerializerMethodField()
    tests = serializers.SerializerMethodField()

    class Meta:
        model  = ClinicPublished
        fields = [
            'id', 'clinic_name', 'country', 'region', 'city',
            'address', 'lat', 'lng', 'test_type', 'category', 'requires_referral',
            'price', 'price_cad',
            'policy', 'url', 'path', 'home_visit', 'consult_wait_minutes',
            'results_hours', 'insurance_coverage', 'restrictions_json',
            'notes_en', 'notes_fr', 'notes_zh', 'published_at',
            'min_price', 'tests',
        ]

    def get_min_price(self, obj):
        return float(obj.price_cad) if obj.price_cad is not None else None

    def get_tests(self, obj):
        if not obj.test_type:
            return []
        return [
            {
                'id': f'{obj.id}:test',
                'test_type': {'slug': obj.category, 'name': obj.test_type},
                'price_cad': float(obj.price_cad) if obj.price_cad is not None else None,
                'price_notes': obj.price,
                'requires_referral': obj.requires_referral,
            }
        ]


class TestTypeSerializer(serializers.Serializer):
    slug = serializers.CharField()
    name = serializers.CharField()


class PublicClinicSubmissionSerializer(serializers.Serializer):
    id = serializers.UUIDField(read_only=True)
    submitter_name = serializers.CharField(required=False, allow_blank=True, max_length=255)
    submitter_email = serializers.EmailField(required=False, allow_blank=True)
    clinic_name = serializers.CharField(max_length=300)
    address = serializers.CharField(required=False, allow_blank=True, max_length=300)
    website = serializers.URLField(required=False, allow_blank=True, max_length=500)
    phone = serializers.CharField(required=False, allow_blank=True, max_length=100)
    tests_offered = serializers.CharField(required=False, allow_blank=True)
    source_url = serializers.URLField(required=False, allow_blank=True, max_length=500)
    notes = serializers.CharField(required=False, allow_blank=True)

    def to_representation(self, instance):
        return {
            'id': instance.id,
            'status': instance.status,
            'clinic_name': instance.clinic_name,
        }

    def create(self, validated_data):
        submitter_name = validated_data.get('submitter_name', '')
        submitter_email = validated_data.get('submitter_email', '')
        phone = validated_data.get('phone', '')
        notes = validated_data.get('notes', '')

        admin_notes = '\n'.join(
            part for part in [
                f'Submitter name: {submitter_name}' if submitter_name else '',
                f'Submitter email: {submitter_email}' if submitter_email else '',
                f'Phone: {phone}' if phone else '',
                notes,
            ] if part
        )

        return ClinicRaw.objects.create(
            source='manual',
            status='pending',
            clinic_name=validated_data['clinic_name'],
            country='CA',
            region='',
            city='',
            address=validated_data.get('address', ''),
            test_type=validated_data.get('tests_offered', '') or 'Unspecified',
            price_raw='',
            policy_raw='Public submission',
            url=validated_data.get('source_url') or validated_data.get('website', ''),
            admin_notes=admin_notes,
        )


class ClinicRawAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model  = ClinicRaw
        fields = '__all__'
        read_only_fields = ['id', 'job', 'source', 'scraped_at', 'reviewed_by', 'reviewed_at']

    def update(self, instance, validated_data):
        # A renamed test needs a fresh category unless the admin also picked one.
        if 'category' not in validated_data and validated_data.get('test_type', instance.test_type) != instance.test_type:
            validated_data['category'] = ''
        return super().update(instance, validated_data)


class ClinicRawCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = ClinicRaw
        fields = [
            'clinic_name', 'country', 'region', 'city', 'address',
            'test_type', 'category', 'requires_referral',
            'price_raw', 'policy_raw', 'url', 'admin_notes',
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
