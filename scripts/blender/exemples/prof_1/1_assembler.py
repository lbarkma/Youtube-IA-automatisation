"""Bande voix du Short « Combien de RÊVES ta MÈRE a abandonnés pour toi ? » (janvier). python 1_assembler.py sortie [voix.m4a dossier_prep]   (sans voix : brouillon muet aux durées estimées)"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/prof_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={1: .1, 2: .15, 3: .05, 4: .2, 5: .3, 6: .15, 7: .1, 8: .35, 9: .2, 10: .1, 11: .35, 12: .35, 13: .3, 14: .15, 15: .35, 16: .25}, garde=(8, 12, 15, 16), fin=.8, gains={8: 2, 15: 3})
