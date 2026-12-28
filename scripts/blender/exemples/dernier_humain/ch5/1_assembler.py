"""Bande voix du chapitre 5 (scènes 15 à 19 : portique, souvenirs, portique, fête). python 1_assembler.py sortie [voix.wav dossier_bande]   (bande de ../0_bande.py)
Sans voix : durées estimées (minutage.json), pour régler les plans avant de payer. Les plans sont calés sur les mots : ils suivront les vraies voix."""
import os, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[2]))
from voix_main import assembler_script
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
assembler_script(ICI.parents[4] / 'data/longues/dernier_humain_v2.json', out, ICI, sys.argv[2:4] or None, scenes=[15, 16, 17, 18, 19], complete=True, souffle=.16)
