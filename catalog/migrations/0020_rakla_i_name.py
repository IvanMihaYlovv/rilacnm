"""Ракла: the product is the "Ракла I" model (December 2026), like "РИЛА" / "РИЛА II".

The name and the photo descriptions change; the slug and URL stay the same.
"""
from django.db import migrations

RAKLA = 'podvizhen-konteyner-tip-rakla'
OLD = ('„Ракла“', '“Rakla”')
NEW = ('„Ракла I“', '“Rakla I”')


def swap(text, back=False):
    if not text:
        return text
    src, dst = (NEW, OLD) if back else (OLD, NEW)
    for a, b in zip(src, dst):
        text = text.replace(a, b)
    return text


def run(apps, back):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    rakla = Product.objects.filter(slug=RAKLA).first()
    if not rakla:
        return
    for field in ('name', 'name_bg', 'name_en'):
        setattr(rakla, field, swap(getattr(rakla, field), back))
    rakla.save(update_fields=['name', 'name_bg', 'name_en'])
    for img in ProductImage.objects.filter(product=rakla):
        for field in ('alt_text', 'alt_text_bg', 'alt_text_en'):
            setattr(img, field, swap(getattr(img, field), back))
        img.save(update_fields=['alt_text', 'alt_text_bg', 'alt_text_en'])


def forwards(apps, schema_editor):
    run(apps, back=False)


def backwards(apps, schema_editor):
    run(apps, back=True)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0019_bobar_galvanised_lid_photos')]
    operations = [migrations.RunPython(forwards, backwards)]
