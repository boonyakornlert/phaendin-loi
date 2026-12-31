# Home-screen icons from the ChatGPT artwork: python -I tools/icon.py   (art/icon.jpg -> art/icons/*.png)
import os
from PIL import Image, ImageFilter, ImageDraw

here = os.path.dirname(os.path.abspath(__file__))
art = os.path.join(here, "..", "..", "art")
out = os.path.join(art, "icons")
os.makedirs(out, exist_ok=True)
im = Image.open(os.path.join(art, "icon.jpg")).convert("RGB")
for n in (180, 192, 512):
    im.resize((n, n), Image.LANCZOS).save(os.path.join(out, "icon-%d.png" % n), optimize=True)
# phones may cut this one into a circle: the picture steps back and its own sky and rock run on to the edge
S, k = 1024, .9
q = round(S * k)
o = (S - q) // 2
big = im.resize((q, q), Image.LANCZOS)
bg = im.resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(26))
mask = Image.new("L", (q, q), 0)
ImageDraw.Draw(mask).rectangle((34, 34, q - 35, q - 35), fill=255)
bg.paste(big, (o, o), mask.filter(ImageFilter.GaussianBlur(16)))
bg.resize((512, 512), Image.LANCZOS).save(os.path.join(out, "icon-maskable-512.png"), optimize=True)
print(sorted((f, os.path.getsize(os.path.join(out, f)) // 1024) for f in os.listdir(out)))
