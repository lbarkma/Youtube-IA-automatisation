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


def extraits(v, ligne, plages):
    """Garde seulement des bouts d'une réplique déjà enregistrée. ligne = réplique du minutage (mots datés), plages = [[1er mot, dernier mot], …]
    en numéros. La coupe tombe au creux de voix le plus proche de la frontière estimée entre deux mots (±0,16 s), jamais au milieu d'un son."""
    M = ligne['words']; h = SR // 200
    def creux(t, lo, hi):
        ks = np.arange(max(lo, t - .16), min(hi, t + .16), .005); r = [np.sqrt((v[max(0, int(k * SR) - 2 * h):int(k * SR) + 2 * h] ** 2).mean()) + .02 * abs(k - t) for k in ks]; return float(ks[int(np.argmin(r))])
    out, cs, t = [], [], 0.0
    for i, j in plages:
        a = max(0, ligne['start'] - .03) if i == 0 else creux(M[i]['start'], M[i - 1]['start'], M[i]['end']); b = ligne['end'] + .06 if j == len(M) - 1 else creux(M[j]['end'], M[j]['start'], M[j + 1]['end'])
        x = v[int(a * SR):int(b * SR)].copy(); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); out.append(x)
        cs += [dict(w=m['word'], s=max(0, m['start'] - a) + t, e=min(b, m['end']) - a + t) for m in M[i:j + 1]]; t += len(x) / SR
    return np.concatenate(out), cs


def remonter(v, db, haut):
    """Réplique dite trop bas : +db décibels, pointes arrondies pour ne pas dépasser « haut » (la pointe la plus forte de la bande, sur laquelle le mélange est calé)."""
    v = v * 10 ** (db / 20); k = .6 * haut; a = np.abs(v); return np.where(a > k, np.sign(v) * (k + (haut - k) * np.tanh((a - k) / (haut - k))), v)


def assembler(PLAN, NEUF, old, spec, out, ici, neuf=None, decale=0, silences=None, attente=None, garde=(), fin=.55, gains=None):
    """silences (ou attente, même chose) = {n° de réplique: secondes} : temps de jeu muet après la réplique (gag, regard). decale : n° de la 1re phrase neuve dans la bande neuve (quand un même passage de voix sert à deux Shorts).
    garde : répliques dont on garde les silences (émotion). fin = secondes d'image après le dernier mot (.2 = coupe nette après le vote).
    gains = {n° de réplique: décibels} : remonte une réplique chuchotée."""
    silences = {**(silences or {}), **(attente or {})}
    Path(out).mkdir(parents=True, exist_ok=True); W = [dict(w=c['w'], s=c['s'], e=c['e']) for c in json.load(open(spec))['words']] if spec else []
    cap = lambda a, b: [c for c in W if a - .01 <= c['s'] < b - .02]
    if neuf: vn = niveau(lire(neuf[0])); MN = json.load(open(neuf[1] + '/minutage.json'))['lines'][decale:]; SIL = pauses(neuf[0])
    vo = niveau(lire(old)) if old else None
    S, L, C, t = [], [], [], 0.0
    for ip, p in enumerate(PLAN):
        vide = .09 + silences.get(ip, 0)
        if len(p) == 3: v = vo[int(p[1] * SR):int(p[2] * SR)].copy(); cs = [dict(w=c['w'], s=max(0, c['s'] - p[1]), e=min(p[2], c['e']) - p[1]) for c in cap(p[1] - .15, p[2] - .1)]
        elif neuf and len(p) == 4: v, cs = extraits(vn, MN[p[1]], p[3])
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
        if gains and ip in gains and neuf: v = remonter(v, gains[ip], np.abs(vn).max())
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
        L.append({'who': p[0], 'text': ' '.join(w['word'] for w in mots), 'start': round(t, 3), 'end': round(t + d, 3), 'words': mots}); S.append(v); t += d + vide; S.append(np.zeros(int(vide * SR)))
    G = []   # un signe seul (« ? », « : ») ne fait pas un sous-titre : il rejoint le mot d'avant
    for c in C:
        if G and not re.search(r'\w', c['w']): G[-1]['w'] += ' ' + c['w']; G[-1]['e'] = c['e']
        else: G.append(c)
    C = G; S.append(np.zeros(int(.5 * SR))); x = np.concatenate(S).astype(np.float32)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', str(out) + '/voix.wav'], input=x.tobytes(), check=True)
    json.dump({'duration': L[-1]['end'] + fin, 'lines': L}, open(Path(ici) / 'minutage.json', 'w'), ensure_ascii=False, indent=1); json.dump(C, open(str(out) + '/captions.json', 'w'), ensure_ascii=False)
    for i, l in enumerate(L): print(i, l['who'], l['start'], l['end'], l['text'])


def assembler_script(script, out, ici, neuf=None, scenes=None, **k_):
    """Short aux voix toutes neuves : tout vient du script JSON (data/shorts-blender/…). Sans « neuf » : brouillon muet aux durées estimées,
    pour régler les plans avant de payer les voix ; les plans sont calés sur les mots, ils suivent tout seuls quand les vraies voix arrivent.
    scenes = [0, 1] : seulement ces scènes, à la suite (longue découpée en chapitres). Dans le script, "pause": 0.4 = silence joué après la réplique."""
    # "src": n et "mots": [[i, j], …] : la réplique reprend la voix n° n déjà payée, ou seulement ces mots-là (remontage sans crédit).
    S = json.load(open(script))['scenes']; k = scenes or range(len(S)); L = [l for i in k for l in S[i]['lines']]; avant = sum(len(s['lines']) for s in S[:k[0]]); T = [re.sub(r'\[[^\]]*\]\s*', '', l['text']) for l in L]
    assembler([(l['who'], l.get('src', i) if neuf else i) + ((None, l['mots']) if l.get('mots') else ()) for i, l in enumerate(L)], T, None, None, out, ici, neuf, avant, {i: l['pause'] for i, l in enumerate(L) if l.get('pause')}, **k_)


def echo_pensees(wav, minutage, qui='pensee', retards=((.055, .30), (.115, .20), (.19, .13), (.28, .08))):
    """Léger écho sur les répliques pensées (dites « dans la tête ») : 4 reflets courts, plus sourds, sans toucher aux voix parlées ni à la durée."""
    v = lire(wav); out = v.copy(); sourd = lambda y: np.fft.irfft(np.fft.rfft(y) / (1 + (np.fft.rfftfreq(len(y), 1 / SR) / 3200) ** 4), len(y))
    for l in json.load(open(minutage))['lines']:
        if l['who'] != qui: continue
        i, j = int(l['start'] * SR), int((l['end'] + .02) * SR); x = sourd(v[i:j])
        for d, g in retards: k = i + int(d * SR); z = x[:max(0, len(out) - k)]; out[k:k + len(z)] += g * z
    haut = np.abs(v).max(); m = np.abs(out).max(); out *= min(1, haut / m)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', str(wav)], input=out.astype(np.float32).tobytes(), check=True)
