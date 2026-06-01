from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.clinics.models import ClinicPublished, SavedClinic
from .serializers import SavedClinicSerializer


class SavedListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class   = SavedClinicSerializer

    def get_queryset(self):
        return SavedClinic.objects.filter(user=self.request.user).select_related('clinic')


class SavedToggleView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        clinic = get_object_or_404(ClinicPublished, pk=pk, is_active=True)
        saved, created = SavedClinic.objects.get_or_create(user=request.user, clinic=clinic)
        if not created:
            return Response({'saved': True, 'detail': 'Already saved.'})
        return Response({'saved': True}, status=status.HTTP_201_CREATED)

    def delete(self, request, pk):
        clinic = get_object_or_404(ClinicPublished, pk=pk)
        SavedClinic.objects.filter(user=request.user, clinic=clinic).delete()
        return Response({'saved': False})
