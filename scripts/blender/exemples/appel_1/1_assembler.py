"""Bande voix du Short « appel » (31/12). python 1_assembler.py sortie [voix.m4a dossier_prep]   (sans voix : brouillon muet aux durées estimées)"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/appel_1.json', sys.argv[1], ICI, sys.argv[2:4] or None,
                 attente={5: .15, 7: 1.0, 9: .1, 10: .7, 11: .35, 12: .9, 13: .25, 14: .8, 15: .2, 17: .6}, garde=(4, 10, 11, 12, 13, 14, 17))   # ça sonne, il comprend, l'assiette vide : on laisse le temps de regarder
