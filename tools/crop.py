"""Trims photographs to what is worn and fits them into the 240 px wardrobe picture. Called by thumbs.mjs."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

raw = sys.argv[1]
for a in sys.argv[2:]:
    n, slot = a.split(":"); im = Image.open(f"{raw}/{n}.webp").convert("RGBA"); m = np.asarray(im)[..., 3] > 24
    if not m.any(): print("EMPTY", n); continue
    if slot in ("ears", "wrist"):  # one of a pair is enough
        l, k = ndimage.label(ndimage.binary_dilation(m, iterations=9)); big = np.argmax(np.bincount(l[m])[1:]) + 1; p = np.asarray(im).copy(); p[l != big] = 0; im = Image.fromarray(p); m = m & (l == big)
    y, x = np.where(m); im = im.crop((x.min(), y.min(), x.max() + 1, y.max() + 1)); k = 228 / max(im.size); im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", (240, 240)); out.paste(im, ((240 - im.width) // 2, (240 - im.height) // 2)); out.save(f"public/assets/ui/{n}.webp", quality=86, method=4)
print(len(sys.argv) - 2, "pictures")
