"""Longue « vrai ou faux » : plateau télé de nuit, enseigne à ampoules qui s'éteignent une à une, réponse expliquée. Trois vies par
manche : à la 3e erreur, tu es éliminé. Swing de nuit (contrebasse, vibraphone, balais)."""
from __future__ import annotations

import math
import random
from pathlib import Path

import numpy as np

from intrus import longue
from intrus.formats.commun import (H, SR, W, Piste, Seg, assembler, back, basse, bruit, caisse, ease, ecrire, hz, lignes, objet,
                                   placer, rendre, rrect, seg_a)
from intrus.formats.vraifaux_banque import FAITS

NOM = "vraifaux"
TYPE = "true or false"
F = "Righteous"
NUIT, PANNEAU = (0.05, 0.05, 0.16), (0.10, 0.10, 0.27)
OR, VERT, ROUGE, BLANC = (1, 0.78, 0.25), (0.1, 0.82, 0.5), (1, 0.27, 0.35), (1, 1, 1)
PAR_MANCHE = 11
REPONSE = 4.2
THEMES = {"ANIMALS": "elephant", "HUMAN BODY": "brain", "SPACE AND EARTH": "ringed_planet", "FOOD AND THINGS": "banana"}
LUEURS = [(0.45, 0.25, 0.95), (0.1, 0.6, 0.9), (0.95, 0.3, 0.6), (0.95, 0.55, 0.15)]
# première question de chaque édition = celle de la miniature : (question, texte court)
VEDETTES = [("An octopus has three hearts", "3 HEARTS?"), ("A banana is a berry", "A BERRY?"), ("You are a bit taller in the morning", "TALLER AT 7 AM?"),
            ("Bats are blind", "BLIND?"), ("Sloths can turn green", "GREEN?"), ("Saturn is light enough to float on water", "IT FLOATS?")]


def edition(seed: int) -> int:
    from intrus import formats
    return sum(formats.nom_de(s) == NOM for s in range(formats.PREMIERE, seed))


def vedette(seed: int):
    q, court = VEDETTES[edition(seed) % len(VEDETTES)]
    return next(f for f in FAITS if f["q"] == q), court


def build(seed: int, salt: int = 0, vus: set[str] | None = None) -> list[Seg]:
    rng = random.Random(seed * 307 + salt)
    if vus is None:
        from intrus import doublons
        vus = {g for f in doublons.charger() if f["seed"] < seed and f.get("format") == NOM for g in f["grilles"]}
    v = vedette(seed)[0]
    reserves = {q for q, _ in VEDETTES}
    ordre = [th for th in THEMES if th != v["theme"]]
    rng.shuffle(ordre)
    ordre = [v["theme"]] + ordre
    segs, n, total = [], 0, PAR_MANCHE * len(ordre)
    for k, th in enumerate(ordre):
        libres = [f for f in FAITS if f["theme"] == th and f["q"] not in vus and f["q"] not in reserves]
        lot = rng.sample(libres, min(len(libres), PAR_MANCHE - (k == 0)))
        for _ in range(200):  # pas plus de 3 réponses identiques d'affilée
            rng.shuffle(lot)
            suite = "".join("V" if f["vrai"] else "F" for f in ([v] if k == 0 else []) + lot)
            if "VVVV" not in suite and "FFFF" not in suite:
                break
        if k == 0:
            lot = [v] + lot
        else:
            segs.append(Seg("manche", 3.2, {"k": k, "theme": th}, chapter=th.capitalize()))
        for f in lot:
            n += 1
            cherche = 6.5 + 0.4 * k + (0.6 if len(f["q"]) > 42 else 0)
            segs.append(Seg("question", cherche + REPONSE, {**f, "n": n, "total": total, "k": k, "cherche": cherche},
                            chapter=th.capitalize() if n == 1 else ""))
    segs.append(Seg("fin", 14.0, {"total": n, "k": 0}, chapter="Final score"))
    return placer(segs)


def contenu(segs) -> list[str]:
    return [s.data["q"] for s in segs if s.kind == "question"]


def emojis(segs) -> set[str]:
    return {s.data["emoji"] for s in segs if s.kind == "question"}


# ------------------------------------------------------------------ dessin
def fond(ctx, k, t):
    """Plateau de nuit : deux faisceaux qui balayent, étoiles, sol réfléchissant."""
    import cairo
    ctx.set_source_rgb(*NUIT); ctx.paint()
    lueur = LUEURS[k % len(LUEURS)]
    for i, (x, phase) in enumerate(((260, 0.0), (W - 260, 1.6), (W / 2, 3.1))):
        a = 0.38 * math.sin(t * 0.55 + phase)
        ctx.save(); ctx.translate(x, -40); ctx.rotate(a)
        g = cairo.LinearGradient(0, 0, 0, 1250)
        g.add_color_stop_rgba(0, *lueur, 0.42); g.add_color_stop_rgba(1, *lueur, 0.0)
        ctx.move_to(-24, 0); ctx.line_to(24, 0); ctx.line_to(250, 1250); ctx.line_to(-250, 1250); ctx.close_path()
        ctx.set_source(g); ctx.fill(); ctx.restore()
    rng = random.Random(3)
    for i in range(60):
        x, y, r = rng.random() * W, rng.random() * 760, 1.2 + rng.random() * 2.4
        ctx.new_sub_path(); ctx.arc(x, y, r, 0, 7)
        ctx.set_source_rgba(1, 1, 1, 0.25 + 0.3 * math.sin(t * 1.5 + i)); ctx.fill()
    g = cairo.LinearGradient(0, 900, 0, H)
    g.add_color_stop_rgba(0, *lueur, 0.0); g.add_color_stop_rgba(1, *lueur, 0.35)
    ctx.rectangle(0, 900, W, H - 900); ctx.set_source(g); ctx.fill()


def _bord(x, y, w, h, n):
    """n points répartis sur le tour d'un rectangle, en partant du haut au centre, dans le sens des aiguilles."""
    per = 2 * (w + h)
    for i in range(n):
        d = (i / n * per + w / 2) % per
        if d < w:
            yield x + d, y
        elif d < w + h:
            yield x + w, y + d - w
        elif d < 2 * w + h:
            yield x + w - (d - w - h), y + h
        else:
            yield x, y + h - (d - 2 * w - h)


def enseigne(ctx, x, y, w, h, frac, t, couleur=OR, n=56):
    rrect(ctx, x, y, w, h, 34); ctx.set_source_rgb(*PANNEAU); ctx.fill_preserve()
    ctx.set_source_rgb(0.2, 0.19, 0.45); ctx.set_line_width(26); ctx.stroke()
    for i, (px, py) in enumerate(_bord(x, y, w, h, n)):
        allumee = i / n >= 1 - frac
        if allumee:
            ctx.new_sub_path(); ctx.arc(px, py, 17, 0, 7); ctx.set_source_rgba(*couleur, 0.28); ctx.fill()
        ctx.new_sub_path(); ctx.arc(px, py, 9.5, 0, 7)
        ctx.set_source_rgb(*(couleur if allumee else (0.27, 0.26, 0.42))); ctx.fill()


def bouton(ctx, s, cx, cy, coul, etat, t):
    """etat : 0 = en attente, 1 = bonne réponse, -1 = mauvaise."""
    k = 1.0 + (0.02 * math.sin(t * 5) if etat == 0 else 0.1 if etat > 0 else -0.08)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    w, h = 560, 150
    if etat > 0:
        for g in (50, 34, 18):
            rrect(ctx, -w / 2 - g, -h / 2 - g, w + 2 * g, h + 2 * g, 75 + g); ctx.set_source_rgba(*coul, 0.16); ctx.fill()
    c = coul if etat >= 0 else (0.23, 0.22, 0.36)
    rrect(ctx, -w / 2, -h / 2 + 12, w, h, 75); ctx.set_source_rgb(*[v * 0.55 for v in c]); ctx.fill()
    rrect(ctx, -w / 2, -h / 2, w, h, 75); ctx.set_source_rgb(*c); ctx.fill()
    rrect(ctx, -w / 2 + 26, -h / 2 + 14, w - 52, 38, 19); ctx.set_source_rgba(1, 1, 1, 0.18 if etat >= 0 else 0.05); ctx.fill()
    ecrire(ctx, F, s, 0, 2, 88, BLANC if etat >= 0 else (0.5, 0.49, 0.62))
    ctx.restore()


def dessine_question(ctx, d, tl, t):
    import cairo
    fond(ctx, d["k"], t)
    c0, vu = d["cherche"], tl >= d["cherche"]
    coul = VERT if d["vrai"] else ROUGE
    ecrire(ctx, F, d["theme"], 70, 62, 44, OR, align="l")
    ecrire(ctx, F, f"QUESTION {d['n']} OF {d['total']}", W - 70, 62, 44, BLANC, align="r")
    x, y, w, h = 210, 330, 1500, 300
    if not vu:
        enseigne(ctx, x, y, w, h, max(0, 1 - tl / c0), t, OR if c0 - tl > 3 else ROUGE)
    else:
        enseigne(ctx, x, y, w, h, 1 if int((tl - c0) * 7) % 2 == 0 or tl > c0 + 1 else 0.0, t, coul)
    p = max(0.02, back(min(1, (tl + 0.12) / 0.35)))
    ctx.save(); ctx.translate(W / 2, 215); ctx.scale(p, p)
    halo = cairo.RadialGradient(0, 0, 20, 0, 0, 190)  # lumière derrière l'objet : un émoji noir reste visible sur la nuit
    halo.add_color_stop_rgba(0, 1, 1, 1, 0.55); halo.add_color_stop_rgba(1, *LUEURS[d["k"] % 4], 0)
    ctx.arc(0, 0, 190, 0, 7); ctx.set_source(halo); ctx.fill()
    objet(ctx, d["emoji"], 0, 6 * math.sin(t * 2.3), 210)
    ctx.restore()
    if not vu:
        ls = lignes(ctx, F, d["q"], 82, 1340)
        for i, l in enumerate(ls):
            ecrire(ctx, F, l, W / 2, y + h / 2 + (i - (len(ls) - 1) / 2) * 100, 82, BLANC)
    else:
        ls = lignes(ctx, F, d["exp"], 74, 1340)
        a = ease((tl - c0) / 0.3)
        ecrire(ctx, F, d["q"], W / 2, y + 62, 42, (0.72, 0.7, 0.9), larg_max=1380)
        for i, l in enumerate(ls):
            ecrire(ctx, F, l, W / 2, y + 188 + (i - (len(ls) - 1) / 2) * 84, 74, BLANC, a=a)
    bouton(ctx, "TRUE", W / 2 - 340, 800, VERT, 0 if not vu else (1 if d["vrai"] else -1), t)
    bouton(ctx, "FALSE", W / 2 + 340, 800, ROUGE, 0 if not vu else (-1 if d["vrai"] else 1), t + 0.6)
    if d["n"] == 1 and not vu:
        ecrire(ctx, F, "3 MISTAKES IN A ROUND AND YOU'RE OUT!", W / 2, 985, 58, OR)
    elif not vu:
        ecrire(ctx, F, str(max(1, math.ceil(c0 - tl))), W / 2, 985, 90, ROUGE if c0 - tl <= 3 else BLANC)
    else:
        ecrire(ctx, F, "RIGHT? +1 POINT     WRONG? LOSE A LIFE", W / 2, 985, 46, (0.8, 0.79, 0.95))


def dessine_manche(ctx, d, tl, t):
    fond(ctx, d["k"], t)
    enseigne(ctx, 260, 300, 1400, 430, min(1, tl / 0.9), t)
    p = max(0.02, back(min(1, tl / 0.35)))
    ctx.save(); ctx.translate(W / 2, 190); ctx.scale(p, p); objet(ctx, THEMES[d["theme"]], 0, 0, 250); ctx.restore()
    ecrire(ctx, F, f"ROUND {d['k'] + 1}", W / 2, 420, 84, OR)
    ecrire(ctx, F, d["theme"], W / 2, 570, 140, BLANC, larg_max=1260)
    for i in range(3):  # les trois vies reviennent
        q = back(min(1, max(0, tl - 0.7 - i * 0.2) / 0.3))
        if q > 0.02:
            objet(ctx, "red_heart", W / 2 + (i - 1) * 150, 850, 120 * q + 1)
    ecrire(ctx, F, "3 NEW LIVES. HOW MANY POINTS SO FAR?" if d["k"] == 2 else "3 NEW LIVES", W / 2, 985, 52, (0.8, 0.79, 0.95))


def dessine_fin(ctx, d, tl, t):
    fond(ctx, d["k"], t)
    ecrire(ctx, F, f"YOUR SCORE OUT OF {d['total']}?", W / 2, 110, 100, OR)
    for i, (a, b) in enumerate((("0 - 18", "GUESSER"), ("19 - 28", "CURIOUS MIND"), ("29 - 37", "FACT HUNTER"), ("38 - 44", "LIE DETECTOR"))):
        p = ease((tl - 0.3 - i * 0.4) / 0.35)
        if p > 0:
            y = 230 + i * 140
            rrect(ctx, 90, y, 860, 112, 56); ctx.set_source_rgba(*LUEURS[i], 0.85 * p); ctx.fill()
            ecrire(ctx, F, a, 250, y + 57, 54, BLANC, a=p); ecrire(ctx, F, b, 640, y + 57, 58, BLANC, a=p, larg_max=540)
    enseigne(ctx, 1090, 250, 750, 422, (tl * 0.5) % 1, t, n=44)
    ecrire(ctx, F, "NEXT SHOW", 1465, 460, 70, BLANC)
    ecrire(ctx, F, "WHICH FACT SURPRISED YOU THE MOST? COMMENT!", W / 2, 865, 60, BLANC)
    ecrire(ctx, F, "NEW QUIZ EVERY DAY - SUBSCRIBE", W / 2, 985, 52, OR)


def dessine(ctx, segs, t):
    s = seg_a(segs, t)
    {"question": dessine_question, "manche": dessine_manche, "fin": dessine_fin}[s.kind](ctx, s.data, t - s.t0, t)


# ------------------------------------------------------------------ son
def reglage_musique(seed: int) -> dict:
    ed = edition(seed)
    return {"format": NOM, "bpm": [132, 124, 140, 128][ed % 4], "ton": [2, 5, 0, -2, 3][ed % 5], "suite": ed % 2}


# grilles swing en mineur : (fondamentale, accord)
SUITES = [[(0, (0, 3, 7, 10)), (5, (0, 3, 7, 10)), (0, (0, 3, 7, 10)), (7, (0, 4, 7, 10))],
          [(0, (0, 3, 7, 10)), (8, (0, 4, 7, 11)), (5, (0, 3, 7, 10)), (7, (0, 4, 7, 10))]]


def vibra(f, dur, amp):
    t = np.arange(int(SR * dur)) / SR
    w = np.sin(2 * np.pi * f * t) + 0.22 * np.sin(8 * np.pi * f * t) * np.exp(-t * 9)
    return (w * (1 + 0.28 * np.sin(2 * np.pi * 5.2 * t)) * np.minimum(1, t / 0.004) * np.exp(-t * 2.1) * amp).astype(np.float32)


def musique(p: Piste, duree: float, seed: int):
    m = reglage_musique(seed)
    noire = 60 / m["bpm"]
    suite = SUITES[m["suite"]]
    balai, ride = bruit(0.16, 0.05, 2, 5) * 0.05, bruit(0.12, 0.035, 0, 6) * 0.04
    rng = random.Random(seed)
    cache = {}
    t, mes = 0.0, 0
    while t < duree:
        rac, forme = suite[mes % 4]
        suivant = suite[(mes + 1) % 4][0]
        r = rac + m["ton"]
        marche = [r, r + forme[1], r + forme[2], suivant + m["ton"] + rng.choice((-1, 1))]  # contrebasse qui marche
        for b, n in enumerate(marche):
            tb = t + b * noire
            n = n if n < 8 else n - 12
            if n not in cache:
                cache[n] = basse(hz(n, 98.0), noire * 1.05, 0.13)
            p.add(cache[n], tb)
            p.add(ride, tb)
            if b % 2:
                p.add(balai, tb); p.add(ride, tb + noire * 0.66, 0.7)
        for pos in ((0, 1.66) if mes % 2 == 0 else (0.66, 2.66)):
            for d in forme[1:]:
                cle = ("v", r + d)
                if cle not in cache:
                    cache[cle] = vibra(hz(r + d), 1.3, 0.034)
                p.add(cache[cle], t + pos * noire)
        if (mes // 4) % 3 == 2:  # petite phrase de vibraphone
            for pos, d in ((0, 12), (0.66, 15), (1, 17), (2, 19), (2.66, 17), (3, 15)):
                p.add(vibra(hz(r + d), 0.7, 0.03), t + pos * noire)
        t += 4 * noire
        mes += 1


def son(segs, seed: int) -> Piste:
    duree = segs[-1].t0 + segs[-1].dur
    p = Piste(duree)
    musique(p, duree - 1.0, seed)
    juste = [vibra(hz(n, 523.25), 0.9, 0.12) for n in (0, 4, 7, 12)]
    roul = np.concatenate([caisse(0.05 + 0.012 * i)[: int(SR * 0.06)] for i in range(16)])
    for s in segs:
        d = s.data
        if s.kind == "question":
            c = s.t0 + d["cherche"]
            p.add(longue.pop(0.14), s.t0 + 0.02)
            p.add(roul, c - 1.0)  # roulement de tambour juste avant la réponse
            for k in (3, 2):
                p.add(longue.tone(880, 0.07, 0.10, 0.02, (1, 0.3)), c - k)
            if d["vrai"]:
                for i, x in enumerate(juste):
                    p.add(x, c + 0.07 * i)
            else:
                for i, n in enumerate((-2, -8)):
                    p.add(longue.tone(hz(n), 0.4, 0.13, 0.16, (1, 0.6, 0.4, 0.25)), c + 0.17 * i)
            p.add(bruit(0.5, 0.12, 0, 9) * 0.10, c)
        else:
            for i, n in enumerate((0, 3, 7, 10, 12, 15)):
                p.add(vibra(hz(n + 2, 523.25), 1.2, 0.12), s.t0 + 0.08 + 0.09 * i)
            p.add(caisse(0.5), s.t0 + 0.05); p.add(bruit(0.9, 0.3, 0, 8) * 0.12, s.t0 + 0.62)
    return p


# ------------------------------------------------------------------ miniature, titre
def cle_miniature(seed: int) -> str:
    return "FAIT " + vedette(seed)[0]["q"]


def thumbnail(out: Path, seed: int, salt: int = 0) -> Path:
    import cairo
    Wt, Ht = 1280, 720
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, Wt, Ht)
    ctx = cairo.Context(s)
    f, court = vedette(seed)
    lueur = LUEURS[(edition(seed) + salt) % len(LUEURS)]
    g = cairo.RadialGradient(400, 320, 60, 400, 320, 900)
    g.add_color_stop_rgb(0, *lueur); g.add_color_stop_rgb(0.55, *[0.35 * v + 0.03 for v in lueur]); g.add_color_stop_rgb(1, *NUIT)
    ctx.set_source(g); ctx.paint()
    objet(ctx, f["emoji"], 330, 330, 470)
    ecrire(ctx, F, court, 890, 175, 190, OR, 30, NUIT, larg_max=640)
    for i, (m, c) in enumerate((("TRUE", VERT), ("FALSE", ROUGE))):
        y = 330 + i * 185
        rrect(ctx, 610, y + 12, 590, 150, 75); ctx.set_source_rgb(*[v * 0.5 for v in c]); ctx.fill()
        rrect(ctx, 610, y, 590, 150, 75); ctx.set_source_rgb(*c); ctx.fill()
        ecrire(ctx, F, m, 905, y + 76, 118, BLANC)
    s.write_to_png(str(out))
    return out


TITRES = ["True or False? An Octopus Has 3 Hearts 🐙 {n} Facts That Sound Fake", "Is a Banana Really a Berry? 🍌 True or False: {n} Surprising Facts",
          "3 Lives, {n} Facts: True or False? 🧠 Science Trivia", "Are Bats Really Blind? 🦇 {n} True or False Myths, Busted",
          "Can Sloths Turn Green? 🦥 True or False Trivia, {n} Questions", "Could Saturn Float? 🪐 {n} True or False Questions About Everything"]
DESCS = [
    "Some of these facts sound completely made up... and they are real. Others are myths almost everybody believes.\n\n"
    "Four rounds: animals, the human body, space and our planet, food and everyday things. You get three lives per round, and "
    "every answer comes with a short explanation.\n\n{chaps}\n\nWhich one fooled you? Tell us 👇\n\n#trueorfalse #trivia #facts #generalknowledge",
    "Welcome to the show! {n} statements, two buttons, and only a few seconds to decide.\n\n{chaps}\n\nThree mistakes and your round is over, "
    "but you get your lives back in the next one. Which round did you survive?\n\n#triviaquiz #truefalse #didyouknow #funfacts",
    "Myth or fact? People repeat many of these at school, at home and online, and some are simply wrong.\n\n{chaps}\n\n"
    "Learn {n} short facts you can use to surprise your friends tonight. Which one will you tell first?\n\n#funfacts #mythbusting #quiztime #learnsomethingnew",
]
TAGS = ["true or false", "true or false quiz", "trivia", "general knowledge quiz", "fun facts", "animal facts", "human body facts",
        "space facts", "myths", "did you know", "science quiz", "quiz for kids", "family quiz", "odd hunt"]


def metadata(seed: int, segs, chaps: str) -> tuple[str, str]:
    ed, n = edition(seed), len(contenu(segs))
    return TITRES[ed % len(TITRES)].format(n=n), DESCS[ed % len(DESCS)].format(n=n, chaps=chaps)


def produce(segs, out: Path, seed: int, t_from=0.0, t_to=None) -> Path:
    return assembler(rendre(dessine, segs, out, t_from, t_to), son(segs, seed), segs, out, t_from, t_to)
