"""Every product photo and drawing gets a safe, content-hashed name (see core.uploads).

`<latin-slug>-<8 hex of the file's SHA-256>.<ext>`: plain a-z/0-9/hyphens, and a new name whenever
the picture changes, so no browser, CDN or thumbnail cache can ever show an old photo.

On a server the files are renamed on disk too when they are still under their old names; if the
renamed media folder was uploaded already, only the database is updated. Old thumbnails under
media/thumbs/ are left behind and can be deleted (they are rebuilt on demand).
Not reversible: going back leaves the names as they are.
"""
import os

from django.conf import settings
from django.db import migrations

RENAME = {
    'products/konteyner-za-rastitelni-otpadatsi/otgore-vatreshnost.jpg': 'products/konteyner-za-rastitelni-otpadatsi/otgore-vatreshnost-7982cdc0.jpg',
    'products/konteyner-za-rastitelni-otpadatsi/otpred-nadpis.jpg': 'products/konteyner-za-rastitelni-otpadatsi/otpred-nadpis-f97e6d25.jpg',
    'products/konteyner-za-rastitelni-otpadatsi/pod-agal-nadpis.jpg': 'products/konteyner-za-rastitelni-otpadatsi/pod-agal-nadpis-3ce03b42.jpg',
    'products/konteyner-za-rastitelni-otpadatsi/stack-tri.jpg': 'products/konteyner-za-rastitelni-otpadatsi/stack-tri-816fdbf1.jpg',
    'products/konteyneri-za-razdelno-sabirane/sin-kapak.jpg': 'products/konteyneri-za-razdelno-sabirane/sin-kapak-62917980.jpg',
    'products/konteyneri-za-razdelno-sabirane/tri-kontejnera.jpg': 'products/konteyneri-za-razdelno-sabirane/tri-kontejnera-84c10141.jpg',
    'products/konteyneri-za-razdelno-sabirane/zelen-kapak.jpg': 'products/konteyneri-za-razdelno-sabirane/zelen-kapak-02f677c3.jpg',
    'products/konteyneri-za-razdelno-sabirane/zhalt-kapak.jpg': 'products/konteyneri-za-razdelno-sabirane/zhalt-kapak-3d5db1ce.jpg',
    'products/metalna-kofa/dano-otdolu.jpg': 'products/metalna-kofa/dano-otdolu-b33bee57.jpg',
    'products/metalna-kofa/dano-otgore.jpg': 'products/metalna-kofa/dano-otgore-b116749d.jpg',
    'products/metalna-kofa/kapak-otgore.jpg': 'products/metalna-kofa/kapak-otgore-b78b0d14.jpg',
    'products/metalna-kofa/otvorena.jpg': 'products/metalna-kofa/otvorena-e4f9b818.jpg',
    'products/metalna-kofa/s-kolela.jpg': 'products/metalna-kofa/s-kolela-5db5ce7d.jpg',
    'products/metalna-kofa/vatreshnost.jpg': 'products/metalna-kofa/vatreshnost-16215744.jpg',
    'products/metalna-kofa/zatvorena.jpg': 'products/metalna-kofa/zatvorena-d32e64d7.jpg',
    'products/parkovo-koshche-dekorativen/kosh-grafit.jpg': 'products/parkovo-koshche-dekorativen/kosh-grafit-bef5df01.jpg',
    'products/parkovo-koshche-dekorativen/kosh-sinyo.jpg': 'products/parkovo-koshche-dekorativen/kosh-sinyo-00913e2c.jpg',
    'products/parkovo-koshche-dekorativen/kosh-zeleno.jpg': 'products/parkovo-koshche-dekorativen/kosh-zeleno-d55033bd.jpg',
    'products/parkovo-koshche-dekorativen/kosh-zhalto.jpg': 'products/parkovo-koshche-dekorativen/kosh-zhalto-7b80b8a8.jpg',
    'products/parkovo-koshche-dekorativen/tri-tsvyata.jpg': 'products/parkovo-koshche-dekorativen/tri-tsvyata-e9e11a8c.jpg',
    'products/parkovo-koshche-rila-ii/3d-model-pepelnik.jpg': 'products/parkovo-koshche-rila-ii/3d-model-pepelnik-7ea98df1.jpg',
    'products/parkovo-koshche-rila-ii/rila2-chetiri-tsvyata.jpg': 'products/parkovo-koshche-rila-ii/rila2-chetiri-tsvyata-3565cbc4.jpg',
    'products/parkovo-koshche-rila-ii/rila2-grafit.jpg': 'products/parkovo-koshche-rila-ii/rila2-grafit-37597d55.jpg',
    'products/parkovo-koshche-rila-ii/rila2-pepelnik-otpred.jpg': 'products/parkovo-koshche-rila-ii/rila2-pepelnik-otpred-1b11a8f5.jpg',
    'products/parkovo-koshche-rila-ii/rila2-pepelnik-otstrani.jpg': 'products/parkovo-koshche-rila-ii/rila2-pepelnik-otstrani-d05048f9.jpg',
    'products/parkovo-koshche-rila-ii/rila2-sinyo-byal-kapak.jpg': 'products/parkovo-koshche-rila-ii/rila2-sinyo-byal-kapak-04d59aca.jpg',
    'products/parkovo-koshche-rila-ii/rila2-sinyo.jpg': 'products/parkovo-koshche-rila-ii/rila2-sinyo-3b0c3dc6.jpg',
    'products/parkovo-koshche-rila-ii/rila2-zeleno.jpg': 'products/parkovo-koshche-rila-ii/rila2-zeleno-af8141a2.jpg',
    'products/parkovo-koshche-rila/kosche-otgore.jpg': 'products/parkovo-koshche-rila/kosche-otgore-3f0b56eb.jpg',
    'products/parkovo-koshche-rila/kosche-otvoreno.jpg': 'products/parkovo-koshche-rila/kosche-otvoreno-ac1ca75f.jpg',
    'products/parkovo-koshche-rila/kosche-zatvoreno.jpg': 'products/parkovo-koshche-rila/kosche-zatvoreno-bbaa099d.jpg',
    'products/peyki-i-sadove-za-tsvetya/dve-peyki.jpg': 'products/peyki-i-sadove-za-tsvetya/dve-peyki-2bfa9a34.jpg',
    'products/peyki-i-sadove-za-tsvetya/peyka-3d-model.jpg': 'products/peyki-i-sadove-za-tsvetya/peyka-3d-model-d2ab3f24.jpg',
    'products/peyki-i-sadove-za-tsvetya/peyka.jpg': 'products/peyki-i-sadove-za-tsvetya/peyka-8af1e459.jpg',
    'products/podvizhen-konteyner-tip-bobar/drawing/chertezh-razmeri.jpg': 'products/podvizhen-konteyner-tip-bobar/drawing/chertezh-razmeri-3b600c4c.jpg',
    'products/podvizhen-konteyner-tip-bobar/izgled-otstrani-nov.jpg': 'products/podvizhen-konteyner-tip-bobar/izgled-otstrani-nov-6c41bd2a.jpg',
    'products/podvizhen-konteyner-tip-bobar/kafyav-kapak-obsht-izgled.jpg': 'products/podvizhen-konteyner-tip-bobar/kafyav-kapak-obsht-izgled-eba4aed7.jpg',
    'products/podvizhen-konteyner-tip-bobar/kafyav-kapak-otpred.jpg': 'products/podvizhen-konteyner-tip-bobar/kafyav-kapak-otpred-812cc40f.jpg',
    'products/podvizhen-konteyner-tip-bobar/kolela-otdolu.jpg': 'products/podvizhen-konteyner-tip-bobar/kolela-otdolu-0e9c1433.jpg',
    'products/podvizhen-konteyner-tip-bobar/kolelo-detayl.jpg': 'products/podvizhen-konteyner-tip-bobar/kolelo-detayl-be77cd58.jpg',
    'products/podvizhen-konteyner-tip-bobar/kolelo-sas-spirachka.jpg': 'products/podvizhen-konteyner-tip-bobar/kolelo-sas-spirachka-2cf89ffc.jpg',
    'products/podvizhen-konteyner-tip-bobar/pocinkovan-kapak-obsht-izgled.jpg': 'products/podvizhen-konteyner-tip-bobar/pocinkovan-kapak-obsht-izgled-8a69a1e9.jpg',
    'products/podvizhen-konteyner-tip-bobar/pocinkovan-kapak-otpred.jpg': 'products/podvizhen-konteyner-tip-bobar/pocinkovan-kapak-otpred-46e530d9.jpg',
    'products/podvizhen-konteyner-tip-bobar/seriya-v-dvora-nov.jpg': 'products/podvizhen-konteyner-tip-bobar/seriya-v-dvora-nov-447cc6ca.jpg',
    'products/podvizhen-konteyner-tip-rakla-ii/detayl.jpg': 'products/podvizhen-konteyner-tip-rakla-ii/detayl-fecaeee4.jpg',
    'products/podvizhen-konteyner-tip-rakla-ii/kapak-otzad.jpg': 'products/podvizhen-konteyner-tip-rakla-ii/kapak-otzad-c2d70178.jpg',
    'products/podvizhen-konteyner-tip-rakla-ii/otvoren-bez-kapak.jpg': 'products/podvizhen-konteyner-tip-rakla-ii/otvoren-bez-kapak-63577e0b.jpg',
    'products/podvizhen-konteyner-tip-rakla-ii/otvoren-kapak.jpg': 'products/podvizhen-konteyner-tip-rakla-ii/otvoren-kapak-9c6828f7.jpg',
    'products/podvizhen-konteyner-tip-rakla-ii/zatvoren.jpg': 'products/podvizhen-konteyner-tip-rakla-ii/zatvoren-daff347b.jpg',
    'products/podvizhen-konteyner-tip-rakla/cheren-obsht-izgled.jpg': 'products/podvizhen-konteyner-tip-rakla/cheren-obsht-izgled-0f8653ab.jpg',
    'products/podvizhen-konteyner-tip-rakla/cheren-otpred.jpg': 'products/podvizhen-konteyner-tip-rakla/cheren-otpred-963e73b7.jpg',
    'products/podvizhen-konteyner-tip-rakla/cheren-otstrani-otvoren.jpg': 'products/podvizhen-konteyner-tip-rakla/cheren-otstrani-otvoren-e90fb711.jpg',
    'products/podvizhen-konteyner-tip-rakla/cheren-otvoreno-kapache.jpg': 'products/podvizhen-konteyner-tip-rakla/cheren-otvoreno-kapache-0e4396c4.jpg',
    'products/podvizhen-konteyner-tip-rakla/studio-metalen-kapak.jpg': 'products/podvizhen-konteyner-tip-rakla/studio-metalen-kapak-36e2dde4.jpg',
    'products/podvizhen-konteyner-tip-rakla/studio-otpred.jpg': 'products/podvizhen-konteyner-tip-rakla/studio-otpred-e22e49cf.jpg',
    'products/podvizhen-konteyner-tip-rakla/studio-otstrani-otvoren.jpg': 'products/podvizhen-konteyner-tip-rakla/studio-otstrani-otvoren-b4d6c144.jpg',
    'products/podvizhen-konteyner-tip-rakla/studio-zelen-kapak.jpg': 'products/podvizhen-konteyner-tip-rakla/studio-zelen-kapak-30816850.jpg',
    'products/sad-za-pepel/dva-sada.jpg': 'products/sad-za-pepel/dva-sada-c7a145ad.jpg',
    'products/sad-za-pepel/otpred-otgore.jpg': 'products/sad-za-pepel/otpred-otgore-82b92af9.jpg',
    'products/sad-za-pepel/otpred.jpg': 'products/sad-za-pepel/otpred-fd6b26ce.jpg',
    'products/sad-za-pepel/pod-agal.jpg': 'products/sad-za-pepel/pod-agal-48ed36ee.jpg',
    'products/stomanen-konteyner-bitov/3d-model-kapatsi.jpg': 'products/stomanen-konteyner-bitov/3d-model-kapatsi-4312bfa5.jpg',
    'products/stomanen-konteyner-bitov/6vrati-cheren.jpg': 'products/stomanen-konteyner-bitov/6vrati-cheren-ec075a84.jpg',
    'products/stomanen-konteyner-bitov/6vrati-cherven.jpg': 'products/stomanen-konteyner-bitov/6vrati-cherven-ea503a92.jpg',
    'products/stomanen-konteyner-bitov/6vrati-oranzhev.jpg': 'products/stomanen-konteyner-bitov/6vrati-oranzhev-7eaa231b.jpg',
    'products/stomanen-konteyner-bitov/6vrati-otstrani.jpg': 'products/stomanen-konteyner-bitov/6vrati-otstrani-37b66ce9.jpg',
    'products/stomanen-konteyner-bitov/6vrati-sin.jpg': 'products/stomanen-konteyner-bitov/6vrati-sin-0f386a7b.jpg',
    'products/stomanen-konteyner-bitov/6vrati-siv.jpg': 'products/stomanen-konteyner-bitov/6vrati-siv-a1270221.jpg',
    'products/stomanen-konteyner-bitov/6vrati-ugal.jpg': 'products/stomanen-konteyner-bitov/6vrati-ugal-102ea401.jpg',
    'products/stomanen-konteyner-bitov/6vrati-zelen.jpg': 'products/stomanen-konteyner-bitov/6vrati-zelen-498cc128.jpg',
    'products/stomanen-konteyner-bitov/cheren.jpg': 'products/stomanen-konteyner-bitov/cheren-63351426.jpg',
    'products/stomanen-konteyner-bitov/cherven.jpg': 'products/stomanen-konteyner-bitov/cherven-5c6c3390.jpg',
    'products/stomanen-konteyner-bitov/izgled-otpred-i-otstrani.jpg': 'products/stomanen-konteyner-bitov/izgled-otpred-i-otstrani-3e1bc931.jpg',
    'products/stomanen-konteyner-bitov/oporen-profil-detayl.jpg': 'products/stomanen-konteyner-bitov/oporen-profil-detayl-24f9c260.jpg',
    'products/stomanen-konteyner-bitov/oranzhev.jpg': 'products/stomanen-konteyner-bitov/oranzhev-c41e9a39.jpg',
    'products/stomanen-konteyner-bitov/otvoren-vatreshnost.jpg': 'products/stomanen-konteyner-bitov/otvoren-vatreshnost-7a0a8199.jpg',
    'products/stomanen-konteyner-bitov/sin.jpg': 'products/stomanen-konteyner-bitov/sin-a07b3c1c.jpg',
    'products/stomanen-konteyner-bitov/siv.jpg': 'products/stomanen-konteyner-bitov/siv-69e2dbf9.jpg',
    'products/stomanen-konteyner-bitov/stranichen-izgled.jpg': 'products/stomanen-konteyner-bitov/stranichen-izgled-aba7c68d.jpg',
    'products/stomanen-konteyner-bitov/tsapfi-detayl.jpg': 'products/stomanen-konteyner-bitov/tsapfi-detayl-1dbc9490.jpg',
    'products/stomanen-konteyner-bitov/v-tseha-otvoreni-kapatsi.jpg': 'products/stomanen-konteyner-bitov/v-tseha-otvoreni-kapatsi-5f301a0b.jpg',
    'products/stomanen-konteyner-bitov/zelen.jpg': 'products/stomanen-konteyner-bitov/zelen-9eeb4b1e.jpg',
    'products/stomanen-konteyner-stroitelen/3d-model-vatreshnost.jpg': 'products/stomanen-konteyner-stroitelen/3d-model-vatreshnost-526abb97.jpg',
    'products/stomanen-konteyner-stroitelen/cheren-nov.jpg': 'products/stomanen-konteyner-stroitelen/cheren-nov-be5f9f52.jpg',
    'products/stomanen-konteyner-stroitelen/cherven-nov.jpg': 'products/stomanen-konteyner-stroitelen/cherven-nov-18ab72c1.jpg',
    'products/stomanen-konteyner-stroitelen/dano-otdolu.jpg': 'products/stomanen-konteyner-stroitelen/dano-otdolu-21646d14.jpg',
    'products/stomanen-konteyner-stroitelen/drawing/chertezh-razmeri.jpg': 'products/stomanen-konteyner-stroitelen/drawing/chertezh-razmeri-e2f996a4.jpg',
    'products/stomanen-konteyner-stroitelen/izgled-drugata-strana.jpg': 'products/stomanen-konteyner-stroitelen/izgled-drugata-strana-27dbd66f.jpg',
    'products/stomanen-konteyner-stroitelen/izgled-otpred.jpg': 'products/stomanen-konteyner-stroitelen/izgled-otpred-0f788f46.jpg',
    'products/stomanen-konteyner-stroitelen/obsht-izgled.jpg': 'products/stomanen-konteyner-stroitelen/obsht-izgled-01470f2e.jpg',
    'products/stomanen-konteyner-stroitelen/oranzhev-nov.jpg': 'products/stomanen-konteyner-stroitelen/oranzhev-nov-e48a5940.jpg',
    'products/stomanen-konteyner-stroitelen/pvc-pokrivalo-otpred.jpg': 'products/stomanen-konteyner-stroitelen/pvc-pokrivalo-otpred-e3a81d27.jpg',
    'products/stomanen-konteyner-stroitelen/pvc-pokrivalo-otstrani.jpg': 'products/stomanen-konteyner-stroitelen/pvc-pokrivalo-otstrani-a736b96d.jpg',
    'products/stomanen-konteyner-stroitelen/pvc-pokrivalo-vazhe.jpg': 'products/stomanen-konteyner-stroitelen/pvc-pokrivalo-vazhe-f7b2a5cc.jpg',
    'products/stomanen-konteyner-stroitelen/sin-nov.jpg': 'products/stomanen-konteyner-stroitelen/sin-nov-a950e6a9.jpg',
    'products/stomanen-konteyner-stroitelen/tsapfi-detayl.jpg': 'products/stomanen-konteyner-stroitelen/tsapfi-detayl-1d2f167f.jpg',
    'products/stomanen-konteyner-stroitelen/v-kamion.jpg': 'products/stomanen-konteyner-stroitelen/v-kamion-02e01f48.jpg',
    'products/stomanen-konteyner-stroitelen/vatreshnost-dano.jpg': 'products/stomanen-konteyner-stroitelen/vatreshnost-dano-b11ccd8d.jpg',
    'products/stomanen-konteyner-stroitelen/vatreshnost.jpg': 'products/stomanen-konteyner-stroitelen/vatreshnost-e2b51cf9.jpg',
    'products/stomanen-konteyner-stroitelen/zavaren-ragab-detayl.jpg': 'products/stomanen-konteyner-stroitelen/zavaren-ragab-detayl-cc83639a.jpg',
    'products/stomanen-konteyner-stroitelen/zelen-nov.jpg': 'products/stomanen-konteyner-stroitelen/zelen-nov-a33b3413.jpg',
}


def move(old, new):
    root = settings.MEDIA_ROOT
    src, dst = os.path.join(root, old), os.path.join(root, new)
    if os.path.exists(src) and not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        os.replace(src, dst)
    return os.path.exists(dst)


def forwards(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    ProductImage = apps.get_model('catalog', 'ProductImage')
    # values_list, not model instances: loading an ImageField with width/height fields opens the
    # file, which would fail for a photo already moved to its new name
    for pk, name in ProductImage.objects.values_list('pk', 'image'):
        new = RENAME.get(name)
        if new and move(name, new):
            ProductImage.objects.filter(pk=pk).update(image=new)
    for pk, name in Product.objects.exclude(drawing='').values_list('pk', 'drawing'):
        new = RENAME.get(name)
        if new and move(name, new):
            Product.objects.filter(pk=pk).update(drawing=new)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0028_category_note')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
