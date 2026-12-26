"""Bande voix du Short « âge mental » (30/12). python 1_assembler.py sortie [voix.m4a dossier_prep]   (sans voix : brouillon muet aux durées estimées)"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/age_mental_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={8: .1, 13: .5, 14: .7, 17: .5}, garde=(10, 13, 14, 17))   # la chute de Mamie et la dernière phrase respirent
