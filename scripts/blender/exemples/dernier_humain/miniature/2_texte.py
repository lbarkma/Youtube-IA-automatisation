"""Finition de la miniature : couleurs franches, rayons, liseré blanc, étiquettes BD et flèches (codes des miniatures de TOI).

    python3 miniature/2_texte.py /tmp/mini/r sortie.jpg
"""
import math, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

src, out = Path(sys.argv[1]), sys.argv[2]; L, H = 1280, 720; K = 2; W2, H2 = L * K, H * K
POLICE = str(Path(__file__).resolve().parents[5] / 'assets/fonts/Fredoka-Bold.ttf')
fond = Image.open(sorted(src.glob('f*.jpg'))[-1]).convert('RGB').resize((W2, H2), Image.LANCZOS); pers = Image.open(src / 'persos.png').resize((W2, H2), Image.LANCZOS); a = pers.split()[3]


def franc(im, rvb, gamma):   # retire le voile rose du portique rouge et assombrit les demi-teintes (le blanc reste blanc)
    return im.point([int(255 * min(1, (v / 255) ** (gamma * k))) for k in rvb for v in range(256)])


def vif(im, sat, con, lum=1.0): return ImageEnhance.Brightness(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(sat)).enhance(con)).enhance(lum)


def etaler(m, r):   # masque élargi de r pixels, calculé au quart de la taille
    p = m.resize((W2 // 4, H2 // 4)); p = p.filter(ImageFilter.MaxFilter(2 * (r // 4) + 1)); return p.resize((W2, H2), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2)).point(lambda v: max(0, min(255, (v - 96) * 4)))


# décor : couleurs franches, bords plus sombres, rayons clairs autour de toi
im = vif(franc(fond, (1.12, 1.0, .98), 1.45), 1.45, 1.10, .96); ray = Image.new('L', (L // 2, H // 2), 0); d = ImageDraw.Draw(ray); cx, cy = 148, 170
for i in range(28):
    t = i * 2 * math.pi / 28; d.polygon([(cx, cy)] + [(cx + 900 * math.cos(t + s), cy + 900 * math.sin(t + s)) for s in (-.045, .045)], fill=70)
im.paste('#fff6c8', mask=ray.filter(ImageFilter.GaussianBlur(1.5)).resize((W2, H2), Image.BICUBIC))
# toi et l'inspecteur : liseré blanc, couleurs franches
im.paste('#ffffff', mask=etaler(a, 16)); im.paste(vif(franc(fond, (1.22, .98, 1.0), 1.45), 1.35, 1.12), mask=a)


def etiquette(txt, x, y, taille, coul, angle, fleche):
    f = ImageFont.truetype(POLICE, taille * K); g = f.getbbox(txt); m = 90 * K; pas = 14 * K; w, h = int(sum(f.getlength(c) + pas for c in txt)) + 2 * m, g[3] - g[1] + 2 * m
    t = Image.new('L', (w, h), 0); u = m
    for c in txt: ImageDraw.Draw(t).text((u, m - g[1]), c, font=f, fill=255, stroke_width=3 * K, stroke_fill=255); u += f.getlength(c) + pas   # lettres écartées : le contour ne les colle pas
    t = t.transform((w, h), Image.AFFINE, (1, .18, -.18 * h / 2, 0, 1, 0), Image.BICUBIC).rotate(angle, Image.BICUBIC); T = Image.new('L', (W2, H2), 0); T.paste(t, (x * K - w // 2, y * K - h // 2))
    F = Image.new('L', (W2, H2), 0); d = ImageDraw.Draw(F); (x0, y0), (x1, y1) = [(p[0] * K, p[1] * K) for p in fleche]; b = math.atan2(y1 - y0, x1 - x0); q = 26 * K
    d.line([(x0, y0), (x1 - q * .5 * math.cos(b), y1 - q * .5 * math.sin(b))], fill=255, width=13 * K); d.polygon([(x1, y1)] + [(x1 - q * 1.25 * math.cos(b + s), y1 - q * 1.25 * math.sin(b + s)) for s in (-.62, .62)], fill=255); M = ImageChops.lighter(T, F)
    im.paste(coul, mask=etaler(M, 40).filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .85))); im.paste(coul, mask=etaler(M, 28)); im.paste('#2a0f3a', mask=etaler(M, 12)); im.paste('#ffffff', mask=M)


def eclats(x, y, r0, r1, angles, coul='#ffd400'):   # petits traits de surprise
    M = Image.new('L', (W2, H2), 0); d = ImageDraw.Draw(M)
    for q in angles:
        c, s_ = math.cos(math.radians(q)), math.sin(math.radians(q)); e = 7 * K; X = lambda r, t: ((x + r * c) * K - t * s_, (y + r * s_) * K + t * c); d.polygon([X(r0, -e * .5), X(r1, -e), X(r1, e), X(r0, e * .5)], fill=255)
    im.paste('#2a0f3a', mask=etaler(M, 10)); im.paste(coul, mask=M)


def goutte(x, y, r):   # sueur
    M = Image.new('L', (W2, H2), 0); d = ImageDraw.Draw(M); x, y, r = x * K, y * K, r * K; d.ellipse([x - r, y - r, x + r, y + r], fill=255); d.polygon([(x - r * .92, y - r * .4), (x, y - r * 2.5), (x + r * .92, y - r * .4)], fill=255)
    im.paste('#2a0f3a', mask=etaler(M, 10)); im.paste('#58ccff', mask=M); ImageDraw.Draw(im).ellipse([x - r * .5, y - r * .1, x - r * .1, y + r * .5], fill='#ffffff')


for g_ in ((84, 372, 11), (62, 330, 8)): goutte(*g_)
eclats(980, 300, 232, 272, (-164, -153, -142))
etiquette('HUMAIN', 256, 64, 90, '#f0142c', 4, ((252, 118), (248, 158)))
etiquette('412 ROBOTS', 812, 58, 74, '#0fa84a', -3, ((652, 106), (634, 300)))
im = im.resize((L, H), Image.LANCZOS); im.save(out, quality=93); print(out, im.size, Path(out).stat().st_size // 1024, 'Ko')
