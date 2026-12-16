from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from core.sitemaps import sitemaps
from core.views import favicon, robots_txt

admin.site.site_header = 'РИЛА-СНМ · администрация'
admin.site.site_title = 'РИЛА-СНМ'

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path('robots.txt', robots_txt, name='robots_txt'),
    path('favicon.ico', favicon, name='favicon'),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps, 'template_name': 'sitemap_images.xml'},
         name='django.contrib.sitemaps.views.sitemap'),
]

# Bulgarian at the root (unchanged addresses), English under /en/. No language redirects, so
# crawlers and visitors always get the page they asked for.
urlpatterns += i18n_patterns(
    path('', include('catalog.urls')),
    path('', include('projects.urls')),
    path('', include('news.urls')),
    path('', include('contacts.urls')),
    path('', include('core.urls')),
    prefix_default_language=False,
)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
