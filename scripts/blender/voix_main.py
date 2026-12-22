"""Bande voix d'un Short monté avec des voix DÉJÀ PAYÉES (morceaux d'une ancienne bande) + des phrases neuves du narrateur.

    from voix_main import assembler
    assembler(PLAN, NEUF, old='secret.m4a', spec='short_anim.spec.json', out='/tmp/x', ici=ICI, neuf=[voix.m4a, dossier_prep] ou None)

PLAN = [(qui, début, fin) dans l'ancienne bande, ou (qui, n° de phrase neuve), …] ; NEUF = [textes]. Bornes à lire sur le spectrogramme
(ffmpeg showspectrumpic : un trait noir = coupe propre). Écrit out/voix.wav, out/captions.json et ici/minutage.json.
Sans voix neuves : silences de la durée estimée (17 caractères par seconde), pour préparer les plans avant de payer.
"""
import json, re, subprocess
from pathlib import Path
import numpy as np
SR = 48000


def lire(p): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(float)


def niveau(v):
    """Même force de voix d'une source à l'autre."""
    n = SR // 50; r = np.sqrt((v[:len(v) // n * n].reshape(-1, n) ** 2).mean(1)); return v * (.11 / np.sqrt((r[r > .02] ** 2).mean()))


def assembler(PLAN, NEUF, old, spec, out, ici, neuf=None, decale=0):
    """decale : n° de la 1re phrase neuve dans la bande neuve (quand un même passage de voix sert à deux Shorts)."""
    Path(out).mkdir(parents=True, exist_ok=True); W = [dict(w=c['w'], s=c['s'], e=c['e']) for c in json.load(open(spec))['words']]
    cap = lambda a, b: [c for c in W if a - .01 <= c['s'] < b - .02]
    if neuf: vn = niveau(lire(neuf[0])); MN = json.load(open(neuf[1] + '/minutage.json'))['lines'][decale:]; CN = json.load(open(neuf[1] + '/captions.json'))
    vo = niveau(lire(old))
    S, L, C, t = [], [], [], 0.0
    for p in PLAN:
        if len(p) == 3: v = vo[int(p[1] * SR):int(p[2] * SR)].copy(); cs = [dict(w=c['w'], s=max(0, c['s'] - p[1]), e=min(p[2], c['e']) - p[1]) for c in cap(p[1] - .15, p[2] - .1)]
        elif neuf:
            a, b = MN[p[1]]['start'], MN[p[1]]['end'] + .06; v = vn[int(max(0, a - .03) * SR):int(b * SR)].copy(); a = max(0, a - .03); cs = [dict(w=c['w'], s=c['s'] - a, e=c['e'] - a) for c in CN if a - .05 <= c['s'] < b - .1]
        else:
            ws = NEUF[p[1]].split(); g = [ws[i:i + 3] for i in range(0, len(ws), 3)]; d = len(NEUF[p[1]]) / 17; v = np.zeros(int(d * SR)); k = d / sum(len(' '.join(x)) for x in g); z = 0; cs = []
            for x in g: h = len(' '.join(x)) * k; cs.append(dict(w=' '.join(x), s=z, e=z + h)); z += h
        # silences > 0,18 s ramenés à 0,13 s
        n = SR // 100; r = np.sqrt((v[:len(v) // n * n].reshape(-1, n) ** 2).mean(1)) if neuf or len(p) == 3 else np.ones(1); q = r < .008; co = []; i = 0
        while i < len(q):
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i > 18 or (i == 0 and j > 4) or (j == len(q) and j - i > 6): co.append(((i + (0 if i == 0 else 7)) / 100, (j - (3 if j == len(q) and i else 5)) / 100))
            i = max(j, i + 1)
        m = lambda x: x - sum(max(0, min(x, b) - a) for a, b in co if x > a)
        mask = np.ones(len(v), bool)
        for a, b in co: mask[int(a * SR):int(b * SR)] = False
        v = v[mask]; f = int(.006 * SR); v[:f] *= np.linspace(0, 1, f); v[-f:] *= np.linspace(1, 0, f); d = len(v) / SR
        mots = []
        for c in cs:
            c['s'], c['e'] = m(c['s']), min(d, m(c['e'])); tk = c['w'].split(); tot = sum(map(len, tk)); x = c['s']
            for w in tk:
                h = (c['e'] - c['s']) * len(w) / tot
                if re.search(r'\w', w): mots.append({'word': w, 'start': round(t + x, 3), 'end': round(t + x + h, 3)})
                elif mots: mots[-1]['word'] += ' ' + w
                x += h
            C.append({'w': c['w'], 's': round(t + c['s'], 3), 'e': round(t + c['e'], 3)})
        L.append({'who': p[0], 'text': ' '.join(w['word'] for w in mots), 'start': round(t, 3), 'end': round(t + d, 3), 'words': mots}); S.append(v); t += d + .09; S.append(np.zeros(int(.09 * SR)))
    S.append(np.zeros(int(.5 * SR))); x = np.concatenate(S).astype(np.float32)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', str(out) + '/voix.wav'], input=x.tobytes(), check=True)
    json.dump({'duration': L[-1]['end'] + .55, 'lines': L}, open(Path(ici) / 'minutage.json', 'w'), ensure_ascii=False, indent=1); json.dump(C, open(str(out) + '/captions.json', 'w'), ensure_ascii=False)
    for i, l in enumerate(L): print(i, l['who'], l['start'], l['end'], l['text'])
