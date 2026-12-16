"""Re-cut the top edge of the Строителен photos (old-site cut-outs on white).

    .cache/photo-venv/Scripts/python.exe tools/recut_top_edge.py SRC.jpg OUT.jpg CHECK.jpg [x,y ...] [rim=x0,y0,x1,y1 ...]

x,y points: polygon of the flat back wall to smooth; rim=: a straight rim segment to smooth along.

1. Silhouette: the old cut-out left stair-stepped edges with a dark fringe. The mask is rebuilt at 4x,
   smoothed, and brought back down as a clean anti-aliased edge; the edge colour is taken from the
   paint just inside, so the dark fringe goes.
2. Back wall (optional, flat plane): JPEG blocks are smoothed with an edge-preserving filter, inside
   a polygon only, so the rim and its highlight stay sharp.
Only the upper part of the product is touched; the base, shadows and wheels-of-the-truck stay.
"""
import sys
import cv2, numpy as np

src, out, check = sys.argv[1:4]
args = sys.argv[4:]
rims = [tuple(map(int, a[4:].split(','))) for a in args if a.startswith('rim=')]  # x0,y0,x1,y1
plane = [tuple(map(int, a.split(','))) for a in args if not a.startswith('rim=')]  # polygon x,y
im = cv2.imread(src).astype(np.float32)
h, w = im.shape[:2]
ink = 255 - im.min(axis=2)
m0 = (ink > 22).astype(np.uint8)
n, cc, st, _ = cv2.connectedComponentsWithStats(m0, 8)
m0 = (cc == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
m0 = cv2.morphologyEx(m0, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
ys = np.where(m0.any(1))[0]; top, bottom = ys[0], ys[-1]
limit = int(top + (bottom - top) * 0.45)           # only the upper part of the silhouette

# 1) Smooth silhouette.
S = 4
up = cv2.resize(m0.astype(np.float32), (w * S, h * S), interpolation=cv2.INTER_NEAREST)
up = cv2.GaussianBlur(up, (0, 0), 2.2 * S)
up = (up > 0.5).astype(np.float32)
alpha = cv2.resize(up, (w, h), interpolation=cv2.INTER_AREA)

# Edge colour from just inside the paint.
inner = cv2.erode(m0, np.ones((7, 7), np.uint8)).astype(np.float32)
num = cv2.GaussianBlur(im * inner[..., None], (0, 0), 3)
den = cv2.GaussianBlur(inner, (0, 0), 3)[..., None]
fill = num / np.maximum(den, 1e-4)
edge = (cv2.dilate(m0, np.ones((7, 7), np.uint8)) - inner.astype(np.uint8)).astype(bool)
fg = im.copy()
fg[edge & (den[..., 0] > 0.02)] = fill[edge & (den[..., 0] > 0.02)]
# The old cut left a dark fringe up to ~6 px deep. In a wider band, replace only pixels clearly darker
# than the paint just inside them, so thin parts such as handle bars are left alone.
deep = cv2.erode(m0, np.ones((17, 17), np.uint8)).astype(np.float32)
num2 = cv2.GaussianBlur(im * deep[..., None], (0, 0), 4)
den2 = cv2.GaussianBlur(deep, (0, 0), 4)[..., None]
fill2 = num2 / np.maximum(den2, 1e-4)
wide = (m0 > 0) & (deep == 0) & (den2[..., 0] > 0.05)
darker = (fill2.mean(2) - im.mean(2)) > 22
fix = wide & darker
fix = cv2.dilate(fix.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & wide
fg[fix] = fill2[fix]
edge = edge | fix

res = im.copy()
recut = fg * alpha[..., None] + 255 * (1 - alpha[..., None])
sel = edge.copy(); sel[limit:] = False
res[sel] = recut[sel]

# 2) Back-wall plane.
if len(plane) >= 3:
    pm = np.zeros((h, w), np.float32)
    cv2.fillPoly(pm, [np.array(plane, np.int32)], 1.0)
    pm *= inner                                       # never at the silhouette edge
    pm = cv2.GaussianBlur(pm, (0, 0), 2)
    # The wall is flat: its true look is a smooth light falloff. Fit one (quadratic in x, y) per
    # Lab channel to the wall's own pixels and use it, with a little of the photo's fine grain.
    core = (cv2.erode((pm > 0.99).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
    yy, xx = np.nonzero(core)
    lab = cv2.cvtColor(res.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    def design(x, y):
        x = (x - xx.mean()) / 500.0; y = (y - yy.mean()) / 100.0
        return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], 1)
    A = design(xx.astype(np.float32), yy.astype(np.float32))
    Y, X = np.mgrid[0:h, 0:w]
    sel = pm > 0
    B = design(X[sel].astype(np.float32), Y[sel].astype(np.float32))
    fit = lab.copy()
    for c in range(3):
        coef, *_ = np.linalg.lstsq(A, lab[..., c][core], rcond=None)
        fit[..., c][sel] = B @ coef
    grain = lab[..., 0] - cv2.GaussianBlur(lab[..., 0], (0, 0), 1.2)
    fit[..., 0] += np.clip(grain, -3, 3) * 0.6
    sm = cv2.cvtColor(np.clip(fit, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    res = res * (1 - pm[..., None]) + sm * pm[..., None]

# 3) Rim tube: JPEG blocks on its highlight. Every feature on a straight tube runs along it, so a
# blur along the tube only removes the blocks and keeps its profile. Ends and corners stay.
for x0r, y0r, x1r, y1r in rims:
    ang = np.degrees(np.arctan2(y1r - y0r, x1r - x0r))
    cx, cy = (x0r + x1r) / 2, (y0r + y1r) / 2
    R = cv2.getRotationMatrix2D((cx, cy), ang, 1.0)
    rot = cv2.warpAffine(res, R, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    blur = cv2.GaussianBlur(rot, (0, 0), sigmaX=9, sigmaY=0.01)
    back = cv2.warpAffine(blur, cv2.invertAffineTransform(R), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    band = np.zeros((h, w), np.float32)
    length = np.hypot(x1r - x0r, y1r - y0r)
    nx, ny = -(y1r - y0r) / length, (x1r - x0r) / length      # normal, pointing down
    poly = [(x0r - nx * 15, y0r - ny * 15), (x1r - nx * 15, y1r - ny * 15),
            (x1r + nx * 13, y1r + ny * 13), (x0r + nx * 13, y0r + ny * 13)]
    cv2.fillPoly(band, [np.array(poly, np.int32)], 1.0)
    band *= inner
    band = cv2.GaussianBlur(band, (0, 0), 2.5)
    res = res * (1 - band[..., None]) + back * band[..., None]

res = np.clip(res, 0, 255).astype(np.uint8)
cv2.imwrite(out, res, [cv2.IMWRITE_JPEG_QUALITY, 93])
x0, x1 = np.where(m0.any(0))[0][[0, -1]]
crop = lambda a: a[max(0, top - 20):top + 150, x0:x1]
pair = np.vstack([crop(im.astype(np.uint8)), np.full((6, x1 - x0, 3), (0, 0, 255), np.uint8), crop(res)])
cv2.imwrite(check, cv2.resize(pair, (1400, int(1400 * pair.shape[0] / pair.shape[1]))))
print(out, 'top', top, 'limit', limit)
