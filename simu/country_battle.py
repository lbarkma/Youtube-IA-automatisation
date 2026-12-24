"""RuleBall — « Only 1 country survives »

Dix balles-drapeaux rebondissent dans un anneau qui tourne. L'anneau a une ouverture : une balle qui
passe par l'ouverture est éliminée. L'anneau rétrécit doucement pour que la partie avance. La
dernière balle à l'intérieur gagne. Les pays changent à chaque épisode (tirés d'une liste de
pays où YouTube Shorts est très regardé) : le spectateur cherche son pays et le défend en commentaire.

Tout est calculé (physique, image, son) : aucune IA générative, aucun crédit.

Usage :
  python -m simu.country_battle --episode 14 --out out/c.mp4
"""

from __future__ import annotations

import argparse
import math
import random
import subprocess
import wave
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from simu.balle_chrono import SR, H, W, buzzer, chord, pluck, note_freq, shatter, text

FPS = 60
SUB = 8
CX, CY = W / 2, 1000
N_BALLS = 10
BALL_R = 56.0
R0, R_MIN = 480.0, 280.0
GAP_DEG = 20.0  # ouverture au départ
GAP_GROW = 0.8  # degrés gagnés par seconde : les éliminations s'accélèrent
SHRINK = 3.0  # px/s
SPIN = 1.15  # rad/s
GRAV = 1100.0
V_MIN = 760.0  # vitesse minimale après un rebond sur l'anneau (la partie reste vive)
END_HOLD = 3.2  # secondes de fin (vainqueur au centre)

# ------------------------------------------------------------------ drapeaux
# couleurs
RED, WHITE, BLUE, GREEN = (0.82, 0.1, 0.16), (1, 1, 1), (0.0, 0.2, 0.55), (0.0, 0.55, 0.27)
YELLOW, BLACK, ORANGE = (1.0, 0.8, 0.0), (0.05, 0.05, 0.05), (1.0, 0.55, 0.1)
SKY = (0.45, 0.72, 0.92)

# nom affiché : (motif, paramètres)
FLAGS = {
    "USA": ("usa",), "BRAZIL": ("brazil",), "INDIA": ("india",), "MEXICO": ("vtri", (0, 0.41, 0.28), WHITE, RED, "emblem"),
    "INDONESIA": ("htri", RED, WHITE), "PHILIPPINES": ("philippines",), "FRANCE": ("vtri", BLUE, WHITE, RED),
    "GERMANY": ("htri", BLACK, RED, YELLOW), "UK": ("uk",), "JAPAN": ("disc", WHITE, (0.74, 0, 0.18), 0.0),
    "TURKEY": ("crescent", (0.89, 0.04, 0.09), WHITE), "MOROCCO": ("morocco",),
    "ALGERIA": ("algeria",), "ITALY": ("vtri", (0, 0.57, 0.27), WHITE, (0.81, 0.17, 0.22)),
    "SPAIN": ("spain",), "POLAND": ("htri", WHITE, (0.86, 0.08, 0.24)), "UKRAINE": ("htri", (0, 0.36, 0.73), (1, 0.84, 0)),
    "CANADA": ("canada",), "ARGENTINA": ("argentina",), "COLOMBIA": ("colombia",),
    "VIETNAM": ("star", (0.85, 0.15, 0.11), (1, 0.8, 0)), "SOUTH KOREA": ("korea",),
    "EGYPT": ("htri", (0.81, 0.07, 0.15), WHITE, BLACK), "NIGERIA": ("vtri", (0, 0.53, 0.32), WHITE, (0, 0.53, 0.32)),
    "PORTUGAL": ("portugal",), "NETHERLANDS": ("htri", (0.68, 0.11, 0.16), WHITE, (0.13, 0.28, 0.55)),
    "BELGIUM": ("vtri", BLACK, (0.99, 0.85, 0.15), (0.94, 0.2, 0.25)), "SWEDEN": ("nordic", (0, 0.42, 0.66), (1, 0.8, 0)),
    "NORWAY": ("norway",), "SWITZERLAND": ("swiss",), "IRELAND": ("vtri", (0.09, 0.61, 0.38), WHITE, (1, 0.53, 0.24)),
    "PAKISTAN": ("pakistan",), "BANGLADESH": ("disc", (0, 0.42, 0.31), (0.96, 0.16, 0.25), -0.12),
    "PERU": ("vtri", (0.85, 0.06, 0.14), WHITE, (0.85, 0.06, 0.14)), "CHILE": ("chile",),
    "THAILAND": ("thailand",), "TUNISIA": ("tunisia",), "AUSTRALIA": ("australia",),
}
POOL = list(FLAGS)


def _star(ctx, cx, cy, r, rot=-math.pi / 2, k=5, inner=0.38):
    for i in range(2 * k):
        rr = r if i % 2 == 0 else r * inner
        a = rot + i * math.pi / k
        (ctx.move_to if i == 0 else ctx.line_to)(cx + rr * math.cos(a), cy + rr * math.sin(a))
    ctx.close_path()


def _rect(ctx, x, y, w, h, col):
    ctx.set_source_rgb(*col)
    ctx.rectangle(x, y, w, h)
    ctx.fill()


def _circle(ctx, x, y, r, col):
    ctx.set_source_rgb(*col)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def _crescent(ctx, x, y, r, col, bg, off=0.25):
    _circle(ctx, x, y, r, col)
    _circle(ctx, x + r * off, y, r * 0.8, bg)


def draw_flag(ctx, name, x, y, r):
    """Dessine le drapeau dans le carré [-r, r] autour de (x, y) ; l'appelant découpe en disque."""
    spec = FLAGS[name]
    kind = spec[0]
    L, T, S = x - r, y - r, 2 * r
    if kind == "htri":
        cols = spec[1:]
        for i, c in enumerate(cols):
            _rect(ctx, L, T + S * i / len(cols), S, S / len(cols) + 1, c)
    elif kind == "vtri":
        cols = [c for c in spec[1:] if isinstance(c, tuple)]
        for i, c in enumerate(cols):
            _rect(ctx, L + S * i / len(cols), T, S / len(cols) + 1, S, c)
        if "emblem" in spec:
            _circle(ctx, x, y, r * 0.2, (0.55, 0.35, 0.15))
            _circle(ctx, x, y, r * 0.11, (0.3, 0.55, 0.25))
    elif kind == "disc":
        _rect(ctx, L, T, S, S, spec[1])
        _circle(ctx, x + spec[3] * r, y, r * 0.5, spec[2])
    elif kind == "star":
        _rect(ctx, L, T, S, S, spec[1])
        ctx.set_source_rgb(*spec[2]); _star(ctx, x, y + r * 0.04, r * 0.55); ctx.fill()
    elif kind == "crescent":
        _rect(ctx, L, T, S, S, spec[1])
        _crescent(ctx, x - r * 0.18, y, r * 0.42, spec[2], spec[1], 0.25)
        ctx.set_source_rgb(*spec[2]); _star(ctx, x + r * 0.38, y, r * 0.17, rot=0); ctx.fill()
    elif kind == "usa":
        for i in range(13):
            _rect(ctx, L, T + S * i / 13, S, S / 13 + 1, (0.7, 0.13, 0.2) if i % 2 == 0 else WHITE)
        _rect(ctx, L, T, S * 0.5, S * 7 / 13, (0.24, 0.23, 0.43))
        for row in range(5):
            for col in range(6 if row % 2 == 0 else 5):
                cx = L + S * 0.5 * (col + (0.75 if row % 2 else 0.5) - 0.0) / 6.2
                cy = T + S * 7 / 13 * (row + 0.6) / 5.4
                _circle(ctx, cx, cy, r * 0.03, WHITE)
    elif kind == "brazil":
        _rect(ctx, L, T, S, S, (0, 0.61, 0.23))
        ctx.set_source_rgb(1, 0.87, 0)
        ctx.move_to(x, y - r * 0.78); ctx.line_to(x + r * 0.95, y); ctx.line_to(x, y + r * 0.78); ctx.line_to(x - r * 0.95, y)
        ctx.close_path(); ctx.fill()
        _circle(ctx, x, y, r * 0.42, (0, 0.15, 0.46))
        ctx.set_source_rgb(*WHITE); ctx.set_line_width(r * 0.07)
        ctx.arc(x - r * 0.1, y + r * 0.5, r * 0.62, math.radians(-118), math.radians(-38)); ctx.stroke()
    elif kind == "india":
        for i, c in enumerate([(1, 0.6, 0.2), WHITE, (0.07, 0.53, 0.03)]):
            _rect(ctx, L, T + S * i / 3, S, S / 3 + 1, c)
        ctx.set_source_rgb(0, 0, 0.5); ctx.set_line_width(r * 0.05)
        ctx.arc(x, y, r * 0.24, 0, 2 * math.pi); ctx.stroke()
        for k in range(12):
            a = k * math.pi / 6
            ctx.move_to(x, y); ctx.line_to(x + r * 0.24 * math.cos(a), y + r * 0.24 * math.sin(a))
        ctx.set_line_width(r * 0.025); ctx.stroke()
    elif kind == "philippines":
        _rect(ctx, L, T, S, S / 2, (0, 0.22, 0.66)); _rect(ctx, L, y, S, S / 2, (0.81, 0.07, 0.15))
        ctx.set_source_rgb(*WHITE); ctx.move_to(L, T); ctx.line_to(L + S * 0.62, y); ctx.line_to(L, T + S)
        ctx.close_path(); ctx.fill()
        _circle(ctx, L + S * 0.2, y, r * 0.15, (0.99, 0.82, 0.09))
    elif kind == "uk":
        _rect(ctx, L, T, S, S, (0.0, 0.14, 0.49))
        for col, wd in ((WHITE, 0.3), ((0.78, 0.06, 0.18), 0.12)):
            ctx.set_source_rgb(*col); ctx.set_line_width(r * wd)
            ctx.move_to(L, T); ctx.line_to(L + S, T + S); ctx.move_to(L + S, T); ctx.line_to(L, T + S); ctx.stroke()
        _rect(ctx, x - r * 0.25, T, r * 0.5, S, WHITE); _rect(ctx, L, y - r * 0.25, S, r * 0.5, WHITE)
        red = (0.78, 0.06, 0.18)
        _rect(ctx, x - r * 0.14, T, r * 0.28, S, red); _rect(ctx, L, y - r * 0.14, S, r * 0.28, red)
    elif kind == "morocco":
        _rect(ctx, L, T, S, S, (0.76, 0.15, 0.2))
        ctx.set_source_rgb(0, 0.38, 0.2); ctx.set_line_width(r * 0.07)
        pts = [(x + r * 0.45 * math.cos(-math.pi / 2 + i * 4 * math.pi / 5), y + r * 0.45 * math.sin(-math.pi / 2 + i * 4 * math.pi / 5)) for i in range(5)]
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path(); ctx.stroke()
    elif kind == "algeria":
        _rect(ctx, L, T, S / 2, S, (0, 0.4, 0.2)); _rect(ctx, x, T, S / 2, S, WHITE)
        red = (0.82, 0.06, 0.2)
        _crescent(ctx, x - r * 0.05, y, r * 0.45, red, (1, 1, 1), 0.28)
        ctx.set_source_rgb(*red); _star(ctx, x + r * 0.32, y, r * 0.17, rot=math.pi); ctx.fill()
        # repeindre la partie du croissant découpée côté vert
        ctx.save(); ctx.rectangle(L, T, S / 2, S); ctx.clip()
        _circle(ctx, x - r * 0.05, y, r * 0.45, red)
        _circle(ctx, x - r * 0.05 + r * 0.45 * 0.28, y, r * 0.36, (0, 0.4, 0.2))
        ctx.restore()
    elif kind == "spain":
        _rect(ctx, L, T, S, S, (0.67, 0.08, 0.11)); _rect(ctx, L, T + S / 4, S, S / 2, (0.98, 0.76, 0))
    elif kind == "canada":
        _rect(ctx, L, T, S, S, WHITE)
        red = (0.85, 0.12, 0.12)
        _rect(ctx, L, T, S * 0.25, S, red); _rect(ctx, L + S * 0.75, T, S * 0.25, S, red)
        ctx.set_source_rgb(*red); _star(ctx, x, y - r * 0.05, r * 0.36, k=7, inner=0.5); ctx.fill()
        _rect(ctx, x - r * 0.03, y + r * 0.15, r * 0.06, r * 0.3, red)
    elif kind == "argentina":
        for i, c in enumerate([SKY, WHITE, SKY]):
            _rect(ctx, L, T + S * i / 3, S, S / 3 + 1, c)
        ctx.set_source_rgb(0.96, 0.71, 0.05); _star(ctx, x, y, r * 0.22, k=16, inner=0.6); ctx.fill()
    elif kind == "colombia":
        _rect(ctx, L, T, S, S / 2, (0.99, 0.82, 0)); _rect(ctx, L, y, S, S / 4, (0, 0.22, 0.58))
        _rect(ctx, L, y + S / 4, S, S / 4, (0.81, 0.07, 0.15))
    elif kind == "korea":
        _rect(ctx, L, T, S, S, WHITE)
        ctx.set_source_rgb(0.8, 0.05, 0.2); ctx.arc(x, y, r * 0.38, math.pi, 2 * math.pi); ctx.fill()
        ctx.set_source_rgb(0, 0.2, 0.55); ctx.arc(x, y, r * 0.38, 0, math.pi); ctx.fill()
        _circle(ctx, x - r * 0.19, y, r * 0.19, (0.8, 0.05, 0.2)); _circle(ctx, x + r * 0.19, y, r * 0.19, (0, 0.2, 0.55))
        ctx.set_source_rgb(*BLACK)
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            ctx.save(); ctx.translate(x + sx * r * 0.62, y + sy * r * 0.42); ctx.rotate(-sx * sy * 0.98)
            for k in range(3):
                ctx.rectangle(-r * 0.14, -r * 0.13 + k * r * 0.1, r * 0.28, r * 0.06)
            ctx.fill(); ctx.restore()
    elif kind == "portugal":
        _rect(ctx, L, T, S * 0.4, S, (0, 0.4, 0)); _rect(ctx, L + S * 0.4, T, S * 0.6, S, (1, 0, 0))
        _circle(ctx, L + S * 0.4, y, r * 0.3, (1, 0.85, 0)); _circle(ctx, L + S * 0.4, y, r * 0.2, (1, 0, 0))
        _circle(ctx, L + S * 0.4, y, r * 0.13, WHITE)
    elif kind == "nordic":
        _rect(ctx, L, T, S, S, spec[1])
        _rect(ctx, L + S * 0.3, T, S * 0.16, S, spec[2]); _rect(ctx, L, y - S * 0.08, S, S * 0.16, spec[2])
    elif kind == "norway":
        _rect(ctx, L, T, S, S, (0.73, 0.05, 0.18))
        _rect(ctx, L + S * 0.26, T, S * 0.24, S, WHITE); _rect(ctx, L, y - S * 0.12, S, S * 0.24, WHITE)
        _rect(ctx, L + S * 0.32, T, S * 0.12, S, (0, 0.13, 0.36)); _rect(ctx, L, y - S * 0.06, S, S * 0.12, (0, 0.13, 0.36))
    elif kind == "swiss":
        _rect(ctx, L, T, S, S, (1, 0, 0))
        _rect(ctx, x - r * 0.13, y - r * 0.5, r * 0.26, r, WHITE); _rect(ctx, x - r * 0.5, y - r * 0.13, r, r * 0.26, WHITE)
    elif kind == "pakistan":
        _rect(ctx, L, T, S, S, (0.0, 0.4, 0.2)); _rect(ctx, L, T, S * 0.25, S, WHITE)
        _crescent(ctx, x + r * 0.12, y, r * 0.42, WHITE, (0.0, 0.4, 0.2), 0.3)
        ctx.set_source_rgb(*WHITE); _star(ctx, x + r * 0.52, y - r * 0.2, r * 0.13, rot=0.3); ctx.fill()
    elif kind == "chile":
        _rect(ctx, L, T, S, S / 2, WHITE); _rect(ctx, L, y, S, S / 2, (0.84, 0.17, 0.12))
        _rect(ctx, L, T, S * 0.4, S / 2, (0, 0.22, 0.65))
        ctx.set_source_rgb(*WHITE); _star(ctx, L + S * 0.2, T + S * 0.25, r * 0.2); ctx.fill()
    elif kind == "thailand":
        y0 = T
        for c, h in (((0.65, 0.1, 0.19), 1), (WHITE, 1), ((0.18, 0.16, 0.38), 2), (WHITE, 1), ((0.65, 0.1, 0.19), 1)):
            _rect(ctx, L, y0, S, S * h / 6 + 1, c)
            y0 += S * h / 6
    elif kind == "tunisia":
        _rect(ctx, L, T, S, S, (0.91, 0.0, 0.07)); _circle(ctx, x, y, r * 0.5, WHITE)
        _crescent(ctx, x - r * 0.03, y, r * 0.36, (0.91, 0.0, 0.07), WHITE, 0.3)
        ctx.set_source_rgb(0.91, 0.0, 0.07); _star(ctx, x + r * 0.16, y, r * 0.18, rot=math.pi); ctx.fill()
    elif kind == "australia":
        _rect(ctx, L, T, S, S, (0, 0.0, 0.55))
        ctx.save(); ctx.rectangle(L, T, S * 0.5, S * 0.5); ctx.clip()
        draw_flag(ctx, "UK", L + S * 0.25, T + S * 0.25, r * 0.5)
        ctx.restore()
        ctx.set_source_rgb(*WHITE)
        for sx, sy, sr in ((0.25, 0.75, 0.2), (0.75, 0.22, 0.09), (0.62, 0.45, 0.09), (0.85, 0.42, 0.09), (0.75, 0.82, 0.1)):
            _star(ctx, L + S * sx, T + S * sy, r * sr, k=7 if sr > 0.15 else 5, inner=0.45)
        ctx.fill()
    else:  # pragma: no cover
        _rect(ctx, L, T, S, S, (0.5, 0.5, 0.5))


def flag_ball(ctx, name, x, y, r, alpha=1.0, gray=False, rot=0.0):
    ctx.save()
    ctx.new_path()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.clip()
    ctx.push_group()
    draw_flag(ctx, name, 0, 0, r * 1.02)
    # reflet en haut à gauche : effet bille
    import cairo
    g = cairo.RadialGradient(-r * 0.35, -r * 0.4, r * 0.05, -r * 0.2, -r * 0.2, r * 1.3)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.55)
    g.add_color_stop_rgba(0.35, 1, 1, 1, 0.0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    ctx.set_source(g)
    ctx.paint()
    if gray:
        ctx.set_source_rgba(0.15, 0.15, 0.18, 0.62)
        ctx.paint()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()
    ctx.set_source_rgba(1, 1, 1, 0.95 * alpha)
    ctx.set_line_width(max(2.0, r * 0.09))
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.stroke()


# ------------------------------------------------------------------ physique

@dataclass
class Result:
    seed: int
    countries: list
    order: list = field(default_factory=list)  # (t, index) des éliminations, dans l'ordre
    winner: int = -1
    end_t: float = 0.0
    bounces: list = field(default_factory=list)  # (t, index, vitesse)
    frames: list = field(default_factory=list)  # (angle, R, gap, [(x, y, rot, alive)])


def pick_countries(episode: int, seed: int) -> list:
    """10 pays par épisode : on tourne dans la liste pour que tout le monde finisse par apparaître."""
    rng = random.Random(episode * 7919 + seed)
    pool = POOL[:]
    rng.shuffle(pool)
    return pool[:N_BALLS]


def simulate(seed: int, countries: list, record: bool = True, t_max: float = 70.0) -> Result:
    rng = random.Random(seed)
    res = Result(seed, countries)
    n = len(countries)
    pos = np.zeros((n, 2))
    vel = np.zeros((n, 2))
    # départ en grappe au centre, vitesses aléatoires
    for i in range(n):
        while True:
            p = np.array([CX + rng.uniform(-300, 300), CY + rng.uniform(-300, 200)])
            if all(np.linalg.norm(p - pos[j]) > 2.2 * BALL_R for j in range(i)):
                break
        pos[i] = p
        a = rng.uniform(0, 2 * math.pi)
        vel[i] = np.array([math.cos(a), math.sin(a)]) * rng.uniform(500, 800)
    alive = [True] * n
    out = [False] * n  # sorti de l'anneau (tombe hors champ)
    rot = [rng.uniform(0, 6.28) for _ in range(n)]
    angle = rng.uniform(0, 2 * math.pi)
    dt = 1 / (FPS * SUB)
    t = 0.0
    last_bounce = [-1.0] * n
    frame = 0
    end_at = None
    while t < t_max:
        R = max(R_MIN, R0 - SHRINK * t)
        gap = math.radians(GAP_DEG + GAP_GROW * t)
        for _ in range(SUB):
            t += dt
            angle = (angle + SPIN * dt) % (2 * math.pi)
            vel[:, 1] += GRAV * dt
            pos += vel * dt
            for i in range(n):
                rot[i] += vel[i, 0] * dt / BALL_R * 0.5
                if out[i]:
                    continue
                d = pos[i] - (CX, CY)
                dist = math.hypot(*d)
                if dist > R + BALL_R * 1.05:
                    out[i] = True
                    if alive[i] and sum(alive) > 1 and end_at is None:
                        alive[i] = False
                        res.order.append((t, i))
                    continue
                if dist > R - BALL_R:
                    th = math.atan2(d[1], d[0])
                    rel = (th - angle + math.pi) % (2 * math.pi) - math.pi
                    half = gap / 2 - math.asin(min(1.0, BALL_R / R)) * 0.9
                    if abs(rel) < half:
                        continue  # dans l'ouverture : la balle sort
                    nrm = d / dist
                    vn = vel[i] @ nrm
                    if vn > 0:
                        vel[i] -= 2 * vn * nrm
                        sp = math.hypot(*vel[i])
                        if sp < V_MIN:
                            vel[i] *= V_MIN / max(sp, 1e-6)
                        if t - last_bounce[i] > 0.08:
                            res.bounces.append((t, i, sp))
                            last_bounce[i] = t
                    pos[i] = (CX, CY) + nrm * (R - BALL_R)
            # chocs entre balles encore dans l'anneau
            idx = [i for i in range(n) if not out[i]]
            for a_ in range(len(idx)):
                for b_ in range(a_ + 1, len(idx)):
                    i, j = idx[a_], idx[b_]
                    d = pos[j] - pos[i]
                    dist = math.hypot(*d)
                    if 0 < dist < 2 * BALL_R:
                        nrm = d / dist
                        rv = (vel[j] - vel[i]) @ nrm
                        if rv < 0:
                            vel[i] += rv * nrm
                            vel[j] -= rv * nrm
                        corr = (2 * BALL_R - dist) / 2
                        pos[i] -= nrm * corr
                        pos[j] += nrm * corr
            if sum(alive) == 1 and end_at is None:
                end_at = t
                res.winner = alive.index(True)
                res.end_t = t
        frame += 1
        if record:
            res.frames.append((angle, R, gap, [(float(pos[i, 0]), float(pos[i, 1]), rot[i], alive[i]) for i in range(n)]))
        if end_at is not None and t > end_at + 0.25:
            break
    return res


def score(res: Result) -> float:
    """On veut 25-48 s, des éliminations régulières et un duel final qui dure un peu."""
    if res.winner < 0:
        return -1e9
    ts = [t for t, _ in res.order]
    if not (24 <= res.end_t <= 45) or ts[0] < 1.5:
        return -1e6 + res.end_t
    gaps = np.diff([0.0] + ts)
    duel = ts[-1] - ts[-2] if len(ts) > 1 else 0
    s = -float(np.std(gaps)) - max(0.0, gaps.max() - 9) * 2
    s += min(duel, 6.0) * 0.8
    return s


def search(episode: int, tries: int = 40):
    best = None
    for k in range(tries):
        seed = episode * 1000 + k
        countries = pick_countries(episode, seed)
        r = simulate(seed, countries, record=False)
        sc = score(r)
        if best is None or sc > best[0]:
            best = (sc, seed, countries)
    return best


# ------------------------------------------------------------------ rendu

def render(res: Result, out: Path, episode: int, bg=(0.06, 0.07, 0.14)) -> Path:
    import cairo
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    n = len(res.countries)
    elim_frame = {int(t * FPS): i for t, i in res.order}
    elim_at = {i: t for t, i in res.order}
    hold = int(END_HOLD * FPS)
    frames = res.frames + [res.frames[-1]] * hold
    end_fi = len(res.frames)
    tmp = out.with_suffix(".video.mp4")
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    banner = None  # (t0, index)
    flash = 0.0
    rng = random.Random(res.seed)
    parts = []
    for fi, (angle, R, gap, balls) in enumerate(frames):
        t = fi / FPS
        if fi in elim_frame:
            banner = (t, elim_frame[fi])
            flash = 0.25
            x, y = balls[elim_frame[fi]][:2]
            for _ in range(40):
                a = rng.uniform(0, 2 * math.pi)
                sp = rng.uniform(150, 600)
                parts.append([x, y, math.cos(a) * sp, math.sin(a) * sp, 1.0])
        # fond
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, *[min(1, c * 1.6) for c in bg])
        g.add_color_stop_rgb(1, *[c * 0.6 for c in bg])
        ctx.set_source(g)
        ctx.paint()
        # anneau (lueur + trait), l'ouverture tourne
        for wdt, al in ((34, 0.12), (20, 0.25), (10, 1.0)):
            ctx.set_line_width(wdt)
            ctx.set_source_rgba(1.0, 0.82, 0.25, al)
            ctx.new_path()
            ctx.arc(CX, CY, R, angle + gap / 2, angle - gap / 2 + 2 * math.pi)
            ctx.stroke()
        # balles : d'abord les éliminées (derrière), puis les vivantes
        winner_fly = 0.0
        if fi >= end_fi:
            winner_fly = min(1.0, (fi - end_fi) / (0.7 * FPS))
            winner_fly = 1 - (1 - winner_fly) ** 3
        for i, (x, y, rr, alive) in enumerate(balls):
            if alive or y > H + 100:
                continue
            flag_ball(ctx, res.countries[i], x, y, BALL_R, alpha=0.9, gray=True)
        for i, (x, y, rr, alive) in enumerate(balls):
            if not alive:
                continue
            r = BALL_R
            if i == res.winner and winner_fly > 0:
                x = x + (CX - x) * winner_fly
                y = y + (CY - y) * winner_fly
                r = BALL_R * (1 + 2.6 * winner_fly)
                rr = rr * (1 - winner_fly)
            flag_ball(ctx, res.countries[i], x, y, r)
            if winner_fly < 0.5:
                text(ctx, res.countries[i], x, y + r + 30, 26, (1, 1, 1), outline=5)
        # étincelles des éliminations
        for p in parts:
            p[0] += p[2] / FPS; p[1] += p[3] / FPS; p[3] += 900 / FPS; p[4] -= 1.4 / FPS
        parts = [p for p in parts if p[4] > 0]
        for p in parts:
            ctx.set_source_rgba(1, 0.4, 0.3, p[4])
            ctx.arc(p[0], p[1], 5, 0, 2 * math.pi)
            ctx.fill()
        # haut : titre + compteur
        left = sum(1 for b in balls if b[3])
        text(ctx, "ONLY 1 COUNTRY SURVIVES", W / 2, 215, 66, (1, 0.85, 0.2), outline=9)
        if fi < end_fi:
            text(ctx, f"{left} LEFT", W / 2, 335, 92, (1, 1, 1), outline=10)
        # tableau : les 10 drapeaux, barrés quand éliminés
        cols = 5
        for k in range(n):
            bx = W / 2 + ((k % cols) - (cols - 1) / 2) * 150
            by = 1600 + (k // cols) * 125
            dead = k in elim_at and t >= elim_at[k]
            flag_ball(ctx, res.countries[k], bx, by, 42, alpha=0.85 if dead else 1.0, gray=dead)
            if dead:
                ctx.set_source_rgba(1, 0.2, 0.2, 0.95)
                ctx.set_line_width(9)
                ctx.move_to(bx - 30, by - 30); ctx.line_to(bx + 30, by + 30)
                ctx.move_to(bx + 30, by - 30); ctx.line_to(bx - 30, by + 30)
                ctx.stroke()
        # bandeau d'élimination
        if banner and t - banner[0] < 1.3 and fi < end_fi:
            age = t - banner[0]
            s = min(1.0, age * 6)
            text(ctx, f"{res.countries[banner[1]]} OUT!", W / 2, 520, 84 * (0.7 + 0.3 * s), (1, 0.35, 0.3), outline=10,
                 alpha=min(1.0, (1.3 - age) * 4))
        # accroche des premières secondes
        if t < 3.0:
            text(ctx, "FIND YOUR COUNTRY!", W / 2, 520, 76, (0.4, 0.95, 1), outline=9)
        # fin
        if fi >= end_fi:
            age = (fi - end_fi) / FPS
            name = res.countries[res.winner]
            s = min(1.0, age * 3)
            text(ctx, f"{name} WINS!", W / 2, 470, 110 * (0.6 + 0.4 * s), (0.4, 1, 0.5), outline=12)
            if age > 0.9:
                text(ctx, "Did your country make it?", W / 2, 1420, 56, (1, 1, 1), outline=7)
                text(ctx, "Comment below!", W / 2, 1490, 56, (1, 0.85, 0.2), outline=7)
        text(ctx, f"EP. {episode}", 60, 100, 36, (0.75, 0.75, 0.85), align="left", outline=5)
        if flash > 0.01:
            ctx.set_source_rgba(1, 0.3, 0.25, flash)
            ctx.paint()
            flash *= 0.8
        proc.stdin.write(surf.get_data())
    proc.stdin.close()
    proc.wait()
    return tmp


def build_audio(res: Result, path: Path, total: float) -> None:
    buf = np.zeros(int(SR * (total + 0.5)))

    def add(sig, t0):
        i = int(t0 * SR)
        j = min(len(buf), i + len(sig))
        if 0 <= i < len(buf):
            buf[i:j] += sig[: j - i]

    last = -1.0
    step = 0
    for t, i, sp in res.bounces:
        if t > res.end_t or t - last < 0.07:
            continue
        add(pluck(note_freq(step % 12), 0.3, 0.22), t)
        step += 1
        last = t
    for k, (t, i) in enumerate(res.order):
        add(shatter(0.5), t)
        add(buzzer(0.12)[: int(SR * 0.35)], t)
    add(chord([523.25, 659.25, 783.99, 1046.5], 2.8, 0.3), res.end_t)
    # pulsation qui accélère quand il reste peu de pays
    tt = np.arange(len(buf)) / SR
    alive = np.full(len(buf), len(res.countries), float)
    for t, _ in res.order:
        alive[int(t * SR):] -= 1
    rate = 1.5 + (len(res.countries) - alive) * 0.35
    phase = np.cumsum(rate / SR)
    pulse = (np.sin(2 * np.pi * 55 * tt) * np.exp(-((phase % 1.0) * 9))) * 0.18
    pulse[int(res.end_t * SR):] = 0
    buf += pulse
    buf /= max(1.0, np.abs(buf).max() / 0.9)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((buf * 32767).astype(np.int16).tobytes())


def make(episode: int, out: Path, tries: int = 40, bg=(0.06, 0.07, 0.14)) -> dict:
    sc, seed, countries = search(episode, tries)
    res = simulate(seed, countries)
    out.parent.mkdir(parents=True, exist_ok=True)
    vid = render(res, out, episode, bg)
    total = len(res.frames) / FPS + END_HOLD
    wav = out.with_suffix(".wav")
    build_audio(res, wav, total)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(vid), "-i", str(wav), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5", "-shortest", str(out)], check=True)
    vid.unlink(missing_ok=True)
    wav.unlink(missing_ok=True)
    return {"seed": seed, "countries": countries, "winner": countries[res.winner],
            "order": [countries[i] for _, i in res.order], "end_t": round(res.end_t, 1), "score": round(sc, 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=int, default=14)
    ap.add_argument("--tries", type=int, default=40)
    ap.add_argument("--out", type=Path, default=Path("out/country.mp4"))
    ap.add_argument("--search-only", action="store_true")
    a = ap.parse_args()
    if a.search_only:
        print(search(a.episode, a.tries))
        return
    print(make(a.episode, a.out, a.tries))


if __name__ == "__main__":
    main()
