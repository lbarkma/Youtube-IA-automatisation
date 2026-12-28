"""Bande voix du Short « Et si tu n'avais que CENT mots par jour ? » (10 janvier). python 1_assembler.py sortie [voix.m4a dossier_prep]"""
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/mots_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={0: .1, 1: .2, 2: .2, 3: .15, 4: .3, 5: .15, 6: .3, 7: .15, 8: .55, 9: .35, 10: .3, 11: .35, 12: .25, 13: .3, 14: .25}, garde=(2, 8, 10, 12, 13, 14, 15), fin=.8, gains=json.loads(sys.argv[4]) if len(sys.argv) > 4 else {})
