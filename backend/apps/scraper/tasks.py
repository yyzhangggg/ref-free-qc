from celery import shared_task
from django.utils import timezone
from .search import search_clinic_urls
from .extractor import scrape_and_extract
from apps.clinics.models import ClinicRaw, ScrapeJob


@shared_task(bind=True, max_retries=2)
def run_scrape_job(self, triggered_by='cron'):
    job = ScrapeJob.objects.create(triggered_by=triggered_by, status='running')
    try:
        urls = search_clinic_urls()
        existing = set(ClinicRaw.objects.values_list('url', flat=True))
        new_urls = [u for u in urls if u not in existing]

        count = 0
        for url in new_urls:
            data = scrape_and_extract(url)
            if data:
                ClinicRaw.objects.create(
                    job=job,
                    source='scraper',
                    status='pending',
                    **data,
                )
                count += 1

        job.status      = 'done'
        job.new_urls    = count
        job.finished_at = timezone.now()
        job.save()
    except Exception as exc:
        job.status    = 'error'
        job.error_msg = str(exc)
        job.save()
        raise self.retry(exc=exc, countdown=60)
