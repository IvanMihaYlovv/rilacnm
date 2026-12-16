import re

from django import template
from django.templatetags.static import static
from django.utils.html import conditional_escape, format_html
from django.utils.safestring import mark_safe

from core import thumbs

register = template.Library()

# Rendered widths per use, in CSS px, offered up to 3x: an iPhone card (92vw) wants ~1100 px
# and a tablet gallery (100vw at 2x) up to 2000, which would otherwise fall to the JPG.
IMAGE_SIZES = {
    'card': ((400, 800, 1200), '(min-width: 1100px) 320px, (min-width: 640px) 46vw, 92vw'),
    'gallery': ((800, 1400, 2000), '(min-width: 1000px) 660px, 100vw'),
    'thumb': ((160, 320), '140px'),
}


@register.simple_tag
def responsive(image, use):
    """` srcset="…" sizes="…"` for a ProductImage, so phones and cards skip the full-size file.

    Empty when the photo is already small or no copy could be made: `src` then does the job.
    """
    widths, sizes = IMAGE_SIZES[use]
    value = thumbs.srcset(image.image.name, image.width, widths)
    return format_html(' srcset="{}" sizes="{}"', value, sizes) if value else ''


SCAN_COPIES = (('small', 240), ('480', 480), ('700', 700))


@register.simple_tag
def scan_srcset(cert):
    """`srcset` for a certificate scan: the WebP copies in img/certificates/<small|480|700>/, then the JPG.

    The cards show a scan 300–420 px wide; the full JPG (up to 330 KB) stays for the click-through.
    """
    folder, _, filename = cert['image'].rpartition('/')
    stem = filename.rsplit('.', 1)[0]
    parts = [f"{static(f'{folder}/{sub}/{stem}.webp')} {width}w" for sub, width in SCAN_COPIES]
    parts.append(f"{static(cert['image'])} {cert['width']}w")
    return ', '.join(parts)


@register.filter
def money(value):
    """193822.75 → „193 822,75“, with a non-breaking space so amounts never wrap."""
    if value is None:
        return ''
    return f'{value:,.2f}'.replace(',', ' ').replace('.', ',')


COLOUR_PHRASE = 'в цветова гама по избор.'


@register.filter
def emphasize_colours(text):
    """Wrap the "colour range of your choice" phrase in <strong class="lead-em"> so it stands out."""
    escaped = conditional_escape(text)
    return mark_safe(escaped.replace(COLOUR_PHRASE, f'<strong class="lead-em">{COLOUR_PHRASE}</strong>'))


DRIVE_FILE = re.compile(r'^https://drive\.google\.com/file/d/([\w-]+)')


@register.filter
def download_url(url):
    """A Google Drive "view" link → its direct download link; any other URL unchanged.

    The view link opens Drive's viewer; the export link hands the browser the file itself.
    """
    match = DRIVE_FILE.match(url or '')
    return f'https://drive.google.com/uc?export=download&id={match[1]}' if match else url
