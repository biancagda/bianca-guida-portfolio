"""Efface une zone d'une image en la recouvrant d'un morceau voisin (bords adoucis).
Usage : python3 scripts/erase.py source sortie  x0,y0,x1,y1[:dx,dy] ...  [--crop=x0,y0,x1,y1]
Sans :dx,dy, le script choisit le morceau voisin qui raccorde le mieux."""
import sys
from PIL import Image, ImageChops, ImageFilter, ImageStat

src, dst, *ops = sys.argv[1:]
crop = None
im = Image.open(src).convert("RGB")
for op in ops:
    if op.startswith("--crop="):
        crop = tuple(int(v) for v in op[7:].split(",")); continue
    box, _, off = op.partition(":")
    x0, y0, x1, y1 = (int(v) for v in box.split(","))
    w, h = x1 - x0, y1 - y0
    def score(p):
        t = im.copy(); t.paste(p, (x0, y0))
        a = t.crop((x0 - 6, y0 - 6, x1 + 6, y1 + 6)); b = im.crop((x0 - 6, y0 - 6, x1 + 6, y1 + 6))
        ring = Image.new("L", a.size, 255); ring.paste(0, (10, 10, a.width - 10, a.height - 10))
        return ImageStat.Stat(ImageChops.difference(a, b).convert("L"), mask=ring).mean[0]
    if off:
        dx, dy = (int(v) for v in off.split(","))
        cands = [(dx, dy)]
    else:
        cands = [(-w - 8, 0), (-2 * w - 16, 0), (0, -h - 8), (0, h + 8), (w + 8, 0), (-w - 8, -h - 8), (-w - 8, h + 8)]
    patches = []
    for dx, dy in cands:
        bx, by = x0 + dx, y0 + dy
        if bx >= 0 and by >= 0 and bx + w <= im.width and by + h <= im.height:
            patches.append(im.crop((bx, by, bx + w, by + h)))
    best = min(patches, key=score)
    m = Image.new("L", (w, h), 0); f = max(3, min(w, h) // 6); m.paste(255, (f, f, w - f, h - f))
    im.paste(best, (x0, y0), m.filter(ImageFilter.GaussianBlur(f / 1.5)))
if crop:
    im = im.crop(crop)
im.save(dst, quality=90)
print(dst, im.size)
