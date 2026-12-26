"""Calendrier des types de longues (27/12). Bryan : « tu fais des vidéos beaucoup trop similaires donc YouTube pense à des
doublons ». Jusqu'à la graine 14, toutes les longues étaient « Find the ODD One Out ». À partir de la graine 15, le type de
quiz change chaque jour et « trouve l'intrus » n'est plus qu'un type parmi les autres."""
from __future__ import annotations

import importlib

PREMIERE = 15
ROTATION = ["mots", "choix", "vraifaux", "calcul", "intrus"]
INTRUS = "intrus"


def nom_de(seed: int) -> str:
    return INTRUS if seed < PREMIERE else ROTATION[(seed - PREMIERE) % len(ROTATION)]


def module(seed: int):
    """Module du type de quiz de cette graine, ou None pour « trouve l'intrus » (intrus/longue.py)."""
    nom = nom_de(seed)
    return None if nom == INTRUS else importlib.import_module(f"intrus.formats.{nom}")
