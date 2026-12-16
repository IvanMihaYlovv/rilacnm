"""New product "Ракла III" (December 2026): the galvanised 1100 l body with a black and blue
plastic lid. Five photos from the client, on white like the rest of the catalogue. It goes right
after Ракла II.
"""
from django.db import migrations
from django.db.models import F

SLUG = 'podvizhen-konteyner-tip-rakla-iii'
AFTER = 'podvizhen-konteyner-tip-rakla-ii'
FOLDER = f'products/{SLUG}/'
SERVICE_BG = 'EN 1501-5 — чрез цапфи (странично) и гребен (челно)'
SERVICE_EN = 'EN 1501-5, by trunnions (side) and comb (front)'

FIELDS = dict(
    name_bg='Подвижен контейнер тип „Ракла III“',
    name_en='Mobile container “Rakla III”',
    highlight_bg='1100 л',
    highlight_en='1100 l',
    short_description_bg='Мобилен контейнер от 1100 л с горещо поцинковано тяло и пластмасов черно-син капак.',
    short_description_en='1100 l mobile container with a hot-dip galvanised body and a black and blue plastic lid.',
    description_bg='Мобилен контейнер за отпадъци с горещо поцинковано тяло, 4 колела и пластмасов капак '
                   'в черно и синьо. Предназначен е за временно съхраняване на отпадъци с номинална '
                   'плътност 0,4 kg/dm³. Снабден е с товарозахващащо устройство за всички типове камиони '
                   'с повдигащо устройство съгласно EN 1501-5 — чрез цапфи странично и чрез гребен челно.',
    description_en='Mobile waste container with a hot-dip galvanised body, four wheels and a black and blue '
                   'plastic lid. It is for the temporary storage of waste with a nominal density of '
                   '0.4 kg/dm³ and has a lifting interface for all types of trucks with lifting devices '
                   'to EN 1501-5: trunnions at the side and a comb at the front.',
    specifications_bg={
        'Обем': '1100 л', 'Номинално натоварване': '440 кг', 'Тегло': 'прибл. 120 кг',
        'Материал на тялото': 'горещо поцинкована ламарина',
        'Капак': 'пластмасов, черно-син',
        'Дебелина': '1,5 – 4 мм', 'Колела': '4 бр., Ø 200 мм, 2 със спирачка', 'Обслужване': SERVICE_BG,
    },
    specifications_en={
        'Capacity': '1100 l', 'Nominal load': '440 kg', 'Weight': 'approx. 120 kg',
        'Body material': 'hot-dip galvanised sheet steel',
        'Lid': 'plastic, black and blue',
        'Thickness': '1.5 – 4 mm', 'Wheels': '4, Ø 200 mm, 2 with brakes', 'Emptying': SERVICE_EN,
    },
    standards_bg='EN 840-2\nEN 840-5\nEN 840-6',
    standards_en='EN 840-2\nEN 840-5\nEN 840-6',
    options_bg='Индивидуална идентификация\nАлтернативни колела Ø 160 мм\nВъзможност за обслужване с кари',
    options_en='Individual identification\nAlternative Ø 160 mm wheels\nForklift handling',
)
IMAGES = [
    ('zatvoren.jpg', 2000, 1500,
     'Подвижен контейнер тип „Ракла III“ 1100 л — поцинковано тяло с черно-син пластмасов капак',
     '1100 l “Rakla III” mobile container — galvanised body with a black and blue plastic lid'),
    ('otvoren-kapak.jpg', 2000, 1500,
     'Контейнер тип „Ракла III“ с вдигнат син капак',
     '“Rakla III” container with the blue lid raised'),
    ('otvoren-bez-kapak.jpg', 2000, 1500,
     'Контейнер тип „Ракла III“ с изцяло отворен капак',
     '“Rakla III” container with the lid fully open'),
    ('kapak-otzad.jpg', 2000, 1500,
     'Контейнер тип „Ракла III“ — капакът, свален назад',
     '“Rakla III” container — the lid folded down at the back'),
    ('detayl.jpg', 2000, 1500,
     'Контейнер тип „Ракла III“ — поглед отгоре във вътрешността',
     '“Rakla III” container — view into the body from above'),
]


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    rakla = Product.objects.filter(slug=AFTER).first()
    if not rakla:
        return  # a fresh database: seed_content creates the catalogue
    # make room right after Ракла I
    Product.objects.filter(category=rakla.category, order__gt=rakla.order).exclude(slug=SLUG).update(
        order=F('order') + 1)
    data = {**FIELDS}
    for base in ('name', 'highlight', 'short_description', 'description', 'specifications',
                 'standards', 'options'):
        data[base] = data[f'{base}_bg']
    product, _ = Product.objects.update_or_create(
        slug=SLUG, defaults=dict(category=rakla.category, order=rakla.order + 1,
                                 is_active=True, is_featured=False, **data))
    for order, (name, w, h, alt_bg, alt_en) in enumerate(IMAGES):
        ProductImage.objects.update_or_create(
            product=product, image=FOLDER + name,
            defaults=dict(alt_text=alt_bg, alt_text_bg=alt_bg, alt_text_en=alt_en, order=order,
                          is_primary=order == 0, width=w, height=h))


def backwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    product = Product.objects.filter(slug=SLUG).first()
    if product:
        Product.objects.filter(category=product.category, order__gt=product.order).update(
            order=F('order') - 1)
        product.delete()


class Migration(migrations.Migration):
    dependencies = [('catalog', '0021_rakla_ii')]
    operations = [migrations.RunPython(forwards, backwards)]
