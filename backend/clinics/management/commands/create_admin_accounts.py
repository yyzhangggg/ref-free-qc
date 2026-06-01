from django.contrib.auth.models import User, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand
from clinics.models import Clinic, ClinicTest
from submissions.models import PublicSubmission


class Command(BaseCommand):
    help = "Create admin accounts (safe to re-run)"

    def add_arguments(self, parser):
        parser.add_argument("--admin1-email", required=True)
        parser.add_argument("--admin1-password", required=True)
        parser.add_argument("--admin2-email", required=True)
        parser.add_argument("--admin2-password", required=True)

    def handle(self, *args, **options):
        admin1, created = User.objects.get_or_create(
            username=options["admin1_email"],
            defaults={"email": options["admin1_email"], "is_staff": True, "is_superuser": True},
        )
        if created or not admin1.is_superuser:
            admin1.set_password(options["admin1_password"])
            admin1.is_staff = True
            admin1.is_superuser = True
            admin1.save()
            self.stdout.write(self.style.SUCCESS(f"Admin 1 (superuser) created: {admin1.username}"))
        else:
            self.stdout.write(f"Admin 1 already exists: {admin1.username}")

        admin2, created = User.objects.get_or_create(
            username=options["admin2_email"],
            defaults={"email": options["admin2_email"], "is_staff": True, "is_superuser": False},
        )
        if created:
            admin2.set_password(options["admin2_password"])
            admin2.save()

        staff_permissions = []
        for model_cls in [Clinic, ClinicTest, PublicSubmission]:
            ct = ContentType.objects.get_for_model(model_cls)
            for action in ["view", "change"]:
                perm = Permission.objects.get(content_type=ct, codename=f"{action}_{model_cls._meta.model_name}")
                staff_permissions.append(perm)
            add_perm = Permission.objects.get(content_type=ct, codename=f"add_{model_cls._meta.model_name}")
            staff_permissions.append(add_perm)

        admin2.user_permissions.set(staff_permissions)
        admin2.is_superuser = False
        admin2.is_staff = True
        admin2.save()
        self.stdout.write(self.style.SUCCESS(f"Admin 2 (staff) created/updated: {admin2.username}"))
