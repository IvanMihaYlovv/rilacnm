"""Ракла I, II and III: one photo per lid colour of the palette (17 December 2026), so that picking a
swatch shows the container in that colour.

Each is the product's main photo with only the plastic lid recoloured (shading kept from the
original); the body, wheels and stickers are untouched. They go after the real photos, in palette
order, tagged with their colour.

The image files are copied into media/ by hand, like every other product photo; a row is only
added where its file is present in MEDIA_ROOT.
"""
import os

from django.conf import settings
from django.db import migrations

NAMES = {
    'siv': ('Сив', 'сив', 'grey'),
    'cherven': ('Червен', 'червен', 'red'),
    'cheren': ('Черен', 'черен', 'black'),
    'zelen': ('Зелен', 'зелен', 'green'),
    'sin': ('Син', 'син', 'blue'),
    'oranzhev': ('Оранжев', 'оранжев', 'orange'),
}
PRODUCTS = {
    'podvizhen-konteyner-tip-rakla': ('I', {
        'siv': '0167cd9e', 'cherven': '2398c22f', 'cheren': 'e4d7547a', 'sin': 'd6f5d865',
        'oranzhev': '14880c84'}),
    'podvizhen-konteyner-tip-rakla-ii': ('II', {
        'siv': '1ae117b2', 'cherven': '2c4a8bab', 'zelen': '9b685f2c', 'sin': 'e233b60f',
        'oranzhev': '25ac249a'}),
    'podvizhen-konteyner-tip-rakla-iii': ('III', {
        'siv': '2f9ee92f', 'cherven': 'a4e09166', 'cheren': '4718e292', 'zelen': '023145c0',
        'sin': '3df2a632', 'oranzhev': '0691158b'}),
}


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    for slug, (numeral, files) in PRODUCTS.items():
        product = Product.objects.filter(slug=slug).first()
        if product is None:
            continue
        last = ProductImage.objects.filter(product=product).order_by('-order').values_list('order', flat=True).first()
        order = (last if last is not None else -1) + 1
        for key in NAMES:  # palette order
            if key not in files:
                continue
            image = f'products/{slug}/kapak-{key}-{files[key]}.jpg'
            if ProductImage.objects.filter(image=image).exists():
                continue
            if not os.path.exists(os.path.join(settings.MEDIA_ROOT, image)):
                continue
            colour, adj_bg, adj_en = NAMES[key]
            prep = 'със' if adj_bg[0] in 'сз' else 'с'
            alt_bg = f'Подвижен контейнер тип „Ракла {numeral}“ {prep} {adj_bg} капак'
            ProductImage.objects.create(
                product=product, image=image, width=2000, height=1500,
                alt_text=alt_bg, alt_text_bg=alt_bg,
                alt_text_en=f'“Rakla {numeral}” mobile container with a {adj_en} lid',
                color=colour, order=order,
            )
            order += 1


class Migration(migrations.Migration):
    dependencies = [('catalog', '0034_rakla_split')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
