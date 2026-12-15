import json
from pathlib import Path

from django.core.management.base import BaseCommand

from apps.clinics.models import ClinicRaw

DATA_FILE = Path(__file__).resolve().parents[2] / 'seed_data' / 'quebec_drafts.json'


class Command(BaseCommand):
    help = 'Queue the legacy Quebec clinics for admin review (idempotent, publishes nothing)'

    def handle(self, *args, **options):
        created = 0
        for clinic in json.loads(DATA_FILE.read_text(encoding='utf-8')):
            for test in clinic['tests']:
                notes = [
                    'UNVERIFIED legacy data: check price, address and referral rules on the clinic site before accepting.',
                    clinic['description'],
                    f"Test details: {test['note']}",
                    f"Phone: {clinic['phone']}" if clinic['phone'] else '',
                ]
                _, was_created = ClinicRaw.objects.get_or_create(
                    clinic_name=clinic['clinic_name'],
                    test_type=test['test_type'],
                    defaults={
                        'source': 'manual',
                        'status': 'pending',
                        'country': 'CA',
                        'region': 'QC',
                        'city': clinic['city'],
                        'address': clinic['address'],
                        'lat': clinic['lat'],
                        'lng': clinic['lng'],
                        'price_raw': test['price'],
                        'url': clinic['url'],
                        'admin_notes': '\n'.join(n for n in notes if n),
                    },
                )
                created += was_created
        self.stdout.write(self.style.SUCCESS(f'{created} Quebec drafts added to the pending queue.'))
