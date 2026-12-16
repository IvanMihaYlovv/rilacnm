"""Бобър: of the new galvanised photos only the two wheel close-ups stay (December 2026).

The brown-lid photos lead the gallery again, and brown lid becomes the first (default) colour. Only the gallery rows go; the image files stay in
media/, so going back is just re-running 0013.
"""
from django.db import migrations

BOBAR = 'podvizhen-konteyner-tip-bobar'
FOLDER = f'products/{BOBAR}/'
COLORS = 'Кафяв капак | #8a4b2a\nПоцинкован | #b9bdc0 | без боя'
REMOVE = [
    'pocinkovan-obsht-izgled.jpg',
    'pocinkovan-otpred-i-otstrani.jpg',
    'pocinkovan-mehanizam-otstrani.jpg',
    'pocinkovan-izgled-otlyavo.jpg',
    'pocinkovan-otvoren-kapak.jpg',
    'kolelo-sas-spirachka.jpg',
]
ORDER = [
    'kafyav-kapak-obsht-izgled.jpg',
    'kafyav-kapak-otpred.jpg',
    'izgled-otstrani-nov.jpg',
    'kolela-otdolu.jpg',
    'kolelo-detayl.jpg',
    'seriya-v-dvora-nov.jpg',
]


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    Product.objects.filter(slug=BOBAR).update(colors=COLORS)
    ProductImage.objects.filter(image__in=[FOLDER + n for n in REMOVE]).delete()
    for order, name in enumerate(ORDER):
        ProductImage.objects.filter(image=FOLDER + name).update(order=order, is_primary=order == 0)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0016_bobar_brown_lid_photos')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
