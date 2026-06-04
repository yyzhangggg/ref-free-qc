from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('clinics', '0003_clinicraw_rejection_reason'),
    ]

    operations = [
        # ClinicRaw extended fields
        migrations.AddField(
            model_name='clinicraw',
            name='path',
            field=models.IntegerField(blank=True, choices=[(1, 'Direct'), (2, 'Virtual Consult'), (3, 'Out-of-Province')], null=True),
        ),
        migrations.AddField(
            model_name='clinicraw',
            name='restrictions_json',
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AddField(
            model_name='clinicraw',
            name='home_visit',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='clinicraw',
            name='consult_wait_minutes',
            field=models.IntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='clinicraw',
            name='results_hours',
            field=models.IntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='clinicraw',
            name='insurance_coverage',
            field=models.CharField(blank=True, max_length=200),
        ),
        migrations.AddField(
            model_name='clinicraw',
            name='notes_en',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='clinicraw',
            name='notes_fr',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='clinicraw',
            name='notes_zh',
            field=models.TextField(blank=True),
        ),
        # ClinicPublished extended fields
        migrations.AddField(
            model_name='clinicpublished',
            name='path',
            field=models.IntegerField(blank=True, choices=[(1, 'Direct'), (2, 'Virtual Consult'), (3, 'Out-of-Province')], null=True),
        ),
        migrations.AddField(
            model_name='clinicpublished',
            name='restrictions_json',
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AddField(
            model_name='clinicpublished',
            name='home_visit',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='clinicpublished',
            name='consult_wait_minutes',
            field=models.IntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='clinicpublished',
            name='results_hours',
            field=models.IntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='clinicpublished',
            name='insurance_coverage',
            field=models.CharField(blank=True, max_length=200),
        ),
        migrations.AddField(
            model_name='clinicpublished',
            name='notes_en',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='clinicpublished',
            name='notes_fr',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='clinicpublished',
            name='notes_zh',
            field=models.TextField(blank=True),
        ),
    ]
