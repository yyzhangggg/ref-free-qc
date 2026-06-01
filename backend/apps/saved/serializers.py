from rest_framework import serializers
from apps.clinics.models import SavedClinic
from apps.clinics.serializers import ClinicPublishedSerializer


class SavedClinicSerializer(serializers.ModelSerializer):
    clinic = ClinicPublishedSerializer(read_only=True)

    class Meta:
        model  = SavedClinic
        fields = ['id', 'clinic', 'saved_at']
