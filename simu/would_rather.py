"""RuleBall quiz 3 — « Would you rather… »

5 dilemmes, écran coupé en deux (rouge / bleu), chrono 4 s par dilemme. Pas de faux pourcentages :
on demande au spectateur de commenter ses 5 réponses (ex. « ABBAB »).
"""

from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

from simu.balle_chrono import H, W, text
from simu.quiz_common import FPS, Encoder, ease, finish, timer_ring

DILEMMAS = [
    ("Be able to fly", "Be invisible"), ("Never use your phone again", "Never watch TV again"),
    ("Be rich but alone", "Be poor with best friends"), ("Know when you will die", "Know how you will die"),
    ("Live without music", "Live without movies"), ("Always be 10 min late", "Always be 20 min early"),
    ("Talk to animals", "Speak every language"), ("Have $1M now", "Have $10K every month"),
    ("Be famous", "Be the best friend of someone famous"), ("Live in the past", "Live in the future"),
    ("Never feel cold again", "Never feel hot again"), ("Read minds", "See the future"),
    ("Eat only pizza forever", "Eat only burgers forever"), ("Have no internet", "Have no hot water"),
    ("Be 3 feet tall", "Be 9 feet tall"), ("Lose all your photos", "Lose all your messages"),
    ("Live on the Moon", "Live under the ocean"), ("Have a pause button", "Have a rewind button"),
    ("Be a genius", "Be super attractive"), ("Never sleep again", "Sleep 16 hours a day"),
    ("Fight 1 horse-sized duck", "Fight 100 duck-sized horses"), ("Have free flights forever", "Have free food forever"),
    ("Be the funniest person", "Be the smartest person"), ("Live without your phone", "Live without your bed"),
    ("Explore space", "Explore the deep ocean"), ("Have a dragon", "Be a dragon"),
    ("Only whisper forever", "Only shout forever"), ("Be stuck in an elevator", "Be stuck on a ski lift"),
    ("Teleport anywhere", "Time travel once"), ("Have no friends at school", "Have no family at home"),
    ("Win the lottery", "Live twice as long"), ("Be a famous YouTuber", "Be a famous athlete"),
    ("Give up chocolate", "Give up cheese"), ("Never get sick", "Never get tired"),
    ("Live in a big city", "Live on a quiet island"), ("Be a superhero", "Be a supervillain"),
    ("See your future kids", "See your past lives"), ("Have super speed", "Have super strength"),
    ("Never be stuck in traffic", "Never get a cold"), ("Lose your memory", "Lose your sight"),
    ("Live in a treehouse", "Live in a castle"), ("Have 1 real friend", "Have 100 fake friends"),
    ("Be always too hot", "Be always too cold"), ("Breathe underwater", "Survive without food"),
    ("Be in a horror movie", "Be in a comedy movie"), ("Know every secret", "Have no one know yours"),
    ("Only eat sweet food", "Only eat salty food"), ("Have a robot butler", "Have a self-driving car"),
    ("Be the youngest", "Be the oldest in your family"), ("Be a kid again", "Be an adult right now"),
]
PER = 5
GUESS_S, AFTER_S = 4.0, 0.6
RED = ((0.93, 0.25, 0.3), (0.62, 0.08, 0.15))
BLUE = ((0.2, 0.5, 1.0), (0.06, 0.2, 0.6))


def pick(episode: int) -> list[tuple[str, str]]:
    """Paquets de 5 qui tournent sur toute la liste avant de revenir (mélange fixé par cycle)."""
    n = len(DILEMMAS) // PER
    cycle, k = divmod(episode, n)
    order = list(range(len(DILEMMAS)))
    random.Random(cycle).shuffle(order)
    return [DILEMMAS[i] for i in order[k * PER:(k + 1) * PER]]


def wrap(s: str, maxc=16) -> list[str]:
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > maxc and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines


def half(ctx, y0, y1, cols, label, s, letter, glow=0.0):
    import cairo
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *cols[0])
    g.add_color_stop_rgb(1, *cols[1])
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.set_source(g)
    ctx.fill()
    if glow:
        ctx.rectangle(0, y0, W, y1 - y0)
        ctx.set_source_rgba(1, 1, 1, glow)
        ctx.fill()
    lines = wrap(label)
    size = 92 if max(len(l) for l in lines) <= 13 else 78
    yc = (y0 + y1) / 2 - (len(lines) - 1) * size * 0.55 + size * 0.35
    for i, l in enumerate(lines):
        text(ctx, l.upper(), W / 2, yc + i * size * 1.1, size * s, (1, 1, 1), outline=10)
    if letter:
        text(ctx, letter, 90, (y1 - 50) if letter == "A" else (y0 + 130), 90, (1, 1, 1), alpha=0.9, outline=8)


def make(episode: int, out: Path, bg=None) -> dict:
    items = pick(episode)
    tmp = out.with_suffix(".video.mp4")
    enc = Encoder(tmp)
    ctx = enc.ctx
    ev = []
    mid = H / 2 + 40
    for qi, (a, b) in enumerate(items):
        ev.append((enc.t, "whoosh"))
        n = int(GUESS_S * FPS)
        for f in range(n + int(AFTER_S * FPS)):
            s = 0.6 + 0.4 * ease(f / 8)
            half(ctx, 0, mid, RED, a, s, "A")
            half(ctx, mid, H, BLUE, b, s, "B")
            # bandeau du haut + « OR »
            ctx.rectangle(0, 0, W, 300)
            ctx.set_source_rgba(0, 0, 0, 0.35)
            ctx.fill()
            text(ctx, "WOULD YOU RATHER...", W / 2, 150, 84, (1, 0.85, 0.2), outline=10)
            text(ctx, f"{qi + 1}/{PER}", W / 2, 245, 54, (1, 1, 1), outline=6)
            ctx.new_path()
            ctx.arc(W / 2, mid, 95, 0, 2 * math.pi)
            ctx.set_source_rgb(0.08, 0.08, 0.12)
            ctx.fill()
            text(ctx, "OR", W / 2, mid + 30, 80, (1, 1, 1))
            if f < n:
                left = GUESS_S - f / FPS
                if f % FPS == 0:
                    ev.append((enc.t, "tick"))
                timer_ring(ctx, W - 130, mid, 70, left / GUESS_S, str(max(1, math.ceil(left))))
            if qi == 0 and f < 50:
                text(ctx, "Comment A or B for each!", W / 2, H - 120, 58, (1, 1, 1), outline=8)
            enc.push()
        ev.append((enc.t - AFTER_S, "pluck" + str(7 + qi)))
    ev.append((enc.t, "win"))
    for f in range(int(3.0 * FPS)):
        half(ctx, 0, mid, RED, "", 1, "")
        half(ctx, mid, H, BLUE, "", 1, "")
        ctx.rectangle(0, 0, W, H)
        ctx.set_source_rgba(0, 0, 0, 0.45)
        ctx.fill()
        s = ease(f / 10)
        text(ctx, "COMMENT YOUR", W / 2, 760, 110 * (0.6 + 0.4 * s), (1, 1, 1), outline=12)
        text(ctx, "5 ANSWERS!", W / 2, 890, 120 * (0.6 + 0.4 * s), (1, 0.85, 0.2), outline=12)
        text(ctx, "like this: ABBAB", W / 2, 1040, 64, (0.85, 0.9, 1), outline=7)
        for k, (a, b) in enumerate(items):
            text(ctx, f"{k + 1}. {a} / {b}", W / 2, 1220 + k * 70, 38, (1, 1, 1), outline=5)
        enc.push()
    enc.close()
    finish(tmp, ev, out)
    return {"dilemmas": items, "seed": episode}


def metadata(info: dict, episode: int, used_titles: set[str]) -> tuple[str, str, list[str]]:
    titles = ["Would You Rather... (Hardest Choices) 🤔", "Would You Rather? #3 Is Impossible",
              "Would You Rather... Comment Your Answers!", "5 Impossible Would You Rather Questions",
              "Would You Rather... Choose Wisely 🤔"]
    rng = random.Random(episode)
    rng.shuffle(titles)
    title = next((t for t in titles if t not in used_titles), f"{titles[0]} | Ep. {episode}")
    desc = ("5 impossible choices. Comment your answers like ABBAB! 👇\n\n"
            "#shorts #wouldyourather #choices #quiz #thisorthat")
    tags = ["would you rather", "this or that", "choices", "quiz", "dilemma", "shorts"]
    return title[:100], desc, tags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--out", type=Path, default=Path("out/wyr.mp4"))
    a = ap.parse_args()
    print(make(a.episode, a.out))


if __name__ == "__main__":
    main()
