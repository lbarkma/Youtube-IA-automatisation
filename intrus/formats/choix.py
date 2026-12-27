"""Longue « tu préfères… MAIS » : deux choix face à face, puis un piège tombe de chaque côté : tu gardes ou tu changes ?
Écran coupé en deux couleurs, police affiche, disco. Pas de bonne réponse, donc pas de score mais un profil à la fin."""
from __future__ import annotations

import math
import random
from pathlib import Path

import numpy as np

from intrus import longue
from intrus.formats.choix_banque import CHOIX
from intrus.formats.commun import (H, SR, W, Piste, Seg, assembler, back, bruit, caisse, ease, ecrire, hz, lignes, objet, placer,
                                   rendre, rrect, seg_a)

NOM = "choix"
TYPE = "would you rather"
F = "Bowlby One SC"
NOIR = (0.07, 0.06, 0.1)
JAUNE = (1, 0.84, 0.1)
PAR_MANCHE = 11
CHOISIR, PIEGE = 6.0, 5.2
THEMES = ["SUPERPOWERS", "FOOD", "DAILY LIFE", "WILD ADVENTURES"]
# (gauche, droite) : la paire de couleurs change à chaque manche
PAIRES = [((0.93, 0.2, 0.25), (0.12, 0.42, 0.95)), ((1, 0.5, 0.1), (0.05, 0.6, 0.6)), ((0.55, 0.25, 0.85), (0.1, 0.65, 0.35)),
          ((0.92, 0.2, 0.55), (0.16, 0.2, 0.5))]
# premier choix de chaque édition = celui de la miniature
VEDETTES = ["FLY LIKE A BIRD", "1 MILLION TODAY", "FREE PIZZA FOR LIFE", "HUG A LION", "READ MINDS", "BE FAMOUS"]


def edition(seed: int) -> int:
    from intrus import formats
    return sum(formats.nom_de(s) == NOM for s in range(formats.PREMIERE, seed))


def vedette(seed: int):
    v = VEDETTES[edition(seed) % len(VEDETTES)]
    return next(c for c in CHOIX if c[1][1] == v)


def build(seed: int, salt: int = 0, vus: set[str] | None = None) -> list[Seg]:
    rng = random.Random(seed * 211 + salt)
    if vus is None:
        from intrus import doublons
        vus = {g for f in doublons.charger() if f["seed"] < seed and f.get("format") == NOM for g in f["grilles"]}
    v = vedette(seed)
    ordre = [th for th in THEMES if th != v[0]]
    rng.shuffle(ordre)
    ordre = [v[0]] + ordre
    segs, n, total = [], 0, PAR_MANCHE * len(ordre)
    for k, th in enumerate(ordre):
        libres = [c for c in CHOIX if c[0] == th and cle(c) not in vus and c[1][1] not in VEDETTES]
        lot = rng.sample(libres, min(len(libres), PAR_MANCHE - (k == 0)))
        if k == 0:
            lot = [v] + lot
        else:
            segs.append(Seg("manche", 2.8, {"k": k, "theme": th}, chapter=th.title()))
        for c in lot:
            n += 1
            a, b = c[1], c[2]
            segs.append(Seg("choix", CHOISIR + PIEGE, {"n": n, "total": total, "k": k, "a": a, "b": b, "cle": cle(c)},
                            chapter=th.title() if n == 1 else ""))
    segs.append(Seg("fin", 15.0, {"total": n}, chapter="What your answers say about you"))
    return placer(segs)


def cle(c) -> str:
    return f"{c[1][1]} / {c[2][1]}"


def contenu(segs) -> list[str]:
    return [s.data["cle"] for s in segs if s.kind == "choix"]


def emojis(segs) -> set[str]:
    return {s.data[c][0] for s in segs if s.kind == "choix" for c in "ab"}


# ------------------------------------------------------------------ dessin
def fond(ctx, k, t, ouvre=0.0):
    """Deux moitiés séparées par une diagonale, trame de points qui défile en sens opposés."""
    g, d = PAIRES[k % len(PAIRES)]
    ctx.set_source_rgb(*d); ctx.paint()
    haut, bas = W / 2 + 90 + ouvre, W / 2 - 90 + ouvre
    ctx.move_to(0, 0); ctx.line_to(haut, 0); ctx.line_to(bas, H); ctx.line_to(0, H); ctx.close_path()
    ctx.set_source_rgb(*g); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.10)
    for cote in (0, 1):
        o = (t * 26) % 96
        for r in range(-1, 13):
            for c in range(-1, 11):
                x = cote * W / 2 + c * 96 + (r % 2) * 48 + (o if cote else -o) + 48
                y = r * 96 + o
                if (x < W / 2 + 90 - 180 * y / H - 20) == (cote == 0):
                    ctx.new_sub_path(); ctx.arc(x, y, 13, 0, 2 * math.pi)
    ctx.fill()
    ctx.move_to(haut, 0); ctx.line_to(bas, H); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(16); ctx.stroke()


def bloc(ctx, s, cx, cy, taille, larg, rgb, contour=0, interligne=1.12, max_lignes=3):
    while True:
        ls = lignes(ctx, F, s, taille, larg)
        if len(ls) <= max_lignes:
            break
        taille *= 0.92
    for i, l in enumerate(ls):
        ecrire(ctx, F, l, cx, cy + (i - (len(ls) - 1) / 2) * taille * interligne, taille, rgb, contour, NOIR)


def dessine_choix(ctx, d, tl, t):
    fond(ctx, d["k"], t)
    vu = tl >= CHOISIR
    ctx.rectangle(0, 0, W, 104); ctx.set_source_rgb(*NOIR); ctx.fill()
    ecrire(ctx, F, "STILL SURE? KEEP OR SWITCH!" if vu else "WOULD YOU RATHER...", W / 2, 53, 54, JAUNE if vu else (1, 1, 1))
    ecrire(ctx, F, f"{d['n']}/{d['total']}", W - 40, 53, 40, (1, 1, 1), align="r")
    for i, c in enumerate("ab"):
        e, choix, piege = d[c]
        cx = (W * 0.24, W * 0.76)[i]
        p = ease((tl + 0.15) / 0.35)
        dx = (-1, 1)[i] * 700 * (1 - p)
        monte = 60 * ease((tl - CHOISIR) / 0.25) if vu else 0
        ctx.new_sub_path(); ctx.arc(cx + dx, 370 - monte, 205, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.95); ctx.fill()
        objet(ctx, e, cx + dx, 370 - monte + 7 * math.sin(t * 2.6 + i * 2), 268)
        bloc(ctx, choix, cx + dx, 700 - monte * 1.5, 68, 700, (1, 1, 1), 16)
        if vu:  # le piège tombe comme une étiquette
            q = back(min(1, (tl - CHOISIR - i * 0.7) / 0.32)) if tl > CHOISIR + i * 0.7 else 0
            if q > 0.02:
                ctx.save(); ctx.translate(cx, 890); ctx.scale(q, q); ctx.rotate((-0.03, 0.03)[i])
                ctx.rectangle(-405, -100, 810, 210); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()
                ctx.rectangle(-415, -112, 810, 210); ctx.set_source_rgb(*JAUNE); ctx.fill()
                ctx.rectangle(-415, -112, 170, 64); ctx.set_source_rgb(*NOIR); ctx.fill()
                ecrire(ctx, F, "BUT...", -330, -80, 38, JAUNE)
                bloc(ctx, piege.upper(), -10, 24, 46, 740, NOIR, 0, 1.1, 2)
                ctx.restore()
    # le VS central sert de chrono : un anneau qui se vide
    y = 560
    reste, tot = (CHOISIR - tl, CHOISIR) if not vu else (CHOISIR + PIEGE - tl, PIEGE)
    ctx.new_sub_path(); ctx.arc(W / 2, y, 104, 0, 7); ctx.set_source_rgb(*NOIR); ctx.fill()
    ctx.new_sub_path(); ctx.arc(W / 2, y, 90, -math.pi / 2, -math.pi / 2 + 2 * math.pi * max(0, reste / tot))
    ctx.set_source_rgb(*JAUNE); ctx.set_line_width(16); ctx.stroke()
    if not vu and reste > 3:
        ecrire(ctx, F, "OR", W / 2, y, 66, (1, 1, 1))
    else:
        ecrire(ctx, F, str(max(1, math.ceil(reste))), W / 2, y, 84, (1, 1, 1))
    if d["n"] == 1 and not vu:
        ctx.rectangle(0, H - 96, W, 96); ctx.set_source_rgb(*NOIR); ctx.fill()
        ecrire(ctx, F, "PICK ONE FAST... EVERY CHOICE HIDES A CATCH", W / 2, H - 48, 50, JAUNE)
    if d["n"] == 1 and vu:
        ctx.rectangle(0, H - 72, W, 72); ctx.set_source_rgb(*NOIR); ctx.fill()
        ecrire(ctx, F, "COUNT HOW MANY TIMES YOU SWITCH", W / 2, H - 36, 40, (1, 1, 1))
    if d["n"] == d["total"] // 2 and vu:
        ctx.rectangle(0, H - 72, W, 72); ctx.set_source_rgb(*NOIR); ctx.fill()
        ecrire(ctx, F, "HOW MANY SWITCHES SO FAR? TELL US BELOW", W / 2, H - 36, 40, (1, 1, 1))


def dessine_manche(ctx, d, tl, t):
    fond(ctx, d["k"], t)
    p = ease(tl / 0.3)
    ctx.save(); ctx.translate(W / 2, H / 2); ctx.rotate(-0.05)
    ctx.rectangle(-1200 * p, -190, 2400 * p, 380); ctx.set_source_rgb(*NOIR); ctx.fill()
    ecrire(ctx, F, "NEXT UP", 0, -95, 70, (1, 1, 1), a=p)
    ecrire(ctx, F, d["theme"], 0, 55, 170, JAUNE, larg_max=1500, a=p)
    ctx.restore()


def dessine_fin(ctx, d, tl, t):
    fond(ctx, 0, t)
    ctx.rectangle(0, 0, W, 150); ctx.set_source_rgb(*NOIR); ctx.fill()
    ecrire(ctx, F, "HOW MANY TIMES DID YOU SWITCH?", W / 2, 76, 78, JAUNE)
    profils = [("0 - 8", "THE ROCK", "you never look back", "rock"), ("9 - 18", "THE THINKER", "you weigh everything", "brain"),
               ("19 - 30", "THE FOX", "you always find a better deal", "fox"),
               (f"31 - {d['total']}", "THE WIND", "nobody can predict you", "wind_face")]
    for i, (a, b, c, e) in enumerate(profils):
        p = ease((tl - 0.3 - i * 0.5) / 0.35)
        if p > 0:
            x, y = 60 - 1000 * (1 - p), 190 + i * 172
            rrect(ctx, x, y, 960, 152, 20); ctx.set_source_rgb(1, 1, 1); ctx.fill()
            objet(ctx, e, x + 90, y + 76, 118)
            ecrire(ctx, F, a, x + 270, y + 76, 46, PAIRES[0][0])
            ecrire(ctx, F, b, x + 640, y + 52, 54, NOIR)
            ecrire(ctx, F, c.upper(), x + 640, y + 112, 27, NOIR)
    rrect(ctx, 1100, 250, 760, 428, 20); ctx.set_source_rgba(*NOIR, 0.55); ctx.fill()
    ecrire(ctx, F, "ONE MORE QUIZ?", 1480, 464, 58, (1, 1, 1))
    ecrire(ctx, F, "WHICH ONE ARE YOU? COMMENT!", 1480, 760, 42, JAUNE, 12, NOIR)
    ctx.rectangle(0, H - 110, W, 110); ctx.set_source_rgb(*NOIR); ctx.fill()
    ecrire(ctx, F, "A NEW QUIZ EVERY DAY: SUBSCRIBE", W / 2, H - 55, 56, (1, 1, 1))


def dessine(ctx, segs, t):
    s = seg_a(segs, t)
    {"choix": dessine_choix, "manche": dessine_manche, "fin": dessine_fin}[s.kind](ctx, s.data, t - s.t0, t)


# ------------------------------------------------------------------ son
def reglage_musique(seed: int) -> dict:
    ed = edition(seed)
    return {"format": NOM, "bpm": [118, 124, 114, 121][ed % 4], "ton": [0, 3, -2, 5, 1][ed % 5], "suite": ed % 3}


SUITES = [[0, 8, 3, 10], [0, 3, 10, 5], [0, 5, 8, 10]]  # mineur : i VI III VII, etc.


def _scie(f, dur, amp, coupe):
    """Dent de scie adoucie : basse disco et accords courts."""
    t = np.arange(int(SR * dur)) / SR
    w = sum(np.sin(2 * np.pi * f * k * t) / k * math.exp(-f * k / coupe) for k in range(1, 9))
    return (w * np.minimum(1, t / 0.004) * np.minimum(1, (dur - t) / 0.02) * amp).astype(np.float32)


def musique(p: Piste, duree: float, seed: int):
    m = reglage_musique(seed)
    noire = 60 / m["bpm"]
    suite = SUITES[m["suite"]]
    kick, clap, charley = caisse(0.20), bruit(0.12, 0.03, 3) * 0.13, bruit(0.07, 0.02, 0) * 0.045
    cache = {}

    def son(cle, f):
        if cle not in cache:
            cache[cle] = f()
        return cache[cle]
    t, mes = 0.0, 0
    while t < duree:
        rac = suite[mes % 4] + m["ton"]
        rac_b = rac - 12 if rac > 4 else rac
        majeur = suite[mes % 4] in (3, 8, 10)
        accord = [rac, rac + (4 if majeur else 3), rac + 7]
        for b in range(4):
            tb = t + b * noire
            p.add(kick, tb)
            if b % 2:
                p.add(clap, tb)
            p.add(charley, tb + noire / 2)
            p.add(son(("b", rac_b), lambda: _scie(hz(rac_b, 65.41), noire * 0.42, 0.085, 420)), tb)
            p.add(son(("B", rac_b), lambda: _scie(hz(rac_b, 130.81), noire * 0.42, 0.075, 500)), tb + noire / 2)
        for pos in ((0.5, 1.5, 2.25, 3.5) if (mes // 4) % 2 else (0.5, 1.75, 3.0)):
            for n in accord:
                p.add(son(("s", n), lambda n=n: _scie(hz(n), 0.16, 0.030, 1500)), t + pos * noire)
        t += 4 * noire
        mes += 1


def son(segs, seed: int) -> Piste:
    duree = segs[-1].t0 + segs[-1].dur
    p = Piste(duree)
    musique(p, duree - 1.0, seed)
    boum = caisse(0.5)
    for s in segs:
        if s.kind == "choix":
            p.add(longue.whoosh(0.13, 0.3), s.t0)
            for k in (3, 2, 1):
                p.add(longue.tone(660, 0.08, 0.16, 0.03, (1, 0, 0.3)), s.t0 + CHOISIR - k)
            for i in (0, 1):  # le piège : chute « oh non »
                tp = s.t0 + CHOISIR + i * 0.7
                p.add(boum, tp)
                for j, n in enumerate((3, 0) if i == 0 else (1, -4)):
                    p.add(_scie(hz(n), 0.22, 0.10, 900), tp + 0.05 + j * 0.16)
        elif s.kind == "manche":
            for j, n in enumerate((0, 7, 12)):
                p.add(_scie(hz(n), 0.3, 0.12, 1500), s.t0 + 0.05 + j * 0.12)
            p.add(longue.whoosh(0.25, 0.5), s.t0)
        else:
            for j, n in enumerate((0, 3, 7, 12, 15)):
                p.add(_scie(hz(n), 0.4, 0.10, 1500), s.t0 + 0.1 + j * 0.12)
    return p


# ------------------------------------------------------------------ miniature, titre
def cle_miniature(seed: int) -> str:
    return "CHOIX " + vedette(seed)[1][1]


COURT = {"FLY LIKE A BIRD": ("FLY", "INVISIBLE"), "1 MILLION TODAY": ("1 MILLION", "100/DAY"), "FREE PIZZA FOR LIFE": ("PIZZA", "BURGERS"),
         "HUG A LION": ("LION", "SHARK"), "READ MINDS": ("READ MINDS", "STOP TIME"), "BE FAMOUS": ("FAMOUS", "RICH")}
TITRES = ["Would You Rather... BUT With a Catch 😈 Fly or Be Invisible? {n} Funny Choices",
          "Pick One! $1 Million Today or $100 Every Day? {n} Would You Rather Questions",
          "Would You STILL Pick Pizza? {n} Impossible Choices With a Twist 🍕🍔",
          "Hug a Lion or Swim With Sharks? {n} Would You Rather Dilemmas 🦁🦈",
          "Read Minds or Stop Time? Keep or Switch in {n} Tricky Choices 🧠⏳", "Famous or Rich? {n} Would You Rather Choices That Backfire ⭐💸"]
DESCS = [
    "You pick... and then you find out what's wrong with it. 😈\n\nEach question gives you six seconds to choose a side. Right after that, "
    "both sides reveal their catch. Do you keep your answer or switch?\n\n{chaps}\n\nCount your switches: at the end, your number tells which "
    "kind of player you are. Then ask your family the same questions!\n\n#wouldyourather #thisorthat #funnyquestions #familygame",
    "There is no right answer here, only regrets. Choose left or right, then see the hidden catch.\n\n{chaps}\n\nWhich question was "
    "the hardest for you? Write its number, and invent a worse one 👇\n\n#wouldyouratherquestions #partygame #dilemma #choices",
    "Easy choices? Wait for the BUT. Every option in this game turns against you after a few seconds.\n\n{chaps}\n\nPerfect for road trips, "
    "classrooms and evenings with friends. Rock, Thinker, Fox or Wind: which one are you?\n\n#wouldyourather #icebreaker #gamenight #pickone",
]
TAGS = ["would you rather", "would you rather questions", "would you rather game", "this or that", "pick one", "funny questions",
        "hard choices", "would you rather for kids", "party game", "family game", "icebreaker", "dilemma", "superpowers", "odd hunt"]


def metadata(seed: int, segs, chaps: str) -> tuple[str, str]:
    ed = edition(seed)
    return TITRES[ed % len(TITRES)].format(n=len(contenu(segs))), DESCS[ed % len(DESCS)].format(chaps=chaps)


def thumbnail(out: Path, seed: int, salt: int = 0) -> Path:
    import cairo
    Wt, Ht = 1280, 720
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, Wt, Ht)
    ctx = cairo.Context(s)
    g, d = PAIRES[(edition(seed) + salt) % len(PAIRES)]
    ctx.set_source_rgb(*d); ctx.paint()
    ctx.move_to(0, 0); ctx.line_to(720, 0); ctx.line_to(560, Ht); ctx.line_to(0, Ht); ctx.close_path(); ctx.set_source_rgb(*g); ctx.fill()
    ctx.move_to(720, 0); ctx.line_to(560, Ht); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(16); ctx.stroke()
    v = vedette(seed)
    for i, x in enumerate((305, 965)):
        ctx.new_sub_path(); ctx.arc(x, 300, 215, 0, 7); ctx.set_source_rgba(1, 1, 1, 0.25); ctx.fill()
        objet(ctx, v[1 + i][0], x, 300, 370)
        ecrire(ctx, F, COURT[v[1][1]][i], x + (-10, 10)[i], 612, 104, (1, 1, 1), 28, NOIR, larg_max=530)
    ctx.new_sub_path(); ctx.arc(640, 330, 92, 0, 7); ctx.set_source_rgb(*NOIR); ctx.fill()
    ecrire(ctx, F, "OR", 640, 330, 82, JAUNE)
    s.write_to_png(str(out))
    return out


def produce(segs, out: Path, seed: int, t_from=0.0, t_to=None) -> Path:
    return assembler(rendre(dessine, segs, out, t_from, t_to), son(segs, seed), segs, out, t_from, t_to)
