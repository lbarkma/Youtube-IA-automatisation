"""Longue « calcul » : tableau noir, craie, équations en émojis, signe manquant, suites de nombres. Tout est tiré au sort et
vérifié par le calcul, donc jamais deux fois la même question. À la fin : un bulletin de notes. Musique lo-fi."""
from __future__ import annotations

import math
import random
from pathlib import Path

import numpy as np

from intrus import longue
from intrus.formats.commun import (H, SR, W, Piste, Seg, assembler, back, basse, bruit, caisse, ease, ecrire, hz, largeur, objet,
                                   placer, rendre, seg_a)

NOM = "calcul"
TYPE = "math puzzles"
F = "Gochi Hand"
CRAIE, JAUNE, ROSE, BLEU, VERT = (0.96, 0.96, 0.92), (1, 0.88, 0.35), (1, 0.6, 0.7), (0.55, 0.85, 1), (0.6, 0.95, 0.6)
OBJETS = ["red_apple", "banana", "strawberry", "pizza", "doughnut", "hamburger", "cookie", "carrot", "lemon", "grapes", "cherries", "avocado",
          "dog_face", "cat_face", "panda", "fox", "frog", "octopus", "penguin", "lion", "soccer_ball", "basketball", "rocket", "star",
          "crown", "gem_stone", "balloon", "cactus", "mushroom", "sunflower", "snowman", "robot"]
# deuxième lot, une édition sur deux : on ne revoit pas les mêmes images d'une fois à l'autre
OBJETS_2 = ["pear", "pineapple", "watermelon", "taco", "cupcake", "hot_dog", "pretzel", "broccoli", "tomato", "peach", "kiwi_fruit", "egg",
            "tiger_face", "koala", "rabbit_face", "unicorn", "duck", "crab", "turtle", "elephant", "tennis", "racing_car", "fire",
            "trophy", "bell", "kite", "clown_face", "ghost", "tulip", "umbrella", "alien", "guitar", "sushi"]
EMO = set(OBJETS) | set(OBJETS_2)
SIGNES = {"+": lambda a, b: a + b, "−": lambda a, b: a - b, "×": lambda a, b: a * b, "÷": lambda a, b: a / b if b else 1e9}
LECONS = ["EMOJI EQUATIONS", "THE MISSING SIGN", "NUMBER PATTERNS", "THE FINAL EXAM"]
# (émoji A, valeur, émoji B, valeur) de la miniature, une par édition : c'est aussi la première question
VEDETTES = [("red_apple", 5, "banana", 3), ("pizza", 6, "doughnut", 4), ("panda", 7, "frog", 2), ("rocket", 4, "star", 9),
            ("hamburger", 8, "grapes", 3), ("penguin", 9, "octopus", 5)]


def edition(seed: int) -> int:
    from intrus import formats
    return sum(formats.nom_de(s) == NOM for s in range(formats.PREMIERE, seed))


# ------------------------------------------------------------------ questions
def _facile(a, x, b, y, forme):
    """Deux lignes pour trouver les valeurs, une ligne à calculer."""
    l1 = [a, "+", a, "+", a, "=", str(3 * x)] if forme % 2 else [a, "+", a, "=", str(2 * x)]
    l2 = [a, "+", b, "=", str(x + y)] if forme < 3 else [b, "+", b, "+", a, "=", str(x + 2 * y)]
    q, r = [([b, "+", b], 2 * y), ([a, "×", b], x * y), ([a, "+", b, "+", b], x + 2 * y), ([b, "×", a], x * y)][forme % 4]
    return {"lignes": [l1, l2, q + ["=", "?"]], "rep": r, "valeurs": [(a, x), (b, y)]}


def _dure(rng, a, b, c):
    while True:
        x, y, z = (rng.randint(2, 10) for _ in range(3))
        l1 = [a, "+", a, "+", a, "=", str(3 * x)]
        l2 = [a, "+", b, "+", b, "=", str(x + 2 * y)]
        l3 = [b, "+", c, "=", str(y + z)] if rng.random() < 0.5 else [c, "+", c, "+", b, "=", str(y + 2 * z)]
        q, r = rng.choice([([a, "+", b, "×", c], x + y * z), ([c, "×", a, "−", b], z * x - y), ([a, "×", b, "+", c], x * y + z),
                           ([b, "+", c, "×", a], y + z * x)])
        if len({x, y, z}) == 3 and 0 < r < 100:
            return {"lignes": [l1, l2, l3, q + ["=", "?"]], "rep": r, "valeurs": [(a, x), (b, y), (c, z)], "astuce": "× comes first!"}


def _signe(rng, dur):
    from itertools import product
    while True:
        if not dur:
            a, b = rng.randint(2, 24), rng.randint(2, 9)
            cibles = {s: f(a, b) for s, f in SIGNES.items()}
            s = rng.choice("+−×÷")
            r = cibles[s]
            if r == int(r) and 0 < r < 100 and sum(v == r for v in cibles.values()) == 1:
                return {"lignes": [[str(a), "?", str(b), "=", str(int(r))]], "rep": s, "valeurs": []}
        else:  # deux signes : les nombres se lisent avec les priorités habituelles, une seule solution possible
            a, b, c = rng.randint(2, 12), rng.randint(2, 9), rng.randint(2, 9)
            res = {}
            for s1, s2 in product("+−×", repeat=2):
                res[s1 + s2] = eval(f"{a}{s1}{b}{s2}{c}".replace("−", "-").replace("×", "*"))
            s = rng.choice(list(res))
            if 0 < res[s] < 100 and sum(v == res[s] for v in res.values()) == 1:
                return {"lignes": [[str(a), "?", str(b), "?", str(c), "=", str(res[s])]], "rep": s, "valeurs": []}


def _suite(rng, dur):
    d, k = rng.randint(1, 9), rng.randint(2, 9)
    faciles = [([d + k * i for i in range(6)], f"+{k} each time"),
               ([60 + d - (k + 1) * i for i in range(6)], f"−{k + 1} each time"),
               ([rng.choice((1, 2, 3, 5)) * 2 ** i for i in [0]], "")]
    m = rng.choice((1, 2, 3, 5))
    faciles[2] = ([m * 2 ** i for i in range(6)], "×2 each time")
    a, b = rng.sample(range(1, 9), 2)
    alt = [d]
    for i in range(5):
        alt.append(alt[-1] + (a if i % 2 == 0 else b))
    tri = [d]
    for i in range(1, 6):
        tri.append(tri[-1] + i)
    fib = [rng.randint(1, 4), rng.randint(2, 6)]
    while len(fib) < 7:
        fib.append(fib[-1] + fib[-2])
    dbl = [rng.randint(1, 4)]
    while len(dbl) < 6:
        dbl.append(dbl[-1] * 2 + 1)
    s0 = rng.randint(1, 5)
    dures = [(alt, f"+{a}, then +{b}"), (tri, "+1, +2, +3, +4..."), (fib[:6], "add the last two"), (dbl, "×2, then +1"),
             ([(s0 + i) ** 2 for i in range(6)], "square numbers"), ([m * 3 ** i for i in range(5)], "×3 each time")]
    vals, regle = rng.choice(dures if dur else faciles)
    vals = vals[:6]
    return {"lignes": [[str(v) + ("," if i < len(vals) - 1 else "") for i, v in enumerate(vals[:-1])] + ["?"]], "rep": vals[-1],
            "valeurs": [], "astuce": regle}


def texte(q) -> str:
    return " / ".join(" ".join(l) for l in q["lignes"])


def build(seed: int, salt: int = 0, vus: set[str] | None = None) -> list[Seg]:
    rng = random.Random(seed * 401 + salt)
    if vus is None:
        from intrus import doublons
        vus = {g for f in doublons.charger() if f["seed"] < seed and f.get("format") == NOM for g in f["grilles"]}
    faits = set(vus)
    objets = OBJETS_2 if edition(seed) % 2 else OBJETS
    pile = []

    def trio(n):
        nonlocal pile
        if len(pile) < n:
            pile = rng.sample(objets, len(objets))
        return [pile.pop() for _ in range(n)]

    def neuf(gen):
        while True:
            q = gen()
            if texte(q) not in faits:
                faits.add(texte(q))
                return q
    va, x, vb, y = VEDETTES[edition(seed) % len(VEDETTES)]
    lots = [[_facile(va, x, vb, y, 1)], [], [], []]
    faits.add(texte(lots[0][0]))
    for i in range(9):
        lots[0].append(neuf(lambda: _facile(*(lambda o, v: (o[0], v[0], o[1], v[1]))(trio(2), rng.sample(range(2, 11), 2)), rng.randint(0, 5))))
    lots[1] = [neuf(lambda: _signe(rng, i >= 6)) for i in range(11)]
    lots[2] = [neuf(lambda: _suite(rng, i >= 4)) for i in range(10)]
    lots[3] = [neuf(lambda: _dure(rng, *trio(3))) for i in range(9)]
    segs, n, total = [], 0, sum(map(len, lots))
    for k, lot in enumerate(lots):
        if k:
            segs.append(Seg("lecon", 3.0, {"k": k}, chapter=LECONS[k].capitalize()))
        for i, q in enumerate(lot):
            n += 1
            cherche = [9.5, 6.5 if i < 6 else 11.0, 8.0 if i < 4 else 10.0, 17.0][k]
            segs.append(Seg("question", cherche + (4.6 if k == 3 else 3.4),
                            {**q, "n": n, "total": total, "k": k, "cherche": cherche}, chapter=LECONS[0].capitalize() if n == 1 else ""))
    segs.append(Seg("fin", 14.0, {"total": n}, chapter="Your report card"))
    return placer(segs)


def contenu(segs) -> list[str]:
    return [texte(s.data) for s in segs if s.kind == "question"]


def emojis(segs) -> set[str]:
    return {e for s in segs if s.kind == "question" for e, _ in s.data["valeurs"]}


# ------------------------------------------------------------------ dessin
TABLEAUX = [(0.13, 0.30, 0.24), (0.15, 0.20, 0.32), (0.22, 0.22, 0.24), (0.30, 0.17, 0.20)]
_FOND: dict = {}


def fond(ctx, seed_coul):
    """Tableau, traces de craie effacée et cadre en bois : dessinés une seule fois."""
    import cairo
    if seed_coul not in _FOND:
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
        base = TABLEAUX[seed_coul % len(TABLEAUX)]
        g = cairo.RadialGradient(W / 2, H / 2, 200, W / 2, H / 2, 1200)
        g.add_color_stop_rgb(0, *[v * 1.12 for v in base]); g.add_color_stop_rgb(1, *[v * 0.72 for v in base])
        c.set_source(g); c.paint()
        rng = random.Random(8)
        for _ in range(46):
            x, y, r = rng.random() * W, rng.random() * H, 90 + rng.random() * 240
            g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, 1, 1, 1, 0.035); g.add_color_stop_rgba(1, 1, 1, 1, 0)
            c.save(); c.translate(x, y); c.scale(2.2, 0.5); c.translate(-x, -y); c.set_source(g); c.arc(x, y, r, 0, 7); c.fill(); c.restore()
        for _ in range(900):
            c.rectangle(rng.random() * W, rng.random() * H, 2, 2); c.set_source_rgba(1, 1, 1, rng.random() * 0.10); c.fill()
        bois = 34
        for x, y, w, h in ((0, 0, W, bois), (0, H - bois, W, bois), (0, 0, bois, H), (W - bois, 0, bois, H)):
            c.rectangle(x, y, w, h); c.set_source_rgb(0.62, 0.42, 0.24); c.fill()
            for i in range(6):
                f = (i + 0.5) / 6
                c.set_source_rgba(0.35, 0.2, 0.1, 0.35); c.set_line_width(2)
                if w > h:
                    c.move_to(0, y + f * h); c.curve_to(W / 3, y + f * h + 4, 2 * W / 3, y + f * h - 4, W, y + f * h)
                else:
                    c.move_to(x + f * w, 0); c.curve_to(x + f * w + 4, H / 3, x + f * w - 4, 2 * H / 3, x + f * w, H)
                c.stroke()
        c.rectangle(bois, bois, W - 2 * bois, H - 2 * bois); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(8); c.stroke()
        _FOND[seed_coul] = s
    ctx.set_source_surface(_FOND[seed_coul], 0, 0); ctx.paint()


def _craie(s: str) -> str:
    return s.replace("−", "–")  # Gochi Hand n'a pas le signe moins, seulement le tiret


def trait(ctx, pts, coul, l=7, prog=1.0):
    """Ligne à la craie, tracée progressivement."""
    n = max(2, int(len(pts) * prog))
    ctx.move_to(*pts[0])
    for p in pts[1:n]:
        ctx.line_to(*p)
    ctx.set_line_cap(1); ctx.set_line_join(1)
    ctx.set_source_rgba(*coul, 0.95); ctx.set_line_width(l); ctx.stroke()


def cercle_main(ctx, x, y, rx, ry, coul, prog, graine=0):
    pts = [(x + rx * (1 + 0.05 * math.sin(a * 1.3 + graine)) * math.cos(a - 2), y + ry * (1 + 0.06 * math.cos(a * 1.7 + graine)) * math.sin(a - 2))
           for a in np.linspace(0, 2 * math.pi + 0.5, 60)]
    trait(ctx, pts, coul, 8, prog)


def souligne(ctx, x, y, l, coul, prog=1.0):
    trait(ctx, [(x + l * f, y + 5 * math.sin(f * 7)) for f in np.linspace(0, 1, 30)], coul, 6, prog)


def ligne(ctx, toks, y, t_ecr, taille, sols=None, rouge=False, fin=0.0):
    """Une ligne d'équation écrite à la craie de gauche à droite ; `sols` : réponses qui remplacent les « ? »."""
    tailles, esp = [], taille * 0.24
    for tk in toks:
        tailles.append(taille * 1.06 if tk in EMO else largeur(ctx, F, tk if tk != "?" else "00", taille))
    larg = sum(tailles) + esp * (len(toks) - 1)
    if larg > 1640:
        return ligne(ctx, toks, y, t_ecr, taille * 1640 / larg, sols, rouge, fin)
    x, q = W / 2 - larg / 2, 0
    for i, (tk, w) in enumerate(zip(toks, tailles)):
        a = ease((t_ecr - i * 0.07) / 0.18)
        cx = x + w / 2
        if tk == "?":
            if sols is None:
                ecrire(ctx, F, "?", cx, y, taille * 1.15 * (1 + 0.05 * math.sin(fin * 6)), JAUNE, a=a)
                trait(ctx, [(cx - w * 0.62, y + taille * 0.62), (cx + w * 0.62, y + taille * 0.62)], JAUNE, 6)
            else:
                p = back(min(1, fin / 0.3))
                ecrire(ctx, F, _craie(sols[q]), cx, y, max(4, taille * 1.2 * p), JAUNE)
                cercle_main(ctx, cx, y, max(w * 0.7, taille * 0.5), taille * 0.68, ROSE, ease((fin - 0.2) / 0.5), i)
            q += 1
        elif a > 0:
            if tk in EMO:
                objet(ctx, tk, cx, y, taille * 1.06, a)
            else:
                ecrire(ctx, F, tk, cx, y, taille, CRAIE, a=a)
        x += w + esp


def horloge(ctx, reste, total, x=1745, y=905, r=78):
    coul = ROSE if reste <= 3 else CRAIE
    f = max(0, reste / total)
    ctx.move_to(x, y); ctx.arc(x, y, r - 12, -math.pi / 2, -math.pi / 2 + 2 * math.pi * f); ctx.close_path()
    ctx.set_source_rgba(*coul, 0.22); ctx.fill()
    trait(ctx, [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)], coul, 6)
    ecrire(ctx, F, str(max(1, math.ceil(reste))), x, y, 92, coul)


def dessine_question(ctx, d, tl, t):
    fond(ctx, d["k"])
    ecrire(ctx, F, f"Lesson {d['k'] + 1}: {LECONS[d['k']].lower()}", 90, 98, 60, BLEU, align="l")
    ecrire(ctx, F, f"{d['n']} / {d['total']}", W - 90, 98, 60, BLEU, align="r")
    souligne(ctx, 90, 145, 560, BLEU)
    c0, vu = d["cherche"], tl >= d["cherche"]
    L = d["lignes"]; n = len(L)
    taille = {1: 210, 3: 150, 4: 132}[n]
    pas = {1: 0, 3: 215, 4: 178}[n]
    y0 = {1: 470, 3: 290, 4: 255}[n]
    sols = list(d["rep"]) if isinstance(d["rep"], str) else [str(d["rep"])]
    for i, l in enumerate(L):
        ligne(ctx, l, y0 + i * pas, tl + 0.35 - i * 0.18, taille, sols if vu else None, fin=(tl - c0) if vu else t)
    if n > 1:
        souligne(ctx, 380, y0 + (n - 1.5) * pas + 4, W - 760, CRAIE)
    if d["k"] == 1 and not vu:  # les signes possibles
        choix = "+  −  ×  ÷" if len(d["rep"]) == 1 else "+  −  ×"
        ecrire(ctx, F, _craie("Pick:   " + choix), W / 2, 740, 110, VERT)
    if not vu:
        horloge(ctx, c0 - tl, c0)
        if d["n"] == 1:
            ecrire(ctx, F, "Each emoji hides a number. Find the last line!", W / 2 - 60, 930, 76, VERT)
        elif d["k"] == 3:
            ecrire(ctx, F, d["astuce"], W / 2, 975, 62, VERT)
    else:
        a = ease((tl - c0 - 0.3) / 0.3)
        if d["valeurs"]:
            x = W / 2 - (len(d["valeurs"]) - 1) * 190
            for e, v in d["valeurs"]:
                if a > 0:
                    objet(ctx, e, x - 80, 955, 100, a)
                ecrire(ctx, F, f"= {v}", x + 45, 955, 92, VERT, a=a)
                x += 380
        elif d.get("astuce"):
            ecrire(ctx, F, _craie("Rule:  " + d["astuce"]), W / 2, 760, 110, VERT, a=a)
        trait(ctx, [(1690, 905), (1730, 950), (1815, 845)], VERT, 14, ease((tl - c0) / 0.35))
    if d["n"] == d["total"] // 2 + 1 and not vu:
        ecrire(ctx, F, f"Halfway! Comment your score out of {d['n'] - 1}", W / 2, 960, 78, ROSE)


def dessine_lecon(ctx, d, tl, t):
    fond(ctx, d["k"])
    p = ease(tl / 0.5)
    ecrire(ctx, F, f"Lesson {d['k'] + 1}", W / 2, 330, 150, BLEU, a=p)
    ecrire(ctx, F, LECONS[d["k"]].lower(), W / 2, 540, 210, CRAIE, larg_max=1600, a=ease((tl - 0.2) / 0.5))
    souligne(ctx, 380, 680, W - 760, JAUNE, ease((tl - 0.5) / 0.6))
    ecrire(ctx, F, {1: "One sign makes it true", 2: "What comes next?", 3: "Three emojis, one trap"}[d["k"]], W / 2, 810, 110, VERT, a=ease((tl - 0.8) / 0.4))


def dessine_fin(ctx, d, tl, t):
    fond(ctx, 0)
    ecrire(ctx, F, "Report card", 560, 130, 140, JAUNE)
    souligne(ctx, 260, 215, 600, JAUNE, ease(tl / 0.6))
    for i, (note, pts, mot, c) in enumerate((("A+", "36 - 40", "math genius", VERT), ("A", "28 - 35", "very sharp", BLEU), ("B", "18 - 27", "good student", CRAIE),
                                              ("C", "0 - 17", "try again tomorrow", ROSE))):
        a = ease((tl - 0.4 - i * 0.45) / 0.35)
        y = 320 + i * 130
        ecrire(ctx, F, note, 170, y, 130, c, a=a); ecrire(ctx, F, pts, 400, y, 88, c, a=a); ecrire(ctx, F, mot, 780, y, 80, c, a=a, larg_max=460)
        if i < 1 and a >= 1:
            cercle_main(ctx, 170, y, 95, 62, ROSE, ease((tl - 2.4) / 0.6))
    ecrire(ctx, F, f"What's your score out of {d['total']}? Write it below!", W / 2, 870, 92, CRAIE)
    ecrire(ctx, F, "Subscribe for a new quiz every day", W / 2, 980, 74, BLEU)
    trait(ctx, [(1080, 290), (1820, 285), (1825, 710), (1078, 706), (1080, 290)], CRAIE, 7)
    ecrire(ctx, F, "next lesson", 1450, 500, 100, CRAIE)


def dessine(ctx, segs, t):
    s = seg_a(segs, t)
    {"question": dessine_question, "lecon": dessine_lecon, "fin": dessine_fin}[s.kind](ctx, s.data, t - s.t0, t)


# ------------------------------------------------------------------ son
def reglage_musique(seed: int) -> dict:
    ed = edition(seed)
    return {"format": NOM, "bpm": [84, 78, 90, 81][ed % 4], "ton": [3, 0, 5, -2, 1][ed % 5], "suite": ed % 3}


SUITES = [[(2, (0, 3, 7, 10)), (7, (0, 4, 7, 10)), (0, (0, 4, 7, 11)), (9, (0, 3, 7, 10))],
          [(0, (0, 4, 7, 11)), (9, (0, 3, 7, 10)), (5, (0, 4, 7, 11)), (7, (0, 4, 7, 10))],
          [(5, (0, 4, 7, 11)), (4, (0, 3, 7, 10)), (2, (0, 3, 7, 10)), (0, (0, 4, 7, 11))]]


def piano_e(f, dur, amp):  # piano électrique doux
    t = np.arange(int(SR * dur)) / SR
    mod = 0.9 * np.exp(-t * 6) * np.sin(2 * np.pi * f * t)
    return (np.sin(2 * np.pi * f * t + mod) * np.minimum(1, t / 0.008) * np.minimum(1, (dur - t) / 0.08) * np.exp(-t * 0.9) * amp).astype(np.float32)


def musique(p: Piste, duree: float, seed: int):
    m = reglage_musique(seed)
    noire = 60 / m["bpm"]
    suite = SUITES[m["suite"]]
    kick, caisse_claire = caisse(0.24), bruit(0.18, 0.05, 4, 7) * 0.16
    ch = bruit(0.05, 0.012, 0, 6) * 0.05
    rng = random.Random(seed * 3)
    cache = {}
    t, mes = 0.0, 0
    while t < duree:
        rac, forme = suite[mes % 4]
        r = rac + m["ton"]
        for pos, dur in ((0, 2.3), (2.5, 1.4)):
            for j, d in enumerate(forme):
                n = r + d - (12 if r + d > 14 else 0)
                cle = (n, dur)
                if cle not in cache:
                    cache[cle] = piano_e(hz(n), dur * noire, 0.045)
                p.add(cache[cle], t + pos * noire + j * 0.012)
        for pos in (0, 2.5):
            p.add(kick, t + pos * noire)
        for pos in (1, 3):
            p.add(caisse_claire, t + pos * noire)
        for q in range(8):
            p.add(ch, t + (q * 0.5 + (0.08 if q % 2 else 0)) * noire)
        b = r if r < 6 else r - 12
        p.add(basse(hz(b, 98.0), noire * 1.9, 0.13), t); p.add(basse(hz(b, 98.0), noire * 1.2, 0.10), t + 2.5 * noire)
        if mes % 4 in (1, 3):  # quelques notes rêveuses
            for pos in (0.5, 1.5, 2, 3.5):
                if rng.random() < 0.7:
                    p.add(piano_e(hz(r + rng.choice(forme) + 12), noire * 1.1, 0.03), t + pos * noire)
        t += 4 * noire
        mes += 1


def son(segs, seed: int) -> Piste:
    duree = segs[-1].t0 + segs[-1].dur
    p = Piste(duree)
    musique(p, duree - 1.0, seed)
    craie = [bruit(0.055, 0.016, 1, 20 + i) * 0.10 for i in range(6)]
    tic = longue.tone(1300, 0.05, 0.10, 0.012, (1, 0.2))
    for s in segs:
        d = s.data
        if s.kind == "question":
            k = 0
            for i, l in enumerate(d["lignes"]):
                for j in range(len(l)):
                    p.add(craie[k % 6], s.t0 + max(0, i * 0.18 + j * 0.07 - 0.2)); k += 1
            c = s.t0 + d["cherche"]
            for q in (3, 2, 1):
                p.add(tic, c - q)
            for i, n in enumerate((0, 7, 12)):
                p.add(piano_e(hz(n + 3, 523.25), 0.9, 0.13), c + 0.08 * i)
            for i in range(5):
                p.add(craie[i], c + 0.25 + i * 0.07)
        else:
            for i, n in enumerate((0, 4, 7, 11, 14)):
                p.add(piano_e(hz(n + 3), 1.6, 0.11), s.t0 + 0.1 + 0.11 * i)
            for i in range(8):
                p.add(craie[i % 6], s.t0 + 0.2 + i * 0.09)
    return p


# ------------------------------------------------------------------ miniature, titre
def cle_miniature(seed: int) -> str:
    a, x, b, y = VEDETTES[edition(seed) % len(VEDETTES)]
    return f"CALCUL {a} {b}"


UNI = {"red_apple": "🍎", "banana": "🍌", "pizza": "🍕", "doughnut": "🍩", "panda": "🐼", "frog": "🐸", "rocket": "🚀", "star": "⭐",
       "hamburger": "🍔", "grapes": "🍇", "penguin": "🐧", "octopus": "🐙"}


def thumbnail(out: Path, seed: int, salt: int = 0) -> Path:
    import cairo
    Wt, Ht = 1280, 720
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, Wt, Ht)
    ctx = cairo.Context(s)
    a, x, b, y = VEDETTES[edition(seed) % len(VEDETTES)]
    ctx.save(); ctx.scale(Wt / W, Ht / H); fond(ctx, edition(seed) + salt); ctx.restore()
    for i, (toks, yy) in enumerate((([a, "+", a, "+", a, "=", str(3 * x)], 145), ([a, "+", b, "=", str(x + y)], 345), ([a, "×", b, "=", "?"], 565))):
        t = 168 if i < 2 else 196
        ws = [t * 1.0 if k in EMO else largeur(ctx, F, k, t) for k in toks]
        px = Wt / 2 - (sum(ws) + 26 * (len(ws) - 1)) / 2
        for k, w in zip(toks, ws):
            if k in EMO:
                objet(ctx, k, px + w / 2, yy, t * 0.98)
            else:
                ecrire(ctx, F, k, px + w / 2, yy, t * (1.35 if k == "?" else 1), JAUNE if k == "?" else CRAIE, 6 if k == "?" else 0, JAUNE)
            px += w + 26
    trait(ctx, [(170 + 940 * f, 455 + 4 * math.sin(f * 7)) for f in np.linspace(0, 1, 30)], CRAIE, 7)
    s.write_to_png(str(out))
    return out


TITRES = ["Solve It: {a}+{a}+{a}={v1}, {a}×{b}=? | {n} Math Puzzles for Smart Brains", "If {a}+{b}={v2}, What Is {a}×{b}? {n} Emoji Equations 🧮",
          "Can You Pass This Math Exam? {a}×{b}=? {n} Quick Problems", "{a}×{b}=? Emoji Math From Easy to Genius ({n} Problems)",
          "Mental Math Class: {n} Puzzles, {a}+{a}+{a}={v1}", "Get an A+ or Go Back to School: {n} Emoji Math Problems {a}{b}"]
DESCS = [
    "Class is open! ✏️ Every emoji hides a number. Work out what each one is worth, then solve the last line.\n\nFour lessons: emoji equations, "
    "the missing sign, number patterns, and a final exam with three unknowns.\n\n{chaps}\n\nPause if you need to, a real student checks their work. "
    "What grade did you get?\n\n#mathpuzzle #emojimath #mentalmath #brainteaser",
    "No calculator allowed. {n} short problems that anyone who can multiply is able to solve... but the clock is running.\n\n{chaps}\n\n"
    "Warning for the final exam: multiplication always comes before addition.\n\nPost your grade from C to A+ 👇\n\n#mathquiz #logicpuzzles #mathchallenge #iq",
    "Grab some paper and sit down, the lesson starts now. Find the value of each picture, choose the right sign, continue the pattern.\n\n{chaps}\n\n"
    "Teachers: feel free to use this in class as a warm-up!\n\n#mathforkids #mathgame #numberpatterns #classroom",
]
TAGS = ["math puzzle", "emoji math", "emoji equations", "math quiz", "mental math", "number patterns", "missing sign", "logic puzzle",
        "math challenge", "math for kids", "brain teaser", "math game", "order of operations", "odd hunt"]


def metadata(seed: int, segs, chaps: str) -> tuple[str, str]:
    ed, n = edition(seed), len(contenu(segs))
    a, x, b, y = VEDETTES[ed % len(VEDETTES)]
    return (TITRES[ed % len(TITRES)].format(a=UNI[a], b=UNI[b], v1=3 * x, v2=x + y, n=n), DESCS[ed % len(DESCS)].format(n=n, chaps=chaps))


def produce(segs, out: Path, seed: int, t_from=0.0, t_to=None) -> Path:
    return assembler(rendre(dessine, segs, out, t_from, t_to), son(segs, seed), segs, out, t_from, t_to)
