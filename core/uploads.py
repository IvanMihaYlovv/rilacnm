"""Safe, cache-proof file names for uploaded media.

Every stored photo or drawing is named `<latin-slug>-<8 hex of its content hash>.<ext>`:

* only a-z, 0-9 and hyphens: no Cyrillic, spaces, brackets or capitals, so the name is the
  same on every server, file system and URL, and never needs percent-encoding;
* the content hash changes whenever the picture changes, so a replaced photo always gets a
  new address and no browser, CDN or thumbnail cache can show the old one;
* two different uploads with the same original name never overwrite each other.
"""
import hashlib
import os
import re

from .utils import bg_slugify

HASH_SUFFIX = re.compile(r'-[0-9a-f]{8}$')
EXTENSIONS = {'.jpeg': '.jpg', '.jpe': '.jpg', '.jfif': '.jpg', '.tif': '.tiff'}


def content_hash(fileobj) -> str:
    """First 8 hex digits of the SHA-256 of a file-like object (read from the start, rewound after)."""
    h = hashlib.sha256()
    fileobj.seek(0)
    for chunk in iter(lambda: fileobj.read(1 << 16), b''):
        h.update(chunk)
    fileobj.seek(0)
    return h.hexdigest()[:8]


def safe_filename(filename: str, digest: str) -> str:
    stem, ext = os.path.splitext(os.path.basename(filename))
    ext = ext.lower()
    ext = EXTENSIONS.get(ext, ext)
    if not re.fullmatch(r'\.[a-z0-9]{1,5}', ext):
        ext = ''
    stem = HASH_SUFFIX.sub('', bg_slugify(stem, 60)) or 'file'
    return f'{stem}-{digest}{ext}'


def safe_upload_path(folder: str, fieldfile, filename: str) -> str:
    """`folder/<slug>-<hash>.<ext>` for the file being uploaded through `fieldfile`."""
    try:
        digest = content_hash(fieldfile.file)
    except (AttributeError, ValueError, OSError):   # no readable file yet: fall back to randomness
        digest = os.urandom(4).hex()
    return f'{folder.strip("/")}/{safe_filename(filename, digest)}'
