"""Bande voix du Short « vitesse » : morceaux de vitesse.m4a (voix déjà payées le 14/12, jamais sorti) + l'accroche neuve.

  python 1_assembler.py vitesse.m4a short_anim.spec.json sortie [voix_neuves.m4a prep_neuves]   (phrase 1 de accroches_27_28.json)
"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler
NEUF = ['Et si tu choisissais ta VITESSE chaque matin ?']
# (qui, début, fin) dans l'ancienne bande, ou ('narr', n° de phrase neuve). Bornes lues sur le spectrogramme (traits noirs = coupes propres).
PLAN = [('theo', .04, 2.09), ('narr', 0), ('narr', 4.02, 5.26), ('boulangere', 5.33, 8.66), ('narr', 8.72, 10.83), ('prof', 10.89, 12.99), ('hero', 13.04, 14.93), ('sofia', 14.99, 17.96), ('narr', 18.03, 20.42), ('theo', 20.47, 22.38), ('sofia', 22.46, 25.50), ('narr', 25.56, 28.18), ('hero', 28.25, 30.64), ('narr', 30.71, 35.32)]
assembler(PLAN, NEUF, *sys.argv[1:4], ICI, sys.argv[4:6] or None, decale=1)
