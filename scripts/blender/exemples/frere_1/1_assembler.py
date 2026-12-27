"""Bande voix du Short « Combien de RÊVES ta MÈRE a abandonnés pour toi ? » (janvier). python 1_assembler.py sortie [voix.m4a dossier_prep]   (sans voix : brouillon muet aux durées estimées)"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/frere_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={1: .1, 3: .1, 4: .15, 7: .1, 8: .25, 9: .3, 10: .15, 11: .35, 12: .15, 13: .25, 14: .3, 15: .3, 17: .3, 18: .25}, garde=(8, 11, 13, 14, 17, 18), fin=.8, gains={10: 1, 11: 2.5, 14: 4.5, 17: 4.5})
