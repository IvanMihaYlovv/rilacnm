"""Ракла I: the galvanised lid becomes its own button instead of a colour swatch.

Two photo variants, „Пластмасов капак“ (every coloured lid photo) and „Поцинкован капак“ (the one
metal lid photo). The colour swatches stay with the plastic lid only.
"""
from django.db import migrations

SLUG = 'podvizhen-konteyner-tip-rakla'
PLASTIC, METAL = 'Пластмасов капак', 'Поцинкован капак'
METAL_PHOTO = 'studio-metalen-kapak'
SWATCH = 'Поцинкован | #b9bdc0'


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    r1 = Product.objects.filter(slug=SLUG).first()
    if r1 is None:
        return
    r1.variants = f'{PLASTIC}\n{METAL}'
    r1.colors = '\n'.join(line for line in r1.colors.splitlines() if not line.startswith('Поцинкован'))
    r1.save(update_fields=['variants', 'colors'])
    ProductImage.objects.filter(product=r1, image__contains=METAL_PHOTO).update(color='', variant=METAL)


def backwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    r1 = Product.objects.filter(slug=SLUG).first()
    if r1 is None:
        return
    lines = r1.colors.splitlines()
    r1.colors = '\n'.join(lines[:1] + [SWATCH] + lines[1:])
    r1.variants = ''
    r1.save(update_fields=['variants', 'colors'])
    ProductImage.objects.filter(product=r1, image__contains=METAL_PHOTO).update(color='Поцинкован', variant='')


class Migration(migrations.Migration):
    dependencies = [('catalog', '0036_rakla_metal_parts')]
    operations = [migrations.RunPython(forwards, backwards)]
