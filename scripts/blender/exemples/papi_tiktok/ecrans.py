"""Les pages de l'album de Papi : dessinées image par image au montage (5_final.py), rien à ranger dans le dépôt.

    from ecrans import naissance, Pages
    naissance()                                   # la photo du jour de ta naissance (560 × 460), aussi accrochée au mur dans 3_scene.py
    Pages().page(photo, lignes, ecrit, zoom, …)   # une page 1080 × 1920 : photo collée, coins dorés, mots écrits à la main (Caveat, licence OFL)
"""
import math, os, subprocess, sys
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


def police(n):
    return ImageFont.truetype(str(ICI / 'Caveat-Bold.ttf'), n)


class Pages:
    W, H = 1080, 1920

    def __init__(self): self.c = {}

    def fond(self, k, titre=''):
        """La page sans les mots, en 1080 × 1920 : papier crème, reliure, photo collée de travers, coins dorés."""
        if (k, titre) in self.c: return self.c[k, titre]
        W, H = self.W, self.H; r = np.random.default_rng(3); a = np.full((H, W, 3), (252, 243, 220), np.float32) + r.normal(0, 1.6, (H, W, 1)); a -= (np.clip(150 - np.arange(W), 0, 150)[None, :, None] / 150) ** 2 * np.array([46, 50, 60])
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for y in (1130, 1262, 1394): d.line([120, y + 34, 960, y + 34], fill='#e6d6b4', width=4)
        for y in (300, 960, 1620): d.ellipse([22, y - 22, 66, y + 22], fill='#8a3040', outline=ENCRE, width=7)
        ph = _hd(k).resize((800, 657), Image.LANCZOS); cad = Image.new('RGBA', (900, 757), (0, 0, 0, 0)); dc = ImageDraw.Draw(cad); dc.rounded_rectangle([14, 14, 886, 743], 10, fill='#ffffff', outline=ENCRE, width=8); cad.paste(ph, (50, 50)); dc.rectangle([50, 50, 850, 707], outline=ENCRE, width=6)
        for x, y, sx, sy in ((0, 0, 1, 1), (900, 0, -1, 1), (0, 757, 1, -1), (900, 757, -1, -1)): dc.polygon([(x, y), (x + sx * 120, y), (x, y + sy * 120)], fill='#ffc62e', outline=ENCRE, width=7)
        cad = cad.rotate(2.2 if k != 'naissance' else -1.6, Image.BICUBIC, expand=True); om = Image.new('RGBA', im.size, (0, 0, 0, 0)); x, y = 548 - cad.width // 2, 660 - cad.height // 2
        om.paste((60, 36, 20, 120), (x + 12, y + 22), cad.getchannel('A')); im = im.convert('RGBA'); im.alpha_composite(om.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(cad, (x, y)); self.c[k, titre] = im.convert('RGB'); return self.c[k, titre]

    def image(self, k, lignes, fait, z=1.0, vise=(540, 760), dx=0, taille=122):
        """fait = part déjà écrite (0 à 1) des lignes ; z = zoom, vise = point qui reste au centre ; dx = glissement (page qui arrive)."""
        im = self.fond(k).copy(); f = police(taille); d = ImageDraw.Draw(im); L = [f.getlength(l) for l in lignes]; reste = fait * sum(L)
        while max(L, default=0) > 850: taille -= 4; f = police(taille); L = [f.getlength(l) for l in lignes]; reste = fait * sum(L)
        for i, (l, n) in enumerate(zip(lignes, L)):
            if reste <= 0: break
            x0, y = 110, 1130 + 132 * i; c = Image.new('L', im.size, 0); ImageDraw.Draw(c).text((x0, y), l, font=f, fill=255, anchor='lm', stroke_width=2, stroke_fill=255)
            if reste < n: c.paste(0, (int(x0 + reste), 0, self.W, self.H)); bout = (x0 + reste, y + 14 * math.sin(reste * .16))
            im.paste(STYLO, (0, 0), c)
            if reste < n: self._stylo(im, *bout)
            reste -= n
        if z != 1 or dx:
            w, h = self.W / z, self.H / z; cx = min(max(vise[0], w / 2), self.W - w / 2); cy = min(max(vise[1], h / 2), self.H - h / 2); im = im.crop((round(cx - w / 2), round(cy - h / 2), round(cx + w / 2), round(cy + h / 2))).resize((self.W, self.H), Image.LANCZOS)
        return im

    def _stylo(self, im, x, y):
        d = ImageDraw.Draw(im); q = lambda a, b: (x + a, y + b)
        d.polygon([q(0, 0), q(14, -44), q(150, -330), q(204, -304), q(62, -22)], fill='#e8203a', outline=ENCRE, width=8); d.polygon([q(0, 0), q(14, -44), q(62, -22)], fill='#ffe2a0', outline=ENCRE, width=7)
