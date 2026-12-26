"""What every product is for, taken from its description."""
from django.db import migrations

TEXTS = {
    'podvizhen-konteyner-tip-bobar':
        ('битови отпадъци в населени места',
         'household waste in towns and villages'),
    'podvizhen-konteyner-tip-rakla':
        ('битови отпадъци в населени места',
         'household waste in towns and villages'),
    'podvizhen-konteyner-tip-rakla-ii':
        ('битови отпадъци, които се изхвърлят през отвора, без да се вдига целият капак',
         'household waste dropped in through the opening, without lifting the whole lid'),
    'podvizhen-konteyner-tip-rakla-iii':
        ('битови отпадъци в населени места',
         'household waste in towns and villages'),
    'stomanen-konteyner-bitov':
        ('битови и индустриални отпадъци, когато трябва по-голям обем на едно място',
         'household and industrial waste where a larger volume is needed in one place'),
    'stomanen-konteyner-stroitelen':
        ('строителни отпадъци, хоросан и промишлен отпадък',
         'construction waste, mortar and industrial waste'),
    'konteyner-za-rastitelni-otpadatsi':
        ('клони, окосена трева и есенни листа',
         'branches, cut grass and autumn leaves'),
    'konteyneri-za-razdelno-sabirane':
        ('разделно събиране на хартия, стъкло и пластмаса',
         'separate collection of paper, glass and plastic'),
    'metalna-kofa':
        ('битови отпадъци в домове и малки населени места',
         'household waste in homes and small villages'),
    'plastmasova-kofa-s-kolela':
        ('битови отпадъци у дома или във фирмата',
         'household waste at home or at work'),
    'sad-za-pepel':
        ('пепел от отоплението през зимата',
         'ash from heating in winter'),
    'parkovo-koshche-dekorativen':
        ('леки отпадъци в паркове и градини: хартии, закуски и листа',
         'light waste in parks and gardens: paper, snacks and leaves'),
    'parkovo-koshche-rila':
        ('паркове, градини и малки населени места',
         'parks, gardens and small villages'),
    'parkovo-koshche-rila-ii':
        ('хартии, пластмаси и фасове в паркове и на обществени места',
         'paper, plastic and cigarette ends in parks and public places'),
    'parkovo-koshche-dzhentalmen':
        ('паркове, площади, градини и входове на заведения',
         'parks, squares, gardens and restaurant entrances'),
    'peyki-i-sadove-za-tsvetya':
        ('градски и паркови пространства',
         'urban and park spaces'),
}


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    for slug, (bg, en) in TEXTS.items():
        Product.objects.filter(slug=slug).update(suitable_for=bg, suitable_for_bg=bg, suitable_for_en=en)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0043_product_suitable_for')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
