"""Бобър: the processed close-up of the wheel with brake goes back into the gallery (December 2026).

It comes right after the other two wheel close-ups; the file never left media/.
"""
from django.db import migrations

BOBAR = 'podvizhen-konteyner-tip-bobar'
FOLDER = f'products/{BOBAR}/'
ORDER = [
    'kafyav-kapak-obsht-izgled.jpg',
    'kafyav-kapak-otpred.jpg',
    'izgled-otstrani-nov.jpg',
    'kolela-otdolu.jpg',
    'kolelo-detayl.jpg',
    'kolelo-sas-spirachka.jpg',
    'seriya-v-dvora-nov.jpg',
]


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    bobar = Product.objects.filter(slug=BOBAR).first()
    if not bobar:
        return
    ProductImage.objects.get_or_create(
        product=bobar, image=FOLDER + 'kolelo-sas-spirachka.jpg',
        defaults=dict(alt_text='Контейнер тип „Бобър“ — колело със спирачка',
                      alt_text_bg='Контейнер тип „Бобър“ — колело със спирачка',
                      alt_text_en='“Bobar” container — wheel with brake',
                      width=1800, height=1200))
    for order, name in enumerate(ORDER):
        ProductImage.objects.filter(product=bobar, image=FOLDER + name).update(order=order, is_primary=order == 0)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0017_bobar_trim_galvanised_photos')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
