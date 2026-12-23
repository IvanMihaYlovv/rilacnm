"""New product "Пластмасова кофа с колела" (December 2026), imported rather than made in the factory.
It goes right after „Метална кофа“ and shows on the home page.

Only what the photos show is described: no capacity, sizes, weight or standard until the client sends
them. The image files are copied into media/ by hand, like every other product photo.
"""
from django.db import migrations
from django.db.models import F

SLUG = 'plastmasova-kofa-s-kolela'
AFTER = 'metalna-kofa'
FOLDER = f'products/{SLUG}/'

FIELDS = dict(
    name_bg='Пластмасова кофа с колела',
    name_en='Plastic bin with wheels',
    highlight_bg='С колела',
    highlight_en='With wheels',
    short_description_bg='Зелена пластмасова кофа за отпадъци с капак, дръжка и две колела за лесно придвижване.',
    short_description_en='Green plastic waste bin with a lid, a handle and two wheels for easy moving.',
    description_bg='Пластмасова кофа за отпадъци с капак на панти, който се отваря назад. Отзад има дръжка, а двете '
                   'колела улесняват придвижването ѝ. Кофата е вносен продукт, който предлагаме заедно с металните '
                   'изделия от нашия завод.',
    description_en='A plastic waste bin with a hinged lid that opens backwards. It has a handle at the back, '
                   'and its two wheels make it easy to move. The bin is an imported product that we offer '
                   'alongside the metal products from our own factory.',
    specifications_bg={'Материал': 'пластмаса', 'Колела': '2 бр.', 'Цвят': 'зелен',
                       'Капак': 'на панти, отваря се назад', 'Произход': 'внос'},
    specifications_en={'Material': 'plastic', 'Wheels': '2', 'Colour': 'green',
                       'Lid': 'hinged, opens backwards', 'Origin': 'imported'},
    meta_title_bg='Пластмасова кофа за отпадъци с колела',
    meta_title_en='Plastic waste bin with wheels',
    meta_description_bg='Зелена пластмасова кофа за отпадъци с капак, дръжка и две колела. '
                        'Поискайте оферта от РИЛА-СНМ, гр. Рила.',
    meta_description_en='Green plastic waste bin with a lid, a handle and two wheels. '
                        'Request a quotation from RILA-SNM in Rila, Bulgaria.',
)
IMAGES = [
    ('pod-agal-5d59d450.jpg', 864, 1152,
     'Зелена пластмасова кофа с колела, под ъгъл, със затворен капак',
     'Green plastic bin with wheels, at an angle, lid closed'),
    ('otvoren-kapak-1b708347.jpg', 864, 1152,
     'Зелена пластмасова кофа с колела с отворен капак',
     'Green plastic bin with wheels, lid open'),
    ('otpred-177008b4.jpg', 864, 1152,
     'Зелена пластмасова кофа с колела, отпред',
     'Green plastic bin with wheels, front view'),
    ('otstrani-c90f9528.jpg', 864, 1152,
     'Зелена пластмасова кофа с колела, отстрани',
     'Green plastic bin with wheels, side view'),
    ('otzad-5b94c5e2.jpg', 864, 1152,
     'Зелена пластмасова кофа, отзад — дръжката и двете колела',
     'Green plastic bin, back view with the handle and both wheels'),
]
CATEGORY_OLD = ('Метални кофи и съдове за отпадъци и пепел — за домове, малки населени места и общински обекти.',
                'Metal waste and ash bins for homes, small towns and municipal sites.')
CATEGORY_NEW = ('Метални и пластмасови кофи и съдове за отпадъци и пепел — за домове, малки населени места и общински обекти.',
                'Metal and plastic waste bins and ash bins for homes, small towns and municipal sites.')


def describe_category(apps, old, new):
    # Only while the text is still the original one, so an edit made in the admin is kept.
    apps.get_model('catalog', 'Category').objects.filter(
        slug='kofi-i-sadove', description_bg=old[0]).update(
        description=new[0], description_bg=new[0], description_en=new[1])


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    after = Product.objects.filter(slug=AFTER).first()
    if not after:
        return  # a fresh database: seed_content creates the catalogue
    others = Product.objects.filter(category=after.category).exclude(slug=SLUG)
    if others.filter(order=after.order + 1).exists():
        others.filter(order__gt=after.order).update(order=F('order') + 1)
    data = {**FIELDS}
    for base in ('name', 'highlight', 'short_description', 'description', 'specifications',
                 'meta_title', 'meta_description'):
        data[base] = data[f'{base}_bg']
    product, _ = Product.objects.update_or_create(
        slug=SLUG, defaults=dict(category=after.category, order=after.order + 1, is_active=True,
                                 is_featured=True, is_imported=True, **data))
    for order, (name, w, h, alt_bg, alt_en) in enumerate(IMAGES):
        ProductImage.objects.update_or_create(
            product=product, image=FOLDER + name,
            defaults=dict(alt_text=alt_bg, alt_text_bg=alt_bg, alt_text_en=alt_en, order=order,
                          is_primary=order == 0, width=w, height=h))
    describe_category(apps, CATEGORY_OLD, CATEGORY_NEW)


def backwards(apps, schema_editor):
    apps.get_model('catalog', 'Product').objects.filter(slug=SLUG).delete()
    describe_category(apps, CATEGORY_NEW, CATEGORY_OLD)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0040_product_is_imported')]
    operations = [migrations.RunPython(forwards, backwards)]
