"""Bande voix de la 1re minute (scènes 0 à 3). python 1_assembler.py sortie [voix.wav dossier_bande]   (bande de ../0_bande.py, effet robot compris)
→ sortie/voix.wav, captions.json et minutage.json ici."""
import os, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[2]))
from voix_main import assembler_script
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
assembler_script(ICI.parents[4] / 'data/longues/dernier_humain_v2.json', out, ICI, sys.argv[2:4] or None, scenes=[0, 1, 2, 3], complete=True)
