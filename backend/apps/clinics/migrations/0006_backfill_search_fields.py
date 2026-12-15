import re
from decimal import Decimal

from django.db import migrations

from apps.clinics.normalize import (
    classify_test,
    detect_requires_referral,
    normalize_city,
    normalize_province,
    parse_price,
)


def old_parse_price(raw):
    """What the app used to store: the first number, so "$1,699.00" became 1."""
    nums = re.findall(r'\d+(?:\.\d{1,2})?', raw or '')
    return Decimal(nums[0]) if nums else None


def backfill(apps, schema_editor):
    for model_name, policy_field in [('ClinicRaw', 'policy_raw'), ('ClinicPublished', 'policy')]:
        Model = apps.get_model('clinics', model_name)
        for obj in Model.objects.iterator():
            if obj.country == 'CA':
                obj.region = normalize_province(obj.region)
                obj.city = normalize_city(obj.city)
            obj.category = classify_test(obj.test_type)
            obj.requires_referral = detect_requires_referral(
                obj.test_type, getattr(obj, policy_field),
                obj.notes_en, obj.notes_fr, obj.notes_zh,
            )
            fields = ['region', 'city', 'category', 'requires_referral']
            if model_name == 'ClinicPublished':
                # Leave a price alone if someone corrected it by hand.
                if obj.price_cad is None or obj.price_cad == old_parse_price(obj.price):
                    obj.price_cad = parse_price(obj.price)
                    fields.append('price_cad')
            obj.save(update_fields=fields)


class Migration(migrations.Migration):

    dependencies = [
        ('clinics', '0005_search_fields'),
    ]

    operations = [
        migrations.RunPython(backfill, migrations.RunPython.noop),
    ]
