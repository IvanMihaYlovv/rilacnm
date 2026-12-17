"""„Бобър“: lid buttons like Ракла I, and a photo for every painted lid colour.

Two photo variants: „Поцинкован капак“ (the galvanised photos and the shared ones: side view,
wheels, the yard) and „Боядисан капак“ (the brown lid photos and one recoloured photo per palette
colour). The colour swatches belong to the painted lid. The recoloured photos are the brown general
view with only the painted lid and its side lever recoloured; a row is added only if its file is in
media.
"""
import os

from django.conf import settings
from django.db import migrations

SLUG = 'podvizhen-konteyner-tip-bobar'
GALVANISED, PAINTED = 'Поцинкован капак', 'Боядисан капак'
OLD_COLORS = 'Поцинкован | #b9bdc0 | без боя\nКафяв капак | #8a4b2a'
COLORS = ('Кафяв | #8a4b2a\nСив | #9a9c9a\nЧервен | #d32f2f\nЧерен | #2b2c2b\n'
          'Зелен | #2e7d32\nСин | #1f5aa6\nОранжев | #d9822b')
# key -> (colour, BG adjective, EN adjective with its article)
NAMES = {
    'siv': ('Сив', 'сив', 'a grey'),
    'cherven': ('Червен', 'червен', 'a red'),
    'cheren': ('Черен', 'черен', 'a black'),
    'zelen': ('Зелен', 'зелен', 'a green'),
    'sin': ('Син', 'син', 'a blue'),
    'oranzhev': ('Оранжев', 'оранжев', 'an orange'),
}
FILES = {'siv': 'aedc996e', 'cherven': '1bc15813', 'cheren': '2dce539a', 'zelen': '6f039816',
         'sin': '813ed79b', 'oranzhev': 'a8087b2c'}


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    bobar = Product.objects.filter(slug=SLUG).first()
    if bobar is None:
        return
    bobar.variants = f'{GALVANISED}\n{PAINTED}'
    bobar.colors = COLORS
    bobar.save(update_fields=['variants', 'colors'])
    images = ProductImage.objects.filter(product=bobar)
    images.filter(image__contains='/pocinkovan-kapak-').update(color='', variant=GALVANISED)
    images.filter(image__contains='/kafyav-kapak-').update(color='Кафяв', variant=PAINTED)

    last = images.order_by('-order').values_list('order', flat=True).first()
    order = (last if last is not None else -1) + 1
    for key, (colour, adj_bg, adj_en) in NAMES.items():
        image = f'products/{SLUG}/kapak-{key}-{FILES[key]}.jpg'
        if images.filter(image=image).exists() or not os.path.exists(os.path.join(settings.MEDIA_ROOT, image)):
            continue
        prep = 'със' if adj_bg[0] in 'сз' else 'с'
        alt_bg = f'Подвижен контейнер тип „Бобър“ 1100 л {prep} {adj_bg} куполовиден капак'
        ProductImage.objects.create(
            product=bobar, image=image, width=1800, height=1200,
            alt_text=alt_bg, alt_text_bg=alt_bg,
            alt_text_en=f'1100 l “Bobar” mobile container with {adj_en} domed lid',
            color=colour, variant=PAINTED, order=order,
        )
        order += 1


def backwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    bobar = Product.objects.filter(slug=SLUG).first()
    if bobar is None:
        return
    images = ProductImage.objects.filter(product=bobar)
    images.filter(image__in=[f'products/{SLUG}/kapak-{k}-{h}.jpg' for k, h in FILES.items()]).delete()
    images.filter(image__contains='/kafyav-kapak-').update(color='Кафяв капак', variant='')
    images.filter(image__contains='/pocinkovan-kapak-').update(variant='')
    images.filter(image__contains='/pocinkovan-kapak-obsht-izgled').update(color='Поцинкован')
    bobar.variants = ''
    bobar.colors = OLD_COLORS
    bobar.save(update_fields=['variants', 'colors'])


class Migration(migrations.Migration):
    dependencies = [('catalog', '0037_rakla_galvanised_lid_button')]
    operations = [migrations.RunPython(forwards, backwards)]
