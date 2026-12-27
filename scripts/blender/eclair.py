# Usage : python eclair.py papi_1 montage.mp4   → signale une image qui saute juste avant ou juste après une coupe (éclair d'une image).
# « avant » est presque toujours un défaut (un réglage du plan suivant arrivé trop tôt) ; « après » est souvent un geste rapide : regarder l'image.
import subprocess, sys
from pathlib import Path
import numpy as np
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI / 'exemples' / sys.argv[1]), str(ICI)]
import temps as t
W,H=108,192
r=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[2],'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(-1,H,W,3).astype(np.int16)
d=np.abs(np.diff(r,axis=0)).mean((1,2,3)) # d[i]: images i+1 -> i+2
C=sorted({t.F(x) for x in t.DEB.values()}); n=len(r)
med=np.median(d)
for c in C:
    for a,q in ((c-2,'avant'),(c,'apres')):   # d index of transition (c-2+1 -> c), etc.
        k=a-1 if q=='avant' else c-1
        if 0<=k<len(d) and d[k]>max(6,3*med): print(q,'coupe',c,[k for k in t.DEB if t.F(t.DEB[k])==c],round(float(d[k]),1))
print('mediane',round(float(med),2),n,'images')
