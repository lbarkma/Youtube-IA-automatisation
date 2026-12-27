# Usage : python eclair.py papi_1 montage.mp4   → signale une image qui saute juste avant une coupe (éclair d'une image).
# Presque toujours un réglage du plan suivant arrivé une image trop tôt ; regarder l'image. -v : affiche toutes les coupes.
import subprocess, sys
from pathlib import Path
import numpy as np
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI / 'exemples' / sys.argv[1]), str(ICI)]
import temps as t
W, H = 108, 192
r = np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[2],'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(-1,H,W,3).astype(np.int16)
r = r[:, :H // 12 * 12].reshape(-1, H // 12, 12, W // 12, 12, 3).mean((2, 4))   # par carreaux : un éclair n'occupe souvent qu'un coin de l'image
d = np.sort(np.abs(np.diff(r, axis=0)).mean(3).reshape(len(r) - 1, -1), axis=1)[:, -12:].mean(1)   # d[i] : ce qui bouge le plus entre les images i+1 et i+2
C = sorted({t.F(x) for x in t.DEB.values()} - {1}); nom = {t.F(v): k for k, v in t.DEB.items()}
for c in C:   # fin du plan d'avant (c-2 → c-1) comparée au mouvement normal de ce plan
    k = c - 3; avant = d[max(0, k - 6):k]
    if len(avant) and (d[k] > max(12, 2.2 * np.median(avant)) or '-v' in sys.argv): print('ÉCLAIR avant', nom[c], ': image', c - 1, 'saute de', round(float(d[k]), 1), 'au lieu de', round(float(np.median(avant)), 1))
print(len(r), 'images')
