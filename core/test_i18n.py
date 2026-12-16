"""The English version: its addresses, language signals for search engines, and translated text."""
import re

from django.utils import translation

from catalog.models import Category, Product

from .tests import SeededTestCase


def bg_url(obj):
    """The Bulgarian address, whatever language an earlier request in the test left active."""
    with translation.override('bg'):
        return obj.get_absolute_url()


class LanguageUrlTests(SeededTestCase):
    def test_bulgarian_stays_at_the_root_and_english_lives_under_en(self):
        bg = self.client.get('/')
        en = self.client.get('/en/')
        self.assertContains(bg, '<html lang="bg"')
        self.assertContains(en, '<html lang="en"')
        self.assertContains(en, 'Metal containers')

    def test_browser_language_never_redirects_or_switches_the_page(self):
        # Search engines crawl without Accept-Language; visitors must see what the address says.
        response = self.client.get('/', HTTP_ACCEPT_LANGUAGE='en')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<html lang="bg"')

    def test_no_language_cookie_is_set(self):
        response = self.client.get('/en/')
        self.assertNotIn('django_language', response.cookies)

    def test_every_public_page_has_an_english_twin(self):
        for url in self.public_urls():
            response = self.client.get(f'/en{url}')
            self.assertEqual(response.status_code, 200, url)
            self.assertContains(response, '<html lang="en"', msg_prefix=url)

    def test_pages_link_both_versions_with_hreflang(self):
        url = bg_url(self.product)
        for path in (url, f'/en{url}'):
            html = self.client.get(path).content.decode()
            self.assertIn(f'hreflang="bg" href="https://www.rila-cnm.eu{url}"', html, path)
            self.assertIn(f'hreflang="en" href="https://www.rila-cnm.eu/en{url}"', html, path)
            self.assertIn(f'hreflang="x-default" href="https://www.rila-cnm.eu{url}"', html, path)

    def test_language_switch_links_to_the_same_page(self):
        html = self.client.get('/en/kontakti/').content.decode()
        self.assertRegex(html, r'<a [^>]*href="/kontakti/"[^>]*hreflang="bg"')
        html = self.client.get('/proekti/realizirani/?vid=standartni').content.decode()
        self.assertRegex(html, r'<a [^>]*href="/en/proekti/realizirani/\?vid=standartni"[^>]*hreflang="en"')

    def test_sitemap_lists_both_languages_with_alternates(self):
        body = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('<loc>https://www.rila-cnm.eu/en/za-nas/</loc>', body)
        self.assertIn('hreflang="en" href="https://www.rila-cnm.eu/en/za-nas/"', body)
        self.assertIn('hreflang="x-default" href="https://www.rila-cnm.eu/za-nas/"', body)

    def test_structured_data_names_the_page_language(self):
        html = self.client.get('/en/').content.decode()
        self.assertIn('"inLanguage":"en-GB"', html)
        self.assertNotIn('"inLanguage":"bg-BG"', html)


class EnglishContentTests(SeededTestCase):
    def test_colour_names_are_translated_but_keep_their_key(self):
        product = Product.objects.select_related('category').get(slug='stomanen-konteyner-bitov')
        html = self.client.get(f'/en{bg_url(product)}').content.decode()
        # The value ties the swatch to its photos, so it stays Bulgarian; the visitor reads English.
        self.assertIn('value="Сив" data-label="Grey"', html)
        self.assertIn('<span class="visually-hidden">Grey</span>', html)
        self.assertNotIn('>Сив<', html)

    def test_untranslated_database_text_falls_back_to_bulgarian(self):
        html = self.client.get(f'/en{bg_url(self.product)}').content.decode()
        self.assertIn(self.product.name_bg, html)

    def test_form_labels_and_errors_are_in_english(self):
        response = self.client.post('/en/zapitvane/', {}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        text = response.content.decode()
        self.assertNotRegex(text, '[А-Яа-я]')

    def test_legal_pages_exist_in_both_languages(self):
        for url, bg, en in (('/poveritelnost/', 'Администратор на данните', 'Data controller'),
                            ('/biskvitki/', 'csrftoken', 'Strictly necessary cookies are exempt')):
            self.assertContains(self.client.get(url), bg)
            self.assertContains(self.client.get(f'/en{url}'), en)

    def test_footer_links_the_cookie_policy(self):
        self.assertContains(self.client.get('/'), 'href="/biskvitki/"')
        self.assertContains(self.client.get('/en/'), 'href="/en/biskvitki/"')

    def test_english_pages_have_no_cyrillic_interface_text(self):
        # Database text may fall back to Bulgarian; everything the templates write must be English.
        html = self.client.get('/en/kontakti/').content.decode()
        html = re.sub(r'<script.*?</script>', '', html, flags=re.S)
        allowed = {'Български'}  # the language switch names Bulgarian in Bulgarian
        found = {m for m in re.findall(r'[А-Яа-я][А-Яа-я „“-]*', html)} - allowed
        products = set(Product.objects.values_list('name_bg', flat=True))
        products |= set(Category.objects.values_list('name_bg', flat=True))
        leftovers = {f for f in found if not any(f.strip() in p for p in products)}
        self.assertFalse(leftovers, leftovers)
