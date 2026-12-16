"""Подвижен контейнер тип „Бобър“: the two brown-lid photos move up to 4th and 5th place, right after the
galvanised and side views (client's request, December 2026). The main photo stays.

Not reversible: going back leaves the data as it is.
"""
from django.db import migrations

SLUG = 'podvizhen-konteyner-tip-bobar'
ORDER = [
    'pocinkovan-kapak-obsht-izgled.jpg',
    'pocinkovan-kapak-otpred.jpg',
    'izgled-otstrani-nov.jpg',
    'kafyav-kapak-obsht-izgled.jpg',
    'kafyav-kapak-otpred.jpg',
    'kolela-otdolu.jpg',
    'kolelo-detayl.jpg',
    'kolelo-sas-spirachka.jpg',
    'seriya-v-dvora-nov.jpg',
]


def forwards(apps, schema_editor):
    ProductImage = apps.get_model('catalog', 'ProductImage')
    images = {i.image.name.rsplit('/', 1)[-1]: i.pk for i in ProductImage.objects.filter(product__slug=SLUG)}
    known = [n for n in ORDER if n in images]
    rest = [n for n in images if n not in ORDER]  # photos added later keep their place at the end
    for order, name in enumerate(known + rest):
        ProductImage.objects.filter(pk=images[name]).update(order=order)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0025_rastitelni_photo_order')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
