# Turns the PNG pages exported from Canva into game assets: python tools/art.py
# in : ../art/canva-1.png (key art), canva-3.png (4x4 icon sheet on magenta)
import os
from PIL import Image
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
art, out = os.path.join(here, "..", "..", "art"), os.path.join(here, "..", "src", "img")
os.makedirs(out, exist_ok=True)
Image.open(os.path.join(art, "canva-1.png")).convert("RGB").resize((1600, 900), Image.LANCZOS).save(os.path.join(out, "title.webp"), quality=84, method=6)

im = np.asarray(Image.open(os.path.join(art, "canva-3.png")).convert("RGB").crop((420, 0, 1500, 1080))).astype(float)
# un-mix the magenta backdrop: magenta is the only colour with red and blue both above green
raw = np.minimum(im[..., 0], im[..., 2]) - im[..., 1]
m = np.clip(raw / (np.median(raw[:12]) * .96), 0, 1)
a = 1 - m
a[a < .1] = 0
rgb = np.where(a[..., None] > 0, (im - m[..., None] * np.array([255, 0, 255])) / np.maximum(a[..., None], .06), 0)
sheet = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype("uint8"), "RGBA")
S, rows = 112, (0, 270, 540, 790, 1066)     # the hourglass sits a little high in its row
atlas = Image.new("RGBA", (S * 4, S * 4))
for j in range(4):
    for i in range(4):
        cell = sheet.crop((i * 270, rows[j], i * 270 + 270, rows[j + 1]))
        box = Image.fromarray((np.asarray(cell)[..., 3] > 40).astype("uint8") * 255).getbbox()
        c = cell.crop(box)
        k = (S - 6) / max(c.size)
        c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS)
        atlas.paste(c, (i * S + (S - c.width) // 2, j * S + (S - c.height) // 2))
atlas.save(os.path.join(out, "icons.webp"), quality=90, method=6)
for f in sorted(os.listdir(out)):
    print(f, os.path.getsize(os.path.join(out, f)) // 1024, "KB")
