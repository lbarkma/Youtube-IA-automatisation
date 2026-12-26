"""Une seule bande voix pour toute la longue, dans l'ordre du script v2 (une réplique du script = une réplique de la bande).

    python 0_bande.py <dossier_release> <sortie>      → sortie/voix.wav, minutage.json, captions.json

dossier_release : dernier_humain_min1.* et dernier_humain_voix.* (voix.m4a, minutage.json, plan.spec.json) pris dans la release rendus-3d.
Réplique avec "src" = déjà payée dans min1 ; les autres = dernier_humain_voix, dans l'ordre. L'effet robot est posé ici, réplique par réplique :
l'inspecteur le perd dès qu'il enlève sa tête (RETIRE), Léa n'en a presque pas (elle est humaine). Les nombres dits en lettres reprennent
l'écriture du script : les plans se calent sur ses mots."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from voix_main import SR, lire
from voix_robot import robot
DOSES = dict(maman=.9, puce=.9, turbine=1.0, klaxon=1.1, inspecteur=1.4, boulon=1.0, ampoule=1.0, cric=1.1, lea=.35); RETIRE = 182
rel, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
L = [l for s in json.load(open(ICI.parents[3] / 'data/longues/dernier_humain_v2.json'))['scenes'] for l in s['lines']]
B = {}
for nom in ('min1', 'voix'):
    f = str(rel / f'dernier_humain_{nom}'); p = out / nom
    subprocess.run([sys.executable, str(ICI.parents[1] / 'prep_short.py'), f + '.minutage.json', f + '.plan.spec.json', str(p)], check=True)
    B[nom] = (lire(f + '.voix.m4a'), json.load(open(p / 'minutage.json'))['lines'], json.load(open(p / 'captions.json')))
assert len(B['voix'][1]) == sum('src' not in l for l in L), 'la bande neuve ne correspond pas au script'
son, lignes, caps, t, n, ic = [], [], [], .3, 0, 0
for i, l in enumerate(L):
    v, M, C = B['min1' if 'src' in l else 'voix']; m = M[l['src']] if 'src' in l else M[n]; n += 'src' not in l
    assert m['who'] == l['who'], (i, m['text'], l['text'])
    a, b = max(0, m['start'] - .04), m['end'] + .08; x = v[int(a * SR):int(b * SR)].copy(); d = 0 if l['who'] == 'inspecteur' and i >= RETIRE else DOSES.get(l['who'], 0)
    if d: x = robot(x, d)
    f = int(.01 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    # mots de la réplique : pris dans l'ordre (le CI date mal les mots très courts), puis ramenés entre le début et la fin entendus
    mots = lambda c: [w for w in c['w'].split() if re.search(r'\w', w)]
    if 'src' in l: cs = [dict(c) for c in C if m['start'] - .05 <= c['s'] < m['end'] - .02]
    else:            # un signe seul (« ! ») va avec son mot, comme dans les sous-titres
        vrais = re.sub(r'« (?=\S)', '«\u00a0', re.sub(r' (?=[^\w\s«]+(\s|$))', '\u00a0', l['text'])).split(' '); cs, k = [], 0
        while k < len(vrais):
            c = dict(C[ic]); ic += 1; q = len(mots(c))
            if not q: continue
            assert k + q <= len(vrais), (i, c, vrais); c['w'] = ' '.join(vrais[k:k + q]); k += q; cs.append(c)
        x0, x1 = cs[0]['s'], max(c['e'] for c in cs); g = lambda z: m['start'] + (z - x0) / max(.05, x1 - x0) * (m['end'] - m['start']); cs = [dict(c, s=g(c['s']), e=g(c['e'])) for c in cs]
    dt = t - a; cs = [dict(c, s=round(c['s'] + dt, 3), e=round(c['e'] + dt, 3)) for c in cs]; caps += cs
    ws = []
    for c in cs:
        tk = c['w'].split(' '); tot = sum(map(len, tk)); z = c['s']
        for w in tk: h = (c['e'] - c['s']) * len(w) / tot; ws.append({'word': w, 'start': round(z, 3), 'end': round(z + h, 3)}); z += h
    lignes.append({'who': l['who'], 'text': ' '.join(w['word'] for w in ws), 'start': round(m['start'] + dt, 3), 'end': round(m['end'] + dt, 3), 'words': ws})
    son += [np.zeros(int(t * SR) - sum(map(len, son))), x]; t += len(x) / SR + .5
x = np.concatenate(son + [np.zeros(SR // 2)]).astype(np.float32)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', str(out / 'voix.wav')], input=x.tobytes(), check=True)
json.dump({'duration': len(x) / SR, 'lines': lignes}, open(out / 'minutage.json', 'w'), ensure_ascii=False, indent=1); json.dump(caps, open(out / 'captions.json', 'w'), ensure_ascii=False)
print(len(lignes), 'répliques,', round(len(x) / SR, 1), 's')
