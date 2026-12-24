"""2e chaîne — Short « Can the ball escape before the clock hits 0? »

Règle originale de ce Short (pour éviter le contenu répétitif, chaque épisode change de règle) :
  - un chrono tourne en temps réel ;
  - chaque rebond sur un anneau coûte du temps (BOUNCE_COST) ;
  - chaque anneau franchi rend du temps (ESCAPE_BONUS) ;
  - la balle doit franchir tous les anneaux avant que le chrono arrive à 0.

Tout est calculé (physique + image + son) : aucun crédit ElevenLabs, aucune IA générative.
La simulation est déterministe : on essaie plusieurs graines et on garde celle qui donne
la fin la plus serrée (victoire avec moins d'une seconde restante).

Usage :
  python -m simu.balle_chrono --out out/short.mp4            # cherche la meilleure graine puis rend
  python -m simu.balle_chrono --seed 42 --out out/short.mp4  # rend une graine précise
  python -m simu.balle_chrono --search 400                   # affiche seulement les meilleures graines
"""

from __future__ import annotations

import argparse
import math
import random
import subprocess
import tempfile
import wave
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

W, H = 1080, 1920
BG = (0.07, 0.06, 0.13)  # teinte du fond, changée à chaque épisode par simu.ruleball
MELODY = None  # clé de simu.melodies : chaque rebond joue la note suivante (choisie par simu.ruleball)
HOOK = "GUESS IN THE COMMENTS!"  # texte affiché les 3,5 premières secondes
FPS = 60
SUB = 8  # sous-pas physiques par image
CX, CY = W / 2, H / 2 + 60
SR = 48000


@dataclass
class Rules:
    rings: int = 10
    r_min: float = 120.0
    r_step: float = 38.0
    thickness: float = 9.0
    gap_deg: float = 52.0
    ball_r: float = 20.0
    gravity: float = 1500.0
    speed_min: float = 700.0
    speed_max: float = 1250.0
    start_clock: float = 15.0
    bounce_cost: float = 0.25
    escape_bonus: float = 3.0
    max_time: float = 75.0
    # règle de l'épisode : clock = chrono ; grow = la balle grossit ; gap = les ouvertures rétrécissent
    mode: str = "clock"
    grow_step: float = 1.8     # px de rayon par rebond (grow)
    grow_back: float = 14.0    # px rendus à chaque anneau franchi (grow)
    gap_step: float = 1.0      # degrés perdus par rebond (gap)
    gap_back: float = 12.0     # degrés rendus à chaque anneau franchi (gap)


@dataclass
class Event:
    t: float
    kind: str  # bounce | escape | win | lose | tick
    ring: int = 0
    x: float = 0.0
    y: float = 0.0
    value: float = 0.0


@dataclass
class Result:
    seed: int
    events: list = field(default_factory=list)
    frames: list = field(default_factory=list)  # (x, y, clock, broken, angles, ball_r, gap)
    outcome: str = "lose"
    end_t: float = 0.0
    min_clock: float = 99.0
    final_clock: float = 0.0


def slack_deg(br: float, gap: float, R: float) -> float:
    """Marge (degrés) entre l'ouverture et la taille de la balle : <= 0 = la balle ne passe plus."""
    return math.degrees(gap / 2 - math.asin(min(1.0, br / R)) * 0.6)


def simulate(seed: int, rules: Rules, record: bool = True) -> Result:
    rng = random.Random(seed)
    res = Result(seed=seed)
    n = rules.rings
    radii = [rules.r_min + i * rules.r_step for i in range(n)]
    angle = [rng.uniform(0, 2 * math.pi) for _ in range(n)]
    omega = [(1 if i % 2 == 0 else -1) * rng.uniform(0.9, 1.6) for i in range(n)]
    gap = math.radians(rules.gap_deg)
    br = rules.ball_r
    clocked = rules.mode == "clock"
    x, y = CX + rng.uniform(-20, 20), CY - 20
    a = rng.uniform(0, 2 * math.pi)
    sp = rng.uniform(rules.speed_min, rules.speed_max) * 0.8
    vx, vy = sp * math.cos(a), sp * math.sin(a)
    clock = rules.start_clock
    broken = 0
    dt = 1.0 / (FPS * SUB)
    t = 0.0
    next_tick = math.floor(clock)
    frame = 0
    ended_at = None
    while True:
        if record and frame % 1 == 0:
            pass
        for _ in range(SUB):
            t += dt
            if ended_at is None and clocked:
                clock -= dt
            for i in range(n):
                angle[i] = (angle[i] + omega[i] * dt) % (2 * math.pi)
            if ended_at is not None:
                # la balle s'envole librement après la fin
                vy += rules.gravity * dt
                x += vx * dt
                y += vy * dt
                continue
            vy += rules.gravity * dt
            x += vx * dt
            y += vy * dt
            if broken < n:
                R = radii[broken]
                dx, dy = x - CX, y - CY
                d = math.hypot(dx, dy) or 1e-6
                if d + br >= R - rules.thickness / 2:
                    th = math.atan2(dy, dx) % (2 * math.pi)
                    rel = (th - angle[broken] + math.pi) % (2 * math.pi) - math.pi
                    ang_ball = math.asin(min(1.0, br / R))
                    in_gap = abs(rel) < gap / 2 - ang_ball * 0.6
                    if in_gap:
                        if d - br > R + rules.thickness / 2:
                            last = broken == n - 1  # le dernier anneau = victoire, pas de bonus
                            res.events.append(Event(t, "escape", broken, x, y, 0 if last else rules.escape_bonus))
                            if not last:
                                if rules.mode == "clock":
                                    clock += rules.escape_bonus
                                    next_tick = math.floor(clock)
                                elif rules.mode == "grow":
                                    br = max(rules.ball_r, br - rules.grow_back)
                                else:
                                    gap = min(math.radians(rules.gap_deg), gap + math.radians(rules.gap_back))
                            broken += 1
                            if broken == n:
                                res.events.append(Event(t, "win", broken, x, y, clock))
                                res.outcome = "win"
                                res.final_clock = clock if clocked else slack_deg(br, gap, radii[-1])
                                ended_at = t
                    else:
                        nx, ny = dx / d, dy / d
                        vn = vx * nx + vy * ny
                        if vn > 0:
                            vx -= 2 * vn * nx
                            vy -= 2 * vn * ny
                            # petite perturbation pour éviter les boucles parfaites
                            tx, ty = -ny, nx
                            kick = rng.uniform(-90, 90)
                            vx += tx * kick
                            vy += ty * kick
                            s = math.hypot(vx, vy)
                            target = min(max(s, rules.speed_min), rules.speed_max)
                            vx, vy = vx / s * target, vy / s * target
                            if rules.mode == "clock":
                                clock -= rules.bounce_cost
                            elif rules.mode == "grow":
                                br += rules.grow_step
                            else:
                                gap = max(0.0, gap - math.radians(rules.gap_step))
                            res.events.append(Event(t, "bounce", broken, x, y, rules.bounce_cost))
                        pen = d + br - (R - rules.thickness / 2)
                        x -= nx * pen
                        y -= ny * pen
            if ended_at is None and not clocked and broken < n:
                sl = slack_deg(br, gap, radii[broken])
                full = slack_deg(rules.ball_r, math.radians(rules.gap_deg), radii[broken])
                res.min_clock = min(res.min_clock, sl / full)  # marge relative (1 = pleine, 0 = bloquée)
                if sl <= 0:
                    res.events.append(Event(t, "lose", broken, x, y, 0))
                    res.outcome = "lose"
                    ended_at = t
            if ended_at is None and clocked:
                while clock < next_tick and next_tick >= 0:
                    if next_tick <= 5:
                        res.events.append(Event(t, "tick", value=next_tick))
                    next_tick -= 1
                res.min_clock = min(res.min_clock, clock)
                if clock <= 0:
                    clock = 0.0
                    res.events.append(Event(t, "lose", broken, x, y, 0))
                    res.outcome = "lose"
                    ended_at = t
        frame += 1
        if record:
            res.frames.append((x, y, clock, broken, list(angle), br, gap))
        if ended_at is not None and t - ended_at > 2.8:
            break
        if t > rules.max_time:
            res.outcome = "timeout"
            break
    res.end_t = ended_at if ended_at is not None else t
    return res


def score(res: Result, rules: Rules | None = None) -> float:
    """Plus c'est haut, meilleur est le Short : victoire serrée, durée 28-45 s, frayeur au milieu."""
    if res.outcome != "win":
        return -1
    s = 0.0
    if rules is not None and rules.mode != "clock":
        # grow / gap : il faut une frayeur (jauge « ROOM LEFT » descendue sous 60 %)
        if res.min_clock > 0.6:
            return -1
        s += 10 - res.min_clock * 10
    elif 0.05 < res.final_clock < 1.0:
        s += 10 - res.final_clock * 5
    else:
        return -1
    if 26 <= res.end_t <= 42:
        s += 5
    elif res.end_t < 22 or res.end_t > 50:
        return -1
    if rules is None or rules.mode == "clock":
        s += max(0, 3 - res.min_clock) * 2  # frayeurs : le chrono est descendu très bas
    esc = [0.0] + [e.t for e in res.events if e.kind == "escape"]
    longest = max(b - a for a, b in zip(esc, esc[1:]))
    if longest > (7 if rules is None or rules.mode == "clock" else 9):  # pas de long passage sans anneau cassé
        return -1
    s -= max(0, longest - 4)
    return s


def search(n: int, rules: Rules, start: int = 1):
    out = []
    for seed in range(start, start + n):
        r = simulate(seed, rules, record=False)
        sc = score(r, rules)
        if sc > 0:
            out.append((sc, seed, r.end_t, r.final_clock, r.min_clock))
    out.sort(reverse=True)
    return out


# ----------------------------------------------------------------- rendu image

def hsv(h, s, v):
    i = int(h * 6) % 6
    f = h * 6 - int(h * 6)
    p, q, t = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    return [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i]


def ring_color(i, n):
    return hsv((0.78 - i / max(1, n - 1) * 0.78) % 1.0, 0.85, 1.0)  # violet -> rouge


FONT = "Inter"


def text(ctx, s, x, y, size, rgb=(1, 1, 1), align="center", weight=True, alpha=1.0, outline=0):
    import cairo
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if weight else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ext = ctx.text_extents(s)
    if align == "center":
        px = x - ext.width / 2 - ext.x_bearing
    else:
        px = x
    py = y
    if outline:
        ctx.move_to(px, py)
        ctx.text_path(s)
        ctx.set_source_rgba(0, 0, 0, alpha)
        ctx.set_line_width(outline)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    ctx.move_to(px, py)
    ctx.set_source_rgba(*rgb, alpha)
    ctx.show_text(s)


def render(res: Result, rules: Rules, out: Path, episode: int = 1):
    import cairo
    n = rules.rings
    radii = [rules.r_min + i * rules.r_step for i in range(n)]
    gap = math.radians(rules.gap_deg)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    rng = random.Random(res.seed * 7 + 1)
    # particules des anneaux cassés
    parts = []  # [x, y, vx, vy, life, r, g, b, size]
    pops = []  # [t0, x, y, text, rgb]
    trail = []
    ev_by_frame = {}
    for e in res.events:
        ev_by_frame.setdefault(int(e.t * FPS), []).append(e)
    tmp_video = out.with_suffix(".video.mp4")
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", str(tmp_video)],
        stdin=subprocess.PIPE,
    )
    flash = 0.0
    shake = 0.0
    end_frame = None
    clocked = rules.mode == "clock"
    for fi, (x, y, clock, broken, angles, br, gap) in enumerate(res.frames):
        t = fi / FPS
        for e in ev_by_frame.get(fi, []):
            if e.kind == "escape":
                col = ring_color(e.ring, n)
                R = radii[e.ring]
                for k in range(90):
                    th = rng.uniform(0, 2 * math.pi)
                    if abs(((th - angles[e.ring] + math.pi) % (2 * math.pi)) - math.pi) < gap / 2:
                        continue
                    spd = rng.uniform(150, 650)
                    parts.append([CX + R * math.cos(th), CY + R * math.sin(th),
                                  math.cos(th) * spd + rng.uniform(-80, 80), math.sin(th) * spd - 200,
                                  1.0, *col, rng.uniform(4, 10)])
                if e.value and e.ring < n - 1:
                    label = {"clock": f"+{e.value:g}s", "grow": "SHRINK!", "gap": "WIDER!"}[rules.mode]
                    pops.append([t, CX, CY - radii[-1] - 45, label, (0.3, 1, 0.5)])
                flash = 0.35
                shake = 10
            elif e.kind == "bounce" and clocked:
                pops.append([t, e.x, e.y - 50, f"-{rules.bounce_cost:g}s", (1, 0.35, 0.35)])
            elif e.kind in ("win", "lose"):
                end_frame = fi
                flash = 0.55
                shake = 22
        # fond
        sx = rng.uniform(-shake, shake) if shake > 0.5 else 0
        sy = rng.uniform(-shake, shake) if shake > 0.5 else 0
        shake *= 0.85
        grad = cairo.RadialGradient(CX, CY, 50, CX, CY, 1100)
        if clocked:
            danger = max(0.0, min(1.0, (3.0 - clock) / 3.0)) if end_frame is None else 0
        else:
            sl = slack_deg(br, gap, radii[min(broken, n - 1)])
            danger = max(0.0, min(1.0, (6.0 - sl) / 6.0)) if end_frame is None else 0
        grad.add_color_stop_rgb(0, BG[0] + 0.25 * danger, BG[1], BG[2] - 0.05 * danger)
        grad.add_color_stop_rgb(1, 0.01, 0.01, 0.03)
        ctx.set_source(grad)
        ctx.paint()
        ctx.save()
        ctx.translate(sx, sy)
        # anneaux restants
        for i in range(broken, n):
            R = radii[i]
            col = ring_color(i, n)
            a0 = angles[i] + gap / 2
            a1 = angles[i] - gap / 2 + 2 * math.pi
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            # halo
            ctx.set_source_rgba(*col, 0.18)
            ctx.set_line_width(rules.thickness * 3.2)
            ctx.new_sub_path(); ctx.arc(CX, CY, R, a0, a1)
            ctx.stroke()
            ctx.set_source_rgba(*col, 1.0 if i == broken else 0.85)
            ctx.set_line_width(rules.thickness)
            ctx.new_sub_path(); ctx.arc(CX, CY, R, a0, a1)
            ctx.stroke()
        # particules
        alive = []
        for p in parts:
            p[3] += 900 / FPS
            p[0] += p[2] / FPS
            p[1] += p[3] / FPS
            p[4] -= 1 / (FPS * 1.4)
            if p[4] > 0 and p[1] < H + 50:
                ctx.set_source_rgba(p[5], p[6], p[7], max(0, p[4]))
                ctx.new_sub_path(); ctx.arc(p[0], p[1], p[8] * (0.5 + p[4] / 2), 0, 2 * math.pi)
                ctx.fill()
                alive.append(p)
        parts = alive
        # traînée + balle
        trail.append((x, y))
        trail = trail[-14:]
        for k, (tx_, ty_) in enumerate(trail[:-1]):
            al = (k + 1) / len(trail) * 0.35
            ctx.set_source_rgba(1, 1, 1, al)
            ctx.new_sub_path(); ctx.arc(tx_, ty_, br * (0.4 + 0.6 * (k + 1) / len(trail)), 0, 2 * math.pi)
            ctx.fill()
        g2 = cairo.RadialGradient(x - 6, y - 6, 2, x, y, br)
        g2.add_color_stop_rgb(0, 1, 1, 1)
        g2.add_color_stop_rgb(1, 0.82, 0.86, 1)
        ctx.set_source(g2)
        ctx.new_sub_path(); ctx.arc(x, y, br, 0, 2 * math.pi)
        ctx.fill()
        ctx.restore()
        # pop-ups
        keep = []
        for p in pops:
            age = t - p[0]
            if age < 0.7:
                al = 1 - age / 0.7
                big = p[3].startswith("+")
                text(ctx, p[3], p[1], p[2] - age * 90, 64 if big else 40, p[4], alpha=al, outline=6)
                keep.append(p)
        pops = keep
        # interface
        text(ctx, "CAN IT ESCAPE", W / 2, 205, 84, outline=10)
        if clocked:
            text(ctx, "BEFORE 0?", W / 2, 300, 84, (1, 0.85, 0.2), outline=10)
            text(ctx, f"BOUNCE  -{rules.bounce_cost:g}s", W / 2 - 230, 385, 40, (1, 0.45, 0.45), outline=6)
            text(ctx, f"ESCAPE  +{rules.escape_bonus:g}s", W / 2 + 230, 385, 40, (0.4, 1, 0.55), outline=6)
            c = max(0.0, clock)
            if c > 5:
                ccol = (1, 1, 1)
            elif c > 2:
                ccol = (1, 0.8, 0.2)
            else:
                ccol = (1, 0.25, 0.25)
            pulse = 1.0
            if c <= 3 and end_frame is None:
                pulse = 1 + 0.08 * abs(math.sin(t * math.pi * 4))
            text(ctx, f"{c:0.2f}" if c < 1 else f"{c:0.1f}", W / 2, 1600, 190 * pulse, ccol, outline=12)
        else:
            q = "BEFORE IT'S TOO BIG?" if rules.mode == "grow" else "BEFORE THE GAPS CLOSE?"
            l1 = "BOUNCE = BIGGER" if rules.mode == "grow" else "BOUNCE = GAPS SHRINK"
            l2 = "ESCAPE = SMALLER" if rules.mode == "grow" else "ESCAPE = GAPS WIDEN"
            text(ctx, q, W / 2, 300, 74, (1, 0.85, 0.2), outline=10)
            text(ctx, l1, W / 2 - 240, 385, 38, (1, 0.45, 0.45), outline=6)
            text(ctx, l2, W / 2 + 240, 385, 38, (0.4, 1, 0.55), outline=6)
            # jauge « ROOM LEFT » : marge entre la balle et l'ouverture
            sl = max(0.0, slack_deg(br, gap, radii[min(broken, n - 1)]))
            full = slack_deg(rules.ball_r, math.radians(rules.gap_deg), radii[min(broken, n - 1)])
            frac = max(0.0, min(1.0, sl / full)) if full > 0 else 0
            bx, by, bw, bh = W / 2 - 330, 1505, 660, 46
            ctx.set_source_rgba(1, 1, 1, 0.15); ctx.rectangle(bx, by, bw, bh); ctx.fill()
            gcol = (0.4, 1, 0.55) if frac > 0.5 else (1, 0.8, 0.2) if frac > 0.2 else (1, 0.25, 0.25)
            ctx.set_source_rgb(*gcol); ctx.rectangle(bx, by, bw * frac, bh); ctx.fill()
            text(ctx, "ROOM LEFT", W / 2, 1610, 64, gcol, outline=8)
        text(ctx, f"RINGS LEFT: {n - broken}", W / 2, 1700, 48, (0.85, 0.85, 0.95), outline=6)
        if end_frame is not None and fi >= end_frame:
            age = (fi - end_frame) / FPS
            if res.outcome == "win":
                s = min(1.0, age * 4)
                text(ctx, "ESCAPED!", W / 2, CY + 40, 150 * (0.6 + 0.4 * s), (0.4, 1, 0.55), outline=14)
                if clocked:
                    text(ctx, f"with {res.final_clock:0.2f}s left", W / 2, CY + 140, 60, outline=8)
                else:
                    text(ctx, "just in time!", W / 2, CY + 140, 60, outline=8)
                if age > 1.2:
                    text(ctx, "Next episode: new rule", W / 2, 1810, 46, (1, 0.85, 0.2), outline=6)
            else:
                lose = {"clock": "TIME'S UP", "grow": "TOO BIG!", "gap": "STUCK!"}[rules.mode]
                text(ctx, lose, W / 2, CY + 40, 150, (1, 0.3, 0.3), outline=14)
        if t < 3.5:
            text(ctx, HOOK, W / 2, 470, 50, (1, 0.85, 0.2), outline=7)
        text(ctx, f"EP. {episode}", 70, 110, 38, (0.75, 0.75, 0.85), align="left", outline=5)
        if flash > 0.01:
            ctx.set_source_rgba(1, 1, 1, flash)
            ctx.paint()
            flash *= 0.8
        proc.stdin.write(surf.get_data())
    proc.stdin.close()
    proc.wait()
    return tmp_video


# ----------------------------------------------------------------- son

PENTA = [0, 2, 4, 7, 9]


def note_freq(k):
    octave, deg = divmod(k, len(PENTA))
    return 220.0 * 2 ** ((PENTA[deg] + 12 * octave) / 12)


def pluck(freq, dur=0.35, amp=0.35):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-t * 9) * np.minimum(1, t * 400)
    w = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(4 * np.pi * freq * t) + 0.12 * np.sin(6 * np.pi * freq * t))
    return w * env * amp


def shatter(amp=0.5):
    t = np.arange(int(SR * 0.6)) / SR
    noise = np.random.default_rng(3).uniform(-1, 1, len(t))
    hi = np.sin(2 * np.pi * 2900 * t) + np.sin(2 * np.pi * 4300 * t) * 0.7 + np.sin(2 * np.pi * 6100 * t) * 0.4
    return (noise * np.exp(-t * 18) * 0.7 + hi * np.exp(-t * 9) * 0.35) * amp


def chord(freqs, dur=2.5, amp=0.25):
    t = np.arange(int(SR * dur)) / SR
    w = sum(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) for f in freqs)
    return w * np.exp(-t * 1.5) * np.minimum(1, t * 50) * amp


def tick(amp=0.4):
    t = np.arange(int(SR * 0.08)) / SR
    return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 80) * amp


def buzzer(amp=0.35):
    t = np.arange(int(SR * 1.2)) / SR
    return np.sign(np.sin(2 * np.pi * 110 * t)) * np.exp(-t * 2) * amp


def build_audio(res: Result, path: Path, melody: str | None = None):
    melody = melody or MELODY
    total = len(res.frames) / FPS + 0.5
    buf = np.zeros(int(SR * total))

    def add(sig, t0):
        i = int(t0 * SR)
        j = min(len(buf), i + len(sig))
        if i < len(buf):
            buf[i:j] += sig[: j - i]

    step = 0
    if melody:
        from simu.melodies import MELODIES, midi_freq, music_box
        notes = MELODIES[melody]["notes"]
    last_note = -1.0
    for e in res.events:
        if e.kind == "bounce":
            if melody:
                if e.t - last_note > 0.06:  # deux rebonds collés = une seule note
                    add(music_box(midi_freq(notes[step % len(notes)]), SR), e.t)
                    step += 1
                    last_note = e.t
            else:
                k = (step % 10) + e.ring  # la mélodie monte avec les anneaux franchis
                add(pluck(note_freq(k)), e.t)
                step += 1
        elif e.kind == "escape":
            add(shatter(), e.t)
            if not melody:
                add(pluck(note_freq(e.ring + 10), 0.6, 0.3), e.t)
        elif e.kind == "tick":
            add(tick(), e.t)
        elif e.kind == "win":
            add(chord([523.25, 659.25, 783.99, 1046.5]), e.t)
        elif e.kind == "lose":
            add(buzzer(), e.t)
    # bourdon léger qui accélère avec le danger
    buf /= max(1.0, np.abs(buf).max() / 0.9)
    pcm = (buf * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int)
    ap.add_argument("--search", type=int, default=0, help="nombre de graines à essayer")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--episode", type=int, default=1)
    args = ap.parse_args()
    rules = Rules()
    seed = args.seed
    if seed is None:
        found = search(args.search or 300, rules)
        for row in found[:10]:
            print("score %.2f seed %d durée %.1fs reste %.2fs min %.2fs" % row)
        if not found:
            raise SystemExit("aucune graine ne donne une fin serrée : ajuster Rules")
        seed = found[0][1]
        if not args.out:
            return
    res = simulate(seed, rules)
    print(f"graine {seed} : {res.outcome}, fin à {res.end_t:.1f}s, reste {res.final_clock:.2f}s, "
          f"{sum(e.kind == 'bounce' for e in res.events)} rebonds")
    out = args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    video = render(res, rules, out, args.episode)
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "a.wav"
        build_audio(res, wav)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav),
                        "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)], check=True)
    video.unlink()
    print("Short écrit :", out)


if __name__ == "__main__":
    main()
