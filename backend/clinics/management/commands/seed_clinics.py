import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from clinics.models import Clinic, ClinicTest, TestType

# Normalise lab name typos before any lookups
LAB_NAME_FIXES = {
    "Mayo Clinic Laboratories Laboratories": "Mayo Clinic Laboratories",
}

CITY_MAP = {
    "Mayo Clinic Laboratories": "Rochester",
    "ReligenDx": "Plymouth Meeting",
    "Dynacare": "Brampton",
    "Precision Epigenomics": "Tucson",
    "Armin Labs": "Augsburg",
}

# 2-char codes; US states are already 2 chars, Bavaria → BY (ISO 3166-2:DE-BY)
PROVINCE_OVERRIDE = {
    "Armin Labs": "BY",
}


def parse_price(raw: str):
    """Return (Decimal|None, str notes)."""
    raw = raw.strip()
    if not raw or "contact" in raw.lower() or "询价" in raw:
        return None, raw
    try:
        return Decimal(raw.replace("$", "").replace(",", "")), ""
    except InvalidOperation:
        return None, raw


class Command(BaseCommand):
    help = "Seed initial clinic data from init-seeds.csv (idempotent)"

    def add_arguments(self, parser):
        # Default: CSV sits at the repo root, one level above backend/
        default_csv = Path(__file__).resolve().parents[4] / "init-seeds.csv"
        parser.add_argument("--csv", default=str(default_csv), help="Path to seed CSV")
        parser.add_argument(
            "--status",
            default="approved",
            choices=["pending", "approved"],
            help="Clinic status to assign (default: approved)",
        )

    def handle(self, *args, **options):
        csv_path = Path(options["csv"])
        if not csv_path.exists():
            self.stderr.write(self.style.ERROR(f"CSV not found: {csv_path}"))
            return

        with open(csv_path, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))

        self.stdout.write(f"Loaded {len(rows)} rows from {csv_path.name}")

        # Normalise lab names and collect best URL per lab
        for row in rows:
            lab = row["实验室 (Lab)"].strip()
            row["_lab"] = LAB_NAME_FIXES.get(lab, lab)

        lab_url: dict[str, str] = {}
        for row in rows:
            lab = row["_lab"]
            url = row["URL"].strip()
            if url and lab not in lab_url:
                lab_url[lab] = url

        # --- Clinics ---
        clinic_cache: dict[str, Clinic] = {}
        c_created = c_exist = 0
        for lab_name, url in lab_url.items():
            first = next(r for r in rows if r["_lab"] == lab_name)
            address = first["Address"].strip()
            city = CITY_MAP.get(lab_name, "")
            province_raw = first["Province"].strip()
            province = PROVINCE_OVERRIDE.get(lab_name, province_raw[:2])

            clinic, created = Clinic.objects.get_or_create(
                source_url=url,
                defaults={
                    "name": lab_name,
                    "address": address,
                    "city": city,
                    "province": province,
                    "website": url,
                    "status": options["status"],
                },
            )
            clinic_cache[lab_name] = clinic
            if created:
                c_created += 1
            else:
                c_exist += 1

        self.stdout.write(f"Clinics  — created: {c_created}  already existed: {c_exist}")

        # --- TestTypes + ClinicTests ---
        tt_created = tt_exist = ct_created = ct_exist = ct_skip = 0

        for row in rows:
            lab_name = row["_lab"]
            if lab_name not in clinic_cache:
                self.stderr.write(f"  skip: no clinic for '{lab_name}'")
                ct_skip += 1
                continue

            clinic = clinic_cache[lab_name]
            test_name = row["检测名称 (Test Name)"].strip()
            category = row["类别 (Category)"].strip()
            price_raw = row["价格 (Price CAD)"].strip()
            turnaround = row["报告周期 (Turnaround)"].strip()
            special_prep = row["Special Preparation"].strip()
            url = row["URL"].strip() or clinic.source_url

            # TestType — slug from test name, truncated to 50 chars
            slug = slugify(test_name)[:50]
            test_type, created = TestType.objects.get_or_create(
                slug=slug,
                defaults={"name": test_name[:120], "description": category},
            )
            if created:
                tt_created += 1
            else:
                tt_exist += 1

            # ClinicTest
            price_cad, price_note = parse_price(price_raw)
            notes_parts = [
                p for p in [price_note, turnaround, special_prep]
                if p and p != "Check specific test page."
            ]
            price_notes = "; ".join(notes_parts)[:255]

            _, created = ClinicTest.objects.get_or_create(
                clinic=clinic,
                test_type=test_type,
                defaults={
                    "price_cad": price_cad,
                    "price_notes": price_notes,
                    "requires_referral": False,
                    "source_url": url,
                },
            )
            if created:
                ct_created += 1
            else:
                ct_exist += 1

        self.stdout.write(f"TestTypes — created: {tt_created}  already existed: {tt_exist}")
        self.stdout.write(f"ClinicTests — created: {ct_created}  already existed: {ct_exist}  skipped: {ct_skip}")
        self.stdout.write(self.style.SUCCESS("Done."))
