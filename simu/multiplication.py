"""RuleBall format 2 — « Every bounce = a new ball. Can it reach N? »

Une balle dans un anneau qui tourne, avec une ouverture. Chaque rebond sur l'anneau crée une
nouvelle balle (selon la règle de l'épisode) ; les balles qui passent par l'ouverture sont perdues.
Victoire si le nombre de balles dans l'anneau atteint l'objectif, défaite s'il tombe à 0.
Une « pression » propre à l'épisode (ouverture qui s'élargit, anneau qui accélère, gravité qui
monte) rend la fin incertaine. Physique vectorisée (numpy) : plusieurs centaines de balles.

Usage :
  python -m simu.multiplication --clone one --pressure gap --target 150 --search 200 --out out/m.mp4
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

from simu.balle_chrono import FPS, SR, SUB, H, W, chord, hsv, note_freq, pluck, text, buzzer
BG = (0.07, 0.06, 0.13)  # teinte du fond, changée à chaque épisode par simu.ruleball
MELODY = None  # clé de simu.melodies (choisie par simu.ruleball)
HOOK = "WILL IT MAKE IT? COMMENT NOW!"

CX, CY = W / 2, H / 2 + 40
CAP = 420  # balles max (dans l'anneau)

CLONES = {
    "one": "EVERY BOUNCE = +1 BALL",
    "two": "EVERY BOUNCE = +2 BALLS",
    "half": "50% CHANCE: BOUNCE = +1 BALL",
}
PRESSURES = {
    "gap": "BUT THE GAP GROWS EVERY TIME",
    "gravity": "BUT GRAVITY GETS STRONGER EVERY TIME",
}


# réglages calibrés (pic médian ~30-160 balles) : (cooldown, pas de pression)
TUNING = {
    ("one", "gap"): (1.6, 0.3), ("one", "gravity"): (1.6, 40.0),
    ("two", "gap"): (2.6, 0.3), ("two", "gravity"): (2.6, 40.0),
    ("half", "gap"): (1.0, 0.2), ("half", "gravity"): (1.0, 25.0),
}


def rules_for(clone: str, pressure: str) -> "Rules":
    cd, step = TUNING[(clone, pressure)]
    kw = {"gap": "gap_step", "gravity": "grav_step"}[pressure]
    return Rules(clone=clone, pressure=pressure, cooldown=cd, **{kw: step})


@dataclass
class Rules:
    clone: str = "one"
    pressure: str = "gap"
    target: int = 150
    R: float = 430.0
    thickness: float = 10.0
    ball_r: float = 13.0
    gap_deg: float = 34.0
    omega: float = 1.1
    gravity: float = 1100.0
    speed_min: float = 650.0
    speed_max: float = 1150.0
    gap_step: float = 0.55   # degrés par balle créée (pressure=gap)
    spin_step: float = 0.035  # rad/s par balle créée (pressure=spin)
    grav_step: float = 9.0    # px/s² par balle créée (pressure=gravity)
    max_time: float = 55.0
    cooldown: float = 1.6     # une balle ne peut se dédoubler qu'une fois par cooldown

    def title(self):
        return CLONES[self.clone], PRESSURES[self.pressure]


@dataclass
class Result:
    seed: int
    outcome: str = "lose"
    end_t: float = 0.0
    peak: int = 1
    low_after: int = 99  # minimum atteint après 6 s
    events: list = field(default_factory=list)  # (t, kind, value)
    frames: list = field(default_factory=list)  # (xs, ys, hues, inside_mask, ring_angle, gap)
    counts: list = field(default_factory=list)  # balles dans l'anneau, par image


def simulate(seed: int, rules: Rules, record: bool = True) -> Result:
    rng = np.random.default_rng(seed)
    prng = random.Random(seed)
    res = Result(seed=seed)
    xs = np.zeros(CAP * 3); ys = np.zeros(CAP * 3); vx = np.zeros(CAP * 3); vy = np.zeros(CAP * 3)
    hue = np.zeros(CAP * 3); ready = np.zeros(CAP * 3); alive = np.zeros(CAP * 3, bool); inside = np.zeros(CAP * 3, bool)
    n = 3  # 3 balles au départ : ça démarre tout de suite
    for k in range(n):
        xs[k], ys[k] = CX + prng.uniform(-60, 60), CY - 60 + prng.uniform(-30, 30)
        a = prng.uniform(0.2, math.pi - 0.2)  # vers le bas
        vx[k], vy[k] = 800 * math.cos(a), 800 * math.sin(a)
        hue[k] = (prng.random() + k * 0.33) % 1
        alive[k] = inside[k] = True
    ang = -math.pi / 2 + prng.uniform(-0.6, 0.6)  # ouverture en haut au départ
    omega = rules.omega * prng.choice([-1, 1])
    gap = math.radians(rules.gap_deg)
    grav = rules.gravity
    dt = 1.0 / (FPS * SUB)
    t = 0.0
    ended = None
    R_in = rules.R - rules.thickness / 2
    while True:
        for _ in range(SUB):
            t += dt
            ang = (ang + omega * dt) % (2 * math.pi)
            idx = np.nonzero(alive[:n])[0]
            vy[idx] += grav * dt
            xs[idx] += vx[idx] * dt
            ys[idx] += vy[idx] * dt
            if ended is not None:
                continue
            ins = idx[inside[idx]]
            dx = xs[ins] - CX; dy = ys[ins] - CY
            d = np.hypot(dx, dy) + 1e-6
            hit = d + rules.ball_r >= R_in
            if hit.any():
                th = np.arctan2(dy[hit], dx[hit]) % (2 * math.pi)
                rel = (th - ang + math.pi) % (2 * math.pi) - math.pi
                in_gap = np.abs(rel) < gap / 2 - (rules.ball_r / rules.R) * 0.6
                hit_ids = ins[hit]
                # balles dans l'ouverture : sortent quand elles ont franchi l'anneau
                gi = hit_ids[in_gap]
                if len(gi):
                    gone = np.hypot(xs[gi] - CX, ys[gi] - CY) - rules.ball_r > rules.R + rules.thickness / 2
                    for k in gi[gone]:
                        inside[k] = False
                        res.events.append((t, "escape", int(np.count_nonzero(inside[:n]))))
                # rebonds
                bi = hit_ids[~in_gap]
                for k in bi:
                    ddx, ddy = xs[k] - CX, ys[k] - CY
                    dd = math.hypot(ddx, ddy)
                    nx, ny = ddx / dd, ddy / dd
                    vn = vx[k] * nx + vy[k] * ny
                    pen = dd + rules.ball_r - R_in
                    xs[k] -= nx * pen; ys[k] -= ny * pen
                    if vn <= 0:
                        continue
                    vx[k] -= 2 * vn * nx; vy[k] -= 2 * vn * ny
                    kick = prng.uniform(-90, 90)
                    vx[k] += -ny * kick; vy[k] += nx * kick
                    s = math.hypot(vx[k], vy[k])
                    tgt = min(max(s, rules.speed_min), rules.speed_max)
                    vx[k] *= tgt / s; vy[k] *= tgt / s
                    if t < ready[k]:
                        continue
                    ready[k] = t + rules.cooldown
                    copies = {"one": 1, "two": 2, "half": 1 if prng.random() < 0.5 else 0}[rules.clone]
                    for _c in range(copies):
                        if np.count_nonzero(inside[:n]) >= CAP or n >= len(xs):
                            break
                        rot = prng.uniform(-0.7, 0.7)
                        c, s_ = math.cos(rot), math.sin(rot)
                        xs[n], ys[n] = xs[k] - nx * 4, ys[k] - ny * 4
                        vx[n] = vx[k] * c - vy[k] * s_
                        vy[n] = vx[k] * s_ + vy[k] * c
                        hue[n] = (hue[k] + 0.045) % 1.0
                        ready[n] = t + rules.cooldown
                        alive[n] = inside[n] = True
                        n += 1
                        if rules.pressure == "gap":
                            gap = min(math.radians(300), gap + math.radians(rules.gap_step))
                        else:
                            grav += rules.grav_step
                        res.events.append((t, "spawn", int(np.count_nonzero(inside[:n]))))
            # balles sorties : retirées une fois hors écran
            out_ids = idx[~inside[idx]]
            if len(out_ids):
                gone = (ys[out_ids] > H + 60) | (xs[out_ids] < -60) | (xs[out_ids] > W + 60)
                alive[out_ids[gone]] = False
            cnt = int(np.count_nonzero(inside[:n]))
            res.peak = max(res.peak, cnt)
            if t > 6:
                res.low_after = min(res.low_after, cnt)
            if cnt >= rules.target:
                res.outcome, ended = "win", t
                res.events.append((t, "win", cnt))
            elif cnt == 0:
                res.outcome, ended = "lose", t
                res.events.append((t, "lose", 0))
            elif t > rules.max_time:
                res.outcome, ended = "timeout", t
        res.counts.append(int(np.count_nonzero(inside[:n])))
        if record:
            m = alive[:n]
            res.frames.append((xs[:n][m].copy(), ys[:n][m].copy(), hue[:n][m].copy(),
                               inside[:n][m].copy(), ang, gap))
        if ended is not None and t - ended > 2.8:
            break
        if ended is None and t > rules.max_time + 1:
            break
    res.end_t = ended if ended is not None else t
    return res


def pick_target(res: Result, want: str):
    """Objectif choisi après coup pour une fin serrée (la trajectoire ne dépend pas de l'objectif).
    win : objectif = pic arrondi à 5 en dessous ; lose : objectif juste au-dessus du pic."""
    if want == "win":
        return max(10, res.peak // 5 * 5)
    return (res.peak // 5 + 1) * 5 + (5 if res.peak % 5 >= 3 else 0)


def score(res: Result, want: str):
    """Évalue une partie simulée sans objectif (target énorme). Renvoie (score, objectif) ou None."""
    res.peak = max(res.counts)
    if res.peak < 25:
        return None
    target = pick_target(res, want)
    counts = res.counts
    if want == "win":
        fi = next(i for i, c in enumerate(counts) if c >= target)
        t_end = fi / FPS
        if not (22 <= t_end <= 42) or counts[int(8 * FPS)] < 8 or target < 40:
            return None
        # frayeur : le compteur a chuté d'au moins 25 % après avoir dépassé 40 % de l'objectif
        best, drop = 0, 0.0
        for c in counts[:fi]:
            best = max(best, c)
            if best >= 0.4 * target:
                drop = max(drop, (best - c) / best)
        return 6 + 10 * min(drop, 0.6) + target / 40 + (2 if 26 <= t_end <= 38 else 0), target
    if res.outcome != "lose" or not (22 <= res.end_t <= 45) or counts[int(8 * FPS)] < 8:
        return None
    peak_t = counts.index(res.peak) / FPS
    if res.end_t - peak_t > 14:  # fin qui traîne après le pic
        return None
    return 8 + (target - res.peak <= 3) * 3 + res.peak / 40 + (2 if 26 <= res.end_t <= 38 else 0), target


def search(n: int, rules: Rules, want: str, start: int = 1):
    from dataclasses import replace
    probe = replace(rules, target=10 ** 6)
    out = []
    for seed in range(start, start + n):
        r = simulate(seed, probe, record=False)
        sc = score(r, want)
        if sc:
            out.append((sc[0], seed, sc[1], r.peak, r.end_t))
    out.sort(reverse=True)
    return out


# ----------------------------------------------------------------- rendu

def render(res: Result, rules: Rules, out: Path, episode: int):
    import cairo
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    tmp_video = out.with_suffix(".video.mp4")
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", str(tmp_video)], stdin=subprocess.PIPE)
    l1, l2 = rules.title()
    end_frame = None
    flash = 0.0
    for e in res.events:
        if e[1] in ("win", "lose"):
            end_frame = int(e[0] * FPS)
    for fi, (xs, ys, hues, ins, ang, gap) in enumerate(res.frames):
        t = fi / FPS
        if end_frame is not None and fi == end_frame:
            flash = 0.55
        cnt = int(np.count_nonzero(ins))
        grad = cairo.RadialGradient(CX, CY, 50, CX, CY, 1100)
        heat = min(1.0, cnt / rules.target)
        grad.add_color_stop_rgb(0, BG[0] + 0.05 * heat, BG[1], BG[2] + 0.08 * heat)
        grad.add_color_stop_rgb(1, 0.01, 0.01, 0.03)
        ctx.set_source(grad); ctx.paint()
        # anneau
        col = hsv((0.55 + t * 0.03) % 1, 0.8, 1)
        a0, a1 = ang + gap / 2, ang - gap / 2 + 2 * math.pi
        if a1 > a0:
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgba(*col, 0.2); ctx.set_line_width(rules.thickness * 3.2)
            ctx.new_sub_path(); ctx.arc(CX, CY, rules.R, a0, a1); ctx.stroke()
            ctx.set_source_rgba(*col, 1); ctx.set_line_width(rules.thickness)
            ctx.new_sub_path(); ctx.arc(CX, CY, rules.R, a0, a1); ctx.stroke()
        # balles
        for x, y, h, i in zip(xs, ys, hues, ins):
            r, g, b = hsv(h, 0.75 if i else 0.3, 1 if i else 0.6)
            ctx.set_source_rgba(r, g, b, 1 if i else 0.5)
            ctx.new_sub_path(); ctx.arc(x, y, rules.ball_r, 0, 2 * math.pi); ctx.fill()
            if i:
                ctx.set_source_rgba(1, 1, 1, 0.55)
                ctx.new_sub_path(); ctx.arc(x - 4, y - 4, rules.ball_r * 0.35, 0, 2 * math.pi); ctx.fill()
        # interface
        text(ctx, l1, W / 2, 190, 66, outline=10)
        text(ctx, l2, W / 2, 262, 40, (1, 0.45, 0.45), outline=6)
        text(ctx, f"CAN IT REACH {rules.target}?", W / 2, 350, 72, (1, 0.85, 0.2), outline=10)
        ccol = (0.4, 1, 0.55) if cnt >= rules.target * 0.75 else (1, 1, 1) if cnt > 3 else (1, 0.3, 0.3)
        text(ctx, f"{cnt}", W / 2, 1640, 190, ccol, outline=12)
        text(ctx, f"/ {rules.target} BALLS", W / 2, 1720, 50, (0.85, 0.85, 0.95), outline=6)
        if end_frame is not None and fi >= end_frame:
            age = (fi - end_frame) / FPS
            s = min(1.0, age * 4)
            if res.outcome == "win":
                text(ctx, "REACHED!", W / 2, CY + 40, 150 * (0.6 + 0.4 * s), (0.4, 1, 0.55), outline=14)
            else:
                text(ctx, "ALL ESCAPED", W / 2, CY + 20, 120 * (0.6 + 0.4 * s), (1, 0.3, 0.3), outline=14)
                text(ctx, f"best: {res.peak} / {rules.target}", W / 2, CY + 110, 58, outline=8)
            if age > 1.2:
                text(ctx, "Next episode: new rule", W / 2, 1820, 46, (1, 0.85, 0.2), outline=6)
        if t < 3.5:
            text(ctx, HOOK, W / 2, 455, 48, (1, 0.85, 0.2), outline=7)
        text(ctx, f"EP. {episode}", 70, 110, 38, (0.75, 0.75, 0.85), align="left", outline=5)
        if flash > 0.01:
            ctx.set_source_rgba(1, 1, 1, flash); ctx.paint(); flash *= 0.8
        proc.stdin.write(surf.get_data())
    proc.stdin.close(); proc.wait()
    return tmp_video


def build_audio(res: Result, path: Path, total: float):
    buf = np.zeros(int(SR * (total + 0.5)))

    def add(sig, t0, gain=1.0):
        i = int(t0 * SR); j = min(len(buf), i + len(sig))
        if i < len(buf):
            buf[i:j] += sig[: j - i] * gain

    last = -1.0
    step = 0
    if MELODY:
        from simu.melodies import MELODIES, midi_freq, music_box
        notes = MELODIES[MELODY]["notes"]
    for t, kind, val in res.events:
        if kind == "spawn" and MELODY:
            if t - last > 0.17:  # la mélodie reste reconnaissable : ~6 notes/s au plus
                add(music_box(midi_freq(notes[step % len(notes)]), SR), t)
                step += 1
                last = t
        elif kind == "spawn" and t - last > 0.045:  # pas plus de ~22 notes/s
            add(pluck(note_freq(val % 15), 0.25, 0.22), t)
            last = t
        elif kind == "escape":
            add(pluck(110, 0.3, 0.18), t)
        elif kind == "win":
            add(chord([523.25, 659.25, 783.99, 1046.5]), t)
        elif kind == "lose":
            add(buzzer(), t)
    buf /= max(1.0, np.abs(buf).max() / 0.9)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((buf * 32767).astype(np.int16).tobytes())


def make(rules: Rules, seed: int, out: Path, episode: int) -> Result:
    res = simulate(seed, rules)
    out.parent.mkdir(parents=True, exist_ok=True)
    video = render(res, rules, out, episode)
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "a.wav"
        build_audio(res, wav, len(res.frames) / FPS)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav), "-c:v", "copy",
                        "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", str(out)], check=True)
    video.unlink()
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clone", default="one", choices=list(CLONES))
    ap.add_argument("--pressure", default="gap", choices=list(PRESSURES))
    ap.add_argument("--target", type=int, default=150)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--search", type=int, default=150)
    ap.add_argument("--want", choices=["win", "lose"], default="win")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--episode", type=int, default=1)
    a = ap.parse_args()
    rules = rules_for(a.clone, a.pressure)
    seed = a.seed
    if seed is None:
        found = search(a.search, rules, a.want)
        for row in found[:10]:
            print("score %.1f seed %d objectif %d pic %d fin %.1fs" % row)
        if not found or not a.out:
            return
        seed, rules.target = found[0][1], found[0][2]
    res = make(rules, seed, a.out, a.episode)
    print(f"graine {seed} : {res.outcome} à {res.end_t:.1f}s, pic {res.peak}")


if __name__ == "__main__":
    main()
