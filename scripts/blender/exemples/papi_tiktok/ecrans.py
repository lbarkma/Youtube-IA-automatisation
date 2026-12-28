"""Les pages de l'album de Papi : dessinées image par image au montage (5_final.py), rien à ranger dans le dépôt.

    from ecrans import naissance, Pages
    naissance()                                   # la photo du jour de ta naissance (560 × 460), aussi accrochée au mur dans 3_scene.py
    Pages().image(2, ['Celle-là…'], 1.0, z=1.2)   # une page 1080 × 1920 : photo collée, coins dorés, mots écrits à la main (Caveat, licence OFL)
"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
ENCRE, STYLO = '#2b2470', '#2f49b8'; TMP = Path('/tmp/papt')


def _photo(k):
    import decor_papi as DP
    return DP.photo(k)


def naissance():
    """Papi, bien plus heureux que sur toutes les autres, tient un bébé (toi) emmailloté de vert."""
    import decor_papi as DP
    TMP.mkdir(exist_ok=True); p = TMP / 'photo_naissance.png'; S = 3; W, H = 560 * S, 460 * S; im = Image.new('RGB', (W, H), '#ffe3a8'); d = ImageDraw.Draw(im)
    e = lambda b, c, w=9: d.ellipse([v * S for v in b], fill=c, outline=ENCRE, width=w * S); r = lambda b, q, c, w=9: d.rounded_rectangle([v * S for v in b], q * S, fill=c, outline=ENCRE, width=w * S)
    r((350, 40, 520, 190), 14, '#8fd0ff'); d.line([435 * S, 40 * S, 435 * S, 190 * S], fill=ENCRE, width=7 * S); d.line([350 * S, 115 * S, 520 * S, 115 * S], fill=ENCRE, width=7 * S)   # fenêtre de la maternité
    for x, y, c in ((60, 70, '#ff7f9f'), (110, 44, '#ffd23a'), (150, 86, '#4fdc6a')): d.line([x * S, (y + 30) * S, 95 * S, 210 * S], fill=ENCRE, width=4 * S); e((x - 28, y - 34, x + 28, y + 32), c, 7)   # ballons
    r((150, 285, 410, 520), 60, '#5a7ac8')                                   # le corps, puis la tête de Papi
    for s in (-1, 1): e((280 + s * 104 - 36, 120, 280 + s * 104 + 36, 226), '#e2e2ea')
    e((174, 72, 386, 284), '#ffffff')
    for q in (-20, 4, 26): d.line([(280 + q) * S, 78 * S, (280 + 1.7 * q) * S, 44 * S], fill=ENCRE, width=8 * S)
    for s in (-1, 1): d.arc([(280 + s * 42 - 18) * S, 160 * S, (280 + s * 42 + 18) * S, 196 * S], 195, 345, fill=ENCRE, width=9 * S); d.ellipse([(280 + s * 42 - 34) * S, 144 * S, (280 + s * 42 + 34) * S, 212 * S], outline=ENCRE, width=7 * S); e((280 + s * 78 - 9, 214, 280 + s * 78 + 9, 240), '#8fd8ff', 4)   # yeux fermés de joie, larmes
    d.line([272 * S, 174 * S, 288 * S, 174 * S], fill=ENCRE, width=7 * S); d.chord([246 * S, 208 * S, 314 * S, 270 * S], 0, 180, fill='#e8203a', outline=ENCRE, width=7 * S); e((230, 212, 330, 240), '#e2e2ea', 7)
    e((176, 320, 400, 452), '#7fdc8a')                                       # le bébé dans sa couverture verte
    e((186, 306, 306, 426), '#ffffff'); d.arc([228 * S, 290 * S, 262 * S, 330 * S], 150, 400, fill='#3a2416', width=9 * S)
    for x in (222, 266): d.arc([(x - 13) * S, 350 * S, (x + 13) * S, 374 * S], 20, 160, fill=ENCRE, width=7 * S)
    e((234, 378, 256, 398), '#ff9db4', 6); [d.ellipse([(x - 9) * S, 376 * S, (x + 9) * S, 390 * S], fill='#ffc0cf') for x in (206, 284)]
    for x, y in ((342, 352), (366, 392), (330, 414)): d.ellipse([(x - 8) * S, (y - 8) * S, (x + 8) * S, (y + 8) * S], fill='#d8ffd8')
    for x0, x1, y in ((120, 214, 446), (440, 340, 440)): d.line([x0 * S, 400 * S, x1 * S, y * S], fill=ENCRE, width=58 * S); d.line([x0 * S, 400 * S, x1 * S, y * S], fill='#5a7ac8', width=40 * S); e((x1 - 26, y - 28, x1 + 26, y + 22), '#ffffff', 8)
    im.resize((560, 460), Image.LANCZOS).save(p); im.save(TMP / 'photo_naissance_hd.png'); return str(p)


def _hd(k):
    """La photo k du mur, agrandie proprement pour un gros plan (traits lissés)."""
    if k == 'naissance': naissance(); return Image.open(TMP / 'photo_naissance_hd.png').convert('RGB')
    return Image.open(_photo(k)).convert('RGB').resize((1680, 1380), Image.LANCZOS).filter(ImageFilter.UnsharpMask(5, 160, 2))


class Pages:
    """Dessinées en 2160 × 3840 (S = 2) pour rester nettes de près ; toutes les positions sont données en 1080 × 1920."""
    W, H, S = 1080, 1920, 2

    def __init__(self): self.c = {}

    def fond(self, k, calque=False):
        """La page sans les mots : papier crème, reliure, photo collée de travers, coins dorés. calque = feuille de papier fin posée sur la photo."""
        if (k, calque) in self.c: return self.c[k, calque]
        S = self.S; W, H = self.W, self.H; r = np.random.default_rng(3); a = np.full((H, W, 3), (252, 243, 220), np.float32) + r.normal(0, 1.6, (H, W, 1)); a -= (np.clip(150 - np.arange(W), 0, 150)[None, :, None] / 150) ** 2 * np.array([46, 50, 60])
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((W * S, H * S), Image.BILINEAR); d = ImageDraw.Draw(im); q = lambda *v: [x * S for x in v]
        for y in (1130, 1262, 1394): d.line(q(120, y + 34, 960, y + 34), fill='#e6d6b4', width=4 * S)
        for y in (300, 960, 1620): d.ellipse(q(22, y - 22, 66, y + 22), fill='#8a3040', outline=ENCRE, width=7 * S)
        ph = _hd(k).resize((800 * S, 657 * S), Image.LANCZOS); cad = Image.new('RGBA', (900 * S, 757 * S), (0, 0, 0, 0)); dc = ImageDraw.Draw(cad); dc.rounded_rectangle(q(14, 14, 886, 743), 10 * S, fill='#ffffff', outline=ENCRE, width=8 * S); cad.paste(ph, (50 * S, 50 * S)); dc.rectangle(q(50, 50, 850, 707), outline=ENCRE, width=6 * S)
        if calque: v = Image.new('RGBA', cad.size, (0, 0, 0, 0)); ImageDraw.Draw(v).rectangle(q(56, 56, 844, 701), fill=(250, 246, 236, 246)); cad.alpha_composite(v)
        for x, y, sx, sy in ((0, 0, 1, 1), (900, 0, -1, 1), (0, 757, 1, -1), (900, 757, -1, -1)): dc.polygon([(x * S, y * S), ((x + sx * 120) * S, y * S), (x * S, (y + sy * 120) * S)], fill='#ffc62e', outline=ENCRE, width=7 * S)
        cad = cad.rotate(2.2 if k != 'naissance' else -1.6, Image.BICUBIC, expand=True); om = Image.new('L', im.size, 0); x, y = 548 * S - cad.width // 2, 660 * S - cad.height // 2
        om.paste(cad.getchannel('A').point(lambda v: v * 120 // 255), (x + 12 * S, y + 22 * S)); om = om.resize((W // 2, H // 2)).filter(ImageFilter.GaussianBlur(8)).resize(im.size, Image.BILINEAR); im.paste((60, 36, 20), (0, 0), om); im.paste(cad, (x, y), cad); self.c[k, calque] = im; return im

    def image(self, k, lignes=(), fait=1, z=1.0, vise=(540, 960), dx=0, calque=0, taille=122):
        """fait = lignes déjà écrites (1,5 = la 1re et la moitié de la 2e) ; z = zoom, vise = point gardé au centre ; dx = page qui glisse (px) ; calque : 1 = posé sur la photo, 0 = levé."""
        S = self.S; im = (self.fond(k, True) if calque >= 1 else self.fond(k)).copy(); police = lambda n: ImageFont.truetype(str(ICI / 'Caveat-Bold.ttf'), n * S)
        if 0 < calque < 1: c = self.fond(k, True); y = int(1080 * S * calque); im.paste(c.crop((0, 0, im.width, y)), (0, 0)); ImageDraw.Draw(im).rectangle([110 * S, y - 5 * S, 990 * S, y + 3 * S], fill='#d8cdb4')   # la feuille se soulève
        f = police(taille)
        while max((f.getlength(l) for l in lignes), default=0) > 850 * S: taille -= 4; f = police(taille)
        for i, l in enumerate(lignes):
            e = min(1, fait - i)
            if e <= 0: break
            n = f.getlength(l); x0, y = 110 * S, (1130 + 132 * i) * S; c = Image.new('L', im.size, 0); ImageDraw.Draw(c).text((x0, y), l, font=f, fill=255, anchor='lm', stroke_width=S, stroke_fill=255); x = x0 + e * n
            if e < 1: c.paste(0, (int(x), 0, *im.size))
            im.paste(STYLO, (0, 0), c)
            if e < 1: self._stylo(im, x, y + 14 * S * math.sin(e * n / S * .16))
        w, h = self.W / z, self.H / z; cx = min(max(vise[0], w / 2), self.W - w / 2); cy = min(max(vise[1], h / 2), self.H - h / 2); im = im.resize((self.W, self.H), Image.LANCZOS, box=((cx - w / 2) * S, (cy - h / 2) * S, (cx + w / 2) * S, (cy + h / 2) * S))
        if dx: o = Image.new('RGB', im.size, '#f3e6c4'); o.paste(im, (round(dx), 0)); ImageDraw.Draw(o).rectangle([dx - 10, 0, dx, self.H], fill='#c9b48a'); im = o
        return im

    def _stylo(self, im, x, y):
        q = lambda a, b: (x + a * self.S, y + b * self.S); d = ImageDraw.Draw(im); L = 7 * self.S
        d.polygon([q(0, 0), q(14, -44), q(150, -330), q(204, -304), q(62, -22)], fill='#e8203a', outline=ENCRE, width=L); d.polygon([q(0, 0), q(14, -44), q(62, -22)], fill='#ffe2a0', outline=ENCRE, width=L)
