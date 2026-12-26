"""Make every compressed copy of the uploaded photos ahead, so visitors never wait for one."""
from concurrent.futures import ThreadPoolExecutor

from django.core.management.base import BaseCommand

from catalog.models import Product, ProductImage
from catalog.pdf import EXTRA_PHOTO_PX, MAIN_PHOTO_PX
from core import thumbs
from core.templatetags.site_tags import IMAGE_SIZES


WORKERS = 4   # Pillow compresses outside Python's lock, so threads do run side by side


def build_photo(photo):
    for widths, _ in IMAGE_SIZES.values():
        thumbs.srcset(photo.image.name, photo.width, widths)
    thumbs.zoom_url(photo.image.name)
    for width in (MAIN_PHOTO_PX, EXTRA_PHOTO_PX):
        thumbs.print_path(photo.image.name, width)


class Command(BaseCommand):
    help = 'Създава предварително компресираните копия на всички снимки (готовите се прескачат).'

    def handle(self, *args, **options):
        photos = list(ProductImage.objects.all())
        with ThreadPoolExecutor(WORKERS) as pool:
            list(pool.map(build_photo, photos))
        drawings = Product.objects.exclude(drawing='')
        for product in drawings:
            thumbs.zoom_url(product.drawing.name)
        if options['verbosity'] > 0:
            self.stdout.write(self.style.SUCCESS(f'Done: {len(photos)} photos, {len(drawings)} drawings.'))
