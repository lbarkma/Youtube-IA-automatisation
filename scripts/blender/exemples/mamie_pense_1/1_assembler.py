"""Bande voix du Short « Et si tu entendais ta MAMIE penser ? ». python 1_assembler.py sortie [voix.m4a dossier_prep]
Les répliques « pensee » reçoivent un léger écho : on entend tout de suite que ce n'est pas dit tout haut."""
import json, subprocess, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script, echo_pensees
assembler_script(ICI.parents[3] / 'data/shorts-blender/mamie_pense_1.json', sys.argv[1], ICI, sys.argv[2:4] or None,
                 attente={0: .08, 1: .0, 2: .10, 3: .55, 4: .0, 5: .05, 6: .12, 7: .35, 8: .05, 9: .05, 10: .15, 11: .35, 12: .35, 13: .75, 14: .30, 15: .15, 16: .20, 17: .40, 18: .05, 19: .10, 20: .30, 21: .55, 22: .25, 23: .30, 24: .60, 25: .45},
                 garde=(13, 14, 17, 19, 22, 23, 24, 25), fin=.8)
echo_pensees(sys.argv[1] + '/voix.wav', ICI / 'minutage.json')
