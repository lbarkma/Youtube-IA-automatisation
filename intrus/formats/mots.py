"""Longue « devine le mot avec les émojis » : 🧈 + 🪰 = BUTTERFLY. Style affiche pop : fond clair à rayons, cartes blanches à
gros contour, cases de lettres façon pendu, ukulélé et claquements de doigts. Six manches à thème, aucun intrus."""
from __future__ import annotations

import math
import random
from pathlib import Path

from intrus import longue
from intrus.formats.commun import (H, W, Piste, Seg, assembler, back, basse, bois, bruit, caisse, carte, claquement, confettis,
                                   corde, ease, ecrire, hz, image, largeur, objet, placer, rendre, seg_a)
from intrus.formats.mots_banque import MOTS

NOM = "mots"
TYPE = "emoji word quiz"
F = "Titan One"
ENCRE = (0.13, 0.1, 0.25)
PAR_MANCHE = 8
REVELE = 2.7
# un ordre de manches et des couleurs différents à chaque édition
THEMES = {"ANIMALS": ("ANIMALS", ["butterfly", "fish", "horse_face", "bug"]), "FOOD": ("FOOD", ["pie", "bread", "melon", "egg"]),
          "AT HOME": ("AT HOME", ["key", "door", "chair", "bathtub"]), "PEOPLE": ("PEOPLE", ["boy", "ear", "brain", "crown"]),
          "OUTSIDE": ("OUTSIDE", ["sun", "tent", "bus", "castle"]), "TWISTERS": ("BRAIN TWISTERS", ["collision", "eyes", "brain", "fire"])}
FONDS = [((1, 0.93, 0.76), (1, 0.87, 0.6)), ((0.78, 0.94, 0.86), (0.66, 0.89, 0.78)), ((1, 0.84, 0.82), (1, 0.75, 0.73)),
         ((0.82, 0.88, 1), (0.71, 0.8, 1)), ((0.9, 0.84, 1), (0.82, 0.74, 1)), ((1, 0.8, 0.55), (1, 0.71, 0.4))]
VERT, JAUNE, ROSE = (0.25, 0.78, 0.45), (1, 0.8, 0.12), (1, 0.36, 0.5)
# mots de la miniature, un par édition : le premier niveau de la vidéo tient toujours cette promesse
VEDETTES = ["BUTTERFLY", "HONEYMOON", "ROCKSTAR", "KEYHOLE", "BOOKWORM", "RAINBOW", "COWBOY"]


def edition(seed: int) -> int:
    """Rang de cette longue parmi celles du même type (0, 1, 2…)."""
    from intrus import formats
    return sum(formats.nom_de(s) == NOM for s in range(formats.PREMIERE, seed))


def build(seed: int, salt: int = 0, vus: set[str] | None = None) -> list[Seg]:
    rng = random.Random(seed * 101 + salt)
    ed = edition(seed)
    vedette = VEDETTES[ed % len(VEDETTES)]
    if vus is None:
        from intrus import doublons
        vus = {g for f in doublons.charger() if f["seed"] < seed and f.get("format") == NOM for g in f["grilles"]}
    libres = {th: [m for m in MOTS if m[2] == th and m[0] not in vus and m[0] not in VEDETTES] for th in THEMES}
    ordre = ["ANIMALS", "FOOD", "AT HOME", "PEOPLE", "OUTSIDE"]
    rng.shuffle(ordre)
    th_v = next(m[2] for m in MOTS if m[0] == vedette)
    ordre.remove(th_v)
    ordre = [th_v] + ordre + ["TWISTERS"]
    segs, n, utilises = [], 0, set()
    total = PAR_MANCHE * len(ordre)
    for k, th in enumerate(ordre):
        choix = []
        deja = {e for m in MOTS if m[0] == vedette for e, _ in m[1]} if k == 0 else set()
        for m in sorted(rng.sample(libres[th], len(libres[th])), key=lambda m: sum(e in utilises for e, _ in m[1])):
            if len(choix) < PAR_MANCHE - (k == 0) and not deja & {e for e, _ in m[1]}:
                choix.append(m); deja |= {e for e, _ in m[1]}  # un émoji : une seule fois par manche, le moins possible ailleurs
        utilises |= deja
        choix.sort(key=lambda m: (len(m[1]), len(m[0]) + rng.random() * 3))  # les mots courts d'abord dans chaque manche
        if k == 0:
            choix = [m for m in MOTS if m[0] == vedette] + choix
        if k:
            segs.append(Seg("manche", 3.0, {"k": k, "theme": th, "score": k == 3}, chapter=f"Round {k + 1}: {THEMES[th][0].title()}"))
        for rep, parts, _ in choix:
            n += 1
            cherche = [6.0, 7.0, 7.5, 7.5, 8.0, 9.0][k] + (1.0 if len(rep) > 11 else 0)
            lettres = [i for i, c in enumerate(rep) if c != " "]
            indices = [0] + rng.sample(lettres[1:], 1 if len(rep) < 10 else 2)
            segs.append(Seg("mot", cherche + REVELE, {"n": n, "total": total, "rep": rep, "parts": parts, "k": k, "theme": th,
                                                      "cherche": cherche, "indices": indices},
                            chapter=f"Round 1: {THEMES[th][0].title()}" if n == 1 else ""))
    segs.append(Seg("fin", 14.0, {"total": n, "k": 5}, chapter="Your score"))
    return placer(segs)


def contenu(segs) -> list[str]:
    return [s.data["rep"] for s in segs if s.kind == "mot"]


def emojis(segs) -> set[str]:
    return {e for s in segs if s.kind == "mot" for e, _ in s.data["parts"]}


# ------------------------------------------------------------------ dessin
def fond(ctx, k, t):
    c1, c2 = FONDS[k % len(FONDS)]
    ctx.set_source_rgb(*c1); ctx.paint()
    ctx.set_source_rgb(*c2)
    n = 14
    for i in range(n):  # rayons qui tournent lentement derrière les cartes
        a = 2 * math.pi * i / n + t * 0.05
        ctx.move_to(W / 2, 440); ctx.line_to(W / 2 + 1500 * math.cos(a), 440 + 1500 * math.sin(a))
        ctx.line_to(W / 2 + 1500 * math.cos(a + math.pi / n), 440 + 1500 * math.sin(a + math.pi / n)); ctx.close_path()
    ctx.fill()


def etiquette(ctx, s, x, y, taille, fond_c, txt=(1, 1, 1), align="c"):
    w = largeur(ctx, F, s, taille) + taille * 1.2
    x0 = {"c": x - w / 2, "l": x, "r": x - w}[align]
    carte(ctx, x0, y - taille * 0.85, w, taille * 1.7, taille * 0.5, fond_c, ENCRE, 6, 6)
    ecrire(ctx, F, s, x0 + w / 2, y, taille, txt)


def chrono(ctx, reste, total, x=W / 2, y=955):
    r = 68
    ctx.new_sub_path(); ctx.arc(x + 6, y + 6, r + 4, 0, 7); ctx.set_source_rgb(*ENCRE); ctx.fill()
    ctx.new_sub_path(); ctx.arc(x, y, r, 0, 7); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    f = max(0, reste / total)
    ctx.move_to(x, y); ctx.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * f); ctx.close_path()
    ctx.set_source_rgb(*(ROSE if reste <= 3 else JAUNE)); ctx.fill()
    ctx.new_sub_path(); ctx.arc(x, y, r, 0, 7); ctx.set_source_rgb(*ENCRE); ctx.set_line_width(8); ctx.stroke()
    ecrire(ctx, F, str(max(1, math.ceil(reste))), x, y, 62 * (1 + 0.15 * (reste % 1 if reste <= 3 else 0)), ENCRE)


def cases(ctx, d, tl, y=742):
    rep = d["rep"]
    unite = min(112, 1640 / sum(1 if c != " " else 0.45 for c in rep))
    x = W / 2 - sum(unite * (1 if c != " " else 0.45) for c in rep) / 2
    c0 = d["cherche"]
    h1, h2 = c0 * 0.45, c0 * 0.72
    q = 0
    for i, ch in enumerate(rep):
        if ch == " ":
            x += unite * 0.45
            continue
        tr = c0 + q * 0.045
        t_ind = {d["indices"][0]: h1, **{j: h2 for j in d["indices"][1:]}}.get(i, 99)
        t_vis = min(tr, t_ind)
        cs = unite - 12
        saut = 0 if tl < tr else -26 * math.sin(min(1, (tl - tr) / 0.28) * math.pi)
        fond_c = VERT if tl >= tr else (JAUNE if tl >= t_ind else (1, 1, 1))
        carte(ctx, x + 6, y - cs * 0.58 + saut, cs, cs * 1.16, 16, fond_c, ENCRE, 6, 7)
        if tl >= t_vis:
            p = back(min(1, (tl - t_vis) / 0.25))
            ecrire(ctx, F, ch, x + 6 + cs / 2, y + saut, cs * 0.72 * p + 1, (1, 1, 1) if tl >= tr else ENCRE,
                   0 if tl < tr else 8, ENCRE)
        x += unite; q += 1


def dessine_mot(ctx, d, tl, t):
    fond(ctx, d["k"], t)
    etiquette(ctx, f"ROUND {d['k'] + 1}: {THEMES[d['theme']][0]}", 60, 82, 44, ENCRE, align="l")
    etiquette(ctx, f"{d['n']} / {d['total']}", W - 66, 82, 44, (1, 1, 1), ENCRE, align="r")
    n = len(d["parts"]); c0 = d["cherche"]
    cote = 400 if n == 2 else 350
    ecart = 640 if n == 2 else 520
    vu = tl >= c0
    rapproche = 1 - 0.12 * ease((tl - c0) / 0.3) if vu else 1
    for i, (e, mot) in enumerate(d["parts"]):
        p = back(min(1, max(0, tl + 0.12 - i * 0.12) / 0.32))
        if p <= 0.02:  # échelle quasi nulle : cairo refuse
            continue
        cx = W / 2 + (i - (n - 1) / 2) * ecart * rapproche
        cy = 380 + 5 * math.sin(t * 2.2 + i * 1.7)
        ctx.save(); ctx.translate(cx, cy); ctx.scale(p, p); ctx.rotate((-0.045, 0.045, -0.03)[i] * (1 if not vu else 0.4))
        carte(ctx, -cote / 2, -cote / 2, cote, cote, 46, (1, 1, 1), ENCRE, 10, 14)
        objet(ctx, e, 0, 0 if not vu else -24, cote * 0.68)
        ctx.restore()
        if vu:
            q = max(0.02, back(min(1, (tl - c0) / 0.3)))
            ctx.save(); ctx.translate(cx, cy + cote / 2 - 14); ctx.scale(q, q)
            etiquette(ctx, mot, 0, 0, 46 if len(mot) < 9 else 38, ROSE)
            ctx.restore()
    for i in range(n - 1):
        cx = W / 2 + (i - (n - 2) / 2) * ecart * rapproche
        ecrire(ctx, F, "+", cx, 380, 170 if n == 2 else 130, (1, 1, 1), 26, ENCRE)
    cases(ctx, d, tl)
    if not vu:
        chrono(ctx, c0 - tl, c0, y=898 if d["n"] <= 2 else 930)
        if d["n"] <= 2:
            etiquette(ctx, "2 EMOJIS = 1 WORD!  SAY IT BEFORE THE TIMER ENDS" if d["n"] == 1 else "1 POINT FOR EACH WORD. KEEP COUNT!",
                      W / 2, 1026, 34, ENCRE)
    else:
        p = back(min(1, (tl - c0 - 0.15) / 0.3)) if tl > c0 + 0.15 else 0
        if p > 0.02:
            ctx.save(); ctx.translate(W / 2, 950); ctx.scale(p, p)
            etiquette(ctx, "GOT IT?  +1 POINT", 0, 0, 52, VERT)
            ctx.restore()
        confettis(ctx, tl - c0, d["n"], W / 2, 560)


def dessine_manche(ctx, d, tl, t):
    fond(ctx, d["k"], t)
    nom, ems = THEMES[d["theme"]]
    for i, e in enumerate(ems):
        p = back(min(1, max(0, tl - 0.15 - i * 0.08) / 0.35))
        if p > 0.02:
            objet(ctx, e, W / 2 + (i - 1.5) * 330, 800 - 40 * abs(math.sin(t * 3 + i)), 230 * p)
    p = back(min(1, tl / 0.35))
    ctx.save(); ctx.translate(W / 2, 330); ctx.scale(max(0.02, p), max(0.02, p)); ctx.rotate(-0.03)
    carte(ctx, -640, -190, 1280, 380, 60, (1, 1, 1), ENCRE, 12, 18)
    ecrire(ctx, F, f"ROUND {d['k'] + 1}", 0, -88, 92, ROSE)
    ecrire(ctx, F, nom, 0, 62, 150, ENCRE, larg_max=1160)
    ctx.restore()
    if d["score"]:
        etiquette(ctx, "HALFWAY! COMMENT YOUR SCORE OUT OF 24", W / 2, 616, 50, VERT)


def dessine_fin(ctx, d, tl, t):
    fond(ctx, d["k"], t)
    ecrire(ctx, F, f"YOUR SCORE OUT OF {d['total']}?", W / 2, 120, 110, (1, 1, 1), 26, ENCRE)
    rangs = [("0 - 19", "WORD ROOKIE", (1, 1, 1)), ("20 - 33", "WORD HUNTER", JAUNE), ("34 - 42", "WORD MASTER", (0.45, 0.75, 1)),
             ("43 - 48", "WORD GENIUS", VERT)]
    for i, (a, b, c) in enumerate(rangs):
        p = ease((tl - 0.3 - i * 0.35) / 0.35)
        if p > 0:
            y = 250 + i * 118
            carte(ctx, 90 - 900 * (1 - p), y, 830, 96, 26, c, ENCRE, 7, 8)
            ecrire(ctx, F, a, 240 - 900 * (1 - p), y + 48, 46, ENCRE)
            ecrire(ctx, F, b, 640 - 900 * (1 - p), y + 48, 50, ENCRE)
    etiquette(ctx, "WRITE IT IN THE COMMENTS!", 505, 800, 46, ROSE)
    etiquette(ctx, "NEW QUIZ EVERY DAY: SUBSCRIBE", 505, 920, 40, ENCRE)
    # place libre à droite pour les vidéos de fin d'écran
    carte(ctx, 1040, 300, 790, 445, 40, (1, 1, 1), ENCRE, 9, 14)
    objet(ctx, "brain", 1435, 480 + 12 * math.sin(t * 2), 220)
    ecrire(ctx, F, "NEXT QUIZ", 1435, 665, 66, ENCRE)


def dessine(ctx, segs, t):
    s = seg_a(segs, t)
    {"mot": dessine_mot, "manche": dessine_manche, "fin": dessine_fin}[s.kind](ctx, s.data, t - s.t0, t)


# ------------------------------------------------------------------ son
def reglage_musique(seed: int) -> dict:
    ed = edition(seed)
    return {"format": NOM, "bpm": [104, 112, 98, 108][ed % 4], "ton": [0, 5, -3, 2, 7][ed % 5], "suite": ed % 3}


SUITES = [[(0, "M"), (9, "m"), (5, "M"), (7, "M")], [(0, "M"), (5, "M"), (0, "M"), (7, "M")], [(0, "M"), (4, "m"), (5, "M"), (7, "M")]]


def musique(p: Piste, duree: float, seed: int):
    """Ukulélé en contretemps swing + basse ronde + claquements de doigts, petite mélodie sifflée une grille sur deux."""
    m = reglage_musique(seed)
    noire = 60 / m["bpm"]
    suite = SUITES[m["suite"]]
    snap, sh = claquement(0.10), bruit(0.05, 0.012, 0) * 0.035
    melodie = [[7, None, 9, 7, None, 4, None, None], [4, None, 7, 4, None, 2, 0, None], [9, None, 7, 9, 12, None, 9, None], [7, 5, 4, 2, None, None, None, None]]
    t, mesure = 0.0, 0
    while t < duree:
        rac, mode = suite[mesure % 4]
        rac += m["ton"]
        accord = [rac, rac + (4 if mode == "M" else 3), rac + 7, rac + 12]
        for b in range(4):
            tb = t + b * noire
            contre = tb + noire * 0.64
            for q, n in enumerate(accord):  # accord gratté sur le contretemps
                p.add(corde(hz(n), 0.45, 0.985), contre + q * 0.012, 0.085)
                if b == 0:
                    p.add(corde(hz(n), 0.9, 0.994), tb + q * 0.014, 0.075)
            if b in (0, 2):
                p.add(basse(hz(rac if b == 0 else rac + 7, 130.81), noire * 1.3, 0.075), tb)
            if b in (1, 3):
                p.add(snap, tb)
            p.add(sh, tb); p.add(sh, contre, 0.7)
        if (mesure // 4) % 2 == 1:
            for i, n in enumerate(melodie[mesure % 4]):
                if n is not None:
                    tm = t + (i // 2) * noire + (noire * 0.64 if i % 2 else 0)
                    p.add(longue.tone(hz(n + m["ton"] + 12), 0.35, 0.032, 0.16, (1, 0.05)), tm)
        t += 4 * noire
        mesure += 1


def son(segs, seed: int) -> Piste:
    duree = segs[-1].t0 + segs[-1].dur
    p = Piste(duree)
    musique(p, duree - 1.0, seed)
    toc = bois(740, 0.16, 0.03)
    for s in segs:
        d = s.data
        if s.kind == "mot":
            c = s.t0 + d["cherche"]
            for i in range(len(d["parts"])):
                p.add(longue.pop(0.16), s.t0 + 0.02 + i * 0.12)
            for k in (3, 2, 1):  # le chrono ne se fait entendre que sur les 3 dernières secondes
                p.add(toc, c - k)
            p.add(bois(990, 0.10, 0.06), s.t0 + d["cherche"] * 0.45)
            p.add(bois(1110, 0.10, 0.06), s.t0 + d["cherche"] * 0.72)
            q = len(d["rep"].replace(" ", ""))
            gamme = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]
            for i in range(q):
                p.add(bois(hz(gamme[min(10, i * 10 // max(1, q - 1))], 523.25), 0.13, 0.07), c + i * 0.045)
            for n in (0, 4, 7, 12):
                p.add(bois(hz(n, 523.25), 0.11, 0.22), c + q * 0.045 + 0.05)
        elif s.kind == "manche":
            for i, n in enumerate((0, 4, 7, 12, 7, 12)):
                p.add(corde(hz(n + 12), 0.7, 0.995), s.t0 + 0.1 + i * 0.11, 0.22)
            p.add(caisse(0.3), s.t0 + 0.1); p.add(claquement(0.25), s.t0 + 0.76)
        else:
            for i, n in enumerate((0, 4, 7, 12, 16, 19, 24)):
                p.add(corde(hz(n + 12), 1.0, 0.996), s.t0 + 0.1 + i * 0.09, 0.22)
    return p


# ------------------------------------------------------------------ miniature, titre
def cle_miniature(seed: int) -> str:
    return "MOT " + VEDETTES[edition(seed) % len(VEDETTES)]


MINI = [((0.45, 0.85, 1), (0.3, 0.74, 0.98)), ((1, 0.78, 0.2), (1, 0.68, 0.1)), ((1, 0.55, 0.62), (0.98, 0.44, 0.53)),
        ((0.55, 0.9, 0.6), (0.42, 0.82, 0.5)), ((0.75, 0.62, 1), (0.65, 0.5, 0.98))]


def thumbnail(out: Path, seed: int, salt: int = 0) -> Path:
    """Deux émojis géants, un « = ? » et rien d'autre : tout l'opposé de la grille d'intrus."""
    import cairo
    Wt, Ht = 1280, 720
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, Wt, Ht)
    ctx = cairo.Context(s)
    c1, c2 = MINI[(edition(seed) + salt) % len(MINI)]
    ctx.set_source_rgb(*c1); ctx.paint(); ctx.set_source_rgb(*c2)
    for i in range(12):
        a = 2 * math.pi * i / 12 + 0.12 + salt * 0.1
        ctx.move_to(Wt / 2, 430); ctx.line_to(Wt / 2 + 1100 * math.cos(a), 430 + 1100 * math.sin(a))
        ctx.line_to(Wt / 2 + 1100 * math.cos(a + math.pi / 12), 430 + 1100 * math.sin(a + math.pi / 12)); ctx.close_path()
    ctx.fill()
    parts = next(m[1] for m in MOTS if m[0] == VEDETTES[edition(seed) % len(VEDETTES)])
    ecrire(ctx, F, "GUESS THE WORD", Wt / 2, 92, 128, (1, 1, 1), 34, ENCRE, larg_max=1160)
    for i, (e, _) in enumerate(parts):
        cx = 250 + i * 440
        ctx.save(); ctx.translate(cx, 440); ctx.rotate((-0.06, 0.05)[i])
        carte(ctx, -178, -178, 356, 356, 44, (1, 1, 1), ENCRE, 13, 16)
        objet(ctx, e, 0, 0, 276)
        ctx.restore()
    ecrire(ctx, F, "+", 470, 440, 180, JAUNE, 34, ENCRE)
    ecrire(ctx, F, "=", 912, 440, 150, JAUNE, 34, ENCRE)
    ecrire(ctx, F, "?", 1108, 440, 400, ROSE, 44, ENCRE)
    s.write_to_png(str(out))
    return out


TITRES = ["Guess the WORD by Emojis! {a} + {b} = ? | {n} Word Puzzles", "{a} + {b} = ? Guess {n} Hidden Words from Emojis",
          "{n} Emoji Words to Guess: Can You Solve {a} + {b}?", "Emoji Word Quiz: What Does {a} + {b} Spell? | {n} Riddles"]
DEBUTS = {"BUTTERFLY": ("🧈", "🪰"), "HONEYMOON": ("🍯", "🌕"), "ROCKSTAR": ("🪨", "⭐"), "KEYHOLE": ("🔑", "🕳️"),
          "BOOKWORM": ("📚", "🪱"), "RAINBOW": ("🌧️", "🏹"), "COWBOY": ("🐮", "👦")}
DESCS = [
    "Two little pictures, one big word. {a} + {b} is the warm-up... the last round is where most people get stuck!\n\n"
    "You get a few seconds for each puzzle, and one or two letters appear to help you. Say the word out loud before the clock stops.\n\n"
    "{chaps}\n\n48 words, 1 point each. Tell us your total, and invent your own emoji word for the other players 👇\n\n"
    "#guesstheword #emojipuzzle #wordgame #compoundwords",
    "Put the pictures together and read what they say: {a} + {b} = ...?\n\nSix rounds, eight words in each. Great for kids, "
    "classrooms and anyone learning English.\n\n{chaps}\n\nWhich word made you laugh? Write it below.\n\n"
    "#wordquiz #emojiwords #learnenglish #brainteaser",
    "How well do you read emoji? {a} + {b} makes a real English word, and so do the 47 others in this video.\n\n"
    "No voice, no tricks: look, combine, answer.\n\n{chaps}\n\n43 or more correct? You are a word genius. Prove it in the comments!\n\n"
    "#emojiriddles #guesstheword #vocabulary #quizgame",
]
TAGS = ["guess the word", "guess the word by emoji", "emoji word quiz", "compound words", "emoji puzzle", "word game", "word puzzle",
        "emoji riddles", "guess the emoji", "vocabulary quiz", "english words", "family quiz", "brain teaser", "odd hunt"]


def metadata(seed: int, segs, chaps: str) -> tuple[str, str]:
    ed = edition(seed)
    a, b = DEBUTS[VEDETTES[ed % len(VEDETTES)]]
    n = len(contenu(segs))
    return TITRES[ed % len(TITRES)].format(a=a, b=b, n=n), DESCS[ed % len(DESCS)].format(a=a, b=b, chaps=chaps)


def produce(segs, out: Path, seed: int, t_from=0.0, t_to=None) -> Path:
    return assembler(rendre(dessine, segs, out, t_from, t_to), son(segs, seed), segs, out, t_from, t_to)
