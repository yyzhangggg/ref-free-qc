from rest_framework import serializers
from .models import PublicSubmission


class PublicSubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PublicSubmission
        fields = (
            "id", "submitter_name", "submitter_email", "clinic_name",
            "address", "website", "phone", "tests_offered", "source_url", "notes",
        )

    def validate_clinic_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Clinic name is required.")
        return value
