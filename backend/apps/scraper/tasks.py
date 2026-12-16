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

        CLINICRAW_FIELDS = {
            'clinic_name', 'country', 'region', 'city', 'address',
            'test_type', 'price_raw', 'policy_raw', 'url',
            'requires_referral', 'path', 'home_visit', 'consult_wait_minutes', 'results_hours',
            'insurance_coverage', 'restrictions_json',
            'notes_en', 'notes_fr', 'notes_zh',
        }

        count = 0
        for url in new_urls:
            data = scrape_and_extract(url)
            if data:
                clean = {k: v for k, v in data.items() if k in CLINICRAW_FIELDS}
                clean['requires_referral'] = clean.get('requires_referral') is True
                ClinicRaw.objects.create(
                    job=job,
                    source='scraper',
                    status='pending',
                    **clean,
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
