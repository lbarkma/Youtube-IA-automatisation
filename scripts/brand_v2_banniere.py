import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, out = sys.argv[1], sys.argv[2]
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
W, H = 2560, 1440
strip = Image.open(src).convert("RGB")
sw = 1780; sh = round(sw * strip.height / strip.width)
strip = strip.resize((sw, sh), Image.LANCZOS)
x0 = (W - sw) // 2; y0 = (H - sh) // 2
# Fond : le même bandeau étiré et très flou (pour TV/ordi), puis bandeau net fondu sur les bords
_l = strip.crop((0, 0, 40, sh)).resize((1, 2)); _r = strip.crop((sw - 40, 0, sw, sh)).resize((1, 2))
bg = Image.new("RGB", (W, H))
for x in range(W):
    t = x / (W - 1)
    for k, (y1, y2) in enumerate(((0, H // 2), (H // 2, H))):
        c = tuple(int(_l.getpixel((0, k))[j] * (1 - t) + _r.getpixel((0, k))[j] * t) for j in range(3))
        ImageDraw.Draw(bg).line([(x, y1), (x, y2)], fill=c)
bg = bg.filter(ImageFilter.GaussianBlur(120))
mask = Image.new("L", (sw, sh), 255); md = ImageDraw.Draw(mask)
F = 230
for i in range(F):
    a = int(255 * i / F)
    md.line([(i, 0), (i, sh)], fill=a); md.line([(sw - 1 - i, 0), (sw - 1 - i, sh)], fill=a)
    md.line([(0, i), (sw, i)], fill=min(a, 255)) if False else None
canvas = bg.copy(); canvas.paste(strip, (x0, y0), mask)
# fondu haut/bas
FV = 30
for i in range(FV):
    a = i / FV
    for yy, src_y in ((y0 + i, y0 + i), (y0 + sh - 1 - i, y0 + sh - 1 - i)):
        row_s = strip.crop((0, yy - y0, sw, yy - y0 + 1)); row_b = bg.crop((x0, yy, x0 + sw, yy + 1))
        canvas.paste(Image.blend(row_b, row_s, a), (x0, yy), mask.crop((0, yy - y0, sw, yy - y0 + 1)))
d = ImageDraw.Draw(canvas)
def txt(xy, s, size, fill, stroke, sw_):
    f = ImageFont.truetype(FONT, size)
    d.text(xy, s, font=f, fill=fill, stroke_width=sw_, stroke_fill=stroke, anchor="lm")
    return d.textbbox(xy, s, font=f, anchor="lm", stroke_width=sw_)
NAVY = (22, 30, 70); GREEN = (120, 205, 40)
lx = 560
# ombre portée
f1 = ImageFont.truetype(FONT, 190)
d.text((lx + 10, 655 + 12), "IFSTORM", font=f1, fill=NAVY, stroke_width=16, stroke_fill=NAVY, anchor="lm")
txt((lx, 655), "IFSTORM", 190, (255, 255, 255), NAVY, 16)
b = txt((lx + 6, 800), "Et si c'était ", 74, NAVY, (255, 255, 255), 0)
txt((b[2] + 4, 800), "TOI ?", 74, GREEN, NAVY, 7)
txt((lx + 6, 880), "Une nouvelle histoire chaque jour", 44, (255, 255, 255), NAVY, 5)
canvas.save(out, quality=92)
# aperçu zones : téléphone (1546x423) et ordi (2560x423)
prev = canvas.resize((1280, 720)); pd = ImageDraw.Draw(prev)
pd.rectangle((507 / 2, 508 / 2, 2053 / 2, 931 / 2), outline=(255, 0, 0), width=3)
pd.rectangle((0, 508 / 2, 1279, 931 / 2), outline=(0, 120, 255), width=2)
prev.save("/tmp/banniere_zones.jpg", quality=85)
canvas.crop((507, 508, 2053, 931)).save("/tmp/banniere_tel.jpg", quality=88)
