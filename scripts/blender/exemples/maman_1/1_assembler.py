"""Bande voix du Short « Combien de RÊVES ta MÈRE a abandonnés pour toi ? » (janvier). python 1_assembler.py sortie [voix.m4a dossier_prep]   (sans voix : brouillon muet aux durées estimées)"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/maman_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={1: .1, 4: .15, 5: .1, 7: .3, 8: .15, 9: .3, 10: .3, 11: .3, 13: .2, 14: .15, 15: .45, 16: .25}, garde=(8, 10, 14, 15, 16), fin=.8)
