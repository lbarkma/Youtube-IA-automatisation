"""Bande voix du Short « ressent » : morceaux de crush-ressent-tout.m4a (voix déjà payées le 15/12, jamais sorti) + l'accroche neuve.

  python 1_assembler.py crush-ressent-tout.m4a short_anim.spec.json sortie [voix_neuves.m4a prep_neuves]   (la phrase neuve est la 6e de secrets_1.json)
"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler
NEUF = ['Et si ta CRUSH ressentait TOUT ce que tu ressens ?']
# (qui, début, fin) dans l'ancienne bande, ou ('narr', n° de phrase neuve). Bornes lues sur le spectrogramme (traits noirs = coupes propres).
PLAN = [('lea', .04, 1.72), ('narr', 0), ('prof', 4.45, 5.68), ('lea', 5.68, 8.21), ('narr', 8.21, 10.41), ('lea', 10.41, 12.66), ('karim', 12.66, 15.12), ('lea', 15.12, 17.16), ('lea', 17.16, 19.52), ('hero', 19.52, 22.06), ('lea', 22.06, 25.40), ('narr', 25.40, 30.25)]
assembler(PLAN, NEUF, *sys.argv[1:4], ICI, sys.argv[4:6] or None, decale=5)
