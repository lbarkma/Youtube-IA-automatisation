"""Bande voix du Short « papi » (janvier). python 1_assembler.py sortie [voix.m4a dossier_prep]   (sans voix : brouillon muet aux durées estimées)"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/papi_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={3: .45, 5: .15, 7: .35, 8: .25, 9: .15, 10: .3, 11: .25, 12: .1, 13: .15, 14: .15, 15: .45, 16: .25}, garde=(5, 7, 11, 12, 15, 16), fin=.8, gains={9: 1.4, 16: 1.7})
