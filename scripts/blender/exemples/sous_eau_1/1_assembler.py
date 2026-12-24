"""Bande voix du Short « sous l'eau » : morceaux de sous-l-eau-1.m4a (voix déjà payées le 16/12, jamais sorti) + l'accroche neuve.

  python 1_assembler.py sous-l-eau-1.m4a short_anim.spec.json sortie [voix_neuves.m4a prep_neuves]   (phrase 0 de accroches_27_28.json)
"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler
NEUF = ["Et si tu pouvais respirer SOUS L'EAU ?"]
# (qui, début, fin) dans l'ancienne bande, ou ('narr', n° de phrase neuve). Bornes lues sur le spectrogramme (traits noirs = coupes propres).
PLAN = [('nageur', .04, 2.84), ('narr', 0), ('narr', 2.90, 5.58), ('hero', 5.66, 8.26), ('lea', 8.32, 11.28), ('narr', 11.34, 14.10), ('nageur', 14.14, 16.60), ('narr', 16.66, 19.33), ('prof', 19.39, 22.01), ('hero', 22.07, 25.08), ('lea', 25.14, 29.02), ('narr', 29.08, 34.30)]
assembler(PLAN, NEUF, *sys.argv[1:4], ICI, sys.argv[4:6] or None)
