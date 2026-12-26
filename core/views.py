from datetime import date, timedelta

from django.conf import settings
from django.db.models import Count, Q
from django.http import Http404, HttpResponse
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_GET
from django.views.generic import RedirectView, TemplateView
from django.utils.translation import gettext_lazy as _

from catalog.models import Category, Product
from news.models import News
from projects.clients import client_list
from projects.models import Project

from .content import (CAPACITY, CLIENTS, COMPANY, FAQ, HISTORY, LEGACY_PAGES, LEGACY_PRODUCTS,
                      MISSION, PRODUCT_CERTIFICATES, QUALITY_POLICY, REVIEWS, SAMPLE_REVIEWS, SERVICES,
                      SERVICES_BY_SLUG, STATS)
from .seo import SeoPageMixin, faq_node, item_list_node, service_node


def service_url(service):
    return reverse('core:service', kwargs={'slug': service['slug']})


def home_reviews():
    """The home page's reviews, or None. Samples appear only where SHOW_SAMPLE_REVIEWS is on."""
    source, is_sample = REVIEWS, False
    if not source['items'] and settings.SHOW_SAMPLE_REVIEWS:
        source, is_sample = SAMPLE_REVIEWS, True
    if not source['items']:
        return None
    return {**source, 'is_sample': is_sample,
            'items_list': [{**r, 'stars_range': range(r['stars'])} for r in source['items']]}


class SitePageView(SeoPageMixin, TemplateView):
    pass


class HomeView(SitePageView):
    template_name = 'core/home.html'
    page_description = _('Производител на контейнери за отпадъци, метални кофи, паркови кошчета и метални '
                        'конструкции по проект. Завод в гр. Рила от 1971 г. ISO 9001, 14001, 45001.')

    def get_full_title(self):
        return _('Метални контейнери и конструкции | %(name)s, гр. Рила') % {'name': COMPANY['legal_name']}

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        products = list(Product.objects.for_listing().filter(is_featured=True))
        category_ids = {p.category_id for p in products}
        categories = list(Category.objects.active()
                          .annotate(product_count=Count('products', filter=Q(products__is_active=True)))
                          .filter(product_count__gt=0))
        # The news block only shows while the newest item is at most 12 months old.
        news = list(News.objects.published()[:3])
        recent_news = news if news and news[0].published_at >= timezone.now() - timedelta(days=365) else []
        clients, clients_are_samples = client_list()
        ctx.update(
            category_cards=categories,
            # Only categories that actually have something to show in the slider.
            slider_categories=[c for c in categories if c.pk in category_ids],
            products=products,
            news=recent_news,
            custom_project_count=Project.objects.custom_examples().count(),
            services=SERVICES,
            stats=STATS,
            reviews=home_reviews(),
            clients=clients[:6],
            clients_are_samples=clients_are_samples,
        )
        return ctx


class AboutView(SitePageView):
    template_name = 'core/about.html'
    page_type = 'AboutPage'
    page_title = _('За нас — производител на метални контейнери в гр. Рила')
    page_heading = _('Български производител на контейнери за отпадъци и метални конструкции')
    page_lead = _('Повече от 50 години занаят. Същата грижа за всеки детайл.')
    page_eyebrow = _('За нас')
    page_description = _('РИЛА-СНМ произвежда контейнери за отпадъци, паркови кошчета и метални '
                         'конструкции по проект. Семейно предприятие със завод в гр. Рила от 1971 г.')
    extra_context = {'clients': CLIENTS, 'history': HISTORY, 'capacity': CAPACITY,
                     'mission': MISSION, 'stats': STATS}

    def get_breadcrumbs(self):
        return [(_('За нас'), reverse('core:about'))]


class ServicesView(SitePageView):
    template_name = 'core/services.html'
    page_type = 'CollectionPage'
    page_title = _('Услуги за метална обработка — рязане, огъване, заваряване')
    page_heading = _('Металообработка на ишлеме и изработка по проект')
    page_eyebrow = _('Услуги')
    page_description = _('Разкрой на рулони, абкант, гилотина, плазмено и лазерно рязане, заваряване, '
                        'прахово боядисване и метални конструкции по проект — завод в гр. Рила.')
    # Shown as a large highlighted panel under the heading instead of an ordinary lead.
    extra_context = {
        'services': SERVICES,
        'callout_title': _('Нямате нужда от готов продукт, а от детайл, възел или цяла конструкция?'),
        'callout_text': _('Цехът ни поема цялата верига — от рулона ламарина до боядисаното изделие.'),
    }

    def get_breadcrumbs(self):
        return [(_('Услуги'), reverse('core:services'))]

    def get_schema_nodes(self):
        return [item_list_node((s['title'], service_url(s)) for s in SERVICES)]


class ServiceDetailView(SitePageView):
    template_name = 'core/service_detail.html'
    page_eyebrow = _('Услуги')

    def dispatch(self, request, *args, **kwargs):
        self.service = SERVICES_BY_SLUG.get(kwargs['slug'])
        if self.service is None:
            raise Http404
        return super().dispatch(request, *args, **kwargs)

    def get_page_title(self):
        return self.service['seo_title']

    def get_page_heading(self):
        return self.service['title']

    def get_page_lead(self):
        return self.service['text']

    def get_page_description(self):
        return self.service['seo_description']

    def get_breadcrumbs(self):
        return [(_('Услуги'), reverse('core:services')), (self.service['title'], self.request.path)]

    def get_schema_nodes(self):
        return [service_node(self.service, self.request.path)]

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(service=self.service,
                   other_services=[s for s in SERVICES if s is not self.service])
        return ctx


class FaqView(SitePageView):
    template_name = 'core/faq.html'
    page_type = 'CollectionPage'
    page_title = _('Често задавани въпроси за контейнери и метални изделия')
    page_heading = _('Добре е да знаете')
    page_lead = _('Отговори на въпросите, които общини, фирми и строители ни задават най-често.')
    page_eyebrow = _('Въпроси и отговори')
    page_description = _('Каква е разликата между контейнер „Бобър“ и „Ракла“, какви стандарти спазваме, '
                        'работим ли по проект и с обществени поръчки — отговори от РИЛА-СНМ.')
    extra_context = {'faq': FAQ}

    def get_breadcrumbs(self):
        return [(_('Въпроси и отговори'), reverse('core:faq'))]

    def get_schema_nodes(self):
        return [faq_node(FAQ)]


class CertificatesView(SitePageView):
    template_name = 'core/certificates.html'
    page_title = _('Сертификати ISO 9001, 14001, 45001 и политика по качество')
    page_heading = _('Сертификати и политика по качество')
    page_lead = _('Качеството, опазването на околната среда и безопасността при работа в завода '
                 'са уредени в интегрирана система за управление, сертифицирана по три стандарта. '
                 'Продуктите ни имат и сертификати за съответствие.')
    page_eyebrow = _('Качество')
    page_description = _('РИЛА-СНМ работи по сертифицирана система за управление съгласно ISO 9001:2015, '
                        'ISO 14001:2015 и ISO 45001:2018. Вижте сертификатите и политиката ни.')
    extra_context = {'policy': QUALITY_POLICY, 'product_certificates': PRODUCT_CERTIFICATES}

    def get_breadcrumbs(self):
        return [(_('Сертификати'), reverse('core:certificates'))]


# Date of the last change to the privacy and cookie texts; shown on both pages.
LEGAL_UPDATED = date(2026, 12, 13)


class PrivacyView(SitePageView):
    template_name = 'core/privacy.html'
    extra_context = {'legal_updated': LEGAL_UPDATED}
    page_title = _('Политика за поверителност')
    page_lead = _('Какви лични данни събираме чрез този сайт, защо и какви са правата ви.')
    page_eyebrow = _('Правна информация')
    page_description = _('Как РИЛА-СНМ ЕООД обработва личните данни, изпратени чрез формите за запитване '
                        'и контакт на сайта, и какви са правата ви съгласно GDPR.')

    def get_breadcrumbs(self):
        return [(_('Политика за поверителност'), reverse('core:privacy'))]


class CookiesView(SitePageView):
    template_name = 'core/cookies.html'
    page_title = _('Политика за бисквитките')
    page_lead = _('Кои бисквитки използва сайтът и защо не ви молим за съгласие.')
    page_eyebrow = _('Правна информация')
    page_description = _('Сайтът на РИЛА-СНМ използва само технически необходими бисквитки, без '
                         'реклама и проследяване. Вижте кои са и колко време се пазят.')
    extra_context = {'legal_updated': LEGAL_UPDATED}

    def get_breadcrumbs(self):
        return [(_('Политика за бисквитките'), reverse('core:cookies'))]


class LegacyRedirectView(RedirectView):
    """Sends the old Google Sites addresses to their new home, so rankings carry over."""

    permanent = True

    def get_redirect_url(self, *args, old=None, **kwargs):
        if old in LEGACY_PAGES:
            return reverse(LEGACY_PAGES[old])
        if old in LEGACY_PRODUCTS:
            product = (Product.objects.select_related('category')
                       .filter(slug=LEGACY_PRODUCTS[old]).first())
            return product.get_absolute_url() if product else reverse('catalog:list')
        raise Http404


@require_GET
@cache_control(max_age=60 * 60 * 24, public=True)
def favicon(request):
    """Browsers and some crawlers ask for /favicon.ico whatever the page says: send them the real icon."""
    from django.shortcuts import redirect
    from django.templatetags.static import static
    return redirect(static('img/favicon-48.png'), permanent=True)


def robots_txt(request):
    lines = [
        'User-agent: *',
        'Disallow: /admin/',
        'Disallow: /zapitvane/',
        'Disallow: /kontakt/',
        'Disallow: /en/zapitvane/',
        'Disallow: /en/kontakt/',
        '',
        f'Sitemap: {settings.SITE_URL}/sitemap.xml',
    ]
    return HttpResponse('\n'.join(lines) + '\n', content_type='text/plain; charset=utf-8')
