"""Contrôle anti-doublon des Shorts Odd Hunt : un Short trop proche d'un ancien n'est jamais publié.

Demande de Bryan (22/12) : « fasse attention aux possibles doublons ». Le contrôle compare le nouveau Short à
l'historique (intrus/historique.json) : graine, titre, accroche du titre, description, emojis, présentation, musique
et 1re image. `problems()` renvoie la liste des répétitions ; quotidien.py essaie alors une autre graine, et
refait le contrôle sur la vraie vidéo juste avant l'envoi.
"""

from __future__ import annotations

import base64
import re
import subprocess
from pathlib import Path

SIG_W, SIG_H = 12, 21
MIN_SIG_DIFF = 20.0   # écart moyen (0-255) entre deux 1res images réduites ; en dessous = même image au coup d'œil
IMAGE_LAST = 6        # 1re image comparée aux 6 derniers Shorts (3 jours) : l'emoji, lui, ne revient pas avant 50
MUSIC_LAST = 30       # même musique interdite sur 30 Shorts
OBJ_LAST = 30         # aucun emoji commun avec les 30 derniers Shorts
FIRST_LAST = 50       # même emoji sur la 1re grille interdit pendant 50 Shorts (~25 jours)
HOOK_LAST = 8         # même accroche de titre interdite sur 8 Shorts
GAME_LAST = 3         # même jeu interdit dans les 3 derniers Shorts (27/12, voir intrus/jeux.py)
DESC_LAST = 4         # même modèle de description interdit sur 4 Shorts
# 23/12 : la mise en page de la 1re image est fixe (la changer a fait tomber « ont continué » de 64 % à 40-45 %) ;
# la variété vient des emojis, des couleurs et des éléments ci-dessous.
LOOK_KEYS = ("plan", "sub", "end", "style", "hue")
MAX_SAME_LOOK = 2     # au plus 2 de ces 5 éléments en commun avec chacun des 5 derniers Shorts
MUSIC_KEYS = ("prog", "tempo", "base", "patt")


def signature(img) -> str:
    """Image PIL → petite empreinte couleur (texte) à garder dans l'historique."""
    return base64.b64encode(img.convert("RGB").resize((SIG_W, SIG_H)).tobytes()).decode()


def sig_diff(a: str, b: str) -> float:
    import numpy as np  # ici seulement : quotidien.py est importé sans numpy pour savoir si un Short est dû
    x, y = (np.frombuffer(base64.b64decode(s), np.uint8).astype(float) for s in (a, b))
    return float(np.abs(x - y).mean())


def video_signature(path: Path) -> str:
    """Empreinte de la 1re image du fichier vidéo final."""
    from PIL import Image
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-s", "270x480", "-"], capture_output=True, check=True).stdout
    return signature(Image.frombytes("RGB", (270, 480), raw))


def base_title(title: str) -> str:
    """Titre sans le « #N » final ni la casse, pour comparer avec l'historique."""
    return re.sub(r"\s*#\d+\s*$", "", title).strip().lower()


def title_hook(title: str) -> str:
    """Accroche du titre, sans le mot-clé « Find/Spot The Odd One Out »."""
    t = re.sub(r"(can you )?(find|spot) the odd one( out)?", "", base_title(title))
    return re.sub(r"[^a-z0-9% ]", "", t).strip()


def game_of(e: dict) -> str:
    return e.get("game") or "odd"  # avant le 27/12, tous les Shorts étaient « trouve l'intrus »


def problems(new: dict, past: list[dict]) -> list[str]:
    """new = {seed, title, game, objects, look, sig, desc_id} ; past = épisodes publiés, du plus ancien au plus récent."""
    out = []
    for e in past:
        if e.get("seed") == new["seed"]:
            out.append(f"même vidéo que #{e['ep']} (même graine)")
        if base_title(e.get("title", "")) == base_title(new["title"]):
            out.append(f"même titre que #{e['ep']}")
    for e in past[-GAME_LAST:]:
        if game_of(e) == game_of(new):
            out.append(f"même jeu que #{e['ep']} ({game_of(new)})")
    for e in past[-FIRST_LAST:]:
        if e.get("objects") and e["objects"][0] == new["objects"][0]:
            out.append(f"même 1er emoji que #{e['ep']} ({new['objects'][0]})")
    for e in past[-HOOK_LAST:]:
        if title_hook(e.get("title", "")) == title_hook(new["title"]):
            out.append(f"même accroche de titre que #{e['ep']}")
    for e in past[-OBJ_LAST:]:
        same = set(e.get("objects", [])) & set(new["objects"])
        if same:
            out.append(f"emojis déjà vus dans #{e['ep']} : {', '.join(sorted(same))}")
    for e in past[-DESC_LAST:]:
        if e.get("desc_id") is not None and e["desc_id"] == new["desc_id"]:
            out.append(f"même description que #{e['ep']}")
    for e in past[-5:]:
        if e.get("look") and game_of(e) == game_of(new):
            same = [k for k in LOOK_KEYS if e["look"].get(k) == new["look"].get(k)]
            if len(same) > MAX_SAME_LOOK:
                out.append(f"présentation trop proche de #{e['ep']} ({', '.join(same)})")
    for e in past[-MUSIC_LAST:]:
        if e.get("look") and all(e["look"].get(k) == new["look"].get(k) for k in MUSIC_KEYS):
            out.append(f"même musique que #{e['ep']}")
    for e in past[-IMAGE_LAST:]:
        if e.get("sig") and new.get("sig"):
            d = sig_diff(e["sig"], new["sig"])
            if d < MIN_SIG_DIFF:
                out.append(f"1re image trop proche de #{e['ep']} (écart {d:.0f} < {MIN_SIG_DIFF:.0f})")
    return out
