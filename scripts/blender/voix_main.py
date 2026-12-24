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


def pauses(p, db=-38, d=.12):
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', f'silencedetect={db}dB:d={d}', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]


def recaler(mots, a, b, sil):
    """Le CI répartit les mots au prorata des lettres (faux de 0,3 s) : chaque pause entendue est rattachée à la ponctuation la plus
    proche, dans l'ordre, et les mots entre deux pauses suivent. mots = [(texte, début, fin)] → fonction ancien temps → vrai temps."""
    J = [j for j in range(1, len(mots)) if re.search(r'[.!?…,:;»]$', mots[j - 1][0]) and re.search(r'\w', mots[j][0])]; S = [s for s in sil if a + .15 < s < b - .05]; best = {(0, 0): (0, [])}
    for i in range(len(J) + 1):
        for q in range(len(S) + 1):
            c = [best[(0, 0)]] if i + q == 0 else []
            if i: c.append((best[(i - 1, q)][0] + .30, best[(i - 1, q)][1]))      # ponctuation dite sans pause
            if q: c.append((best[(i, q - 1)][0] + .45, best[(i, q - 1)][1]))      # pause hors ponctuation
            if i and q: e = abs(mots[J[i - 1]][1] - S[q - 1]); c.append((best[(i - 1, q - 1)][0] + (e if e < .7 else 9), best[(i - 1, q - 1)][1] + [(J[i - 1], S[q - 1])]))
            best[(i, q)] = min(c, key=lambda z: z[0])
    X, Y = zip(*([(mots[0][1], a)] + [(mots[j][1], s) for j, s in best[(len(J), len(S))][1]] + [(max(m[2] for m in mots), b)])); return lambda t: float(np.interp(t, X, Y))


def assembler(PLAN, NEUF, old, spec, out, ici, neuf=None, decale=0, attente=None, garde=()):
    """decale : n° de la 1re phrase neuve dans la bande neuve (quand un même passage de voix sert à deux Shorts).
    attente : {n° de réplique: secondes} de silence voulu APRÈS elle (téléphone qui sonne, regard) ; garde : répliques dont on garde les silences (émotion)."""
    Path(out).mkdir(parents=True, exist_ok=True); W = [dict(w=c['w'], s=c['s'], e=c['e']) for c in json.load(open(spec))['words']] if spec else []
    cap = lambda a, b: [c for c in W if a - .01 <= c['s'] < b - .02]
    if neuf: vn = niveau(lire(neuf[0])); MN = json.load(open(neuf[1] + '/minutage.json'))['lines'][decale:]; SIL = pauses(neuf[0])
    vo = niveau(lire(old)) if old else None
    S, L, C, t = [], [], [], 0.0
    for ip, p in enumerate(PLAN):
        if len(p) == 3: v = vo[int(p[1] * SR):int(p[2] * SR)].copy(); cs = [dict(w=c['w'], s=max(0, c['s'] - p[1]), e=min(p[2], c['e']) - p[1]) for c in cap(p[1] - .15, p[2] - .1)]
        elif neuf:
            a, b = MN[p[1]]['start'], MN[p[1]]['end'] + .06; a = max(0, a - .03); v = vn[int(a * SR):int(b * SR)].copy()
            ws = re.sub(r'\s+([?!:;»])', '\u00a0\\1', NEUF[p[1]]).split(' '); g_ = [[]]   # 24/12 : mots du SCRIPT (les groupes du CI, décalés, perdaient les derniers mots d'une réplique)
            for x in ws:
                if len(g_[-1]) == 3 or (g_[-1] and re.search(r'[.!?…,:;]$', g_[-1][-1])): g_.append([])
                g_[-1].append(x)
            k = (b - a - .1) / sum(len(x) + 1 for x in ws); z = .03; cs = []
            for x in g_: h = sum(len(y) + 1 for y in x) * k; cs.append(dict(w=' '.join(x), s=z, e=z + h)); z += h
            mots = []
            for c in cs:
                tk = c['w'].split(' '); tot = sum(map(len, tk)); z = c['s']
                for x in tk: h = (c['e'] - c['s']) * len(x) / tot; mots.append((x, z, z + h)); z += h
            g = recaler(mots, 0, b - a, [q - a for q in SIL]); cs = [dict(c, s=g(c['s']), e=g(c['e'])) for c in cs]
        else:
            ws = NEUF[p[1]].split(); g = [ws[i:i + 3] for i in range(0, len(ws), 3)]; d = len(NEUF[p[1]]) / 17; v = np.zeros(int(d * SR)); k = d / sum(len(' '.join(x)) for x in g); z = 0; cs = []
            for x in g: h = len(' '.join(x)) * k; cs.append(dict(w=' '.join(x), s=z, e=z + h)); z += h
        # silences > 0,18 s ramenés à 0,13 s
        n = SR // 100; r = np.sqrt((v[:len(v) // n * n].reshape(-1, n) ** 2).mean(1)) if neuf or len(p) == 3 else np.ones(1); q = r < .008; co = []; i = 0
        long = 60 if ip in garde else 18
        while i < len(q):
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i > long or (i == 0 and j > 4) or (j == len(q) and j - i > 6): co.append(((i + (0 if i == 0 else 7 if ip not in garde or j == len(q) else 28)) / 100, (j - (3 if j == len(q) and i else 5)) / 100))
            i = max(j, i + 1)
        m = lambda x: x - sum(max(0, min(x, b) - a) for a, b in co if x > a)
        mask = np.ones(len(v), bool)
        for a, b in co: mask[int(a * SR):int(b * SR)] = False
        v = v[mask]; f = int(.006 * SR); v[:f] *= np.linspace(0, 1, f); v[-f:] *= np.linspace(1, 0, f); d = len(v) / SR
        mots = []
        for c in cs:
            c['s'], c['e'] = m(c['s']), min(d, m(c['e'])); tk = c['w'].split(' '); tot = sum(map(len, tk)); x = c['s']
            for w in tk:
                h = (c['e'] - c['s']) * len(w) / tot
                if re.search(r'\w', w): mots.append({'word': w, 'start': round(t + x, 3), 'end': round(t + x + h, 3)})
                elif mots: mots[-1]['word'] += ' ' + w
                x += h
            C.append({'w': c['w'], 's': round(t + c['s'], 3), 'e': round(t + c['e'], 3)})
        L.append({'who': p[0], 'text': ' '.join(w['word'] for w in mots), 'start': round(t, 3), 'end': round(t + d, 3), 'words': mots}); S.append(v); z = .09 + (attente or {}).get(ip, 0); t += d + z; S.append(np.zeros(int(z * SR)))
    G = []   # un signe seul (« ? », « : ») ne fait pas un sous-titre : il rejoint le mot d'avant
    for c in C:
        if G and not re.search(r'\w', c['w']): G[-1]['w'] += ' ' + c['w']; G[-1]['e'] = c['e']
        else: G.append(c)
    C = G; S.append(np.zeros(int(.5 * SR))); x = np.concatenate(S).astype(np.float32)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', str(out) + '/voix.wav'], input=x.tobytes(), check=True)
    json.dump({'duration': L[-1]['end'] + .55, 'lines': L}, open(Path(ici) / 'minutage.json', 'w'), ensure_ascii=False, indent=1); json.dump(C, open(str(out) + '/captions.json', 'w'), ensure_ascii=False)
    for i, l in enumerate(L): print(i, l['who'], l['start'], l['end'], l['text'])


def assembler_script(script, out, ici, neuf=None, **k):
    """Short aux voix toutes neuves : tout vient du script JSON (data/shorts-blender/…). Sans « neuf » : brouillon muet aux durées estimées,
    pour régler les plans avant de payer les voix ; les plans sont calés sur les mots, ils suivent tout seuls quand les vraies voix arrivent."""
    L = [l for s in json.load(open(script))['scenes'] for l in s['lines']]; T = [re.sub(r'\[[^\]]*\]\s*', '', l['text']) for l in L]
    assembler([(l['who'], i) for i, l in enumerate(L)], T, None, None, out, ici, neuf, **k)
