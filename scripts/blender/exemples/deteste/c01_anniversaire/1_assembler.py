"""Bande voix du chapitre 1 (scène 0 du script). python 1_assembler.py sortie [voix.m4a dossier_prep]   (sans voix : brouillon muet aux durées estimées)"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[2]))
from voix_main import assembler_script
assembler_script(ICI.parents[4] / 'data/longues/deteste_v1.json', sys.argv[1], ICI, sys.argv[2:4] or None, scenes=[0])
