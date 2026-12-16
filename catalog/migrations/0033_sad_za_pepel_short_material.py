"""Съд за пепел: the third spec tile read "стоманена ламарина 3 мм, горещо поцинкована" and ran to four
lines. It becomes "Ламарина: 3 мм, поцинкована", and the full finish moves to its own "Покритие" row,
so the full list still says hot-dip galvanised.
"""
from django.db import migrations


def rebuild(specs, old_key, new_rows):
    out = {}
    for key, value in specs.items():
        if key == old_key:
            out.update(new_rows)
        else:
            out[key] = value
    return out


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    product = Product.objects.filter(slug='sad-za-pepel').first()
    if not product:
        return
    bg = rebuild(product.specifications_bg or {}, 'Материал',
                 {'Ламарина': '3 мм, поцинкована', 'Покритие': 'горещо поцинковане'})
    en = rebuild(product.specifications_en or {}, 'Material',
                 {'Sheet steel': '3 mm, galvanised', 'Finish': 'hot-dip galvanised'})
    Product.objects.filter(pk=product.pk).update(specifications=bg, specifications_bg=bg, specifications_en=en)


def backwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    product = Product.objects.filter(slug='sad-za-pepel').first()
    if not product:
        return
    bg = {k: v for k, v in rebuild(product.specifications_bg or {}, 'Ламарина',
                                    {'Материал': 'стоманена ламарина 3 мм, горещо поцинкована'}).items()
          if k != 'Покритие'}
    en = {k: v for k, v in rebuild(product.specifications_en or {}, 'Sheet steel',
                                    {'Material': '3 mm sheet steel, hot-dip galvanised'}).items()
          if k != 'Finish'}
    Product.objects.filter(pk=product.pk).update(specifications=bg, specifications_bg=bg, specifications_en=en)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0032_parkovo_koshche_dzhentalmen')]
    operations = [migrations.RunPython(forwards, backwards)]
