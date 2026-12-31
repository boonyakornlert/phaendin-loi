# Cuts the trailer art exported from Canva (magenta backdrop) into transparent pieces: python -I promo/cut.py
import os
from PIL import Image
import numpy as np
from collections import deque

here = os.path.dirname(os.path.abspath(__file__))
src, out = os.path.join(here, "art"), os.path.join(here, "img")
os.makedirs(out, exist_ok=True)


def key(path, box=None, bg=None):
    im = Image.open(os.path.join(src, path)).convert("RGB")
    if box:
        im = im.crop(box)
    a = np.asarray(im).astype(float)
    bg = np.median(a[:12].reshape(-1, 3), 0) if bg is None else np.array(bg, float)
    # how much backdrop is mixed into each pixel: red and blue standing above green
    raw = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]
    m = np.clip(raw / ((min(bg[0], bg[2]) - bg[1]) * .93), 0, 1)
    al = 1 - m
    al[al < .12] = 0
    rgb = np.where(al[..., None] > 0, (a - m[..., None] * bg) / np.maximum(al[..., None], .08), 0)
    return np.dstack([np.clip(rgb, 0, 255), al * 255]).astype("uint8"), a


def solid(px, keep):
    """purple artwork must not be taken for backdrop: everything not reachable from the border stays opaque"""
    rgba, a = px
    al = rgba[..., 3] > 128 if keep is None else keep
    h, w = al.shape
    seen = np.zeros((h, w), bool)
    q = deque([(0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)])
    for p in q:
        seen[p] = True
    while q:
        y, x = q.popleft()
        for j, i in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= j < h and 0 <= i < w and not seen[j, i] and not al[j, i]:
                seen[j, i] = True
                q.append((j, i))
    inside = ~seen
    # only fill where the colour really differs from pure backdrop (letter holes stay open)
    pure = np.abs(a - np.median(a[:12].reshape(-1, 3), 0)).sum(-1) < 60
    fill = inside & ~pure
    core = fill.copy()
    core[1:-1, 1:-1] = fill[1:-1, 1:-1] & fill[:-2, 1:-1] & fill[2:, 1:-1] & fill[1:-1, :-2] & fill[1:-1, 2:]
    rgba[core] = np.dstack([a, np.full((h, w), 255.)])[core].astype("uint8")
    return rgba


def save(rgba, name, w=None):
    im = Image.fromarray(rgba, "RGBA")
    box = Image.fromarray((rgba[..., 3] > 30).astype("uint8") * 255).getbbox()
    im = im.crop((max(0, box[0] - 4), max(0, box[1] - 4), box[2] + 4, box[3] + 4))
    if w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(os.path.join(out, name + ".png"))
    print(name, im.size)


Image.open(os.path.join(src, "4-keyart.png")).convert("RGB").save(os.path.join(out, "keyart.jpg"), quality=93)
save(key("5-logo.png")[0], "logo")
ui = "6-ui.png"
save(key(ui, (400, 10, 1520, 260))[0], "plate")
save(key(ui, (400, 270, 1520, 492))[0], "ribbon")
save(key(ui, (740, 480, 1180, 830))[0], "medal")
save(key(ui, (620, 825, 1300, 1060))[0], "button")
nm = "7-names.png"
for i, (n, box) in enumerate({"kacha": (200, 0, 900, 385), "hemman": (900, 40, 1720, 395), "saharin": (200, 390, 920, 685), "hedprai": (925, 390, 1720, 700), "takhon": (200, 690, 925, 1040), "phidip": (925, 712, 1720, 1040)}.items()):
    save(solid(key(nm, box), None), "name-" + n)
# headlines drawn by ChatGPT to match the Canva lettering
for n, f, box in (("build", "a", (40, 14, 765, 209)), ("train", "a", (12, 212, 797, 402)), ("sea", "a", (0, 425, 808, 582)), ("dead", "b", (4, 461, 804, 643))):
    save(key("8-headlines-%s.jpg" % f, box, (255, 0, 255))[0], "head-" + n)
