from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.clinics.models import ClinicPublished


class Command(BaseCommand):
    help = "Deactivate ClinicPublished records not reviewed in 90+ days for re-review"

    def handle(self, *args, **options):
        threshold = timezone.now() - timedelta(days=90)
        updated = ClinicPublished.objects.filter(
            is_active=True,
            published_at__lt=threshold,
        ).update(is_active=False)
        self.stdout.write(self.style.SUCCESS(f"Flagged {updated} stale clinics as inactive"))
