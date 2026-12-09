"""RuleBall quiz 1 — « Guess the country in 3 seconds »

5 niveaux : la silhouette blanche d'un pays apparaît, chrono 3 s, puis réponse (nom + drapeau si on
l'a dessiné). Les niveaux vont du très connu au difficile. Fin : « How many did you get? ».
Formes : Natural Earth (domaine public), via simu/data/world.json.
"""

from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

from simu.balle_chrono import H, W, text
from simu.quiz_common import FPS, Encoder, background, draw_country, ease, finish, load_world, rounded, timer_ring

TIERS = [
    ["United States of America", "Brazil", "Australia", "India", "Italy", "Japan", "Canada", "Mexico",
     "China", "Russia", "United Kingdom", "France", "Chile", "Argentina", "Spain", "Greenland"],
    ["Germany", "Turkey", "South Africa", "Saudi Arabia", "Madagascar", "Norway", "Sweden", "Iceland",
     "New Zealand", "Philippines", "Vietnam", "Peru", "Colombia", "Mongolia", "Egypt", "Indonesia"],
    ["Ukraine", "Poland", "Morocco", "Iran", "Thailand", "Portugal", "Greece", "Kazakhstan", "Somalia",
     "Cuba", "Ireland", "Finland", "Venezuela", "Pakistan", "Afghanistan", "Nigeria"],
    ["Bolivia", "Ecuador", "Malaysia", "Sri Lanka", "Algeria", "Libya", "Kenya", "Ethiopia", "Namibia",
     "Uruguay", "Nepal", "Iraq", "Austria", "Romania", "Cambodia", "Laos", "Tanzania", "Oman"],
    ["Hungary", "Belarus", "Paraguay", "Zambia", "Yemen", "Syria", "Bulgaria", "Serbia", "Tunisia",
     "Angola", "Myanmar", "Guatemala", "Panama", "Kyrgyzstan", "Botswana", "Croatia", "Lithuania", "Senegal"],
]
LEVEL_NAMES = ["EASY", "MEDIUM", "HARD", "EXPERT", "GENIUS"]
LEVEL_COLS = [(0.3, 0.9, 0.45), (0.35, 0.75, 1), (1, 0.75, 0.2), (1, 0.45, 0.25), (0.85, 0.35, 1)]
DISPLAY = {"United States of America": "USA", "United Kingdom": "UK", "Dem. Rep. Congo": "DR CONGO"}
# noms de simu.country_battle (drapeaux dessinés) quand ils diffèrent
FLAG_KEY = {"United States of America": "USA", "United Kingdom": "UK"}
GUESS_S, REVEAL_S, INTRO_S, OUTRO_S = 3.0, 1.6, 1.4, 3.0


def pick(episode: int, used: set[str]) -> list[str]:
    rng = random.Random(episode * 31 + 7)
    out = []
    for tier in TIERS:
        cands = [c for c in tier if c not in used] or tier
        out.append(rng.choice(cands))
    return out


def flag_name(country: str):
    from simu.country_battle import FLAGS
    key = FLAG_KEY.get(country, country.upper())
    return key if key in FLAGS else None


def make(episode: int, out: Path, bg=(0.07, 0.06, 0.13), used: set[str] | None = None) -> dict:
    from simu.country_battle import flag_ball
    world = load_world()
    answers = pick(episode, used or set())
    tmp = out.with_suffix(".video.mp4")
    enc = Encoder(tmp)
    ctx = enc.ctx
    ev = []
    top, bottom = tuple(min(1, c * 1.8) for c in bg), tuple(c * 0.55 for c in bg)

    def frame_base(level):
        background(ctx, top, bottom)
        text(ctx, "GUESS THE COUNTRY", W / 2, 200, 84, (1, 0.85, 0.2), outline=10)
        # pastilles de niveau
        for k in range(5):
            x = W / 2 + (k - 2) * 120
            ctx.new_path()
            ctx.arc(x, 290, 22, 0, 2 * math.pi)
            if k < level:
                ctx.set_source_rgb(*LEVEL_COLS[k])
            elif k == level:
                ctx.set_source_rgb(1, 1, 1)
            else:
                ctx.set_source_rgba(1, 1, 1, 0.2)
            ctx.fill()

    # intro : le premier pays est déjà là (action dès l'image 1)
    for li, name in enumerate(answers):
        col = LEVEL_COLS[li]
        n_guess = int(GUESS_S * FPS)
        n_rev = int(REVEAL_S * FPS)
        extra = int(INTRO_S * FPS) if li == 0 else 0
        ev.append((enc.t, "whoosh"))
        for f in range(extra + n_guess):
            frame_base(li)
            u = ease(f / 8)
            rounded(ctx, W / 2 - 300, 360, 600, 96, 48)
            ctx.set_source_rgba(*col, 0.9)
            ctx.fill()
            text(ctx, f"LEVEL {li + 1} · {LEVEL_NAMES[li]}", W / 2, 425, 52, (0.05, 0.05, 0.1))
            draw_country(ctx, world, name, W / 2, 900, 640 * (0.7 + 0.3 * u), fill=(1, 1, 1), alpha=u)
            if li == 0 and f < extra + 30:
                text(ctx, "ONLY 1% GET ALL 5", W / 2, 1360, 70, (0.4, 0.95, 1), outline=9)
            g = max(0, f - extra)
            left = GUESS_S - g / FPS
            if f >= extra:
                if g % FPS == 0:
                    ev.append((enc.t, "tick"))
                timer_ring(ctx, W / 2, 1480, 90, left / GUESS_S, str(max(1, math.ceil(left))))
            text(ctx, "Comment your score!", W / 2, 1760, 50, (0.85, 0.85, 0.95), outline=6)
            enc.push()
        ev.append((enc.t, "ding"))
        label = DISPLAY.get(name, name).upper()
        fk = flag_name(name)
        for f in range(n_rev):
            frame_base(li + 1)
            rounded(ctx, W / 2 - 300, 360, 600, 96, 48)
            ctx.set_source_rgba(*col, 0.9)
            ctx.fill()
            text(ctx, f"LEVEL {li + 1} · {LEVEL_NAMES[li]}", W / 2, 425, 52, (0.05, 0.05, 0.1))
            draw_country(ctx, world, name, W / 2, 900, 640, fill=col, stroke=(1, 1, 1))
            s = ease(f / 6)
            size = 110 if len(label) <= 9 else (88 if len(label) <= 13 else 70)
            text(ctx, label, W / 2, 1420, size * (0.6 + 0.4 * s), (1, 1, 1), outline=12)
            if fk:
                flag_ball(ctx, fk, W / 2, 1560, 70 * s)
            enc.push()
    ev.append((enc.t, "win"))
    for f in range(int(OUTRO_S * FPS)):
        frame_base(5)
        s = ease(f / 10)
        text(ctx, "HOW MANY", W / 2, 760, 130 * (0.6 + 0.4 * s), (1, 1, 1), outline=12)
        text(ctx, "DID YOU GET?", W / 2, 900, 130 * (0.6 + 0.4 * s), (1, 1, 1), outline=12)
        for k, name in enumerate(answers):
            text(ctx, f"{k + 1}. {DISPLAY.get(name, name).upper()}", W / 2, 1100 + k * 80, 56, LEVEL_COLS[k], outline=7)
        text(ctx, "Comment your score!", W / 2, 1600, 64, (1, 0.85, 0.2), outline=8)
        enc.push()
    enc.close()
    finish(tmp, ev, out)
    return {"answers": answers, "seed": episode}


def metadata(info: dict, episode: int, used_titles: set[str]) -> tuple[str, str, list[str]]:
    titles = ["Guess The Country In 3 Seconds 🌍", "Only 1% Can Name All 5 Countries 🌍",
              "Can You Guess These Countries By Their Shape?", "Guess The Country... Level 5 Is Impossible",
              "How Good Is Your Geography? 🌍", "Name The Country Before Time Runs Out ⏱️"]
    rng = random.Random(episode)
    rng.shuffle(titles)
    title = next((t for t in titles if t not in used_titles), f"{titles[0]} | Ep. {episode}")
    desc = ("Guess the country from its shape in 3 seconds. 5 levels, from easy to genius.\n"
            "How many did you get? Comment your score! 👇\n\nMap shapes: Natural Earth (public domain).\n\n"
            "#shorts #geography #quiz #countries #guessthecountry")
    tags = ["geography quiz", "guess the country", "country quiz", "flags", "maps", "quiz", "trivia", "shorts"]
    return title[:100], desc, tags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--out", type=Path, default=Path("out/guess.mp4"))
    a = ap.parse_args()
    print(make(a.episode, a.out))


if __name__ == "__main__":
    main()
