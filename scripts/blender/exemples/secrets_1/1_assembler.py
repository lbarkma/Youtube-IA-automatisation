"""Bande voix du Short « secrets » : morceaux de secret.m4a (voix déjà payées le 15/12) + phrases neuves du narrateur.

  python 1_assembler.py secret.m4a short_anim.spec.json sortie [voix_neuves.m4a prep_neuves]
"""
import json, re, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler
NEUF = [re.sub(r'\[[^\]]*\]\s*', '', l['text']) for l in json.loads((ICI.parents[3] / 'data/shorts-blender/secrets_1.json').read_text())['scenes'][0]['lines']]
# (qui, début, fin) dans l'ancienne bande, ou ('narr', n° de phrase neuve). Bornes lues sur le spectrogramme.
PLAN = [('narr', .04, 2.78), ('narr', 0), ('hero', 5.37, 8.10), ('prof', 8.10, 10.36), ('narr', 10.36, 12.04), ('hero', 12.04, 14.38), ('theo', 14.38, 15.80), ('narr', 1), ('narr', 15.80, 19.30), ('hero', 19.30, 22.40), ('sofia', 22.40, 28.13), ('narr', 2), ('narr', 3), ('narr', 4)]
assembler(PLAN, NEUF, *sys.argv[1:4], ICI, sys.argv[4:6] or None)
