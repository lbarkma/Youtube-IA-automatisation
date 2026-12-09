"""Bibliothèque d'objets dessinés au trait (cairo), chacun avec ses variantes « intrus ».

Chaque objet : base(rng) -> dict de paramètres, draw(ctx, s, p) dessine centré en (0, 0)
dans un carré de côté s, et MUTATIONS = [(nom, difficulté 1-3, fonction(p, rng) -> p)].
Difficulté 1 = différence évidente, 3 = petit détail.
"""

from __future__ import annotations

import math
import random

INK = (0.13, 0.12, 0.18)


def hsv(h, s, v):
    i = int(h * 6) % 6
    f = h * 6 - int(h * 6)
    p, q, t = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    return [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i]


def shade(rgb, k):
    return tuple(max(0.0, min(1.0, c * k)) for c in rgb)


def fill_stroke(ctx, rgb, s, lw=0.045):
    ctx.set_source_rgb(*rgb)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(s * lw)
    ctx.stroke()


def circle(ctx, x, y, r):
    ctx.new_sub_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)


def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def hue_shift(rgb, d):
    import colorsys
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    return colorsys.hsv_to_rgb((h + d) % 1, s, v)


def _set(p, **kw):
    q = dict(p)
    q.update(kw)
    return q


# ------------------------------------------------------------------ pomme
def apple_base(rng):
    return {"col": rng.choice([(0.92, 0.2, 0.22), (0.45, 0.8, 0.25), (0.98, 0.75, 0.15)]),
            "leaf": rng.choice([-1, 1]), "stem": True, "shine": True, "bite": False}


def apple_draw(ctx, s, p):
    r = s * 0.34
    import cairo
    if p["bite"]:  # on découpe une croquée dans la pomme
        ctx.save()
        ctx.rectangle(-s, -s, 2 * s, 2 * s)
        circle(ctx, r * 1.2, 0, r * 0.4)
        ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        ctx.clip()
        ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.move_to(0, -r * 0.55)
    ctx.curve_to(r * 0.6, -r * 1.15, r * 1.35, -r * 0.6, r * 1.1, r * 0.35)
    ctx.curve_to(r * 0.9, r * 1.1, r * 0.3, r * 1.15, 0, r * 0.95)
    ctx.curve_to(-r * 0.3, r * 1.15, -r * 0.9, r * 1.1, -r * 1.1, r * 0.35)
    ctx.curve_to(-r * 1.35, -r * 0.6, -r * 0.6, -r * 1.15, 0, -r * 0.55)
    ctx.close_path()
    fill_stroke(ctx, p["col"], s)
    if p["bite"]:
        ctx.restore()
        ctx.new_path()
        ctx.arc(r * 1.2, 0, r * 0.4, math.pi * 0.62, math.pi * 1.38)
        ctx.set_source_rgb(*INK); ctx.set_line_width(s * 0.045); ctx.stroke()
    if p["shine"]:
        circle(ctx, -r * 0.55, -r * 0.2, r * 0.16)
        ctx.set_source_rgba(1, 1, 1, 0.85)
        ctx.fill()
    if p["stem"]:
        ctx.move_to(0, -r * 0.5)
        ctx.curve_to(0, -r * 0.8, r * 0.1, -r * 1.0, r * 0.15, -r * 1.15)
        ctx.set_source_rgb(0.4, 0.25, 0.12)
        ctx.set_line_width(s * 0.05)
        ctx.stroke()
    if p["leaf"]:
        d = p["leaf"]
        ctx.move_to(d * r * 0.08, -r * 0.85)
        ctx.curve_to(d * r * 0.4, -r * 1.3, d * r * 0.9, -r * 1.2, d * r * 0.95, -r * 1.05)
        ctx.curve_to(d * r * 0.7, -r * 0.8, d * r * 0.3, -r * 0.75, d * r * 0.08, -r * 0.85)
        fill_stroke(ctx, (0.3, 0.75, 0.3), s, 0.035)


apple_mut = [
    ("croquée", 1, lambda p, r: _set(p, bite=True)),
    ("feuille inversée", 2, lambda p, r: _set(p, leaf=-p["leaf"])),
    ("sans tige", 3, lambda p, r: _set(p, stem=False)),
    ("sans reflet", 3, lambda p, r: _set(p, shine=False)),
]


# ------------------------------------------------------------------ horloge
def clock_base(rng):
    return {"col": rng.choice([(0.95, 0.35, 0.35), (0.3, 0.6, 0.95), (0.55, 0.4, 0.9)]),
            "h": rng.randrange(12), "m": rng.choice([0, 15, 30, 45]), "ticks": 12, "bells": True}


def clock_draw(ctx, s, p):
    r = s * 0.36
    if p["bells"]:
        for d in (-1, 1):
            circle(ctx, d * r * 0.7, -r * 0.85, r * 0.3)
            fill_stroke(ctx, p["col"], s)
    circle(ctx, 0, 0, r)
    fill_stroke(ctx, p["col"], s)
    circle(ctx, 0, 0, r * 0.8)
    fill_stroke(ctx, (1, 1, 0.97), s, 0.03)
    ctx.set_source_rgb(*INK)
    for k in range(p["ticks"]):
        a = k / 12 * 2 * math.pi
        ctx.move_to(math.sin(a) * r * 0.62, -math.cos(a) * r * 0.62)
        ctx.line_to(math.sin(a) * r * 0.72, -math.cos(a) * r * 0.72)
    ctx.set_line_width(s * 0.03)
    ctx.stroke()
    ah = (p["h"] % 12 + p["m"] / 60) / 12 * 2 * math.pi
    am = p["m"] / 60 * 2 * math.pi
    ctx.set_line_cap(1)
    ctx.move_to(0, 0); ctx.line_to(math.sin(ah) * r * 0.38, -math.cos(ah) * r * 0.38)
    ctx.set_line_width(s * 0.055); ctx.stroke()
    ctx.move_to(0, 0); ctx.line_to(math.sin(am) * r * 0.58, -math.cos(am) * r * 0.58)
    ctx.set_line_width(s * 0.035); ctx.stroke()
    ctx.set_line_cap(0)
    circle(ctx, 0, 0, r * 0.07); ctx.fill()


clock_mut = [
    ("autre heure", 1, lambda p, r: _set(p, h=(p["h"] + 6) % 12)),
    ("aiguille minutes", 2, lambda p, r: _set(p, m=(p["m"] + 15) % 60)),
    ("aiguille heures", 3, lambda p, r: _set(p, h=(p["h"] + 1) % 12)),
    ("sans cloches", 2, lambda p, r: _set(p, bells=False)),
]


# ------------------------------------------------------------------ smiley
def smile_base(rng):
    return {"col": rng.choice([(1, 0.82, 0.2), (0.4, 0.85, 0.95), (1, 0.6, 0.75)]),
            "wink": False, "mouth": 1.0, "eye_r": 0.11, "blush": True}


def smile_draw(ctx, s, p):
    r = s * 0.38
    circle(ctx, 0, 0, r)
    fill_stroke(ctx, p["col"], s)
    ctx.set_source_rgb(*INK)
    circle(ctx, -r * 0.35, -r * 0.2, r * p["eye_r"]); ctx.fill()
    if p["wink"]:
        ctx.move_to(r * 0.22, -r * 0.2); ctx.line_to(r * 0.48, -r * 0.2)
        ctx.set_line_width(s * 0.04); ctx.stroke()
    else:
        circle(ctx, r * 0.35, -r * 0.2, r * 0.11); ctx.fill()
    m = p["mouth"]
    ctx.move_to(-r * 0.45, r * 0.25)
    ctx.curve_to(-r * 0.2, r * (0.25 + 0.4 * m), r * 0.2, r * (0.25 + 0.4 * m), r * 0.45, r * 0.25)
    ctx.set_line_width(s * 0.045); ctx.set_line_cap(1); ctx.stroke(); ctx.set_line_cap(0)
    if p["blush"]:
        for d in (-1, 1):
            circle(ctx, d * r * 0.62, r * 0.18, r * 0.12)
            ctx.set_source_rgba(1, 0.4, 0.45, 0.55); ctx.fill()


smile_mut = [
    ("clin d'oeil", 1, lambda p, r: _set(p, wink=True)),
    ("bouche triste", 1, lambda p, r: _set(p, mouth=-0.8)),
    ("bouche plate", 2, lambda p, r: _set(p, mouth=0.0)),
    ("un oeil plus gros", 3, lambda p, r: _set(p, eye_r=0.16)),
    ("sans joues", 3, lambda p, r: _set(p, blush=False)),
]


# ------------------------------------------------------------------ poisson
def fish_base(rng):
    return {"col": rng.choice([(1, 0.55, 0.15), (0.3, 0.7, 1), (0.95, 0.35, 0.6)]),
            "dir": 1, "stripes": 2, "eye": True, "fin": True}


def fish_draw(ctx, s, p):
    r = s * 0.3
    d = p["dir"]
    ctx.save(); ctx.scale(d, 1)
    ctx.move_to(-r * 0.9, 0)
    ctx.line_to(-r * 1.5, -r * 0.6); ctx.line_to(-r * 1.5, r * 0.6); ctx.close_path()
    fill_stroke(ctx, shade(p["col"], 0.8), s)
    ctx.save(); ctx.scale(1.25, 0.8); circle(ctx, r * 0.1, 0, r); ctx.restore()
    fill_stroke(ctx, p["col"], s)
    if p["fin"]:
        ctx.move_to(-r * 0.2, -r * 0.75); ctx.line_to(r * 0.2, -r * 1.25); ctx.line_to(r * 0.5, -r * 0.7)
        fill_stroke(ctx, shade(p["col"], 0.8), s, 0.035)
    ctx.set_source_rgba(1, 1, 1, 0.7)
    for k in range(p["stripes"]):
        x = -r * 0.45 + k * r * 0.38
        ctx.move_to(x, -r * 0.62); ctx.curve_to(x + r * 0.15, -r * 0.2, x + r * 0.15, r * 0.2, x, r * 0.62)
        ctx.set_line_width(s * 0.05); ctx.stroke()
    if p["eye"]:
        circle(ctx, r * 0.75, -r * 0.15, r * 0.17); fill_stroke(ctx, (1, 1, 1), s, 0.025)
        circle(ctx, r * 0.8, -r * 0.15, r * 0.08); ctx.set_source_rgb(*INK); ctx.fill()
    ctx.restore()


fish_mut = [
    ("sens inverse", 1, lambda p, r: _set(p, dir=-p["dir"])),
    ("sans nageoire", 2, lambda p, r: _set(p, fin=False)),
    ("3 rayures", 3, lambda p, r: _set(p, stripes=3)),
    ("sans oeil", 2, lambda p, r: _set(p, eye=False)),
]


# ------------------------------------------------------------------ champignon
def mush_base(rng):
    return {"col": rng.choice([(0.92, 0.22, 0.2), (0.6, 0.35, 0.9), (0.2, 0.6, 0.95)]),
            "dots": 3, "stem_h": 1.0, "hole": False}


def mush_draw(ctx, s, p):
    r = s * 0.38
    h = p["stem_h"]
    rrect(ctx, -r * 0.3, -r * 0.05, r * 0.6, r * 0.8 * h, r * 0.15)
    fill_stroke(ctx, (1, 0.94, 0.82), s)
    ctx.move_to(-r, r * 0.05)
    ctx.curve_to(-r, -r * 1.05, r, -r * 1.05, r, r * 0.05)
    ctx.close_path()
    fill_stroke(ctx, p["col"], s)
    pos = [(-0.5, -0.25, 0.16), (0.05, -0.55, 0.18), (0.55, -0.2, 0.14), (-0.1, -0.12, 0.1), (0.35, -0.55, 0.09)]
    for (x, y, rr) in pos[: p["dots"]]:
        circle(ctx, x * r, y * r, rr * r)
        ctx.set_source_rgb(1, 1, 1); ctx.fill()
    if p["hole"]:
        circle(ctx, 0, r * 0.45 * h, r * 0.09); ctx.set_source_rgb(*INK); ctx.fill()


mush_mut = [
    ("tige longue", 1, lambda p, r: _set(p, stem_h=1.6)),
    ("4 points", 3, lambda p, r: _set(p, dots=4)),
    ("2 points", 2, lambda p, r: _set(p, dots=2)),
    ("trou dans la tige", 3, lambda p, r: _set(p, hole=True)),
]


# ------------------------------------------------------------------ étoile
def star_base(rng):
    return {"col": rng.choice([(1, 0.8, 0.15), (1, 0.45, 0.7), (0.4, 0.9, 0.6)]),
            "points": 5, "rot": 0.0, "face": True}


def star_draw(ctx, s, p):
    r = s * 0.42
    n = p["points"]
    for k in range(2 * n):
        a = k * math.pi / n + p["rot"] - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.45
        (ctx.move_to if k == 0 else ctx.line_to)(math.cos(a) * rr, math.sin(a) * rr)
    ctx.close_path()
    ctx.set_line_join(1)
    fill_stroke(ctx, p["col"], s)
    if p["face"]:
        ctx.set_source_rgb(*INK)
        circle(ctx, -r * 0.15, 0, r * 0.06); circle(ctx, r * 0.15, 0, r * 0.06); ctx.fill()


star_mut = [
    ("6 branches", 2, lambda p, r: _set(p, points=6)),
    ("4 branches", 1, lambda p, r: _set(p, points=4)),
    ("tournée", 3, lambda p, r: _set(p, rot=math.pi / 5 * 0.5)),
    ("sans visage", 2, lambda p, r: _set(p, face=False)),
]


# ------------------------------------------------------------------ maison
def house_base(rng):
    return {"col": rng.choice([(0.95, 0.85, 0.6), (0.7, 0.85, 1), (1, 0.75, 0.7)]),
            "roof": rng.choice([(0.85, 0.25, 0.25), (0.3, 0.35, 0.6)]),
            "door": 1, "chimney": True, "windows": 1}


def house_draw(ctx, s, p):
    r = s * 0.38
    if p["chimney"]:
        ctx.rectangle(r * 0.45, -r * 0.95, r * 0.22, r * 0.5); fill_stroke(ctx, (0.6, 0.35, 0.3), s)
    ctx.rectangle(-r * 0.75, -r * 0.2, r * 1.5, r * 1.05); fill_stroke(ctx, p["col"], s)
    ctx.move_to(-r * 0.95, -r * 0.15); ctx.line_to(0, -r * 0.95); ctx.line_to(r * 0.95, -r * 0.15); ctx.close_path()
    ctx.set_line_join(1); fill_stroke(ctx, p["roof"], s)
    d = p["door"]
    ctx.rectangle(d * r * 0.35 - r * 0.17, r * 0.3, r * 0.34, r * 0.55); fill_stroke(ctx, (0.55, 0.33, 0.2), s, 0.035)
    wx = -d * r * 0.35
    for k in range(p["windows"]):
        ctx.rectangle(wx - r * 0.17, r * 0.05 + k * r * 0.4, r * 0.34, r * 0.28)
        fill_stroke(ctx, (0.75, 0.92, 1), s, 0.03)


house_mut = [
    ("porte à gauche", 1, lambda p, r: _set(p, door=-p["door"])),
    ("sans cheminée", 2, lambda p, r: _set(p, chimney=False)),
    ("2 fenêtres", 3, lambda p, r: _set(p, windows=2)),
]


# ------------------------------------------------------------------ chat
def cat_base(rng):
    return {"col": rng.choice([(1, 0.65, 0.3), (0.6, 0.6, 0.65), (0.95, 0.95, 0.9)]),
            "whisk": 3, "ears_in": True, "tongue": False, "eyes_closed": False}


def cat_draw(ctx, s, p):
    r = s * 0.34
    for d in (-1, 1):
        ctx.move_to(d * r * 0.95, -r * 0.2); ctx.line_to(d * r * 0.8, -r * 1.15); ctx.line_to(d * r * 0.2, -r * 0.8)
        ctx.close_path(); ctx.set_line_join(1); fill_stroke(ctx, p["col"], s)
        if p["ears_in"]:
            ctx.move_to(d * r * 0.78, -r * 0.45); ctx.line_to(d * r * 0.72, -r * 0.95); ctx.line_to(d * r * 0.4, -r * 0.72)
            ctx.close_path(); ctx.set_source_rgb(1, 0.6, 0.7); ctx.fill()
    ctx.save(); ctx.scale(1.15, 0.95); circle(ctx, 0, 0, r); ctx.restore()
    fill_stroke(ctx, p["col"], s)
    ctx.set_source_rgb(*INK)
    for d in (-1, 1):
        if p["eyes_closed"]:
            ctx.arc(d * r * 0.4, -r * 0.15, r * 0.12, 0.2, math.pi - 0.2); ctx.set_line_width(s * 0.035); ctx.stroke()
        else:
            circle(ctx, d * r * 0.4, -r * 0.15, r * 0.12); ctx.fill()
    ctx.move_to(-r * 0.1, r * 0.1); ctx.line_to(r * 0.1, r * 0.1); ctx.line_to(0, r * 0.22); ctx.close_path()
    ctx.set_source_rgb(1, 0.45, 0.55); ctx.fill()
    if p["tongue"]:
        circle(ctx, 0, r * 0.42, r * 0.1); ctx.set_source_rgb(1, 0.4, 0.5); ctx.fill()
    ctx.set_source_rgb(*INK); ctx.set_line_width(s * 0.022)
    for d in (-1, 1):
        for k in range(p["whisk"]):
            y = r * (0.15 + 0.12 * k)
            ctx.move_to(d * r * 0.35, y); ctx.line_to(d * r * 1.1, y - r * 0.12 + k * r * 0.1)
    ctx.stroke()


cat_mut = [
    ("yeux fermés", 1, lambda p, r: _set(p, eyes_closed=True)),
    ("langue", 2, lambda p, r: _set(p, tongue=True)),
    ("2 moustaches", 3, lambda p, r: _set(p, whisk=2)),
    ("oreilles sans rose", 3, lambda p, r: _set(p, ears_in=False)),
]


# ------------------------------------------------------------------ parapluie
def umb_base(rng):
    return {"col": rng.choice([(0.95, 0.3, 0.35), (0.3, 0.55, 0.95), (0.6, 0.3, 0.85)]),
            "hook": 1, "segs": 4, "tip": True}


def umb_draw(ctx, s, p):
    r = s * 0.42
    n = p["segs"]
    ctx.save(); ctx.scale(p["hook"], 1)
    ctx.move_to(0, -r * 0.6); ctx.line_to(0, r * 0.6)
    ctx.arc(-r * 0.15, r * 0.6, r * 0.15, 0, math.pi)
    ctx.restore()
    ctx.set_source_rgb(*INK); ctx.set_line_width(s * 0.045); ctx.stroke()
    ctx.move_to(-r, -r * 0.1)
    ctx.curve_to(-r, -r * 1.0, r, -r * 1.0, r, -r * 0.1)
    w = 2 * r / n
    for k in range(n):
        x0 = r - k * w
        ctx.curve_to(x0 - w * 0.3, -r * 0.3, x0 - w * 0.7, -r * 0.3, x0 - w, -r * 0.1)
    ctx.close_path()
    fill_stroke(ctx, p["col"], s)
    if p["tip"]:
        ctx.move_to(0, -r * 0.78); ctx.line_to(0, -r * 0.95); ctx.set_line_width(s * 0.04); ctx.stroke()


umb_mut = [
    ("crochet inversé", 2, lambda p, r: _set(p, hook=-p["hook"])),
    ("5 pans", 3, lambda p, r: _set(p, segs=5)),
    ("3 pans", 2, lambda p, r: _set(p, segs=3)),
    ("sans pointe", 3, lambda p, r: _set(p, tip=False)),
]


# ------------------------------------------------------------------ cupcake
def cup_base(rng):
    return {"col": rng.choice([(1, 0.7, 0.8), (0.75, 0.6, 1), (0.6, 0.9, 0.95)]),
            "cherry": True, "sprinkles": 4, "stripes": 3}


def cup_draw(ctx, s, p):
    r = s * 0.36
    ctx.move_to(-r * 0.75, 0); ctx.line_to(r * 0.75, 0); ctx.line_to(r * 0.55, r * 0.95); ctx.line_to(-r * 0.55, r * 0.95)
    ctx.close_path(); fill_stroke(ctx, (0.95, 0.75, 0.4), s)
    ctx.set_source_rgb(*shade((0.95, 0.75, 0.4), 0.7)); ctx.set_line_width(s * 0.025)
    for k in range(p["stripes"]):
        x = -r * 0.4 + k * r * 0.8 / max(1, p["stripes"] - 1)
        ctx.move_to(x, r * 0.1); ctx.line_to(x * 0.8, r * 0.85)
    ctx.stroke()
    for k, (x, y, rr) in enumerate([(-0.45, -0.1, 0.38), (0.45, -0.1, 0.38), (0, -0.35, 0.45)]):
        circle(ctx, x * r, y * r, rr * r)
    fill_stroke(ctx, p["col"], s)
    cols = [(0.2, 0.6, 1), (1, 0.85, 0.2), (0.3, 0.85, 0.4), (1, 0.3, 0.3), (0.6, 0.3, 0.9)]
    spots = [(-0.5, -0.15), (0.35, -0.25), (-0.1, -0.5), (0.55, 0.0), (-0.25, 0.05)]
    for k in range(p["sprinkles"]):
        x, y = spots[k]
        ctx.save(); ctx.translate(x * r, y * r); ctx.rotate(k * 1.1)
        ctx.rectangle(-r * 0.09, -r * 0.03, r * 0.18, r * 0.06); ctx.set_source_rgb(*cols[k]); ctx.fill(); ctx.restore()
    if p["cherry"]:
        circle(ctx, 0, -r * 0.85, r * 0.15); fill_stroke(ctx, (0.9, 0.1, 0.2), s, 0.035)


cup_mut = [
    ("sans cerise", 1, lambda p, r: _set(p, cherry=False)),
    ("5 vermicelles", 3, lambda p, r: _set(p, sprinkles=5)),
    ("2 rayures", 3, lambda p, r: _set(p, stripes=2)),
]


# ------------------------------------------------------------------ fusée
def rocket_base(rng):
    return {"col": rng.choice([(0.92, 0.92, 0.95), (1, 0.85, 0.3)]),
            "nose": rng.choice([(0.9, 0.2, 0.25), (0.25, 0.5, 0.95)]),
            "windows": 1, "flame": True, "fins": True}


def rocket_draw(ctx, s, p):
    r = s * 0.42
    if p["flame"]:
        ctx.move_to(-r * 0.22, r * 0.55); ctx.line_to(0, r * 1.05); ctx.line_to(r * 0.22, r * 0.55)
        fill_stroke(ctx, (1, 0.6, 0.1), s, 0.03)
    if p["fins"]:
        for d in (-1, 1):
            ctx.move_to(d * r * 0.22, -r * 0.05); ctx.line_to(d * r * 0.7, r * 0.55); ctx.line_to(d * r * 0.7, r * 0.75); ctx.line_to(d * r * 0.22, r * 0.5)
            ctx.close_path(); fill_stroke(ctx, p["nose"], s)
    ctx.move_to(0, -r * 0.95)
    ctx.curve_to(r * 0.45, -r * 0.6, r * 0.3, r * 0.3, r * 0.25, r * 0.6)
    ctx.line_to(-r * 0.25, r * 0.6)
    ctx.curve_to(-r * 0.3, r * 0.3, -r * 0.45, -r * 0.6, 0, -r * 0.95)
    fill_stroke(ctx, p["col"], s)
    for k in range(p["windows"]):
        circle(ctx, 0, -r * 0.25 + k * r * 0.35, r * 0.13); fill_stroke(ctx, (0.55, 0.85, 1), s, 0.03)


rocket_mut = [
    ("sans flamme", 1, lambda p, r: _set(p, flame=False)),
    ("2 hublots", 2, lambda p, r: _set(p, windows=2)),
    ("sans ailerons", 2, lambda p, r: _set(p, fins=False)),
]


# ------------------------------------------------------------------ NOËL (édition de décembre)
# 5 objets de Noël : utilisés par l'« édition Noël » (créneau de 18 h en décembre, voir quotidien.py).
def tree_base(rng):
    return {"col": rng.choice([(0.2, 0.65, 0.3), (0.15, 0.55, 0.45)]),
            "star": True, "balls": 3, "trunk": True, "tiers": 3}


def tree_draw(ctx, s, p):
    r = s * 0.42
    if p["trunk"]:
        ctx.rectangle(-r * 0.13, r * 0.62, r * 0.26, r * 0.3); fill_stroke(ctx, (0.55, 0.33, 0.2), s, 0.035)
    n = p["tiers"]
    for k in range(n):  # étages du bas vers le haut
        y0 = r * 0.68 - k * r * 1.25 / n
        w = r * (0.85 - k * 0.5 / n)
        ctx.move_to(-w, y0); ctx.line_to(0, y0 - r * 0.85); ctx.line_to(w, y0); ctx.close_path()
        ctx.set_line_join(1); fill_stroke(ctx, p["col"], s)
    for k, (bx, by, c) in enumerate([(-0.35, 0.45, (0.95, 0.2, 0.25)), (0.3, 0.1, (0.3, 0.55, 1)),
                                     (-0.12, -0.2, (1, 0.8, 0.15)), (0.22, 0.5, (1, 0.5, 0.8))][:p["balls"]]):
        circle(ctx, bx * r, by * r, r * 0.09); fill_stroke(ctx, c, s, 0.025)
    if p["star"]:
        for k in range(10):
            a = k * math.pi / 5 - math.pi / 2
            rr = r * 0.2 if k % 2 == 0 else r * 0.09
            (ctx.move_to if k == 0 else ctx.line_to)(math.cos(a) * rr, -r * 0.92 + math.sin(a) * rr)
        ctx.close_path(); fill_stroke(ctx, (1, 0.85, 0.15), s, 0.03)


tree_mut = [
    ("sans étoile", 1, lambda p, r: _set(p, star=False)),
    ("2 étages", 2, lambda p, r: _set(p, tiers=2)),
    ("4 boules", 3, lambda p, r: _set(p, balls=4)),
    ("sans tronc", 2, lambda p, r: _set(p, trunk=False)),
]


def gift_base(rng):
    return {"col": rng.choice([(0.92, 0.22, 0.25), (0.3, 0.5, 0.95), (0.6, 0.35, 0.85)]),
            "ribbon": rng.choice([(1, 0.85, 0.2), (0.25, 0.75, 0.35)]), "bow": True, "vband": True, "tag": False}


def gift_draw(ctx, s, p):
    r = s * 0.36
    ctx.rectangle(-r * 0.85, -r * 0.35, r * 1.7, r * 1.2); fill_stroke(ctx, p["col"], s)
    ctx.rectangle(-r * 0.95, -r * 0.6, r * 1.9, r * 0.3); fill_stroke(ctx, shade(p["col"], 1.15), s)
    if p["vband"]:
        ctx.rectangle(-r * 0.12, -r * 0.6, r * 0.24, r * 1.45); fill_stroke(ctx, p["ribbon"], s, 0.03)
    if p["bow"]:
        for d in (-1, 1):
            ctx.move_to(0, -r * 0.6)
            ctx.curve_to(d * r * 0.2, -r * 1.1, d * r * 0.65, -r * 1.05, d * r * 0.45, -r * 0.65)
            ctx.close_path(); fill_stroke(ctx, p["ribbon"], s, 0.03)
    if p["tag"]:
        ctx.rectangle(r * 0.4, r * 0.1, r * 0.35, r * 0.25); fill_stroke(ctx, (1, 1, 0.95), s, 0.025)


gift_mut = [
    ("sans nœud", 1, lambda p, r: _set(p, bow=False)),
    ("sans ruban vertical", 2, lambda p, r: _set(p, vband=False)),
    ("étiquette", 3, lambda p, r: _set(p, tag=True)),
]


def snowman_base(rng):
    return {"col": (0.97, 0.97, 1.0), "scarf": rng.choice([(0.92, 0.22, 0.25), (0.3, 0.5, 0.95)]),
            "hat": True, "buttons": 3, "nose": True, "arms": True}


def snowman_draw(ctx, s, p):
    r = s * 0.4
    if p["arms"]:
        ctx.move_to(-r * 0.4, r * 0.25); ctx.line_to(-r * 0.9, -r * 0.05)
        ctx.move_to(r * 0.4, r * 0.25); ctx.line_to(r * 0.9, -r * 0.05)
        ctx.set_source_rgb(0.45, 0.3, 0.15); ctx.set_line_width(s * 0.04); ctx.stroke()
    circle(ctx, 0, r * 0.5, r * 0.48); fill_stroke(ctx, p["col"], s)
    circle(ctx, 0, -r * 0.25, r * 0.36); fill_stroke(ctx, p["col"], s)
    ctx.rectangle(-r * 0.36, r * 0.02, r * 0.72, r * 0.14); fill_stroke(ctx, p["scarf"], s, 0.03)
    ctx.set_source_rgb(*INK)
    circle(ctx, -r * 0.12, -r * 0.32, r * 0.05); circle(ctx, r * 0.12, -r * 0.32, r * 0.05); ctx.fill()
    for k in range(p["buttons"]):
        circle(ctx, 0, r * 0.32 + k * r * 0.2, r * 0.05); ctx.fill()
    if p["nose"]:
        ctx.move_to(0, -r * 0.24); ctx.line_to(r * 0.3, -r * 0.18); ctx.line_to(0, -r * 0.14); ctx.close_path()
        fill_stroke(ctx, (1, 0.55, 0.1), s, 0.02)
    if p["hat"]:
        ctx.rectangle(-r * 0.4, -r * 0.62, r * 0.8, r * 0.1); fill_stroke(ctx, INK, s, 0.02)
        ctx.rectangle(-r * 0.25, -r * 0.98, r * 0.5, r * 0.38); fill_stroke(ctx, INK, s, 0.02)


snowman_mut = [
    ("sans chapeau", 1, lambda p, r: _set(p, hat=False)),
    ("sans bras", 2, lambda p, r: _set(p, arms=False)),
    ("2 boutons", 3, lambda p, r: _set(p, buttons=2)),
    ("sans nez", 3, lambda p, r: _set(p, nose=False)),
]


def cane_base(rng):
    return {"col": (0.97, 0.97, 0.97), "stripe": rng.choice([(0.92, 0.2, 0.25), (0.2, 0.65, 0.3)]),
            "dir": rng.choice([-1, 1]), "stripes": 5, "bow": False}


def cane_draw(ctx, s, p):
    r = s * 0.4
    d = p["dir"]
    def path():
        ctx.new_path()
        ctx.move_to(d * r * 0.1, r * 0.95)
        ctx.line_to(d * r * 0.1, -r * 0.45)
        if d > 0:  # crochet vers la gauche
            ctx.arc_negative(-r * 0.2, -r * 0.45, r * 0.3, 0, -math.pi)
        else:      # crochet vers la droite
            ctx.arc(r * 0.2, -r * 0.45, r * 0.3, math.pi, 2 * math.pi)
    path()
    ctx.set_line_cap(1)
    ctx.set_source_rgb(*INK); ctx.set_line_width(s * 0.2); ctx.stroke()
    path(); ctx.set_source_rgb(*p["col"]); ctx.set_line_width(s * 0.14); ctx.stroke()
    ctx.set_source_rgb(*p["stripe"]); ctx.set_line_width(s * 0.045)
    for k in range(p["stripes"]):
        y = r * 0.8 - k * r * 0.3
        ctx.move_to(d * r * 0.1 - r * 0.13, y + r * 0.06); ctx.line_to(d * r * 0.1 + r * 0.13, y - r * 0.06)
    ctx.stroke()
    ctx.set_line_cap(0)
    if p["bow"]:
        for e in (-1, 1):
            ctx.move_to(d * r * 0.1, r * 0.2); ctx.line_to(d * r * 0.1 + e * r * 0.3, r * 0.05)
            ctx.line_to(d * r * 0.1 + e * r * 0.3, r * 0.35); ctx.close_path()
            fill_stroke(ctx, (0.3, 0.75, 0.35), s, 0.025)


cane_mut = [
    ("crochet inversé", 1, lambda p, r: _set(p, dir=-p["dir"])),
    ("nœud", 2, lambda p, r: _set(p, bow=True)),
    ("4 rayures", 3, lambda p, r: _set(p, stripes=4)),
]


def bauble_base(rng):
    return {"col": rng.choice([(0.92, 0.2, 0.25), (0.25, 0.5, 0.95), (1, 0.78, 0.15), (0.6, 0.35, 0.85)]),
            "band": True, "dots": 3, "shine": True, "cap": True}


def bauble_draw(ctx, s, p):
    r = s * 0.36
    ctx.new_path(); ctx.arc(0, -r * 1.12, r * 0.12, math.pi, 2 * math.pi)
    ctx.set_source_rgb(*INK); ctx.set_line_width(s * 0.025); ctx.stroke()
    if p["cap"]:
        ctx.rectangle(-r * 0.2, -r * 1.12, r * 0.4, r * 0.22); fill_stroke(ctx, (0.85, 0.75, 0.35), s, 0.03)
    circle(ctx, 0, 0, r * 0.92); fill_stroke(ctx, p["col"], s)
    if p["band"]:
        ctx.rectangle(-r * 0.9, -r * 0.12, r * 1.8, r * 0.24); fill_stroke(ctx, (1, 1, 0.95), s, 0.025)
    ctx.set_source_rgb(1, 1, 0.95)
    for k in range(p["dots"]):
        circle(ctx, (k - (p["dots"] - 1) / 2) * r * 0.4, r * 0.45, r * 0.08)
    ctx.fill()
    if p["shine"]:
        circle(ctx, -r * 0.4, -r * 0.45, r * 0.14); ctx.set_source_rgba(1, 1, 1, 0.85); ctx.fill()


bauble_mut = [
    ("sans bande", 1, lambda p, r: _set(p, band=False)),
    ("sans attache", 2, lambda p, r: _set(p, cap=False)),
    ("2 points", 3, lambda p, r: _set(p, dots=2)),
    ("sans reflet", 3, lambda p, r: _set(p, shine=False)),
]


NOEL = {
    "tree": (tree_base, tree_draw, tree_mut),
    "gift": (gift_base, gift_draw, gift_mut),
    "snowman": (snowman_base, snowman_draw, snowman_mut),
    "candy cane": (cane_base, cane_draw, cane_mut),
    "bauble": (bauble_base, bauble_draw, bauble_mut),
}


OBJETS = {
    "apple": (apple_base, apple_draw, apple_mut),
    "clock": (clock_base, clock_draw, clock_mut),
    "smiley": (smile_base, smile_draw, smile_mut),
    "fish": (fish_base, fish_draw, fish_mut),
    "mushroom": (mush_base, mush_draw, mush_mut),
    "star": (star_base, star_draw, star_mut),
    "house": (house_base, house_draw, house_mut),
    "cat": (cat_base, cat_draw, cat_mut),
    "umbrella": (umb_base, umb_draw, umb_mut),
    "cupcake": (cup_base, cup_draw, cup_mut),
    "rocket": (rocket_base, rocket_draw, rocket_mut),
}

TOUS = {**OBJETS, **NOEL}  # pour dessiner/muter n'importe quel objet par son nom

def make_pair(name: str, difficulty: int, rng: random.Random):
    """Renvoie (params normaux, params intrus, nom de la différence)."""
    base, _, muts = TOUS[name]
    p = base(rng)
    if difficulty == 0:  # niveau d'accroche : couleur franchement différente, repérable en 1 s
        import colorsys
        h, sat, v = colorsys.rgb_to_hsv(*p["col"])
        h = (h + rng.choice([0.33, 0.5, 0.66])) % 1 if sat > 0.3 else rng.random()
        return p, _set(p, col=colorsys.hsv_to_rgb(h, max(sat, 0.75), max(v, 0.85))), "autre couleur"
    cands = [m for m in muts if m[1] == difficulty] or sorted(muts, key=lambda m: abs(m[1] - difficulty))[:1]
    label, _, f = rng.choice(cands)
    return p, f(p, rng), label
