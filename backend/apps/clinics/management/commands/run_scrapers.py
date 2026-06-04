from django.core.management.base import BaseCommand
from apps.scraper.tasks import run_scrape_job


class Command(BaseCommand):
    help = "Trigger a manual scraper run synchronously"

    def handle(self, *args, **options):
        self.stdout.write("Starting scraper run...")
        run_scrape_job.apply(kwargs={"triggered_by": "manual"})
        self.stdout.write(self.style.SUCCESS("Scraper run complete. Check the ScrapeJob admin for results."))
