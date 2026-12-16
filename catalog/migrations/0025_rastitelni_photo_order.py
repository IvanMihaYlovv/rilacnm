"""Контейнер за растителни отпадъци: the angled photo with the lettering becomes the main photo and the
three stacked containers move to the end (client's request, December 2026). "С надпис" becomes the first
option so that the option shown as chosen matches the first photo.

Not reversible: going back leaves the data as it is.
"""
from django.db import migrations

SLUG = 'konteyner-za-rastitelni-otpadatsi'
FOLDER = f'products/{SLUG}'
ORDER = ['pod-agal-nadpis.jpg', 'otpred-nadpis.jpg', 'otgore-vatreshnost.jpg', 'stack-tri.jpg']


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    p = Product.objects.filter(slug=SLUG).first()
    if not p:
        return
    if p.colors == 'Без надпис\nС надпис':
        p.colors = 'С надпис\nБез надпис'
        p.save(update_fields=['colors'])
    images = {i.image.name.rsplit('/', 1)[-1]: i for i in ProductImage.objects.filter(product=p)}
    if not all(n in images for n in ORDER):
        return
    # is_primary is unique per product: clear it first
    ProductImage.objects.filter(product=p, is_primary=True).update(is_primary=False)
    for order, name in enumerate(ORDER):
        ProductImage.objects.filter(pk=images[name].pk).update(order=order, is_primary=order == 0)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0024_rastitelni_nadpis')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
