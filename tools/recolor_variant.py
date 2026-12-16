"""Colour variants of a painted product photo on white, from the luminance of a source colour.

    .cache/photo-venv/Scripts/python.exe tools/recolor_variant.py SRC.jpg OUT.jpg '#rrggbb' [gain]

Only the paint of the source colour (blue by default) changes; shading follows the source's
luminance. Reflector stickers keep their red stripes and get a neutral white panel, since the
source's white panel picks up a blue tint from the paint around it.
"""
import sys

import cv2
import numpy as np
from PIL import Image


def recolor(src, hex_code, gain=1.0, hue=(110, 195)):
    hsv = cv2.cvtColor(src, cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
    H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    strong = ((H > hue[0] + 10) & (H < hue[1] - 10) & (S > 60)).astype(np.uint8)
    near = cv2.dilate(strong, np.ones((25, 25), np.uint8)).astype(bool)
    paint = ((H > hue[0]) & (H < hue[1]) & (S > 18)) & near

    # Reflector stickers: the red stripes, and the bright panel between them.
    red = (((H < 12) | (H > 240)) & (S > 110) & (V > 90)).astype(np.uint8)
    sticker = np.zeros_like(red)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(cv2.dilate(red, np.ones((15, 9), np.uint8)), 8)
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if area > 150:
            pad = int(h * 0.2) + 6  # the white panel runs past the outer stripes
            cv2.rectangle(sticker, (x - 4, y - pad), (x + w + 4, y + h + pad), 1, -1)
    panel = sticker.astype(bool) & (S < 110) & (V > 120) & ~red.astype(bool)
    # Close pin-holes and the 1-2 px rim, where the tint is stronger, without leaving the sticker.
    panel = cv2.morphologyEx(panel.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)).astype(bool)
    panel &= sticker.astype(bool) & ~red.astype(bool)
    paint &= ~(panel | red.astype(bool))

    alpha = cv2.GaussianBlur(paint.astype(np.float32), (0, 0), 1.2)[..., None]
    lum = cv2.cvtColor(src, cv2.COLOR_RGB2LAB)[..., 0].astype(np.float32) / 255
    ref = np.median(lum[strong > 0])
    target = np.array([int(hex_code[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
    col = np.clip(target * (lum / ref)[..., None] * gain, 0, 1)
    highlight = np.clip((lum - 0.85) / 0.15, 0, 1)[..., None]
    col = col * (1 - highlight) + lum[..., None] * highlight
    out = src.astype(np.float32) / 255 * (1 - alpha) + col * alpha
    # Neutral white panel: the source's brightness without its tint.
    grey = np.repeat(np.clip(lum * 1.05, 0, 1)[..., None], 3, axis=2)
    pm = cv2.GaussianBlur(panel.astype(np.float32), (0, 0), 0.8)[..., None]
    out = out * (1 - pm) + grey * pm
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


if __name__ == '__main__':
    src = np.asarray(Image.open(sys.argv[1]).convert('RGB'))
    gain = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    Image.fromarray(recolor(src, sys.argv[3], gain)).save(sys.argv[2], quality=92, optimize=True, progressive=True)
