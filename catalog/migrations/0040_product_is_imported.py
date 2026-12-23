from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('catalog', '0039_feature_new_products')]
    operations = [
        migrations.AddField(
            model_name='product', name='is_imported',
            field=models.BooleanField(
                default=False, verbose_name='внос',
                help_text='Продуктът не се произвежда от нас: страницата не го показва като собствено производство.')),
    ]
