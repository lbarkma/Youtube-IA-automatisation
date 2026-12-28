"""Odd Hunt — vidéo LONGUE 16:9 « Find the ODD One Out » : 60 niveaux + mini-jeux, ~19 min, sans voix.

Recette tirée de l'analyse du 13/12 (/mnt/project-files/chaine3/analyse-longues/analyse.md) :
Alien Quiz (chaîne neuve) 926 k vues en 11 j avec ce format, Quiz Dino 5,7 M.
- 60 grilles intrus Easy → Medium → Hard → Impossible, chrono 10 s, révélation (grille grisée + anneau + « TIME'S UP! »)
- un mini-jeu toutes les 4 grilles (bonneteau, mémoire, ombre, paire, 3 différences, zoom, compter) :
  ce sont les passages les plus revus chez les concurrents (bonneteau = pic n°1)
- intro courte (aperçu + règles), cartons de chapitre, rappel abonnement, fin « ton score sur 60 en commentaire »

Images : emojis 3D Fluent (Microsoft, licence MIT, intrus/emojis/) + dessin cairo. Son : synthétisé (0 crédit).

Usage :
  python -m intrus.longue --seed 1 --out out/longue/longue.mp4            # vidéo complète
  python -m intrus.longue --seed 1 --preview 120 --out out/apercu.mp4     # 2 premières minutes
  python -m intrus.longue --seed 1 --only-mini --out out/mini.mp4         # tous les mini-jeux à la suite
"""

from __future__ import annotations

import argparse
import colorsys
import functools
import json
import math
import random
import subprocess
import wave
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

W, H = 1920, 1080
FPS = 30
SR = 44100
FONT = "Inter"
EMO_DIR = Path(__file__).with_name("emojis")
EMO_QUIZ = Path(__file__).with_name("emojis_quiz")  # 27/12 : images des autres quiz, à part car les Shorts piochent dans tout « emojis »
INK = (0.1, 0.08, 0.16)
YEL = (1, 0.86, 0.15)

PX, PY, PW, PH = 190, 175, 1540, 760          # panneau blanc des grilles
# 14/12 point stats : 1re longue = décrochage vers le niveau 10 → niveaux faciles plus courts
SEARCH = {"EASY": 7.0, "MEDIUM": 9.0, "HARD": 10.0, "IMPOSSIBLE": 12.0}
REVEAL = 2.6
SLIDE = 0.35
DIFF_COL = {"EASY": (0.3, 0.85, 0.4), "MEDIUM": (1, 0.8, 0.15), "HARD": (1, 0.5, 0.15), "IMPOSSIBLE": (0.95, 0.2, 0.3)}
GRIDS = {"EASY": (11, 5), "MEDIUM": (14, 7), "HARD": (16, 8), "IMPOSSIBLE": (19, 9)}

# Thème de l'édition (réserve d'emojis, paires « presque pareilles » par difficulté, mini-jeux, miniature) :
# voir intrus/themes_longue.py. Les mutations d'image (couleur, miroir, rotation, taille) complètent.
from intrus import chiffres, themes_longue  # noqa: E402

TH = themes_longue.WINTER


# 22/12 : jusqu'à la graine 9, toutes les longues avaient la MÊME musique, le même fond à flocons, les mêmes couleurs dans
# le même ordre et les mêmes tailles de grille. À partir de la graine 10, tout ça change d'une longue à l'autre.
NEUF = 10
PATTERNS = ["bubbles", "stripes", "checks", "rings", "dots", "waves", "confetti"]
GRID_SETS = [GRIDS,
             {"EASY": (9, 4), "MEDIUM": (13, 6), "HARD": (17, 8), "IMPOSSIBLE": (18, 9)},
             {"EASY": (12, 5), "MEDIUM": (15, 7), "HARD": (15, 8), "IMPOSSIBLE": (20, 9)}]
STYLE = {"bg": "snow", "hue": None, "grids": GRIDS}


def style_for(seed: int) -> dict:
    if seed < NEUF:
        return {"bg": "snow", "hue": None, "grids": GRIDS}
    return {"bg": PATTERNS[seed % len(PATTERNS)], "hue": round((seed * 0.381966) % 1, 3), "grids": GRID_SETS[seed % 3]}


# 22/12 point stats : 17 à 25 % des spectateurs partaient avant 12 s, alors que le 1er niveau n'arrivait qu'à 14 s.
# À partir de la graine 11 (23/12) : niveau 1 à la 1re image, règles en bandeau, 3 niveaux courts, mini-jeu après le niveau 2.
DEBUT_DIRECT = 11
# 25/12 : Fruit perd 12 points entre 15 et 36 s, pendant le mini-jeu « 3 différences » de 22 s placé après le niveau 2
# (6 à 8 points pour Ocean et Cupcake, qui enchaînaient des niveaux) → 1er mini-jeu après le niveau 4, et un court.
MINI_TARDIF = 15
MINIS_COURTS = ("shadow", "zoom", "math", "next")
SEARCH_DEBUT = 5.0


def set_theme(seed: int) -> dict:
    global TH, STYLE
    TH = themes_longue.for_seed(seed)
    STYLE = style_for(seed)
    return TH


def grid_key(normal: str, odd: str, mut) -> str:
    """Identité d'une grille : les deux emojis (dans n'importe quel ordre) et la mutation."""
    normal, odd = chiffres.base(normal), chiffres.base(odd)
    return "|".join(sorted({normal, odd})) + "|" + ("" if not mut else ":".join(str(m) for m in mut))


NAMES = {"mx_claus": "SANTA", "hot_beverage": "HOT COCOA", "christmas_tree": "CHRISTMAS TREE", "polar_bear": "POLAR BEAR",
         "wrapped_gift": "GIFT", "cold_face": "COLD FACE", "ice_skate": "ICE SKATE", "cloud_with_snow": "SNOW CLOUD",
         "glowing_star": "STAR", "teddy_bear": "TEDDY BEAR", "evergreen_tree": "PINE TREE", "snowboarder": "SNOWBOARDER",
         "1st_place_medal": "MEDAL", "sports_medal": "MEDAL", "globe_showing_americas": "EARTH", "tropical_fish": "FISH",
         "red_apple": "APPLE", "green_apple": "APPLE", "kiwi_fruit": "KIWI", "soccer_ball": "BALL", "doughnut": "DONUT",
         "baby_chick": "CHICK", "lady_beetle": "LADYBUG", "bug": "CATERPILLAR", "automobile": "CAR",
         "high-speed_train": "TRAIN", "bullet_train": "TRAIN", "sport_utility_vehicle": "SUV", "articulated_lorry": "TRUCK",
         "delivery_truck": "TRUCK", "stuffed_flatbread": "KEBAB", "deciduous_tree": "TREE", "house_with_garden": "HOUSE",
         "bottle_with_popping_cork": "BOTTLE", "clinking_glasses": "GLASSES", "locomotive": "STEAM TRAIN", "locked": "LOCK",
         "cut_of_meat": "STEAK", "cooking": "FRIED EGG", "steaming_bowl": "NOODLES", "wood": "LOG", "nesting_dolls": "DOLL", "musical_notes": "MUSIC NOTE", "yo-yo": "YO-YO", "hatching_chick": "CHICK", "front-facing_baby_chick": "CHICK", "shortcake": "CAKE",
         "birthday_cake": "CAKE", "spiral_shell": "SHELL", "spouting_whale": "WHALE", "honey_pot": "HONEY",
         "flying_saucer": "UFO", "sun_with_face": "SUN", "glass_of_milk": "MILK", "ear_of_corn": "CORN",
         "cat_face": "CAT", "dog_face": "DOG", "rabbit_face": "RABBIT", "mouse_face": "MOUSE", "tiger_face": "TIGER",
         "cow_face": "COW", "pig_face": "PIG", "monkey_face": "MONKEY", "horse_face": "HORSE", "ewe": "SHEEP",
         "star-struck": "STAR EYES", "grinning_face": "SMILEY", "american_football": "FOOTBALL",
         "rugby_football": "RUGBY BALL", "chocolate_bar": "CHOCOLATE", "soft_ice_cream": "ICE CREAM",
         "leafy_green": "LETTUCE", "ginger_root": "GINGER", "roasted_sweet_potato": "SWEET POTATO"}


def plural(w: str) -> str:
    if len(w) == 1:
        return w + "s"
    if w in ("SHEEP", "BEANS", "PEANUTS"):
        return w
    if w.endswith("ATO"):  # tomatoes, potatoes
        return w + "ES"
    return w + "ES" if w.endswith(("S", "SH", "CH", "X")) else w[:-1] + "IES" if w.endswith("Y") and w[-2] not in "AEIOU" else w + "S"


def ename(e: str) -> str:
    if chiffres.est(e):
        return chiffres.texte(e)
    return NAMES.get(e, e.replace("_", " ").replace("-", " ").upper())


# ------------------------------------------------------------------ images
_PIL = {}
_SURF = {}


def pil(name):
    from PIL import Image
    if chiffres.est(name):
        return chiffres.image(name)
    if name not in _PIL:
        _PIL[name] = Image.open(next(d / f"{name}.png" for d in (EMO_DIR, EMO_QUIZ) if (d / f"{name}.png").exists())).convert("RGBA")
    return _PIL[name]


def mutate(img, mut):
    from PIL import Image, ImageOps
    if not mut:
        return img
    kind, val = mut[0], (mut[1] if len(mut) > 1 else None)
    if kind == "mirror":
        return ImageOps.mirror(img)
    if kind == "rot":
        return img.rotate(val, resample=Image.BICUBIC)
    if kind == "scale":
        w, h = img.size
        s = img.resize((int(w * val), int(h * val)), Image.LANCZOS)
        out = Image.new("RGBA", img.size, (0, 0, 0, 0))
        out.alpha_composite(s, ((w - s.width) // 2, (h - s.height) // 2))
        return out
    if kind == "hue":
        a = np.asarray(img).astype(np.float32) / 255
        rgb = a[..., :3]
        mx, mn = rgb.max(-1), rgb.min(-1)
        hsv = np.asarray(img.convert("RGB").convert("HSV")).astype(np.float32)
        hsv[..., 0] = (hsv[..., 0] + val * 255) % 255
        from PIL import Image as I
        rgb2 = np.asarray(I.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB")).astype(np.float32) / 255
        sat = (mx - mn)[..., None]
        rgb = np.where(sat > 0.12, rgb2, rgb)  # le blanc/gris ne change pas
        out = np.concatenate([rgb, a[..., 3:]], -1)
        return I.fromarray((out * 255).astype(np.uint8), "RGBA")
    if kind == "shadow":
        a = np.asarray(img)[..., 3]
        out = np.zeros((*a.shape, 4), np.uint8)
        out[..., 0], out[..., 1], out[..., 2] = 40, 30, 70
        out[..., 3] = a
        from PIL import Image as I
        return I.fromarray(out, "RGBA")
    if kind == "crop":  # zoom : (cx, cy, frac) en fraction de l'image
        cx, cy, fr = val
        w, h = img.size
        cw = max(8, int(w * fr))
        x0 = int(min(max(cx * w - cw / 2, 0), w - cw)); y0 = int(min(max(cy * h - cw / 2, 0), h - cw))
        return img.crop((x0, y0, x0 + cw, y0 + cw))
    raise ValueError(mut)


def surf_of(img):
    import cairo
    a = np.asarray(img).astype(np.float32)
    al = a[..., 3:4] / 255
    bgra = np.empty_like(a)
    bgra[..., 0] = a[..., 2] * al[..., 0]; bgra[..., 1] = a[..., 1] * al[..., 0]
    bgra[..., 2] = a[..., 0] * al[..., 0]; bgra[..., 3] = a[..., 3]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, img.width, img.height)
    st = s.get_stride()
    dst = np.ndarray((img.height, st // 4, 4), np.uint8, buffer=s.get_data())
    dst[:, :img.width] = bgra.astype(np.uint8)
    s.mark_dirty()
    return s


def emoji(name, size, mut=None):
    from PIL import Image
    size = max(4, int(round(size)))
    key = (name, size, mut)
    if key not in _SURF:
        img = mutate(pil(name), mut).resize((size, size), Image.LANCZOS)
        _SURF[key] = surf_of(img)
    return _SURF[key]


def put(ctx, name, cx, cy, size, mut=None, alpha=1.0, ar=1.0):
    if chiffres.est(name) and mut in (None, ("mirror",)):
        return chiffres.dessiner(ctx, name, cx, cy, size * ar, size, bool(mut), alpha)
    s = emoji(name, size, mut)
    ctx.set_source_surface(s, cx - s.get_width() / 2, cy - s.get_height() / 2)
    ctx.paint_with_alpha(alpha) if alpha < 1 else ctx.paint()


@functools.lru_cache(maxsize=None)
def img_diff(a, ma, b, mb) -> float:
    """Écart visuel moyen (0-255) entre deux emojis mutés, à 64 px : sert à refuser un intrus invisible."""
    from PIL import Image
    x = np.asarray(mutate(pil(a), ma).resize((64, 64), Image.LANCZOS)).astype(float)
    y = np.asarray(mutate(pil(b), mb).resize((64, 64), Image.LANCZOS)).astype(float)
    wa, wb = x[..., 3:] / 255, y[..., 3:] / 255
    xa = np.concatenate([x[..., :3] * wa + 255 * (1 - wa), x[..., 3:]], -1)
    yb = np.concatenate([y[..., :3] * wb + 255 * (1 - wb), y[..., 3:]], -1)
    return float(np.abs(xa - yb).mean())


MIN_DIFF = {"EASY": 14, "MEDIUM": 7, "HARD": 4, "IMPOSSIBLE": 2.5}


def is_asym(name) -> bool:
    from PIL import ImageOps
    a = np.asarray(pil(name).resize((64, 64))).astype(float)
    b = np.asarray(ImageOps.mirror(pil(name).resize((64, 64)))).astype(float)
    return np.abs(a - b).mean() > 9


# ------------------------------------------------------------------ dessin
def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def text(ctx, s, x, y, size, rgb=(1, 1, 1), outline=0, alpha=1.0, align="c"):
    import cairo
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    e = ctx.text_extents(s)
    px = x - e.width / 2 - e.x_bearing if align == "c" else (x - e.x_bearing if align == "l" else (x if align == "raw" else x - e.width - e.x_bearing))
    py = y - e.height / 2 - e.y_bearing
    if outline:
        ctx.move_to(px, py); ctx.text_path(s)
        ctx.set_source_rgba(*INK, alpha); ctx.set_line_width(outline); ctx.set_line_join(1); ctx.stroke()
    ctx.move_to(px, py); ctx.set_source_rgba(*rgb, alpha); ctx.show_text(s)
    return e.x_advance


def rich(ctx, parts, x, y, size, outline=14, alpha=1.0):
    """Texte centré en plusieurs couleurs : parts = [(texte, rgb), ...]."""
    import cairo
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    tot = sum(ctx.text_extents(p).x_advance for p, _ in parts)
    xx = x - tot / 2 - ctx.text_extents(parts[0][0]).x_bearing / 2
    for p, col in parts:
        xx += text(ctx, p, xx, y, size, col, outline, alpha, align="raw")


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def back(x):
    x = max(0.0, min(1.0, x))
    c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def background(ctx, rgb, t):
    import cairo
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *[min(1, c * 1.12) for c in rgb]); g.add_color_stop_rgb(1, *[c * 0.78 for c in rgb])
    ctx.set_source(g); ctx.paint()
    if STYLE["bg"] != "snow":
        return pattern(ctx, STYLE["bg"], t)
    # flocons qui tombent doucement (le fond bouge toujours)
    ctx.set_source_rgba(1, 1, 1, 0.22)
    rng = random.Random(4)
    for k in range(70):
        x0, sp, r = rng.random() * W, 18 + rng.random() * 30, 2 + rng.random() * 5
        y = (rng.random() * H + t * sp) % (H + 20) - 10
        x = x0 + 12 * math.sin(t * 0.6 + k)
        ctx.new_sub_path(); ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def pattern(ctx, kind: str, t: float):
    """Motif de fond en mouvement lent, différent d'une longue à l'autre."""
    ctx.new_path()
    if kind == "bubbles":
        rng = random.Random(9)
        ctx.set_source_rgba(1, 1, 1, 0.16)
        for k in range(38):
            x, sp, r = rng.random() * W, 20 + rng.random() * 40, 10 + rng.random() * 38
            y = H + 50 - (rng.random() * H + t * sp) % (H + 100)
            ctx.new_sub_path(); ctx.arc(x + 14 * math.sin(t * 0.7 + k), y, r, 0, 2 * math.pi)
        ctx.fill()
    elif kind == "stripes":
        ctx.set_source_rgba(1, 1, 1, 0.11)
        for x in range(-H - 160, W + 160, 160):
            x += (t * 22) % 160
            ctx.move_to(x, 0); ctx.line_to(x + 80, 0); ctx.line_to(x + 80 + H, H); ctx.line_to(x + H, H); ctx.close_path()
        ctx.fill()
    elif kind == "checks":
        ctx.set_source_rgba(1, 1, 1, 0.10)
        o = (t * 18) % 240
        for r in range(-2, H // 120 + 1):
            for x in range(-240, W + 240, 240):
                ctx.rectangle(x + (r % 2) * 120 + o, r * 120 + o, 120, 120)
        ctx.fill()
    elif kind == "rings":
        ctx.set_source_rgba(1, 1, 1, 0.13); ctx.set_line_width(20)
        for k in range(11):
            ctx.new_sub_path(); ctx.arc(W / 2, H / 2, 20 + k * 120 + (t * 16) % 120, 0, 2 * math.pi)
        ctx.stroke()
    elif kind == "dots":
        ctx.set_source_rgba(1, 1, 1, 0.17)
        o = (t * 16) % 180
        for r in range(-2, H // 90 + 1):
            for x in range(-180, W + 180, 90):
                ctx.new_sub_path(); ctx.arc(x + (r % 2) * 45 + o, r * 90 + o, 11, 0, 2 * math.pi)
        ctx.fill()
    elif kind == "waves":
        ctx.set_source_rgba(1, 1, 1, 0.13); ctx.set_line_width(24)
        for r in range(8):
            ctx.new_sub_path()
            for x in range(-40, W + 80, 40):
                ctx.line_to(x, 60 + r * 140 + 30 * math.sin(x / 130 + t * 0.6 + r))
        ctx.stroke()
    else:  # confetti
        rng = random.Random(12)
        for k in range(60):
            x, sp, a = rng.random() * W, 24 + rng.random() * 36, rng.random() * 6
            y = (rng.random() * H + t * sp) % (H + 60) - 30
            ctx.save(); ctx.translate(x, y); ctx.rotate(a + t * 0.5)
            ctx.set_source_rgba(1, 1, 1, 0.12 + 0.12 * (k % 2)); ctx.rectangle(-13, -7, 26, 14); ctx.fill(); ctx.restore()
    ctx.new_path()


def panel(ctx, dx=0.0, x=PX, y=PY, w=PW, h=PH):
    rrect(ctx, x + dx + 8, y + 12, w, h, 38); ctx.set_source_rgba(0, 0, 0, 0.22); ctx.fill()
    rrect(ctx, x + dx, y, w, h, 38); ctx.set_source_rgb(1, 1, 1); ctx.fill()


def pill(ctx, s, x, y, col, size=38, txt=(1, 1, 1), align="c"):
    import cairo
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    w = ctx.text_extents(s).x_advance + size * 1.1
    x0 = x - w / 2 if align == "c" else (x if align == "l" else x - w)
    rrect(ctx, x0, y - size * 0.8, w, size * 1.6, size * 0.8); ctx.set_source_rgb(*col); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(5); ctx.stroke()
    text(ctx, s, x0 + w / 2, y, size, txt, outline=6)


def timer_bar(ctx, frac, secs_left, y=985):
    bx, bw, bh = W / 2 - 560, 1120, 44
    rrect(ctx, bx, y - bh / 2, bw, bh, bh / 2); ctx.set_source_rgba(0, 0, 0, 0.3); ctx.fill()
    col = (0.35, 0.95, 0.45) if frac > 0.5 else (1, 0.8, 0.2) if frac > 0.25 else (1, 0.25, 0.3)
    if bw * frac > bh:
        rrect(ctx, bx, y - bh / 2, bw * frac, bh, bh / 2); ctx.set_source_rgb(*col); ctx.fill()
        # rayures « sucre d'orge »
        ctx.save(); rrect(ctx, bx, y - bh / 2, bw * frac, bh, bh / 2); ctx.clip()
        ctx.set_source_rgba(1, 1, 1, 0.35)
        for k in range(0, int(bw), 36):
            ctx.move_to(bx + k, y + bh / 2); ctx.line_to(bx + k + 18, y + bh / 2); ctx.line_to(bx + k + 40, y - bh / 2)
            ctx.line_to(bx + k + 22, y - bh / 2); ctx.close_path()
        ctx.fill(); ctx.restore()
    rrect(ctx, bx, y - bh / 2, bw, bh, bh / 2); ctx.set_source_rgb(*INK); ctx.set_line_width(5); ctx.stroke()
    n = max(0, math.ceil(secs_left - 1e-6))
    ctx.new_sub_path(); ctx.arc(bx + bw + 60, y, 44, 0, 2 * math.pi); ctx.set_source_rgb(*col); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(6); ctx.stroke()
    text(ctx, str(n), bx + bw + 60, y, 46, (1, 1, 1), outline=8)


def ring(ctx, x, y, r, prog, t, lw=12):
    ctx.save(); ctx.new_path()
    ctx.arc(x, y, r * (1 + 0.05 * math.sin(t * 10)), -math.pi / 2, -math.pi / 2 + 2 * math.pi * prog)
    ctx.set_source_rgb(*INK); ctx.set_line_width(lw + 8); ctx.stroke_preserve()
    ctx.set_source_rgb(1, 0.25, 0.3); ctx.set_line_width(lw); ctx.stroke(); ctx.restore()


def check_mark(ctx, x, y, s, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.new_sub_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.set_source_rgba(0.2, 0.8, 0.35, a); ctx.fill()
    ctx.move_to(-0.45, 0.02); ctx.line_to(-0.12, 0.35); ctx.line_to(0.5, -0.35)
    ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(0.22); ctx.set_line_cap(1); ctx.set_line_join(1); ctx.stroke()
    ctx.restore()


def loupe(ctx, x, y, r, t=0.0):
    """Mascotte Odd Hunt : la loupe avec des yeux."""
    ctx.save(); ctx.translate(x, y + 6 * math.sin(t * 3)); ctx.rotate(0.12 * math.sin(t * 2))
    ctx.set_line_cap(1)
    ctx.move_to(r * 0.7, r * 0.7); ctx.line_to(r * 1.55, r * 1.55); ctx.set_source_rgb(*INK); ctx.set_line_width(r * 0.42); ctx.stroke()
    ctx.move_to(r * 0.75, r * 0.75); ctx.line_to(r * 1.5, r * 1.5); ctx.set_source_rgb(0.95, 0.35, 0.3); ctx.set_line_width(r * 0.26); ctx.stroke()
    ctx.new_sub_path(); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.set_source_rgba(0.85, 0.96, 1, 0.95); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(r * 0.16); ctx.stroke()
    blink = 0.15 if (t % 3.2) < 0.12 else 1
    for ex in (-0.33, 0.33):
        ctx.save(); ctx.translate(r * ex, -r * 0.1); ctx.scale(1, blink)
        ctx.new_sub_path(); ctx.arc(0, 0, r * 0.2, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve()
        ctx.set_source_rgb(*INK); ctx.set_line_width(r * 0.05); ctx.stroke()
        ctx.new_sub_path(); ctx.arc(r * 0.05, r * 0.03, r * 0.1, 0, 2 * math.pi); ctx.set_source_rgb(*INK); ctx.fill()
        ctx.restore()
    ctx.new_path(); ctx.arc(0, r * 0.25, r * 0.28, 0.15 * math.pi, 0.85 * math.pi)
    ctx.set_source_rgb(*INK); ctx.set_line_width(r * 0.08); ctx.stroke()
    ctx.restore()


# ------------------------------------------------------------------ segments
@dataclass
class Seg:
    kind: str
    dur: float
    data: dict = field(default_factory=dict)
    t0: float = 0.0
    bg: tuple = (0.3, 0.5, 0.9)
    chapter: str = ""


def palette(i):
    h = [0.58, 0.72, 0.5, 0.83, 0.62, 0.95, 0.45, 0.66, 0.02, 0.54][i % 10]
    if STYLE["hue"] is not None:
        return colorsys.hsv_to_rgb((0.4 + 0.68 * ((h * 0.6 + STYLE["hue"]) % 1)) % 1, 0.58, 0.88)  # sans jaune/olive (textes jaunes)
    return colorsys.hsv_to_rgb(h, 0.55, 0.88)


def make_level(n: int, diff: str, rng: random.Random, recent: list, used: dict | None = None, seen: set | None = None,
               strict: set | None = None) -> Seg:
    """seen (22/12) : grilles déjà montrées dans une longue publiée, à éviter ; strict : longues récentes et vidéo en
    cours, interdites. Une vieille grille ne sert que s'il ne reste plus aucun intrus visible et neuf."""
    vieux = None
    if TH.get("glyphes"):
        return _niveau_glyphes(n, diff, rng, recent, seen or set(), strict or set())
    for k in range(60 if seen is None else 1500):
        seg = _make_level(n, diff, rng, recent, used or {})
        d = seg.data
        key = grid_key(d["normal"], d["odd"], d["mut"])
        if seen is not None and (key in strict or (key in seen and vieux)):
            continue
        if img_diff(d["normal"], None, d["odd"], d["mut"]) >= MIN_DIFF[diff]:
            if seen is None or key not in seen:
                return seg
            vieux = seg
        if vieux and k > 400:
            break
    return vieux or seg


def _niveau_glyphes(n: int, diff: str, rng: random.Random, recent: list, seen: set, strict: set) -> Seg:
    vieux = None
    for _ in range(3000):
        d = chiffres.niveau(diff, rng, recent)
        key = grid_key(d["normal"], d["odd"], d["mut"])
        if not d.pop("ok") or key in strict or img_diff(d["normal"], None, d["odd"], d["mut"]) < MIN_DIFF[diff]:
            continue
        seg = Seg("level", SEARCH[diff] + REVEAL, dict(n=n, diff=diff, idx=rng.randrange(d["rows"] * d["cols"]), how="glyphe", **d))
        if key not in seen:
            return seg
        vieux = seg
    assert vieux, "aucune grille de chiffres possible"
    return vieux


def _make_level(n: int, diff: str, rng: random.Random, recent: list, used: dict) -> Seg:
    cols, rows = STYLE["grids"][diff]
    roll = rng.random()
    pool_pairs = TH["pairs"]["HARD" if diff == "IMPOSSIBLE" else diff]
    if roll < 0.5:
        a, b = rng.choice([p for p in pool_pairs if p[0] not in recent and p[1] not in recent] or pool_pairs)
        if rng.random() < 0.5 and diff != "EASY":
            a, b = b, a
        normal, odd, mut, how = a, b, None, "other emoji"
    else:
        low = min(used.get(e, 0) for e in TH["pool"])
        normal = rng.choice([e for e in TH["pool"] if e not in recent and used.get(e, 0) <= low + 1]
                            or [e for e in TH["pool"] if e not in recent] or TH["pool"])
        if diff == "EASY":
            mut = rng.choice([("hue", rng.choice([0.33, 0.5, 0.66])), ("rot", 180)])
        elif diff == "MEDIUM":
            mut = rng.choice([("hue", rng.choice([0.18, 0.25, 0.8])), ("rot", 90), ("mirror",) if is_asym(normal) else ("rot", -90)])
        elif diff == "HARD":
            mut = rng.choice([("hue", rng.choice([0.1, 0.9])), ("rot", rng.choice([25, -25])), ("mirror",) if is_asym(normal) else ("rot", 30)])
        else:
            mut = rng.choice([("hue", rng.choice([0.07, 0.93])), ("rot", rng.choice([14, -14])), ("scale", 0.86),
                              ("mirror",) if is_asym(normal) else ("rot", 18)])
        odd, how = normal, mut[0]
    # pas d'intrus collé au bord pour les niveaux faciles
    rr = range(rows) if diff != "EASY" else range(0, rows)
    idx = rng.choice([r * cols + c for r in rr for c in range(cols)])
    return Seg("level", SEARCH[diff] + REVEAL, dict(n=n, diff=diff, cols=cols, rows=rows, normal=normal, odd=odd, mut=mut,
                                                     idx=idx, how=how))


def grid_geom(d):
    ar = d.get("ar", 1.0)  # largeur des cases (codes de 2 à 4 caractères)
    cs = min((PW - 60) / (d["cols"] * ar), (PH - 50) / d["rows"])
    x0 = PX + (PW - cs * ar * d["cols"]) / 2; y0 = PY + (PH - cs * d["rows"]) / 2
    return cs, x0, y0


def distinct_sample(pool: list, k: int, rng: random.Random, min_d: float = 10) -> list:
    """k emojis tous bien différents entre eux (14/12 : soleil et soleil à visage pris pour une paire)."""
    out: list = []
    for e in rng.sample(pool, len(pool)):
        if all(img_diff(e, None, o, None) >= min_d for o in out):
            out.append(e)
        if len(out) == k:
            return out
    return out + rng.sample([e for e in pool if e not in out], k - len(out))


def make_mini(kind: str, k: int, rng: random.Random) -> Seg:
    pool = list(TH["pool"])
    if TH.get("glyphes"):  # une seule couleur par mini-jeu : elle ne doit pas trahir la réponse
        col = rng.randrange(len(chiffres.COULEURS))
        pool = [chiffres.nom(c, col) for c in chiffres.MAJ + chiffres.CHIF]
    if kind == "math" or kind == "next":
        d = (chiffres.calcul if kind == "math" else chiffres.suite)(k, rng)
        return Seg(kind, d["search"] + REVEAL, dict(target=d["q"], **d))
    if kind == "missing":
        d = chiffres.manquant(k, rng)
        return Seg(kind, d["search"] + REVEAL, dict(target=d["manque"], **d))
    if kind == "shell":
        prize = rng.choice(TH["prizes"])
        swaps = [rng.sample([0, 1, 2], 2) for _ in range(6 + 3 * k)]
        sp = max(0.32, 0.62 - 0.12 * k)
        start = rng.randrange(3)
        dur = 3.2 + len(swaps) * sp + 7 + REVEAL
        return Seg("shell", dur, dict(prize=prize, swaps=swaps, sp=sp, start=start, search=7))
    if kind == "memory":
        items = distinct_sample(pool, 6, rng)
        ask = rng.randrange(6)
        return Seg("memory", 5.5 + 1.0 + 8 + REVEAL, dict(items=items, ask=ask, look=5.5, search=8))
    if kind == "shadow":
        while True:
            a, b = rng.choice(TH["pairs"]["EASY"] + TH["pairs"]["MEDIUM"])
            same = (a, ("mirror_shadow",)) if is_asym(a) else (a, ("rotshadow",))
            m = {"mirror_shadow": ("mirrorshadow",), "rotshadow": ("rotshadow",)}[same[1][0]]
            if (img_diff(a, ("shadow",), a, m) >= 8 and img_diff(a, ("shadow",), b, ("shadow",)) >= 8
                    and img_diff(a, m, b, ("shadow",)) >= 8):
                break
        target = a
        choices = [(a, ("shadow",)), (b, ("shadow",)), same]
        rng.shuffle(choices)
        return Seg("shadow", 9 + REVEAL, dict(target=target, choices=choices, search=9))
    if kind == "pair":
        items = distinct_sample(pool, 17, rng)
        dup = rng.randrange(17)
        cells = items + [items[dup]]
        rng.shuffle(cells)
        return Seg("pair", 14 + REVEAL, dict(cells=cells, dup=items[dup], search=14))
    if kind == "diff":
        diff_pool = distinct_sample(pool, min(12, len(pool)), rng)
        items = []
        tries = 0
        while len(items) < 14 and tries < 3000:
            tries += 1
            x, y = rng.uniform(0.09, 0.91), rng.uniform(0.12, 0.88)
            if all((x - i[1]) ** 2 + ((y - i[2]) * 0.85) ** 2 > 0.04 for i in items):
                items.append([rng.choice(diff_pool), x, y, rng.uniform(0.8, 1.15)])
        changes = rng.sample(range(len(items)), 3)
        kinds = rng.sample(["swap", "gone", "hue", "mirror", "big"], 3)
        right = [list(i) + [None] for i in items]
        for ci, kd in zip(changes, kinds):
            if kd == "swap":
                right[ci][0] = rng.choice([e for e in diff_pool if e != items[ci][0]])
            elif kd == "gone":
                right[ci][0] = None
            elif kd == "hue":
                right[ci][4] = ("hue", 0.5)
            elif kd == "mirror":
                right[ci][4] = ("mirror",) if is_asym(items[ci][0]) else ("rot", 180)
            else:
                right[ci][3] *= 1.45
        return Seg("diff", 18 + REVEAL + 1, dict(left=items, right=right, changes=changes, search=18))
    if kind == "zoom":
        target = rng.choice(TH["zoom"])
        cand = [e for e in TH["zoom"] if ename(e) != ename(target) and img_diff(e, None, target, None) >= 10]
        while True:  # jamais deux réponses avec le même nom (22/12 : « A FISH / B FISH »)
            others = distinct_sample(cand, 2, rng)
            if ename(others[0]) != ename(others[1]):
                break
        choices = [target] + others
        rng.shuffle(choices)
        al = np.asarray(pil(target).resize((64, 64)))[..., 3]
        ys_, xs_ = np.nonzero(al > 200)
        j = rng.randrange(len(xs_))
        cx, cy = 0.5 + (xs_[j] / 64 - 0.5) * 0.6, 0.5 + (ys_[j] / 64 - 0.5) * 0.6
        return Seg("zoom", 9 + REVEAL, dict(target=target, choices=choices, cx=cx, cy=cy, search=9))
    if kind == "count":
        target, decoy = rng.choice([p for p in TH["count"] if img_diff(p[0], None, p[1], None) >= 10] or TH["count"])
        n = rng.randint(7, 13)
        others = rng.randint(12, 18)
        items = []
        tries = 0
        while len(items) < n + others and tries < 4000:
            tries += 1
            x, y = rng.uniform(0.06, 0.94), rng.uniform(0.1, 0.9)
            if all((x - i[1]) ** 2 + ((y - i[2]) * 0.55) ** 2 > 0.006 for i in items):
                items.append([target if len(items) < n else decoy, x, y])
        n = sum(1 for i in items if i[0] == target)
        opts = sorted({n, n + rng.choice([1, 2]), n - rng.choice([1, 2])})
        return Seg("count", 11 + REVEAL, dict(target=target, items=items, n=n, opts=opts, search=11))
    raise ValueError(kind)


MINI_TITLE = {"shell": "WHERE IS THE {}?", "memory": "REMEMBER THE EMOJIS!", "shadow": "FIND THE CORRECT SHADOW",
              "pair": "FIND THE PAIR", "diff": "SPOT 3 DIFFERENCES", "zoom": "GUESS THE EMOJI", "count": "HOW MANY {}?"}


def levels_for(seed: int) -> int:
    """16/12 point stats : 36 niveaux (~10 min) = 25 % regardé contre 16-19 % pour 60 niveaux (17 min), vues comparables
    → toutes les longues en 36 niveaux à partir de la graine 5 (1-4 déjà publiées)."""
    return 60 if seed in (1, 2, 4) else 36


def build(seed: int = 1, levels: int | None = None, salt: int = 0, seen: set | None = None) -> list[Seg]:
    """seen : grilles des longues déjà publiées (doublons.grilles_vues) ; salt : autre tirage pour la même graine."""
    levels = levels or levels_for(seed)
    set_theme(seed)
    rng = random.Random(seed if not salt else seed * 1000003 + salt)
    if seed >= NEUF:
        from intrus import doublons
        if seen is None:
            seen = doublons.grilles_vues(seed)
        strict = set(doublons.grilles_vues(seed, recentes=True))
    else:
        seen = strict = None
    order = ["shell", "memory", "shadow", "pair", "diff", "zoom", "count"]
    if TH.get("glyphes"):
        order = ["shell", "math", "next", "missing", "count", "memory", "pair"]
    minis = order[:]
    rng.shuffle(minis)
    # le bonneteau (pic de « plus revus ») revient 3 fois : 2e, 7e et 12e mini-jeu
    rest = [m for m in minis if m != "shell"] * 2
    rng.shuffle(rest)
    if seed >= MINI_TARDIF:
        i = next(i for i, m in enumerate(rest) if m in MINIS_COURTS)
        rest[0], rest[i] = rest[i], rest[0]
    seq = rest[:1] + ["shell"] + rest[1:5] + ["shell"] + rest[5:9] + ["shell"] + rest[9:]
    direct = seed >= DEBUT_DIRECT
    segs = [] if direct else [Seg("intro", 11.0), Seg("chapter", 3.0, dict(name="EASY", sub=f"LEVELS 1-{levels // 4}"))]
    recent: list = []
    used: dict = {}
    kcount = {}
    per = levels // 4
    for n in range(1, levels + 1):
        diff = ["EASY", "MEDIUM", "HARD", "IMPOSSIBLE"][min(3, (n - 1) // per)]
        if n > 1 and (n - 1) % per == 0:
            segs.append(Seg("chapter", 3.0, dict(name=diff, sub=f"LEVELS {n}-{min(levels, n + per - 1)}")))
        lv = make_level(n, diff, rng, recent, used, seen, strict)
        if seen is not None:
            strict.add(grid_key(lv.data["normal"], lv.data["odd"], lv.data["mut"]))
        for e in (lv.data["normal"], lv.data["odd"]):
            used[e] = used.get(e, 0) + 1
        recent = (recent + [lv.data["normal"], lv.data["odd"]])[-14:]
        if direct and n <= 3:
            lv.data["search"] = SEARCH_DEBUT; lv.dur = SEARCH_DEBUT + REVEAL
        if direct and n <= 2:
            lv.data["bandeau"] = n
        segs.append(lv)
        if n % 4 == (2 if direct and seed < MINI_TARDIF else 0) and n < levels and seq:
            kind = seq.pop(0)
            k = kcount.get(kind, 0); kcount[kind] = k + 1
            segs.append(make_mini(kind, k, rng))
    segs.append(Seg("outro", 12.0, dict(total=levels)))
    t = 0.0
    for i, s in enumerate(segs):
        s.t0 = t; s.bg = palette(i)
        t += s.dur
    return segs


def chapters(segs) -> list[tuple[float, str]]:
    out = [(0.0, "Intro")]
    if segs[0].kind == "level":  # début direct : les niveaux faciles commencent à 0:00
        last = max(s.data["n"] for s in segs if s.kind == "level" and s.data["diff"] == "EASY")
        out = [(0.0, f"Easy (Levels 1-{last})")]
    for s in segs:
        if s.kind == "chapter":
            out.append((s.t0, f"{s.data['name'].title()} ({s.data['sub'].title()})"))
    out.append((segs[-1].t0, "Your score"))
    return out


# ------------------------------------------------------------------ rendu des segments
def header(ctx, title_parts, left=None, right=None, size=68):
    rich(ctx, title_parts, W / 2, 92, size, outline=16)
    if left:
        pill(ctx, left, 40, 92, (0.2, 0.18, 0.35), 34, align="l")
    if right:
        pill(ctx, right[0], W - 40, 92, right[1], 34, align="r")


_GRID_CACHE = {}


def grid_surface(seg: Seg):
    import cairo
    key = id(seg)
    if key not in _GRID_CACHE:
        _GRID_CACHE.clear()
        d = seg.data
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        cs, x0, y0 = grid_geom(d)
        for r in range(d["rows"]):
            for k in range(d["cols"]):
                i = r * d["cols"] + k
                name, mut = (d["odd"], d["mut"]) if i == d["idx"] else (d["normal"], None)
                put(c, name, x0 + (k + 0.5) * cs * d.get("ar", 1), y0 + (r + 0.5) * cs, cs * 0.86, mut, ar=d.get("ar", 1))
        _GRID_CACHE[key] = s
    return _GRID_CACHE[key]


def draw_level(ctx, seg: Seg, tl: float, total: int):
    d = seg.data
    search = d.get("search", SEARCH[d["diff"]])
    dx = (1 - ease(tl / SLIDE)) * W if tl < SLIDE and seg.t0 > 0 else 0  # la toute 1re image montre déjà la grille
    panel(ctx, dx)
    ctx.save(); ctx.translate(dx, 0); ctx.set_source_surface(grid_surface(seg), 0, 0); ctx.paint(); ctx.restore()
    rev = tl - search
    if rev < 0:
        titre = [("FIND ", (1, 1, 1)), (d["cherche"], YEL)] if d.get("cherche") else [
            ("FIND THE ", (1, 1, 1)), ("ODD", YEL), (" ONE OUT", (1, 1, 1))]
        header(ctx, titre,
               f"LEVEL {d['n']}/{total}", (d["diff"], DIFF_COL[d["diff"]]))
        timer_bar(ctx, 1 - tl / search, search - tl)
    else:
        a = ease(rev * 4)
        rrect(ctx, PX, PY, PW, PH, 38); ctx.set_source_rgba(0.12, 0.1, 0.2, 0.6 * a); ctx.fill()
        cs, x0, y0 = grid_geom(d)
        ox = x0 + (d["idx"] % d["cols"] + 0.5) * cs * d.get("ar", 1); oy = y0 + (d["idx"] // d["cols"] + 0.5) * cs
        z = 1 + (max(2.2, (300 if d.get("ar", 1) > 1 else 190) / cs) - 1) * back(rev * 3)
        m = ease(rev * 4)
        rz = cs * 0.62 * z + 14
        ox = ox + (min(max(ox, PX + rz), PX + PW - rz) - ox) * m
        oy = oy + (min(max(oy, PY + rz), PY + PH - rz) - oy) * m
        ctx.new_sub_path(); ctx.arc(ox, oy, cs * 0.5 * z, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.fill()
        put(ctx, d["odd"], ox, oy, cs * 0.86 * z, d["mut"])
        ring(ctx, ox, oy, cs * 0.62 * z, ease(rev * 2.5), rev, max(8, cs * 0.09))
        s = back(rev * 3)
        header(ctx, [("TIME'S ", (1, 1, 1)), ("UP!", (1, 0.35, 0.35))], f"LEVEL {d['n']}/{total}", (d["diff"], DIFF_COL[d["diff"]]),
               size=68 * (0.7 + 0.3 * s))
        text(ctx, "+1 POINT IF YOU FOUND IT!", W / 2, 985, 46, YEL, outline=10, alpha=a)


def draw_intro(ctx, tl, segs, total):
    # 0-4 s : aperçu rapide de 4 grilles de plus en plus dures ; 4-11 s : règles + mascotte
    if tl < 4.2:
        demo = [s for s in segs if s.kind == "level"]
        nl = len(demo)
        pick = [demo[2], demo[nl // 3], demo[(2 * nl) // 3], demo[-1]]
        i = min(3, int(tl / 1.05))
        panel(ctx)
        ctx.set_source_surface(grid_surface(pick[i]), 0, 0); ctx.paint()
        header(ctx, [("CAN YOU REACH ", (1, 1, 1)), (f"LEVEL {total}?", YEL)], f"LEVEL {pick[i].data['n']}",
               (pick[i].data["diff"], DIFF_COL[pick[i].data["diff"]]))
        pill(ctx, f"LEVEL {total} IS IMPOSSIBLE!", W / 2, 990, (0.95, 0.2, 0.3), 44)
        return
    t2 = tl - 4.2
    loupe(ctx, 330, 560, 150, tl)
    lines = [(f"{total} LEVELS, EASY TO IMPOSSIBLE", "🎯"), ("BEAT THE TIMER", "⏱"), ("1 ODD ONE = 1 POINT", "✅"), ("MINI-GAMES EVERY 4 LEVELS", "🎁")]
    rich(ctx, [("FIND THE ", (1, 1, 1)), ("ODD", YEL), (" ONE OUT", (1, 1, 1))], W / 2 + 120, 150, 92, outline=18,
         alpha=ease(t2 * 3))
    pill(ctx, TH["name"].upper() + " EDITION", W / 2 + 120, 265, TH["color"], 46)
    icons = TH["intro"]
    for k, (s, _) in enumerate(lines):
        a = ease((t2 - 0.5 - k * 0.6) * 3)
        if a <= 0:
            continue
        y = 420 + k * 130
        x = 700 + (1 - a) * 300
        rrect(ctx, x, y - 52, 1040, 104, 52); ctx.set_source_rgba(1, 1, 1, 0.95 * a); ctx.fill()
        put(ctx, icons[k], x + 60, y, 80, alpha=a)
        text(ctx, s, x + 130, y, 52, INK, alpha=a, align="l")
    if t2 > 4.6:
        text(ctx, "KEEP YOUR SCORE!", W / 2 + 120, 990, 60, YEL, outline=12, alpha=ease((t2 - 4.6) * 3))


def draw_chapter(ctx, seg, tl):
    d = seg.data
    col = DIFF_COL[d["name"]]
    s = back(tl * 2.5)
    out = ease((tl - seg.dur + 0.35) * 3)
    ctx.save(); ctx.translate(W / 2, H / 2 - 40); ctx.scale(s * (1 - out) + 0.001, s * (1 - out) + 0.001)
    rrect(ctx, -560, -170, 1120, 340, 60); ctx.set_source_rgb(*col); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(12); ctx.stroke()
    text(ctx, d["name"], 0, -30, 150, (1, 1, 1), outline=20)
    text(ctx, d["sub"], 0, 105, 56, INK)
    ctx.restore()
    loupe(ctx, W / 2 + 620, H / 2 + 230, 70, tl)


def draw_outro(ctx, seg, tl):
    total = seg.data["total"]
    loupe(ctx, 300, 600, 140, tl)
    rich(ctx, [("WHAT'S YOUR ", (1, 1, 1)), ("SCORE?", YEL)], W / 2 + 130, 170, 104, outline=20, alpha=ease(tl * 3))
    h1, h2 = round(total / 3), round(total * 2 / 3)  # 22/12 : à 36 niveaux, on affichait « 40-30 GENIUS »
    rows = [(f"{total - 5}-{total}", "EAGLE EYES 🦅", (0.3, 0.85, 0.4)), (f"{h2}-{total - 6}", "GENIUS", (1, 0.8, 0.15)),
            (f"{h1}-{h2 - 1}", "GOOD", (1, 0.5, 0.15)), (f"0-{h1 - 1}", "TRY AGAIN!", (0.95, 0.2, 0.3))]
    for k, (a_, b_, col) in enumerate(rows):
        a = ease((tl - 0.6 - k * 0.4) * 3)
        if a <= 0:
            continue
        y = 360 + k * 120
        rrect(ctx, 700, y - 48, 900, 96, 48); ctx.set_source_rgba(*col, a); ctx.fill()
        text(ctx, a_, 760, y, 54, (1, 1, 1), outline=8, alpha=a, align="l")
        text(ctx, b_.replace(" 🦅", ""), 1560, y, 54, (1, 1, 1), outline=8, alpha=a, align="r")
    if tl > 3:
        a = ease((tl - 3) * 2)
        y = 900 + 10 * math.sin(tl * 6)
        text(ctx, f"COMMENT YOUR SCORE OUT OF {total}!", W / 2 + 130, y, 62, YEL, outline=12, alpha=a)
    if tl > 5:
        pill(ctx, "SUBSCRIBE FOR A NEW QUIZ 🔔".replace(" 🔔", ""), W / 2 + 130, 1010, (0.95, 0.15, 0.2), 42)


def relaunch_pop(ctx, tl, msg, col=(0.2, 0.75, 0.35)):
    """Bandeau de relance en bas au centre (4 s) : « STILL HERE? TOP 10% », « COMMENT YOUR LEVEL »."""
    if not 0 <= tl <= 4:
        return
    a = ease(tl * 4) * (1 - ease((tl - 3.6) * 3))
    pill(ctx, msg, W / 2, 1040 + (1 - a) * 120, col, 40)


def bandeau_regles(ctx, k, total, tl):
    """Règles en une ligne sous la grille pendant les niveaux 1 et 2 (à la place de l'intro)."""
    parts = [[("ONE IS DIFFERENT.  " if TH.get("glyphes") else "ONE EMOJI IS DIFFERENT.  ", (1, 1, 1)), ("FIND IT BEFORE THE TIMER ENDS!", YEL)],
             [("1 FIND = 1 POINT.  ", (1, 1, 1)), (f"CAN YOU REACH LEVEL {total}?", YEL)]][k - 1]
    a = 1.0 if k == 1 else ease(tl * 4)
    rrect(ctx, W / 2 - 560, 1017, 1120, 56, 28); ctx.set_source_rgba(0.12, 0.1, 0.2, 0.88 * a); ctx.fill()
    rich(ctx, parts, W / 2, 1046, 36, outline=6, alpha=a)


def progress_bar(ctx, n, total):
    """Barre de progression permanente en bas des grilles (niveau n sur total)."""
    x0, w, y = PX + 260, PW - 520, PY - 22
    rrect(ctx, x0, y - 8, w, 16, 8); ctx.set_source_rgba(1, 1, 1, 0.4); ctx.fill()
    f = n / total
    col = DIFF_COL["EASY" if f <= 0.25 else "MEDIUM" if f <= 0.5 else "HARD" if f <= 0.75 else "IMPOSSIBLE"]
    rrect(ctx, x0, y - 8, max(16, w * f), 16, 8); ctx.set_source_rgb(*col); ctx.fill()


def subscribe_pop(ctx, tl):
    """Petit rappel « SUBSCRIBE » animé en bas à gauche (4 s)."""
    if not 0 <= tl <= 4:
        return
    a = ease(tl * 4) * (1 - ease((tl - 3.6) * 3))
    x = 40 - (1 - a) * 500
    rrect(ctx, x, 1010 - 42, 330, 84, 42); ctx.set_source_rgb(0.95, 0.12, 0.18); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(5); ctx.stroke()
    text(ctx, "SUBSCRIBE", x + 165, 1010, 44, (1, 1, 1), outline=6)


# --- mini-jeux
def cup(ctx, x, y, s):
    """Gobelet rouge renversé (dessin)."""
    ctx.save(); ctx.translate(x, y)
    ctx.move_to(-s * 0.42, s * 0.5); ctx.line_to(-s * 0.3, -s * 0.5); ctx.line_to(s * 0.3, -s * 0.5); ctx.line_to(s * 0.42, s * 0.5)
    ctx.close_path(); ctx.set_source_rgb(0.92, 0.22, 0.28); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.set_line_width(8); ctx.stroke()
    rrect(ctx, -s * 0.47, s * 0.38, s * 0.94, s * 0.16, s * 0.06); ctx.set_source_rgb(1, 0.9, 0.9); ctx.fill_preserve()
    ctx.set_source_rgb(*INK); ctx.stroke()
    ctx.move_to(-s * 0.18, -s * 0.3); ctx.line_to(-s * 0.24, s * 0.25); ctx.set_source_rgba(1, 1, 1, 0.5); ctx.set_line_width(s * 0.06); ctx.stroke()
    ctx.restore()


def draw_shell(ctx, seg, tl):
    d = seg.data
    xs = [W / 2 - 480, W / 2, W / 2 + 480]
    base_y, S = 620, 300
    panel(ctx)
    header(ctx, [("WHERE IS THE ", (1, 1, 1)), (ename(d["prize"]) + "?", YEL)], "MINI-GAME", ("SHELL GAME", (0.55, 0.35, 0.95)))
    # positions : pos[c] = emplacement du gobelet c ; le prix est sous le gobelet d["start"]
    t_sh = tl - 3.2
    pos = [0, 1, 2]
    moving = None
    for k, (a, b) in enumerate(d["swaps"]):
        st = k * d["sp"]
        if t_sh >= st + d["sp"]:
            ia, ib = pos.index(a), pos.index(b)
            pos[ia], pos[ib] = pos[ib], pos[ia]
        elif t_sh >= st:
            moving = (a, b, (t_sh - st) / d["sp"])
            break
    # gobelet -> emplacement
    loc = {c: float(pos.index(c)) for c in range(3)}
    lift = {c: 0.0 for c in range(3)}
    if moving:
        a, b, f = moving
        ca, cb = pos[a], pos[b]  # les gobelets aux emplacements a et b échangent
        f2 = 0.5 - 0.5 * math.cos(math.pi * f)
        loc[ca] = a + (b - a) * f2; loc[cb] = b + (a - b) * f2
        lift[ca] = -80 * math.sin(math.pi * f); lift[cb] = 80 * math.sin(math.pi * f)
    search_end = 3.2 + len(d["swaps"]) * d["sp"] + d["search"]
    prize_cup = d["start"]
    show_up = 0.0
    if tl < 2.6:
        show_up = min(1, tl / 0.4) if tl < 2.0 else 1 - min(1, (tl - 2.0) / 0.5)
    if tl > search_end:
        show_up = ease((tl - search_end) * 3)
    for c in range(3):
        x = xs[0] + (xs[2] - xs[0]) / 2 * loc[c]
        y = base_y + lift[c]
        if c == prize_cup and show_up > 0:
            put(ctx, d["prize"], x, base_y + 60, 170)
        cup(ctx, x, y - (230 * show_up if c == prize_cup else 0), S)
    if 3.2 + len(d["swaps"]) * d["sp"] <= tl:
        for k in range(3):
            pill(ctx, str(k + 1), xs[k], 860, (0.25, 0.22, 0.45), 44)
    if tl < 3.2:
        text(ctx, "WATCH CAREFULLY!", W / 2, 985, 52, YEL, outline=10)
    elif tl < search_end:
        se = 3.2 + len(d["swaps"]) * d["sp"]
        if tl >= se:
            timer_bar(ctx, 1 - (tl - se) / d["search"], d["search"] - (tl - se))
        else:
            text(ctx, "SHUFFLING...", W / 2, 985, 52, (1, 1, 1), outline=10)
    else:
        ans = pos.index(prize_cup) + 1
        check_mark(ctx, xs[pos.index(prize_cup)] + 150, 860, 44)
        text(ctx, f"CUP {ans}! +1 POINT", W / 2, 985, 52, YEL, outline=10)


def draw_memory(ctx, seg, tl):
    d = seg.data
    panel(ctx)
    cs = 230
    xs = [W / 2 - 300, W / 2, W / 2 + 300]
    ys = [400, 690]
    look = d["look"]
    ask_t = look + 1.0
    search_end = ask_t + d["search"]
    if tl < look:
        header(ctx, [("REMEMBER ", (1, 1, 1)), ("THE CARDS!" if TH.get("glyphes") else "THE EMOJIS!", YEL)], "MINI-GAME", ("MEMORY", (0.2, 0.7, 0.9)))
        timer_bar(ctx, 1 - tl / look, look - tl)
    else:
        header(ctx, [("WHERE WAS THE ", (1, 1, 1)), (ename(d["items"][d["ask"]]) + "?", YEL)], "MINI-GAME", ("MEMORY", (0.2, 0.7, 0.9)))
    for k in range(6):
        x, y = xs[k % 3], ys[k // 3]
        flip = 0.0
        if look <= tl < look + 0.5:
            flip = (tl - look) / 0.5
        elif tl >= look + 0.5:
            flip = 1.0
        if tl > search_end and k == d["ask"]:
            flip = 1 - ease((tl - search_end) * 3)
        sx = abs(math.cos(math.pi * flip))
        face = flip < 0.5
        ctx.save(); ctx.translate(x, y); ctx.scale(max(0.02, sx), 1)
        rrect(ctx, -cs / 2, -cs / 2 + 6, cs, cs, 30); ctx.set_source_rgba(0, 0, 0, 0.2); ctx.fill()
        rrect(ctx, -cs / 2, -cs / 2, cs, cs, 30)
        ctx.set_source_rgb(*((0.96, 0.97, 1) if face else (0.4, 0.3, 0.85))); ctx.fill_preserve()
        ctx.set_source_rgb(*INK); ctx.set_line_width(7); ctx.stroke()
        if face:
            put(ctx, d["items"][k], 0, 0, cs * 0.72)
        else:
            text(ctx, str(k + 1), 0, 0, 110, (1, 1, 1), outline=12)
        ctx.restore()
    if ask_t <= tl < search_end:
        put(ctx, d["items"][d["ask"]], W / 2 + 640, 545, 190)
        timer_bar(ctx, 1 - (tl - ask_t) / d["search"], d["search"] - (tl - ask_t))
    elif tl >= search_end:
        check_mark(ctx, xs[d["ask"] % 3] + 120, ys[d["ask"] // 3] - 110, 40)
        text(ctx, f"CARD {d['ask'] + 1}! +1 POINT", W / 2, 985, 52, YEL, outline=10)


def draw_shadow(ctx, seg, tl):
    d = seg.data
    panel(ctx)
    header(ctx, [("FIND THE CORRECT ", (1, 1, 1)), ("SHADOW", YEL)], "MINI-GAME", ("SHADOWS", (0.3, 0.3, 0.4)))
    put(ctx, d["target"], 450, 545, 400)
    search = d["search"]
    for k, (name, how) in enumerate(d["choices"]):
        x = 900 + k * 320
        rrect(ctx, x - 150, 370, 300, 340, 30); ctx.set_source_rgb(0.93, 0.94, 0.98); ctx.fill()
        mut = {"shadow": ("shadow",), "mirror_shadow": ("mirrorshadow",), "rotshadow": ("rotshadow",)}[how[0]]
        put(ctx, name, x, 540, 250, mut)
        pill(ctx, "ABC"[k], x, 770, (0.25, 0.22, 0.45), 44)
        if tl > search and name == d["target"] and how[0] == "shadow":
            check_mark(ctx, x + 125, 390, 44)
            rrect(ctx, x - 150, 370, 300, 340, 30); ctx.set_source_rgb(0.2, 0.8, 0.35); ctx.set_line_width(12); ctx.stroke()
    if tl < search:
        timer_bar(ctx, 1 - tl / search, search - tl)
    else:
        k = [i for i, c in enumerate(d["choices"]) if c[0] == d["target"] and c[1][0] == "shadow"][0]
        text(ctx, f"ANSWER {'ABC'[k]}! +1 POINT", W / 2, 985, 52, YEL, outline=10)


def draw_pair(ctx, seg, tl):
    d = seg.data
    panel(ctx)
    header(ctx, [("FIND THE ", (1, 1, 1)), ("PAIR", YEL)], "MINI-GAME", ("TWINS", (0.95, 0.45, 0.7)))
    cols, cs = 6, 230
    x0 = W / 2 - cols * cs / 2 + cs / 2
    search = d["search"]
    for k, name in enumerate(d["cells"]):
        x, y = x0 + (k % cols) * cs, 300 + (k // cols) * 245
        put(ctx, name, x, y, 190)
        if tl > search and name == d["dup"]:
            ring(ctx, x, y, 112, ease((tl - search) * 2.5), tl)
    if tl < search:
        timer_bar(ctx, 1 - tl / search, search - tl)
    else:
        text(ctx, "+1 POINT IF YOU FOUND THEM!", W / 2, 985, 52, YEL, outline=10)


def draw_diff(ctx, seg, tl):
    d = seg.data
    header(ctx, [("SPOT ", (1, 1, 1)), ("3 DIFFERENCES", YEL)], "MINI-GAME", ("DIFFERENCES", (0.1, 0.65, 0.55)))
    pw, ph = 860, 740
    boxes = [(W / 2 - pw - 15, 180), (W / 2 + 15, 180)]
    search = d["search"]
    for side, (bx, by) in enumerate(boxes):
        panel(ctx, 0, bx, by, pw, ph)
        for i, item in enumerate(d["left"] if side == 0 else d["right"]):
            name = item[0]
            if name is None:
                continue
            mut = item[4] if side == 1 else None
            put(ctx, name, bx + item[1] * pw, by + item[2] * ph, 140 * item[3], mut)
    if tl < search:
        timer_bar(ctx, 1 - tl / search, search - tl)
    else:
        for j, ci in enumerate(d["changes"]):
            it = d["left"][ci]
            p = ease((tl - search - j * 0.35) * 2.5)
            if p > 0:
                for bx, by in boxes:
                    ring(ctx, bx + it[1] * pw, by + it[2] * ph, 105, p, tl, 10)
        text(ctx, "+1 POINT PER DIFFERENCE!", W / 2, 985, 52, YEL, outline=10)


def draw_zoom(ctx, seg, tl):
    d = seg.data
    panel(ctx)
    header(ctx, [("GUESS THE ", (1, 1, 1)), ("EMOJI", YEL)], "MINI-GAME", ("ZOOM", (0.95, 0.55, 0.1)))
    search = d["search"]
    fr = 0.22 + 0.55 * min(1, tl / search) ** 2 if tl < search else 1.0
    box = 560
    bx, by = W / 2 - 440, 555
    rrect(ctx, bx - box / 2, by - box / 2, box, box, 30); ctx.set_source_rgb(0.95, 0.96, 1); ctx.fill()
    if tl < search:
        from PIL import Image
        key = ("zoom", d["target"], round(fr, 3), d["cx"], d["cy"])
        if key not in _SURF:
            img = mutate(pil(d["target"]), ("crop", (d["cx"], d["cy"], fr))).resize((box - 20, box - 20), Image.LANCZOS)
            _SURF.clear() if len(_SURF) > 4000 else None
            _SURF[key] = surf_of(img)
        s = _SURF[key]
        ctx.save(); rrect(ctx, bx - box / 2 + 10, by - box / 2 + 10, box - 20, box - 20, 24); ctx.clip()
        ctx.set_source_surface(s, bx - s.get_width() / 2, by - s.get_height() / 2); ctx.paint(); ctx.restore()
    else:
        put(ctx, d["target"], bx, by, box * 0.85 * (0.8 + 0.2 * back((tl - search) * 3)))
    for k, name in enumerate(d["choices"]):
        y = 360 + k * 190
        ok = tl > search and name == d["target"]
        rrect(ctx, W / 2 + 40, y - 70, 690, 140, 70)
        ctx.set_source_rgb(*((0.2, 0.8, 0.35) if ok else (0.25, 0.22, 0.45))); ctx.fill()
        text(ctx, f"{'ABC'[k]}   {ename(name)}", W / 2 + 100, y, 58, (1, 1, 1), outline=8, align="l")
    if tl < search:
        timer_bar(ctx, 1 - tl / search, search - tl)
    else:
        text(ctx, "+1 POINT IF YOU GOT IT!", W / 2, 985, 52, YEL, outline=10)


def draw_count(ctx, seg, tl):
    d = seg.data
    panel(ctx)
    header(ctx, [("HOW MANY ", (1, 1, 1)), (plural(ename(d["target"])) + "?", YEL)], "MINI-GAME", ("COUNT", (0.85, 0.3, 0.6)))
    search = d["search"]
    pw = 1080
    for i, (name, x, y) in enumerate(d["items"]):
        put(ctx, name, PX + 20 + x * pw, PY + y * PH, 104)
    k_on = 0
    if tl > search:
        tt = tl - search
        for i, (name, x, y) in enumerate(d["items"]):
            if name == d["target"]:
                k_on += 1
                if tt > k_on * 0.12:
                    check_mark(ctx, PX + 20 + x * pw + 35, PY + y * PH - 35, 20)
    for k, o in enumerate(d["opts"]):
        y = 330 + k * 190
        ok = tl > search and o == d["n"]
        rrect(ctx, 1330, y - 70, 340, 140, 70); ctx.set_source_rgb(*((0.2, 0.8, 0.35) if ok else (0.25, 0.22, 0.45))); ctx.fill()
        text(ctx, f"{'ABC'[k]}   {o}", 1500, y, 66, (1, 1, 1), outline=8)
    if tl < search:
        timer_bar(ctx, 1 - tl / search, search - tl)
    else:
        text(ctx, f"{d['n']}! +1 POINT", W / 2, 985, 52, YEL, outline=10)


def draw_qcm(ctx, seg, tl):
    """Calcul ou suite de nombres : la question en grand, trois réponses."""
    d = seg.data
    panel(ctx)
    header(ctx, [(d["titre"][0], (1, 1, 1)), (d["titre"][1], YEL)], "MINI-GAME", (d["etiquette"], (0.95, 0.4, 0.1)))
    fini = tl > d["search"]
    text(ctx, d["q"].replace("?", str(d["rep"])) if fini else d["q"], W / 2, 420, 170 if len(d["q"]) < 15 else 130, (0.16, 0.12, 0.42))
    for k, o in enumerate(d["opts"]):
        x = W / 2 + (k - 1) * 470
        ok = fini and o == d["rep"]
        rrect(ctx, x - 200, 690, 400, 150, 75); ctx.set_source_rgb(*((0.2, 0.8, 0.35) if ok else (0.25, 0.22, 0.45))); ctx.fill()
        text(ctx, f"{'ABC'[k]}   {o}", x, 765, 76, (1, 1, 1), outline=8)
        if ok:
            check_mark(ctx, x + 190, 700, 40)
    if not fini:
        timer_bar(ctx, 1 - tl / d["search"], d["search"] - tl)
    else:
        text(ctx, "+1 POINT IF YOU GOT IT!", W / 2, 985, 52, YEL, outline=10)


def draw_missing(ctx, seg, tl):
    d = seg.data
    panel(ctx)
    header(ctx, [(f"WHICH {d['mot']} IS ", (1, 1, 1)), ("MISSING?", YEL)], f"{d['bornes'][0]} TO {d['bornes'][1]}", ("MISSING", (0.85, 0.3, 0.6)))
    rev = tl - d["search"]
    for name, x, y in d["items"]:
        put(ctx, name, PX + 40 + x * (PW - 80), PY + 20 + y * (PH - 40), 118, alpha=1 if rev < 0 else 0.18)
    if rev < 0:
        timer_bar(ctx, 1 - tl / d["search"], -rev)
    else:
        put(ctx, d["manque"], W / 2, PY + PH / 2, 360 * (0.7 + 0.3 * back(rev * 3)))
        ring(ctx, W / 2, PY + PH / 2, 270, ease(rev * 2.5), rev, 16)
        text(ctx, "+1 POINT IF YOU GOT IT!", W / 2, 985, 52, YEL, outline=10)


def shadow_mut_fix():
    """Mutations d'ombre composées (miroir/rotation + ombre)."""
    orig = mutate

    def m2(img, mut):
        if mut and mut[0] == "mirrorshadow":
            return orig(orig(img, ("mirror",)), ("shadow",))
        if mut and mut[0] == "rotshadow":
            return orig(orig(img, ("rot", 35)), ("shadow",))
        return orig(img, mut)
    return m2


mutate = shadow_mut_fix()

DRAW = {"shell": draw_shell, "memory": draw_memory, "shadow": draw_shadow, "pair": draw_pair, "diff": draw_diff,
        "zoom": draw_zoom, "count": draw_count, "math": draw_qcm, "next": draw_qcm, "missing": draw_missing}


def draw_frame(ctx, segs, t, total):
    i = max(j for j, s in enumerate(segs) if s.t0 <= t)
    seg = segs[i]
    tl = t - seg.t0
    background(ctx, seg.bg, t)
    if seg.kind == "level":
        draw_level(ctx, seg, tl, total)
    elif seg.kind == "intro":
        draw_intro(ctx, tl, segs, total)
    elif seg.kind == "chapter":
        draw_chapter(ctx, seg, tl)
    elif seg.kind == "outro":
        draw_outro(ctx, seg, tl)
    else:
        if tl < SLIDE:
            ctx.save(); ctx.translate((1 - ease(tl / SLIDE)) * W, 0)
            DRAW[seg.kind](ctx, seg, tl); ctx.restore()
        else:
            DRAW[seg.kind](ctx, seg, tl)
    if seg.kind == "level":
        progress_bar(ctx, seg.data["n"], total)
        if seg.data.get("bandeau"):
            bandeau_regles(ctx, seg.data["bandeau"], total, tl)
    # rappels « SUBSCRIBE » : au 2e niveau et vers la moitié ; relances (14/12) au 1er quart et aux 2/3
    for s in segs:
        if s.kind == "level" and s.data["n"] in (3, total // 2 + 1):
            subscribe_pop(ctx, t - s.t0 - 1.0)
        if s.kind == "level" and s.data["n"] == total // 4 + 2:
            # 23/12 : question à laquelle on peut répondre tout de suite (0 commentaire sur Ocean, Cupcake et Snowflake)
            relaunch_pop(ctx, t - s.t0 - 1.0, f"HOW MANY SO FAR? COMMENT YOUR SCORE OUT OF {s.data['n'] - 1}!", (0.25, 0.45, 0.95))
        if s.kind == "level" and s.data["n"] == (2 * total) // 3:
            relaunch_pop(ctx, t - s.t0 - 1.0, "STILL HERE? YOU'RE IN THE TOP 10%!")


def render(segs, out: Path, t_from=0.0, t_to=None):
    import cairo
    total = max(s.data["n"] for s in segs if s.kind == "level")
    end = segs[-1].t0 + segs[-1].dur
    t_to = min(end, t_to or end)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    tmp = out.with_suffix(".video.mp4")
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(tmp)],
        stdin=subprocess.PIPE)
    for fi in range(int(t_from * FPS), int(t_to * FPS)):
        draw_frame(ctx, segs, fi / FPS, total)
        surf.flush()
        proc.stdin.write(surf.get_data())
    proc.stdin.close(); proc.wait()
    return tmp


# ------------------------------------------------------------------ son
def _env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def tone(f, dur, amp, d=0.3, harm=(1, 0.3, 0.1)):
    t = np.arange(int(SR * dur)) / SR
    w = sum(h * np.sin(2 * np.pi * f * (k + 1) * t) for k, h in enumerate(harm))
    return (w * _env(len(t), 0.004, d) * amp).astype(np.float32)


def tick(f=1800, amp=0.25):
    return tone(f, 0.05, amp, 0.012, (1,))


def ding(amp=0.3):
    out = np.zeros(int(SR * 1.0), np.float32)
    for j, f in enumerate([783.99, 1046.5, 1318.5]):
        s = tone(f, 0.8, amp, 0.35)
        out[int(j * 0.07 * SR):int(j * 0.07 * SR) + len(s)] += s
    return out


def whoosh(amp=0.2, dur=0.35):
    n = int(SR * dur)
    x = np.random.default_rng(3).uniform(-1, 1, n).astype(np.float32)
    x = np.convolve(x, np.ones(10) / 10, mode="same")
    return x * np.sin(np.pi * np.arange(n) / n) * amp * 3


def pop(amp=0.3):
    t = np.arange(int(SR * 0.12)) / SR
    f = 600 + 900 * t / t[-1]
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * amp).astype(np.float32)


def fanfare(amp=0.25):
    out = np.zeros(int(SR * 1.6), np.float32)
    for j, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        s = tone(f, 1.2, amp, 0.5)
        out[int(j * 0.1 * SR):int(j * 0.1 * SR) + len(s)] += s
    return out


MELODIES = [[0, 2, 4, 7, 4, 2, 9, 7], [0, 4, 7, 4, 9, 7, 4, 2], [7, 4, 0, 4, 2, 4, 7, 12], [0, 7, 4, 7, 2, 9, 7, 4],
            [12, 9, 7, 4, 7, 4, 2, 0], [0, 0, 7, 7, 9, 9, 7, 4], [4, 7, 12, 7, 4, 2, 0, 2]]
TIMBRES = [(1, 0.3, 0.1), (1, 0.0, 0.35, 0.0, 0.1), (1, 0.6, 0.0, 0.2), (1, 0.15), (1, 0.45, 0.3, 0.15, 0.08)]
PROGS = [[[0, 5, 3, 4], [0, 3, 4, 5], [5, 3, 0, 4]], [[0, 4, 5, 3], [5, 4, 3, 4], [0, 5, 0, 4]],
         [[0, 3, 0, 4], [5, 0, 3, 4], [3, 4, 0, 5]], [[3, 0, 4, 5], [0, 4, 3, 0], [5, 4, 0, 3]]]
DEGRES = {0: 0, 3: 5, 4: 7, 5: 9}  # I, IV, V, vi en demi-tons


def music_params(seed: int) -> dict:
    """22/12 : tempo, tonalité, mélodie, accords, timbre et rythme propres à chaque longue (avant : le même morceau partout)."""
    if seed < NEUF:
        return dict(v=1)
    return dict(v=2, bpm=[96, 112, 104, 120, 90, 108, 116, 100][seed % 8], key=(seed * 5) % 12, mel=seed % 7,
                tim=seed % 5, prog=seed % 4, perc=seed % 3)


def music(total_s: float, seed: int) -> np.ndarray:
    """Fond musical doux, en boucle de 8 mesures, change de tonalité à chaque chapitre (~4 min ; ~2 min 30 depuis la graine 10)."""
    mp = music_params(seed)
    n = int(SR * total_s)
    buf = np.zeros(n, np.float32)
    v2 = mp["v"] == 2
    beat = 60 / (mp["bpm"] if v2 else 104)
    base = 220 * 2 ** ((mp["key"] - 6) / 12) if v2 else 220
    mel = MELODIES[mp["mel"]] if v2 else MELODIES[0]
    harm = TIMBRES[mp["tim"]] if v2 else (1, 0.3, 0.1)
    progs = PROGS[mp["prog"]] if v2 else PROGS[0]
    t = 0.0
    b = 0
    pad_cache = {}
    note_cache = {}
    while t < total_s:
        sect = int(t // (150 if v2 else 240))
        key = base * 2 ** ([0, 2, -3, 5, 0][sect % 5] / 12)
        root = progs[sect % 3][(b // 8) % 4]
        shift = DEGRES[root] if v2 else [0, 5, 3, 4, 9][root % 5]
        i = int(t * SR)
        # version 2 : la mélodie est jouée une mesure sur deux à l'endroit puis à l'envers, avec un silence qui la fait respirer
        m = mel if not v2 or (b // 8) % 2 == 0 else mel[::-1]
        deg = m[b % 8]
        if v2 and root == 5:  # accord mineur : gamme pentatonique mineure, pour rester dans la tonalité
            deg = {2: 3, 4: 5, 9: 10}.get(deg, deg)
        deg += shift
        if not (v2 and b % 16 == 15):
            f = key * 2 ** (deg / 12) * 2
            if deg not in note_cache or note_cache[deg][0] != f:
                note_cache[deg] = (f, tone(f, 0.4, 0.06, 0.18, harm))
            s = note_cache[deg][1]
            j = min(n, i + len(s)); buf[i:j] += s[: j - i]
        hit = b % 2 == 0 if not v2 else [b % 2 == 0, b % 8 in (0, 3, 6), b % 4 == 0][mp["perc"]]
        if hit:  # petite percu douce
            k = tone(70, 0.18, 0.12, 0.06, (1,))
            j = min(n, i + len(k)); buf[i:j] += k[: j - i]
        if b % 8 == 0:
            fk = round(key * 2 ** (shift / 12), 2)
            if fk not in pad_cache:
                pad_cache[fk] = (tone(fk, beat * 8, 0.05, 2.5, (1, 0.5, 0.25)) + tone(fk * 1.5, beat * 8, 0.03, 2.5, (1, 0.3)))
            s = pad_cache[fk]
            j = min(n, i + len(s)); buf[i:j] += s[: j - i]
        t += beat / 2
        b += 1
    return buf


def build_audio(segs, path: Path, seed: int, t_from=0.0, t_to=None):
    end = segs[-1].t0 + segs[-1].dur
    t_to = min(end, t_to or end)
    total = t_to - t_from
    buf = music(total + 0.5, seed)

    def add(sig, t0):
        t0 -= t_from
        if t0 < 0 or t0 >= total:
            return
        i = int(t0 * SR); j = min(len(buf), i + len(sig)); buf[i:j] += sig[: j - i]

    for s in segs:
        add(whoosh(), s.t0)
        if s.kind == "level":
            search = s.data.get("search", SEARCH[s.data["diff"]])
            for k in range(int(search)):
                add(tick(2300 if search - k <= 3 else 1800), s.t0 + k)
            add(ding(), s.t0 + search)
            add(pop(), s.t0 + search + 0.1)
        elif s.kind == "chapter":
            add(fanfare(), s.t0 + 0.1)
        elif s.kind == "outro":
            add(fanfare(0.3), s.t0 + 0.2)
        elif s.kind in DRAW:
            d = s.data
            if s.kind == "shell":
                for k in range(len(d["swaps"])):
                    add(whoosh(0.12, d["sp"]), s.t0 + 3.2 + k * d["sp"])
                st = s.t0 + 3.2 + len(d["swaps"]) * d["sp"]
            elif s.kind == "memory":
                for k in range(int(d["look"])):
                    add(tick(), s.t0 + k)
                add(pop(), s.t0 + d["look"])
                st = s.t0 + d["look"] + 1.0
            else:
                st = s.t0
            for k in range(int(d["search"])):
                add(tick(2300 if d["search"] - k <= 3 else 1800), st + k)
            add(ding(), st + d["search"])
    buf /= max(1.0, np.abs(buf).max() / 0.9)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((buf * 32767).astype(np.int16).tobytes())


# ------------------------------------------------------------------ miniature
def thumb_choice(seed: int) -> tuple[str, str, str]:
    """(mot, emoji normal, intrus) de la miniature."""
    th = themes_longue.for_seed(seed)
    # sans liste "thumbs", on complète avec les paires du thème (22/12 : Sweets #2 reprenait la miniature DONUT de Sweets)
    opts = th.get("thumbs") or [th["thumb"]] + [
        (ename(p[0]), p[0], p[1]) for p in th["pairs"]["EASY"] + th["pairs"]["MEDIUM"] + [(b, a) for a, b in th["pairs"]["EASY"]]
        if p[0] != th["thumb"][1] and len(ename(p[0])) <= 10]
    if seed >= NEUF:  # jamais un mot déjà utilisé par une longue publiée
        from intrus import doublons
        pris = {f["mot"] for f in doublons.charger() if f["seed"] < seed}
        opts = [o for o in opts if o[0] not in pris] or opts
        return opts[0]
    return opts[(themes_longue.round_of(seed) - 1) % len(opts)]


def thumbnail(out: Path, seed: int = 1, word: str | None = None, normal=None, odds=None, salt: int = 0):
    """Miniature 1280x720 façon gagnants : bandeau « FIND THE ODD X » + grille 3x8 où 2 intrus se voient."""
    import cairo
    th = themes_longue.for_seed(seed)
    if word is None:
        word, normal, other = thumb_choice(seed)
        odds = ((other, None), (normal, ("hue", 0.5)))
    Wt, Ht = 1280, 720
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, Wt, Ht)
    ctx = cairo.Context(s)
    # 17/12 : fond différent à chaque longue (sinon 2 éditions du même thème se ressemblent en suggestion)
    import colorsys
    h, l, sat = colorsys.rgb_to_hls(*th["color"])
    h = (h + 0.11 * (themes_longue.round_of(seed) - 1) + 0.23 * salt) % 1  # salt : autre couleur si trop proche d'une autre
    ctx.set_source_rgb(*colorsys.hls_to_rgb(h, min(0.55, max(0.38, l)), max(0.6, sat))); ctx.paint()
    rich(ctx, [("FIND THE ODD ", (1, 1, 1)), (word, YEL)], Wt / 2, 70,
         84 * min(1.0, 20 / len("FIND THE ODD " + word)), outline=14)
    rrect(ctx, 30, 140, Wt - 60, Ht - 165, 30); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    cols, rows = 8, 3
    cs = min((Wt - 100) / cols, (Ht - 200) / rows)
    x0 = Wt / 2 - cols * cs / 2; y0 = 140 + (Ht - 165 - rows * cs) / 2
    # 22/12 : intrus placés ailleurs à chaque longue (ils étaient toujours aux deux mêmes cases)
    rng = random.Random(seed * 7919 + salt)
    c1, c2 = rng.sample(range(1, cols - 1), 2)
    r1, r2 = rng.sample(range(rows), 2)
    spots = {(c1, r1): odds[0], (c2, r2): odds[1]}
    for r in range(rows):
        for c in range(cols):
            name, mut = spots.get((c, r), (normal, None))
            put(ctx, name, x0 + (c + 0.5) * cs, y0 + (r + 0.5) * cs, cs * 0.92, mut)
    # 17/12 : retour à la miniature des gagnants (bandeau + grille, aucun intrus montré, pas de « 99% FAIL »)
    s.write_to_png(str(out))
    return out


# ------------------------------------------------------------------ assemblage
def describe(segs) -> dict:
    return {"duration": round(segs[-1].t0 + segs[-1].dur, 1),
            "chapters": [(round(t), c) for t, c in chapters(segs)],
            "segments": [{"t0": round(s.t0, 1), "kind": s.kind, **({k: v for k, v in s.data.items()
                                                                   if k in ("n", "diff", "normal", "odd", "mut", "how")})}
                         for s in segs]}


def produce(segs, out: Path, seed: int, t_from=0.0, t_to=None) -> Path:
    vid = render(segs, out, t_from, t_to)
    wav = out.with_suffix(".wav")
    build_audio(segs, wav, seed, t_from, t_to)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-c:v", "copy",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", str(out)], check=True)
    vid.unlink(); wav.unlink()
    out.with_suffix(".json").write_text(json.dumps(describe(segs), indent=1, ensure_ascii=False))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--levels", type=int, default=None)
    ap.add_argument("--out", type=Path, default=Path("out/longue/longue.mp4"))
    ap.add_argument("--preview", type=float, help="ne rendre que les N premières secondes")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--only-mini", action="store_true", help="aperçu : tous les mini-jeux à la suite")
    a = ap.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    segs = build(a.seed, a.levels)
    if a.only_mini:
        keep = [s for s in segs if s.kind in DRAW]
        seen, mini = set(), []
        for s in keep:
            if s.kind not in seen:
                seen.add(s.kind); mini.append(s)
        t = 0.0
        for s in mini:
            s.t0 = t; t += s.dur
        segs_r = mini
        total_lv = a.levels or levels_for(a.seed)
        # draw_frame a besoin du nombre total de niveaux : on ajoute un niveau factice hors du temps
        dummy = [s for s in segs if s.kind == "level"][0]
        dummy.t0 = t + 999
        produce(segs_r + [dummy], a.out, a.seed, 0, t)
    else:
        produce(segs, a.out, a.seed, a.start, (a.start + a.preview) if a.preview else None)
    thumbnail(a.out.with_suffix(".miniature.png"), a.seed)
    print(json.dumps({"duration": round(segs[-1].t0 + segs[-1].dur, 1), "chapters": chapters(segs)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
