from rest_framework.response import Response
from rest_framework.views import APIView
from apps.accounts.permissions import IsAdminUser
from .tasks import run_scrape_job


class TriggerScrapeView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        task = run_scrape_job.delay(triggered_by='manual')
        return Response({'task_id': task.id, 'status': 'queued'})
