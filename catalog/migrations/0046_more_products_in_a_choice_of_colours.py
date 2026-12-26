"""Five more products come in a colour of the customer's choice (confirmed by the client, 2026-12-26).

Which colours exactly is not settled, so there are no swatches: only the option, which the card,
the product page and the PDF read through `Product.color_on_request`.
"""
from django.db import migrations

SLUGS = ['konteyner-za-rastitelni-otpadatsi', 'metalna-kofa', 'plastmasova-kofa-s-kolela',
         'sad-za-pepel', 'peyki-i-sadove-za-tsvetya']
OPTION = {'bg': 'Цвят по избор на клиента', 'en': 'Any colour'}
PLASTIC = 'plastmasova-kofa-s-kolela'
# language: (spec, old value, new value); a value already edited in the admin stays as it is.
SPEC = {'bg': ('Цвят', 'зелен', 'зелен или друг по избор'),
        'en': ('Colour', 'green', 'green or another of your choice')}


def update(apps, change_options, old, new):
    for product in apps.get_model('catalog', 'Product').objects.filter(slug__in=SLUGS):
        for lang, option in OPTION.items():
            lines = (getattr(product, f'options_{lang}') or '').splitlines()
            setattr(product, f'options_{lang}', '\n'.join(change_options(lines, option)))
            if product.slug == PLASTIC:
                specs = dict(getattr(product, f'specifications_{lang}') or {})
                if specs.get(SPEC[lang][0]) == SPEC[lang][old]:
                    specs[SPEC[lang][0]] = SPEC[lang][new]
                    setattr(product, f'specifications_{lang}', specs)
        product.options = product.options_bg
        product.specifications = product.specifications_bg or product.specifications
        product.save()


def forwards(apps, schema_editor):
    update(apps, lambda lines, option: lines if option in lines else [*lines, option], 1, 2)


def backwards(apps, schema_editor):
    update(apps, lambda lines, option: [line for line in lines if line != option], 2, 1)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0045_park_colour_note')]
    operations = [migrations.RunPython(forwards, backwards)]
