"""Odd Hunt : Shorts avec de VRAIS jeux différents, en plus de « trouve l'intrus » (intrus/short.py).

27/12, Bryan : « tu fais des vidéos beaucoup trop similaires ». Les 58 premiers Shorts étaient tous le même jeu : seuls
les objets, les couleurs et le titre changeaient. Désormais le JEU change à chaque Short (voir `game_order`), chacun
avec son décor, son rythme, sa musique, son moule de titre et sa description :

  shell   suis le gobelet (3 manches, de plus en plus vite)
  crowd   3 objets à trouver dans une foule d'emojis
  path    ficelles emmêlées : qui attrape le repas ?
  memory  un objet a disparu de l'étagère
  diff    3 différences entre deux images
  count   combien y en a-t-il ? (tout bouge)
  odd     trouve l'intrus (intrus/short.py), un Short sur sept

Les jeux des longues (mot en emojis, tu préfères, calcul, vrai ou faux, drapeaux) ne sont pas repris ici.

  python -m intrus.jeux --game shell --seed 1 --out out/shell.mp4
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

from intrus import longue as L
from intrus import short as S
from intrus.objets import hsv
from intrus.short import FPS, H, SR, W, ease, fit, rrect, sticker, text

GAMES = ["shell", "crowd", "path", "memory", "diff", "count", "odd"]
CX = 500  # centre utile, à gauche des boutons YouTube
END = 1.5
YEL, WHITE, RED = (1, 0.88, 0.2), (1, 1, 1), (1, 0.22, 0.27)
AVOID_LAST = 30
ANIMALS = ("ant bear beetle bird butterfly cat_face chicken cow_face crab dog_face dolphin duck elephant fox frog giraffe "
           "goat hamster hedgehog horse_face koala lady_beetle lion monkey_face mouse_face octopus otter owl panda parrot "
           "peacock penguin pig_face rabbit_face rooster seal shark sloth snail squid tiger_face turkey turtle unicorn "
           "wolf zebra").split()
COUNTED = [a for a in ANIMALS if a not in ("wolf", "mouse_face")]  # pluriels irréguliers
FOODS = ("avocado bacon bagel banana birthday_cake blueberries bread broccoli burrito candy carrot cheese_wedge cherries "
         "chocolate_bar cookie croissant cupcake custard doughnut ear_of_corn french_fries grapes green_apple hamburger "
         "honey_pot hot_dog ice_cream lemon lollipop mango meat_on_bone melon pancakes peach pear pineapple pizza popcorn "
         "poultry_leg pretzel red_apple sandwich shrimp soft_ice_cream spaghetti strawberry sushi taco tangerine waffle "
         "watermelon").split()


# ------------------------------------------------------------------ outils
def game_order(past: list[dict]) -> list[str]:
    """Jeux du moins récent au plus récent (les anciens Shorts, sans champ « game », sont tous « odd »)."""
    last = {g: -1 for g in GAMES}
    for i, e in enumerate(past):
        last[e.get("game") or "odd"] = i
    return sorted(GAMES, key=lambda g: (last[g], GAMES.index(g)))


def clear(e: str) -> bool:
    """Objet au nom court, lisible en grand titre (pas « grinning face with smiling eyes »)."""
    return len(L.ename(e)) <= 14 and "claus" not in e and not re.search(r"(^|_)face_with|smiling|squinting|star-struck|nerd", e)


def fresh(names, past: list[dict], rng: random.Random) -> list[str]:
    """Emojis mélangés au nom clair, sans ceux des derniers Shorts."""
    seen = {o for e in past[-AVOID_LAST:] for o in e.get("objects", [])}
    pool = set(S.emoji_pool())
    out = [n for n in names if n in pool and n not in seen and clear(n)]
    rng.shuffle(out)
    return out


def distinct(cands: list[str], k: int, near=(), gap: float = 24.0) -> list[str]:
    """k emojis qui ne se ressemblent pas et ne portent pas le même nom."""
    out: list[str] = []
    for c in cands:
        others = out + list(near)
        if all(L.ename(c) != L.ename(o) and S.emoji_gap(*sorted((c, o))) >= gap for o in others):
            out.append(c)
            if len(out) == k:
                return out
    raise RuntimeError("plus assez d'emojis neufs pour ce jeu : en ajouter dans intrus/emojis")


def bg(h: float, s: float, v: float):
    """Couleur de fond sans les teintes kaki (0,08-0,3), ternes en sombre."""
    return hsv((0.3 + 0.78 * (h % 1)) % 1, s, v)


def emo(ctx, name, x, y, size, mut=None, rot=0.0, scale=1.0, alpha=1.0):
    if scale < 0.02:  # cairo plante sur une image réduite à presque rien
        return
    n = max(8, round(size * 1.2))
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(size / n * scale, size / n * scale)
    ctx.set_source_surface(sticker(name, mut, n), -n / 2, -n / 2)
    ctx.paint_with_alpha(alpha) if alpha < 1 else ctx.paint()
    ctx.restore()


def ring(ctx, x, y, r, p=1.0, rgb=RED, lw=14):
    if p <= 0:
        return
    ctx.new_path(); ctx.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * min(1, p))
    ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(lw + 8); ctx.stroke_preserve()
    ctx.set_source_rgb(*rgb); ctx.set_line_width(lw); ctx.stroke()


def clock(ctx, x, y, left, total, r=70):
    """Chrono rond : secondes restantes."""
    f = max(0.0, left / total)
    col = (0.35, 0.95, 0.45) if f > 0.5 else YEL if f > 0.25 else RED
    ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(0, 0, 0, 0.55); ctx.fill()
    ctx.arc(x, y, r - 9, -math.pi / 2, -math.pi / 2 + 2 * math.pi * f)
    ctx.set_source_rgb(*col); ctx.set_line_width(16); ctx.stroke()
    text(ctx, str(max(1, math.ceil(left))), x, y + r * 0.36, r * 1.0, WHITE, outline=8)


def vgrad(ctx, top, bottom, y0=0, y1=H, x0=0, x1=W):
    import cairo
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bottom)
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.set_source(g); ctx.fill()


def title(ctx, l1, l2="", y=150, rgb=WHITE, rgb2=YEL, size=96):
    text(ctx, l1, W / 2, y, fit(ctx, l1, size, 940), rgb, outline=18)
    if l2:
        text(ctx, l2, W / 2, y + 78, fit(ctx, l2, 56, 900), rgb2, outline=12)


def tag(ctx, number):
    text(ctx, f"#{number}", W - 70, 40, 30, WHITE, outline=6, alpha=0.85)


# ------------------------------------------------------------------ jeux
class Game:
    kind = ""
    titles: list[str] = []
    hooks: list[str] = []
    descs: list[str] = []
    end = ("COMMENT", "YOUR SCORE")
    tags: list[str] = []
    inst, tempos, drums = "pluck", (104, 116), False

    def __init__(self, number: int, seed: int, past: list[dict]):
        self.number, self.seed, self.past = number, seed, past
        self.rng = random.Random(seed)
        self.hue = self.rng.randrange(10)
        self.look = {"hue": self.hue, "prog": self.rng.randrange(len(S.PROGS)), "tempo": self.rng.randrange(len(self.tempos)),
                     "base": self.rng.randrange(len(S.BASES)), "patt": self.rng.randrange(len(S.PATTS))}
        self.events: list[tuple[float, str]] = []
        self.objects: list[str] = []
        self.make()
        self.body = self.total
        self.total += END
        self.events.append((self.body, "end"))

    def countdown(self, t0: float, secs: float):
        """Un tic par seconde restante, deux fois plus vite à la fin."""
        for k in range(1, int(secs) + 1):
            self.events.append((t0 + secs - k, "tick"))
        self.events += [(t0 + secs - 0.5, "tick2"), (t0 + secs - 1.5, "tick2")]

    def make(self):
        raise NotImplementedError

    def scene(self, ctx, t: float):
        raise NotImplementedError

    def draw(self, ctx, t: float):
        self.scene(ctx, min(t, self.body - 0.001))
        tag(ctx, self.number)
        if t >= self.body:
            a = ease((t - self.body) * 5)
            ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(0.06, 0.05, 0.1, 0.72 * a); ctx.fill()
            for i, s in enumerate(self.end):
                text(ctx, s, CX, 800 + 150 * i, fit(ctx, s, 130, 860), YEL if i == 0 else WHITE, outline=18, alpha=a)
            dy = 14 * math.sin((t - self.body) * 9)
            ctx.move_to(CX - 65, 1060 + dy); ctx.line_to(CX + 65, 1060 + dy); ctx.line_to(CX, 1155 + dy); ctx.close_path()
            ctx.set_source_rgba(*YEL, a); ctx.fill()

    def describe(self) -> dict:
        return {"episode": self.number, "seed": self.seed, "game": self.kind, "look": self.look,
                "objects": self.objects, "duration": round(self.total, 2)}


class Shell(Game):
    kind = "shell"
    tags = ["cup game", "shell game", "follow the cup", "focus test"]
    end = ("DID YOU LOSE IT?", "COMMENT THE ROUND")
    inst, tempos, drums = "marimba", (126, 138), True
    titles = ["Follow The Cup!", "Where Is It Hiding?", "Don't Lose The {obj}!", "Keep Your Eyes On The {obj}!"]
    hooks = ["Round 3 Is Too Fast", "Nobody Wins Round 3", "Watch The Cups", "Only Fast Eyes Win", "Blink And You Lose",
             "Can You Win All 3 Rounds?", "Left, Middle Or Right?", "It Gets Faster"]
    descs = ["Three cups, three rounds, faster every time. Did you keep your eyes on it?\nHidden this time: {names}.\n\n"
             "Comment the round where you lost it!\n\n#shorts #cupgame #shellgame #focus",
             "The classic cup game with a twist: round 3 is brutal. Hidden under the cups: {names}.\n\n"
             "Left, middle or right? Tell me your answers.\n\n#shorts #followthecup #cupchallenge #eyetest",
             "Watch closely, the cups never stop. Prizes: {names}.\n\nHow many rounds did you win?\n\n#shorts #cupgame #challenge #game"]
    X = (205, 500, 795)
    BASE = 1230

    def make(self):
        prizes = distinct(sorted(fresh(S.emoji_pool(), self.past, self.rng)[:90], key=lambda e: -S.hook_gap(e)), 3)
        self.objects = prizes
        self.cols = [hsv((self.hue / 10 + k * 0.31) % 1, 0.82, 0.92) for k in range(3)]
        self.rounds, t = [], 0.0
        for k, (n, sp) in enumerate([(5, 0.42), (8, 0.29), (12, 0.2)]):
            start, swaps, last = self.rng.randrange(3), [], None
            ts = t + 1.3
            for _ in range(n):
                pair = self.rng.choice([p for p in ((0, 1), (1, 2), (0, 2)) if p != last])
                swaps.append((ts, sp, *pair)); self.events.append((ts, "swish")); last = pair
                ts += sp
            pos = start
            for _, _, a, b in swaps:
                pos = b if pos == a else a if pos == b else pos
            ask = 2.4
            self.rounds.append(dict(t0=t, prize=prizes[k], start=start, swaps=swaps, ask=ts, reveal=ts + ask, answer=pos, asks=ask))
            self.countdown(ts, ask)
            self.events += [(t + 1.15, "pop"), (ts + ask, "ding")]
            t = ts + ask + 1.3
            self.events.append((t - 0.2, "whoosh"))
        self.total = t

    def cup(self, ctx, x, y, s, col, lift=0.0):
        import cairo
        ctx.save(); ctx.translate(x, y - lift); ctx.scale(s, s)
        if lift < 40:
            ctx.save(); ctx.scale(1, 0.16); ctx.new_path(); ctx.arc(0, 30, 150, 0, 2 * math.pi); ctx.restore()
            ctx.set_source_rgba(0, 0, 0, 0.3); ctx.fill()
        ctx.new_path(); ctx.move_to(-128, 0); ctx.curve_to(-122, -60, -100, -210, -90, -262)
        ctx.curve_to(-86, -300, 86, -300, 90, -262); ctx.curve_to(100, -210, 122, -60, 128, 0)
        ctx.curve_to(90, 34, -90, 34, -128, 0); ctx.close_path()
        g = cairo.LinearGradient(-128, 0, 128, 0)
        g.add_color_stop_rgb(0, *[v * 0.72 for v in col]); g.add_color_stop_rgb(0.3, *[min(1, v * 1.12 + 0.1) for v in col])
        g.add_color_stop_rgb(1, *[v * 0.62 for v in col])
        ctx.set_source(g); ctx.fill_preserve(); ctx.set_source_rgb(0.1, 0.08, 0.15); ctx.set_line_width(10); ctx.stroke()
        for yy, w in ((-52, 120), (-92, 114)):
            ctx.move_to(-w, yy); ctx.curve_to(-w / 2, yy + 26, w / 2, yy + 26, w, yy)
            ctx.set_source_rgba(1, 1, 1, 0.75); ctx.set_line_width(13); ctx.stroke()
        ctx.restore()

    def scene(self, ctx, t):
        k = max(i for i, r in enumerate(self.rounds) if r["t0"] <= t)
        r = self.rounds[k]; tl = t - r["t0"]
        base = bg(self.hue / 10 + 0.55, 0.75, 0.45)
        vgrad(ctx, [v * 0.45 for v in base], base, 0, 1060)
        ctx.save(); ctx.translate(CX, 700); ctx.new_path(); ctx.arc(0, 0, 560, 0, 2 * math.pi)  # projecteur
        ctx.set_source_rgba(1, 1, 1, 0.07); ctx.fill(); ctx.arc(0, 0, 380, 0, 2 * math.pi); ctx.fill(); ctx.restore()
        vgrad(ctx, (0.72, 0.45, 0.24), (0.42, 0.23, 0.11), 1060, H)  # table en bois
        ctx.set_source_rgba(0.25, 0.12, 0.05, 0.35); ctx.set_line_width(5)
        for yy in (1062, 1330, 1480, 1660):
            ctx.move_to(0, yy); ctx.line_to(W, yy); ctx.stroke()
        name = L.ename(r["prize"])
        asking = r["ask"] <= t < r["reveal"]
        title(ctx, "WHERE IS IT?" if asking else f"FOLLOW THE {name}", f"ROUND {k + 1} OF 3" + ("" if k < 2 else " · TOO FAST"), y=170)
        for i in range(3):
            text(ctx, str(i + 1), self.X[i], 1420, 96, YEL if asking else WHITE, outline=14, alpha=1.0 if asking else 0.35)
        lift = 1 - ease((tl - 0.6) / 0.6) if t < r["swaps"][0][0] else 0.0  # gobelets levés sur la 1re image
        slots = [0, 1, 2]  # slots[c] = place du gobelet c
        moves = {}
        for ts, d, a, b in r["swaps"]:
            if t >= ts + d:
                slots = [b if s == a else a if s == b else s for s in slots]
            elif t >= ts:
                p = (1 - math.cos(math.pi * (t - ts) / d)) / 2
                for c, s in enumerate(slots):
                    if s in (a, b):
                        moves[c] = (s, b if s == a else a, p)
        up = ease((t - r["reveal"]) * 4) if t >= r["reveal"] else 0.0
        if lift > 0.02:
            emo(ctx, r["prize"], self.X[r["start"]], self.BASE - 110, 215, scale=1 + 0.05 * math.sin(tl * 9))
        if up > 0:
            emo(ctx, r["prize"], self.X[r["answer"]], self.BASE - 110, 215)
            ring(ctx, self.X[r["answer"]], self.BASE - 110, 160, (t - r["reveal"]) * 4, (0.25, 0.95, 0.4))
        draws = []
        for c in range(3):
            x, y, s, d = self.X[slots[c]], self.BASE, 1.0, 0
            if c in moves:
                a, b, p = moves[c]
                front = 1 if a < b else -1
                x = self.X[a] + (self.X[b] - self.X[a]) * p
                y = self.BASE + front * (62 if abs(a - b) == 1 else 105) * math.sin(math.pi * p); s = 1 + 0.09 * front * math.sin(math.pi * p); d = front
            draws.append((d, x, y, s, slots[c]))
        for d, x, y, s, slot in sorted(draws):
            lf = 350 * lift + (350 * up if up and slot == r["answer"] else 0)
            self.cup(ctx, x, y, s, self.cols[k], lf)
        if asking:
            clock(ctx, CX, 560, r["reveal"] - t, r["asks"], 92)
        elif up:
            text(ctx, "HERE!", CX, 600, 130, (0.35, 1, 0.5), outline=18)


class Crowd(Game):
    kind = "crowd"
    tags = ["find the emoji", "hidden object", "hidden emoji", "find it"]
    end = ("HOW MANY", "DID YOU FIND?")
    inst, tempos = "box", (112, 122)
    titles = ["Find These 3 Emojis!", "3 Hidden Emojis, {secs} Seconds!", "Find The {obj} In The Crowd!", "Where Is The {obj}?"]
    hooks = ["Your Eyes Are Not Ready", "Total Chaos", "They Are All There", "I Only Found 2", "So Close, Look Again",
             "Can You Find All 3?", "Pause If You Must", "Hidden In Plain Sight"]
    descs = ["Around 100 emojis, only 3 matter. Find: {names}.\n\nHow many did you find before the time ran out?\n\n"
             "#shorts #findtheemoji #hiddenobjects #eyetest",
             "Hidden object challenge! Somewhere in this mess: {names}.\n\nComment which one you found first.\n\n"
             "#shorts #hiddenobject #emojichallenge #puzzle",
             "Scan the crowd, beat the clock. Targets: {names}.\n\nAll 3 without pausing? Tell me!\n\n#shorts #findit #emoji #challenge"]
    SECS = 8.0
    COLS, ROWS, Y0, Y1 = 8, 10, 480, 1500

    def make(self):
        pool = fresh(S.emoji_pool(), self.past, self.rng)
        self.targets = distinct(sorted(pool[:70], key=lambda e: -S.hook_gap(e))[:30], 3, gap=30)
        self.objects = list(self.targets)
        names = {L.ename(t) for t in self.targets}
        fill = [e for e in S.emoji_pool() if L.ename(e) not in names
                and all(S.emoji_gap(*sorted((e, t))) >= 27 for t in self.targets)]
        cells = [(c, r) for c in range(self.COLS) for r in range(self.ROWS)]
        inner = [(c, r) for c, r in cells if 0 < r < self.ROWS - 1]
        while True:  # les 3 cibles sont éloignées les unes des autres
            spots = self.rng.sample(inner, 3)
            if all(abs(a[0] - b[0]) + abs(a[1] - b[1]) >= 5 for i, a in enumerate(spots) for b in spots[:i]):
                break
        cw, ch = 960 / self.COLS, (self.Y1 - self.Y0) / self.ROWS
        self.items, others = [], self.rng.sample(fill, len(cells) - 3)
        for c, r in cells:
            name = self.targets[spots.index((c, r))] if (c, r) in spots else others.pop()
            self.items.append((name, 24 + (c + 0.5) * cw + self.rng.uniform(-16, 16), self.Y0 + (r + 0.5) * ch + self.rng.uniform(-14, 14),
                               self.rng.uniform(118, 146), self.rng.uniform(-0.45, 0.45), self.rng.uniform(0, 6.3)))
        self.rng.shuffle(self.items)
        self.items.sort(key=lambda i: i[0] in self.targets)  # cibles au-dessus : jamais cachées
        self.countdown(0, self.SECS)
        self.events += [(self.SECS + 0.7 * k, "ding") for k in range(3)]
        self.total = self.SECS + 0.7 * 3 + 0.7

    def scene(self, ctx, t):
        col = bg(self.hue / 10, 0.72, 0.6)
        vgrad(ctx, col, [v * 0.55 for v in col])
        title(ctx, "FIND THESE 3", y=125, size=104)
        rrect(ctx, 150, 165, 780, 200, 60); ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve()
        ctx.set_source_rgb(*YEL); ctx.set_line_width(12); ctx.stroke()
        rev = t - self.SECS
        for k, n in enumerate(self.targets):
            emo(ctx, n, 290 + k * 250, 265, 165)
            if rev > 0.7 * k:
                L.check_mark(ctx, 355 + k * 250, 320, 60)
        ctx.rectangle(0, 418, W, 1140); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
        for n, x, y, s, rot, ph in self.items:
            emo(ctx, n, x, y, s, rot=rot + 0.1 * math.sin(3 * t + ph))
        if rev > 0:
            ctx.rectangle(0, 418, W, 1140); ctx.set_source_rgba(0.06, 0.05, 0.1, 0.6 * ease(rev * 4)); ctx.fill()
            for k, tn in enumerate(self.targets):
                p = rev - 0.7 * k
                if p > 0:
                    n, x, y, s, rot, ph = next(i for i in self.items if i[0] == tn)
                    emo(ctx, n, x, y, s, scale=1 + 0.35 * ease(p * 5)); ring(ctx, x, y, s * 0.88, p * 4)
        else:
            f = 1 - t / self.SECS
            rrect(ctx, 40, 385, 1000, 26, 13); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()
            if f > 0.03:
                rrect(ctx, 40, 385, 1000 * f, 26, 13); ctx.set_source_rgb(*((0.35, 0.95, 0.45) if f > 0.5 else YEL if f > 0.25 else RED)); ctx.fill()


class Path_(Game):
    kind = "path"
    tags = ["tangled lines", "follow the line", "maze puzzle", "line puzzle"]
    end = ("DID YOU GET", "ALL 3 RIGHT?")
    inst, tempos = "bass", (92, 100)
    titles = ["Who Gets The {obj}?", "Follow The String!", "Which Line Leads To The {obj}?", "Tangled Strings!"]
    hooks = ["The Last One Is A Mess", "Don't Use Your Finger", "Only Your Eyes", "Guess Before The Timer", "It Looks Easy",
             "I Got It Wrong Twice", "Round 3 Is Pure Chaos", "Can You Trace It?"]
    descs = ["Follow the string with your eyes only. Who gets the {names}?\n\nComment your 3 answers!\n\n#shorts #maze #puzzle #brainteaser",
             "3 tangled puzzles, one hungry winner each time. On the menu: {names}.\n\nHow many did you get right?\n\n"
             "#shorts #followtheline #mazepuzzle #focus",
             "No finger allowed! Trace the line to the {names}.\n\nTell me which round tricked you.\n\n#shorts #tangled #linepuzzle #eyetest"]
    TOP, BOT = 520, 1300

    def make(self):
        animals = distinct(fresh(ANIMALS, [], self.rng), 12, gap=14)
        wanted = distinct(fresh(FOODS, self.past, self.rng), 3, gap=14)
        foods = distinct([f for f in fresh(FOODS, [], self.rng) if f not in wanted], 9, near=wanted, gap=14)
        self.rounds, t = [], 0.0
        for k, (n, lv, secs) in enumerate([(3, 4, 4.0), (4, 5, 5.0), (5, 6, 6.0)]):
            an, fo = [animals.pop() for _ in range(n)], [foods.pop() for _ in range(n - 1)]
            while True:
                rows = [list(range(n))]
                for _ in range(lv):
                    row = rows[-1][:]
                    while row == rows[-1]:
                        self.rng.shuffle(row)
                    rows.append(row)
                target = self.rng.randrange(n)
                if rows[-1][target] != target and len({r[target] for r in rows}) >= min(n, 3):
                    break
            fo.insert(target, wanted[k])
            food = [None] * n
            for i in range(n):
                food[rows[-1][i]] = fo[i]
            xs = [CX + (i - (n - 1) / 2) * (860 / n) for i in range(n)]
            self.rounds.append(dict(t0=t, n=n, an=an, food=food, rows=rows, target=target, xs=xs, secs=secs, want=fo[target],
                                    order=[self.rng.sample(range(n), n) for _ in range(lv)]))
            self.objects.append(fo[target])
            self.countdown(t, secs)
            self.events += [(t + secs, "whoosh"), (t + secs + 1.3, "ding")]
            t += secs + 2.2
        self.total = t

    def seg(self, r, i, j):
        y0 = self.TOP + (self.BOT - self.TOP) * j / (len(r["rows"]) - 1)
        y1 = self.TOP + (self.BOT - self.TOP) * (j + 1) / (len(r["rows"]) - 1)
        x0, x1 = r["xs"][r["rows"][j][i]], r["xs"][r["rows"][j + 1][i]]
        m = (y1 - y0) * 0.5
        return x0, y0, x0, y0 + m, x1, y1 - m, x1, y1

    def points(self, r, i, per=24):
        out = []
        for j in range(len(r["rows"]) - 1):
            x0, y0, a, b, c, d, x1, y1 = self.seg(r, i, j)
            for q in range(per):
                u = q / per; v = 1 - u
                out.append((v**3 * x0 + 3 * v * v * u * a + 3 * v * u * u * c + u**3 * x1,
                            v**3 * y0 + 3 * v * v * u * b + 3 * v * u * u * d + u**3 * y1))
        return out + [(x1, y1)]

    def scene(self, ctx, t):
        k = max(i for i, r in enumerate(self.rounds) if r["t0"] <= t)
        r = self.rounds[k]; tl = t - r["t0"]
        ctx.set_source_rgb(0.98, 0.96, 0.9); ctx.paint()  # papier quadrillé
        ctx.set_source_rgba(0.45, 0.65, 0.9, 0.28); ctx.set_line_width(3)
        for v in range(0, H, 60):
            ctx.move_to(0, v); ctx.line_to(W, v)
            if v < W:
                ctx.move_to(v, 0); ctx.line_to(v, H)
        ctx.stroke()
        head = bg(self.hue / 10, 0.8, 0.62)
        ctx.rectangle(0, 0, W, 300); ctx.set_source_rgb(*head); ctx.fill()
        title(ctx, f"WHO GETS THE {L.ename(r['want'])}?", f"PUZZLE {k + 1} OF 3 · EYES ONLY", y=150)
        line = hsv((self.hue / 10 + 0.45) % 1, 0.75, 0.55)
        lw = 26 if r["n"] < 5 else 21
        for j in range(len(r["rows"]) - 1):
            for i in r["order"][j]:
                x0, y0, *c = self.seg(r, i, j)
                for w, col in ((lw + 16, (0.98, 0.96, 0.9)), (lw, line)):
                    ctx.move_to(x0, y0); ctx.curve_to(*c); ctx.set_source_rgb(*col); ctx.set_line_width(w); ctx.stroke()
        size = min(190, 820 / r["n"])
        rev = tl - r["secs"]
        want = r["rows"][-1][r["target"]]
        for i in range(r["n"]):
            emo(ctx, r["an"][i], r["xs"][i], self.TOP - 95, size, scale=1 + (0.25 * ease((rev - 1.3) * 5) if i == r["target"] and rev > 1.3 else 0))
            if not (i == want and rev > 0):
                emo(ctx, r["food"][i], r["xs"][i], self.BOT + 95, size * (1 + (0.06 * math.sin(tl * 8) if i == want else 0)))
        if rev <= 0:
            ring(ctx, r["xs"][want], self.BOT + 95, size * 0.62, 1, RED, 12)
            clock(ctx, CX, self.BOT + 270, -rev, r["secs"], 72)
        else:
            pts = self.points(r, r["target"])[::-1]
            m = max(1, int(len(pts) * ease(rev / 1.3) if rev < 1.3 else len(pts)))
            ctx.set_line_join(1); ctx.set_line_cap(1); ctx.move_to(*pts[0])
            for p in pts[1:m]:
                ctx.line_to(*p)
            ctx.set_source_rgb(*RED); ctx.set_line_width(lw + 6); ctx.stroke(); ctx.set_line_cap(0)
            x, y = pts[min(m, len(pts) - 1)]
            if rev < 1.3:
                emo(ctx, r["want"], x, y, size * 0.9)
            else:
                ring(ctx, r["xs"][r["target"]], self.TOP - 95, size * 0.72, (rev - 1.3) * 5, (0.2, 0.85, 0.35))
                text(ctx, f"{L.ename(r['an'][r['target']])}!", CX, self.BOT + 290, 110, (0.35, 1, 0.5), outline=18)


class Memory(Game):
    kind = "memory"
    tags = ["memory test", "memory game", "what is missing", "brain training"]
    end = ("HOW IS", "YOUR MEMORY?")
    inst, tempos = "box", (84, 92)
    titles = ["What Disappeared?", "One Is Missing!", "Memory Test!", "Something Is Gone!"]
    hooks = ["Round 3 Broke Me", "Look Carefully", "Can You Remember All 12?", "Goldfish Memory?", "You Have 3 Seconds",
             "Trust Your Memory", "Only 3 Rounds", "It Was Right There"]
    descs = ["Look at the shelf. The curtain closes. One thing is gone... which one?\nMissing in this one: 3 emojis, no spoilers!\n\n"
             "How many rounds did you win?\n\n#shorts #memorytest #memorygame #braintest",
             "3 rounds of memory: 6, 9 then 12 objects, and round 3 moves everything around.\n\nComment your score out of 3!\n\n"
             "#shorts #whatsmissing #memory #brainteaser",
             "Is your memory better than a goldfish? Spot what vanished behind the curtain.\n\nTell me which one got you.\n\n"
             "#shorts #memorychallenge #focus #game"]

    def make(self):
        gones = distinct(fresh(S.emoji_pool(), self.past, self.rng), 3, gap=16)
        items = distinct([e for e in fresh(S.emoji_pool(), [], self.rng) if e not in gones], 24, near=gones, gap=16)
        self.rounds, t = [], 0.0
        for k, (rows, look) in enumerate([(2, 2.2), (3, 2.9), (4, 3.6)]):
            its = [items.pop() for _ in range(rows * 3 - 1)]
            gone = self.rng.randrange(len(its) + 1)
            its.insert(gone, gones[k])
            after = list(range(len(its)))
            if k == 2:  # manche 3 : tout change de place
                self.rng.shuffle(after)
            ask = 2.6
            self.rounds.append(dict(t0=t, rows=rows, items=its, gone=gone, after=after, look=look, open=t + look + 0.9, ask=ask))
            self.objects.append(its[gone])
            self.countdown(t + look + 0.9, ask)
            self.events += [(t + look, "whoosh"), (t + look + 0.55, "whoosh"), (t + look + 0.9 + ask, "ding")]
            t += look + 0.9 + ask + 1.2
        self.total = t

    def scene(self, ctx, t):
        k = max(i for i, r in enumerate(self.rounds) if r["t0"] <= t)
        r = self.rounds[k]; tl = t - r["t0"]
        wall = hsv((self.hue / 10 + 0.08) % 1, 0.35, 0.93)
        ctx.set_source_rgb(*wall); ctx.paint()
        ctx.set_source_rgba(1, 1, 1, 0.22)
        for x in range(0, W, 120):
            ctx.rectangle(x, 0, 60, H)
        ctx.fill()
        n, rows = len(r["items"]), r["rows"]
        y0, y1 = 400, 1430
        rh = min(330, (y1 - y0) / rows)
        top = y0 + ((y1 - y0) - rh * rows) / 2
        rrect(ctx, 50, top - 35, 900, rh * rows + 70, 26); ctx.set_source_rgb(0.5, 0.29, 0.15); ctx.fill()
        rrect(ctx, 80, top - 8, 840, rh * rows + 12, 14); ctx.set_source_rgb(0.32, 0.17, 0.09); ctx.fill()
        for q in range(rows):
            ctx.rectangle(60, top + (q + 1) * rh - 20, 880, 24); ctx.set_source_rgb(0.68, 0.42, 0.22); ctx.fill()
        opened = t >= r["open"] - 0.45
        rev = t - r["open"] - r["ask"]
        size = min(220, rh * 0.78)
        for pos in range(n):
            it = r["after"][pos] if opened else pos
            x, y = 220 + (pos % 3) * 280, top + (pos // 3 + 1) * rh - 20 - size * 0.47
            if opened and it == r["gone"]:
                if rev > 0:
                    emo(ctx, r["items"][it], x, y, size, scale=ease(rev * 5)); ring(ctx, x, y, size * 0.66, rev * 4)
                continue
            emo(ctx, r["items"][it], x, y, size, alpha=0.45 if rev > 0 else 1.0)
        tc = t - (r["t0"] + r["look"])  # rideau : fermé en 0,3 s, rouvert à partir de 0,55 s
        c = ease(tc / 0.3) if tc < 0.5 else 1 - ease((tc - 0.55) / 0.35)
        if tc > 0 and c > 0.01:
            col = hsv((self.hue / 10 + 0.5) % 1, 0.85, 0.7)
            for side in (0, 1):
                w = 470 * c
                x = 40 if side == 0 else 960 - w
                for f in range(8):
                    ctx.rectangle(x + f * w / 8, top - 50, w / 8 + 1, rh * rows + 110)
                    ctx.set_source_rgb(*[v * (0.75 + 0.25 * (f % 2)) for v in col]); ctx.fill()
        if t < r["open"] - 0.45:
            title(ctx, "REMEMBER THESE!", f"ROUND {k + 1} OF 3 · {n} OBJECTS", y=170)
            if tl < r["look"]:
                clock(ctx, CX, 1580, r["look"] - tl, r["look"], 78)
        elif rev <= 0:
            title(ctx, "WHAT DISAPPEARED?", "EVERYTHING MOVED!" if k == 2 else f"ROUND {k + 1} OF 3", y=170)
            clock(ctx, CX, 1580, min(r["ask"], -rev), r["ask"], 78)
        else:
            title(ctx, f"THE {L.ename(r['items'][r['gone']])}!", f"ROUND {k + 1} OF 3", y=170, rgb=(0.35, 1, 0.5))


class Diff(Game):
    kind = "diff"
    tags = ["spot the difference", "find the difference", "3 differences", "observation test"]
    end = ("DID YOU SEE", "ALL 3?")
    inst, tempos = "marimba", (100, 108)
    titles = ["3 Differences, {secs} Seconds!", "Spot 3 Differences!", "Same Picture?", "Find What Changed!"]
    hooks = ["The Last One Is Sneaky", "Look Twice", "Top Or Bottom?", "Almost Nobody Sees All 3", "Can You Beat The Clock?",
             "Two Are Easy, One Is Not", "They Are Not The Same", "Compare Carefully"]
    descs = ["Two pictures, 3 changes. Did you see them all?\nIn the picture: {names} and more.\n\nComment how many you found!\n\n"
             "#shorts #spotthedifference #findthedifference #puzzle",
             "Compare the top and the bottom before the time runs out. Watch the {names}.\n\nWhich one did you miss?\n\n"
             "#shorts #3differences #eyetest #brainteaser",
             "They look the same. They are not. Clues: {names}.\n\n3 out of 3? Tell me!\n\n#shorts #differences #observation #challenge"]
    SECS = 10.0
    PW, PH, PX, PY = 940, 560, 30, (330, 925)
    SCENES = [((0.45, 0.78, 1.0), (0.5, 0.82, 0.38)), ((1.0, 0.72, 0.5), (0.95, 0.82, 0.55)), ((0.2, 0.2, 0.48), (0.3, 0.32, 0.6)),
              ((0.75, 0.92, 1.0), (0.93, 0.97, 1.0)), ((0.72, 0.6, 0.95), (0.4, 0.62, 0.45))]

    def make(self):
        new = fresh(S.emoji_pool(), self.past, self.rng)
        hued = distinct([e for e in new if S.hook_gap(e) >= 26], 1)[0]
        # objet retourné : le demi-tour ou le miroir doit se voir (une fleur ronde retournée est identique)
        turned, mut = next((e, m) for e in new for m in (("mirror",), ("rot", 180))
                           if e != hued and L.is_asym(e) and L.img_diff(e, None, e, m) >= 26 and S.emoji_gap(*sorted((e, hued))) >= 20)
        rest = distinct([e for e in new if e not in (hued, turned)], 2, near=(hued, turned), gap=20)
        swapped, other = rest
        fill = distinct([e for e in fresh(S.emoji_pool(), [], self.rng) if e not in (hued, turned, *rest)], 9,
                        near=(hued, turned, *rest), gap=20)
        self.sc = self.rng.randrange(len(self.SCENES)); self.look["scene"] = self.sc
        cells = [(c, r) for r in range(3) for c in range(4)]
        while True:  # les 3 changements ne se touchent pas
            self.changes = self.rng.sample(range(12), 3)
            if min(math.dist(cells[a], cells[b]) for i, a in enumerate(self.changes) for b in self.changes[:i]) > 1.1:
                break
        place = dict(zip(self.changes, (hued, swapped, turned)))
        self.items = [[place.get(i) or fill.pop(), self.PW * (c + 0.5) / 4 + self.rng.uniform(-24, 24),
                       self.PH * (r + 0.5) / 3 + self.rng.uniform(-12, 12), self.rng.uniform(148, 172), None]
                      for i, (c, r) in enumerate(cells)]
        self.right = [list(i) for i in self.items]
        i_hue, i_swap, i_turn = self.changes
        self.right[i_hue][4], self.right[i_swap][0], self.right[i_turn][4] = ("hue", 0.5), other, mut
        self.objects = [self.items[i][0] for i in self.changes]
        self.countdown(0, self.SECS)
        self.events += [(self.SECS + 0.8 * k, "ding") for k in range(3)]
        self.total = self.SECS + 0.8 * 3 + 0.5

    def picture(self, ctx, y, items, t):
        sky, ground = self.SCENES[self.sc]
        ctx.save(); rrect(ctx, self.PX, y, self.PW, self.PH, 34); ctx.clip_preserve()
        ctx.set_source_rgb(*sky); ctx.fill()
        ctx.move_to(self.PX, y + self.PH * 0.55)
        ctx.curve_to(self.PX + 300, y + self.PH * 0.4, self.PX + 600, y + self.PH * 0.7, self.PX + self.PW, y + self.PH * 0.5)
        ctx.line_to(self.PX + self.PW, y + self.PH); ctx.line_to(self.PX, y + self.PH); ctx.close_path()
        ctx.set_source_rgb(*ground); ctx.fill()
        for i, (n, x, yy, s, mut) in enumerate(items):  # même balancement en haut et en bas
            emo(ctx, n, self.PX + x, y + yy + 7 * math.sin(2.6 * t + i * 1.7), s, mut, rot=0.07 * math.sin(2.1 * t + i * 2.3))
        ctx.restore()
        rrect(ctx, self.PX, y, self.PW, self.PH, 34); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(12); ctx.stroke()

    def scene(self, ctx, t):
        ctx.set_source_rgb(*bg(self.hue / 10 + 0.6, 0.7, 0.42)); ctx.paint()
        rev = t - self.SECS
        found = sum(rev > 0.8 * k for k in range(3)) if rev > 0 else 0
        title(ctx, "3 DIFFERENCES", f"{found} / 3" if found else f"YOU HAVE {int(self.SECS)} SECONDS", y=165, size=110)
        self.picture(ctx, self.PY[0], self.items, t); self.picture(ctx, self.PY[1], self.right, t)
        for k, i in enumerate(self.changes):
            p = rev - 0.8 * k
            if p > 0:
                _, x, y, s, _ = self.items[i]
                for top in self.PY:
                    ring(ctx, self.PX + x, top + y, s * 0.6, p * 4)
        if rev <= 0:
            clock(ctx, CX, 1580, -rev, self.SECS, 78)


class Count(Game):
    kind = "count"
    tags = ["counting game", "how many", "counting challenge", "focus test"]
    end = ("WHAT WAS", "YOUR COUNT?")
    inst, tempos, drums = "chip", (118, 128), True
    titles = ["How Many {objs}?", "Count The {objs}!", "Counting Test!", "Quick! How Many {objs}?"]
    hooks = ["They Won't Stop Moving", "Most People Miss One", "Two Rounds Only", "No Pausing Allowed", "Count Fast",
             "Were You Right?", "It Looks So Easy", "Round 2 Is Crowded"]
    descs = ["Count fast, they never stop moving! This time: {names}.\n\nWhat did you get in round 2?\n\n#shorts #counting #braintest #focus",
             "Two rounds, one simple question: how many? Featuring {names}.\n\nComment your number before the answer!\n\n"
             "#shorts #howmany #countingchallenge #eyetest",
             "Easy until everything moves. Keep count of the right ones among {names}.\n\nWere you right?\n\n#shorts #count #puzzle #challenge"]

    def make(self):
        self.rounds, t, near = [], 0.0, []
        pool, others = fresh(COUNTED, self.past, self.rng), fresh(ANIMALS, [], self.rng)
        for k, (cols, rows, lo, hi, secs) in enumerate([(4, 5, 5, 8, 5.0), (5, 7, 9, 13, 7.0)]):
            tgt = distinct(pool, 1, near=near, gap=20)[0]
            d1, d2 = distinct(others, 2, near=near + [tgt], gap=20)
            near += [tgt, d1, d2]
            n = self.rng.randint(lo, hi)
            cells = [(c, r) for c in range(cols) for r in range(rows)]
            self.rng.shuffle(cells)
            m = min(len(cells), n + (9 if k == 0 else 18))
            cw, ch = 900 / cols, 1060 / rows
            items = []
            for i, (c, r) in enumerate(cells[:m]):
                items.append((tgt if i < n else self.rng.choice((d1, d2)), 50 + (c + 0.5) * cw, 380 + (r + 0.5) * ch,
                              self.rng.uniform(0, 6.3), self.rng.uniform(1.6, 2.6) * self.rng.choice((-1, 1))))
            tg = sorted(items[:n], key=lambda i: (round(i[2] / ch), i[1]))
            self.rounds.append(dict(t0=t, tgt=tgt, items=items, order=tg, n=n, secs=secs, size=min(cw, ch) * 0.86, amp=min(cw, ch) * 0.16))
            self.objects.append(tgt)
            self.countdown(t, secs)
            self.events += [(t + secs + 0.13 * j, "pop") for j in range(n)] + [(t + secs + 0.13 * n + 0.1, "ding")]
            t += secs + 0.13 * n + 1.4
        self.total = t

    def scene(self, ctx, t):
        k = max(i for i, r in enumerate(self.rounds) if r["t0"] <= t)
        r = self.rounds[k]; tl = t - r["t0"]
        c1, c2 = hsv((0.52 + self.hue * 0.028) % 1, 0.65, 0.95), hsv((0.6 + self.hue * 0.028) % 1, 0.85, 0.45)
        vgrad(ctx, c1, c2)
        ctx.set_source_rgba(1, 1, 1, 0.16)
        for b in range(26):  # bulles qui montent
            x = (b * 397 + 60) % W + 20 * math.sin(t * 1.5 + b)
            y = H - ((t * (70 + b % 5 * 26) + b * 211) % (H + 100))
            ctx.new_sub_path(); ctx.arc(x, y, 9 + b % 4 * 7, 0, 2 * math.pi)
        ctx.fill()
        rev = tl - r["secs"]
        tm = min(tl, r["secs"])  # tout se fige pour compter
        name = L.plural(L.ename(r["tgt"]))
        done = rev > 0.13 * r["n"] + 0.1
        title(ctx, f"{r['n']} {name}!" if done else f"HOW MANY {name}?", f"ROUND {k + 1} OF 2", y=190, rgb=(0.35, 1, 0.5) if done else WHITE)
        pos = {}
        for it in r["items"]:
            n, x, y, ph, w = it
            xx, yy = x + r["amp"] * math.sin(w * tm + ph), y + r["amp"] * 0.8 * math.cos(w * 1.2 * tm + ph)
            pos[id(it)] = (xx, yy)
            emo(ctx, n, xx, yy, r["size"], rot=0.18 * math.sin(3 * tm + ph), alpha=0.3 if rev > 0 and n != r["tgt"] else 1.0)
        if rev > 0:
            for j, it in enumerate(r["order"]):
                p = rev - 0.13 * j
                if p > 0:
                    x, y = pos[id(it)]
                    ctx.new_path(); ctx.arc(x + r["size"] * 0.3, y + r["size"] * 0.3, 40 * ease(p * 8), 0, 2 * math.pi)
                    ctx.set_source_rgb(*RED); ctx.fill_preserve(); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(6); ctx.stroke()
                    text(ctx, str(j + 1), x + r["size"] * 0.3, y + r["size"] * 0.3 + 17, 46, WHITE)
        else:
            clock(ctx, CX, 1560, -rev, r["secs"], 78)


CLASSES = {c.kind: c for c in (Shell, Crowd, Path_, Memory, Diff, Count)}


def build(kind: str, number: int, seed: int, past: list[dict] | None = None) -> Game:
    return CLASSES[kind](number, seed, past or [])


def first_frame(g: Game):
    import cairo
    from PIL import Image
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    g.draw(cairo.Context(surf), 0.0)
    return Image.frombuffer("RGB", (W, H), bytes(surf.get_data()), "raw", "BGRX", 0, 1)


def nice(e: str) -> str:
    return L.ename(e).title()


def metadata(g: Game, used: set[str]) -> tuple[str, str]:
    """Titre jamais publié (moule du jeu × accroche) et description du jeu."""
    from intrus.anti_doublon import base_title
    rng = random.Random(g.seed)
    same = [e.get("title", "") for e in g.past if (e.get("game") or "odd") == g.kind]
    fill = {"obj": nice(g.objects[0]), "objs": L.plural(L.ename(g.objects[0])).title(), "secs": int(getattr(g, "SECS", 0))}
    k = len(same) % len(g.titles)  # moules à tour de rôle, accroche absente des 5 derniers Shorts du même jeu
    cands = [(a.format(**fill), b) for a in g.titles[k:] + g.titles[:k] for b in rng.sample(g.hooks, len(g.hooks))]
    t = next((f"{a} {b}" for old in (same[-5:], []) for a, b in cands
              if base_title(f"{a} {b}") not in used and not any(b in o for o in old)),
             f"{g.titles[0].format(**fill)} Puzzle {g.number}")
    names = ", ".join(L.ename(o).lower() for o in g.objects)
    return f"{t} #{g.number}"[:100], g.descs[desc_index(g)].format(names=names)


def desc_index(g: Game) -> int:
    n = sum((e.get("game") or "odd") == g.kind for e in g.past)
    return n % len(g.descs)


# ------------------------------------------------------------------ rendu et son
def render(g: Game, out: Path) -> Path:
    import cairo
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    tmp = out.with_suffix(".video.mp4")
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    for fi in range(int(g.total * FPS)):
        g.draw(ctx, fi / FPS)
        proc.stdin.write(surf.get_data())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError("ffmpeg : rendu échoué")
    return tmp


def voice(kind: str, f: float, dur: float, amp: float) -> np.ndarray:
    """Un instrument par jeu."""
    t = np.arange(int(SR * dur)) / SR
    if kind == "marimba":
        w = np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + 0.35 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t * 26)
    elif kind == "box":
        w = (np.sin(4 * np.pi * f * t) + 0.45 * np.sin(8.02 * np.pi * f * t)) * np.exp(-t * 5) * 0.8
    elif kind == "bass":
        w = (np.sin(np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * t) + 0.2 * np.sin(3 * np.pi * f * t)) * np.exp(-t * 6)
    elif kind == "chip":
        w = np.sign(np.sin(2 * np.pi * f * t)) * 0.35 * np.exp(-t * 8)
    else:
        w = np.sin(2 * np.pi * f * t) * np.exp(-t * 10)
    return w * np.minimum(1, t * 250) * amp


def build_audio(g: Game, path: Path):
    buf = np.zeros(int(SR * (g.total + 0.3)))
    noise = np.random.default_rng(g.seed)

    def add(sig, t0):
        i = int(t0 * SR); j = min(len(buf), i + len(sig))
        if 0 <= i < len(buf):
            buf[i:j] += sig[: j - i]

    prog, patt, base = S.PROGS[g.look["prog"]], S.PATTS[g.look["patt"]], S.BASES[g.look["base"]]
    beat = 60 / g.tempos[g.look["tempo"]] / 2
    k = np.arange(int(SR * 0.16)) / SR
    kick = np.sin(2 * np.pi * (50 * k + 9 * (1 - np.exp(-k * 28)))) * np.exp(-k * 20) * 0.3
    t, b = 0.0, 0
    while t < g.body:
        root = prog[(b // 8) % 4]
        add(voice(g.inst, S.note(root + patt[b % 8], base), 0.5, 0.11), t)
        if b % 8 == 0:
            add(voice("bass", S.note(root, base), 1.0, 0.12), t)
        if g.drums:
            if b % 4 == 0:
                add(kick, t)
            if b % 4 == 2:
                add(noise.uniform(-1, 1, int(SR * 0.05)) * np.exp(-np.arange(int(SR * 0.05)) / SR * 80) * 0.07, t)
        t += beat; b += 1
    sw = np.arange(int(SR * 0.16)) / SR
    for t0, kind in g.events:
        if kind == "tick":
            add(S.tick(), t0)
        elif kind == "tick2":
            add(S.tick(2300, 0.22), t0)
        elif kind == "ding":
            add(S.ding(), t0)
        elif kind == "whoosh":
            add(S.whoosh(), t0)
        elif kind == "pop":
            add(S.pluck(620, 0.12, 0.22, 26), t0)
        elif kind == "swish":
            n = np.convolve(noise.uniform(-1, 1, len(sw)), np.ones(18) / 18, mode="same")
            add(n * np.sin(np.pi * sw / sw[-1]) * 0.55, t0)
        elif kind == "end":
            for j, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
                add(S.pluck(f, 1.4, 0.2, 2), t0 + j * 0.08)
    buf /= max(1.0, np.abs(buf).max() / 0.9)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((buf * 32767).astype(np.int16).tobytes())


def produce(g: Game, out: Path) -> Path:
    vid, wav = render(g, out), out.with_suffix(".wav")
    build_audio(g, wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vid), "-i", str(wav), "-c:v", "copy",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", "-shortest", str(out)], check=True)
    vid.unlink(); wav.unlink()
    out.with_suffix(".json").write_text(json.dumps(g.describe(), indent=2, ensure_ascii=False))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", choices=list(CLASSES), default="shell")
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", type=Path, default=Path("out/jeu.mp4"))
    a = ap.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    g = build(a.game, a.episode, a.seed)
    produce(g, a.out)
    print(json.dumps(g.describe(), ensure_ascii=False))


if __name__ == "__main__":
    main()
