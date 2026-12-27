"""Bande voix du Short « promenades » (chien Biscuit, janvier). python 1_assembler.py sortie [voix.m4a dossier_prep]   (sans voix : brouillon muet aux durées estimées)"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/chien_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={2: .5, 6: .4, 8: .2, 9: .5, 10: .8, 13: .5}, garde=(6, 9, 10, 13))
