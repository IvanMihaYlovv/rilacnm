"""Пластмасова кофа с колела: any text the customer wants can be put on the bin."""
from django.db import migrations

SLUG = 'plastmasova-kofa-s-kolela'
SHORT = ('Зелена пластмасова кофа за отпадъци с капак, дръжка и две колела. Може да се добави всякакъв текст по ваш избор.',
         'Green plastic waste bin with a lid, a handle and two wheels. Any text of your choice can be added.')
SHORT_OLD = ('Зелена пластмасова кофа за отпадъци с капак, дръжка и две колела за лесно придвижване.',
             'Green plastic waste bin with a lid, a handle and two wheels for easy moving.')
EXTRA = ('\n\nВърху кофата може да се добави всякакъв текст по ваш избор, например име на община, фирма или улица.',
         '\n\nAny text of your choice can be added to the bin, such as the name of a municipality, company or '
         'street.')
OPTION = ('Всякакъв текст по ваш избор върху кофата', 'Any text of your choice on the bin')
SPEC = (('Надпис', 'текст по избор'), ('Lettering', 'text of your choice'))


def save(product):
    for base in ('short_description', 'description', 'options', 'specifications'):
        setattr(product, base, getattr(product, f'{base}_bg'))
    product.save()


def forwards(apps, schema_editor):
    product = apps.get_model('catalog', 'Product').objects.filter(slug=SLUG).first()
    if not product:
        return
    for i, lang in enumerate(('bg', 'en')):
        setattr(product, f'short_description_{lang}', SHORT[i])
        text = getattr(product, f'description_{lang}') or ''
        setattr(product, f'description_{lang}', text if EXTRA[i] in text else text + EXTRA[i])
        setattr(product, f'options_{lang}', OPTION[i])
        specs = dict(getattr(product, f'specifications_{lang}') or {})
        specs[SPEC[i][0]] = SPEC[i][1]
        setattr(product, f'specifications_{lang}', specs)
    save(product)


def backwards(apps, schema_editor):
    product = apps.get_model('catalog', 'Product').objects.filter(slug=SLUG).first()
    if not product:
        return
    for i, lang in enumerate(('bg', 'en')):
        setattr(product, f'short_description_{lang}', SHORT_OLD[i])
        setattr(product, f'description_{lang}', (getattr(product, f'description_{lang}') or '').replace(EXTRA[i], ''))
        setattr(product, f'options_{lang}', '')
        specs = dict(getattr(product, f'specifications_{lang}') or {})
        specs.pop(SPEC[i][0], None)
        setattr(product, f'specifications_{lang}', specs)
    save(product)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0041_plastic_wheeled_bin')]
    operations = [migrations.RunPython(forwards, backwards)]
