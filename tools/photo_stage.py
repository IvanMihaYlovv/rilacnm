"""Put a masked field photo on white, polish surface scratches, add grounded shadows.

    .cache/photo-venv/Scripts/python.exe tools/photo_stage.py JOBS.json MASK_DIR OUT_DIR [name ...]

Masks come from tools/photo_masks.py. Each job:
    {"src": path, "out": "name", "mode": "packshot" | "detail",
     "polish": 0..1 (default 0.6), "flip": false, "shadow": true}

packshot: the house standard - 1800x1200 white canvas, product about 83 % of the height (or at most
          74 % of the width), base at 91 %, contact shadows under every ground contact and a soft
          ambient shadow over the footprint, falling to the left.
detail:   keeps the photo's own framing (close-ups cut by the frame edge), cropped to 3:2,
          background to white, contact shadows only.

Polish: thin scratch lines are found with oriented black-hat/top-hat filters and inpainted, then
the fine surface texture is softened where there is no real structure (embossing, edges, bolts,
stickers and the nameplate are kept). Nothing is redrawn and the shape never changes.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps
from pymatting import estimate_foreground_ml

CANVAS_W, CANVAS_H = 1800, 1200
FILL_H, FILL_W, BASE_Y = 0.83, 0.74, 0.91
WORK_H = 2400  # product height while working: twice the final size, so edges end up sub-pixel


def load(job, mask_dir):
    img = ImageOps.exif_transpose(Image.open(job['src'])).convert('RGB')
    mask = Image.open(Path(mask_dir) / f"{Path(job['src']).stem}.mask.png")
    if job.get('flip'):
        img, mask = ImageOps.mirror(img), ImageOps.mirror(mask)
    return np.asarray(img), np.asarray(mask)


def tighten(alpha):
    """Firmer edge: the model leaves a faint fringe of ground around tyres and lids."""
    a = alpha.astype(np.float32) / 255
    a = np.clip((a - 0.18) / 0.64, 0, 1)
    return a * a * (3 - 2 * a)  # smoothstep keeps anti-aliasing


def scratch_mask(gray, protect, scale):
    """Thin, long, low-contrast lines: scratches and grinding marks."""
    g = cv2.GaussianBlur(gray, (0, 0), 0.8 * scale)
    hits = np.zeros(gray.shape, np.float32)
    length = max(15, int(31 * scale)) | 1
    for angle in range(0, 180, 15):
        k = np.zeros((length, length), np.uint8)
        c = length // 2
        dx, dy = np.cos(np.radians(angle)) * c, np.sin(np.radians(angle)) * c
        cv2.line(k, (int(c - dx), int(c - dy)), (int(c + dx), int(c + dy)), 1, max(1, int(round(scale))))
        # A line kernel: closing/opening along it fills or removes features thinner than the kernel is long.
        dark = cv2.morphologyEx(g, cv2.MORPH_CLOSE, k) - g     # dark scratch on bright metal
        light = g - cv2.morphologyEx(g, cv2.MORPH_OPEN, k)     # bright scuff on darker metal
        hits = np.maximum(hits, np.maximum(dark, light))
    # Real structure is strong; scratches are faint. Keep only the faint band.
    m = ((hits > 5) & (hits < 38)).astype(np.uint8)
    # Must be thin: anything that survives a small opening is a blob (bolt, sticker), not a line.
    blob = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((int(5 * scale) | 1,) * 2, np.uint8))
    m = m & (1 - blob)
    m[protect] = 0
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    # A scratch is long and thin: its widest point is a few px and its area is about length x width.
    dist = cv2.distanceTransform(m, cv2.DIST_L2, 3)
    widest = np.zeros(n, np.float32)
    np.maximum.at(widest, lab.ravel(), dist.ravel())
    length = np.hypot(stats[:, cv2.CC_STAT_WIDTH], stats[:, cv2.CC_STAT_HEIGHT])
    area = stats[:, cv2.CC_STAT_AREA]
    keep = (widest <= 2.2 * scale) & (length >= 18 * scale) & (area <= length * 3.5 * scale)
    keep[0] = False
    m = keep[lab].astype(np.uint8)
    return cv2.dilate(m, np.ones((3, 3), np.uint8))


def polish(rgb, alpha, strength, scale):
    if strength <= 0:
        return rgb
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    inside = cv2.erode((alpha > 0.9).astype(np.uint8), np.ones((int(9 * scale) | 1,) * 2, np.uint8)).astype(bool)
    # Keep: saturated colour (reflectors, stickers, coloured lids), very dark parts (tyres, rubber
    # seals, shadows in openings) and strong structural edges (embossing, rims, bolts, plate text).
    coloured = (hsv[..., 1] > 70) & (hsv[..., 2] > 60)
    dark = gray < 55
    base = cv2.bilateralFilter(rgb, int(9 * scale) | 1, 40, 6 * scale)
    # Only real structure counts (embossing, rims, bolts, plate text): edges that survive a strong
    # blur. Fine scratches vanish at this blur, so they are not protected.
    edges = cv2.Canny(cv2.GaussianBlur(gray, (0, 0), 3.2 * scale), 30, 80)
    structure = cv2.dilate(edges, np.ones((int(5 * scale) | 1,) * 2, np.uint8)).astype(bool)
    protect = ~inside | coloured | dark
    protect = cv2.dilate(protect.astype(np.uint8), np.ones((int(7 * scale) | 1,) * 2, np.uint8)).astype(bool)

    # 1. Inpaint scratch lines from the metal around them.
    sm = scratch_mask(gray, protect | structure, scale)
    out = cv2.inpaint(rgb, sm, max(3, int(4 * scale)), cv2.INPAINT_TELEA)

    # 2. Soften the remaining fine texture (small scuffs, swirl marks) by frequency separation:
    #    the low band (light, shading, embossing) stays, the fine band is turned down.
    f = out.astype(np.float32)
    mid_low = cv2.GaussianBlur(f, (0, 0), 6.0 * scale)
    low = cv2.GaussianBlur(f, (0, 0), 1.6 * scale)
    fine, mid = f - low, low - mid_low
    flat = (~(structure | protect)).astype(np.float32)
    flat = cv2.GaussianBlur(flat, (0, 0), 2 * scale)[..., None]
    keep_fine = 1.0 - 0.70 * strength * flat
    keep_mid = 1.0 - 0.55 * strength * flat
    smooth = mid_low + mid * keep_mid + fine * keep_fine
    # Keep a trace of the bilateral result so flat panels read as clean metal, not plastic.
    w = 0.2 * strength * flat
    smooth = smooth * (1 - w) + base.astype(np.float32) * w
    return np.clip(smooth, 0, 255).astype(np.uint8), sm


def contact_points(alpha, rgb=None):
    """Bottom of every ground contact (tyre, skid, foot): the bumps of the silhouette's lower outline.

    Each wheel makes a local low point in the outline; find_peaks on the outline's y finds them,
    and the contact is the stretch around each peak that is within a few px of it.
    """
    from scipy.signal import find_peaks
    m = alpha > 0.5
    cols = np.where(m.any(0))[0]
    x0 = cols.min()
    h = m.shape[0]
    ys = np.full(cols.max() - x0 + 1, np.nan)
    sub = m[:, x0:cols.max() + 1]
    has = sub.any(0)
    ys[has] = h - 1 - np.argmax(sub[::-1, has], axis=0)
    ys = np.nan_to_num(ys, nan=np.nanmin(ys))
    rows = np.nonzero(m.any(1))[0]
    height = rows.max() - rows.min()
    span = len(ys)
    peaks, props = find_peaks(np.concatenate([[ys.min()], ys, [ys.min()]]),
                              prominence=height * 0.02, distance=max(3, span * 0.04))
    result = []
    for p in peaks - 1:
        y = ys[p]
        tol = max(3, height * 0.006)
        l = p
        while l > 0 and ys[l - 1] >= y - tol:
            l -= 1
        r = p
        while r < span - 1 and ys[r + 1] >= y - tol:
            r += 1
        result.append((x0 + l, x0 + r, int(y)))
    return result


def shadows(alpha, mode, scale_px, rgb=None, extra=(), min_y=0.0):
    """Shadow opacity map (0..1) on the canvas."""
    h, w = alpha.shape
    sh = np.zeros((h, w), np.float32)
    # min_y drops 'contacts' that are really the underside of a body cut by the frame.
    contacts = [c for c in contact_points(alpha, rgb) if c[2] >= min_y * h] + [tuple(c) for c in extra]
    shadows.last = contacts
    for x0, x1, y in contacts:
        cx, rw = (x0 + x1) / 2, max((x1 - x0) / 2 + scale_px * 0.012, scale_px * 0.018)
        layer = np.zeros_like(sh)
        cv2.ellipse(layer, (int(cx), int(y)), (int(rw), max(2, int(scale_px * 0.006))), 0, 0, 360, 1, -1, cv2.LINE_AA)
        sh = np.maximum(sh, cv2.GaussianBlur(layer, (0, 0), scale_px * 0.005) * 0.75)
        layer[:] = 0
        cv2.ellipse(layer, (int(cx - rw * 0.6), int(y)), (int(rw * 2.2), max(3, int(scale_px * 0.016))), 0, 0, 360, 1, -1, cv2.LINE_AA)
        sh = np.maximum(sh, cv2.GaussianBlur(layer, (0, 0), scale_px * 0.014) * 0.32)
    if mode == 'packshot' and len(contacts) >= 2:
        # Ambient occlusion over the footprint between the contacts, pushed to the left (light from the right).
        pts = np.array([[x0, y] for x0, _, y in contacts] + [[x1, y] for _, x1, y in contacts], np.float32)
        hull = cv2.convexHull(pts).reshape(-1, 2)
        lowest = pts[:, 1].max()
        foot = np.zeros_like(sh)
        poly = hull.copy()
        # Thicken a near-flat footprint into a band on the floor.
        poly[:, 1] = np.where(poly[:, 1] < lowest - 2, poly[:, 1], poly[:, 1] + scale_px * 0.012)
        cv2.fillPoly(foot, [np.vstack([poly, poly[::-1] + [0, -scale_px * 0.012]]).astype(np.int32)], 1, cv2.LINE_AA)
        cv2.fillPoly(foot, [hull.astype(np.int32)], 1, cv2.LINE_AA)
        shifted = np.zeros_like(foot)
        dx = int(scale_px * 0.05)
        shifted[:, :w - dx] = foot[:, dx:]
        cast = np.maximum(foot, shifted * 0.8)
        sh = np.maximum(sh, cv2.GaussianBlur(cast, (0, 0), scale_px * 0.022) * 0.26)
    # The blur kernels are cut off at a few sigma; lift the floor so their edges never show as boxes.
    return np.clip((sh - 0.006) / 0.994, 0, 1)


def run(job, mask_dir, out_dir):
    rgb, mask = load(job, mask_dir)
    ys, xs = np.nonzero(mask > 128)
    t, b, l, r = ys.min(), ys.max(), xs.min(), xs.max()
    mode = job.get('mode', 'packshot')

    if mode == 'packshot':
        k = min(1.0, WORK_H / (b - t))
    else:
        k = min(1.0, 3600 / rgb.shape[1])
    if k < 1:
        size = (int(rgb.shape[1] * k), int(rgb.shape[0] * k))
        rgb = cv2.resize(rgb, size, interpolation=cv2.INTER_AREA)
        mask = cv2.resize(mask, size, interpolation=cv2.INTER_AREA)
    scale = rgb.shape[1] / 2000
    alpha = tighten(mask)

    # Clean the colours at the edge so no asphalt shows through the anti-aliasing.
    fg = estimate_foreground_ml(rgb.astype(np.float64) / 255, alpha.astype(np.float64), n_big_iterations=2)
    fg = np.clip(fg * 255, 0, 255).astype(np.uint8)
    polished, scratches = polish(fg, alpha, job.get('polish', 0.8), scale)

    ys, xs = np.nonzero(alpha > 0.5)
    t, b, l, r = ys.min(), ys.max(), xs.min(), xs.max()
    if mode == 'packshot':
        s = min(FILL_H * CANVAS_H / (b - t), FILL_W * CANVAS_W / (r - l))
        W2, H2 = int(round(polished.shape[1] * s)), int(round(polished.shape[0] * s))
        P = cv2.resize(polished, (W2, H2), interpolation=cv2.INTER_AREA)
        A = cv2.resize(alpha, (W2, H2), interpolation=cv2.INTER_AREA)
        ox = int(CANVAS_W / 2 - (l + r) / 2 * s)
        oy = int(BASE_Y * CANVAS_H - b * s)
        canvas_a = np.zeros((CANVAS_H, CANVAS_W), np.float32)
        canvas_p = np.full((CANVAS_H, CANVAS_W, 3), 255, np.uint8)
        x0, y0 = max(0, ox), max(0, oy)
        x1, y1 = min(CANVAS_W, ox + W2), min(CANVAS_H, oy + H2)
        canvas_a[y0:y1, x0:x1] = A[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
        canvas_p[y0:y1, x0:x1] = P[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    else:
        # 3:2 crop around the photo's own framing, then down to the canvas size.
        h, w = alpha.shape
        ch = min(h, int(w * 2 / 3))
        cw = int(ch * 1.5)
        cx = min(max((l + r) // 2, cw // 2), w - cw // 2)
        cy = h - ch  # keep the floor
        sl = (slice(cy, cy + ch), slice(cx - cw // 2, cx - cw // 2 + cw))
        canvas_p = cv2.resize(polished[sl], (CANVAS_W, CANVAS_H), interpolation=cv2.INTER_AREA)
        canvas_a = cv2.resize(alpha[sl], (CANVAS_W, CANVAS_H), interpolation=cv2.INTER_AREA)

    # "contacts": [[x0, x1, y], ...] on the canvas adds contacts the outline cannot show, such as a
    # back wheel that sits higher in the frame than the body corner beside it.
    sh = shadows(canvas_a, mode, CANVAS_W, canvas_p, job.get('contacts', ()), job.get('min_contact_y', 0.0)) * (1 - canvas_a)
    if job.get('shadow') is False:  # pure white floor, on request
        sh = np.zeros_like(sh)
    white = np.full_like(canvas_p, 255, dtype=np.float32)
    ground = white * (1 - sh[..., None] * np.array([0.62, 0.62, 0.60]))
    out = canvas_p.astype(np.float32) * canvas_a[..., None] + ground * (1 - canvas_a[..., None])
    out = np.clip(out, 0, 255).astype(np.uint8)

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    name = job['out']
    Image.fromarray(out).save(out_dir / f'{name}.png', optimize=True)
    Image.fromarray(out).save(out_dir / f'{name}.jpg', quality=90, optimize=True, progressive=True)
    # Before/after of the polish, for checking.
    before = fg.copy()
    mark = before.copy()
    mark[scratches > 0] = (255, 0, 0)
    pair = np.hstack([before, polished, mark])
    Image.fromarray(pair).resize((pair.shape[1] // 3, pair.shape[0] // 3), Image.LANCZOS).save(out_dir / f'{name}.polish.jpg', quality=88)
    dbg = out.copy()
    for x0, x1, y in shadows.last:
        cv2.line(dbg, (int(x0), int(y) + 4), (int(x1), int(y) + 4), (255, 0, 0), 3)
    Image.fromarray(dbg).save(out_dir / f'{name}.contacts.jpg', quality=85)
    if job.get('debug'):
        Image.fromarray(fg).save(out_dir / f'{name}.before.png')
        Image.fromarray(polished).save(out_dir / f'{name}.after.png')
        Image.fromarray(mark).save(out_dir / f'{name}.mark.png')
    print(name, mode, 'scratches px:', int(scratches.sum()))


if __name__ == '__main__':
    jobs = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    only = set(sys.argv[4:])
    for job in jobs:
        if not only or job['out'] in only:
            run(job, sys.argv[2], sys.argv[3])
