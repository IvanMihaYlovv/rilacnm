from urllib.parse import urlsplit

from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from catalog.models import Category, Product
from news.models import News
from projects.models import Client, Project

from .content import SERVICES


class SiteSitemap(Sitemap):
    """Always lists the canonical origin, whatever host the request came in on."""

    protocol = 'https'
    # Every page in both languages, each entry naming its other-language twin (hreflang),
    # with the Bulgarian address as x-default.
    i18n = True
    alternates = True
    x_default = True

    def get_domain(self, site=None):
        return urlsplit(settings.SITE_URL).netloc


class StaticSitemap(SiteSitemap):
    changefreq = 'monthly'

    def items(self):
        names = ['core:home', 'core:about', 'core:services', 'core:faq', 'core:certificates',
                 'core:privacy', 'core:cookies', 'catalog:list', 'projects:eu', 'contacts:page']
        # Empty listings are noindex until there is something on them.
        if (Client.objects.filter(is_published=True).exists()
                or Project.objects.published().filter(kind=Project.Kind.CLIENT).exists()):
            names.append('projects:clients')
        if News.objects.published().exists():
            names.append('news:list')
        return names

    def location(self, item):
        return reverse(item)


class ServiceSitemap(SiteSitemap):
    changefreq = 'monthly'

    def items(self):
        return SERVICES

    def location(self, item):
        return reverse('core:service', kwargs={'slug': item['slug']})


class CategorySitemap(SiteSitemap):
    changefreq = 'monthly'

    def items(self):
        return Category.objects.active().order_by('pk')

    def lastmod(self, category):
        return category.updated_at


class ProductSitemap(SiteSitemap):
    changefreq = 'monthly'

    def items(self):
        return (Product.objects.active().filter(category__is_active=True)
                .select_related('category').prefetch_related('images').order_by('pk'))

    def lastmod(self, product):
        return product.updated_at

    def get_urls(self, *args, **kwargs):
        # Each product page lists its photos (<image:image>), so Google Images finds and credits them.
        urls = super().get_urls(*args, **kwargs)
        for url in urls:
            product = url['item'][0] if isinstance(url['item'], tuple) else url['item']  # i18n: (item, lang)
            url['images'] = [f'{settings.SITE_URL}{i.image.url}' for i in product.images.all()]
        return urls


class ProjectSitemap(SiteSitemap):
    changefreq = 'yearly'

    def items(self):
        return Project.objects.published().order_by('pk')

    def lastmod(self, project):
        return project.updated_at


class NewsSitemap(SiteSitemap):
    changefreq = 'yearly'

    def items(self):
        return News.objects.published().order_by('pk')

    def lastmod(self, item):
        return item.updated_at


sitemaps = {
    'static': StaticSitemap,
    'services': ServiceSitemap,
    'categories': CategorySitemap,
    'products': ProductSitemap,
    'projects': ProjectSitemap,
    'news': NewsSitemap,
}
