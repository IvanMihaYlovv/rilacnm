"""Ракла products split again (17 December 2026), at the client's request, so that the lid with a
round opening is seen at first glance instead of behind a variant button:

* Ракла II (black and blue plastic lid) becomes Ракла III, at podvizhen-konteyner-tip-rakla-iii.
* The "Капак с кръгъл отвор" variant of Ракла I becomes a product of its own, Ракла II, at
  podvizhen-konteyner-tip-rakla-ii, with the four black lid photos.
* Ракла I keeps the standard lid only.

All three get the colour swatches of the other containers in the category (whose note already
says every container is made in the colour the customer picks). The first swatch is the colour
in the photos, and the photo of that colour is tagged with it.

The photos move folder with their product. Media is outside git, so the files are moved here when
they are on disk; a server that gets media/ copied after this migration needs the new folders.

Not reversible: going back leaves the data as it is.
"""
import shutil
from pathlib import Path

from django.conf import settings
from django.db import migrations
from django.db.models import F

R1 = 'podvizhen-konteyner-tip-rakla'
R2 = 'podvizhen-konteyner-tip-rakla-ii'
R3 = 'podvizhen-konteyner-tip-rakla-iii'
ROUND = 'Капак с кръгъл отвор'
SERVICE_BG = 'EN 1501-5 — чрез цапфи (странично) и гребен (челно)'
SERVICE_EN = 'EN 1501-5, by trunnions (side) and comb (front)'

# The other containers' palette (Стоманен контейнер, битов); hex codes are display approximations.
OTHERS = {
    'Сив': '#9a9c9a', 'Червен': '#d32f2f', 'Черен': '#2b2c2b',
    'Зелен': '#2e7d32', 'Син': '#1f5aa6', 'Оранжев': '#d9822b',
}


def palette(*first):
    """`first` (name, hex) pairs, then the rest of the palette."""
    names = [n for n, _ in first]
    lines = [f'{n} | {h}' for n, h in first]
    lines += [f'{n} | {h}' for n, h in OTHERS.items() if n not in names]
    return '\n'.join(lines)


R1_COLORS = palette(('Зелен', OTHERS['Зелен']), ('Поцинкован', '#b9bdc0'))
R2_COLORS = palette(('Черен', OTHERS['Черен']))
R3_COLORS = palette(('Черно-син', '#27406b'))

R1_TEXT = dict(
    short_description_bg='Мобилен контейнер от 1100 л с плосък капак и 4 колела — от HDPE или горещо '
                         'поцинкована ламарина.',
    short_description_en='1100 l mobile container with a flat lid and four wheels, in HDPE or hot-dip '
                         'galvanised sheet steel.',
    description_bg='Мобилен контейнер за отпадъци с плосък капак и 4 колела, предназначен за временно '
                   'съхраняване на отпадъци с номинална плътност 0,4 kg/dm³. Снабден е с товарозахващащо '
                   'устройство за всички типове камиони с повдигащо устройство съгласно EN 1501-5 — чрез '
                   'цапфи странично и чрез гребен челно.',
    description_en='Mobile waste container with a flat lid and four wheels, for the temporary storage of '
                   'waste with a nominal density of 0.4 kg/dm³. It has a lifting interface for all types '
                   'of trucks with lifting devices to EN 1501-5: trunnions at the side and a comb at the '
                   'front.',
)

R2_FIELDS = dict(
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
        'Капак': 'HDPE, с кръгъл отвор и капаче на панта',
        'Дебелина': '1,5 – 4 мм', 'Колела': '4 бр., Ø 200 мм, 2 със спирачка', 'Обслужване': SERVICE_BG,
    },
    specifications_en={
        'Capacity': '1100 l', 'Nominal load': '440 kg', 'Weight': 'approx. 120 kg',
        'Body material': 'hot-dip galvanised sheet steel',
        'Lid': 'HDPE, with a round opening and a hinged cap',
        'Thickness': '1.5 – 4 mm', 'Wheels': '4, Ø 200 mm, 2 with brakes', 'Emptying': SERVICE_EN,
    },
    standards_bg='EN 840-2\nEN 840-5\nEN 840-6',
    standards_en='EN 840-2\nEN 840-5\nEN 840-6',
    options_bg='Индивидуална идентификация\nАлтернативни колела Ø 160 мм\nВъзможност за обслужване с кари',
    options_en='Individual identification\nAlternative Ø 160 mm wheels\nForklift handling',
)


def move_file(old, new):
    root = Path(settings.MEDIA_ROOT)
    src, dst = root / old, root / new
    if src.exists() and not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))


def rehome(img, old_slug, new_slug):
    old = img.image.name
    new = old.replace(f'products/{old_slug}/', f'products/{new_slug}/', 1)
    if new != old:
        move_file(old, new)
        img.image = new


def set_both(obj, field, value):
    setattr(obj, field, value)
    setattr(obj, f'{field}_bg', value)


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    r1 = Product.objects.filter(slug=R1).first()
    if not r1 or Product.objects.filter(slug=R3).exists():
        return  # a fresh database (seed_content builds the catalogue), or already split

    # Ракла II -> Ракла III: new name and address, photos to the new folder.
    old2 = Product.objects.filter(slug=R2).first()
    if old2:
        set_both(old2, 'name', 'Подвижен контейнер тип „Ракла III“')
        old2.name_en = 'Mobile container “Rakla III”'
        old2.slug = R3
        old2.colors = R3_COLORS
        old2.order = old2.order + 1
        old2.save()
        for img in ProductImage.objects.filter(product=old2):
            rehome(img, R2, R3)
            set_both(img, 'alt_text', img.alt_text_bg.replace('„Ракла II“', '„Ракла III“'))
            img.alt_text_en = img.alt_text_en.replace('“Rakla II”', '“Rakla III”')
            if img.order == 0:
                img.color = 'Черно-син'
            img.save()

    # Room for the new Ракла II right after Ракла I.
    Product.objects.filter(category=r1.category, order__gt=r1.order).exclude(slug=R3).update(
        order=F('order') + 1)

    r2 = Product(category=r1.category, slug=R2, order=r1.order + 1, is_featured=False, is_active=True,
                 colors=R2_COLORS)
    for field, value in R2_FIELDS.items():
        setattr(r2, field, value)
        if field.endswith('_bg'):
            setattr(r2, field[:-3], value)
    r2.save()

    round_imgs = ProductImage.objects.filter(product=r1, variant=ROUND).order_by('order')
    for i, img in enumerate(round_imgs):
        rehome(img, R1, R2)
        img.product = r2
        img.variant = ''
        img.order = i
        img.is_primary = i == 0
        img.color = 'Черен' if i == 0 else ''
        set_both(img, 'alt_text', img.alt_text_bg.replace('„Ракла I“', '„Ракла II“'))
        img.alt_text_en = img.alt_text_en.replace('“Rakla I”', '“Rakla II”')
        img.save()

    # Ракла I: the standard lid only.
    r1.variants = ''
    r1.colors = R1_COLORS
    for field, value in R1_TEXT.items():
        setattr(r1, field, value)
        if field.endswith('_bg'):
            setattr(r1, field[:-3], value)
    r1.specifications_bg = {k: v for k, v in (r1.specifications_bg or {}).items() if k != 'Капак'}
    r1.specifications_en = {k: v for k, v in (r1.specifications_en or {}).items() if k != 'Lid'}
    r1.specifications = r1.specifications_bg
    r1.save()
    tags = {0: 'Зелен', 1: 'Поцинкован'}
    for img in ProductImage.objects.filter(product=r1).order_by('order'):
        img.color = tags.get(img.order, '')
        img.save()


class Migration(migrations.Migration):
    dependencies = [('catalog', '0033_sad_za_pepel_short_material')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
