"""Show the newer products in the home page's products section too: Ракла II, Ракла III, „Джентълмен“."""
from django.db import migrations

SLUGS = ['podvizhen-konteyner-tip-rakla-ii', 'podvizhen-konteyner-tip-rakla-iii', 'parkovo-koshche-dzhentalmen']


def forwards(apps, schema_editor):
    apps.get_model('catalog', 'Product').objects.filter(slug__in=SLUGS).update(is_featured=True)


def backwards(apps, schema_editor):
    apps.get_model('catalog', 'Product').objects.filter(slug__in=SLUGS).update(is_featured=False)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0038_bobar_lid_buttons_and_colours')]
    operations = [migrations.RunPython(forwards, backwards)]
