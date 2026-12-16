"""Бобър: the two lead photos now show the plain galvanised container, lid included (December 2026).

They are the brown-lid shots with the lid and lever recoloured to the body's grey. The brown-lid
shots move to the end of the gallery and still answer the "Кафяв капак" colour choice; galvanised
is the first (default) colour again.
"""
from django.db import migrations

BOBAR = 'podvizhen-konteyner-tip-bobar'
FOLDER = f'products/{BOBAR}/'
COLORS = 'Поцинкован | #b9bdc0 | без боя\nКафяв капак | #8a4b2a'
NEW = [
    ('pocinkovan-kapak-obsht-izgled.jpg', 'Поцинкован', 'Подвижен контейнер тип „Бобър“ 1100 л, изцяло горещо поцинкован — общ изглед',
     '1100 l “Bobar” mobile container, fully hot-dip galvanised — general view'),
    ('pocinkovan-kapak-otpred.jpg', '', 'Поцинкован контейнер тип „Бобър“ 1100 л — изглед отпред',
     'Galvanised 1100 l “Bobar” container — front view'),
]
ORDER = [
    'pocinkovan-kapak-obsht-izgled.jpg',
    'pocinkovan-kapak-otpred.jpg',
    'izgled-otstrani-nov.jpg',
    'kolela-otdolu.jpg',
    'kolelo-detayl.jpg',
    'kolelo-sas-spirachka.jpg',
    'seriya-v-dvora-nov.jpg',
    'kafyav-kapak-obsht-izgled.jpg',
    'kafyav-kapak-otpred.jpg',
]


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    bobar = Product.objects.filter(slug=BOBAR).first()
    if not bobar:
        return
    bobar.colors = COLORS
    bobar.save(update_fields=['colors'])
    for name, color, alt_bg, alt_en in NEW:
        ProductImage.objects.update_or_create(
            product=bobar, image=FOLDER + name,
            defaults=dict(alt_text=alt_bg, alt_text_bg=alt_bg, alt_text_en=alt_en, color=color,
                          width=1800, height=1200))
    # Only one primary photo per product is allowed: clear it before handing it on.
    ProductImage.objects.filter(product=bobar).update(is_primary=False)
    for order, name in enumerate(ORDER):
        ProductImage.objects.filter(product=bobar, image=FOLDER + name).update(order=order, is_primary=order == 0)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0018_bobar_restore_brake_wheel')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
