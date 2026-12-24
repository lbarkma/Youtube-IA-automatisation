"""RuleBall concept 4 (test 11-13/12) — « oddly satisfying » court (~11 s), sans balles, sans voix.

3 variantes qui tournent : dominos arc-en-ciel en zigzag, tri arc-en-ciel de barres (une note par
échange), formes qui tombent pile dans leur trou. Rendu cairo net, sons calculés (clics, notes).
"""

from __future__ import annotations

import argparse
import colorsys
import math
import random
import subprocess
import wave
from pathlib import Path

import numpy as np

from simu.balle_chrono import SR, H, W, text
from simu.quiz_common import FPS, Encoder, ease, rounded

VARIANTS = ["dominos", "sort", "fit"]
MIN_DUR = 8  # durée minimale acceptée par la vérification (format court qui boucle)


def hue(u, s=0.75, v=1.0):
    return colorsys.hsv_to_rgb(u % 1, s, v)


def bg(ctx, top=(0.1, 0.1, 0.14), bottom=(0.03, 0.03, 0.05)):
    import cairo
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bottom)
    ctx.set_source(g)
    ctx.paint()


def hook(ctx, t, label="WAIT FOR IT..."):
    if t < 2.2:
        a = min(1, (2.2 - t) / 0.4)
        text(ctx, label, W / 2, 300, 70, (1, 1, 1), outline=8, alpha=a)


# ------------------------------------------------------------------ dominos

def dominos(enc, rng, ev):
    ctx = enc.ctx
    rows, per = 7, 15
    gapx, dw, dh = 58, 16, 120
    x0 = (W - (per - 1) * gapx) / 2
    ys = [560 + r * 175 for r in range(rows)]
    pos = []
    for r in range(rows):
        xs = [x0 + k * gapx for k in range(per)]
        if r % 2:
            xs = xs[::-1]
        for x in xs:
            pos.append((x, ys[r], 1 if r % 2 == 0 else -1))
    n = len(pos)
    dt = 0.075
    fall = 0.18
    start = 1.0
    h0 = rng.random()
    for i in range(n):
        ev.append((start + i * dt + fall * 0.8, ("click", 0.5 + 0.5 * i / n)))
    total = start + n * dt + fall + 2.0
    ev.append((start + n * dt + fall + 0.1, ("chord", 0)))
    for f in range(int(total * FPS)):
        t = f / FPS
        bg(ctx)
        hook(ctx, t)
        # quand une ligne finit, le dernier domino pousse le premier de la ligne suivante (on le suggère par un trait)
        for r in range(rows - 1):
            xe = x0 + (per - 1) * gapx if r % 2 == 0 else x0
            ctx.new_path()
            ctx.move_to(xe + (40 if r % 2 == 0 else -40), ys[r] + 6)
            ctx.curve_to(xe + (110 if r % 2 == 0 else -110), ys[r] + 60, xe + (110 if r % 2 == 0 else -110),
                         ys[r + 1] - 60, xe + (40 if r % 2 == 0 else -40), ys[r + 1] + 6)
            ctx.set_source_rgba(1, 1, 1, 0.12)
            ctx.set_line_width(6)
            ctx.stroke()
        for r in range(rows):
            ctx.rectangle(x0 - 50, ys[r] + 4, (per - 1) * gapx + 100, 8)
            ctx.set_source_rgba(1, 1, 1, 0.15)
            ctx.fill()
        for i, (x, y, dirn) in enumerate(pos):
            ti = start + i * dt
            u = 0 if t < ti else min(1, (t - ti) / fall)
            ang = dirn * (u ** 1.6) * math.radians(72)
            col = hue(h0 + i / n * 0.9)
            ctx.save()
            ctx.translate(x + dirn * dw / 2, y)
            ctx.rotate(ang)
            ctx.translate(-dirn * dw / 2, 0)
            rounded(ctx, -dw / 2, -dh, dw, dh, 5)
            ctx.set_source_rgb(*col)
            ctx.fill_preserve()
            ctx.set_source_rgba(1, 1, 1, 0.35 if u < 1 else 0.6)
            ctx.set_line_width(2)
            ctx.stroke()
            ctx.restore()
        if t > total - 2.0:
            a = ease((t - (total - 2.0)) / 0.4)
            text(ctx, "SO SATISFYING...", W / 2, 1720, 70, (1, 1, 1), outline=8, alpha=a)
        enc.push()
    return total


# ------------------------------------------------------------------ tri

def sort_bars(enc, rng, ev):
    ctx = enc.ctx
    n = 48
    vals = list(range(n))
    rng.shuffle(vals)
    steps = []  # (i, j) échanges d'un tri par insertion « cocktail » lisible
    arr = vals[:]
    for i in range(1, n):
        j = i
        while j > 0 and arr[j - 1] > arr[j]:
            arr[j - 1], arr[j] = arr[j], arr[j - 1]
            steps.append((j - 1, j))
            j -= 1
    budget = 7.0
    per_step = budget / len(steps)
    start = 1.0
    bw = (W - 120) / n
    base = 1500
    h0 = rng.random()
    arr = vals[:]
    k = 0
    total = start + budget + 2.6
    last_note = -1
    for f in range(int(total * FPS)):
        t = f / FPS
        target = 0 if t < start else min(len(steps), int((t - start) / per_step))
        hl = set()
        while k < target:
            a, b = steps[k]
            arr[a], arr[b] = arr[b], arr[a]
            hl = {a, b}
            k += 1
        if hl and (t - last_note) > 0.045:
            ev.append((t, ("note", arr[min(hl)] / n)))
            last_note = t
        bg(ctx)
        hook(ctx, t)
        sweep = (t - (start + budget + 0.2)) / 1.2
        for i, v in enumerate(arr):
            h = 180 + v / n * 900
            x = 60 + i * bw
            lit = i in hl or (0 <= sweep and abs(i / n - sweep) < 0.06)
            col = (1, 1, 1) if lit else hue(h0 + v / n * 0.85)
            rounded(ctx, x + 2, base - h, bw - 4, h, min(8, bw / 3))
            ctx.set_source_rgb(*col)
            ctx.fill()
        if sweep > 0 and int(sweep * n) < n and int(sweep * n) % 3 == 0:
            ev.append((t, ("note", sweep)))
        if t > total - 1.6:
            a = ease((t - (total - 1.6)) / 0.4)
            text(ctx, "PERFECTLY SORTED", W / 2, 1700, 70, (1, 1, 1), outline=8, alpha=a)
        enc.push()
    ev.append((start + budget + 0.1, ("chord", 0)))
    return total


# ------------------------------------------------------------------ formes dans les trous

def shape_path(ctx, kind, x, y, r, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.new_path()
    if kind == "square":
        ctx.rectangle(-r * 0.85, -r * 0.85, r * 1.7, r * 1.7)
    elif kind == "triangle":
        for k in range(3):
            a = -math.pi / 2 + k * 2 * math.pi / 3
            (ctx.move_to if k == 0 else ctx.line_to)(r * 1.15 * math.cos(a), r * 1.15 * math.sin(a) + r * 0.2)
        ctx.close_path()
    elif kind == "star":
        for k in range(10):
            rr = r * 1.15 if k % 2 == 0 else r * 0.5
            a = -math.pi / 2 + k * math.pi / 5
            (ctx.move_to if k == 0 else ctx.line_to)(rr * math.cos(a), rr * math.sin(a))
        ctx.close_path()
    elif kind == "heart":
        ctx.move_to(0, r * 0.95)
        ctx.curve_to(-r * 1.4, -r * 0.1, -r * 0.75, -r * 1.2, 0, -r * 0.45)
        ctx.curve_to(r * 0.75, -r * 1.2, r * 1.4, -r * 0.1, 0, r * 0.95)
        ctx.close_path()
    elif kind == "hexagon":
        for k in range(6):
            a = k * math.pi / 3
            (ctx.move_to if k == 0 else ctx.line_to)(r * math.cos(a), r * math.sin(a))
        ctx.close_path()
    elif kind == "diamond":
        ctx.move_to(0, -r * 1.15); ctx.line_to(r * 0.8, 0); ctx.line_to(0, r * 1.15); ctx.line_to(-r * 0.8, 0)
        ctx.close_path()
    elif kind == "cross":
        a, b = r * 0.38, r
        for px, py in [(-a, -b), (a, -b), (a, -a), (b, -a), (b, a), (a, a), (a, b), (-a, b), (-a, a), (-b, a),
                       (-b, -a), (-a, -a)]:
            ctx.line_to(px, py)
        ctx.close_path()
    elif kind == "moon":
        ctx.arc(0, 0, r, 0.6, 2 * math.pi - 0.6)
        ctx.arc_negative(r * 0.55, 0, r * 0.75, 2 * math.pi - 1.25, 1.25)
        ctx.close_path()
    ctx.restore()


def fit(enc, rng, ev):
    ctx = enc.ctx
    kinds = ["square", "triangle", "star", "heart", "hexagon", "diamond", "cross", "moon"]
    rng.shuffle(kinds)
    h0 = rng.random()
    cols = [hue(h0 + k / 8, 0.7) for k in range(8)]
    slots = [(270 + (k % 2) * 540, 760 + (k // 2) * 280) for k in range(8)]
    slots_order = list(range(8))
    rng.shuffle(slots_order)
    r = 85
    start, each = 0.8, 1.05
    total = start + 8 * each + 2.2
    for k in range(8):
        ev.append((start + k * each + 0.62, ("thunk", k / 8)))
    ev.append((start + 8 * each + 0.2, ("chord", 0)))
    for f in range(int(total * FPS)):
        t = f / FPS
        bg(ctx, (0.94, 0.9, 0.82), (0.82, 0.76, 0.66))
        # plateau
        rounded(ctx, 80, 560, W - 160, 1160, 50)
        ctx.set_source_rgb(0.72, 0.52, 0.32)
        ctx.fill()
        rounded(ctx, 100, 580, W - 200, 1120, 40)
        ctx.set_source_rgb(0.8, 0.6, 0.38)
        ctx.fill()
        for k in range(8):
            x, y = slots[slots_order[k]]
            shape_path(ctx, kinds[k], x, y, r + 6)
            ctx.set_source_rgb(0.22, 0.14, 0.08)
            ctx.fill()
        for k in range(8):
            x, y = slots[slots_order[k]]
            t0 = start + k * each
            if t < t0:
                continue
            u = min(1, (t - t0) / 0.62)
            yy = -150 + (y + 150) * (u ** 2)
            rot = (1 - u) * 1.8 * (1 if k % 2 else -1)
            sink = 0 if u < 1 else min(1, (t - t0 - 0.62) / 0.12)
            sc = 1 - 0.06 * sink
            shape_path(ctx, kinds[k], x, yy + 10, r * sc, rot)
            ctx.set_source_rgba(0, 0, 0, 0.25)
            ctx.fill()
            shape_path(ctx, kinds[k], x, yy, r * sc, rot)
            ctx.set_source_rgb(*cols[k])
            ctx.fill_preserve()
            ctx.set_source_rgba(1, 1, 1, 0.5)
            ctx.set_line_width(4)
            ctx.stroke()
            if u >= 1 and t - t0 - 0.62 < 0.3:  # éclat
                a = 1 - (t - t0 - 0.62) / 0.3
                ctx.new_path()
                ctx.arc(x, y, r * (1.2 + 0.6 * (1 - a)), 0, 2 * math.pi)
                ctx.set_source_rgba(1, 1, 1, 0.6 * a)
                ctx.set_line_width(8)
                ctx.stroke()
        if t < 2.2:
            text(ctx, "WAIT FOR IT...", W / 2, 300, 70, (1, 1, 1), outline=8, alpha=min(1, (2.2 - t) / 0.4))
        if t > total - 1.8:
            a = ease((t - (total - 1.8)) / 0.4)
            text(ctx, "PERFECT FIT", W / 2, 1850, 74, (1, 1, 1), outline=9, alpha=a)
        enc.push()
    return total


def audio(ev, total, path):
    buf = np.zeros(int(SR * (total + 0.5)))

    def add(sig, t0):
        i = int(t0 * SR)
        j = min(len(buf), i + len(sig))
        if 0 <= i < len(buf):
            buf[i:j] += sig[: j - i]

    scale = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26, 28, 31, 33, 36]
    for t0, (kind, u) in ev:
        if kind == "click":
            tt = np.arange(int(SR * 0.05)) / SR
            f0 = 1800 + 1600 * u
            add((np.sin(2 * np.pi * f0 * tt) * 0.5 + np.random.default_rng(int(t0 * 1000)).uniform(-1, 1, len(tt)) * 0.3)
                * np.exp(-tt * 140) * 0.45, t0)
        elif kind == "note":
            fq = 261.63 * 2 ** (scale[int(u * (len(scale) - 1))] / 12)
            tt = np.arange(int(SR * 0.25)) / SR
            add((np.sin(2 * np.pi * fq * tt) + 0.3 * np.sin(4 * np.pi * fq * tt)) * np.exp(-tt * 14) * 0.18, t0)
        elif kind == "thunk":
            tt = np.arange(int(SR * 0.25)) / SR
            fq = 120 + 60 * u
            add(np.sin(2 * np.pi * fq * tt) * np.exp(-tt * 22) * 0.6, t0)
            tt2 = np.arange(int(SR * 0.6)) / SR
            add(np.sin(2 * np.pi * (880 + 220 * u) * tt2) * np.exp(-tt2 * 7) * 0.12, t0 + 0.02)
        elif kind == "chord":
            tt = np.arange(int(SR * 2.2)) / SR
            add(sum(np.sin(2 * np.pi * fq * tt) for fq in (523.25, 659.25, 783.99, 1046.5)) * np.exp(-tt * 1.6) * 0.1,
                t0)
    # nappe douce
    tt = np.arange(len(buf)) / SR
    buf += (np.sin(2 * np.pi * 130.8 * tt) + np.sin(2 * np.pi * 196 * tt) + np.sin(2 * np.pi * 261.6 * tt)) * 0.02 \
        * np.clip(tt / 0.8, 0, 1)
    buf /= max(1.0, np.abs(buf).max() / 0.9)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((buf * 32767).astype(np.int16).tobytes())


def make(episode: int, out: Path, bg=None) -> dict:
    variant = VARIANTS[(episode - 1) % len(VARIANTS)]
    rng = random.Random(episode * 59 + 11)
    tmp = out.with_suffix(".video.mp4")
    enc = Encoder(tmp)
    ev = []
    total = {"dominos": dominos, "sort": sort_bars, "fit": fit}[variant](enc, rng, ev)
    enc.close()
    wav = out.with_suffix(".wav")
    audio(ev, total, wav)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(tmp), "-i", str(wav), "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5", "-shortest", str(out)], check=True)
    tmp.unlink(missing_ok=True)
    wav.unlink(missing_ok=True)
    return {"variant": variant, "seed": episode}


def metadata(info: dict, episode: int, used_titles: set[str]) -> tuple[str, str, list[str]]:
    v = info["variant"]
    pool = {"dominos": ["Wait For The Last Domino... 😮‍💨", "105 Rainbow Dominos 🌈", "So Satisfying To Watch 😌"],
            "sort": ["Perfectly Sorted 🌈", "This Is Oddly Satisfying 😌", "Watch Until It's Sorted..."],
            "fit": ["Perfect Fit Every Time 😮‍💨", "Wait For The Last One... 😌", "Oddly Satisfying Perfect Fit"]}[v]
    rng = random.Random(episode)
    rng.shuffle(pool)
    title = next((t for t in pool if t not in used_titles), f"{pool[0]} #{episode}")
    desc = "Watch until the end 😌\n\n#shorts #satisfying #oddlysatisfying #asmr #relaxing"
    tags = ["satisfying", "oddly satisfying", "asmr", "relaxing", "satisfying video", "shorts"]
    return title[:100], desc, tags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--out", type=Path, default=Path("out/satis.mp4"))
    a = ap.parse_args()
    print(make(a.episode, a.out))


if __name__ == "__main__":
    main()
