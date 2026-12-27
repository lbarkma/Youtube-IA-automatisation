"""Bande voix du Short « petite sœur » (30/12). python 1_assembler.py sortie [voix.m4a dossier_prep]   (sans voix : brouillon muet aux durées estimées)"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/soeur_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={3: .15, 4: .2, 6: .1, 7: .45, 8: .1, 9: .25, 10: .45, 13: .15, 14: .7, 15: .25, 16: .75}, garde=(7, 8, 13, 14, 15), fin=.8, gains={8: 1.5, 14: 3, 15: 4.5})
