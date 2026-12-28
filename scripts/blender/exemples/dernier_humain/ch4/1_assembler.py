"""Bande voix du chapitre 4 (scènes 10 à 14 : appart, chambre, boulangerie, appart, gare la nuit). python 1_assembler.py sortie [voix.wav dossier_bande]   (bande de ../0_bande.py)
Sans voix : durées estimées (minutage.json), pour régler les plans avant de payer. Les plans sont calés sur les mots : ils suivront les vraies voix."""
import os, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[2]))
from voix_main import assembler_script
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
assembler_script(ICI.parents[4] / 'data/longues/dernier_humain_v2.json', out, ICI, sys.argv[2:4] or None, scenes=[10, 11, 12, 13, 14], complete=True, souffle=.16)
