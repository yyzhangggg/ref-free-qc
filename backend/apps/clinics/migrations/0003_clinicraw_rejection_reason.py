from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('clinics', '0002_clinicpublished_price_cad'),
    ]

    operations = [
        migrations.AddField(
            model_name='clinicraw',
            name='rejection_reason',
            field=models.TextField(blank=True),
        ),
    ]
