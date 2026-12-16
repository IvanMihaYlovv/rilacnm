"""Стоманен контейнер 4 м³: the green colour photo was 512×383, far smaller than the other colours.
It is replaced by a careful 1200×896 enlargement (light JPEG clean-up, Lanczos, gentle sharpening),
the size of the blue and orange photos. A better original from the client is still welcome.

Only applied where the new file is present in MEDIA_ROOT. Not reversible.
"""
import os

from django.conf import settings
from django.db import migrations

OLD = 'products/stomanen-konteyner-bitov/zelen-9eeb4b1e.jpg'
NEW = 'products/stomanen-konteyner-bitov/zelen-70fd53f8.jpg'


def forwards(apps, schema_editor):
    if os.path.exists(os.path.join(settings.MEDIA_ROOT, NEW)):
        apps.get_model('catalog', 'ProductImage').objects.filter(image=OLD).update(
            image=NEW, width=1200, height=896)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0029_safe_media_names')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
