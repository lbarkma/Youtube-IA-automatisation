"""Bande voix de la 1re minute (scènes 0 à 2). python 1_assembler.py sortie voix.m4a dossier_prep   → sortie/voix.wav, captions.json et minutage.json ici.
Les répliques des robots passent d'abord par voix_robot (effet léger, 0 crédit)."""
import os, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[2]))
from voix_main import assembler_script
from voix_robot import traiter
out, voix, prep = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
traiter(voix, prep, out + '/robots.wav', dict(maman=.9, puce=.9, turbine=1.0, klaxon=1.1, inspecteur=1.4))
assembler_script(ICI.parents[4] / 'data/longues/dernier_humain_min1.json', out, ICI, [out + '/robots.wav', prep])
