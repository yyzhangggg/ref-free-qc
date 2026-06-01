import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.dev')

app = Celery('clinicfinder')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    'scrape-every-2-weeks': {
        'task': 'apps.scraper.tasks.run_scrape_job',
        'schedule': crontab(hour=2, minute=0, day_of_week=1),
        'kwargs': {'triggered_by': 'cron'},
        'options': {'expires': 3600},
    },
}
