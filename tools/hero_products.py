"""
Builds static/img/hero-products.webp: three real products on a transparent background,
each with a "РИЛА-СНМ · 1971" sticker (the stickers are added here, not on the photos).

    python tools/hero_products.py <folder with skip.png, plastic.png and bin.png cut-outs>

The cut-outs are transparent PNGs cropped to the product.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

BASE = Path(__file__).resolve().parent.parent
FONTS = BASE / 'catalog' / 'fonts'
GREEN = (11, 52, 37)


def sticker(width, height):
    """The flat sticker art, drawn at 3x and scaled down for clean edges."""
    w, h = width * 3, height * 3
    art = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(art)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 7, fill=(252, 253, 251, 255))
    m = h // 16
    d.rounded_rectangle([m, m, w - m, h - m], radius=h // 9, outline=GREEN, width=max(3, h // 60))

    def fit(text, name, max_w, max_h):
        size = max_h * 2
        while True:
            font = ImageFont.truetype(str(FONTS / name), size)
            l, t, r, b = font.getbbox(text)
            if r - l <= max_w and b - t <= max_h:
                return font
            size -= 2

    # Manrope for the year too: Playfair's figures hang below the line and ran into the border.
    # Each line is placed by its real outline, so both sit inside the frame with even margins.
    for text, max_h, centre in (('РИЛА-СНМ', int(h * .23), .32), ('1971', int(h * .3), .66)):
        font = fit(text, 'Manrope-Bold.ttf', int(w * .78), max_h)
        l, t, r, b = font.getbbox(text)
        d.text((w / 2 - (l + r) / 2, h * centre - (t + b) / 2), text, font=font, fill=GREEN)
    return art.resize((width, height), Image.LANCZOS)


def perspective(art, quad, size):
    """Place the art so its corners land on quad (top-left, top-right, bottom-right, bottom-left)."""
    w, h = art.size
    rows, values = [], []
    for (x, y), (u, v) in zip(quad, [(0, 0), (w, 0), (w, h), (0, h)]):
        rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        values += [u, v]
    coefficients = np.linalg.solve(np.array(rows, float), np.array(values, float))
    return art.transform(size, Image.PERSPECTIVE, tuple(coefficients), Image.BICUBIC)


def cylinder(art, radius, sag):
    """Wrap the art round a drum seen slightly from above."""
    src = np.array(art)
    h, w = src.shape[:2]
    half = int(radius * np.sin(w / 2 / radius))
    out = np.zeros((h + sag, half * 2, 4), np.uint8)
    for x in range(half * 2):
        angle = np.arcsin(np.clip((x - half + .5) / radius, -1, 1))
        sx = int(np.clip(w / 2 + radius * angle, 0, w - 1))
        dy = int(round(sag * np.cos(angle * 1.6)))
        column = src[:, sx].copy()
        column[:, :3] = (column[:, :3] * (.72 + .28 * np.cos(angle))).astype(np.uint8)
        out[max(dy, 0):max(dy, 0) + h, x] = column
    return Image.fromarray(out)


def apply(product, layer):
    """Lay a sticker on the product, taking on a little of the surface's light."""
    base = np.array(product).astype(float)
    top = np.array(layer).astype(float)
    cover = top[..., 3:] / 255
    luminance = base[..., :3].mean(axis=2)
    mean = luminance[cover[..., 0] > .5].mean()
    light = np.clip(1 + (luminance - mean) / 255 * .7, .82, 1.1)[..., None]
    base[..., :3] = base[..., :3] * (1 - cover) + np.clip(top[..., :3] * light * .95, 0, 255) * cover
    return Image.fromarray(base.astype(np.uint8))


def contact_shadow(canvas, product, x, y):
    """A soft shadow built from the points where the product actually touches the floor."""
    alpha = np.array(product.getchannel('A')) > 128
    h, w = alpha.shape
    mask = Image.new('L', canvas.size)
    d = ImageDraw.Draw(mask)
    for column in range(w):
        solid = np.nonzero(alpha[:, column])[0]
        if solid.size and solid[-1] > h * .78:
            d.line([(x + column - 8, y + solid[-1] - 5), (x + column - 8, y + solid[-1] + 9)], fill=150)
    for blur, strength in ((6, .9), (28, .75)):
        soft = mask.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * strength))
        shade = Image.new('RGBA', canvas.size, (12, 30, 22, 0))
        shade.putalpha(soft)
        canvas.alpha_composite(shade)


def main(folder):
    cut = {name: Image.open(Path(folder) / f'{name}.png').convert('RGBA') for name in ('skip', 'plastic', 'bin')}

    skip = cut['skip']
    layer = perspective(sticker(540, 300), [(752, 316), (1040, 303), (1040, 463), (752, 493)], skip.size)
    skip = apply(skip, layer)

    plastic = cut['plastic']
    layer = perspective(sticker(540, 350), [(228, 690), (692, 752), (690, 1062), (240, 984)], plastic.size)
    plastic = apply(plastic, layer)

    drum = cut['bin']
    wrapped = cylinder(sticker(320, 215), radius=200, sag=22)
    layer = Image.new('RGBA', drum.size)
    layer.alpha_composite(wrapped, (313 - wrapped.width // 2, 465))
    drum = apply(drum, layer)

    canvas = Image.new('RGBA', (1760, 1180))
    # (product, height on the canvas, left edge, floor line): back to front.
    for product, height, left, floor in (
        (skip, 790, 250, 950),
        (plastic, 700, 20, 1120),
        (drum, 790, 1320, 1110),
    ):
        scaled = product.resize((round(product.width * height / product.height), height), Image.LANCZOS)
        position = (left, floor - height)
        contact_shadow(canvas, scaled, *position)
        canvas.alpha_composite(scaled, position)

    box = canvas.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox()
    canvas = canvas.crop(box)
    canvas = canvas.resize((1600, round(canvas.height * 1600 / canvas.width)), Image.LANCZOS)
    out = BASE / 'static' / 'img' / 'hero-products.webp'
    canvas.save(out, quality=90, method=6)
    for width in (800, 1200):   # lighter copies for phones and ordinary screens (srcset on the home page)
        copy = canvas.resize((width, round(canvas.height * width / canvas.width)), Image.LANCZOS)
        copy.save(out.with_name(f'hero-products-{width}.webp'), quality=90, method=6)
    print(out, canvas.size, out.stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main(sys.argv[1])
