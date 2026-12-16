import csv
from pathlib import Path

from django.core.management.base import BaseCommand

from apps.clinics.models import ClinicPublished, ClinicRaw

COUNTRY_MAP = {"USA": "US", "Canada": "CA", "Germany": "DE"}

LAB_CITY = {
    "Mayo Clinic Laboratories": "Rochester",
    "ReligenDx": "Plymouth Meeting",
    "Dynacare": "Brampton",
    "Precision Epigenomics": "Tucson",
    "Armin Labs": "Augsburg",
}

LAB_NAME_FIXES = {
    "Mayo Clinic Laboratories Laboratories": "Mayo Clinic Laboratories",
}

# ca.csv is malformed (all columns merged onto one line).
# Data extracted manually; all rows share:
#   clinic_name="AvoVita Tests", country="CA", region="Alberta",
#   city="Calgary", address="Calgary (In-home)"
# Columns: (test_name, lab, category, price_raw, turnaround, special_prep)
CA_ROWS = [
    ("Cystatin C with Estimated Glomerular Filtration Rate (eGFR)", "Mayo Clinic Laboratories", "Kidney, Liver & Pancreas", "$165.00", "2-4 days after shipping", "No special requirements listed"),
    ("FRAT (Folate Receptor Antibody) Test", "ReligenDx", "Immunology and Genetics", "$680.00", "Up to 70 days", "Physician requisition required — must be present at collection"),
    ("Harmony® Non-Invasive Prenatal Test (NIPT)", "Dynacare", "Prenatal & Genetic", "$399.00", "7-14 days", "Physician requisition required — must be present at collection; issued direct to physician"),
    ("PrecivityAD2 Alzheimers Disease Blood Test", "Mayo Clinic Laboratories", "Neurology", "$1,699.00", "14-17 days after shipping", "Evaluates amyloid beta 42/40 ratio and phosphorylated tau"),
    ("Testosterone, Total", "Mayo Clinic Laboratories", "Hormones", "$115.00", "3-10 days (Mon-Fri)", "No special requirements listed"),
    ("Vitamin D2 & D3 (25-OH)", "Mayo Clinic Laboratories", "Vitamins & Minerals", "$105.00", "7-9 days after shipping", "Measures both D2 and D3 forms"),
    ("Basic Metabolic Panel", "Mayo Clinic Laboratories", "Kidney, Liver & Pancreas", "$349.00", "3-5 days", "Non fasting; Must be booked for a Tuesday morning collection appointment"),
    ("Comprehensive Metabolic Panel", "Mayo Clinic Laboratories", "Kidney, Liver & Pancreas", "$499.00", "1-2 days after shipping", "Includes 14 tests; Must be booked for a Tuesday morning collection appointment"),
    ("Women's Hormone Panel", "Mayo Clinic Laboratories", "Hormones", "$699.00", "7-10 days after shipping", "Includes 12 tests (Cortisol, DHEA, Estradiol, FSH, Insulin, LH, Prolactin, Progesterone, SHBG, Testosterone, TSH, T4)"),
    ("Thyroid Function Panel", "Mayo Clinic Laboratories", "Thyroid", "$499.00", "3-10 days (Mon-Fri)", "Includes 6 tests (rT3, TSH, Total T3, Free T3, T4 Total & Free, Thyroid Autoantibodies Profile)"),
    ("Vitamin & Minerals- Essential Panel", "Mayo Clinic Laboratories", "Vitamins & Minerals", "$599.00", "3-7 days (Mon, Wed, Fri)", "Includes 8 tests (Ferritin, Iodine, Iron+TIBC, Magnesium, Selenium, Vitamin D, Vitamin B12 & Folate, Zinc)"),
    ("Vitamins & Minerals - Advanced Panel", "Mayo Clinic Laboratories", "Vitamins & Minerals", "$1,699.00", "3-10 days (Mon-Fri)", "Includes 16 tests; B-vitamin profile covers energy metabolism and methylation"),
    ("Long Covid / Vaccine Injury Panel", "Mayo Clinic Laboratories", "Other", "$999.00", "3-10 days (Mon-Fri)", "Includes 12 tests for persistent fatigue, brain fog, or lingering symptoms"),
    ("1,25-Dihydroxyvitamin D", "Mayo Clinic Laboratories", "Vitamins & Minerals", "$145.00", "3-7 days after shipping", "Measures active form of Vitamin D (Calcitriol)"),
    ("11-Desoxycortisol", "Mayo Clinic Laboratories", "Hormones", "Contact us", "6-15 days after shipping", "Handling: Frozen only; Specialized endocrinology test"),
    ("17-Hydroxyprogesterone", "Mayo Clinic Laboratories", "Hormones", "$135.00", "3-7 days after shipping", "Screening test for congenital adrenal hyperplasia (CAH)"),
    ("Amino Acids, Quantitative", "Mayo Clinic Laboratories", "Vitamins & Minerals", "$275.00", "3-5 days after shipping", "Fasted Test required; Handling: Frozen only"),
    ("Apolipoprotein A1 and B", "Mayo Clinic Laboratories", "Heart Health", "$189.00", "2-3 days", "Consider booking Cardiovascular Risk Marker Panel (CRMP1) for $299 instead"),
    ("Armin Labs FoodScreen Complete (270 Foods)", "Armin Labs", "Allergy & Sensitivity", "$850.00", "21-28 days after shipping", "Tests IgG4 antibody reactions to 270 foods; Issued direct to patient"),
    ("C-Peptide", "Mayo Clinic Laboratories", "Hormones", "$150.00", "2-4 days after shipping", "Fasted Test required; Handling: Frozen only"),
    ("Complete Blood Count", "Mayo Clinic Laboratories", "Infectious Disease", "$175.00", "2-3 days after shipping", "Must ship same day, book collection for TUESDAY ONLY"),
    ("Cortisol, Saliva", "Mayo Clinic Laboratories", "Hormones", "$155.00", "3-6 days", "Test kit pick up from AvoVita; Collection between 11pm and midnight"),
    ("Gastrin", "Mayo Clinic Laboratories", "Hormones", "$120.00", "3-10 days (Mon-Fri)", "Fasting: Yes — 12 hours required"),
    ("Intrinsic Factor Blocking Antibody", "Mayo Clinic Laboratories", "Autoimmune", "$149.00", "2-4 days after shipping", "Fasted Test: 8 hour fast required"),
    ("Lipoprotein(a)", "Mayo Clinic Laboratories", "Heart Health", "$135.00", "3-10 days (Mon-Fri)", "Fasting: Yes — 12 hours required"),
    ("Men's Hormone Panel", "Mayo Clinic Laboratories", "Hormones", "$699.00", "7-10 days after shipping", "Includes 12 tests (Androstenedione, Cortisol AM, DHEA, DHT, Estradiol, FSH, HGH, LH, PSA, SHBG, TSH, Testosterone)"),
    ("Vitamin A (Retinol)", "Mayo Clinic Laboratories", "Vitamins & Minerals", "$149.00", "3-10 days (Mon-Fri)", "Fasting: Yes — 12 hours required"),
]


def _upsert(clinic_name, country_code, region, city, address, test_type,
            price_raw, policy, url):
    raw, created = ClinicRaw.objects.get_or_create(
        clinic_name=clinic_name,
        test_type=test_type,
        defaults={
            "source": "manual",
            "status": "accepted",
            "country": country_code,
            "region": region,
            "city": city,
            "address": address,
            "price_raw": price_raw,
            "policy_raw": policy,
            "url": url,
        },
    )
    ClinicPublished.objects.get_or_create(
        raw=raw,
        defaults={
            "clinic_name": clinic_name,
            "country": country_code,
            "region": region,
            "city": city,
            "address": address,
            "test_type": test_type,
            "category": raw.category,
            "requires_referral": raw.requires_referral,
            "price": price_raw,
            "policy": policy,
            "url": url,
            "is_active": True,
        },
    )
    return created


class Command(BaseCommand):
    help = "Seed init-seeds.csv + ca.csv into ClinicRaw/ClinicPublished (idempotent)"

    def add_arguments(self, parser):
        default_csv = Path(__file__).resolve().parents[5] / "init-seeds.csv"
        parser.add_argument("--csv", default=str(default_csv), help="Path to init-seeds.csv")

    def handle(self, *args, **options):
        raw_created = pub_created = 0

        # ── init-seeds.csv ────────────────────────────────────────────────
        csv_path = Path(options["csv"])
        if not csv_path.exists():
            self.stderr.write(self.style.ERROR(f"init-seeds.csv not found: {csv_path}"))
        else:
            with open(csv_path, encoding="utf-8") as f:
                rows = list(csv.DictReader(f))

            self.stdout.write(f"init-seeds.csv: {len(rows)} rows")

            for row in rows:
                lab = row["实验室 (Lab)"].strip()
                lab = LAB_NAME_FIXES.get(lab, lab)
                test = row["检测名称 (Test Name)"].strip()
                country_raw = row["Country"].strip()
                region = row["Province"].strip()
                address = row["Address"].strip()
                city = LAB_CITY.get(lab, "")
                price_raw = row["价格 (Price CAD)"].strip()
                turnaround = row["报告周期 (Turnaround)"].strip()
                special = row["Special Preparation"].strip()
                url = row["URL"].strip()
                cancellation = row["Cancellation Policy"].strip()

                policy_parts = [p for p in [turnaround, cancellation, special]
                                if p and p != "Check specific test page."]
                policy = " | ".join(policy_parts)

                country_code = COUNTRY_MAP.get(country_raw, country_raw[:2].upper())

                created = _upsert(lab, country_code, region, city, address,
                                  test, price_raw, policy, url)
                if created:
                    raw_created += 1

        # ── ca.csv (hardcoded — file is malformed) ────────────────────────
        self.stdout.write(f"ca.csv: {len(CA_ROWS)} rows (hardcoded)")

        for test, lab, category, price_raw, turnaround, special in CA_ROWS:
            policy = f"{turnaround} | {special}" if special else turnaround
            # test_type includes category for clarity
            test_type = f"{test} [{category}]" if category else test

            created = _upsert(
                clinic_name="AvoVita Tests",
                country_code="CA",
                region="Alberta",
                city="Calgary",
                address="Calgary (In-home)",
                test_type=test_type,
                price_raw=price_raw,
                policy=policy,
                url="",
            )
            if created:
                raw_created += 1

        self.stdout.write(self.style.SUCCESS(
            f"Done. {raw_created} new ClinicRaw+Published records created."
        ))
