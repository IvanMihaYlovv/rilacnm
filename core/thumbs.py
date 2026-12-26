"""Smaller WebP copies of uploaded photos, made on first use and kept on disk.

The originals are up to 2000 px wide; a product card shows them at ~320 px.
Copies live under MEDIA_ROOT/thumbs/<width, zoom or print>/<original path>.webp, so whatever
serves /media/ serves them too, and deleting the folder only costs a rebuild.
`manage.py build_images` makes them all ahead, so no visitor waits for one.
"""
import logging
from pathlib import Path

from django.conf import settings
from PIL import Image, ImageOps

logger = logging.getLogger(__name__)

THUMBS_DIR = 'thumbs'
QUALITY = 82
ZOOM_QUALITY = 90
PRINT_QUALITY = 90


def _copy(name, folder, extension, width, image_format, **options):
    """Path, relative to MEDIA_ROOT, of a compressed copy of `name`, made if missing; None if it can't be."""
    media_root = Path(settings.MEDIA_ROOT)
    source = media_root / name
    relative = Path(THUMBS_DIR) / folder / f'{name}{extension}'
    target = media_root / relative
    try:
        if not target.exists() or target.stat().st_mtime < source.stat().st_mtime:
            target.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(source) as image:
                image = ImageOps.exif_transpose(image)
                if image.mode not in ('RGB', 'RGBA'):
                    image = image.convert('RGBA' if 'transparency' in image.info else 'RGB')
                if width:
                    image.thumbnail((width, width * 4), Image.LANCZOS)
                if image_format == 'JPEG' and image.mode == 'RGBA':   # no transparency in a JPG
                    paper = Image.new('RGB', image.size, 'white')
                    paper.paste(image, mask=image.getchannel('A'))
                    image = paper
                # Write beside the target and swap in, so a half-written file is never served.
                partial = target.with_name(target.name + '.part')
                image.save(partial, image_format, **options)
                partial.replace(target)
    except (OSError, ValueError):
        logger.warning('No %s copy of %s', folder, name, exc_info=True)
        return None
    return relative


def thumbnail_url(name, width):
    """URL of a `width`-px-wide WebP copy of the media file `name`, or None if it can't be made."""
    relative = _copy(name, str(width), '.webp', width, 'WEBP', quality=QUALITY, method=5)
    return relative and settings.MEDIA_URL + relative.as_posix()


def zoom_url(name):
    """URL of the full-size picture for the zoom view: a WebP copy with every pixel of the original,
    at a higher quality than the page copies. The original itself if the copy is missing or not smaller."""
    relative = _copy(name, 'zoom', '.webp', None, 'WEBP', quality=ZOOM_QUALITY, method=6)
    media_root = Path(settings.MEDIA_ROOT)
    if relative and (media_root / relative).stat().st_size < (media_root / name).stat().st_size:
        return settings.MEDIA_URL + relative.as_posix()
    return settings.MEDIA_URL + name


def print_path(name, width):
    """Disk path of a `width`-px-wide JPG for the PDF (which can't hold WebP); the original if it can't be made."""
    relative = _copy(name, f'print-{width}', '.jpg', width, 'JPEG',
                     quality=PRINT_QUALITY, subsampling=0, optimize=True)
    return Path(settings.MEDIA_ROOT) / (relative or name)


def srcset(name, original_width, widths):
    """`srcset` value: WebP copies at the asked widths, then the widest picture.

    The widest is a WebP copy at the original's own width when a width asked for reaches it
    (phones and tablets with dense screens ask for that size, and a JPG is several times
    heavier); otherwise the original itself.
    """
    if not original_width:
        return ''
    candidates = []
    covered = False
    for width in sorted(widths):
        if width >= original_width:
            # Never upscaled: the copy in this width's folder is the original's own size.
            if candidates:
                url = thumbnail_url(name, width)
                if url:
                    candidates.append(f'{url} {original_width}w')
                    covered = True
            break
        url = thumbnail_url(name, width)
        if url:
            candidates.append(f'{url} {width}w')
    if not candidates:
        return ''
    if not covered:
        candidates.append(f'{settings.MEDIA_URL}{name} {original_width}w')
    return ', '.join(candidates)
