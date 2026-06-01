import importlib
import pkgutil
from django.core.management.base import BaseCommand
from scraper.base import BaseClinicScraper
import scraper.sources as sources_pkg


class Command(BaseCommand):
    help = "Run all scrapers and queue new clinics as pending"

    def handle(self, *args, **options):
        total_created = 0
        total_skipped = 0

        for finder, name, ispkg in pkgutil.iter_modules(sources_pkg.__path__):
            module = importlib.import_module(f"scraper.sources.{name}")
            for attr in dir(module):
                cls = getattr(module, attr)
                if (
                    isinstance(cls, type)
                    and issubclass(cls, BaseClinicScraper)
                    and cls is not BaseClinicScraper
                ):
                    scraper = cls()
                    self.stdout.write(f"Running scraper: {cls.__name__}")
                    created, skipped = scraper.save_to_db()
                    total_created += created
                    total_skipped += skipped
                    self.stdout.write(f"  → {created} new, {skipped} skipped")

        self.stdout.write(self.style.SUCCESS(
            f"Done. Total new clinics queued: {total_created}, skipped: {total_skipped}"
        ))
