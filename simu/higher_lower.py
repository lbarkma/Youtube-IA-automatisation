"""RuleBall quiz 2 — « Higher or Lower? »

Une chaîne de 6 manches : le pays de gauche montre son chiffre (population ou PIB), celui de droite
est caché ; 3 s pour décider « HIGHER » ou « LOWER », puis révélation, et le pays de droite passe à
gauche. Données : Natural Earth (estimations 2019), indiquées dans la vidéo et la description.
"""

from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

from simu.balle_chrono import H, W, text
from simu.quiz_common import FPS, Encoder, background, draw_country, ease, finish, load_world, rounded, timer_ring

STATS = {
    "pop": ("POPULATION", "pop", "Which has MORE people?"),
    "gdp": ("ECONOMY (GDP)", "gdp", "Which economy is BIGGER?"),
}
ROUNDS = 6
GUESS_S, REVEAL_S = 3.0, 1.5
DISPLAY = {"United States of America": "USA", "United Kingdom": "UK", "Dem. Rep. Congo": "DR Congo",
           "Central African Rep.": "C. African Rep.", "Bosnia and Herz.": "Bosnia"}


def fmt_value(v: float, stat: str) -> str:
    if stat == "gdp":
        v *= 1e6  # gdp_md_est = millions de dollars
        if v >= 1e12:
            return f"${v / 1e12:.1f} trillion"
        return f"${v / 1e9:.0f} billion"
    if v >= 1e9:
        return f"{v / 1e9:.2f} billion"
    if v >= 1e6:
        return f"{v / 1e6:.0f} million" if v >= 1e7 else f"{v / 1e6:.1f} million"
    return f"{v / 1e3:.0f} thousand"


def chain(world: dict, stat: str, episode: int) -> list[str]:
    """Pays connus (60 plus peuplés), écarts de 15 % au moins entre voisins, pas de doublon."""
    key = STATS[stat][1]
    cands = [n for n, d in world.items() if d.get(key, 0) > 0]
    cands.sort(key=lambda n: -world[n]["pop"])
    cands = cands[:70]
    rng = random.Random(episode * 97 + (1 if stat == "gdp" else 0))
    for _ in range(200):
        seq = [rng.choice(cands)]
        while len(seq) < ROUNDS + 1:
            prev = world[seq[-1]][key]
            nxt = [c for c in cands if c not in seq and 1.15 < max(prev, world[c][key]) / min(prev, world[c][key]) < 4]
            if not nxt:
                break
            seq.append(rng.choice(nxt))
        if len(seq) == ROUNDS + 1:
            ups = sum(world[b][key] > world[a][key] for a, b in zip(seq, seq[1:]))
            if 2 <= ups <= 4:
                return seq
    return seq


def make(episode: int, out: Path, bg=(0.07, 0.06, 0.13)) -> dict:
    world = load_world()
    stat = "pop"  # PIB Natural Earth trop inégal (Taïwan en PPA) : population seulement
    label, key, question = STATS[stat]
    seq = chain(world, stat, episode)
    tmp = out.with_suffix(".video.mp4")
    enc = Encoder(tmp)
    ctx = enc.ctx
    ev = []
    top, bottom = tuple(min(1, c * 1.8) for c in bg), tuple(c * 0.55 for c in bg)
    LX, RX, CY = W * 0.27, W * 0.73, 820

    def panel(name, x, value_txt, col=(1, 1, 1), hidden=False, slide=0.0):
        x = x + slide
        rounded(ctx, x - 250, 520, 500, 760, 40)
        ctx.set_source_rgba(1, 1, 1, 0.07)
        ctx.fill()
        draw_country(ctx, world, name, x, CY, 330, fill=col)
        nm = DISPLAY.get(name, name)
        text(ctx, nm.upper(), x, 1080, 54 if len(nm) <= 11 else 40, (1, 1, 1), outline=7)
        if hidden:
            text(ctx, "???", x, 1200, 74, (1, 0.85, 0.2), outline=8)
        else:
            text(ctx, value_txt, x, 1200, 52 if len(value_txt) < 14 else 44, col, outline=7)

    def header(rnd):
        background(ctx, top, bottom)
        text(ctx, "HIGHER OR LOWER?", W / 2, 200, 96, (1, 0.85, 0.2), outline=10)
        text(ctx, f"{label} · 2019 est.", W / 2, 285, 46, (0.8, 0.85, 1), outline=6)
        text(ctx, question, W / 2, 420, 58, (1, 1, 1), outline=7)
        text(ctx, f"STREAK {rnd}/{ROUNDS}", W / 2, 1720, 54, (0.6, 1, 0.65), outline=7)

    for r in range(ROUNDS):
        a, b = seq[r], seq[r + 1]
        va, vb = world[a][key], world[b][key]
        up = vb > va
        ev.append((enc.t, "whoosh"))
        for f in range(int(GUESS_S * FPS)):
            header(r)
            u = ease(f / 8)
            panel(a, LX, fmt_value(va, stat))
            panel(b, RX, "", hidden=True, slide=(1 - u) * 400)
            left = GUESS_S - f / FPS
            if f % FPS == 0:
                ev.append((enc.t, "tick"))
            timer_ring(ctx, W / 2, 1450, 80, left / GUESS_S, str(max(1, math.ceil(left))))
            text(ctx, "HIGHER", W / 2 - 300, 1475, 60, (0.4, 1, 0.5), outline=7)
            text(ctx, "LOWER", W / 2 + 300, 1475, 60, (1, 0.45, 0.4), outline=7)
            if r == 0 and f < 45:
                text(ctx, "HOW LONG CAN YOU GO?", W / 2, 1600, 62, (0.4, 0.95, 1), outline=8)
            enc.push()
        ev.append((enc.t, "ding"))
        verdict, vcol = ("HIGHER", (0.4, 1, 0.5)) if up else ("LOWER", (1, 0.45, 0.4))
        for f in range(int(REVEAL_S * FPS)):
            header(r + 1)
            panel(a, LX, fmt_value(va, stat))
            s = ease(f / 8)
            shown = va + (vb - va) * s
            panel(b, RX, fmt_value(shown, stat), col=vcol)
            text(ctx, verdict + "!", W / 2, 1475, 90 * (0.6 + 0.4 * s), vcol, outline=10)
            enc.push()
    ev.append((enc.t, "win"))
    for f in range(int(3.0 * FPS)):
        background(ctx, top, bottom)
        s = ease(f / 10)
        text(ctx, "WHAT WAS", W / 2, 760, 130 * (0.6 + 0.4 * s), (1, 1, 1), outline=12)
        text(ctx, "YOUR STREAK?", W / 2, 900, 130 * (0.6 + 0.4 * s), (1, 1, 1), outline=12)
        text(ctx, f"0 to {ROUNDS}... be honest!", W / 2, 1060, 60,
             (0.8, 0.85, 1), outline=7)
        text(ctx, "Comment your streak!", W / 2, 1400, 70, (1, 0.85, 0.2), outline=8)
        enc.push()
    enc.close()
    finish(tmp, ev, out)
    return {"stat": stat, "chain": seq, "seed": episode}


def metadata(info: dict, episode: int, used_titles: set[str]) -> tuple[str, str, list[str]]:
    what = "Population" if info["stat"] == "pop" else "Economy"
    titles = [f"Higher Or Lower? Country {what} Edition 🌍", "Higher Or Lower... How Long Is Your Streak?",
              "Only 1% Get A Perfect Streak (Higher Or Lower)", f"Higher Or Lower: Guess The Bigger {what}",
              "Can You Beat This Higher Or Lower Streak?", "Higher Or Lower? Most People Fail Round 4"]
    rng = random.Random(episode)
    rng.shuffle(titles)
    title = next((t for t in titles if t not in used_titles), f"{titles[0]} | Ep. {episode}")
    src = "population" if info["stat"] == "pop" else "GDP"
    desc = (f"Higher or lower? Guess which country has the bigger {src}. 6 rounds — what was your streak? "
            "Comment it below! 👇\n\nData: Natural Earth 2019 estimates.\n\n#shorts #higherorlower #quiz #countries")
    tags = ["higher or lower", "quiz", "countries", "population", "geography", "trivia", "shorts"]
    return title[:100], desc, tags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--out", type=Path, default=Path("out/hl.mp4"))
    a = ap.parse_args()
    print(make(a.episode, a.out))


if __name__ == "__main__":
    main()
