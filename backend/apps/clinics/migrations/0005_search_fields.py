from django.db import migrations, models

CATEGORY_CHOICES = [
    ('blood', 'Blood Tests'),
    ('thyroid', 'Thyroid Panel'),
    ('sti', 'STI / Sexual Health'),
    ('vitamin', 'Vitamins & Minerals'),
    ('cholesterol', 'Cholesterol Panel'),
    ('hormone', 'Hormone Panel'),
    ('heavy', 'Heavy Metals'),
    ('allergy', 'Food Allergy Panel'),
    ('other', 'Other'),
]


def search_fields(model_name):
    return [
        migrations.AddField(
            model_name=model_name,
            name='category',
            field=models.CharField(blank=True, choices=CATEGORY_CHOICES, db_index=True, default='', max_length=20),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name=model_name,
            name='requires_referral',
            field=models.BooleanField(default=False),
        ),
    ]


class Migration(migrations.Migration):

    dependencies = [
        ('clinics', '0004_add_extended_fields'),
    ]

    operations = search_fields('clinicraw') + search_fields('clinicpublished')
