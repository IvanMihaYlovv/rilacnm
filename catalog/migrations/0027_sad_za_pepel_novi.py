"""Съд за пепел: four new photos (December 2026).

The client sent four new photos of the ash bin with the red "ПЕПЕЛ" lettering: from the front, two bins
side by side, at an angle and from the front and slightly above. They were retouched to the same
polished galvanised look as the metal bin and staged on white. The three old photos (red lettering,
blue lettering, two bins) go; the files are kept in originals/.

Not reversible: going back leaves the data as it is.
"""
from django.db import migrations

SLUG = 'sad-za-pepel'
FOLDER = f'products/{SLUG}'

OLD = ['cherven-nadpis.jpg', 'sin-nadpis-nov.jpg', 'dva-sada-nov.jpg']
NEW = [  # file, alt bg, alt en
    ('otpred.jpg',
     'Поцинкован съд за пепел с червен надпис „Пепел“ — изглед отпред',
     'Galvanised ash bin with the red “Пепел” (ash) lettering — front view'),
    ('dva-sada.jpg',
     'Два поцинковани съда за пепел един до друг',
     'Two galvanised ash bins side by side'),
    ('pod-agal.jpg',
     'Съд за пепел под ъгъл — дръжките за повдигане и отворите за вилица на мотокар',
     'Ash bin at an angle — the lifting handles and the forklift pockets'),
    ('otpred-otgore.jpg',
     'Съд за пепел отпред и леко отгоре — горният отвор и стикерът с данни',
     'Ash bin from the front and slightly above — the top opening and the data sticker'),
]


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    p = Product.objects.filter(slug=SLUG).first()
    if not p:
        return
    ProductImage.objects.filter(product=p, image__in=[f'{FOLDER}/{n}' for n in OLD]).delete()
    ProductImage.objects.filter(product=p).update(is_primary=False)
    for order, (name, alt_bg, alt_en) in enumerate(NEW):
        ProductImage.objects.update_or_create(
            product=p, image=f'{FOLDER}/{name}',
            defaults=dict(alt_text=alt_bg, alt_text_bg=alt_bg, alt_text_en=alt_en, color='', variant='',
                          order=order, is_primary=order == 0, width=2000, height=1500))


class Migration(migrations.Migration):
    dependencies = [('catalog', '0026_bobar_photo_order')]

    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
