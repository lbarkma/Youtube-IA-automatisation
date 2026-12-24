"""RuleBall quiz 4 — « Only 1% can spot it » (jeu des différences)

3 manches : deux images générées l'une au-dessus de l'autre, 3 différences dans celle du bas,
chrono qui raccourcit (7 s, 6 s, 5 s) et différences de plus en plus discrètes. Révélation par cercles.
"""

from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

from simu.balle_chrono import H, W, text
from simu.quiz_common import FPS, Encoder, background, ease, finish, rounded, timer_ring

PALETTE = [(0.95, 0.3, 0.35), (1, 0.75, 0.15), (0.3, 0.8, 0.45), (0.25, 0.6, 1), (0.7, 0.4, 1),
           (1, 0.5, 0.75), (0.2, 0.85, 0.85), (1, 0.55, 0.2)]
KINDS = ["circle", "square", "triangle", "star", "heart", "diamond"]
PW, PH = 960, 640
TOP_Y, BOT_Y = 330, 1010
ROUNDS = [(7.0, 18, "EASY", 1.0), (6.0, 24, "HARD", 0.7), (5.0, 30, "1% ONLY", 0.45)]  # durée, objets, nom, force
REVEAL_S = 1.8


def draw_shape(ctx, kind, x, y, r, col, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.new_path()
    if kind == "circle":
        ctx.arc(0, 0, r, 0, 2 * math.pi)
    elif kind == "square":
        ctx.rectangle(-r * 0.85, -r * 0.85, r * 1.7, r * 1.7)
    elif kind == "triangle":
        for k in range(3):
            a = -math.pi / 2 + k * 2 * math.pi / 3
            (ctx.move_to if k == 0 else ctx.line_to)(r * 1.1 * math.cos(a), r * 1.1 * math.sin(a))
        ctx.close_path()
    elif kind == "star":
        for k in range(10):
            rr = r * 1.1 if k % 2 == 0 else r * 0.45
            a = -math.pi / 2 + k * math.pi / 5
            (ctx.move_to if k == 0 else ctx.line_to)(rr * math.cos(a), rr * math.sin(a))
        ctx.close_path()
    elif kind == "heart":
        ctx.move_to(0, r * 0.9)
        ctx.curve_to(-r * 1.3, -r * 0.1, -r * 0.7, -r * 1.1, 0, -r * 0.4)
        ctx.curve_to(r * 0.7, -r * 1.1, r * 1.3, -r * 0.1, 0, r * 0.9)
        ctx.close_path()
    elif kind == "diamond":
        ctx.move_to(0, -r * 1.1); ctx.line_to(r * 0.8, 0); ctx.line_to(0, r * 1.1); ctx.line_to(-r * 0.8, 0)
        ctx.close_path()
    ctx.set_source_rgb(*col)
    ctx.fill_preserve()
    ctx.set_source_rgba(0, 0, 0, 0.35)
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.restore()


def scene(rng, n):
    objs = []
    tries = 0
    while len(objs) < n and tries < 5000:
        tries += 1
        r = rng.uniform(30, 52)
        x, y = rng.uniform(r + 15, PW - r - 15), rng.uniform(r + 15, PH - r - 15)
        if all(math.hypot(x - o["x"], y - o["y"]) > r + o["r"] + 10 for o in objs):
            objs.append({"kind": rng.choice(KINDS), "x": x, "y": y, "r": r, "col": rng.randrange(len(PALETTE)),
                         "rot": rng.uniform(-0.4, 0.4)})
    return objs


def differences(rng, objs, force):
    """3 changements sur des objets différents ; plus la force est faible, plus c'est discret."""
    mod = [dict(o) for o in objs]
    idx = rng.sample(range(len(objs)), 3)
    kinds = rng.sample(["color", "missing", "shape", "size"], 3)
    for i, kd in zip(idx, kinds):
        o = mod[i]
        if kd == "color":
            o["col"] = (o["col"] + rng.choice([1, 3, 5])) % len(PALETTE)
        elif kd == "missing":
            o["hidden"] = True
        elif kd == "shape":
            o["kind"] = rng.choice([k for k in KINDS if k != o["kind"]])
        elif kd == "size":
            o["r"] = o["r"] * (1 - 0.5 * force) if force > 0.6 else o["r"] * 0.7
    return mod, [(objs[i]["x"], objs[i]["y"], objs[i]["r"]) for i in idx]


def panel(ctx, objs, y0, bgc):
    x0 = (W - PW) / 2
    rounded(ctx, x0, y0, PW, PH, 30)
    ctx.set_source_rgb(*bgc)
    ctx.fill()
    for o in objs:
        if not o.get("hidden"):
            draw_shape(ctx, o["kind"], x0 + o["x"], y0 + o["y"], o["r"], PALETTE[o["col"]], o["rot"])


def make(episode: int, out: Path, bg=(0.07, 0.06, 0.13)) -> dict:
    rng = random.Random(episode * 131 + 5)
    tmp = out.with_suffix(".video.mp4")
    enc = Encoder(tmp)
    ctx = enc.ctx
    ev = []
    top, bottom = tuple(min(1, c * 1.8) for c in bg), tuple(c * 0.55 for c in bg)
    bgc = rng.choice([(0.96, 0.94, 0.88), (0.9, 0.95, 1.0), (0.95, 0.92, 1.0)])
    for ri, (dur, n, name, force) in enumerate(ROUNDS):
        objs = scene(rng, n)
        mod, spots = differences(rng, objs, force)
        ev.append((enc.t, "whoosh"))
        nf = int(dur * FPS)
        for f in range(nf + int(REVEAL_S * FPS)):
            background(ctx, top, bottom)
            text(ctx, "SPOT 3 DIFFERENCES", W / 2, 150, 84, (1, 0.85, 0.2), outline=10)
            text(ctx, f"ROUND {ri + 1}/3 · {name}", W / 2, 250, 56, (1, 1, 1), outline=7)
            panel(ctx, objs, TOP_Y, bgc)
            panel(ctx, mod, BOT_Y, bgc)
            if f < nf:
                left = dur - f / FPS
                if f % FPS == 0:
                    ev.append((enc.t, "tick"))
                timer_ring(ctx, W / 2, 1790, 80, left / dur, str(max(1, math.ceil(left))))
            else:
                g = f - nf
                if g == 0:
                    ev.append((enc.t, "ding"))
                for k, (x, y, r) in enumerate(spots):
                    u = ease((g - k * 5) / 8)
                    if u <= 0:
                        continue
                    ctx.new_path()
                    ctx.set_line_width(10)
                    ctx.set_source_rgb(1, 0.15, 0.2)
                    ctx.arc((W - PW) / 2 + x, BOT_Y + y, (r + 22) * u, 0, 2 * math.pi)
                    ctx.stroke()
                text(ctx, "FOUND THEM ALL?", W / 2, 1810, 70, (0.4, 1, 0.5), outline=8)
            enc.push()
    ev.append((enc.t, "win"))
    for f in range(int(3.0 * FPS)):
        background(ctx, top, bottom)
        s = ease(f / 10)
        text(ctx, "HOW MANY", W / 2, 760, 130 * (0.6 + 0.4 * s), (1, 1, 1), outline=12)
        text(ctx, "DID YOU FIND?", W / 2, 900, 130 * (0.6 + 0.4 * s), (1, 1, 1), outline=12)
        text(ctx, "0 to 9... be honest!", W / 2, 1060, 60, (0.85, 0.9, 1), outline=7)
        text(ctx, "Comment your score!", W / 2, 1400, 70, (1, 0.85, 0.2), outline=8)
        enc.push()
    enc.close()
    finish(tmp, ev, out)
    return {"seed": episode}


def metadata(info: dict, episode: int, used_titles: set[str]) -> tuple[str, str, list[str]]:
    titles = ["Only 1% Can Spot All 9 Differences 👀", "Spot The Difference... Round 3 Is Impossible",
              "Can You Find All The Differences? 👀", "Spot 3 Differences Before Time Runs Out ⏱️",
              "99% Fail Round 3 (Spot The Difference)", "Find The Differences... If You Can 👀"]
    rng = random.Random(episode)
    rng.shuffle(titles)
    title = next((t for t in titles if t not in used_titles), f"{titles[0]} | Ep. {episode}")
    desc = ("3 rounds, 3 differences each, less time every round. How many did you find? Comment your score! 👇\n\n"
            "#shorts #spotthedifference #puzzle #brainteaser #quiz")
    tags = ["spot the difference", "find the difference", "puzzle", "brain teaser", "quiz", "shorts"]
    return title[:100], desc, tags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--out", type=Path, default=Path("out/spot.mp4"))
    a = ap.parse_args()
    print(make(a.episode, a.out))


if __name__ == "__main__":
    main()
