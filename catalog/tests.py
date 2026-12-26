import tempfile
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings
from PIL import Image

from core import thumbs

from .models import Category, Product, ProductImage


class CatalogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_content', verbosity=0)
        cls.product = Product.objects.select_related('category').first()

    def test_list_shows_every_active_product(self):
        response = self.client.get('/produkti/')
        for product in Product.objects.select_related('category'):
            self.assertContains(response, f'href="{product.get_absolute_url()}"')

    def test_list_groups_by_category_with_bounded_queries(self):
        # categories, products, product images, custom project examples, footer categories
        with self.assertNumQueries(5):
            self.client.get('/produkti/')

    def test_category_page_shows_only_its_products(self):
        category = Category.objects.get(name='Кофи и съдове')
        response = self.client.get(category.get_absolute_url())
        self.assertContains(response, 'Метална кофа')
        self.assertNotContains(response, 'тип „Бобър“')

    def test_inactive_category_is_404(self):
        category = self.product.category
        Category.objects.filter(pk=category.pk).update(is_active=False)
        self.assertEqual(self.client.get(category.get_absolute_url()).status_code, 404)


class ProductPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_content', verbosity=0)
        cls.product = Product.objects.select_related('category').first()

    def test_renders_with_bounded_queries(self):
        # product+category, its images, related, related images, footer categories, form product choices
        with self.assertNumQueries(6):
            response = self.client.get(self.product.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'<h1 class="product-hero__title">{self.product.name}</h1>', html=False)

    def test_sitemap_lists_product_photos(self):
        self.product.images.create(image=f'products/{self.product.slug}/sitemap-test.jpg', width=10, height=10,
                                   alt_text='x')
        body = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"', body)
        self.assertIn(f'<image:loc>{settings.SITE_URL}/media/products/{self.product.slug}/sitemap-test.jpg'
                      '</image:loc>', body)

    def test_url_is_nested_under_the_category(self):
        self.assertEqual(self.product.get_absolute_url(),
                         f'/produkti/{self.product.category.slug}/{self.product.slug}/')

    def test_wrong_category_in_url_is_404(self):
        other = Category.objects.exclude(pk=self.product.category_id).first()
        response = self.client.get(f'/produkti/{other.slug}/{self.product.slug}/')
        self.assertEqual(response.status_code, 404)

    def test_every_characteristic_is_shown(self):
        product = Product.objects.get(slug='podvizhen-konteyner-tip-bobar')
        response = self.client.get(product.get_absolute_url())
        for key, value in product.specifications.items():
            self.assertContains(response, f'<th scope="row">{key}</th><td>{value}</td>')
        for item in product.standards_list + product.options_list:
            self.assertContains(response, f'<li>{item}</li>')
        self.assertEqual(product.key_specs[0], ('Обем', '1100 л'))

    def test_product_type_markup(self):
        html = self.client.get(self.product.get_absolute_url()).content.decode()
        self.assertIn('<meta property="og:type" content="product">', html)
        self.assertIn('"@type":"Product"', html)

    def test_inquiry_form_preselects_product(self):
        html = self.client.get(self.product.get_absolute_url()).content.decode()
        self.assertIn(f'<option value="{self.product.pk}" selected>', html)

    def test_inactive_product_is_404(self):
        Product.objects.filter(pk=self.product.pk).update(is_active=False)
        self.assertEqual(self.client.get(self.product.get_absolute_url()).status_code, 404)

    def test_home_links_to_product_pages(self):
        self.assertContains(self.client.get('/'), f'href="{self.product.get_absolute_url()}"')

    def test_sitemap_lists_products(self):
        self.assertContains(self.client.get('/sitemap.xml'), self.product.get_absolute_url())


class CustomExamplesTests(TestCase):
    """"Примери за индивидуални проекти" on the catalog page."""

    def make(self, title, **kwargs):
        from projects.models import Project
        return Project.objects.create(title=title, kind=Project.Kind.CLIENT, summary='-', **kwargs)

    def test_shows_only_published_custom_projects_before_the_cta(self):
        self.make('Навес по чертеж', is_custom=True)
        self.make('Стандартна доставка')
        self.make('Скрит индивидуален', is_custom=True, is_published=False)
        html = self.client.get('/produkti/').content.decode()
        self.assertIn('Примери за индивидуални проекти', html)
        self.assertIn('Навес по чертеж', html)
        self.assertNotIn('Стандартна доставка', html)
        self.assertNotIn('Скрит индивидуален', html)
        self.assertLess(html.index('Примери за индивидуални проекти'), html.index('Не намирате точния размер?'))

    def test_hidden_without_custom_projects(self):
        self.make('Стандартна доставка')
        self.assertNotContains(self.client.get('/produkti/'), 'Примери за индивидуални проекти')

    def test_links_to_the_full_list_when_there_are_more(self):
        for i in range(5):
            self.make(f'Индивидуален {i}', is_custom=True)
        response = self.client.get('/produkti/')
        self.assertEqual(len(response.context['custom_examples']), 4)
        self.assertContains(response, 'href="/dovolni-klienti/#izraboteno"')


class SpecSheetTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_content', verbosity=0)

    def test_every_product_has_a_pdf(self):
        for product in Product.objects.select_related('category'):
            response = self.client.get(product.get_spec_sheet_url())
            self.assertEqual(response.status_code, 200, product.slug)
            self.assertEqual(response['Content-Type'], 'application/pdf')
            self.assertTrue(response.content.startswith(b'%PDF'), product.slug)
            # Saved to the visitor's computer, not opened in a viewer tab.
            self.assertTrue(response['Content-Disposition'].startswith('attachment;'), product.slug)

    def test_inactive_product_has_no_pdf(self):
        product = Product.objects.select_related('category').first()
        Product.objects.filter(pk=product.pk).update(is_active=False)
        self.assertEqual(self.client.get(product.get_spec_sheet_url()).status_code, 404)

    def test_product_page_links_the_pdf_and_schema_mentions_it(self):
        product = Product.objects.select_related('category').first()
        response = self.client.get(product.get_absolute_url())
        self.assertContains(response, f'href="{product.get_spec_sheet_url()}"')
        self.assertContains(response, '"DigitalDocument"')


class ProductColorTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_content', verbosity=0)

    def test_set_colours_render_as_swatches(self):
        product = Product.objects.select_related('category').get(slug='konteyneri-za-razdelno-sabirane')
        response = self.client.get(product.get_absolute_url())
        self.assertContains(response, 'data-color-picker')
        self.assertContains(response, '--swatch: #1f5aa6')
        self.assertContains(response, 'value="Жълт"')

    def test_catalog_says_containers_and_park_furniture_come_in_a_choice_of_colours(self):
        page = self.client.get('/produkti/')
        self.assertContains(page, 'Предлагат се в избор от гама цветове', count=2)

    def test_every_product_but_two_offers_a_choice_of_colours_on_the_card(self):
        without = {p.slug for p in Product.objects.all() if not (p.color_choices or p.color_on_request)}
        self.assertEqual(without, {'parkovo-koshche-rila', 'parkovo-koshche-dzhentalmen'})
        self.assertContains(self.client.get('/produkti/'), 'class="card__colours"',
                            count=Product.objects.count() - len(without))

    def test_colour_on_request_next_to_a_wheels_choice_is_not_called_another_colour(self):
        product = Product.objects.select_related('category').get(slug='metalna-kofa')
        response = self.client.get(product.get_absolute_url())
        self.assertContains(response, 'Предлага се в цвят по ваш избор')
        self.assertNotContains(response, 'Друг цвят')

    def test_colour_on_request_shows_a_note_without_swatches(self):
        product = Product.objects.select_related('category').get(slug='parkovo-koshche-rila-ii')
        response = self.client.get(product.get_absolute_url())
        self.assertContains(response, 'цвят по ваш избор')
        self.assertNotContains(response, 'name="product-color"')

    def test_products_without_colours_have_no_picker(self):
        product = Product.objects.select_related('category').get(slug='parkovo-koshche-rila')
        self.assertNotContains(self.client.get(product.get_absolute_url()), 'data-color-picker')

    def test_wheels_option_renders_as_text_chips(self):
        product = Product.objects.select_related('category').get(slug='metalna-kofa')
        response = self.client.get(product.get_absolute_url())
        self.assertContains(response, 'data-color-label="Вариант"')
        self.assertContains(response, '<span class="swatch__chip">С колела</span>', html=True)
        self.assertNotContains(response, 'swatch__dot')

    def test_invalid_hex_is_dropped(self):
        product = Product(colors='Червен | red\nСив | #888 | RAL 7040\n | #fff')
        self.assertEqual(product.color_list, [
            {'name': 'Червен', 'label': 'Червен', 'hex': None, 'note': ''},
            {'name': 'Сив', 'label': 'Сив', 'hex': '#888', 'note': 'RAL 7040'},
        ])


class ColorPhotoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_content', verbosity=0)
        cls.product = Product.objects.select_related('category').get(slug='stomanen-konteyner-bitov')
        for order, color in enumerate(['Сив', 'Червен', '']):
            cls.product.images.create(image=f'products/{cls.product.slug}/{order}.jpg', width=10, height=10,
                                      alt_text=f'снимка {order}', color=color, order=order)

    def test_household_container_offers_grey_red_black(self):
        self.assertEqual([c['name'] for c in self.product.color_list], ['Сив', 'Червен', 'Черен'])

    def test_gallery_slides_carry_their_colour(self):
        response = self.client.get(self.product.get_absolute_url())
        self.assertContains(response, 'data-color="Сив"')
        self.assertContains(response, 'data-color="Червен"')
        self.assertContains(response, 'value="Черен"')


class ResponsiveImageTests(TestCase):
    """Cards and galleries offer smaller WebP copies; the full-size file stays the fallback."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_content', verbosity=0)
        cls.product = Product.objects.select_related('category').get(slug='metalna-kofa')

    def setUp(self):
        self.media = tempfile.TemporaryDirectory()
        self.addCleanup(self.media.cleanup)
        override = override_settings(MEDIA_ROOT=self.media.name)
        override.enable()
        self.addCleanup(override.disable)

    def add_photo(self, name, width, height=None):
        path = Path(self.media.name) / 'products' / self.product.slug / name
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new('RGB', (width, height or width * 3 // 4), '#8a9a92').save(path)
        image = ProductImage(product=self.product, alt_text='Снимка', order=self.product.images.count())
        image.image.name = f'products/{self.product.slug}/{name}'
        image.full_clean()  # also reads the pixel size into width/height, as the admin does
        image.save()
        return image

    def test_card_offers_webp_copies_and_keeps_the_original(self):
        self.add_photo('golyama.jpg', 2000)
        response = self.client.get('/produkti/')
        base = f'/media/thumbs/%s/products/{self.product.slug}/golyama.jpg.webp'
        self.assertContains(response, f'{base % 400} 400w, {base % 800} 800w, {base % 1200} 1200w, '
                                      f'/media/products/{self.product.slug}/golyama.jpg 2000w')
        with Image.open(Path(self.media.name) / (base % 400).removeprefix('/media/')) as thumb:
            self.assertEqual((thumb.format, thumb.width), ('WEBP', 400))

    def test_gallery_serves_a_full_width_webp_instead_of_the_jpg(self):
        image = self.add_photo('shiroka.jpg', 1800)
        base = f'/media/thumbs/%s/products/{self.product.slug}/shiroka.jpg.webp'
        self.assertEqual(thumbs.srcset(image.image.name, image.width, (800, 1400, 2000)),
                         f'{base % 800} 800w, {base % 1400} 1400w, {base % 2000} 1800w')
        with Image.open(Path(self.media.name) / (base % 2000).removeprefix('/media/')) as copy:
            self.assertEqual((copy.format, copy.width), ('WEBP', 1800))

    def test_zoom_shows_every_pixel_from_a_lighter_file_and_leaves_the_original_alone(self):
        image = self.add_photo('zoom.jpg', 1600)
        original = Path(self.media.name) / image.image.name
        Image.effect_noise((1600, 1200), 60).convert('RGB').save(original, quality=98)
        before = original.read_bytes()
        url = thumbs.zoom_url(image.image.name)
        self.assertEqual(url, f'/media/thumbs/zoom/{image.image.name}.webp')
        copy = Path(self.media.name) / url.removeprefix('/media/')
        with Image.open(copy) as picture:
            self.assertEqual((picture.format, picture.size), ('WEBP', (1600, 1200)))
        self.assertLess(copy.stat().st_size, len(before))
        self.assertEqual(original.read_bytes(), before)

    def test_zoom_keeps_an_original_that_is_already_lighter(self):
        image = self.add_photo('leka.jpg', 1600)
        original = Path(self.media.name) / image.image.name
        Image.effect_noise((1600, 1200), 60).convert('RGB').save(original, quality=5)
        self.assertEqual(thumbs.zoom_url(image.image.name), f'/media/{image.image.name}')

    def test_pdf_holds_a_print_sized_photo(self):
        image = self.add_photo('pechat.jpg', 2000)
        original = Path(self.media.name) / image.image.name
        Image.effect_noise((2000, 1500), 60).convert('RGB').save(original, quality=95)
        response = self.client.get(self.product.get_spec_sheet_url())
        self.assertIn(b'/Width 1200', response.content)
        self.assertNotIn(b'/Width 2000', response.content)
        self.assertLess(len(response.content), original.stat().st_size)

    def test_build_images_makes_every_copy_ahead(self):
        image = self.add_photo('vsichki.jpg', 2000)
        call_command('build_images', verbosity=0)
        folders = {p.name for p in (Path(self.media.name) / 'thumbs').iterdir()}
        self.assertEqual(folders, {'160', '320', '400', '800', '1200', '1400', '2000',
                                   'zoom', 'print-1200', 'print-600'})
        self.assertTrue(thumbs.print_path(image.image.name, 600).name.endswith('.jpg.jpg'))

    def test_small_photo_is_never_upscaled(self):
        image = self.add_photo('malka.jpg', 400)
        self.assertEqual(thumbs.srcset(image.image.name, image.width, (400, 800)), '')
        self.assertNotContains(self.client.get('/produkti/'), 'srcset=')

    def test_missing_file_falls_back_to_plain_src(self):
        image = self.add_photo('iztrita.jpg', 2000)
        (Path(self.media.name) / image.image.name).unlink()
        with self.assertLogs('core.thumbs', level='WARNING'):
            response = self.client.get(self.product.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'srcset=')

    def test_gallery_photos_open_in_the_lightbox(self):
        self.add_photo('edno.jpg', 1600)
        self.add_photo('dve.jpg', 1600)
        response = self.client.get(self.product.get_absolute_url())
        self.assertContains(response, 'data-zoom-src=', count=2)
        self.assertContains(response, 'data-lightbox-next')

    def test_no_lightbox_without_photos(self):
        self.assertNotContains(self.client.get(self.product.get_absolute_url()), 'data-lightbox')


class ProductVariantTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_content', verbosity=0)
        cls.product = Product.objects.select_related('category').get(slug='stomanen-konteyner-bitov')
        cls.product.variants = '4 плоски капака\n6 плоски капака'
        cls.product.save()
        for name, variant in [('4', ''), ('6', '6 плоски капака')]:
            cls.product.images.create(image=f'products/{cls.product.slug}/v{name}.jpg', width=10, height=10,
                                      alt_text=f'вариант {name}', variant=variant, order=90)

    def test_variant_picker_and_tagged_slides_render(self):
        response = self.client.get(self.product.get_absolute_url())
        self.assertContains(response, 'data-variant-picker')
        self.assertContains(response, 'name="product-variant" value="6 плоски капака"')
        self.assertContains(response, 'data-variant="6 плоски капака"')
        # Photos with no variant belong to the first one.
        self.assertContains(response, 'data-variant="4 плоски капака"')

    def test_photos_narrow_to_the_default_variant(self):
        photos = self.product.photos(self.product.images.all())
        self.assertTrue(photos)
        self.assertFalse([i for i in photos if i.variant])

    def test_product_without_variants_keeps_every_photo(self):
        product = Product.objects.get(slug='sad-za-pepel')
        self.assertEqual(len(product.photos(product.images.all())), product.images.count())
        self.assertNotContains(self.client.get(product.get_absolute_url()), 'data-variant-picker')


class GentlemanBinTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_content', verbosity=0)

    def test_seeded_right_after_rila_ii_in_park_furniture(self):
        slugs = list(Product.objects.filter(category__slug='parkovo-obzavezhdane')
                     .order_by('order').values_list('slug', flat=True))
        self.assertEqual(slugs.index('parkovo-koshche-dzhentalmen'), slugs.index('parkovo-koshche-rila-ii') + 1)
        page = self.client.get('/produkti/parkovo-obzavezhdane/parkovo-koshche-dzhentalmen/')
        self.assertContains(page, 'Парково кошче „Джентълмен“')
        self.assertContains(page, 'пепелник на бастун')


class RaklaLineupTests(TestCase):
    """Ракла I (standard lid), II (round opening) and III (black and blue lid), each with swatches."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_content', verbosity=0)

    def test_three_raklas_in_order(self):
        slugs = list(Product.objects.filter(category__slug='konteyneri-za-otpadatsi')
                     .order_by('order').values_list('slug', flat=True))
        r1 = slugs.index('podvizhen-konteyner-tip-rakla')
        self.assertEqual(slugs[r1 + 1:r1 + 3], ['podvizhen-konteyner-tip-rakla-ii', 'podvizhen-konteyner-tip-rakla-iii'])
        self.assertIn('кръгъл отвор', Product.objects.get(slug='podvizhen-konteyner-tip-rakla-ii').short_description)
        self.assertIn('черно-син', Product.objects.get(slug='podvizhen-konteyner-tip-rakla-iii').short_description)

    def test_each_rakla_offers_the_container_palette_with_its_own_colour_first(self):
        first = {'podvizhen-konteyner-tip-rakla': 'Зелен', 'podvizhen-konteyner-tip-rakla-ii': 'Черен',
                 'podvizhen-konteyner-tip-rakla-iii': 'Черно-син'}
        for slug, colour in first.items():
            names = [c['name'] for c in Product.objects.get(slug=slug).color_list]
            self.assertEqual(names[0], colour)
            self.assertTrue({'Сив', 'Червен', 'Черен', 'Зелен', 'Син', 'Оранжев'} <= set(names), slug)

    def test_rakla_iii_page_names_its_colour_in_english(self):
        # English product texts come from the migrations, not seed_content; the swatch label is gettext.
        page = self.client.get('/en/produkti/konteyneri-za-otpadatsi/podvizhen-konteyner-tip-rakla-iii/')
        self.assertContains(page, 'Black and blue')

    def test_every_rakla_swatch_has_a_lid_photo(self):
        # The recoloured photos live in media/ (outside git), so check the migration that adds them.
        import importlib
        lids = importlib.import_module('catalog.migrations.0035_rakla_lid_colours')
        own = {'podvizhen-konteyner-tip-rakla': {'Зелен'},
               'podvizhen-konteyner-tip-rakla-ii': {'Черен'}, 'podvizhen-konteyner-tip-rakla-iii': {'Черно-син'}}
        for slug, (_, files) in lids.PRODUCTS.items():
            swatches = {c['name'] for c in Product.objects.get(slug=slug).color_list}
            photos = {lids.NAMES[k][0] for k in files} | own[slug]
            self.assertEqual(swatches, photos, slug)

    def test_bobar_has_lid_buttons_and_a_photo_per_painted_colour(self):
        import importlib
        mig = importlib.import_module('catalog.migrations.0038_bobar_lid_buttons_and_colours')
        bobar = Product.objects.get(slug='podvizhen-konteyner-tip-bobar')
        self.assertEqual(bobar.variant_list, ['Поцинкован капак', 'Боядисан капак'])
        swatches = [c['name'] for c in bobar.color_list]
        self.assertEqual(swatches[0], 'Кафяв')
        self.assertEqual(set(swatches), {'Кафяв'} | {colour for colour, _, _ in mig.NAMES.values()})
        self.assertEqual(bobar.colors, mig.COLORS)
        page = self.client.get('/en/produkti/konteyneri-za-otpadatsi/podvizhen-konteyner-tip-bobar/')
        self.assertContains(page, 'Painted lid')
        self.assertContains(page, 'Brown')

    def test_new_products_are_in_the_home_page_products_section(self):
        import importlib
        mig = importlib.import_module('catalog.migrations.0039_feature_new_products')
        Product.objects.filter(slug__in=mig.SLUGS).update(is_featured=False)
        mig.forwards(__import__('django.apps', fromlist=['apps']).apps, None)
        home = self.client.get('/')
        for slug in mig.SLUGS:
            self.assertContains(home, f'/{slug}/')

    def test_galvanised_lid_is_its_own_button_not_a_colour(self):
        r1 = Product.objects.get(slug='podvizhen-konteyner-tip-rakla')
        self.assertEqual(r1.variant_list, ['Пластмасов капак', 'Поцинкован капак'])
        self.assertNotIn('Поцинкован', [c['name'] for c in r1.color_list])
        page = self.client.get('/en/produkti/konteyneri-za-otpadatsi/podvizhen-konteyner-tip-rakla/')
        self.assertContains(page, 'Galvanised lid')


class ImportedPlasticBinTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_content', verbosity=0)

    def test_after_the_metal_bin_and_on_the_home_page(self):
        slugs = list(Product.objects.filter(category__slug='kofi-i-sadove')
                     .order_by('order').values_list('slug', flat=True))
        self.assertEqual(slugs, ['metalna-kofa', 'plastmasova-kofa-s-kolela', 'sad-za-pepel'])
        self.assertContains(self.client.get('/'), '/produkti/kofi-i-sadove/plastmasova-kofa-s-kolela/')

    def test_not_presented_as_our_own_production(self):
        own, imported = 'Собствено производство в гр. Рила', 'Вносен продукт'
        page = self.client.get('/produkti/kofi-i-sadove/plastmasova-kofa-s-kolela/')
        self.assertContains(page, imported)
        self.assertContains(page, 'Всякакъв текст по ваш избор върху кофата')
        for claim in (own, 'Сертифицирано качество', '"manufacturer"'):
            self.assertNotContains(page, claim)
        page = self.client.get('/produkti/kofi-i-sadove/metalna-kofa/')
        self.assertContains(page, own)
        self.assertContains(page, '"manufacturer"')
        self.assertNotContains(page, imported)


class SuitableForTests(TestCase):
    def test_every_product_says_what_it_is_for(self):
        call_command('seed_content', verbosity=0)
        self.assertFalse(Product.objects.filter(suitable_for_bg=''))
        product = Product.objects.get(slug='sad-za-pepel')
        self.assertContains(self.client.get(product.get_absolute_url()), 'Подходящо за:')
