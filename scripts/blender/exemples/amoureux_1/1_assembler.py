"""Bande voix du Short « amoureux » (janvier). python 1_assembler.py sortie [voix.m4a dossier_prep]   (sans voix : brouillon muet aux durées estimées)"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/amoureux_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={7: .4, 8: .5, 10: .3, 11: .5}, garde=(8, 11, 14))
