"""Calendrier des types de longues (27/12). Bryan : « tu fais des vidéos beaucoup trop similaires donc YouTube pense à des
doublons ». Jusqu'à la graine 14, toutes les longues étaient « Find the ODD One Out ». À partir de la graine 15, le type de
quiz change chaque jour et « trouve l'intrus » n'est plus qu'un type parmi les autres."""
from __future__ import annotations

import importlib

PREMIERE = 15
# 27/12 (point de 20h) : « trouve l'intrus » une longue sur quatre au lieu d'une sur cinq. Chez Alien Quiz (2 940 abonnés, la
# chaîne la plus proche de nous), chaque intrus du mois fait 6,6 k à 1,4 M vues, presque tout le reste 0,7 à 6 k. Les quatre
# autres types se partagent les trois jours restants : chacun revient au bout de 5 ou 6 longues.
AUTRES = ["mots", "choix", "vraifaux", "calcul"]
ROTATION = [x for i in range(4) for x in [AUTRES[(3 * i + k) % 4] for k in range(3)] + ["intrus"]]
INTRUS = "intrus"


def nom_de(seed: int) -> str:
    return INTRUS if seed < PREMIERE else ROTATION[(seed - PREMIERE) % len(ROTATION)]


def rang_intrus(seed: int) -> int:
    """Combien de « trouve l'intrus » avant cette graine depuis le début de la rotation."""
    return sum(nom_de(s) == INTRUS for s in range(PREMIERE, seed))


def module(seed: int):
    """Module du type de quiz de cette graine, ou None pour « trouve l'intrus » (intrus/longue.py)."""
    nom = nom_de(seed)
    return None if nom == INTRUS else importlib.import_module(f"intrus.formats.{nom}")
