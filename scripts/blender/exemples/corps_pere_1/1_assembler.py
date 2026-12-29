"""Bande voix du Short « Et si tu te réveillais dans le corps de ton PÈRE ? ». python 1_assembler.py sortie [voix.m4a dossier_prep]"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/corps_pere_1.json', sys.argv[1], ICI, sys.argv[2:4] or None,
                 attente={0: .10, 1: .05, 2: .10, 3: .20, 4: .0, 5: .05, 6: .05, 7: .15, 8: .30, 9: .35, 10: .20, 11: .15, 12: .05, 13: .15, 14: .55, 15: .20, 16: .55, 17: .35, 18: .30, 19: .60},
                 garde=(11, 13, 14, 15, 16, 17, 18, 19), fin=.8)
