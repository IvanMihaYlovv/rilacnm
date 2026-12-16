"""Straighten the outline of a product on white: every long, nearly straight stretch of the silhouette
is redrawn as an exact, anti-aliased straight line. Only a thin strip (a few px) along those stretches
changes; rounded caps, corners and everything inside the product stay as they are.

    .cache/photo-venv/Scripts/python.exe tools/straighten_edges.py SRC.jpg OUT.jpg CHECK.jpg [top_share]

Only stretches in the upper `top_share` of the product (default 0.45) are touched.
"""
import sys
import cv2, numpy as np

src, out, check = sys.argv[1:4]
top_share = float(sys.argv[4]) if len(sys.argv) > 4 else 0.45
im = cv2.imread(src).astype(np.float32)
h, w = im.shape[:2]
ink = 255 - im.min(axis=2)
m = (ink > 12).astype(np.uint8)
n, cc, st, _ = cv2.connectedComponentsWithStats(m, 8)
m = (cc == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
c = max(cnts, key=cv2.contourArea)
filled = np.zeros_like(m); cv2.drawContours(filled, [c], -1, 1, -1)     # no holes
c = c[:, 0, :].astype(np.float32)
ys = np.where(filled.any(1))[0]; top, bottom = ys[0], ys[-1]
limit = top + (bottom - top) * top_share

approx = cv2.approxPolyDP(c.reshape(-1, 1, 2), 5.0, True)[:, 0, :]
idx = sorted(set(int(np.argmin(((c - p) ** 2).sum(1))) for p in approx))
# Merge neighbouring stretches that run in almost the same direction: one edge, one line.
def turn(a, b, d):
    u, v = c[b] - c[a], c[d] - c[b]
    cos = np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v) + 1e-6)
    return np.degrees(np.arccos(np.clip(cos, -1, 1)))
changed = True
while changed and len(idx) > 3:
    changed = False
    for k in range(len(idx)):
        a, b, d = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
        if turn(a, b, d) < 4.0:
            idx.pop(k); changed = True; break

# Paint colour from just inside, for pixels that become product.
inner = cv2.erode(filled, np.ones((7, 7), np.uint8)).astype(np.float32)
num = cv2.GaussianBlur(im * inner[..., None], (0, 0), 2)
den = cv2.GaussianBlur(inner, (0, 0), 2)[..., None]
paint = num / np.maximum(den, 1e-4)

Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
# Never move the outline far: only pixels within ~2.5 px of the old outline may change.
edge_line = filled - cv2.erode(filled, np.ones((3, 3), np.uint8))
near_old = cv2.distanceTransform((1 - edge_line).astype(np.uint8), cv2.DIST_L2, 3) < 2.5
res = im.copy()
HALF = 4.0      # strip half-width, px
RAMP = 20.0     # px over which each line fades into the cap/corner shape at its ends
def pieces(seg):
    """Split a stretch at its worst point until every piece is straight within 2.5 px."""
    length = np.hypot(*(seg[-1] - seg[0]))
    if len(seg) < 3 or length < 60:
        return []
    trim = max(1, len(seg) // 12)
    vx, vy, x0, y0 = cv2.fitLine(seg[trim:-trim], cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
    o = np.array([x0, y0], np.float32); nrm = np.array([-vy, vx], np.float32)
    resid = np.abs((seg[:, 0] - o[0]) * nrm[0] + (seg[:, 1] - o[1]) * nrm[1])
    if np.percentile(resid[trim:-trim], 98) <= 2.5:
        return [seg]
    # Split where the chord is farthest from the outline: that is the bend.
    a, b = seg[0], seg[-1]
    ab = (b - a) / (np.linalg.norm(b - a) + 1e-6)
    far = np.abs((seg[:, 0] - a[0]) * -ab[1] + (seg[:, 1] - a[1]) * ab[0])
    k = int(np.argmax(far[trim:-trim])) + trim
    return pieces(seg[:k + 1]) + pieces(seg[k:])

done = 0
for k in range(len(idx)):
    i0, i1 = idx[k], idx[(k + 1) % len(idx)]
    whole = c[i0:i1 + 1] if i1 > i0 else np.vstack([c[i0:], c[:i1 + 1]])
    if len(whole) < 3 or whole[:, 1].max() > limit:
        continue
    for seg in pieces(whole):
        trim = max(1, len(seg) // 12)
        vx, vy, x0, y0 = cv2.fitLine(seg[trim:-trim], cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
        d = np.array([vx, vy], np.float32); o = np.array([x0, y0], np.float32)
        nrm = np.array([-vy, vx], np.float32)
        test = o + nrm * 6
        tx, ty = int(np.clip(test[0], 0, w - 1)), int(np.clip(test[1], 0, h - 1))
        if filled[ty, tx]:
            nrm = -nrm
        t0, t1 = sorted([float(np.dot(seg[0] - o, d)), float(np.dot(seg[-1] - o, d))])
        t = (X - o[0]) * d[0] + (Y - o[1]) * d[1]
        dist = (X - o[0]) * nrm[0] + (Y - o[1]) * nrm[1]          # >0 outside
        strip = (t > t0) & (t < t1) & (np.abs(dist) < HALF) & near_old
        if not strip.any():
            continue
        a_new = np.clip(0.5 - dist, 0, 1)
        # Where the product is too thin to have paint just inside (a wedge running out), keep the pixel.
        thin = (den[..., 0] < 0.25)[..., None]
        fg = np.where((dist < -2.5)[..., None] | thin, im, paint)
        comp = fg * a_new[..., None] + 255 * (1 - a_new[..., None])
        # Fade in from both ends, so the line meets caps and corners without a step.
        wt = (np.clip((t - t0) / RAMP, 0, 1) * np.clip((t1 - t) / RAMP, 0, 1))[..., None]
        mix = res * (1 - wt) + comp * wt
        res[strip] = mix[strip]
        done += 1

res = np.clip(res, 0, 255).astype(np.uint8)
cv2.imwrite(out, res, [cv2.IMWRITE_JPEG_QUALITY, 93])
x0, x1 = np.where(filled.any(0))[0][[0, -1]]
pair = np.vstack([im[max(0, top - 15):top + 140, x0:x1].astype(np.uint8), np.full((6, x1 - x0, 3), (0, 0, 255), np.uint8), res[max(0, top - 15):top + 140, x0:x1]])
cv2.imwrite(check, cv2.resize(pair, (1400, int(1400 * pair.shape[0] / pair.shape[1]))))
print(out, 'straight stretches:', done)
