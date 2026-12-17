"""Visages des persos Ifstorm pour Blender (yeux / bouche dessinés, style TOI).

Chaque calque est une image RGBA carrée qui représente la face AVANT de la tête vue de face
(x de -1 à 1 = gauche à droite, y de -1 à 1 = bas en haut, en rayons de tête).
Le constructeur Blender les plaque sur une calotte avant de la sphère (projection orthogonale).
"""
from PIL import Image, ImageDraw
import math, os

S = 1024
INK = (43, 29, 110, 255)
BLUSH = (255, 150, 170, 150)
W = 255


def _px(x, y):
    return ((x + 1) / 2 * S, (1 - (y + 1) / 2) * S)


def _ell(d, cx, cy, rx, ry, fill=None, outline=None, width=0):
    (x0, y0), (x1, y1) = _px(cx - rx, cy + ry), _px(cx + rx, cy - ry)
    d.ellipse([x0, y0, x1, y1], fill=fill, outline=outline, width=width)


def _arc(d, cx, cy, rx, ry, a0, a1, width):
    pts = [_px(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))
           for a in [a0 + (a1 - a0) * i / 40 for i in range(41)]]
    d.line(pts, fill=INK, width=width, joint='curve')
    for p in (pts[0], pts[-1]):
        r = width / 2
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=INK)


def _line(d, pts, width):
    q = [_px(*p) for p in pts]
    d.line(q, fill=INK, width=width, joint='curve')
    for p in (q[0], q[-1]):
        r = width / 2
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=INK)


EX, EY = 0.34, 0.08      # position des yeux
LW = int(S * 0.028)       # épaisseur du trait


def _eye(d, im, cx, cy, lid=0.45, look=(0, 0), wide=False):
    """Oeil TOI : ovale plein encre, paupière plate qui coupe le haut, reflet blanc."""
    rx, ry = 0.115, 0.16
    if wide:
        rx, ry = 0.13, 0.18
    _ell(d, cx + look[0] * 0.04, cy + look[1] * 0.04, rx, ry, fill=INK)
    _ell(d, cx + look[0] * 0.04 - 0.035, cy + look[1] * 0.04 + 0.06, 0.035, 0.045, fill=(255, 255, 255, 255))
    if lid > 0:
        top = cy + ry + 0.02
        cut = cy + ry - 2 * ry * lid
        (x0, y0), (x1, y1) = _px(cx - rx - 0.03, top), _px(cx + rx + 0.03, cut)
        d.rectangle([x0, y0, x1, y1], fill=(255, 255, 255, 0))
        # on efface vraiment (alpha 0) puis trait de paupière
        _line(d, [(cx - rx - 0.04, cut + 0.01), (cx + rx + 0.04, cut - 0.005)], LW)


def _clear(im, box):
    px = im.load()


def eyes(kind, blush=False, wrinkles=False):
    im = Image.new('RGBA', (S, S), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    L, R = -EX, EX
    if kind in ('neutral', 'smug', 'annoyed', 'focus', 'talk'):
        lid = {'neutral': 0.38, 'talk': 0.38, 'smug': 0.55, 'annoyed': 0.5, 'focus': 0.5}[kind]
        look = (0, -1) if kind == 'focus' else (0, 0)
        for cx in (L, R):
            _eye(d, im, cx, EY, lid=lid, look=look)
        if kind == 'smug':
            _arc(d, L, EY + 0.33, 0.13, 0.05, 20, 160, LW)
            _line(d, [(R - 0.13, EY + 0.33), (R + 0.13, EY + 0.36)], LW)
        elif kind == 'annoyed':
            _line(d, [(L - 0.15, EY + 0.37), (L + 0.12, EY + 0.27)], int(LW * 1.3))
            _line(d, [(R + 0.15, EY + 0.37), (R - 0.12, EY + 0.27)], int(LW * 1.3))
        else:
            _arc(d, L, EY + 0.3, 0.13, 0.05, 20, 160, LW)
            _arc(d, R, EY + 0.3, 0.13, 0.05, 20, 160, LW)
    elif kind == 'wide':
        for cx in (L, R):
            _eye(d, im, cx, EY, lid=0, wide=True)
            _arc(d, cx, EY + 0.38, 0.13, 0.06, 20, 160, LW)
    elif kind == 'happy':        # yeux fermés en ^ ^
        for cx in (L, R):
            _arc(d, cx, EY - 0.02, 0.12, 0.11, 15, 165, int(LW * 1.2))
    elif kind == 'sing':         # yeux fermés détendus (u u) + sourcils levés
        for cx in (L, R):
            _arc(d, cx, EY + 0.06, 0.12, 0.09, 195, 345, int(LW * 1.2))
            _arc(d, cx, EY + 0.33, 0.12, 0.05, 20, 160, LW)
    elif kind == 'wince':        # grimace : yeux serrés > <
        _line(d, [(L - 0.12, EY + 0.1), (L + 0.1, EY), (L - 0.12, EY - 0.1)], int(LW * 1.2))
        _line(d, [(R + 0.12, EY + 0.1), (R - 0.1, EY), (R + 0.12, EY - 0.1)], int(LW * 1.2))
    if blush:
        for cx in (L - 0.05, R + 0.05):
            _ell(d, cx, EY - 0.27, 0.12, 0.07, fill=BLUSH)
    if wrinkles:
        for cx, s in ((L, -1), (R, 1)):
            _arc(d, cx + s * 0.2, EY - 0.05, 0.05, 0.08, 200 if s < 0 else -20, 340 if s < 0 else 160, int(LW * 0.6))
    return im


MY = -0.38


def mouth(kind):
    im = Image.new('RGBA', (S, S), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    if kind == 'smile':
        _arc(d, 0, MY + 0.08, 0.17, 0.1, 200, 340, LW)
    elif kind == 'smirk':
        _line(d, [(-0.14, MY), (0.06, MY - 0.02), (0.17, MY + 0.06)], LW)
    elif kind == 'flat':
        _line(d, [(-0.12, MY), (0.12, MY)], LW)
    elif kind == 'frown':
        _arc(d, 0, MY - 0.1, 0.15, 0.08, 20, 160, LW)
    elif kind in ('open', 'grin'):
        pts = [_px(0.17 * math.cos(math.radians(a)), MY + 0.02 + 0.15 * math.sin(math.radians(a))) for a in range(180, 361, 6)]
        d.polygon(pts, fill=INK)
        tongue = [_px(0.09 * math.cos(math.radians(a)), MY - 0.1 + 0.04 * math.sin(math.radians(a))) for a in range(0, 361, 10)]
        d.polygon(tongue, fill=(230, 90, 110, 255))
        if kind == 'grin':
            d.rectangle([*_px(-0.15, MY + 0.02), *_px(0.15, MY - 0.03)], fill=(255, 255, 255, 255))
    elif kind == 'o':
        _ell(d, 0, MY - 0.02, 0.08, 0.11, fill=INK)
        _ell(d, 0, MY - 0.07, 0.045, 0.04, fill=(230, 90, 110, 255))
    elif kind == 'oo':          # chant fort, bouche grande ouverte
        _ell(d, 0, MY - 0.03, 0.13, 0.15, fill=INK)
        _ell(d, 0, MY - 0.1, 0.08, 0.05, fill=(230, 90, 110, 255))
    elif kind == 'talk':
        _ell(d, 0, MY - 0.01, 0.12, 0.07, fill=INK)
        _ell(d, 0, MY - 0.04, 0.06, 0.025, fill=(230, 90, 110, 255))
    return im


EYES = ['neutral', 'smug', 'annoyed', 'focus', 'wide', 'happy', 'sing', 'wince']
MOUTHS = ['smile', 'smirk', 'flat', 'frown', 'open', 'grin', 'o', 'oo', 'talk']


def build(out):
    os.makedirs(out, exist_ok=True)
    for k in EYES:
        for b in (False, True):
            for w in (False, True):
                eyes(k, b, w).save(f'{out}/eyes_{k}{"_b" if b else ""}{"_w" if w else ""}.png')
    for k in MOUTHS:
        mouth(k).save(f'{out}/mouth_{k}.png')


if __name__ == '__main__':
    import sys
    build(sys.argv[1] if len(sys.argv) > 1 else '/tmp/visages')
