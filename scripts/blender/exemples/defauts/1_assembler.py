"""Bande voix d'un chapitre : python 1_assembler.py ch1 sortie [voix.wav dossier_bande]   (bande de 0_bande.py)
Sans voix : durées estimées, pour régler les plans avant la bande. Les plans sont calés sur les mots : ils suivront les vraies voix."""
import json, os, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
CHAPITRES = {'ch1': range(0, 2), 'ch2': range(2, 5), 'ch3': range(5, 9), 'ch4': range(9, 13), 'ch5': range(13, 17), 'ch6': range(17, 21), 'ch7': range(21, 25), 'ch8': range(25, 28), 'ch9': range(28, 32)}
if __name__ == '__main__':
    ch, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); (ICI / ch).mkdir(exist_ok=True); script = ICI.parents[3] / 'data/longues/defauts_v1.json'
    assembler_script(script, out, ICI / ch, sys.argv[3:5] or None, scenes=list(CHAPITRES[ch]), complete=True, souffle=.02 if ch == 'ch1' else .16)   # la 1re minute s'enchaîne plus vite (TOI : 200 à 230 mots par minute)
    f = ICI / ch / 'minutage.json'; d = json.load(open(f)); d['premiere'] = sum(len(s['lines']) for s in json.load(open(script))['scenes'][:CHAPITRES[ch][0]]); json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
