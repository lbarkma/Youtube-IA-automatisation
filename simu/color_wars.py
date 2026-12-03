"""RuleBall format 3 — « Which color wins? »

Une arène carrée en cases colorées, une balle par couleur. Une balle qui touche une case d'une
autre couleur la repeint à sa couleur et rebondit. Au bout du temps, la couleur qui a le plus de
cases gagne. Chaque épisode a sa règle (nombre de couleurs + un « twist ») ; on garde la graine
qui donne la course la plus serrée, avec plusieurs changements de leader.

Usage :
  python -m simu.color_wars --teams 4 --twist underdog --search 60 --out out/c.mp4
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

from simu.balle_chrono import FPS, SR, H, W, chord, note_freq, pluck, text, tick
BG = (0.07, 0.06, 0.13)  # teinte du fond, changée à chaque épisode par simu.ruleball
MELODY = None  # clé de simu.melodies (choisie par simu.ruleball)
HOOK = "PICK YOUR COLOR IN THE COMMENTS!"

SUB = 4
CELL = 32
N = 30  # cases par côté
SIDE = CELL * N
X0, Y0 = (W - SIDE) / 2, 470
COLORS = [("PINK", (1.0, 0.25, 0.62)), ("CYAN", (0.15, 0.85, 1.0)),
          ("YELLOW", (1.0, 0.85, 0.15)), ("GREEN", (0.35, 1.0, 0.4))]
TWISTS = {
    "speed": "EVERY 8s ALL BALLS GET FASTER",
    "split": "EVERY 60 TILES = +1 BALL",
    "underdog": "LAST PLACE MOVES 1.6x FASTER",
}


@dataclass
class Rules:
    teams: int = 4
    twist: str = "underdog"
    duration: float = 40.0
    ball_r: float = 11.0
    speed: float = 640.0
    pierce: int = 5  # cases repeintes d'affilée avant de rebondir (invasions profondes)

    def title(self):
        return TWISTS[self.twist]


@dataclass
class Result:
    seed: int
    winner: int = 0
    shares: list = field(default_factory=list)  # parts finales
    lead_changes: int = 0
    margin: float = 1.0
    events: list = field(default_factory=list)  # (t, kind, team)
    frames: list = field(default_factory=list)  # (grid, balls[(x, y, team)])
    eliminated: bool = False
    swing: float = 0.0  # part maximale atteinte par une couleur pendant la partie
    margin_tiles: int = 0


def initial_grid(teams: int) -> np.ndarray:
    g = np.zeros((N, N), np.int8)
    yy, xx = np.mgrid[0:N, 0:N]
    c = (N - 1) / 2
    if teams == 2:
        g[:, N // 2:] = 1
    elif teams == 4:
        g[(yy < N // 2) & (xx >= N // 2)] = 1
        g[(yy >= N // 2) & (xx < N // 2)] = 2
        g[(yy >= N // 2) & (xx >= N // 2)] = 3
    else:
        ang = (np.arctan2(yy - c, xx - c) + math.pi / 2) % (2 * math.pi)
        g = (ang // (2 * math.pi / teams)).astype(np.int8)
    return g


def simulate(seed: int, rules: Rules, record: bool = True) -> Result:
    rng = random.Random(seed)
    res = Result(seed=seed)
    grid = initial_grid(rules.teams)
    balls = []  # [x, y, vx, vy, team]
    for k in range(rules.teams):
        ys, xs = np.nonzero(grid == k)
        cx, cy = X0 + (xs.mean() + 0.5) * CELL, Y0 + (ys.mean() + 0.5) * CELL
        a = rng.uniform(0, 2 * math.pi)
        balls.append([cx + rng.uniform(-20, 20), cy + rng.uniform(-20, 20),
                      math.cos(a), math.sin(a), k, 0])
    captured = [0] * rules.teams
    dt = 1.0 / (FPS * SUB)
    t = 0.0
    leader = None
    total_frames = int((rules.duration + 3.0) * FPS)
    r = rules.ball_r
    for fi in range(total_frames):
        running = t < rules.duration
        if running:
            counts = np.bincount(grid.ravel(), minlength=rules.teams)
            last = int(np.argmin(counts))
            mult = 1.0
            if rules.twist == "speed":
                mult = 1.0 + 0.12 * int(t // 8)
            for _ in range(SUB):
                t += dt
                for b in balls:
                    sp = rules.speed * mult
                    if rules.twist == "underdog" and b[4] == last:
                        sp *= 1.6
                    b[0] += b[2] * sp * dt
                    b[1] += b[3] * sp * dt
                    # murs
                    if b[0] - r < X0:
                        b[0] = X0 + r; b[2] = abs(b[2])
                    if b[0] + r > X0 + SIDE:
                        b[0] = X0 + SIDE - r; b[2] = -abs(b[2])
                    if b[1] - r < Y0:
                        b[1] = Y0 + r; b[3] = abs(b[3])
                    if b[1] + r > Y0 + SIDE:
                        b[1] = Y0 + SIDE - r; b[3] = -abs(b[3])
                    # cases : 4 points du bord de la balle
                    for px, py, axis, sign in ((b[0] + r, b[1], 0, 1), (b[0] - r, b[1], 0, -1),
                                               (b[0], b[1] + r, 1, 1), (b[0], b[1] - r, 1, -1)):
                        i = int((py - Y0) // CELL); j = int((px - X0) // CELL)
                        if 0 <= i < N and 0 <= j < N and grid[i, j] != b[4]:
                            grid[i, j] = b[4]
                            res.events.append((t, "flip", b[4]))
                            b[5] += 1
                            if b[5] >= rules.pierce:
                                b[5] = 0
                                if axis == 0 and b[2] * sign > 0:
                                    b[2] = -b[2]
                                elif axis == 1 and b[3] * sign > 0:
                                    b[3] = -b[3]
                            # petite déviation : évite les trajectoires en boucle
                            a = math.atan2(b[3], b[2]) + rng.uniform(-0.12, 0.12)
                            b[2], b[3] = math.cos(a), math.sin(a)
                            captured[b[4]] += 1
                            if rules.twist == "split" and captured[b[4]] % 60 == 0 \
                                    and sum(1 for o in balls if o[4] == b[4]) < 3:
                                a2 = a + math.pi / 2
                                balls.append([b[0], b[1], math.cos(a2), math.sin(a2), b[4], 0])
                                res.events.append((t, "split", b[4]))
                            break
            counts = np.bincount(grid.ravel(), minlength=rules.teams)
            lead = int(np.argmax(counts))
            res.swing = max(res.swing, counts.max() / counts.sum())
            if leader is not None and lead != leader and t > 3:
                res.lead_changes += 1
            leader = lead
            if (counts == 0).any():
                res.eliminated = True
            if t >= rules.duration:
                res.events.append((t, "end", lead))
        else:
            t += 1 / FPS
        if record:
            res.frames.append((grid.copy(), [(b[0], b[1], b[4]) for b in balls]))
    counts = np.bincount(grid.ravel(), minlength=rules.teams)
    shares = counts / counts.sum()
    order = np.argsort(-shares)
    res.winner = int(order[0])
    res.shares = shares.tolist()
    res.margin = float(shares[order[0]] - shares[order[1]])
    res.margin_tiles = int(counts[order[0]] - counts[order[1]])
    return res


def score(res: Result, rules: Rules) -> float:
    fair = 1 / rules.teams
    if res.margin_tiles < 2 or res.margin > 0.05 or res.lead_changes < 2:
        return -1
    if res.swing < fair + 0.12:  # il faut de vraies invasions, pas un statu quo
        return -1
    return 10 - res.margin * 100 + min(res.lead_changes, 6) + 20 * (res.swing - fair) - 4 * res.eliminated


def search(n: int, rules: Rules, start: int = 1):
    out = []
    for seed in range(start, start + n):
        r = simulate(seed, rules, record=False)
        sc = score(r, rules)
        if sc > 0:
            out.append((sc, seed, r.winner, r.margin, r.lead_changes))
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
    end_frame = int(rules.duration * FPS)
    flash = 0.0
    names = [COLORS[k][0] for k in range(rules.teams)]
    for fi, (grid, balls) in enumerate(res.frames):
        t = fi / FPS
        if fi == end_frame:
            flash = 0.5
        grad = cairo.RadialGradient(W / 2, H / 2, 50, W / 2, H / 2, 1100)
        grad.add_color_stop_rgb(0, BG[0], BG[1], BG[2])
        grad.add_color_stop_rgb(1, 0.01, 0.01, 0.03)
        ctx.set_source(grad); ctx.paint()
        # cases
        for k in range(rules.teams):
            rr, gg, bb = COLORS[k][1]
            ctx.set_source_rgb(rr * 0.55, gg * 0.55, bb * 0.55)
            ys, xs = np.nonzero(grid == k)
            for i, j in zip(ys, xs):
                ctx.rectangle(X0 + j * CELL + 1, Y0 + i * CELL + 1, CELL - 2, CELL - 2)
            ctx.fill()
        # cadre néon
        ctx.set_source_rgba(1, 1, 1, 0.85); ctx.set_line_width(4)
        ctx.rectangle(X0 - 4, Y0 - 4, SIDE + 8, SIDE + 8); ctx.stroke()
        # balles (couleur vive + contour sombre pour se détacher de leur territoire)
        for x, y, k in balls:
            ctx.set_source_rgb(0.05, 0.05, 0.08)
            ctx.new_sub_path(); ctx.arc(x, y, rules.ball_r + 3, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgb(*COLORS[k][1])
            ctx.new_sub_path(); ctx.arc(x, y, rules.ball_r, 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.7)
            ctx.new_sub_path(); ctx.arc(x - 3, y - 3, rules.ball_r * 0.35, 0, 2 * math.pi); ctx.fill()
        # interface
        text(ctx, "WHICH COLOR WINS?", W / 2, 200, 84, outline=10)
        text(ctx, rules.title(), W / 2, 280, 44, (1, 0.85, 0.2), outline=6)
        if t < 6:
            text(ctx, HOOK, W / 2, 362, 46, (1, 1, 1), outline=7)
        else:
            left = max(0.0, rules.duration - t)
            text(ctx, f"{left:0.1f}s", W / 2, 375, 70, (1, 0.35, 0.35) if left <= 5 else (1, 1, 1), outline=8)
        counts = np.bincount(grid.ravel(), minlength=rules.teams)
        shares = counts / counts.sum()
        # barre de répartition
        bx, by, bw, bh = X0, Y0 + SIDE + 60, SIDE, 56
        x = bx
        for k in range(rules.teams):
            w = bw * shares[k]
            ctx.set_source_rgb(*COLORS[k][1]); ctx.rectangle(x, by, w, bh); ctx.fill()
            x += w
        lead = int(np.argmax(counts))
        for n_, k in enumerate(range(rules.teams)):
            cx = W / 2 + (n_ - (rules.teams - 1) / 2) * (SIDE / rules.teams)
            text(ctx, f"{shares[k] * 100:0.1f}%", cx, by + bh + 80, 52 if k == lead else 44,
                 COLORS[k][1], outline=7)
            text(ctx, names[k], cx, by + bh + 130, 34, COLORS[k][1], outline=5)
        if fi >= end_frame:
            age = (fi - end_frame) / FPS
            s = min(1.0, age * 4)
            name, col = COLORS[res.winner]
            ctx.set_source_rgba(0, 0, 0, 0.45 * s); ctx.rectangle(0, Y0 + SIDE / 2 - 150, W, 260); ctx.fill()
            text(ctx, f"{name} WINS!", W / 2, Y0 + SIDE / 2 + 20, 140 * (0.6 + 0.4 * s), col, outline=14)
            tiles = res.margin_tiles
            text(ctx, f"by {tiles} tile{'s' if tiles > 1 else ''}!", W / 2, Y0 + SIDE / 2 + 90, 56, outline=8)
            if age > 1.0:
                text(ctx, "Next episode: new rule", W / 2, 1860, 44, (1, 0.85, 0.2), outline=6)
        text(ctx, f"EP. {episode}", 70, 110, 38, (0.75, 0.75, 0.85), align="left", outline=5)
        if flash > 0.01:
            ctx.set_source_rgba(1, 1, 1, flash); ctx.paint(); flash *= 0.8
        proc.stdin.write(surf.get_data())
    proc.stdin.close(); proc.wait()
    return tmp_video


def build_audio(res: Result, rules: Rules, path: Path, total: float):
    buf = np.zeros(int(SR * (total + 0.5)))

    def add(sig, t0):
        i = int(t0 * SR); j = min(len(buf), i + len(sig))
        if i < len(buf):
            buf[i:j] += sig[: j - i]

    last = [-1.0] * 4
    base = [0, 2, 4, 7]
    step, last_any = 0, -1.0
    if MELODY:
        from simu.melodies import MELODIES, midi_freq, music_box
        notes = MELODIES[MELODY]["notes"]
    for t, kind, k in res.events:
        if kind == "flip" and MELODY:
            if t - last_any > 0.2:
                add(music_box(midi_freq(notes[step % len(notes)]), SR, amp=0.28), t)
                step += 1
                last_any = t
        elif kind == "flip" and t - last[k] > 0.09:
            add(pluck(note_freq(base[k] + 5 + int(t * 3) % 5), 0.2, 0.16), t)
            last[k] = t
        elif kind == "split":
            add(pluck(note_freq(15), 0.4, 0.3), t)
        elif kind == "end":
            add(chord([523.25, 659.25, 783.99, 1046.5]), t)
    for s in range(1, 6):
        add(tick(), rules.duration - s)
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
        build_audio(res, rules, wav, len(res.frames) / FPS)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav), "-c:v", "copy",
                        "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", str(out)], check=True)
    video.unlink()
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--teams", type=int, default=4, choices=[2, 3, 4])
    ap.add_argument("--twist", default="underdog", choices=list(TWISTS))
    ap.add_argument("--seed", type=int)
    ap.add_argument("--search", type=int, default=60)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--episode", type=int, default=1)
    a = ap.parse_args()
    rules = Rules(teams=a.teams, twist=a.twist)
    seed = a.seed
    if seed is None:
        found = search(a.search, rules)
        for row in found[:10]:
            print("score %.2f seed %d gagnant %d écart %.3f leaders %d" % row)
        if not found or not a.out:
            return
        seed = found[0][1]
    res = make(rules, seed, a.out, a.episode)
    print(f"graine {seed} : {COLORS[res.winner][0]} gagne de {res.margin_tiles} cases")


if __name__ == "__main__":
    main()
