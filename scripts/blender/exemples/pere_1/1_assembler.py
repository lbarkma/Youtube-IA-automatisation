"""Bande voix du Short « Combien de FOIS ton PÈRE a pleuré en cachette ? » (janvier). python 1_assembler.py sortie [voix.m4a dossier_prep]   (sans voix : brouillon muet aux durées estimées)"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/pere_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={1: .1, 2: .15, 3: .15, 4: .15, 5: .1, 6: .1, 7: .3, 8: .2, 9: .15, 10: .3, 11: .35, 12: .25, 13: .25, 14: .15, 15: .3, 16: .25}, garde=(7, 10, 11, 15, 16), fin=.8, gains={10: 2, 15: 3.5})
