"""Une seule bande voix pour toute la longue « peur », dans l'ordre du script (0 crédit).

    python 0_bande.py <dossier_release> <sortie> [NOM_VOIX script.json]      → sortie/voix.wav, minutage.json, captions.json

dossier_release : peur_voix.voix.m4a, .minutage.json, .plan.spec.json, .ecoute.json (release rendus-3d). Les mots sont datés par la réécoute.
Posé ici, réplique par réplique : Tom remonté de trois demi-tons (c'est un enfant), l'effet téléphone (TEL), les silences trop longs raccourcis."""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI.parent / 'dernier_humain')]
from voix_main import SR, lire
import importlib.util, leo
src = (ICI.parent / 'dernier_humain/0_bande.py').read_text().split('\nrel, out =')[0]; ns = {'__file__': str(ICI.parent / 'dernier_humain/0_bande.py')}; exec(compile(src, 'bande', 'exec'), ns); dater = ns['dater']
TEL = {45, 47, 49, 51, 139, 154, 157, 214, 217, 219, 281, 283}   # voix entendue dans le téléphone (celui qui parle n'est pas à l'image)
PAUSE = {0: .5}   # respiration après une réplique (défaut .34) ; un changement de scène prend .75
SOUFFLE, SCENE = float(os.environ.get('SOUFFLE', .34)), float(os.environ.get('SCENE', .75))
ENFANTS = {'tom': 3, **leo.VOIX_ENFANT}   # demi-tons : 7 ans depuis une voix de garçon, 3 ans depuis une voix de jeune fille


def ff(x, af):
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=x.astype(np.float32).tobytes(), stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(r, np.float32).copy()


def serrer(x, lim=.50, garde=.32):
    """Les silences de plus de lim s dans une réplique sont ramenés à garde s. Rend le son et la fonction ancien instant → nouveau."""
    h = int(.02 * SR); n = len(x) // h; e = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)); bas = e < max(.0035, e.max() * .02); P = [(0., 0.)]; bouts = []; i = pos = 0; retire = 0.
    while i < n:
        if not bas[i]: i += 1; continue
        j = i
        while j < n and bas[j]: j += 1
        d = (j - i) * .02
        if d > lim and i > 0 and j < n: a, b = int((i * .02 + garde / 2) * SR), int((j * .02 - garde / 2) * SR); bouts.append(x[pos:a]); P += [(a / SR, a / SR - retire)]; retire += (b - a) / SR; P += [(b / SR, b / SR - retire)]; pos = b
        i = j
    bouts.append(x[pos:]); P.append((len(x) / SR + 9, len(x) / SR + 9 - retire)); X, Y = zip(*P); return np.concatenate(bouts), (lambda t: float(np.interp(t, X, Y))), retire


rel, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); NOM, SCRIPT = (sys.argv[3:5] + ['peur_voix', 'peur_v2'])[:2] if len(sys.argv) > 4 else ('peur_voix', 'peur_v2'); f = str(rel / NOM); TEL = TEL if NOM == 'peur_voix' else set()
V = json.load(open(ICI.parents[3] / f'data/longues/{SCRIPT}.json'))['scenes']; L = [(i, k, l) for i, s in enumerate(V) for k, l in enumerate(s['lines'])]; L = L[:len(json.load(open(f + '.minutage.json')))]   # un extrait (première minute) n'a que les premières répliques

subprocess.run([sys.executable, str(ICI.parents[1] / 'prep_short.py'), f + '.minutage.json', f + '.plan.spec.json', str(out / 'brut')], check=True)
v, M, EC = lire(f + '.voix.m4a'), json.load(open(out / 'brut/minutage.json'))['lines'], json.load(open(f + '.ecoute.json')); assert len(M) == len(L) == len(EC), (len(M), len(L), len(EC))
signes = lambda s: re.sub(r'« (?=\S)', '«\u00a0', re.sub(r' (?=[^\w\s«]+(\s|$))', '\u00a0', s)).split(' ')
son, lignes, caps, t, gagne = [], [], [], .3, 0
for i, (sc, k, l) in enumerate(L):
    m = M[i]; assert m['who'] == l['who'], (i, m['text'], l['text']); a, b = max(0, m['start'] - .04), m['end'] + .08; x = v[int(a * SR):int(b * SR)].copy()
    dit, ecrit = signes(re.sub(r'\[[^\]]*\]\s*', '', EC[i]['texte'])), signes(re.sub(r'\[[^\]]*\]\s*', '', l['text']))   # les balises d'émotion ne se lisent pas
    if len(dit) != len(ecrit): print('mots différents', i, dit, ecrit); dit = ecrit
    cs = dater(dit, ecrit, EC[i], m['start'], m['end'])
    if l['who'] in ENFANTS: q = ENFANTS[l['who']] / 12; n0 = len(x); x = ff(x, f'asetrate={int(SR * 2 ** q)},aresample={SR},atempo={2 ** -q:.5f}'); x = np.pad(x, (0, max(0, n0 - len(x))))[:n0]
    if i in TEL: x = ff(x, 'highpass=f=330,lowpass=f=3300,acompressor=threshold=-20dB:ratio=4:attack=5:release=60,volume=2.2')
    x, nv, r = serrer(x); gagne += r; z = int(.01 * SR); x[:z] *= np.linspace(0, 1, z); x[-z:] *= np.linspace(1, 0, z)
    ici = lambda u: round(nv(u - a) + t, 3); cs = [dict(c, s=ici(c['s']), e=ici(c['e'])) for c in cs]; caps += cs; ws = []
    for c in cs:
        tk = c['w'].split(' '); tot = sum(map(len, tk)); q = c['s']
        for w in tk: h = (c['e'] - c['s']) * len(w) / tot; ws.append({'word': w, 'start': round(q, 3), 'end': round(q + h, 3)}); q += h
    lignes.append({'who': l['who'], 'text': ' '.join(w['word'] for w in ws), 'start': ici(m['start']), 'end': ici(m['end']), 'words': ws})
    son += [np.zeros(max(0, int(t * SR) - sum(map(len, son)))), x]; t += len(x) / SR + (SCENE if k == len(V[sc]['lines']) - 1 else PAUSE.get(i, SOUFFLE))
x = np.concatenate(son + [np.zeros(SR // 2)]).astype(np.float32)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', str(out / 'voix.wav')], input=x.tobytes(), check=True)
json.dump({'duration': len(x) / SR, 'lines': lignes}, open(out / 'minutage.json', 'w'), ensure_ascii=False, indent=1); json.dump(caps, open(out / 'captions.json', 'w'), ensure_ascii=False)
print(len(lignes), 'répliques,', round(len(x) / SR, 1), 's,', round(gagne, 1), 's de silence retirées')
