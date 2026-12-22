"""3e chaîne — Short « Find the odd one out » : 5 niveaux de plus en plus durs, chrono, révélation.

Tout est dessiné au code (intrus/objets.py) + sons synthétisés : 0 crédit voix, 0 IA générative.
Chaque épisode tire 5 objets, couleurs, différences et positions au hasard (graine) : jamais
deux fois la même grille.

Usage :
  python -m intrus.short --episode 1 --seed 7 --out out/intrus.mp4
"""

from __future__ import annotations

import argparse
import json
import math
import random
import subprocess
import wave
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np

from intrus.objets import NOEL, OBJETS, TOUS, hsv, make_pair, rrect

W, H = 1080, 1920
FPS = 30
SR = 48000
FONT = "Inter"
GRID_TOP, GRID_BOT = 320, 1390
GRID_W, GRID_CX = 880, 500  # à gauche des boutons YouTube (like, commentaires)
# (colonnes, lignes, difficulté, secondes de recherche, étiquette)
# (colonnes, lignes, difficulté, secondes de recherche, « % qui réussissent »)
# V2 (02/12, d'après les Shorts concurrents qui marchent) : ~20 s au total, niveau 1 évident (couleur)
# pour accrocher tout de suite, difficulté qui monte vite, puis boucle sur la grille du niveau 1.
LEVELS = [(3, 4, 0, 2.5, "90%"), (5, 7, 1, 3.0, "50%"), (6, 9, 2, 3.2, "20%"),
          (7, 10, 2, 3.4, "5%"), (8, 12, 3, 3.8, "1%")]
REVEAL, SWIPE, END = 0.8, 0.2, 1.6


@dataclass
class Level:
    obj: str
    cols: int
    rows: int
    diff: int
    secs: float
    label: str
    normal: dict
    odd: dict
    diff_name: str
    odd_index: int
    bg: tuple
    t0: float = 0.0
    tile: str = "white"


@dataclass
class Episode:
    number: int
    seed: int
    levels: list = field(default_factory=list)
    total: float = 0.0
    theme: str = ""
    style: int = 0
    look: dict = field(default_factory=dict)  # présentation tirée au sort (voir LOOK), enregistrée dans l'historique


def build(number: int, seed: int, avoid: list[str] | None = None, theme: str = "",
          prefer_not: list[str] | None = None, past: list[dict] | None = None) -> Episode:
    """theme="noel" : les 5 niveaux utilisent les 5 objets de Noël (édition de décembre).
    past = épisodes de l'historique : le format emoji évite leurs emojis et leur présentation."""
    rng = random.Random(seed)
    if theme not in ("noel", "classic"):
        return build_emoji(number, seed, past)
    source = NOEL if theme == "noel" else OBJETS
    pool = [n for n in source if n not in (avoid or [])]
    if len(pool) < len(LEVELS):
        pool = list(source)
    fresh = [n for n in pool if n not in (prefer_not or [])]
    rng.shuffle(fresh)
    rest = [n for n in pool if n not in fresh]
    rng.shuffle(rest)
    k = min(len(fresh), len(LEVELS) - 2)  # au moins 2 objets repris, pour mélanger les groupes
    objs = fresh[:k] + rest[:len(LEVELS) - k]
    if len(objs) < len(LEVELS):
        objs += rng.sample([n for n in pool if n not in objs], len(LEVELS) - len(objs))
    rng.shuffle(objs)
    hue0 = rng.random()
    ep = Episode(number, seed, theme=theme)
    t = 0.0
    for i, ((c, r, d, secs, lab), name) in enumerate(zip(LEVELS, objs)):
        normal, odd, dn = make_pair(name, d, rng)
        bg = hsv((hue0 + i * 0.17) % 1, 0.45, 0.95)
        lv = Level(name, c, r, d, secs, lab, normal, odd, dn, rng.randrange(c * r), bg, t)
        ep.levels.append(lv)
        t += secs + REVEAL + SWIPE
    ep.total = t + END
    return ep


# 21/12 : les Shorts tournaient depuis le 01/12 sur les 11 mêmes objets dessinés, même fond, même musique, même
# description : 47 vidéos presque identiques (« ont continué » 75 % → 60 %, beaucoup de Shorts à quelques centaines
# de vues, YouTube les traite comme du contenu répétitif). Désormais chaque Short prend 5 emojis 3D (Fluent, 200
# images, intrus/emojis) jamais vus dans les ~20 derniers Shorts, un décor, une palette et une musique tirés au sort.
EMO_DIFF = ["EASY", "MEDIUM", "HARD", "IMPOSSIBLE"]
EMO_EXCLUDE = {"LICENSE"}


MIN_VISIBLE = 0.13  # part de la case nettement différente du blanc ; en dessous (enveloppe, clé plate, nuage) = trop pâle


def visible_share(name: str) -> float:
    from PIL import Image
    from intrus.longue import pil
    a = np.asarray(pil(name).resize((64, 64), Image.LANCZOS)).astype(float)
    al = a[..., 3:] / 255
    return float(((255 - (a[..., :3] * al + 255 * (1 - al))).max(-1) > 60).mean())


@lru_cache(maxsize=1)
def _pool() -> tuple[str, ...]:
    from intrus.longue import EMO_DIR
    return tuple(e for e in sorted(p.stem for p in EMO_DIR.glob("*.png")) if e not in EMO_EXCLUDE
                 and visible_share(e) >= MIN_VISIBLE)


def emoji_pool() -> list[str]:
    return list(_pool())


def emoji_mut(name: str, d: int, rng: random.Random):
    from intrus import longue as L
    if d == 0:  # accroche : autre couleur franche, ou tête en bas
        return rng.choice([("hue", rng.choice([0.33, 0.5, 0.66]))] * 3 + [("rot", 180)])
    if d == 1:
        return rng.choice([("hue", rng.choice([0.2, 0.8])), ("rot", 90), ("mirror",) if L.is_asym(name) else ("rot", -90)])
    if d == 2:
        return rng.choice([("hue", rng.choice([0.12, 0.88])), ("rot", rng.choice([30, -30])),
                           ("mirror",) if L.is_asym(name) else ("rot", 35)])
    return rng.choice([("hue", rng.choice([0.08, 0.92])), ("rot", rng.choice([18, -18])), ("scale", 0.84),
                       ("mirror",) if L.is_asym(name) else ("rot", 20)])


# 22/12 (Bryan : « attention aux possibles doublons ») : changer les emojis ne suffisait pas, la 1re image gardait
# toujours la même mise en page (même titre, grille 3x4, cases blanches, barre de temps). Chaque élément ci-dessous
# est tiré parmi ceux que les derniers Shorts n'ont PAS utilisés, puis intrus/anti_doublon.py vérifie le résultat.
PLANS = [  # grilles des 5 niveaux (colonnes, lignes)
    [(3, 4), (5, 7), (6, 9), (7, 10), (8, 12)],
    [(4, 5), (5, 6), (6, 8), (8, 10), (9, 12)],
    [(2, 3), (4, 6), (6, 7), (7, 9), (8, 11)],
    [(3, 3), (4, 5), (5, 8), (7, 9), (9, 11)],
    [(4, 4), (5, 5), (7, 8), (8, 9), (9, 12)],
]
HEADS = ["FIND THE ODD ONE", "SPOT THE ODD ONE", "WHICH ONE IS ODD?", "ONE IS DIFFERENT", "FIND THE ODD EMOJI",
         "SPOT THE IMPOSTOR"]
SUBS = ["ONLY 1% FIND ALL 5", "CAN YOU BEAT LEVEL 5?", "LEVEL 5 IS IMPOSSIBLE", "99% FAIL LEVEL 5",
        "HOW FAR CAN YOU GO?", "TEST YOUR EYES"]
TILES = ["white", "round", "border", "soft", "panel"]
TIMERS = ["bar", "ring", "blocks"]
BANDS = ["outline", "band", "pill"]
ENDS = [("COMMENT", "YOUR LEVEL"), ("WHICH LEVEL", "STOPPED YOU?"), ("HOW FAR", "DID YOU GET?"), ("LEVEL 5?", "TELL ME BELOW")]
PATTERNS = ["dots", "stripes", "checks", "rings", "plain_glow"]
PROGS = [[0, 3, 4, 2], [0, 2, 3, 4], [0, 4, 3, 1], [0, 1, 3, 2], [0, 3, 1, 4]]
TEMPOS = [100, 110, 118, 126]
BASES = [220.0, 246.94, 261.63, 293.66, 329.63]
PATTS = [[0, 2, 4, 2, 5, 4, 2, 4], [0, 4, 2, 5, 4, 7, 5, 2], [0, 1, 2, 4, 5, 4, 2, 1]]
LOOK = {"plan": len(PLANS), "head": len(HEADS), "sub": len(SUBS), "tile": len(TILES), "timer": len(TIMERS),
        "band": len(BANDS), "end": len(ENDS), "style": len(PATTERNS), "prog": len(PROGS), "tempo": len(TEMPOS),
        "base": len(BASES), "patt": len(PATTS), "hue": 8}
AVOID_LAST = 30   # un emoji ne revient pas avant 30 Shorts (150 emojis sur 200)
LOOKALIKE = 28.5  # en dessous, deux emojis se ressemblent trop (sapins, bonshommes de neige, smileys jaunes, pommes)


def choose_look(rng: random.Random, past: list[dict]) -> dict:
    """Chaque élément de présentation est pris parmi ceux absents des derniers Shorts."""
    looks = [e.get("look") or {} for e in past]
    out = {}
    for k, n in LOOK.items():
        recent = {lk.get(k, 0) for lk in looks[-max(1, n * 3 // 5):]}
        out[k] = rng.choice([v for v in range(n) if v not in recent] or list(range(n)))
    return out


@lru_cache(maxsize=None)
def emoji_gap(a: str, b: str) -> float:
    from intrus import longue as L
    return L.img_diff(a, None, b, None)


def choose_emojis(rng: random.Random, past: list[dict]) -> list[str]:
    from intrus import longue as L
    seen = {o for e in past[-AVOID_LAST:] for o in e.get("objects", [])}
    firsts = {e["objects"][0] for e in past[-120:] if e.get("objects")}  # 1re grille = 1re image : pas de reprise
    near = [o for e in past[-6:] for o in e.get("objects", []) if (L.EMO_DIR / f"{o}.png").exists()]
    pool = [e for e in emoji_pool() if e not in seen]
    rng.shuffle(pool)
    out: list[str] = []
    for e in sorted(pool, key=lambda e: e in firsts):  # tri stable : les emojis jamais ouverts passent d'abord
        if all(emoji_gap(*sorted((e, o))) >= LOOKALIKE for o in out + near):
            out.append(e)
        if len(out) == len(LEVELS):
            break
    if len(out) < len(LEVELS):
        raise RuntimeError("plus assez d'emojis neufs : en ajouter dans intrus/emojis")
    return out


def build_emoji(number: int, seed: int, past: list[dict] | None = None) -> Episode:
    from intrus import longue as L
    rng = random.Random(seed)
    past = past or []
    names = choose_emojis(rng, past)
    look = choose_look(rng, past)
    hue0, step = (look["hue"] + rng.random()) / LOOK["hue"], rng.choice([0.13, 0.17, 0.23, -0.17])
    ep = Episode(number, seed, theme="emoji", style=look["style"], look=look)
    t = 0.0
    for i, ((_, _, d, secs, lab), (c, r), name) in enumerate(zip(LEVELS, PLANS[look["plan"]], names)):
        # niveau 1 = accroche : l'intrus doit sauter aux yeux (un ballon retourné ne se voyait pas)
        need, best, mut = 24 if d == 0 else L.MIN_DIFF[EMO_DIFF[d]], -1.0, None
        for _ in range(40):
            m = emoji_mut(name, d, rng)
            diff = L.img_diff(name, None, name, m)
            if diff > best:
                best, mut = diff, m
            if diff >= need:
                break
        bg = hsv((hue0 + i * step) % 1, 0.5, 0.93)
        how = {"hue": "other colour", "rot": "rotated", "mirror": "mirrored", "scale": "smaller"}[mut[0]]
        lv = Level(name, c, r, d, secs, lab, {"emo": name, "mut": None}, {"emo": name, "mut": mut}, how,
                   rng.randrange(c * r), bg, t, TILES[look["tile"]])
        ep.levels.append(lv)
        t += secs + REVEAL + SWIPE
    ep.total = t + END
    return ep


def draw_tile(ctx, lv: Level, cs: float, zoom: bool = False):
    """Case derrière l'objet, centrée en (0, 0)."""
    if lv.tile == "panel" and not zoom:  # un seul grand panneau, dessiné sous toute la grille
        return
    if lv.tile == "round":
        ctx.new_path(); ctx.arc(0, 0, cs * 0.48, 0, 2 * math.pi)
    else:
        rrect(ctx, -cs * 0.46, -cs * 0.46, cs * 0.92, cs * 0.92, cs * (0.05 if lv.tile == "border" else 0.14))
    if lv.tile == "soft":
        ctx.set_source_rgb(*[0.8 + 0.2 * v for v in lv.bg]); ctx.fill()
    elif lv.tile == "border":
        ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve()
        ctx.set_source_rgb(*[v * 0.45 for v in lv.bg]); ctx.set_line_width(max(3, cs * 0.045)); ctx.stroke()
    else:
        ctx.set_source_rgb(1, 1, 1); ctx.fill()


def draw_obj(ctx, lv: Level, size: float, params: dict):
    if "emo" in params:
        from intrus import longue as L
        L.put(ctx, params["emo"], 0, 0, size * (0.86 if lv.tile == "round" else 1.05), params["mut"])
    else:
        TOUS[lv.obj][1](ctx, size, params)


def cell_geom(lv: Level):
    cs = min(GRID_W / lv.cols, (GRID_BOT - GRID_TOP) / lv.rows)
    gw, gh = cs * lv.cols, cs * lv.rows
    x0 = GRID_CX - gw / 2
    y0 = GRID_TOP + (GRID_BOT - GRID_TOP - gh) / 2
    return cs, x0, y0


def text(ctx, s, x, y, size, rgb=(1, 1, 1), outline=0, alpha=1.0):
    import cairo
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    e = ctx.text_extents(s)
    px = x - e.width / 2 - e.x_bearing
    if outline:
        ctx.move_to(px, y); ctx.text_path(s)
        ctx.set_source_rgba(0.1, 0.08, 0.15, alpha); ctx.set_line_width(outline); ctx.set_line_join(1); ctx.stroke()
    ctx.move_to(px, y)
    ctx.set_source_rgba(*rgb, alpha)
    ctx.show_text(s)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def draw_level(ctx, lv: Level, t_local: float, xoff: float = 0.0, cascade: bool = False):
    """t_local = temps depuis le début du niveau."""
    cs, x0, y0 = cell_geom(lv)
    reveal = t_local - lv.secs
    if lv.tile == "panel":
        rrect(ctx, x0 - 14 + xoff, y0 - 14, cs * lv.cols + 28, cs * lv.rows + 28, 40)
        ctx.set_source_rgb(1, 1, 1); ctx.fill()
    k = 0
    ox = oy = 0
    for r in range(lv.rows):
        for c in range(lv.cols):
            cx, cy = x0 + (c + 0.5) * cs + xoff, y0 + (r + 0.5) * cs
            is_odd = k == lv.odd_index
            if is_odd:
                ox, oy = cx, cy
            # apparition en cascade au début du niveau
            pop = ease((t_local - (r + c) * 0.018) * 6) if (t_local < 1 and cascade) else 1.0
            if pop > 0 and not (is_odd and reveal > 0):
                ctx.save(); ctx.translate(cx, cy); ctx.scale(pop, pop)
                draw_tile(ctx, lv, cs)
                draw_obj(ctx, lv, cs * 0.8, lv.odd if is_odd else lv.normal)
                ctx.restore()
            k += 1
    if reveal > 0:
        ctx.set_source_rgba(0.08, 0.06, 0.12, 0.55 * ease(reveal * 4))
        ctx.rectangle(0, GRID_TOP - 20, W, GRID_BOT - GRID_TOP + 40); ctx.fill()
        zmax = max(min(1.9, 560 / cs), 330 / cs)  # la pièce révélée fait au moins ~330 px (560 au plus)
        z = 1 + (zmax - 1) * ease(reveal * 6) + 0.06 * math.sin(reveal * 14)
        zc = cs * 0.62 * (zmax + 0.06)  # rayon max du zoom : on le garde dans la grille
        zx = min(max(ox, x0 + zc), x0 + cs * lv.cols - zc) if cs * lv.cols > 2 * zc else GRID_CX
        zy = min(max(oy, GRID_TOP + zc), GRID_BOT - zc)
        m = ease(reveal * 6)
        ctx.save(); ctx.translate(ox + (zx - ox) * m, oy + (zy - oy) * m); ctx.scale(z, z)
        draw_tile(ctx, lv, cs, zoom=True)
        draw_obj(ctx, lv, cs * 0.8, lv.odd)
        ctx.new_path()
        ctx.arc(0, 0, cs * 0.62, -math.pi / 2, -math.pi / 2 + 2 * math.pi * ease(reveal * 5))
        ctx.set_source_rgb(1, 0.2, 0.25); ctx.set_line_width(cs * 0.09); ctx.stroke()
        ctx.restore()


LEVEL_COLS = [(0.45, 1, 0.5), (1, 0.85, 0.25), (1, 0.6, 0.2), (1, 0.4, 0.3), (1, 0.25, 0.35)]


def fit(ctx, s, size, wmax=900):
    """Taille de police réduite pour que le texte tienne dans wmax."""
    import cairo
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    return size * min(1.0, wmax / ctx.text_extents(s).width)


def header(ctx, ep: Episode, i: int, lv: Level, t: float):
    head, sub, band = "FIND THE ODD ONE", "ONLY 1% FIND ALL 5", "outline"
    if ep.theme == "noel":
        sub = "CHRISTMAS EDITION"
    if ep.look:
        head, sub, band = HEADS[ep.look["head"]], SUBS[ep.look["sub"]], BANDS[ep.look["band"]]
    dark, lvl = tuple(v * 0.3 for v in lv.bg), f"LEVEL {i + 1} · {lv.label} PASS"
    if band == "band":  # bandeau blanc sur toute la largeur, texte foncé
        ctx.rectangle(0, 0, W, 205); ctx.set_source_rgb(1, 1, 1); ctx.fill()
        text(ctx, head, W / 2, 118, fit(ctx, head, 88), dark)
        text(ctx, sub, W / 2, 180, 46, (0.9, 0.2, 0.3))
        text(ctx, lvl, W / 2, 268, 60, LEVEL_COLS[i], outline=12)
    elif band == "pill":  # sous-titre en haut, niveau dans une pastille
        text(ctx, sub, W / 2, 84, 50, (1, 1, 1), outline=10)
        text(ctx, head, W / 2, 178, fit(ctx, head, 88), (1, 0.88, 0.2), outline=16)
        rrect(ctx, W / 2 - 330, 204, 660, 74, 37); ctx.set_source_rgb(*dark); ctx.fill()
        text(ctx, lvl, W / 2, 260, 52, LEVEL_COLS[i])
    else:
        text(ctx, head, W / 2, 118, fit(ctx, head, 88), (1, 1, 1), outline=16)
        text(ctx, sub, W / 2, 186, 50, (1, 0.88, 0.2), outline=10)
        text(ctx, lvl, W / 2, 262, 60, LEVEL_COLS[i], outline=12)
    n = len(ep.levels)
    for k in range(n):  # points de progression
        x = W / 2 + (k - (n - 1) / 2) * 34
        ctx.new_sub_path(); ctx.arc(x, 296, 9, 0, 2 * math.pi)
        ctx.set_source_rgba(*(LEVEL_COLS[k] if k <= i else (1, 1, 1)), 1 if k <= i else 0.45); ctx.fill()
    text(ctx, f"#{ep.number}", W - 70, 40 if ep.look else 60, 30, (1, 1, 1), outline=6, alpha=0.85)


def footer(ctx, lv: Level, t_local: float, kind: str = "bar"):
    if t_local < lv.secs:
        left = lv.secs - t_local
        frac = left / lv.secs
        bx, by, bw, bh = GRID_CX - 380, 1425, 760, 40
        col = (0.35, 0.95, 0.45) if frac > 0.5 else (1, 0.8, 0.2) if frac > 0.25 else (1, 0.25, 0.3)
        n = math.ceil(left)
        pulse = 1 + 0.2 * max(0, 1 - (n - left) * 5)
        if kind == "ring":  # chrono rond
            ctx.new_path(); ctx.arc(GRID_CX, 1512, 84, 0, 2 * math.pi)
            ctx.set_source_rgba(0, 0, 0, 0.3); ctx.fill()
            ctx.arc(GRID_CX, 1512, 84, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac)
            ctx.set_source_rgb(*col); ctx.set_line_width(20); ctx.stroke()
            text(ctx, str(n), GRID_CX, 1544, 90 * pulse, (1, 1, 1), outline=12)
            return
        if kind == "blocks":  # 10 blocs qui s'éteignent
            for k in range(10):
                rrect(ctx, bx + k * 77, by, 65, bh, 10)
                ctx.set_source_rgb(*col) if k < math.ceil(frac * 10) else ctx.set_source_rgba(0, 0, 0, 0.25)
                ctx.fill()
        else:
            rrect(ctx, bx, by, bw, bh, 20); ctx.set_source_rgba(0, 0, 0, 0.25); ctx.fill()
            if bw * frac > 40:
                rrect(ctx, bx, by, bw * frac, bh, 20); ctx.set_source_rgb(*col); ctx.fill()
        text(ctx, str(n), GRID_CX, 1545, 90 * pulse, col, outline=12)
    else:
        s = ease((t_local - lv.secs) * 6)
        text(ctx, "FOUND IT?", GRID_CX, 1545, 90 * (0.6 + 0.4 * s), (1, 1, 1), outline=14, alpha=s)


def background(ctx, rgb, style: int = 0):
    ctx.set_source_rgb(*rgb); ctx.paint()
    kind = PATTERNS[style % len(PATTERNS)]
    ctx.set_source_rgba(1, 1, 1, 0.18)
    if kind == "dots":
        for yy in range(0, H, 90):
            for xx in range((yy // 90 % 2) * 45, W, 90):
                ctx.arc(xx, yy, 6, 0, 2 * math.pi); ctx.new_sub_path()
        ctx.fill()
    elif kind == "stripes":
        ctx.set_source_rgba(1, 1, 1, 0.12)
        for k in range(-H, W, 120):
            ctx.move_to(k, 0); ctx.line_to(k + 60, 0); ctx.line_to(k + 60 + H, H); ctx.line_to(k + H, H); ctx.close_path()
        ctx.fill()
    elif kind == "checks":
        ctx.set_source_rgba(1, 1, 1, 0.10)
        for yy in range(0, H, 120):
            for xx in range((yy // 120 % 2) * 120, W, 240):
                ctx.rectangle(xx, yy, 120, 120)
        ctx.fill()
    elif kind == "rings":
        ctx.set_source_rgba(1, 1, 1, 0.14); ctx.set_line_width(14)
        for r in range(80, 2000, 110):
            ctx.new_sub_path(); ctx.arc(W / 2, H * 0.45, r, 0, 2 * math.pi)
        ctx.stroke()
    else:
        import cairo
        g = cairo.RadialGradient(W / 2, H * 0.45, 50, W / 2, H * 0.45, 1100)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.35); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.set_source(g); ctx.paint()


def first_frame(ep: Episode):
    """1re image du Short (PIL), sans rendre la vidéo : sert au contrôle anti-doublon."""
    import cairo
    from PIL import Image
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    lv = ep.levels[0]
    background(ctx, lv.bg, ep.style)
    draw_level(ctx, lv, 0.0)
    header(ctx, ep, 0, lv, 0.0)
    footer(ctx, lv, 0.0, TIMERS[ep.look.get("timer", 0)])
    return Image.frombuffer("RGB", (W, H), bytes(surf.get_data()), "raw", "BGRX", 0, 1)


def render(ep: Episode, out: Path):
    import cairo
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    tmp = out.with_suffix(".video.mp4")
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    nframes = int(ep.total * FPS)
    end_t = ep.levels[-1].t0 + ep.levels[-1].secs + REVEAL
    for fi in range(nframes):
        t = fi / FPS
        i = max(j for j, lv in enumerate(ep.levels) if lv.t0 <= t)
        lv = ep.levels[i]
        tl = t - lv.t0
        if t >= end_t:
            i, lv, tl = len(ep.levels) - 1, ep.levels[-1], lv.secs + REVEAL - 0.001
        background(ctx, (ep.levels[0] if t >= end_t else lv).bg, ep.style)
        swipe_t = tl - lv.secs - REVEAL
        if t < end_t and swipe_t > 0 and i + 1 < len(ep.levels):
            # glissement vers le niveau suivant
            a = ease(swipe_t / SWIPE)
            draw_level(ctx, lv, lv.secs + REVEAL, -a * W)
            nxt = ep.levels[i + 1]
            draw_level(ctx, nxt, 0.0, (1 - a) * W)
            header(ctx, ep, i, lv, t)
        else:
            draw_level(ctx, lv, tl)
            header(ctx, ep, i, lv, t)
            if t < end_t:
                footer(ctx, lv, tl, TIMERS[ep.look.get("timer", 0)])
        if t >= end_t:
            # fin : on revient sur la grille du niveau 1 (boucle sans coupure) avec l'appel à commenter
            e = t - end_t
            a = ease(e * 5)
            ctx.set_operator(0); ctx.paint(); ctx.set_operator(2)
            background(ctx, ep.levels[0].bg, ep.style)
            draw_level(ctx, ep.levels[0], 0.0)
            header(ctx, ep, 0, ep.levels[0], t)
            ctx.set_source_rgba(0.08, 0.06, 0.12, 0.6 * a)
            ctx.rectangle(0, GRID_TOP - 20, W, GRID_BOT - GRID_TOP + 40); ctx.fill()
            l1, l2 = ENDS[ep.look.get("end", 0)]
            text(ctx, l1, GRID_CX, 800, fit(ctx, l1, 130), (1, 0.88, 0.2), outline=18, alpha=a)
            text(ctx, l2, GRID_CX, 940, fit(ctx, l2, 120), (1, 0.88, 0.2), outline=18, alpha=a)
            dy = 12 * math.sin(e * 9)
            ctx.move_to(GRID_CX - 60, 1010 + dy); ctx.line_to(GRID_CX + 60, 1010 + dy); ctx.line_to(GRID_CX, 1100 + dy)
            ctx.close_path(); ctx.set_source_rgba(1, 0.88, 0.2, a); ctx.fill()
        proc.stdin.write(surf.get_data())
    proc.stdin.close()
    proc.wait()
    return tmp


# ------------------------------------------------------------------ son
PENTA = [0, 2, 4, 7, 9]


def note(k, base=261.63):
    o, d = divmod(k, 5)
    return base * 2 ** ((PENTA[d] + 12 * o) / 12)


def pluck(f, dur=0.3, amp=0.3, decay=10):
    t = np.arange(int(SR * dur)) / SR
    w = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.1 * np.sin(6 * np.pi * f * t)
    return w * np.exp(-t * decay) * np.minimum(1, t * 300) * amp


def tick(f=1900, amp=0.35):
    t = np.arange(int(SR * 0.06)) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 90) * amp


def whoosh(amp=0.25):
    t = np.arange(int(SR * SWIPE)) / SR
    n = np.random.default_rng(1).uniform(-1, 1, len(t))
    n = np.convolve(n, np.ones(12) / 12, mode="same")
    return n * np.sin(np.pi * t / t[-1]) * amp * 3


def ding(amp=0.32):
    out = np.zeros(int(SR * 1.2))
    for j, f in enumerate([783.99, 1046.5, 1318.5]):
        s = pluck(f, 1.0, amp, 4)
        out[int(j * 0.06 * SR):int(j * 0.06 * SR) + len(s)] += s
    return out


def build_audio(ep: Episode, path: Path, seed: int):
    buf = np.zeros(int(SR * (ep.total + 0.3)))

    def add(sig, t0):
        i = int(t0 * SR)
        j = min(len(buf), i + len(sig))
        if i < len(buf):
            buf[i:j] += sig[: j - i]

    # musique : arpège doux en boucle (4 accords), tempo 110
    rng = random.Random(seed)
    lk = ep.look or {k: rng.randrange(LOOK[k]) for k in ("prog", "tempo", "base", "patt")}
    prog, patt, base = PROGS[lk["prog"]], PATTS[lk["patt"]], BASES[lk["base"]]
    beat = 60 / TEMPOS[lk["tempo"]] / 2
    t, b = 0.0, 0
    end_t = ep.levels[-1].t0 + ep.levels[-1].secs + REVEAL
    while t < end_t:
        root = prog[(b // 8) % 4]
        k = root + patt[b % 8]
        add(pluck(note(k, base), 0.35, 0.09), t)
        if b % 8 == 0:
            add(pluck(note(root, base / 2), 1.2, 0.12, 2.5), t)
        t += beat
        b += 1
    for lv in ep.levels:
        for s in range(int(lv.secs)):
            add(tick(), lv.t0 + s + (lv.secs - int(lv.secs)))
            left = lv.secs - (s + (lv.secs - int(lv.secs)))
            if left <= 2.01:
                add(tick(2300, 0.25), lv.t0 + s + (lv.secs - int(lv.secs)) + 0.5)
        add(ding(), lv.t0 + lv.secs)
        add(whoosh(), lv.t0 + lv.secs + REVEAL)
    for j, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        add(pluck(f, 1.6, 0.2, 2), end_t + j * 0.08)
    buf /= max(1.0, np.abs(buf).max() / 0.9)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((buf * 32767).astype(np.int16).tobytes())


def describe(ep: Episode) -> dict:
    return {"episode": ep.number, "seed": ep.seed, "theme": ep.theme, "look": ep.look, "duration": round(ep.total, 2),
            "levels": [{"object": lv.obj, "grid": f"{lv.cols}x{lv.rows}", "difference": lv.diff_name,
                        "odd_index": lv.odd_index, "label": lv.label} for lv in ep.levels]}


def produce(ep: Episode, out: Path) -> Path:
    """Rend la vidéo finale (image + son normalisé) et écrit la description JSON à côté."""
    vid = render(ep, out)
    wav = out.with_suffix(".wav")
    build_audio(ep, wav, ep.seed)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-c:v", "copy",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", str(out)], check=True)
    vid.unlink()
    wav.unlink()
    out.with_suffix(".json").write_text(json.dumps(describe(ep), indent=2, ensure_ascii=False))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", type=Path, default=Path("out/intrus.mp4"))
    ap.add_argument("--theme", default="", help="noel = édition Noël")
    a = ap.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    ep = build(a.episode, a.seed, theme=a.theme)
    produce(ep, a.out)
    print(json.dumps(describe(ep), ensure_ascii=False))


if __name__ == "__main__":
    main()
