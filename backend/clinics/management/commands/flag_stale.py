from django.core.management.base import BaseCommand
from django.utils import timezone
from clinics.models import Clinic


class Command(BaseCommand):
    help = "Flag approved clinics not updated in 90+ days as needs_review"

    def handle(self, *args, **options):
        threshold = timezone.now() - timezone.timedelta(days=90)
        updated = Clinic.objects.filter(
            status=Clinic.STATUS_APPROVED,
            updated_at__lt=threshold,
        ).update(status=Clinic.STATUS_NEEDS_REVIEW)
        self.stdout.write(self.style.SUCCESS(f"Flagged {updated} clinics as needs_review"))
