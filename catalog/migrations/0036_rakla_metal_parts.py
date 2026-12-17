"""Main photos of Ракла I and II with the rim, hooks and hinge shown as galvanised steel.

On the real container only the lid is plastic. In the original studio photos the hooks and
rim were painted in the lid's colour; the new files show them as metal, like the lid colour
photos of 0035. A row is repointed only if the new file is in media.
"""
from pathlib import Path

from django.conf import settings
from django.db import migrations

SWAP = {
    'products/podvizhen-konteyner-tip-rakla/studio-zelen-kapak-30816850.jpg':
        'products/podvizhen-konteyner-tip-rakla/studio-zelen-kapak-c72edf17.jpg',
    'products/podvizhen-konteyner-tip-rakla-ii/cheren-obsht-izgled-0f8653ab.jpg':
        'products/podvizhen-konteyner-tip-rakla-ii/cheren-obsht-izgled-98cc19d5.jpg',
}


def swap(apps, schema_editor, pairs):
    ProductImage = apps.get_model('catalog', 'ProductImage')
    for old, new in pairs:
        if (Path(settings.MEDIA_ROOT) / new).exists():
            ProductImage.objects.filter(image=old).update(image=new)


def forwards(apps, schema_editor):
    swap(apps, schema_editor, SWAP.items())


def backwards(apps, schema_editor):
    swap(apps, schema_editor, ((new, old) for old, new in SWAP.items()))


class Migration(migrations.Migration):
    dependencies = [('catalog', '0035_rakla_lid_colours')]
    operations = [migrations.RunPython(forwards, backwards)]
