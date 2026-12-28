"""Bande voix du TikTok « papi, version longue ». python 1_assembler.py sortie [voix.m4a dossier_prep]   (sans voix : brouillon muet aux durées estimées)"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/papi_tiktok.json', sys.argv[1], ICI, sys.argv[2:4] or None,
                 attente={0: .1, 1: .35, 2: .1, 3: .35, 4: .35, 5: .5, 6: .2, 7: .1, 8: .9, 9: .3, 10: 1.3, 11: .5, 12: .7, 13: .35, 14: .5, 15: .25, 16: .5, 17: .9, 18: .4, 19: .8, 20: .3, 21: .5, 22: 1.1},
                 garde=(3, 6, 7, 8, 9, 11, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22, 23), fin=1.0, gains={9: 5, 10: 2.5, 16: 3, 18: 3.5})
