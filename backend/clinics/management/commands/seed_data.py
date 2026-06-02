from django.core.management.base import BaseCommand
from django.core.management import call_command


class Command(BaseCommand):
    help = "Load test types and seed clinics into the database"

    def handle(self, *args, **options):
        self.stdout.write("Loading test types...")
        call_command("loaddata", "clinics/fixtures/test_types.json", verbosity=0)
        self.stdout.write(self.style.SUCCESS("  ✓ Test types loaded"))

        self.stdout.write("Loading seed clinics...")
        call_command("loaddata", "clinics/fixtures/seed_clinics.json", verbosity=0)
        self.stdout.write(self.style.SUCCESS("  ✓ Seed clinics loaded"))

        self.stdout.write(self.style.SUCCESS("Done. 6 clinics, 8 test types, 23 clinic-test entries."))
