"""Visages des persos Ifstorm pour Blender (yeux / bouche / sourcils dessinés, style TOI).

Chaque calque est une image RGBA carrée qui représente la face AVANT de la tête vue de face
(x de -1 à 1 = gauche à droite, y de -1 à 1 = bas en haut, en rayons de tête).
Le constructeur Blender les plaque sur une calotte avant de la sphère (projection orthogonale).

Style TOI (relevé sur leurs gros plans) :
- sourcils ÉPAIS, longs, en fuseau (plus larges au milieu), bien au-dessus des yeux ;
- yeux larges : grosse paupière supérieure en trait épais qui dépasse au coin extérieur,
  iris rond sombre dessous (avec un dégradé violet et un reflet), paupière basse fine ;
- filles : 2 petits cils au coin extérieur ;
- bouche petite, trait épais ; joues : rond rose ou anneau rose (« gêné »).
Tout est dessiné en 2× puis réduit (traits lisses).
"""
from PIL import Image, ImageDraw
import math, os

OUT_S = 1024
SS = 2                    # sur-échantillonnage
S = OUT_S * SS
INK = (43, 29, 110, 255)
IRIS2 = (120, 70, 170, 255)
BLUSH = (255, 150, 175, 135)
RING = (255, 120, 150, 255)
TONGUE = (230, 90, 110, 255)
CLEAR = (255, 255, 255, 0)
WHITE = (255, 255, 255, 255)


def _px(x, y):
    return ((x + 1) / 2 * S, (1 - (y + 1) / 2) * S)


def _ell(d, cx, cy, rx, ry, fill=None, outline=None, width=0):
    (x0, y0), (x1, y1) = _px(cx - rx, cy + ry), _px(cx + rx, cy - ry)
    d.ellipse([x0, y0, x1, y1], fill=fill, outline=outline, width=int(width))


def _dot(d, p, r, col=INK):
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)


def _stroke(d, pts, w0, w1=None, wmid=None, col=INK, n=48):
    """Trait à épaisseur variable (fuseau) le long d'une polyligne (en unités de tête)."""
    if w1 is None:
        w1 = w0
    # rééchantillonne la polyligne
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    L = [math.dist(a, b) for a, b in segs]
    tot = sum(L) or 1e-6
    out = []
    for k in range(n + 1):
        s = tot * k / n
        for (a, b), l in zip(segs, L):
            if s <= l or (a, b) == segs[-1]:
                u = min(1, s / l) if l else 0
                out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
                break
            s -= l
    for k, p in enumerate(out):
        u = k / n
        if wmid is not None:
            w = (w0 + (wmid - w0) * (u / 0.5)) if u < 0.5 else (wmid + (w1 - wmid) * ((u - 0.5) / 0.5))
        else:
            w = w0 + (w1 - w0) * u
        _dot(d, _px(*p), w * S / 2, col)


def _arcpts(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


EX, EY = 0.36, 0.04       # position des yeux (côté, hauteur)
W = 0.034                 # épaisseur de trait standard (en rayons de tête)


def _brow(d, cx, side, y, tilt=0.0, arch=0.04, length=0.36, thick=0.068):
    """Sourcil TOI : fuseau épais, légèrement arqué. side=-1 gauche, +1 droite ; tilt>0 = coin intérieur relevé."""
    xi, xo = cx - side * length * 0.45, cx + side * length * 0.55
    yi, yo = y + tilt * 0.5, y - tilt * 0.5
    mx, my = (xi + xo) / 2, (yi + yo) / 2 + arch
    pts = [(xi + (mx - xi) * u - 0 * u, yi + (my - yi) * (2 * u - u * u)) for u in [i / 12 for i in range(13)]]
    pts += [(mx + (xo - mx) * u, my + (yo - 0.015 - my) * u * u) for u in [i / 12 for i in range(1, 13)]]
    _stroke(d, pts, thick * 0.85, thick * 0.6, thick)


def _eye(d, im, cx, side, lid=0.35, look=(0, 0), wide=1.0, lashes=False, lid_tilt=0.0):
    """Oeil TOI. lid = part de l'iris cachée par la paupière (0 = grand ouvert)."""
    wide *= 1.28
    rx, ry = 0.105 * wide, 0.13 * wide
    ix, iy = cx + look[0] * 0.04, EY + look[1] * 0.035 - 0.01
    # iris : disque encre + dégradé violet vers le bas + reflets
    _ell(d, ix, iy, rx, ry, fill=INK)
    _ell(d, ix + 0.01, iy - 0.045 * wide, rx * 0.62, ry * 0.5, fill=IRIS2)
    _ell(d, ix + 0.01, iy - 0.02 * wide, rx * 0.55, ry * 0.45, fill=INK)
    _ell(d, ix - 0.035 * wide, iy + 0.05 * wide, 0.032 * wide, 0.038 * wide, fill=WHITE)
    _ell(d, ix + 0.04 * wide, iy - 0.06 * wide, 0.014 * wide, 0.014 * wide, fill=WHITE)
    # reflet bas en croissant (lumière qui remonte dans l'iris, comme TOI)
    _stroke(d, _arcpts(ix, iy - 0.005, rx * 0.62, ry * 0.6, 215, 325, 12), W * 0.35, W * 0.35, col=(190, 160, 255, 255))
    # paupière : efface le haut de l'iris, puis trait épais qui dépasse au coin extérieur
    cut = iy + ry - 2 * ry * lid
    ext = 0.06
    xa, xb = cx - side * (rx + 0.03), cx + side * (rx + ext)
    ya, yb = cut + 0.012 + lid_tilt * 0.5, cut - 0.015 - lid_tilt * 0.5
    if lid > 0:
        poly = [_px(xa, ya), _px(xb, yb), _px(xb, iy + ry + 0.1), _px(xa, iy + ry + 0.1)]
        d.polygon(poly, fill=CLEAR)
    else:
        ya, yb = iy + ry + 0.005, iy + ry * 0.55
    mid = ((xa + xb) / 2, max(ya, yb) + 0.02)
    _stroke(d, [(xa, ya), mid, (xb, yb)], W * 0.9, W * 0.7, W * 1.35)
    if lashes:
        for k in range(2):
            bx, by = xb - side * 0.02 * k, yb + 0.005 * k
            _stroke(d, [(bx, by), (bx + side * 0.05, by + 0.035 + 0.01 * k)], W * 0.55, W * 0.25)
    # paupière basse : petit trait fin sous l'oeil
    _stroke(d, _arcpts(ix, iy + 0.01, rx * 0.8, ry * 1.05, 235 if side < 0 else 255, 285 if side < 0 else 305, 10), W * 0.25, W * 0.25)


def _closed(d, cx, side, up=True, y=None):
    """Oeil fermé : arc épais (u si up=False, ^ si up=True)."""
    y = EY if y is None else y
    if up:
        pts = _arcpts(cx, y - 0.05, 0.12, 0.1, 20, 160)
    else:
        pts = _arcpts(cx, y + 0.07, 0.12, 0.09, 200, 340)
    _stroke(d, pts, W * 0.8, W * 0.8, W * 1.4)
    return pts


def _new():
    im = Image.new('RGBA', (S, S), CLEAR)
    return im, ImageDraw.Draw(im)


def _fin(im):
    return im.resize((OUT_S, OUT_S), Image.LANCZOS)


BY = 0.33                 # hauteur des sourcils


def eyes(kind, blush=False, wrinkles=False, girl=False, ring=False):
    im, d = _new()
    L, R = -EX, EX
    lash = girl
    if kind in ('neutral', 'smug', 'annoyed', 'focus', 'talk'):
        lid = {'neutral': 0.3, 'talk': 0.3, 'smug': 0.55, 'annoyed': 0.5, 'focus': 0.48}[kind]
        look = {'focus': (0.2, -1), 'smug': (0.5, 0)}.get(kind, (0, 0))
        tilt = {'annoyed': 0.06}.get(kind, 0.0)
        for cx, sd in ((L, -1), (R, 1)):
            _eye(d, im, cx, sd, lid=lid, look=look, lashes=lash, lid_tilt=-tilt * sd * 0)
        if kind == 'smug':        # un sourcil levé, l'autre bas et plat
            _brow(d, L, -1, BY + 0.06, tilt=0.0, arch=0.05)
            _brow(d, R, 1, BY - 0.02, tilt=0.02, arch=0.0)
        elif kind == 'annoyed':   # sourcils froncés vers le centre
            _brow(d, L, -1, BY - 0.04, tilt=-0.09, arch=0.0)
            _brow(d, R, 1, BY - 0.04, tilt=-0.09, arch=0.0)
        elif kind == 'focus':
            _brow(d, L, -1, BY - 0.03, tilt=-0.04, arch=0.01)
            _brow(d, R, 1, BY - 0.03, tilt=-0.04, arch=0.01)
        else:
            _brow(d, L, -1, BY, arch=0.035)
            _brow(d, R, 1, BY, arch=0.035)
    elif kind == 'talkup':        # parle en levant les sourcils (alterne avec neutral pendant une réplique)
        for cx, sd in ((L, -1), (R, 1)):
            _eye(d, im, cx, sd, lid=0.22, lashes=lash)
            _brow(d, cx, sd, BY + 0.07, tilt=0.03, arch=0.05)
    elif kind == 'shock':         # choc TOI : yeux blancs ronds, toutes petites pupilles, sourcils tout en haut
        for cx, sd in ((L, -1), (R, 1)):
            _ell(d, cx, EY + 0.01, 0.15, 0.18, fill=WHITE, outline=INK, width=W * 0.9 * S / 2)
            _ell(d, cx + sd * 0.01, EY - 0.01, 0.035, 0.04, fill=INK)
            _brow(d, cx, sd, BY + 0.16, tilt=0.06, arch=0.07)
    elif kind == 'angry':         # colère : sourcils en V très bas, paupière droite en biais vers le nez
        for cx, sd in ((L, -1), (R, 1)):
            rx, ry = 0.105 * 1.28, 0.13 * 1.28
            iy = EY - 0.01
            _ell(d, cx, iy, rx, ry, fill=INK)
            _ell(d, cx + 0.01, iy - 0.06, rx * 0.62, ry * 0.5, fill=IRIS2)
            _ell(d, cx + 0.01, iy - 0.03, rx * 0.55, ry * 0.45, fill=INK)
            _ell(d, cx - 0.04, iy + 0.0, 0.035, 0.04, fill=WHITE)
            xn, xo = cx - sd * (rx + 0.04), cx + sd * (rx + 0.06)
            yn, yo = iy - 0.01, iy + ry * 0.7
            d.polygon([_px(xn, yn), _px(xo, yo), _px(xo, iy + ry + 0.2), _px(xn, iy + ry + 0.2)], fill=CLEAR)
            _stroke(d, [(xn, yn), (xo, yo)], W * 1.3, W * 0.9)
            _brow(d, cx, sd, BY - 0.06, tilt=-0.14, arch=-0.01, thick=0.08)
    elif kind == 'worried':       # inquiet / gêné : sourcils relevés au centre, regard de côté
        for cx, sd in ((L, -1), (R, 1)):
            _eye(d, im, cx, sd, lid=0.25, look=(-0.7, -0.3), lashes=lash)
            _brow(d, cx, sd, BY + 0.05, tilt=0.13, arch=0.0)
    elif kind == 'proud':         # fier / charmeur TOI : paupières très lourdes, iris rose pailleté
        for cx, sd in ((L, -1), (R, 1)):
            _eye(d, im, cx, sd, lid=0.6, look=(0.3, 0), lashes=lash)
            for k in range(3):
                _ell(d, cx - 0.04 + 0.04 * k, EY - 0.07 + 0.012 * (k % 2), 0.012, 0.016, fill=(255, 140, 200, 255))
            _brow(d, cx, sd, BY + (0.05 if sd < 0 else 0.0), tilt=0.0, arch=0.05)
    elif kind == 'wide':          # surpris / choqué : grands yeux, sourcils très hauts
        for cx, sd in ((L, -1), (R, 1)):
            _eye(d, im, cx, sd, lid=0, wide=1.18, lashes=lash)
            _brow(d, cx, sd, BY + 0.12, tilt=0.04, arch=0.06)
    elif kind == 'happy':         # yeux fermés en ^ ^
        for cx, sd in ((L, -1), (R, 1)):
            _closed(d, cx, sd, up=True)
            _brow(d, cx, sd, BY + 0.04, arch=0.05)
    elif kind == 'sing':          # yeux fermés détendus (u u), sourcils levés au centre
        for cx, sd in ((L, -1), (R, 1)):
            _closed(d, cx, sd, up=False)
            if lash:
                _stroke(d, [(cx + sd * 0.12, EY + 0.0), (cx + sd * 0.17, EY + 0.03)], W * 0.5, W * 0.25)
            _brow(d, cx, sd, BY + 0.03, tilt=0.06, arch=0.03)
    elif kind == 'half':          # paupière à moitié fermée (1re image d'un clignement)
        for cx, sd in ((L, -1), (R, 1)):
            _eye(d, im, cx, sd, lid=0.72, lashes=lash)
            _brow(d, cx, sd, BY - 0.01, arch=0.035)
    elif kind == 'blink':         # clignement : paupière fermée (trait légèrement courbé vers le bas), sourcils normaux
        for cx, sd in ((L, -1), (R, 1)):
            _stroke(d, _arcpts(cx, EY + 0.02, 0.12, 0.035, 200, 340), W * 0.9, W * 0.9, W * 1.2)
            if lash:
                _stroke(d, [(cx + sd * 0.12, EY + 0.01), (cx + sd * 0.17, EY + 0.04)], W * 0.5, W * 0.25)
            _brow(d, cx, sd, BY, arch=0.035)
    elif kind == 'wince':         # grimace : yeux serrés > <, sourcils froncés
        _stroke(d, [(L - 0.12, EY + 0.1), (L + 0.1, EY), (L - 0.12, EY - 0.1)], W * 1.1, W * 1.1, W * 1.3)
        _stroke(d, [(R + 0.12, EY + 0.1), (R - 0.1, EY), (R + 0.12, EY - 0.1)], W * 1.1, W * 1.1, W * 1.3)
        _brow(d, L, -1, BY - 0.02, tilt=0.08, arch=-0.01)
        _brow(d, R, 1, BY - 0.02, tilt=0.08, arch=-0.01)
    if blush or ring:
        for cx in (L - 0.05, R + 0.05):
            if ring:
                _ell(d, cx, EY - 0.3, 0.13, 0.11, outline=RING, width=0.022 * S / 2)
            else:
                _ell(d, cx, EY - 0.27, 0.12, 0.07, fill=BLUSH)
    if wrinkles:                  # vieil homme : pattes d'oie + rides sous les yeux
        for cx, s in ((L, -1), (R, 1)):
            _stroke(d, _arcpts(cx + s * 0.2, EY - 0.04, 0.05, 0.08, 200 if s < 0 else -20, 340 if s < 0 else 160, 10), W * 0.45, W * 0.45)
            _stroke(d, _arcpts(cx, EY - 0.1, 0.09, 0.05, 210, 330, 10), W * 0.35, W * 0.35)
    return _fin(im)


MY = -0.4


def mouth(kind):
    im, d = _new()
    if kind == 'smile':           # sourire en coin TOI (un côté plus haut)
        _stroke(d, _arcpts(0.01, MY + 0.09, 0.15, 0.09, 205, 340), W * 0.8, W * 0.9, W * 1.25)
    elif kind == 'smirk':
        _stroke(d, [(-0.13 + 0.26 * u, MY + 0.005 - 0.035 * math.sin(math.pi * u * 0.8) + 0.07 * u ** 3) for u in [i / 16 for i in range(17)]], W * 0.8, W * 0.9, W * 1.25)
    elif kind == 'flat':
        _stroke(d, [(-0.1, MY), (0.1, MY - 0.005)], W * 0.8, W * 0.8, W * 1.1)
    elif kind == 'frown':
        _stroke(d, _arcpts(0, MY - 0.1, 0.13, 0.07, 25, 155), W * 0.8, W * 0.8, W * 1.2)
    elif kind in ('open', 'grin'):
        pts = [_px(0.16 * math.cos(math.radians(a)), MY + 0.03 + 0.15 * math.sin(math.radians(a))) for a in range(180, 361, 6)]
        d.polygon(pts, fill=INK)
        tongue = [_px(0.085 * math.cos(math.radians(a)), MY - 0.09 + 0.04 * math.sin(math.radians(a))) for a in range(0, 361, 10)]
        d.polygon(tongue, fill=TONGUE)
        if kind == 'grin':
            d.rectangle([*_px(-0.14, MY + 0.03), *_px(0.14, MY - 0.02)], fill=WHITE)
    elif kind == 'o':
        _ell(d, 0, MY - 0.02, 0.07, 0.095, fill=INK)
        _ell(d, 0, MY - 0.065, 0.04, 0.035, fill=TONGUE)
    elif kind == 'oo':            # chant fort, bouche grande ouverte
        _ell(d, 0, MY - 0.03, 0.115, 0.14, fill=INK)
        _ell(d, 0, MY - 0.1, 0.07, 0.045, fill=TONGUE)
    elif kind == 'talk':
        _ell(d, 0, MY - 0.01, 0.11, 0.065, fill=INK)
        _ell(d, 0, MY - 0.04, 0.055, 0.022, fill=TONGUE)
    return _fin(im)


def fx(kind):
    """Effets dessinés posés sur la tête : goutte de sueur, veine de colère, traits de choc, éclats."""
    im, d = _new()
    if kind == 'sweat':
        for (x, y, r) in ((0.62, 0.42, 0.09), (0.74, 0.18, 0.06)):
            pts = [_px(x, y + r * 1.9)] + [_px(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for a in range(0, -181, -10)]
            d.polygon(pts, fill=(150, 210, 255, 255))
            _stroke(d, [(x, y + r * 1.9)] + [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for a in range(0, -361, -20)][:10], W * 0.45, W * 0.45)
            _ell(d, x - r * 0.35, y + r * 0.1, r * 0.25, r * 0.3, fill=WHITE)
    elif kind == 'vein':          # veine « # » rouge en haut du front
        x, y = 0.6, 0.36      # tempe (reste visible sous une casquette)
        for a in (45, 135, 225, 315):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            _stroke(d, [(x + 0.03 * ca, y + 0.03 * sa), (x + 0.1 * ca + 0.04 * sa, y + 0.1 * sa - 0.04 * ca)], W * 0.9, W * 0.5, col=(225, 40, 60, 255))
    elif kind == 'lines':         # traits de choc au-dessus de la tête
        for k in range(-2, 3):
            a = math.radians(90 + k * 22)
            _stroke(d, [(0.78 * math.cos(a), 0.62 + 0.18 * math.sin(a)), (0.95 * math.cos(a), 0.78 + 0.2 * math.sin(a))], W * 0.9, W * 0.5)
    elif kind == 'sparkle':       # éclats de fierté au coin du visage
        for (x, y, r) in ((-0.72, 0.45, 0.07), (0.75, 0.5, 0.05)):
            pts = []
            for k in range(8):
                rr = r if k % 2 == 0 else r * 0.35
                a = math.radians(90 + 45 * k)
                pts.append(_px(x + rr * math.cos(a), y + rr * math.sin(a)))
            d.polygon(pts, fill=(255, 215, 80, 255))
    return _fin(im)


FX = ['none', 'sweat', 'vein', 'lines', 'sparkle']
EYES = ['neutral', 'smug', 'annoyed', 'focus', 'wide', 'happy', 'sing', 'wince', 'talkup', 'shock', 'angry', 'worried', 'proud', 'blink', 'half']
MOUTHS = ['smile', 'smirk', 'flat', 'frown', 'open', 'grin', 'o', 'oo', 'talk']
# variantes : _b joues roses, _r anneau rose (gêné), _w rides, _g fille (cils)
VARIANTS = ['', '_b', '_r', '_w', '_g', '_bg', '_rg', '_bw']


def eyes_file(out, k, blush=False, wrinkles=False, girl=False, ring=False):
    base = '_r' if ring else ('_b' if blush else '')
    v = base + ('_w' if wrinkles and not girl else '') + ('_g' if girl else '')
    if v not in VARIANTS:
        v = base
    return f'{out}/eyes_{k}{v}.png'


def build(out):
    os.makedirs(out, exist_ok=True)
    for k in EYES:
        for v in VARIANTS:
            p = f'{out}/eyes_{k}{v}.png'
            if not os.path.exists(p):
                eyes(k, blush='_b' in v, wrinkles='w' in v, girl='g' in v, ring='_r' in v).save(p)
    for k in FX:
        p = f'{out}/fx_{k}.png'
        if not os.path.exists(p):
            fx(k).save(p)
    for k in MOUTHS:
        p = f'{out}/mouth_{k}.png'
        if not os.path.exists(p):
            mouth(k).save(p)


if __name__ == '__main__':
    import sys
    build(sys.argv[1] if len(sys.argv) > 1 else '/tmp/visages')
