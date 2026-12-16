"""Контейнер за растителни отпадъци: new photos and a lettering option (December 2026).

The client sent four new photos: three containers stacked without lettering, and the container with
the white "ЗЕЛЕН ОТПАДЪК" lettering and its number from the front, at an angle and from above. The
lettering is offered as an option, shown like the wheels option of the metal bin: text swatches
"Без надпис" / "С надпис", each tied to its photos (`ProductImage.color`). The old four photos go.

Not reversible: going back leaves the data as it is.
"""
from django.db import migrations

SLUG = 'konteyner-za-rastitelni-otpadatsi'
NONE = 'Без надпис'
LETTERED = 'С надпис'
FOLDER = f'products/{SLUG}'

OLD = ['na-dvora.jpg', 'strana-nadpis.jpg', 'stack-otstrani.jpg', 'vatreshnost.jpg']
NEW = [  # file, option, alt bg, alt en
    ('stack-tri.jpg', NONE,
     'Три контейнера за растителни отпадъци без надпис, вложени един в друг — изглед отпред',
     'Three green waste containers without lettering, stacked inside each other — front view'),
    ('pod-agal-nadpis.jpg', LETTERED,
     'Контейнер за растителни отпадъци с надпис „Зелен отпадък“ и номер — изглед под ъгъл',
     'Green waste container with the “Green waste” lettering and a number — angled view'),
    ('otpred-nadpis.jpg', LETTERED,
     'Контейнер за растителни отпадъци с надпис „Зелен отпадък“ — изглед отпред с вентилационните отвори',
     'Green waste container with the “Green waste” lettering — front view with the ventilation holes'),
    ('otgore-vatreshnost.jpg', LETTERED,
     'Вътрешността на контейнера за растителни отпадъци, погледната отгоре, с цапфите за повдигане',
     'Inside the green waste container seen from above, with the lifting lugs'),
]

DESCRIPTION_BG = ('Стоманен контейнер за растителен отпадък от санитарна сеч на дървета, почистване на тревни '
                  'площи и събиране на есенен листопад. Оборудван е с четири цапфи за повдигане, съвместими с '
                  'превозни средства по DIN 30723, а отворите на дъното предпазват отпадъка от гниене. '
                  'Предлага се без надпис или с бял надпис „Зелен отпадък“ и номер на контейнера.')
DESCRIPTION_EN = ('Steel container for green waste from tree surgery, grass cutting and autumn leaf collection. '
                  'It has four lifting trunnions compatible with DIN 30723 vehicles, and the holes in the floor '
                  'stop the waste from rotting. It comes without lettering or with white “Green waste” '
                  'lettering and the container’s number.')
SPEC_BG = ('Надпис', 'без надпис или „Зелен отпадък“ и номер')
SPEC_EN = ('Lettering', 'none, or “Green waste” and a number')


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
    p = Product.objects.filter(slug=SLUG).first()
    if not p:
        return
    p.colors = f'{NONE}\n{LETTERED}'
    p.description = p.description_bg = DESCRIPTION_BG
    p.description_en = DESCRIPTION_EN
    p.specifications_bg = insert_spec(p.specifications_bg or {}, *SPEC_BG, after='Вентилация')
    p.specifications_en = insert_spec(p.specifications_en or {}, *SPEC_EN, after='Ventilation')
    p.specifications = p.specifications_bg
    p.save()

    ProductImage.objects.filter(product=p, image__in=[f'{FOLDER}/{n}' for n in OLD]).delete()
    for order, (name, option, alt_bg, alt_en) in enumerate(NEW):
        ProductImage.objects.update_or_create(
            product=p, image=f'{FOLDER}/{name}',
            defaults=dict(alt_text=alt_bg, alt_text_bg=alt_bg, alt_text_en=alt_en, color=option,
                          variant='', order=order, is_primary=order == 0, width=2000, height=1500))


class Migration(migrations.Migration):
    dependencies = [('catalog', '0023_rakla_merge')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
