from django.conf import settings
from django.urls import translate_url
from django.utils.translation import get_language
from django.utils.functional import SimpleLazyObject

from catalog.models import Category

from .content import COMPANY, SERVICES

# Which navbar item stays highlighted, by full view name or URL namespace.
_NAV_SECTIONS = {
    'core:home': 'home',
    'core:about': 'about',
    'core:certificates': 'certificates',
    'core:services': 'services',
    'core:service': 'services',
    'catalog': 'products',
    'projects:clients': 'clients',
    'projects:realized_detail': 'clients',
    'projects': 'projects',
    'contacts': 'contacts',
}


def _nav_section(request):
    match = getattr(request, 'resolver_match', None)
    if match is None:
        return ''
    return _NAV_SECTIONS.get(match.view_name) or _NAV_SECTIONS.get(match.namespace, '')


def language_versions(request):
    """The current page in every language: [(code, name, absolute URL, link, is_current)].

    Same page, other language prefix (slugs are shared), so the switch and the hreflang links
    always point at the twin of this page, never at a home page. hreflang needs the absolute
    canonical address; the switch uses a relative link that keeps the query (page, filter), so it
    also works on a test server.
    """
    current = get_language()
    query = request.GET.urlencode()
    versions = []
    for code, name in settings.LANGUAGES:
        path = translate_url(request.path, code)
        versions.append((code, name, f'{settings.SITE_URL}{path}', f'{path}?{query}' if query else path,
                         code == current))
    return versions


def site(request):
    versions = language_versions(request)
    return {
        'language_versions': versions,
        'x_default_url': versions[0][2],
        'company': COMPANY,
        'site_url': settings.SITE_URL,
        'canonical_url': f'{settings.SITE_URL}{request.path}',
        'google_site_verification': settings.GOOGLE_SITE_VERIFICATION,
        'nav_section': _nav_section(request),
        'footer_categories': SimpleLazyObject(lambda: list(Category.objects.active())),
        'footer_services': SERVICES,
    }
