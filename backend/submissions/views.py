from rest_framework import generics, status
from rest_framework.response import Response
from analytics.models import ApiEvent
from .models import PublicSubmission
from .serializers import PublicSubmissionSerializer


class PublicSubmissionCreateView(generics.CreateAPIView):
    serializer_class = PublicSubmissionSerializer

    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        try:
            ApiEvent.objects.create(event_type=ApiEvent.EVENT_SUBMIT_FORM)
        except Exception:
            pass
        return response
