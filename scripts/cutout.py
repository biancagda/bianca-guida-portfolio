"""Détoure des objets (cartes, téléphone) d'une capture sur fond clair, à partir de leurs contours.
Garde les pixels d'origine dans chaque forme, rend le reste transparent et ajoute une ombre douce.
Usage : python3 scripts/cutout.py source sortie.png "rect:x0,y0,x1,y1[,rayon]" ... """
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops

src, dst, *shapes = sys.argv[1:]
im = Image.open(src).convert("RGB")
mask = Image.new("L", im.size, 0)
d = ImageDraw.Draw(mask)
for s in shapes:
    v = [int(x) for x in s.split(":")[1].split(",")]
    x0, y0, x1, y1 = v[:4]
    r = v[4] if len(v) > 4 else 3
    d.rounded_rectangle((x0, y0, x1, y1), radius=r, fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(0.8))
pad = 70
bx = mask.getbbox()
box = (max(bx[0] - pad, 0), max(bx[1] - pad // 2, 0), min(bx[2] + pad, im.width), min(bx[3] + pad, im.height))
obj = im.convert("RGBA"); obj.putalpha(mask)
# ombre portée douce, décalée vers le bas
sh_a = mask.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.55))
shadow = Image.new("RGBA", im.size, (0, 0, 0, 0)); shadow.putalpha(sh_a)
shadow = ImageChops.offset(shadow, 0, 18)
out = Image.new("RGBA", im.size, (0, 0, 0, 0))
out.alpha_composite(shadow); out.alpha_composite(obj)
out = out.crop(box)
out.save(dst, optimize=True)
print(dst, out.size)
