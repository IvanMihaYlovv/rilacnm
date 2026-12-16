"""New product "Ракла II" (December 2026): the Ракла I galvanised body with the client's black
HDPE lid, which has a round opening closed by a hinged cap.

Photos: the Ракла I studio front shot with the black lid fitted, and the client's own photo of
the container with the cap open. It goes right after Ракла I in the catalogue.
"""
from django.db import migrations
from django.db.models import F

SLUG = 'podvizhen-konteyner-tip-rakla-ii'
AFTER = 'podvizhen-konteyner-tip-rakla'
FOLDER = f'products/{SLUG}/'
SERVICE_BG = 'EN 1501-5 — чрез цапфи (странично) и гребен (челно)'
SERVICE_EN = 'EN 1501-5, by trunnions (side) and comb (front)'

FIELDS = dict(
    name_bg='Подвижен контейнер тип „Ракла II“',
    name_en='Mobile container “Rakla II”',
    highlight_bg='1100 л',
    highlight_en='1100 l',
    short_description_bg='Мобилен контейнер от 1100 л с горещо поцинковано тяло и черен HDPE капак '
                         'с кръгъл отвор и капаче.',
    short_description_en='1100 l mobile container with a hot-dip galvanised body and a black HDPE lid '
                         'with a round opening and cap.',
    description_bg='Мобилен контейнер за отпадъци с горещо поцинковано тяло, 4 колела и черен капак '
                   'от HDPE с кръгъл отвор, затварян с капаче на панта — отпадъците се изхвърлят, без '
                   'да се вдига целият капак. Предназначен е за временно съхраняване на отпадъци с '
                   'номинална плътност 0,4 kg/dm³. Снабден е с товарозахващащо устройство за всички '
                   'типове камиони с повдигащо устройство съгласно EN 1501-5 — чрез цапфи странично '
                   'и чрез гребен челно.',
    description_en='Mobile waste container with a hot-dip galvanised body, four wheels and a black HDPE '
                   'lid with a round opening closed by a hinged cap, so waste goes in without lifting '
                   'the whole lid. It is for the temporary storage of waste with a nominal density of '
                   '0.4 kg/dm³ and has a lifting interface for all types of trucks with lifting devices '
                   'to EN 1501-5: trunnions at the side and a comb at the front.',
    specifications_bg={
        'Обем': '1100 л', 'Номинално натоварване': '440 кг', 'Тегло': 'прибл. 120 кг',
        'Материал на тялото': 'горещо поцинкована ламарина',
        'Капак': 'HDPE, черен, с кръгъл отвор и капаче на панта',
        'Дебелина': '1,5 – 4 мм', 'Колела': '4 бр., Ø 200 мм, 2 със спирачка', 'Обслужване': SERVICE_BG,
    },
    specifications_en={
        'Capacity': '1100 l', 'Nominal load': '440 kg', 'Weight': 'approx. 120 kg',
        'Body material': 'hot-dip galvanised sheet steel',
        'Lid': 'black HDPE, with a round opening and a hinged cap',
        'Thickness': '1.5 – 4 mm', 'Wheels': '4, Ø 200 mm, 2 with brakes', 'Emptying': SERVICE_EN,
    },
    standards_bg='EN 840-2\nEN 840-5\nEN 840-6',
    standards_en='EN 840-2\nEN 840-5\nEN 840-6',
    options_bg='Индивидуална идентификация\nАлтернативни колела Ø 160 мм\nВъзможност за обслужване с кари',
    options_en='Individual identification\nAlternative Ø 160 mm wheels\nForklift handling',
)
IMAGES = [
    ('studio-cheren-kapak.jpg', 2000, 1500,
     'Подвижен контейнер тип „Ракла II“ 1100 л — поцинковано тяло с черен HDPE капак с кръгъл отвор',
     '1100 l “Rakla II” mobile container — galvanised body with a black HDPE lid with a round opening'),
    ('otpred-cheren-kapak.jpg', 2000, 1500,
     'Контейнер тип „Ракла II“ с черен капак — изглед отпред',
     '“Rakla II” container with a black lid — front view'),
    ('studio-otstrani-otvoren.jpg', 2000, 1500,
     'Контейнер тип „Ракла II“ — страничен изглед с отворен капак',
     '“Rakla II” container — side view with the lid open'),
    ('realna-snimka-otvoren-kapak.jpg', 2000, 1500,
     'Контейнер тип „Ракла II“ с отворено капаче на кръглия отвор',
     '“Rakla II” container with the cap of the round opening open'),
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
    dependencies = [('catalog', '0020_rakla_i_name')]
    operations = [migrations.RunPython(forwards, backwards)]
