"""Бобър: the two brown-lid photos are replaced by cleaner shots of the same views (December 2026).

Same views, same colour choice and alt texts; the new files are 1800x1200 on white like the rest of
the gallery. The image files are copied into media/ by hand, like every other product photo.
"""
from django.db import migrations

FOLDER = 'products/podvizhen-konteyner-tip-bobar/'
SWAPS = [
    ('obsht-izgled-nov.jpg', 'kafyav-kapak-obsht-izgled.jpg'),
    ('izgled-otpred-nov.jpg', 'kafyav-kapak-otpred.jpg'),
]


def forwards(apps, schema_editor):
    ProductImage = apps.get_model('catalog', 'ProductImage')
    for old, new in SWAPS:
        ProductImage.objects.filter(image=FOLDER + old).update(image=FOLDER + new, width=1800, height=1200)


def backwards(apps, schema_editor):
    ProductImage = apps.get_model('catalog', 'ProductImage')
    for old, new in SWAPS:
        ProductImage.objects.filter(image=FOLDER + new).update(image=FOLDER + old, width=1200, height=896)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0015_english_content')]
    operations = [migrations.RunPython(forwards, backwards)]
