from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

User = get_user_model()


class Command(BaseCommand):
    help = "Create initial admin accounts (safe to re-run)"

    def add_arguments(self, parser):
        parser.add_argument("--admin1-email", required=True)
        parser.add_argument("--admin1-password", required=True)
        parser.add_argument("--admin2-email", required=True)
        parser.add_argument("--admin2-password", required=True)

    def handle(self, *args, **options):
        admin1, created = User.objects.get_or_create(
            email=options["admin1_email"],
            defaults={"is_staff": True, "is_superuser": True},
        )
        if created or not admin1.is_superuser:
            admin1.set_password(options["admin1_password"])
            admin1.is_staff = True
            admin1.is_superuser = True
            admin1.save()
            self.stdout.write(self.style.SUCCESS(f"Admin 1 (superuser) created: {admin1.email}"))
        else:
            self.stdout.write(f"Admin 1 already exists: {admin1.email}")

        admin2, created = User.objects.get_or_create(
            email=options["admin2_email"],
            defaults={"is_staff": True, "is_superuser": False},
        )
        if created:
            admin2.set_password(options["admin2_password"])
            admin2.is_staff = True
            admin2.is_superuser = False
            admin2.save()
            self.stdout.write(self.style.SUCCESS(f"Admin 2 (staff) created: {admin2.email}"))
        else:
            self.stdout.write(f"Admin 2 already exists: {admin2.email}")
