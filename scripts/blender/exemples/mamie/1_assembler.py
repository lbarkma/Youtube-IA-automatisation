"""Bande voix d'un chapitre : python 1_assembler.py ch1 sortie [voix.wav dossier_bande]   (bande de 0_bande.py)
Sans voix : durées estimées, pour régler les plans avant la bande. Les plans sont calés sur les mots : ils suivront les vraies voix."""
import json, os, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import assembler_script
CHAPITRES = {'ch1': (range(0, 3), 0), **{c: (r, 16) for c, r in {'ch2': range(0, 5), 'ch3': range(5, 9), 'ch4': range(9, 14), 'ch5': range(14, 18), 'ch6': range(18, 23), 'ch7': range(23, 28), 'ch8': range(28, 32), 'ch9': range(32, 36)}.items()}}   # scènes dans le script du chapitre, puis nombre de répliques avant ce script
if __name__ == '__main__':
    ch, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); (ICI / ch).mkdir(exist_ok=True); D = ICI.parents[3] / 'data/longues'; script = D / ('mamie_min1.json' if ch == 'ch1' else 'mamie_suite_voix.json'); R, avant = CHAPITRES[ch]   # les voix de la suite commencent à la réplique 16 (le docteur des yeux)
    assembler_script(script, out, ICI / ch, sys.argv[3:5] or None, scenes=list(R), complete=True, souffle=.02 if ch == 'ch1' else .16)   # la 1re minute s'enchaîne plus vite (TOI : 200 à 230 mots par minute)
    f = ICI / ch / 'minutage.json'; d = json.load(open(f)); d['premiere'] = avant + sum(len(s['lines']) for s in json.load(open(script))['scenes'][:R[0]]); json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
