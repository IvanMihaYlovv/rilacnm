"""Съд за пепел: a fifth photo, three bins nested inside one another, last in the gallery (December 2026).

The image file is copied into media/ by hand, like every other product photo; the row is only added
where the file is present in MEDIA_ROOT.
"""
import os

from django.conf import settings
from django.db import migrations

IMAGE = 'products/sad-za-pepel/tri-sada-edin-v-drug-e959fd6f.jpg'


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    product = Product.objects.filter(slug='sad-za-pepel').first()
    if product is None or ProductImage.objects.filter(image=IMAGE).exists():
        return
    if not os.path.exists(os.path.join(settings.MEDIA_ROOT, IMAGE)):
        return
    last = product.images.order_by('-order').values_list('order', flat=True).first()
    alt_bg = 'Три поцинковани съда за пепел, поставени един в друг'
    ProductImage.objects.create(
        product=product, image=IMAGE, width=1152, height=864,
        alt_text=alt_bg, alt_text_bg=alt_bg,
        alt_text_en='Three galvanised ash bins nested inside one another',
        order=(last if last is not None else -1) + 1,
    )


def backwards(apps, schema_editor):
    apps.get_model('catalog', 'ProductImage').objects.filter(image=IMAGE).delete()


class Migration(migrations.Migration):
    dependencies = [('catalog', '0030_bitov_zelen_po_golyama')]
    operations = [migrations.RunPython(forwards, backwards)]
