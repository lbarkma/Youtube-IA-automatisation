"""Bande voix du Short « Et si dire « JE T'AIME » te coûtait UN AN de vie ? » (14 janvier). python 1_assembler.py sortie [voix.m4a dossier_prep]"""
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
assembler_script(ICI.parents[3] / 'data/shorts-blender/jetaime_1.json', sys.argv[1], ICI, sys.argv[2:4] or None, attente={0: .10, 1: .12, 2: .22, 3: .10, 4: .30, 5: .20, 6: .18, 7: .35, 8: .95, 9: .30, 10: .55, 11: .22, 12: .22, 13: .40, 14: .70, 15: .35}, garde=(3, 5, 7, 9, 10, 13, 14, 15), fin=.8, gains=json.loads(sys.argv[4]) if len(sys.argv) > 4 else {})
