"""Longues Odd Hunt « Numbers & Letters » : l'intrus parmi des chiffres, des lettres puis des codes de 2 à 4 caractères.

23/12 : sur les 3 dernières semaines, les longues « odd one out » en chiffres et lettres font 18 k à 264 k vues chez des
chaînes très différentes (Quiz Blitz, DAILY QUIZ, Quiz Star), sans dépendre de Noël, alors que nous sortions chaque jour
la même chasse aux emojis. Une longue sur deux passe sur ce jeu (intrus/themes_longue.py).

Un « glyphe » se nomme « t:<texte>:<couleur> » et se manipule comme un emoji dans intrus/longue.py.
"""
from __future__ import annotations

import functools
import random

COULEURS = [(0.90, 0.16, 0.22), (0.10, 0.42, 0.92), (0.05, 0.60, 0.32), (0.58, 0.22, 0.86), (0.95, 0.42, 0.05),
            (0.88, 0.14, 0.55), (0.03, 0.55, 0.62), (0.20, 0.20, 0.36)]
MAJ = "ABCDEFGHJKLMNPQRSTUVWXYZ"   # sans I ni O, trop ambigus seuls
CHIF = "23456789"
MIN = "abdeghkmnpqrty"
# presque pareils, un seul caractère
SOSIES = [("6", "9"), ("M", "W"), ("E", "F"), ("P", "R"), ("O", "Q"), ("C", "G"), ("8", "B"), ("5", "S"), ("2", "Z"), ("1", "7"),
          ("U", "V"), ("b", "d"), ("p", "q"), ("h", "n"), ("3", "8"), ("K", "X"), ("D", "O"), ("V", "Y"), ("N", "M"), ("T", "Y"),
          ("6", "8"), ("G", "6"), ("A", "4"), ("b", "6"), ("g", "9"), ("H", "N"), ("L", "E"), ("J", "U"), ("P", "F"), ("R", "K"),
          ("B", "R"), ("d", "q"), ("a", "e"), ("m", "n"), ("X", "Y"), ("3", "5"), ("Z", "7"), ("S", "8"), ("C", "D"), ("W", "V")]
VOISINS = {"0": "68", "1": "74", "2": "73", "3": "85", "4": "19", "5": "36", "6": "85", "7": "12", "8": "36", "9": "84"}
VOISINES = {"B": "RE", "C": "G", "E": "FB", "F": "EP", "G": "C", "H": "NK", "K": "XR", "M": "NW", "N": "MH", "P": "RF", "R": "PB",
            "T": "Y", "U": "VJ", "V": "UY", "W": "MV", "X": "KY", "Y": "VT", "D": "B", "L": "E", "S": "Z", "Z": "S", "A": "R", "J": "U"}
MIROIR = "BCDEFGJKLNPQRSZ234567"    # encore lisibles une fois retournés
# rangées, colonnes et largeur relative des cases, selon le nombre de caractères
GRILLES = {"EASY": {1: (5, 10, 1.0)}, "MEDIUM": {1: (7, 14, 1.0), 2: (7, 11, 1.25)},
           "HARD": {2: (8, 12, 1.3), 3: (8, 10, 1.6)}, "IMPOSSIBLE": {3: (9, 11, 1.65), 4: (9, 9, 2.05)}}
SECONDES = {"EASY": 7.0, "MEDIUM": 9.0, "HARD": 10.0, "IMPOSSIBLE": 12.0}


def est(name) -> bool:
    return isinstance(name, str) and name.startswith("t:")


def texte(name: str) -> str:
    return name.split(":")[1]


def nom(txt: str, col: int) -> str:
    return f"t:{txt}:{col}"


def couleur(name: str) -> tuple:
    return COULEURS[int(name.split(":")[2])]


def base(name: str) -> str:
    """Identité sans la couleur : « 6 parmi des 9 » reste la même grille en rouge ou en bleu."""
    return "#" + texte(name) if est(name) else name


def dessiner(ctx, name: str, cx: float, cy: float, w: float, h: float, miroir: bool = False, alpha: float = 1.0):
    """Texte gras coloré avec contour, calé dans une case w x h."""
    import cairo
    txt, (r, g, b) = texte(name), couleur(name)
    ctx.save(); ctx.translate(cx, cy)
    if miroir:
        ctx.scale(-1, 1)
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(100)
    ref, e = ctx.text_extents("H"), ctx.text_extents(txt)
    k = min(h * 0.86 / ref.height, w * 0.92 / max(e.width, ref.width))
    ctx.scale(k, k)
    bas = ref.height / 2                      # ligne de base commune : un « g » ne remonte pas
    if any(c in "gpqy" for c in txt):
        bas -= 12
    ctx.move_to(-e.width / 2 - e.x_bearing, bas); ctx.text_path(txt)
    ctx.set_line_join(1); ctx.set_line_width(9); ctx.set_source_rgba(r * 0.45, g * 0.45, b * 0.45, alpha); ctx.stroke_preserve()
    lg = cairo.LinearGradient(0, -ref.height / 2, 0, ref.height / 2)
    lg.add_color_stop_rgba(0, *[min(1, c * 1.0 + 0.16) for c in (r, g, b)], alpha); lg.add_color_stop_rgba(1, r, g, b, alpha)
    ctx.set_source(lg); ctx.fill(); ctx.restore()


@functools.lru_cache(maxsize=4000)
def image(name: str):
    """Image 256x256 du glyphe (pour les comparaisons et les mutations d'image)."""
    import cairo
    import numpy as np
    from PIL import Image
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 256, 256)
    dessiner(cairo.Context(s), name, 128, 128, 240, 240)
    s.flush()
    a = np.ndarray((256, 256, 4), np.uint8, buffer=s.get_data()).astype(np.float32)
    al = np.maximum(a[..., 3:4], 1) / 255
    out = np.concatenate([np.clip(a[..., 2::-1] / al, 0, 255), a[..., 3:4]], -1).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def _code(rng: random.Random, k: int) -> tuple[str, str]:
    """Deux codes de k caractères presque pareils : deux signes échangés, ou un signe remplacé par son voisin."""
    lettres = rng.random() < 0.45
    a = [rng.choice("BCDEFGHKLMNPRSTUVWXYZ" if lettres else "123456789") for _ in range(k)]
    b = a[:]
    if rng.random() < 0.5:
        i = rng.randrange(k - 1)
        b[i], b[i + 1] = b[i + 1], b[i]
    else:
        i = rng.randrange(k)
        b[i] = rng.choice((VOISINES if lettres else VOISINS).get(a[i], "R" if lettres else "8"))
    return "".join(a), "".join(b)


def niveau(diff: str, rng: random.Random, recent: list) -> dict:
    """Un tirage de grille : normal, intrus, mutation et taille."""
    k = rng.choice({"EASY": [1], "MEDIUM": [1, 1, 2], "HARD": [2, 3, 3], "IMPOSSIBLE": [3, 4, 4]}[diff])
    col, mut = rng.randrange(len(COULEURS)), None
    if k > 1:
        a, b = _code(rng, k)
    elif diff == "EASY":
        alpha = rng.choice([MAJ, CHIF, MAJ + CHIF])
        a, b = rng.sample(alpha, 2)
    elif rng.random() < 0.3:
        a = b = rng.choice(MIROIR); mut = ("mirror",)
    else:
        a, b = rng.choice(SOSIES)
        if rng.random() < 0.5:
            a, b = b, a
    rows, cols, ar = GRILLES[diff][k]
    ok = (a != b or mut) and not any(base(e)[1:] == a for e in recent[-14:])
    return dict(normal=nom(a, col), odd=nom(b, col), mut=mut, rows=rows, cols=cols, ar=ar, ok=ok,
                cherche=b if k > 1 and rng.random() < 0.6 else "")


# ------------------------------------------------------------------ mini-jeux propres à cette édition
def calcul(k: int, rng: random.Random) -> dict:
    if k == 0:
        a, b = rng.randint(6, 19), rng.randint(5, 18); q, r = f"{a} + {b}", a + b
    elif k == 1:
        a, b = rng.randint(4, 9), rng.randint(4, 9); q, r = f"{a} × {b}", a * b
    else:
        a, b, c = rng.randint(3, 9), rng.randint(3, 9), rng.randint(2, 9); q, r = f"{a} × {b} + {c}", a * b + c
    return dict(q=q + " = ?", rep=r, opts=_choix(r, rng), search=9, titre=("SOLVE ", "THIS!"), etiquette="MATH")


def suite(k: int, rng: random.Random) -> dict:
    t, s = rng.randrange(4), rng.randint(2, 7)
    if t == 0:
        d = rng.randint(3, 9); v = [s + d * i for i in range(5)]
    elif t == 1:
        v = [s * 2 ** i for i in range(5)]
    elif t == 2:
        v = [s]
        for i in range(1, 5):
            v.append(v[-1] + i)
    else:
        v = [(s + i) ** 2 for i in range(5)]
    return dict(q=", ".join(map(str, v[:4])) + ", ?", rep=v[4], opts=_choix(v[4], rng), search=11,
                titre=("WHAT COMES ", "NEXT?"), etiquette="SEQUENCE")


def _choix(r: int, rng: random.Random) -> list[int]:
    faux = [x for x in {r + d for d in (-10, -3, -2, -1, 1, 2, 3, 10)} if x > 0]
    opts = [r] + rng.sample(sorted(faux), 2)
    rng.shuffle(opts)
    return opts


def manquant(k: int, rng: random.Random) -> dict:
    """1 à 20 (ou A à Z) mélangés sur le panneau, sauf un."""
    lettres = k % 2 == 1
    tous = [chr(65 + i) for i in range(26)] if lettres else [str(i) for i in range(1, 25)]
    m = rng.choice(tous[2:-2])
    reste = [x for x in tous if x != m]
    rng.shuffle(reste)
    cases = rng.sample(range(32), len(reste))
    items = [(nom(x, rng.randrange(len(COULEURS))), (c % 8 + 0.5) / 8 + rng.uniform(-0.02, 0.02),
              (c // 8 + 0.5) / 4 + rng.uniform(-0.04, 0.04)) for x, c in zip(reste, cases)]
    return dict(items=items, manque=nom(m, 0), search=15, bornes=(tous[0], tous[-1]), mot="LETTER" if lettres else "NUMBER")


_MIN = [("NUMBER", "6", "9"), ("LETTER", "B", "8"), ("7", "7", "1"), ("M", "M", "W"), ("5", "5", "S"), ("E", "E", "F"), ("3", "3", "8"),
        ("Q", "Q", "O"), ("9", "9", "6"), ("R", "R", "P"), ("Z", "Z", "2"), ("4", "4", "A")]
THEME = {
    "name": "Numbers & Letters", "icon": "🔢", "color": (0.12, 0.35, 0.9), "glyphes": True,
    "pool": [], "pairs": {"EASY": [], "MEDIUM": [], "HARD": []}, "zoom": [],
    "prizes": ["gem_stone", "crown", "trophy", "key", "star", "light_bulb"],
    "count": [(nom(a, 1), nom(b, 1)) for a, b in SOSIES[:12]],
    "thumb": (_MIN[0][0], nom("6", 0), nom("9", 0)),
    "thumbs": [(m, nom(a, i % 7), nom(b, i % 7)) for i, (m, a, b) in enumerate(
        _MIN + [(a, a, b) for a, b in SOSIES if a.isupper() and a not in {x[0] for x in _MIN}])],
    "intro": ["gem_stone", "crown", "trophy", "key"],
}
