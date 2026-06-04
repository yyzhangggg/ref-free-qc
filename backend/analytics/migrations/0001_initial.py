from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='ApiEvent',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('event_type', models.CharField(choices=[('search', 'Search'), ('clinic_view', 'Clinic View'), ('submit_form', 'Submit Form')], max_length=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('search_query', models.CharField(blank=True, max_length=255)),
                ('city_filter', models.CharField(blank=True, max_length=100)),
                ('test_filter', models.CharField(blank=True, max_length=100)),
                ('results_count', models.IntegerField(blank=True, null=True)),
                ('clinic_id', models.UUIDField(blank=True, null=True)),
                ('clinic_name', models.CharField(blank=True, max_length=255)),
                ('lang', models.CharField(blank=True, max_length=10)),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
    ]
