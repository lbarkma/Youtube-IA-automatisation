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
from pathlib import Path

import numpy as np

from intrus.objets import OBJETS, hsv, make_pair, rrect

W, H = 1080, 1920
FPS = 30
SR = 48000
FONT = "Inter"
GRID_TOP, GRID_BOT = 320, 1390
GRID_W, GRID_CX = 880, 500  # à gauche des boutons YouTube (like, commentaires)
# (colonnes, lignes, difficulté, secondes de recherche, étiquette)
LEVELS = [(4, 5, 1, 4.0, "EASY"), (5, 7, 1, 5.0, "EASY"), (6, 8, 2, 5.5, "MEDIUM"),
          (7, 9, 2, 6.0, "HARD"), (8, 11, 3, 7.0, "IMPOSSIBLE")]
REVEAL, SWIPE, END = 1.5, 0.35, 2.6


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


@dataclass
class Episode:
    number: int
    seed: int
    levels: list = field(default_factory=list)
    total: float = 0.0


def build(number: int, seed: int, avoid: list[str] | None = None) -> Episode:
    rng = random.Random(seed)
    pool = [n for n in OBJETS if n not in (avoid or [])]
    if len(pool) < len(LEVELS):
        pool = list(OBJETS)
    objs = rng.sample(pool, len(LEVELS))
    hue0 = rng.random()
    ep = Episode(number, seed)
    t = 0.0
    for i, ((c, r, d, secs, lab), name) in enumerate(zip(LEVELS, objs)):
        normal, odd, dn = make_pair(name, d, rng)
        bg = hsv((hue0 + i * 0.17) % 1, 0.45, 0.95)
        lv = Level(name, c, r, d, secs, lab, normal, odd, dn, rng.randrange(c * r), bg, t)
        ep.levels.append(lv)
        t += secs + REVEAL + SWIPE
    ep.total = t + END
    return ep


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
    _, draw, _ = OBJETS[lv.obj]
    cs, x0, y0 = cell_geom(lv)
    reveal = t_local - lv.secs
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
                rrect(ctx, -cs * 0.46, -cs * 0.46, cs * 0.92, cs * 0.92, cs * 0.14)
                ctx.set_source_rgb(1, 1, 1); ctx.fill()
                draw(ctx, cs * 0.8, lv.odd if is_odd else lv.normal)
                ctx.restore()
            k += 1
    if reveal > 0:
        ctx.set_source_rgba(0.08, 0.06, 0.12, 0.55 * ease(reveal * 4))
        ctx.rectangle(0, GRID_TOP - 20, W, GRID_BOT - GRID_TOP + 40); ctx.fill()
        zmax = max(1.9, 330 / cs)  # la pièce révélée fait au moins ~330 px
        z = 1 + (zmax - 1) * ease(reveal * 3.5) + 0.06 * math.sin(reveal * 14)
        zc = cs * 0.62 * (zmax + 0.06)  # rayon max du zoom : on le garde dans la grille
        zx = min(max(ox, x0 + zc), x0 + cs * lv.cols - zc) if cs * lv.cols > 2 * zc else GRID_CX
        zy = min(max(oy, GRID_TOP + zc), GRID_BOT - zc)
        m = ease(reveal * 3.5)
        ctx.save(); ctx.translate(ox + (zx - ox) * m, oy + (zy - oy) * m); ctx.scale(z, z)
        rrect(ctx, -cs * 0.46, -cs * 0.46, cs * 0.92, cs * 0.92, cs * 0.14)
        ctx.set_source_rgb(1, 1, 1); ctx.fill()
        draw(ctx, cs * 0.8, lv.odd)
        ctx.new_path()
        ctx.arc(0, 0, cs * 0.62, -math.pi / 2, -math.pi / 2 + 2 * math.pi * ease(reveal * 3))
        ctx.set_source_rgb(1, 0.2, 0.25); ctx.set_line_width(cs * 0.09); ctx.stroke()
        ctx.restore()


def header(ctx, ep: Episode, i: int, lv: Level, t: float):
    text(ctx, "FIND THE ODD ONE", W / 2, 150, 92, (1, 1, 1), outline=16)
    col = {"EASY": (0.45, 1, 0.5), "MEDIUM": (1, 0.85, 0.25), "HARD": (1, 0.55, 0.2), "IMPOSSIBLE": (1, 0.3, 0.35)}[lv.label]
    text(ctx, f"LEVEL {i + 1}/{len(ep.levels)} · {lv.label}", W / 2, 250, 62, col, outline=12)
    text(ctx, f"#{ep.number}", W - 70, 80, 34, (1, 1, 1), outline=6, alpha=0.85)


def footer(ctx, lv: Level, t_local: float):
    if t_local < lv.secs:
        left = lv.secs - t_local
        frac = left / lv.secs
        bx, by, bw, bh = GRID_CX - 380, 1425, 760, 40
        rrect(ctx, bx, by, bw, bh, 20); ctx.set_source_rgba(0, 0, 0, 0.25); ctx.fill()
        col = (0.35, 0.95, 0.45) if frac > 0.5 else (1, 0.8, 0.2) if frac > 0.25 else (1, 0.25, 0.3)
        if bw * frac > 40:
            rrect(ctx, bx, by, bw * frac, bh, 20); ctx.set_source_rgb(*col); ctx.fill()
        n = math.ceil(left)
        pulse = 1 + 0.25 * max(0, 1 - (n - left) * 5)
        text(ctx, str(n), GRID_CX, 1580, 130 * pulse, col, outline=16)
    else:
        rv = t_local - lv.secs
        s = ease(rv * 4)
        text(ctx, "FOUND IT?", GRID_CX, 1560, 110 * (0.5 + 0.5 * s), (1, 1, 1), outline=16, alpha=s)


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
        ctx.set_source_rgb(*lv.bg); ctx.paint()
        # fond : léger motif de points
        ctx.set_source_rgba(1, 1, 1, 0.18)
        for yy in range(0, H, 90):
            for xx in range((yy // 90 % 2) * 45, W, 90):
                ctx.arc(xx, yy, 6, 0, 2 * math.pi); ctx.new_sub_path()
        ctx.fill()
        swipe_t = tl - lv.secs - REVEAL
        if t < end_t and swipe_t > 0 and i + 1 < len(ep.levels):
            # glissement vers le niveau suivant
            a = ease(swipe_t / SWIPE)
            draw_level(ctx, lv, lv.secs + REVEAL, -a * W)
            nxt = ep.levels[i + 1]
            draw_level(ctx, nxt, 0.0, (1 - a) * W)
            header(ctx, ep, i, lv, t)
        else:
            draw_level(ctx, lv, tl, cascade=(i == 0))
            header(ctx, ep, i, lv, t)
            if t < end_t:
                footer(ctx, lv, tl)
        if t < 2.2:  # accroche
            a = 1 - ease((t - 1.7) * 2) if t > 1.7 else ease(t * 5)
            ctx.save(); ctx.translate(GRID_CX, 860); ctx.rotate(-0.05); ctx.scale(0.7 + 0.3 * a, 0.7 + 0.3 * a)
            rrect(ctx, -440, -95, 880, 160, 30); ctx.set_source_rgba(1, 0.85, 0.15, a); ctx.fill()
            text(ctx, "ONLY 1% FIND ALL 5", 0, 18, 76, (0.12, 0.1, 0.18), alpha=a)
            ctx.restore()
        if t >= end_t:
            e = t - end_t
            a = ease(e * 3)
            ctx.set_source_rgba(0.08, 0.06, 0.12, 0.75 * a); ctx.paint()
            text(ctx, "HOW MANY", W / 2, 720, 120, (1, 1, 1), outline=16, alpha=a)
            text(ctx, "DID YOU FIND?", W / 2, 850, 110, (1, 1, 1), outline=16, alpha=a)
            text(ctx, "Comment your score /5", W / 2, 1000, 62, (1, 0.85, 0.2), outline=10, alpha=a)
            text(ctx, "New puzzle every day", W / 2, 1120, 54, (0.8, 0.95, 1), outline=8, alpha=ease((e - 0.6) * 3))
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
    prog = rng.choice([[0, 3, 4, 2], [0, 2, 3, 4], [0, 4, 3, 1]])
    beat = 60 / 110 / 2
    t, b = 0.0, 0
    end_t = ep.levels[-1].t0 + ep.levels[-1].secs + REVEAL
    while t < end_t:
        root = prog[(b // 8) % 4]
        k = root + [0, 2, 4, 2, 5, 4, 2, 4][b % 8]
        add(pluck(note(k), 0.35, 0.09), t)
        if b % 8 == 0:
            add(pluck(note(root, 130.81), 1.2, 0.12, 2.5), t)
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
    return {"episode": ep.number, "seed": ep.seed, "duration": round(ep.total, 2),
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
    a = ap.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    ep = build(a.episode, a.seed)
    produce(ep, a.out)
    print(json.dumps(describe(ep), ensure_ascii=False))


if __name__ == "__main__":
    main()
