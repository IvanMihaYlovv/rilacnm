"""Ракла products regrouped (December 2026), at the client's request.

* The black lid with a round opening is now a lid option of Ракла I, not a product of its own:
  Ракла I gets two photo variants, "Стандартен капак" (its green and metal lid photos) and
  "Капак с кръгъл отвор" (four new photos with the black lid). The old Ракла II and its
  composited photos go.
* Ракла III becomes Ракла II and takes over the podvizhen-konteyner-tip-rakla-ii address; its
  photos moved to that folder.

Not reversible: going back leaves the data as it is.
"""
from django.db import migrations
from django.db.models import F

R1 = 'podvizhen-konteyner-tip-rakla'
R2 = 'podvizhen-konteyner-tip-rakla-ii'
R3 = 'podvizhen-konteyner-tip-rakla-iii'
STANDARD = 'Стандартен капак'
ROUND = 'Капак с кръгъл отвор'

R1_TEXT = dict(
    short_description_bg='Мобилен контейнер от 1100 л с плосък капак и 4 колела — от HDPE или горещо '
                         'поцинкована ламарина. По избор с капак с кръгъл отвор.',
    short_description_en='1100 l mobile container with a flat lid and four wheels, in HDPE or hot-dip '
                         'galvanised sheet steel. A lid with a round opening is available.',
    description_bg='Мобилен контейнер за отпадъци с плосък капак и 4 колела, предназначен за временно '
                   'съхраняване на отпадъци с номинална плътност 0,4 kg/dm³. Снабден е с товарозахващащо '
                   'устройство за всички типове камиони с повдигащо устройство съгласно EN 1501-5 — чрез '
                   'цапфи странично и чрез гребен челно. По избор се предлага с черен капак от HDPE с '
                   'кръгъл отвор, затварян с капаче на панта — отпадъците се изхвърлят, без да се вдига '
                   'целият капак.',
    description_en='Mobile waste container with a flat lid and four wheels, for the temporary storage of '
                   'waste with a nominal density of 0.4 kg/dm³. It has a lifting interface for all types '
                   'of trucks with lifting devices to EN 1501-5: trunnions at the side and a comb at the '
                   'front. It is also available with a black HDPE lid with a round opening closed by a '
                   'hinged cap, so waste goes in without lifting the whole lid.',
)
R1_LID_BG = ('Капак', 'стандартен или с кръгъл отвор и капаче на панта')
R1_LID_EN = ('Lid', 'standard, or with a round opening and a hinged cap')

R1_IMAGES = [
    ('cheren-obsht-izgled.jpg',
     'Контейнер тип „Ракла I“ с черен капак с кръгъл отвор',
     '“Rakla I” container with a black lid with a round opening'),
    ('cheren-otpred.jpg',
     'Контейнер тип „Ракла I“ с капак с кръгъл отвор — изглед отпред',
     '“Rakla I” container with the round-opening lid — front view'),
    ('cheren-otvoreno-kapache.jpg',
     'Контейнер тип „Ракла I“ с отворено капаче на кръглия отвор',
     '“Rakla I” container with the cap of the round opening open'),
    ('cheren-otstrani-otvoren.jpg',
     'Контейнер тип „Ракла I“ с черен капак — страничен изглед с отворен капак',
     '“Rakla I” container with a black lid — side view with the lid open'),
]


def insert_spec(specs, key, value, after):
    out = {}
    for k, v in specs.items():
        if k != key:
            out[k] = v
        if k == after:
            out[key] = value
    if key not in out:
        out[key] = value
    return out


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')

    old2 = Product.objects.filter(slug=R2).first()
    if old2 and Product.objects.filter(slug=R3).exists():
        Product.objects.filter(category=old2.category, order__gt=old2.order).update(order=F('order') - 1)
        old2.delete()

    r3 = Product.objects.filter(slug=R3).first()
    if r3:
        for f in ('name', 'name_bg'):
            setattr(r3, f, 'Подвижен контейнер тип „Ракла II“')
        r3.name_en = 'Mobile container “Rakla II”'
        r3.slug = R2
        r3.save()
        for img in ProductImage.objects.filter(product=r3):
            img.image = img.image.name.replace(f'/{R3}/', f'/{R2}/')
            for f in ('alt_text', 'alt_text_bg'):
                setattr(img, f, getattr(img, f).replace('„Ракла III“', '„Ракла II“'))
            img.alt_text_en = img.alt_text_en.replace('“Rakla III”', '“Rakla II”')
            img.save()

    r1 = Product.objects.filter(slug=R1).first()
    if r1:
        r1.variants = f'{STANDARD}\n{ROUND}'
        for k, v in R1_TEXT.items():
            setattr(r1, k, v)
        r1.short_description = r1.short_description_bg
        r1.description = r1.description_bg
        r1.specifications_bg = insert_spec(r1.specifications_bg or {}, *R1_LID_BG, after='Материал на капака')
        r1.specifications_en = insert_spec(r1.specifications_en or {}, *R1_LID_EN, after='Lid material')
        r1.specifications = r1.specifications_bg
        r1.save()
        start = (ProductImage.objects.filter(product=r1).order_by('-order').values_list('order', flat=True).first() or 0) + 1
        for i, (name, alt_bg, alt_en) in enumerate(R1_IMAGES):
            ProductImage.objects.update_or_create(
                product=r1, image=f'products/{R1}/{name}',
                defaults=dict(alt_text=alt_bg, alt_text_bg=alt_bg, alt_text_en=alt_en, variant=ROUND,
                              order=start + i, is_primary=False, width=2000, height=1500))


class Migration(migrations.Migration):
    dependencies = [('catalog', '0022_rakla_iii')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
