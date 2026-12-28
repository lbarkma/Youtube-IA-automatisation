"""Bande voix du Short « Et si tu gagnais 1 000 € pour chaque LARME que tu fais couler ? » (12 janvier). python 1_assembler.py sortie [voix.m4a dossier_prep]"""
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/larmes_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={0: .10, 1: .12, 2: .15, 3: .25, 4: .30, 5: .20, 6: .45, 7: .30, 8: .45, 9: .35, 10: .45, 11: .35, 12: .55, 13: .75, 14: .55, 15: .30}, garde=(4, 7, 9, 10, 12, 13, 14, 15), fin=.8, gains=json.loads(sys.argv[4]) if len(sys.argv) > 4 else {})
