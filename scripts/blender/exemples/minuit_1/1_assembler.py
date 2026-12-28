"""Bande voix du Short « Et si tout le monde t'OUBLIAIT à minuit… sauf UNE personne ? » (13 janvier). python 1_assembler.py sortie [voix.m4a dossier_prep]"""
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/minuit_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={0: .10, 1: .20, 2: .80, 3: .25, 4: .30, 5: .40, 6: .20, 7: .40, 8: .35, 9: .45, 10: .45, 11: .45, 12: .25, 13: .55, 14: .30}, garde=(4, 6, 8, 9, 10, 12, 13, 14), fin=.8, gains=json.loads(sys.argv[4]) if len(sys.argv) > 4 else {})
