"""No Django needed: python -m unittest apps.clinics.tests.test_normalize"""
import unittest
from decimal import Decimal

from apps.clinics.normalize import (
    classify_test,
    detect_requires_referral,
    normalize_city,
    normalize_province,
    parse_price,
)


class TableTestCase(unittest.TestCase):
    def check(self, func, cases):
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(func(value), expected)


class ProvinceAndCityTests(TableTestCase):
    def test_province(self):
        self.check(normalize_province, {
            'Alberta': 'AB', 'AB': 'AB', 'ab': 'AB', ' alberta ': 'AB',
            'Québec': 'QC', 'Quebec': 'QC', '魁北克': 'QC', '魁北克省': 'QC',
            'Colombie-Britannique': 'BC', 'Nouvelle-Écosse': 'NS',
            'Minnesota': 'Minnesota', '': '', None: '',
        })

    def test_city(self):
        self.check(normalize_city, {
            'montreal': 'Montréal', 'Montréal': 'Montréal', '蒙特利尔': 'Montréal',
            'Quebec City': 'Québec', 'trois-rivieres': 'Trois-Rivières',
            'Laval': 'Laval', ' Calgary ': 'Calgary', None: '',
        })


class PriceTests(TableTestCase):
    def test_price(self):
        self.check(parse_price, {
            '$165.00': Decimal('165.00'),
            '$1,699.00': Decimal('1699.00'),
            '1 699,00 $': Decimal('1699.00'),
            '1 699 $': Decimal('1699'),
            '79,99 $': Decimal('79.99'),
            '89': Decimal('89'),
            '80 CAD': Decimal('80'),
            'CAD 80': Decimal('80'),
            '100刀': Decimal('100'),
            '2 tests for $80': Decimal('80'),
            'From $50 to $90': Decimal('50'),
            'Free T4 $89': Decimal('89'),
            'T3 100 $': Decimal('100'),
            'Free': Decimal('0'),
            'Gratuit': Decimal('0'),
            'Free T4': None,
            '2 tests': None,
            'Contact us': None,
            'N/A': None,
            'US$50': None,
            '$50 USD': None,
            '$99999999': None,
            '': None,
            None: None,
        })


class CategoryTests(TableTestCase):
    def test_category(self):
        self.check(classify_test, {
            # Wrong matches the old substring filter produced
            'Cystatin C with Estimated Glomerular Filtration Rate (eGFR) [Kidney, Liver & Pancreas]': 'other',
            'PrecivityAD2 Alzheimers Disease Blood Test [Neurology]': 'other',
            'FRAT (Folate Receptor Antibody) Test [Immunology and Genetics]': 'other',
            # Matches it missed
            'Lipoprotein(a) [Heart Health]': 'cholesterol',
            '25-OH D': 'vitamin',
            'TSH': 'thyroid',
            # Label only used as a fallback
            'Gastrin [Hormones]': 'hormone',
            'Complete Blood Count [Infectious Disease]': 'blood',
            # French and Chinese
            'Bilan thyroïdien': 'thyroid',
            'Bilan lipidique': 'cholesterol',
            'Bilan sanguin': 'blood',
            'Dépistage ITS': 'sti',
            'Métaux lourds': 'heavy',
            '甲状腺功能': 'thyroid',
            'Unspecified': 'other',
            '': 'other',
        })


class ReferralTests(TableTestCase):
    def test_referral(self):
        self.check(detect_requires_referral, {
            'Up to 70 days | Physician requisition required — must be present at collection': True,
            "Requires a doctor's referral": True,
            'Ordonnance requise': True,
            '需要医生开单': True,
            'No referral required for self-pay tests.': False,
            'No physician requisition required': False,
            'Aucune ordonnance requise': False,
            '不需要医生转诊': False,
            '无需转诊': False,
            'Order your Dynacare requisition online': False,
            'Fasted Test required': False,
            '': False,
            None: False,
        })

    def test_negation_does_not_cross_sentences(self):
        self.assertTrue(detect_requires_referral('No fasting. Referral required'))


if __name__ == '__main__':
    unittest.main()
