from importlib import import_module
from io import StringIO

from django.apps import apps as django_apps
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.clinics.models import ClinicPublished, ClinicRaw


def publish(name, test_type, price='$100', region='QC', city='Montréal', policy='', **extra):
    base = dict(clinic_name=name, country='CA', region=region, city=city, test_type=test_type)
    raw = ClinicRaw.objects.create(status='accepted', price_raw=price, policy_raw=policy, **base)
    return ClinicPublished.objects.create(
        raw=raw, price=price, policy=policy, category=raw.category,
        requires_referral=raw.requires_referral, **base, **extra,
    )


class SearchApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def names(self, **params):
        response = self.client.get('/api/clinics/', params)
        self.assertEqual(response.status_code, 200)
        return [c['clinic_name'] for c in response.data['results']]

    def test_province_matches_codes_and_full_names(self):
        publish('Calgary Lab', 'TSH', region='Alberta', city='Calgary')
        publish('Montreal Lab', 'TSH')
        for value in ['AB', 'Alberta', 'alberta']:
            self.assertEqual(self.names(province=value), ['Calgary Lab'])

    def test_city_ignores_accents(self):
        publish('Montreal Lab', 'TSH')
        for value in ['Montreal', 'Montréal', '蒙特利尔', 'Montr']:
            self.assertEqual(self.names(city=value), ['Montreal Lab'])

    def test_test_type_uses_category(self):
        publish('Kidney', 'Cystatin C with Estimated GFR')
        publish('Sexual health', 'Chlamydia')
        self.assertEqual(self.names(test_type='sti'), ['Sexual health'])
        self.assertEqual(self.names(test_type='cystatin'), ['Kidney'])

    def test_price_limit(self):
        publish('Cheap', 'TSH', price='$80')
        publish('Expensive', 'TSH', price='$1,699.00')
        publish('Unpriced', 'TSH', price='Contact us')
        self.assertEqual(self.names(max_price=100), ['Cheap'])

    def test_price_sort_keeps_unpriced_last(self):
        publish('Unpriced', 'TSH', price='')
        publish('Expensive', 'TSH', price='$500')
        publish('Cheap', 'TSH', price='$80')
        self.assertEqual(self.names(ordering='price_cad'), ['Cheap', 'Expensive', 'Unpriced'])
        self.assertEqual(self.names(ordering='-price_cad'), ['Expensive', 'Cheap', 'Unpriced'])

    def test_referral_records_are_hidden_but_labelled(self):
        clinic = publish('Needs doctor', 'NIPT', policy='Physician requisition required')
        self.assertEqual(self.names(), [])
        self.assertEqual(self.client.get('/api/test-types/').data, [])
        detail = self.client.get(f'/api/clinics/{clinic.pk}/').data
        self.assertTrue(detail['requires_referral'])
        self.assertTrue(detail['tests'][0]['requires_referral'])

    def test_test_types_lists_only_categories_in_use(self):
        publish('A', 'TSH')
        publish('B', 'Free T4')
        self.assertEqual([t['slug'] for t in self.client.get('/api/test-types/').data], ['thyroid'])


class AdminReviewTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(
            User.objects.create_superuser('admin@example.com', 'test-only-password'), {'role': 'admin'},
        )

    def test_reviewer_corrections_survive_accept(self):
        raw = ClinicRaw.objects.create(
            clinic_name='Lab', country='CA', region='Quebec', city='montreal',
            test_type='Panel', price_raw='$1,200', policy_raw='Requisition required',
        )
        self.assertTrue(raw.requires_referral)
        url = f'/api/admin/clinics/{raw.pk}/'
        patch = {'category': 'hormone', 'requires_referral': False}
        self.assertEqual(self.client.patch(url, patch, format='json').status_code, 200)
        self.assertEqual(self.client.post(f'{url}accept/').status_code, 200)

        clinic = ClinicPublished.objects.get()
        self.assertEqual((clinic.region, clinic.city), ('QC', 'Montréal'))
        self.assertEqual(clinic.category, 'hormone')
        self.assertFalse(clinic.requires_referral)
        self.assertEqual(clinic.price_cad, 1200)

    def test_renaming_the_test_updates_its_category(self):
        raw = ClinicRaw.objects.create(clinic_name='Lab', country='CA', region='QC', city='Laval', test_type='TSH')
        self.client.patch(f'/api/admin/clinics/{raw.pk}/', {'test_type': 'Ferritin'}, format='json')
        raw.refresh_from_db()
        self.assertEqual(raw.category, 'vitamin')


class DataTests(TestCase):
    def test_backfill_repairs_old_rows(self):
        clinic = publish('Old', 'Thyroid Panel', price='$1,699.00')
        by_hand = publish('Corrected', 'Thyroid Panel', price='$1,699.00')
        # .update() skips save(), which recreates how rows looked before.
        ClinicPublished.objects.update(region='Alberta', category='', policy='Requisition required')
        ClinicPublished.objects.filter(pk=clinic.pk).update(price_cad=1)
        ClinicPublished.objects.filter(pk=by_hand.pk).update(price_cad=1500)

        import_module('apps.clinics.migrations.0006_backfill_search_fields').backfill(django_apps, None)

        clinic.refresh_from_db()
        by_hand.refresh_from_db()
        self.assertEqual((clinic.region, clinic.category, clinic.price_cad), ('AB', 'thyroid', 1699))
        self.assertTrue(clinic.requires_referral)
        self.assertEqual(by_hand.price_cad, 1500)

    def test_quebec_drafts_stay_pending_and_import_once(self):
        for _ in range(2):
            call_command('import_quebec_drafts', stdout=StringIO())
        self.assertEqual(ClinicRaw.objects.filter(status='pending', region='QC').count(), 23)
        self.assertEqual(ClinicPublished.objects.count(), 0)

    def test_seed_fills_search_fields(self):
        call_command('seed_clinics', csv='/does-not-exist.csv', stdout=StringIO(), stderr=StringIO())
        self.assertEqual(ClinicPublished.objects.filter(region='AB').count(), 27)
        self.assertEqual(ClinicPublished.objects.filter(requires_referral=True).count(), 2)
        self.assertEqual(ClinicPublished.objects.filter(price_cad=None).count(), 1)  # "Contact us"
