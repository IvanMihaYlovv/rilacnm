"""New photos for two products (December 2026).

Бобър: the new studio-white photos of the plain galvanised container become the main gallery, and
the photos that were on the site (brown lid) move under a new colour choice.

Строителен: photos with the PVC cover, the cover as an option, and every colour the 4 m³
container is offered in (black and orange get recoloured photos like red, blue and green have).
The image files are copied into media/ by hand, like every other product photo.
"""
from django.db import migrations

BOBAR = 'podvizhen-konteyner-tip-bobar'
BOBAR_FOLDER = f'products/{BOBAR}/'
BOBAR_COLORS = 'Поцинкован | #b9bdc0 | без боя\nКафяв капак | #8a4b2a'
# (file, alt text, colour) in gallery order; 1800x1200 each.
BOBAR_NEW = [
    ('pocinkovan-obsht-izgled.jpg', 'Подвижен контейнер тип „Бобър“ 1100 л, горещо поцинкован — общ изглед', 'Поцинкован'),
    ('pocinkovan-otpred-i-otstrani.jpg', 'Поцинкован контейнер тип „Бобър“ — изглед отпред и отстрани с механизма на капака', ''),
    ('pocinkovan-mehanizam-otstrani.jpg', 'Поцинкован контейнер тип „Бобър“ — лостовият механизъм за отваряне на капака', ''),
    ('pocinkovan-izgled-otlyavo.jpg', 'Поцинкован контейнер тип „Бобър“ — изглед отляво със светлоотразителните ленти', ''),
    ('pocinkovan-otvoren-kapak.jpg', 'Поцинкован контейнер тип „Бобър“ с отворен куполовиден капак', ''),
    ('kolela-otdolu.jpg', 'Контейнер тип „Бобър“ — колелата и опорите отдолу', ''),
    ('kolelo-detayl.jpg', 'Контейнер тип „Бобър“ — детайл на въртящо се колело Ø 200 мм', ''),
    ('kolelo-sas-spirachka.jpg', 'Контейнер тип „Бобър“ — колело със спирачка', ''),
]
# Photos already on the site: (file, colour). The brown-lid ones answer the new colour choice.
BOBAR_EXISTING = [
    ('obsht-izgled-nov.jpg', 'Кафяв капак'),
    ('izgled-otpred-nov.jpg', 'Кафяв капак'),
    ('izgled-otstrani-nov.jpg', ''),
    ('seriya-v-dvora-nov.jpg', ''),
]

STROITELEN = 'stomanen-konteyner-stroitelen'
STROITELEN_FOLDER = f'products/{STROITELEN}/'
OLD_COLORS = 'Сив | #9a9c9a\nЧервен | #d32f2f\nСин | #1f5aa6\nЗелен | #2e7d32'
NEW_COLORS = 'Сив | #9a9c9a\nЧервен | #d32f2f\nЧерен | #2b2c2b\nЗелен | #2e7d32\nСин | #1f5aa6\nОранжев | #d9822b'
PVC_OPTION = 'Окомплектоване с PVC покривало с ластично въже'
PVC_TEXT = ('Може да се окомплектова с PVC покривало, опънато с ластично въже по куки на стените, '
            'което пази товара от разпиляване и намокряне при превоз.')
# (file, alt text, colour, width, height), inserted after the existing colour photos.
STROITELEN_NEW = [
    ('cheren-nov.jpg', 'Стоманен контейнер за строителни отпадъци, черен', 'Черен', 2000, 1331),
    ('oranzhev-nov.jpg', 'Стоманен контейнер за строителни отпадъци, оранжев', 'Оранжев', 2000, 1331),
    ('pvc-pokrivalo-otstrani.jpg', 'Стоманен контейнер за строителни отпадъци с PVC покривало — изглед отстрани', '', 1800, 1200),
    ('pvc-pokrivalo-otpred.jpg', 'Стоманен контейнер за строителни отпадъци с PVC покривало — изглед отпред', '', 1800, 1200),
    ('pvc-pokrivalo-vazhe.jpg', 'PVC покривалото на строителния контейнер, опънато с ластично въже по куките', '', 1800, 1200),
]


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')

    bobar = Product.objects.filter(slug=BOBAR).first()
    if bobar:
        bobar.colors = BOBAR_COLORS
        bobar.save(update_fields=['colors'])
        ProductImage.objects.filter(product=bobar).update(is_primary=False)
        for order, (name, alt, color) in enumerate(BOBAR_NEW):
            ProductImage.objects.update_or_create(
                product=bobar, image=BOBAR_FOLDER + name,
                defaults=dict(alt_text=alt, color=color, order=order, is_primary=order == 0,
                              width=1800, height=1200))
        for offset, (name, color) in enumerate(BOBAR_EXISTING):
            ProductImage.objects.filter(product=bobar, image=BOBAR_FOLDER + name).update(
                color=color, order=len(BOBAR_NEW) + offset)

    stroitelen = Product.objects.filter(slug=STROITELEN).first()
    if stroitelen:
        if stroitelen.colors in ('', OLD_COLORS):
            stroitelen.colors = NEW_COLORS
        if PVC_OPTION not in stroitelen.options:
            stroitelen.options = '\n'.join(filter(None, [stroitelen.options, PVC_OPTION]))
        if PVC_TEXT not in stroitelen.description:
            stroitelen.description = ' '.join(filter(None, [stroitelen.description, PVC_TEXT]))
        stroitelen.save(update_fields=['colors', 'options', 'description'])
        images = list(ProductImage.objects.filter(product=stroitelen).order_by('-is_primary', 'order', 'pk'))
        coloured = [i for i in images if i.color]
        rest = [i for i in images if not i.color]
        order = 0
        for image in coloured:
            image.order = order
            image.save(update_fields=['order'])
            order += 1
        for name, alt, color, width, height in STROITELEN_NEW:
            ProductImage.objects.update_or_create(
                product=stroitelen, image=STROITELEN_FOLDER + name,
                defaults=dict(alt_text=alt, color=color, order=order, width=width, height=height))
            order += 1
        for image in rest:
            image.order = order
            image.save(update_fields=['order'])
            order += 1


def backwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    ProductImage.objects.filter(product__slug=BOBAR,
                                image__in=[BOBAR_FOLDER + n for n, _, _ in BOBAR_NEW]).delete()
    ProductImage.objects.filter(product__slug=BOBAR).update(color='')
    ProductImage.objects.filter(product__slug=BOBAR, image=BOBAR_FOLDER + 'obsht-izgled-nov.jpg').update(is_primary=True)
    Product.objects.filter(slug=BOBAR).update(colors='')
    ProductImage.objects.filter(product__slug=STROITELEN,
                                image__in=[STROITELEN_FOLDER + n for n, *_ in STROITELEN_NEW]).delete()
    for product in Product.objects.filter(slug=STROITELEN):
        product.colors = OLD_COLORS
        product.options = '\n'.join(o for o in product.options.splitlines() if o != PVC_OPTION)
        product.description = product.description.replace(' ' + PVC_TEXT, '')
        product.save(update_fields=['colors', 'options', 'description'])


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0012_product_variants'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
