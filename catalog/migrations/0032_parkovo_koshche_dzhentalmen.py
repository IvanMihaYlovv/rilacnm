"""New product "Парково кошче „Джентълмен“" (December 2026): a black bin dressed as a gentleman, with
a hat over the opening and an ashtray on a cane. It goes right after „РИЛА II“ in Парково обзавеждане.

Only what the client's photos show is described: no capacity, sizes or weight until the client sends
them. The image files are copied into media/ by hand, like every other product photo.
"""
from django.db import migrations
from django.db.models import F

SLUG = 'parkovo-koshche-dzhentalmen'
AFTER = 'parkovo-koshche-rila-ii'
FOLDER = f'products/{SLUG}/'

FIELDS = dict(
    name_bg='Парково кошче „Джентълмен“',
    name_en='Park litter bin “Gentleman”',
    highlight_bg='С пепелник',
    highlight_en='With ashtray',
    short_description_bg='Декоративно парково кошче във формата на джентълмен — с шапка над отвора '
                         'и пепелник на бастун.',
    short_description_en='Decorative park litter bin shaped like a gentleman, with a hat over the '
                         'opening and an ashtray on a cane.',
    description_bg='Парково кошче с характер. Черното цилиндрично тяло е изрисувано като смокинг — с '
                   'папийонка, копчета и кърпичка в джоба, а над отвора стои метална шапка с призив за '
                   'чистота. Отстрани е бастунът: стойка с пепелник. Кошчето е закрепено в метална '
                   'рамка на крака с пластини за анкериране и е подходящо за паркове, площади, '
                   'градини и входове на заведения.',
    description_en='A park litter bin with character. The black cylindrical body is painted as a '
                   'tuxedo, with a bow tie, buttons and a pocket square, and a metal hat with a '
                   'keep-it-clean message sits above the opening. At the side is the cane: a stand '
                   'with an ashtray. The bin is held in a metal frame on legs with plates for '
                   'anchoring, and suits parks, squares, gardens and the entrances of cafés and '
                   'restaurants.',
    specifications_bg={
        'Пепелник': 'на бастуна', 'Цвят': 'черно и бяло', 'Монтаж': 'анкериране',
        'Тяло': 'метално, цилиндрично, в рамка', 'Капак': 'метална шапка над отвора, на извито рамо',
        'Крака': 'с пластини за анкериране',
    },
    specifications_en={
        'Ashtray': 'on the cane', 'Colour': 'black and white', 'Installation': 'anchored',
        'Body': 'metal, cylindrical, in a frame', 'Lid': 'metal hat above the opening, on a curved arm',
        'Legs': 'with anchoring plates',
    },
    meta_title_bg='Парково кошче „Джентълмен“ с пепелник',
    meta_title_en='Park litter bin “Gentleman” with ashtray',
    meta_description_bg='Декоративно метално парково кошче „Джентълмен“ — смокинг, шапка над отвора и '
                        'пепелник на бастун. Производител РИЛА-СНМ, гр. Рила.',
    meta_description_en='Decorative metal park litter bin “Gentleman”: a tuxedo body, a hat over the '
                        'opening and an ashtray on a cane. Made by RILA-SNM in Rila, Bulgaria.',
)
IMAGES = [
    ('otpred-0a43c7f6.jpg', 864, 1152,
     'Парково кошче „Джентълмен“ — черно тяло-смокинг с папийонка, шапка над отвора и пепелник на бастун',
     'Park litter bin “Gentleman” — black tuxedo body with a bow tie, a hat over the opening and an '
     'ashtray on a cane'),
    ('pod-agal-7fdd1092.jpg', 864, 1152,
     'Парково кошче „Джентълмен“ под ъгъл — шапката, бастунът с пепелника и краката',
     'Park litter bin “Gentleman” at an angle — the hat, the cane with the ashtray and the legs'),
    ('otstrani-pepelnik-5db8fd04.jpg', 864, 1152,
     'Парково кошче „Джентълмен“ отстрани — пепелникът и пластините за закрепване на краката',
     'Park litter bin “Gentleman” from the side — the ashtray and the anchoring plates on the legs'),
    ('dve-koshcheta-431f0f42.jpg', 1152, 864,
     'Две паркови кошчета „Джентълмен“ едно до друго',
     'Two “Gentleman” park litter bins side by side'),
]


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    after = Product.objects.filter(slug=AFTER).first()
    if not after:
        return  # a fresh database: seed_content creates the catalogue
    if not Product.objects.filter(slug=SLUG).exists():
        # make room right after „РИЛА II“
        Product.objects.filter(category=after.category, order__gt=after.order).update(order=F('order') + 1)
    data = {**FIELDS}
    for base in ('name', 'highlight', 'short_description', 'description', 'specifications',
                 'meta_title', 'meta_description'):
        data[base] = data[f'{base}_bg']
    product, _ = Product.objects.update_or_create(
        slug=SLUG, defaults=dict(category=after.category, order=after.order + 1,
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
    dependencies = [('catalog', '0031_sad_za_pepel_tri_sada')]
    operations = [migrations.RunPython(forwards, backwards)]
