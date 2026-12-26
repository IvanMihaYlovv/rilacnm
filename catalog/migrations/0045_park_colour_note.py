"""Park furniture says "a choice of colours" like the containers: in the note, not in the intro."""
from django.db import migrations

SLUG = 'parkovo-obzavezhdane'
NOTE_BG = 'Цвят по ваш избор: изделията от тази категория се боядисват в цветовата гама, която изберете.'
NOTE_EN = 'Colour of your choice: the products in this range are painted in the colour scheme you pick.'
# (language, old ending, new ending): a text already edited in the admin stays as it is.
ENDINGS = [
    ('bg', ' — в цветова гама по избор.', '.'),
    ('en', ', in the colours you choose.', '.'),
]


def forwards(apps, schema_editor):
    Category = apps.get_model('catalog', 'Category')
    for category in Category.objects.filter(slug=SLUG):
        category.note = category.note_bg = NOTE_BG
        category.note_en = NOTE_EN
        for lang, old, new in ENDINGS:
            text = getattr(category, f'description_{lang}') or ''
            if text.endswith(old):
                setattr(category, f'description_{lang}', text[:-len(old)] + new)
        category.description = category.description_bg or category.description
        category.save()


class Migration(migrations.Migration):
    dependencies = [('catalog', '0044_suitable_for_texts')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
