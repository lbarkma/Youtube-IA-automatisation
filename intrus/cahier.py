"""Odd Hunt — format test « cahier résolu au feutre » (08-09/12, d'après Snowccer8c : 70-590 k vues/Short).

On ne joue pas : on regarde une main résoudre un cahier de jeux. Chaque page = une grille de
« stickers » sur papier ; le spectateur cherche ~3 s, puis la main au feutre balaie la page et
entoure l'intrus (trait qui s'écrit, bruit de feutre), coche la page et la tourne. 5 pages, ~35 s.

Usage :
  python -m intrus.cahier --episode 1 --seed 7 --out out/cahier.mp4
"""

from __future__ import annotations

import argparse
import json
import math
import random
import subprocess
import wave
from dataclasses import dataclass, field
from pathlib import Path

import cairo
import numpy as np

from intrus.objets import OBJETS, TOUS, make_pair, rrect
from intrus.short import FPS, SR, W, H, ease, pluck, text

PAGES = [(4, 5, 0), (5, 7, 1), (6, 8, 2), (6, 9, 2), (7, 10, 3)]  # colonnes, lignes, difficulté
SEARCH, SOLVE, HOLD, TURN = 3.0, 1.4, 0.7, 0.45
PAGE = (70, 250, 940, 1420)  # x, y, w, h de la page
BANDS = [(0.55, 0.82, 0.6), (1, 0.78, 0.45), (0.6, 0.78, 1), (1, 0.66, 0.72), (0.78, 0.68, 1)]
INK_MARK = (0.1, 0.1, 0.14)


@dataclass
class Page:
    obj: str
    cols: int
    rows: int
    normal: dict
    odd: dict
    odd_index: int
    band: tuple
    t0: float = 0.0
    wobble: list = field(default_factory=list)


@dataclass
class Book:
    number: int
    seed: int
    pages: list = field(default_factory=list)
    total: float = 0.0
    theme: str = "cahier"

    @property
    def levels(self):  # même interface que short.Episode pour quotidien.py
        return self.pages


def build(number: int, seed: int, avoid: list[str] | None = None) -> Book:
    rng = random.Random(seed)
    pool = [n for n in OBJETS if n not in (avoid or [])]
    objs = rng.sample(pool if len(pool) >= len(PAGES) else list(OBJETS), len(PAGES))
    b = Book(number, seed)
    t = 0.6  # la 1re page est déjà là : action dès l'image 1
    for i, ((c, r, d), name) in enumerate(zip(PAGES, objs)):
        normal, odd, _ = make_pair(name, d, rng)
        p = Page(name, c, r, normal, odd, rng.randrange(c * r), BANDS[i % len(BANDS)], t,
                 [rng.uniform(-0.08, 0.08) for _ in range(6)])
        b.pages.append(p)
        t += SEARCH + SOLVE + HOLD + TURN
    b.total = t + 1.6
    return b


def cell_geom(p: Page):
    x, y, w, h = PAGE
    top, bot = y + 250, y + h - 90
    cs = min((w - 110) / p.cols, (bot - top) / p.rows)
    gx = x + (w - cs * p.cols) / 2
    gy = top + (bot - top - cs * p.rows) / 2
    return cs, gx, gy


def odd_center(p: Page):
    cs, gx, gy = cell_geom(p)
    r, c = divmod(p.odd_index, p.cols)
    return gx + (c + 0.5) * cs, gy + (r + 0.5) * cs, cs


def desk(ctx):
    ctx.set_source_rgb(0.86, 0.8, 0.72); ctx.paint()  # bureau en bois clair
    ctx.set_source_rgba(0.6, 0.45, 0.3, 0.08)
    for k in range(0, H, 46):
        ctx.rectangle(0, k, W, 3)
    ctx.fill()


def draw_page(ctx, p: Page, num: int, xoff=0.0, rot=0.0):
    x, y, w, h = PAGE
    ctx.save()
    ctx.translate(x + w / 2 + xoff, y + h / 2); ctx.rotate(rot); ctx.translate(-(x + w / 2), -(y + h / 2))
    rrect(ctx, x + 14, y + 18, w, h, 28); ctx.set_source_rgba(0, 0, 0, 0.18); ctx.fill()  # ombre
    rrect(ctx, x, y, w, h, 28); ctx.set_source_rgb(*p.band); ctx.fill()  # couverture colorée
    rrect(ctx, x + 22, y + 22, w - 44, h - 44, 18); ctx.set_source_rgb(0.995, 0.985, 0.95); ctx.fill()
    ctx.set_source_rgba(0.35, 0.55, 0.85, 0.12)  # lignes de cahier
    for k in range(int(y + 60), int(y + h - 30), 38):
        ctx.rectangle(x + 30, k, w - 60, 2)
    ctx.fill()
    rrect(ctx, x + 50, y + 50, w - 100, 120, 26); ctx.set_source_rgb(*p.band); ctx.fill()
    text(ctx, f"PAGE {num}", x + 175, y + 130, 46, (1, 1, 1), outline=8)
    text(ctx, "FIND THE ODD ONE", x + w / 2 + 120, y + 130, 50, (0.2, 0.18, 0.25))
    text(ctx, "★" * (num) + "☆" * (len(PAGES) - num), x + w / 2, y + 215, 40, (1, 0.7, 0.1))
    _, draw, _ = TOUS[p.obj]
    cs, gx, gy = cell_geom(p)
    k = 0
    for r in range(p.rows):
        for c in range(p.cols):
            cx, cy = gx + (c + 0.5) * cs, gy + (r + 0.5) * cs
            ctx.save(); ctx.translate(cx, cy)
            # sticker : bord blanc épais + ombre douce, très léger décalage « collé à la main »
            ctx.rotate(p.wobble[(r * 7 + c * 3) % 6] * 0.5)
            ctx.arc(cs * 0.03, cs * 0.05, cs * 0.45, 0, 2 * math.pi); ctx.set_source_rgba(0, 0, 0, 0.12); ctx.fill()
            ctx.arc(0, 0, cs * 0.45, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.fill()
            draw(ctx, cs * 0.78, p.odd if k == p.odd_index else p.normal)
            ctx.restore()
            k += 1
    ctx.restore()


def circle_path(p: Page, frac: float):
    """Points du cercle à main levée autour de l'intrus (1,15 tour, rayon qui ondule)."""
    ox, oy, cs = odd_center(p)
    n = max(2, int(80 * frac))
    pts = []
    for j in range(n):
        a = -2.2 + 2 * math.pi * 1.15 * frac * j / (n - 1)
        rr = cs * (0.62 + 0.05 * math.sin(a * 3 + p.wobble[0] * 20))
        pts.append((ox + math.cos(a) * rr, oy + math.sin(a) * rr * 0.92))
    return pts


def stroke(ctx, pts, width, alpha=1.0):
    if len(pts) < 2:
        return
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.set_line_cap(1); ctx.set_line_join(1)
    ctx.set_source_rgba(0.85, 0.12, 0.18, alpha); ctx.set_line_width(width); ctx.stroke()
    ctx.set_line_cap(0)


_SPRITE = {}
SKIN_L, SKIN_M, SKIN_D = (0.98, 0.83, 0.72), (0.93, 0.72, 0.6), (0.74, 0.5, 0.41)
HAND_ROT = math.atan2(0.42, 0.91)  # axe du feutre incliné vers le haut-droite
SP_W, SP_H, SP_OX, SP_OY = 1500, 1500, 420, 520  # sprite ; (SP_OX, SP_OY) = repère de la main
TIP = 60  # la pointe du feutre est à TIP px sous le repère, hors des doigts


def _limb_grad(ctx, x0, y0, x1, y1, r, light, mid, dark):
    """Dégradé perpendiculaire à un segment : bord sombre, reflet, bord sombre (effet cylindre)."""
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy) or 1
    px, py = -dy / n * r, dx / n * r
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    g = cairo.LinearGradient(cx - px, cy - py, cx + px, cy + py)
    g.add_color_stop_rgb(0.0, *dark)
    g.add_color_stop_rgb(0.3, *light)
    g.add_color_stop_rgb(0.55, *mid)
    g.add_color_stop_rgb(1.0, *dark)
    return g


def _limb(ctx, x0, y0, x1, y1, r0, r1, cols, sil=False):
    """Segment effilé arrondi (doigt, avant-bras, feutre) rempli en volume."""
    a = math.atan2(y1 - y0, x1 - x0)
    ctx.new_path()
    ctx.arc(x1, y1, r1, a - math.pi / 2, a + math.pi / 2)
    ctx.arc(x0, y0, r0, a + math.pi / 2, a + 3 * math.pi / 2)
    ctx.close_path()
    if sil:
        ctx.fill(); return
    ctx.set_source(_limb_grad(ctx, x0, y0, x1, y1, max(r0, r1), *cols)); ctx.fill()


def _nail(ctx, x, y, ang, w, h):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.new_path(); ctx.save(); ctx.scale(w, h); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
    g = cairo.LinearGradient(-w, 0, w, 0)
    g.add_color_stop_rgb(0, 0.86, 0.62, 0.58); g.add_color_stop_rgb(0.45, 1.0, 0.9, 0.87)
    g.add_color_stop_rgb(1, 0.85, 0.6, 0.56)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_source_rgba(0.6, 0.36, 0.3, 0.6); ctx.set_line_width(2); ctx.stroke()
    ctx.new_path(); ctx.save(); ctx.scale(w * 0.3, h * 0.5); ctx.arc(-1.2, -0.5, 1, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(1, 1, 1, 0.55); ctx.fill()
    ctx.restore()


def _crease(ctx, x, y, ang, w, alpha=0.35):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.new_path(); ctx.move_to(-w, -3); ctx.curve_to(-w * 0.4, 5, w * 0.4, 5, w, -3)
    ctx.set_source_rgba(0.55, 0.32, 0.27, alpha); ctx.set_line_width(3); ctx.set_line_cap(1); ctx.stroke()
    ctx.restore()


OUTLINE = (0.55, 0.33, 0.27)


def _finger(ctx, pts, radii, sil=False, nail=True, shade=1.0):
    """Doigt articulé : liste de points (base -> bout) et rayons ; contour fin pour bien séparer les doigts."""
    cols = tuple(tuple(min(1, c * shade) for c in col) for col in (SKIN_L, SKIN_M, SKIN_D))
    if sil:
        for i in range(len(pts) - 1):
            _limb(ctx, *pts[i], *pts[i + 1], radii[i], radii[i + 1], None, True)
        return
    for i in range(len(pts) - 1):
        _limb(ctx, *pts[i], *pts[i + 1], radii[i] + 3, radii[i + 1] + 3, (OUTLINE, OUTLINE, OUTLINE))
    for i in range(len(pts) - 1):
        _limb(ctx, *pts[i], *pts[i + 1], radii[i], radii[i + 1], cols)
    for i in range(1, len(pts) - 1):  # plis aux articulations
        (x0, y0), (x1, y1) = pts[i - 1], pts[i + 1]
        _crease(ctx, *pts[i], math.atan2(y1 - y0, x1 - x0) + math.pi / 2, radii[i] * 0.7, 0.4)
    if nail:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        a = math.atan2(y1 - y0, x1 - x0)
        r = radii[-1]
        _nail(ctx, x1 - math.cos(a) * r * 0.35, y1 - math.sin(a) * r * 0.35, a + math.pi / 2, r * 0.62, r * 0.85)


def _paint_hand(ctx, sil=False):
    """Main droite vue de dessus qui tient un feutre ; repère : feutre vertical, pointe en (0, TIP)."""
    skin = (SKIN_L, SKIN_M, SKIN_D)
    if sil:
        ctx.set_source_rgb(0, 0, 0)
    ax, ay = 0.8, 0.6
    wx, wy = 330, 70  # poignet
    # manche de pull + avant-bras
    _limb(ctx, wx + ax * 170, wy + ay * 170, wx + ax * 1100, wy + ay * 1100, 120, 145,
          ((0.32, 0.42, 0.7), (0.24, 0.32, 0.58), (0.1, 0.13, 0.28)), sil)
    if not sil:
        for k in range(0, 14, 2):
            d = 175 + k * 9.5
            cx, cy = wx + ax * d, wy + ay * d
            ctx.new_path(); ctx.move_to(cx + ay * 120, cy - ax * 120); ctx.line_to(cx - ay * 120, cy + ax * 120)
            ctx.set_source_rgba(0.08, 0.1, 0.22, 0.35); ctx.set_line_width(4); ctx.stroke()
    _limb(ctx, wx, wy, wx + ax * 200, wy + ay * 200, 85, 95, skin, sil)
    # majeur, annulaire, auriculaire repliés vers la paume (dos des doigts visible)
    _finger(ctx, [(170, -5), (125, 15), (110, 55)], [27, 25, 22], sil, nail=False, shade=0.96)    # auriculaire
    _finger(ctx, [(178, -65), (120, -50), (95, -10)], [31, 29, 26], sil, nail=False, shade=0.98)  # annulaire
    _finger(ctx, [(178, -125), (110, -112), (60, -80), (30, -60)], [34, 31, 28, 25], sil)          # majeur sous le feutre
    # pouce (sa base passe sous le dos de la main), bout contre le flanc gauche du feutre
    _finger(ctx, [(230, 110), (150, 75), (65, 15), (-30, -55)], [44, 37, 31, 26], sil)
    # dos de la main : des jointures (à gauche) au poignet (en bas à droite)
    ctx.new_path()
    ctx.move_to(160, -205)
    ctx.curve_to(230, -215, 320, -150, 375, -40)
    ctx.curve_to(400, 10, 395, 80, 360, 120)
    ctx.curve_to(320, 160, 250, 150, 205, 120)
    ctx.curve_to(170, 90, 150, 30, 152, -20)
    ctx.curve_to(150, -90, 140, -160, 160, -205)
    ctx.close_path()
    if sil:
        ctx.fill()
    else:
        ctx.set_source_rgb(*OUTLINE); ctx.set_line_width(6); ctx.stroke_preserve()
        g = cairo.RadialGradient(270, -60, 20, 260, -40, 200)
        g.add_color_stop_rgb(0, *SKIN_L); g.add_color_stop_rgb(0.7, *SKIN_M); g.add_color_stop_rgb(1, *SKIN_D)
        ctx.set_source(g); ctx.fill()
        for (x, y) in ((178, -178), (185, -120), (183, -62), (175, -5)):  # jointures
            gg = cairo.RadialGradient(x - 4, y - 4, 2, x, y, 26)
            gg.add_color_stop_rgba(0, 1, 0.96, 0.92, 0.6); gg.add_color_stop_rgba(1, 1, 0.96, 0.92, 0)
            ctx.new_path(); ctx.arc(x, y, 26, 0, 2 * math.pi); ctx.set_source(gg); ctx.fill()
        for (x0, y0) in ((195, -170), (200, -115), (198, -60), (190, -8)):  # tendons vers le poignet
            ctx.new_path(); ctx.move_to(x0, y0); ctx.curve_to(x0 + 60, y0 + 10, 300, 40, 340, 90)
            ctx.set_source_rgba(0.72, 0.47, 0.4, 0.16); ctx.set_line_width(9); ctx.stroke()
    # feutre
    ctx.save(); ctx.translate(0, TIP)
    if sil:
        _limb(ctx, 0, -20, 0, -360, 16, 22, None, True)
    else:
        _limb(ctx, 0, -60, 0, -300, 21, 22, ((1, 1, 1), (0.9, 0.9, 0.92), (0.6, 0.6, 0.65)))
        _limb(ctx, 0, -290, 0, -360, 23, 23, ((1, 0.45, 0.45), (0.85, 0.12, 0.17), (0.45, 0.03, 0.07)))
        ctx.new_path(); ctx.rectangle(-23, -300, 46, 6); ctx.set_source_rgba(0, 0, 0, 0.25); ctx.fill()
        ctx.new_path(); ctx.move_to(-21, -62); ctx.line_to(21, -62); ctx.line_to(8, -18); ctx.line_to(-8, -18)
        ctx.close_path(); g = cairo.LinearGradient(-21, 0, 21, 0)
        g.add_color_stop_rgb(0, 0.45, 0.45, 0.5); g.add_color_stop_rgb(0.35, 0.85, 0.85, 0.88)
        g.add_color_stop_rgb(1, 0.4, 0.4, 0.45); ctx.set_source(g); ctx.fill()
        _limb(ctx, 0, -20, 0, -2, 8, 6, ((1, 0.35, 0.35), (0.85, 0.1, 0.15), (0.5, 0.02, 0.06)))
    ctx.restore()
    # index posé sur le feutre
    _finger(ctx, [(178, -180), (105, -185), (45, -145), (14, -105)], [37, 33, 29, 25], sil)


def _hand_sprites():
    if not _SPRITE:
        for key, sil in (("hand", False), ("shadow", True)):
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, SP_W, SP_H)
            c = cairo.Context(s); c.translate(SP_OX, SP_OY)
            _paint_hand(c, sil)
            if sil:  # flou : réduction x10 puis agrandissement filtré
                small = cairo.ImageSurface(cairo.FORMAT_ARGB32, SP_W // 10, SP_H // 10)
                c2 = cairo.Context(small); c2.scale(0.1, 0.1); c2.set_source_surface(s); c2.paint()
                s = cairo.ImageSurface(cairo.FORMAT_ARGB32, SP_W, SP_H)
                c3 = cairo.Context(s); c3.scale(10, 10); c3.set_source_surface(small)
                c3.get_source().set_filter(cairo.FILTER_GOOD); c3.paint()
            _SPRITE[key] = s
    return _SPRITE["hand"], _SPRITE["shadow"]


def hand(ctx, tx, ty, lift=0.0):
    """Main réaliste (dégradés de peau, ongles, plis, ombre portée) qui tient un feutre ; (tx, ty) = pointe."""
    sprite, shadow = _hand_sprites()
    hx, hy = tx + lift * 10, ty - lift * 24
    for key, src, dx, dy, alpha in (("s", shadow, 18 + 40 * lift, 26 + 50 * lift, 0.32 - 0.12 * lift),
                                    ("h", sprite, 0, 0, 1.0)):
        ctx.save(); ctx.translate(hx + dx, hy + dy); ctx.rotate(HAND_ROT)
        ctx.set_source_surface(src, -SP_OX, -SP_OY - TIP); ctx.paint_with_alpha(alpha)
        ctx.restore()


def render(b: Book, out: Path):
    import cairo
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    tmp = out.with_suffix(".video.mp4")
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    rest = (PAGE[0] + PAGE[2] - 170, PAGE[1] + PAGE[3] + 60)
    for fi in range(int(b.total * FPS)):
        t = fi / FPS
        desk(ctx)
        i = max([j for j, p in enumerate(b.pages) if p.t0 - 0.6 <= t] or [0])
        p = b.pages[i]
        tl = t - p.t0
        turn = tl - (SEARCH + SOLVE + HOLD)
        last = i == len(b.pages) - 1
        if turn > 0 and not last:
            a = ease(turn / TURN)
            draw_page(ctx, b.pages[i + 1], i + 2)
            draw_page(ctx, p, i + 1, -a * W * 1.1, -a * 0.25)
        else:
            draw_page(ctx, p, i + 1)
        solve = tl - SEARCH
        ox, oy, cs = odd_center(p)
        circle_done = []
        if solve > 0 and not (turn > 0 and not last):
            frac = min(1.0, max(0.0, (solve - 0.45) / (SOLVE - 0.45)))
            circle_done = circle_path(p, frac) if frac > 0 else []
            stroke(ctx, circle_done, cs * 0.09)
            if solve > SOLVE:  # coche verte dans le coin
                s = ease((solve - SOLVE) * 4)
                x, y, w, _ = PAGE
                ctx.save(); ctx.translate(x + w - 95, y + 230); ctx.scale(s, s)
                ctx.move_to(-40, 0); ctx.line_to(-10, 30); ctx.line_to(45, -35)
                ctx.set_source_rgb(0.15, 0.7, 0.3); ctx.set_line_width(18); ctx.set_line_cap(1); ctx.stroke()
                ctx.restore()
        # position de la main
        if tl < SEARCH:  # elle survole la page lentement (on cherche avec elle)
            k = tl / SEARCH
            x, y, w, h = PAGE
            hand(ctx, rest[0] + 12 * math.sin(tl * 2.2), rest[1] + 8 * math.sin(tl * 1.7), lift=1.0)
            # chrono de recherche
            left = math.ceil(SEARCH - tl)
            text(ctx, str(left), 300, 1820, 120, (0.95, 0.25, 0.3), outline=14)
        elif solve < 0.45:  # elle fonce vers l'intrus
            x, y, w, h = PAGE
            k = ease(solve / 0.45)
            hx0, hy0 = rest
            hand(ctx, hx0 + (ox - hx0) * k, hy0 + (oy - cs * 0.6 - hy0) * k, lift=1 - k)
        elif circle_done and solve <= SOLVE:
            hand(ctx, *circle_done[-1])
        elif turn <= 0 or last:
            k = ease((solve - SOLVE) * 2)
            hx, hy = circle_done[-1] if circle_done else (ox, oy)
            hand(ctx, hx + (rest[0] - hx) * k, hy + (rest[1] - hy) * k, lift=k)
        text(ctx, "ONLY 1% BEAT PAGE 5", W / 2, 150, 70, (1, 1, 1), outline=14)
        if last and solve > SOLVE + HOLD:
            e = t - (p.t0 + SEARCH + SOLVE + HOLD)
            a = ease(e * 4)
            ctx.set_source_rgba(0.08, 0.06, 0.12, 0.55 * a); ctx.paint()
            text(ctx, "HOW MANY", W / 2, 860, 130, (1, 0.88, 0.2), outline=18, alpha=a)
            text(ctx, "DID YOU GET?", W / 2, 1000, 120, (1, 0.88, 0.2), outline=18, alpha=a)
            text(ctx, "COMMENT 1-5", W / 2, 1140, 80, (1, 1, 1), outline=12, alpha=a)
            dy = 12 * math.sin(e * 9)  # flèche dessinée (la police n'a pas le caractère ⬇)
            ctx.move_to(W / 2 - 55, 1190 + dy); ctx.line_to(W / 2 + 55, 1190 + dy); ctx.line_to(W / 2, 1270 + dy)
            ctx.close_path(); ctx.set_source_rgba(1, 1, 1, a); ctx.fill()
        proc.stdin.write(surf.get_data())
    proc.stdin.close()
    proc.wait()
    return tmp


def marker_squeak(dur, rng, amp=0.22):
    n = int(SR * dur)
    noise = rng.uniform(-1, 1, n)
    noise = np.convolve(noise, np.ones(6) / 6, mode="same")  # feutre sur papier : bruit doux
    t = np.arange(n) / SR
    env = (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3.2 * t))) * np.minimum(1, t * 40) * np.minimum(1, (dur - t) * 40)
    return noise * env * amp


def build_audio(b: Book, path: Path):
    rng = np.random.default_rng(b.seed)
    buf = np.zeros(int(SR * (b.total + 0.3)))

    def add(sig, t0):
        i = int(t0 * SR); j = min(len(buf), i + len(sig))
        if i < len(buf):
            buf[i:j] += sig[: j - i]

    beat, t, k = 60 / 96 / 2, 0.0, 0  # musique douce de fond
    while t < b.total:
        add(pluck(261.63 * 2 ** ([0, 4, 7, 9, 7, 4, 2, 4][k % 8] / 12), 0.4, 0.05), t)
        t += beat; k += 1
    for p in b.pages:
        for s in range(int(SEARCH)):
            add(pluck(1500, 0.05, 0.12, 60), p.t0 + s)
        add(marker_squeak(SOLVE - 0.45, rng), p.t0 + SEARCH + 0.45)
        add(pluck(1046.5, 0.5, 0.18, 6), p.t0 + SEARCH + SOLVE)
        flip = rng.uniform(-1, 1, int(SR * TURN)) * np.hanning(int(SR * TURN)) * 0.18
        add(flip, p.t0 + SEARCH + SOLVE + HOLD)
    buf /= max(1.0, np.abs(buf).max() / 0.9)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((buf * 32767).astype(np.int16).tobytes())


def produce(b: Book, out: Path) -> Path:
    vid = render(b, out)
    wav = out.with_suffix(".wav")
    build_audio(b, wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-c:v", "copy",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", str(out)], check=True)
    vid.unlink(); wav.unlink()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", type=Path, default=Path("out/cahier.mp4"))
    a = ap.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    b = build(a.episode, a.seed)
    produce(b, a.out)
    print(json.dumps({"episode": b.number, "duration": round(b.total, 2),
                      "pages": [p.obj for p in b.pages]}))


if __name__ == "__main__":
    main()
