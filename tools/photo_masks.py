"""Product masks for new field photos, in two passes so the edges stay precise.

    .cache/photo-venv/Scripts/python.exe tools/photo_masks.py OUT_DIR photo.jpg [...]

Pass 1 runs BiRefNet on the whole photo to find the product. Pass 2 runs it again on a crop around
the product, so the model's 1024 px input covers the product rather than the yard, and the result
is refined at full resolution with a guided filter taken from the photo itself. Writes
<name>.mask.png (8-bit alpha, full size) and <name>.check.jpg (red where the background was cut).
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps
from rembg import new_session, remove

session = new_session('birefnet-general')


def model_mask(img):
    return np.asarray(remove(img, session=session, only_mask=True), dtype=np.uint8)


def largest_parts(mask, keep_share=0.02):
    """Drop specks: keep components larger than keep_share of the biggest one."""
    n, lab, stats, _ = cv2.connectedComponentsWithStats((mask > 127).astype(np.uint8), 8)
    if n <= 1:
        return mask
    areas = stats[1:, cv2.CC_STAT_AREA]
    keep = np.zeros(n, bool)
    keep[1:] = areas >= areas.max() * keep_share
    return np.where(keep[lab], mask, 0).astype(np.uint8)


def guided(rgb, mask, r=6, eps=1e-4):
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    p = mask.astype(np.float32) / 255
    box = lambda x: cv2.boxFilter(x, -1, (2 * r + 1, 2 * r + 1))
    mi, mp = box(gray), box(p)
    a = (box(gray * p) - mi * mp) / (box(gray * gray) - mi * mi + eps)
    b = mp - a * mi
    q = box(a) * gray + box(b)
    return np.clip(q * 255, 0, 255).astype(np.uint8)


def run(src, out_dir):
    img = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    w, h = img.size
    small = img.copy()
    small.thumbnail((2048, 2048), Image.LANCZOS)
    m1 = largest_parts(model_mask(small))
    ys, xs = np.nonzero(m1 > 127)
    sx = w / small.width
    pad = int(0.06 * max(w, h))
    l, t = max(0, int(xs.min() * sx) - pad), max(0, int(ys.min() * sx) - pad)
    r, b = min(w, int(xs.max() * sx) + pad), min(h, int(ys.max() * sx) + pad)
    crop = img.crop((l, t, r, b))
    m2 = model_mask(crop)
    full = np.zeros((h, w), np.uint8)
    full[t:b, l:r] = m2
    full = largest_parts(full)
    rgb = np.asarray(img)
    soft = guided(rgb, full)
    # Only let the filter move the edge by a few pixels; never open holes inside the body.
    core = cv2.erode((full > 200).astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)
    soft[core] = 255
    outside = ~cv2.dilate((full > 30).astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)
    soft[outside] = 0
    name = Path(src).stem
    Image.fromarray(soft).save(out_dir / f'{name}.mask.png')
    check = rgb.copy()
    cut = soft < 128
    check[cut] = (check[cut] * 0.35 + np.array([255, 0, 0]) * 0.65).astype(np.uint8)
    Image.fromarray(check).resize((w // 3, h // 3), Image.LANCZOS).save(out_dir / f'{name}.check.jpg', quality=88)
    print(name, 'bbox', (l, t, r, b))


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for f in sys.argv[2:]:
        run(f, out)
