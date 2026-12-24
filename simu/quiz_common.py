"""Outils communs aux 4 formats quiz de RuleBall (anglais, sans voix, 100 % calculés).

Chaque format écrit ses images dans un Encoder (ffmpeg) et note ses événements sonores
(tick, reveal, win…) ; build_audio en fait une piste, finish assemble image + son.
"""

from __future__ import annotations

import json
import math
import subprocess
import wave
from pathlib import Path

import numpy as np

from simu.balle_chrono import SR, H, W, chord, pluck, text, tick

FPS = 30
DATA = Path(__file__).parent / "data"


def load_world() -> dict:
    return json.loads((DATA / "world.json").read_text())


class Encoder:
    def __init__(self, path: Path):
        import cairo
        self.path = path
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        self.ctx = cairo.Context(self.surf)
        self.n = 0
        self.proc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
             "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)

    @property
    def t(self) -> float:
        return self.n / FPS

    def push(self):
        self.proc.stdin.write(self.surf.get_data())
        self.n += 1

    def close(self):
        self.proc.stdin.close()
        self.proc.wait()


def background(ctx, top, bottom):
    import cairo
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bottom)
    ctx.set_source(g)
    ctx.paint()


def rounded(ctx, x, y, w, h, r):
    ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def timer_ring(ctx, x, y, r, frac, label, col=(1, 0.85, 0.2)):
    """Compte à rebours circulaire : frac = part de temps restante."""
    ctx.new_path()
    ctx.set_line_width(14)
    ctx.set_source_rgba(1, 1, 1, 0.18)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.stroke()
    ctx.set_source_rgb(*(col if frac > 0.34 else (1, 0.3, 0.3)))
    ctx.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * max(0.0, frac))
    ctx.stroke()
    text(ctx, label, x, y + r * 0.38, r * 1.05, (1, 1, 1), outline=6)


def ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def pop(u):
    """Échelle d'apparition qui dépasse un peu puis se pose."""
    u = min(1.0, max(0.0, u))
    return 1 + 0.25 * math.sin(u * math.pi) * (1 - u) if u < 1 else 1.0


# ------------------------------------------------------------------ son

def ding(amp=0.35):
    t = np.arange(int(SR * 0.9)) / SR
    return (np.sin(2 * np.pi * 1318.5 * t) + 0.5 * np.sin(2 * np.pi * 1975.5 * t)) * np.exp(-t * 5) * amp


def wrong(amp=0.3):
    t = np.arange(int(SR * 0.5)) / SR
    return np.sign(np.sin(2 * np.pi * 140 * t)) * np.exp(-t * 6) * amp


def whoosh(amp=0.25):
    t = np.arange(int(SR * 0.35)) / SR
    n = np.random.default_rng(1).uniform(-1, 1, len(t))
    return n * np.sin(np.pi * t / t[-1]) * amp


def build_audio(events: list[tuple[float, str]], total: float, path: Path, bpm: float = 112.0):
    """events = [(t, 'tick'|'ding'|'wrong'|'whoosh'|'win'|'pluckN')] + un fond rythmé léger."""
    buf = np.zeros(int(SR * (total + 0.3)))

    def add(sig, t0):
        i = int(t0 * SR)
        j = min(len(buf), i + len(sig))
        if 0 <= i < len(buf):
            buf[i:j] += sig[: j - i]

    for t0, kind in events:
        if kind == "tick":
            add(tick(0.35), t0)
        elif kind == "ding":
            add(ding(), t0)
        elif kind == "wrong":
            add(wrong(), t0)
        elif kind == "whoosh":
            add(whoosh(), t0)
        elif kind == "win":
            add(chord([523.25, 659.25, 783.99, 1046.5], 2.5, 0.28), t0)
        elif kind.startswith("pluck"):
            add(pluck(220 * 2 ** (int(kind[5:]) / 12), 0.4, 0.25), t0)
    # fond : petite basse + charleston, discret
    beat = 60 / bpm
    k = 0
    while k * beat < total:
        t0 = k * beat
        if k % 2 == 0:
            add(pluck([110, 110, 98, 130.8][(k // 8) % 4], 0.35, 0.16), t0)
        tt = np.arange(int(SR * 0.05)) / SR
        add(np.random.default_rng(k).uniform(-1, 1, len(tt)) * np.exp(-tt * 90) * 0.05, t0 + beat / 2)
        k += 1
    buf /= max(1.0, np.abs(buf).max() / 0.9)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((buf * 32767).astype(np.int16).tobytes())


def finish(video_tmp: Path, events, out: Path):
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                  str(video_tmp)], capture_output=True, text=True, check=True).stdout)
    wav = out.with_suffix(".wav")
    build_audio(events, total, wav)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(video_tmp), "-i", str(wav), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5", "-shortest", str(out)], check=True)
    video_tmp.unlink(missing_ok=True)
    wav.unlink(missing_ok=True)


# ------------------------------------------------------------------ cartes des pays

def country_polys(world: dict, name: str):
    """Polygones (lon, lat) du pays, sans les petites îles lointaines ; gère la ligne de changement de date."""
    polys = [np.array(p, float) for p in world[name]["polys"]]
    lons = np.concatenate([p[:, 0] for p in polys])
    if lons.max() - lons.min() > 180:
        for p in polys:
            p[:, 0] = np.where(p[:, 0] < 0, p[:, 0] + 360, p[:, 0])

    def area(p):
        x, y = p[:, 0], p[:, 1]
        return abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) / 2

    areas = [area(p) for p in polys]
    big = max(areas)
    keep = [p for p, a in zip(polys, areas) if a > big * 0.04]
    if name == "United States of America":  # sans l'Alaska : silhouette reconnaissable
        keep = [p for p in keep if p[:, 1].max() < 52]
    return keep


def draw_country(ctx, world, name, cx, cy, box, fill=(1, 1, 1), stroke=None, alpha=1.0):
    polys = country_polys(world, name)
    allp = np.concatenate(polys)
    lat0 = math.radians(allp[:, 1].mean())
    xs, ys = allp[:, 0] * math.cos(lat0), allp[:, 1]
    w, h = xs.max() - xs.min(), ys.max() - ys.min()
    s = box / max(w, h)
    mx, my = (xs.max() + xs.min()) / 2, (ys.max() + ys.min()) / 2
    ctx.new_path()
    for p in polys:
        for k, (lon, lat) in enumerate(p):
            x = cx + (lon * math.cos(lat0) - mx) * s
            y = cy - (lat - my) * s
            (ctx.move_to if k == 0 else ctx.line_to)(x, y)
        ctx.close_path()
    ctx.set_source_rgba(*fill, alpha)
    if stroke:
        ctx.fill_preserve()
        ctx.set_source_rgba(*stroke, alpha)
        ctx.set_line_width(5)
        ctx.stroke()
    else:
        ctx.fill()
