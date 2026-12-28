"""Bande voix du Short « Et si on t'offrait UN MILLION pour ne plus JAMAIS parler à ton meilleur ami ? » (11 janvier). python 1_assembler.py sortie [voix.m4a dossier_prep]"""
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/million_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={0: .15, 1: .25, 2: .75, 3: .15, 4: .65, 5: .55, 6: .5, 7: .3, 8: .5, 9: .3, 10: .2, 11: .8, 12: .3, 13: .3, 14: .25}, garde=(5, 8, 11, 12, 13, 14, 15), fin=.8, gains=json.loads(sys.argv[4]) if len(sys.argv) > 4 else {})
