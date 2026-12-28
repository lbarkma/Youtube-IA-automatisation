"""Son de toute la longue : voix + bruits + ambiances + UN SEUL morceau de musique (sons_ville.musique), du premier au dernier plan.

    python 2_son.py --essai               vérifie que chaque instant et chaque bruit existent, sans rien écrire
    python 2_son.py <dossier voix> <sortie>   dossier voix/chN/voix.wav (1_assembler.py) → sortie/son.m4a (−14 LUFS), fond.m4a (le même sans voix), repliques.json
Bruits de pas : ajoutés tout seuls pour chaque perso qui marche (@a->b) ou court (@a=>b) dans un plan."""
import importlib.util, json, re, subprocess, sys, wave
from pathlib import Path
import numpy as np
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import son_toi as ST, sons_ville as SV, sons as S
from temps_main import Temps
SR = ST.SR; CH = [f'ch{i}' for i in range(1, 8)]


class Heures:
    """Instant dans la vidéo entière d'un repère 'n:mot#k±s'."""
    def __init__(self):
        self.m, self.n0, self.o, t = [], [], [], 0.
        for c in CH: M = json.load(open(ICI / c / 'minutage.json')); m = Temps(str(ICI / c / '3_scene.py')); self.m.append(m); self.n0.append(M['premiere']); self.o.append(t); t += m.D
        self.D = t
    def __call__(self, q):
        g = re.match(r'^(E?)(\d+)(?::(.+?))?(?:#(\d+))?([+-]\d*\.?\d+)?$', str(q)); assert g, q; n = int(g[2]); k = max(i for i, a in enumerate(self.n0) if a <= n); m, i = self.m[k], n - self.n0[k]
        return self.o[k] + (m.E[i] if g[1] else m.w(i, g[3], int(g[4] or 0)) if g[3] else m.T[i]) + float(g[5] or 0)


def pas(h):
    """Pas des persos nommés qui marchent ou courent à l'image, lus dans les plans."""
    out = []
    for k, c in enumerate(CH):
        L = subprocess.run([sys.executable, str(ICI / c / '3_scene.py'), '--liste'], capture_output=True, text=True, check=True).stdout; T = {a[3]: (float(a[0]), float(a[1])) for a in (l.split() for l in L.splitlines()) if len(a) == 4 and a[2].isupper()}; n = {}
        for l in open(ICI / c / '3_scene.py', encoding='utf-8'):
            g = re.match(r"P\('\w', (?:f?['\"]E?)?(\d+)", l)
            if not g: continue
            i = n.get(g[1], 0); n[g[1]] = i + 1; nom = g[1] + chr(97 + i)
            if nom not in T or not (v := re.search(r"@\S+?(->|=>)\S", l)) or 'foule=' in l: continue
            t0, d = T[nom]; e, vol = (.46, .30) if v[1] == '->' else (.26, .34); out += [[h.o[k] + t0 + .12 + e * j, 'pas', vol * (1 if j % 2 else .85), None] for j in range(int(max(0, d - .15) / e))]
    return out


def bruits(h):
    B = []
    for l in S.BRUITS.strip().splitlines():
        if l.startswith('#'): continue
        a = l.split(); B.append([max(0., h(a[0])), a[1], float(a[2]), float(a[3]) if len(a) > 3 else None])
    return B


def lire(f):
    with wave.open(str(f)) as w: x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768; return x.reshape(-1, w.getnchannels()).mean(1), w.getframerate()


if __name__ == '__main__':
    h = Heures(); B = bruits(h); P = pas(h); A = [(h(a), n, v) for a, n, v in S.AMBIANCES]; H = [(h(a), n) for a, n in S.HUMEURS]; Z = [(h(a), h(b)) for a, b in S.SILENCES]
    for L, q in ((A, 'ambiances'), (H, 'humeurs'), (Z, 'silences')): assert all(a[0] <= b[0] for a, b in zip(L, L[1:])), (q, [a for a, b in zip(L, L[1:]) if a[0] > b[0]])
    assert all(a < b for a, b in Z), Z; [SV.bruit(n, .5 if n in ('guepe',) else None) for n in {b[1] for b in B}]; q = sorted(b[0] for b in B); trous = [(round(a), round(b - a, 1)) for a, b in zip(q, q[1:]) if b - a > 7]
    print(f'{len(B)} bruits + {len(P)} pas, {len(A)} ambiances, {len(H)} humeurs, {len(Z)} silences ({sum(b - a for a, b in Z):.0f} s) sur {h.D:.0f} s ; passages de plus de 7 s sans bruit : {trous}')
    if sys.argv[1] == '--essai': sys.exit()
    vd, out = map(Path, sys.argv[1:3]); out.mkdir(parents=True, exist_ok=True); N = int(h.D * SR); v = np.zeros(N, np.float32); rep = []
    for c, m, o in zip(CH, h.m, h.o):
        x, sr = lire(vd / c / 'voix.wav'); assert sr == SR, sr; i = int(round(o * SR)); x = x[:N - i]; v[i:i + len(x)] += x; rep += [dict(qui=l['who'], texte=l['text'], debut=round(o + l['start'], 3), fin=round(o + l['end'], 3)) for l in m.L]
    v /= np.abs(v).max() + 1e-9
    fx = np.zeros((N, 2), np.float32)
    for t, n, vol, d in B + P:
        b = np.asarray(SV.bruit(n, d), float); e = min(len(b) // 4, int(.004 * SR)); r = np.linspace(0, 1, e); b[:e] = (b[:e].T * r).T; b[-e:] = (b[-e:].T * r[::-1]).T; ST._place(fx, b, t, vol)
    for (t0, n, vol), (t1, *_) in zip(A, A[1:] + [(h.D,)]):
        x = SV.ambiance(n, t1 - t0 + .5); g = int(.45 * SR); x[:g] *= np.linspace(0, 1, g)[:, None]; x[-g:] *= np.linspace(1, 0, g)[:, None]; ST._place(fx, x, max(0, t0 - .1), vol)
    mus = SV.musique(h.D, H, 100); g = np.ones(N, np.float32)
    for a, b in Z: i, j = int(a * SR), int(b * SR); f = int(.22 * SR); g[i:j] = 0; g[max(0, i - f):i] = np.minimum(g[max(0, i - f):i], np.linspace(1, 0, min(i, f))); g[j:j + f] = np.minimum(g[j:j + f], np.linspace(0, 1, len(g[j:j + f])))
    mus *= g[:, None]
    s = ST.moyenne(v ** 2, SR // 50); parle = np.clip(ST.moyenne((s > .0004).astype(np.float32), SR // 4) * 1.5, 0, 1).astype(np.float32)   # voix présente, lissée
    fond = mus * (.62 - .34 * parle)[:, None] + fx * (.62 - .20 * parle)[:, None]; mix = v[:, None] * .95 + fond; k = .89 / float(np.abs(mix).max())
    for x, n in ((mix, 'mix'), (fond, 'fond')): ST.ecrire(x * k, str(out / f'{n}.wav'))
    lufs = lambda q: float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-i', str(q), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1]); ff = lambda *a: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *map(str, a)], check=True)
    lim = lambda g: f'volume={g:.2f}dB,aresample=192000,alimiter=limit=.78:level=false:attack=2:release=60,aresample=48000'; g = -14 - lufs(out / 'mix.wav')
    for _ in range(2): ff('-i', out / 'mix.wav', '-af', lim(g), out / 'm.wav'); g += -14 - lufs(out / 'm.wav')   # même gain pour le fond : il reste juste sous les voix des autres langues
    ff('-i', out / 'mix.wav', '-af', lim(g), '-c:a', 'aac', '-b:a', '256k', out / 'son.m4a'); ff('-i', out / 'fond.wav', '-af', lim(g), '-c:a', 'aac', '-b:a', '256k', out / 'fond.m4a'); [(out / n).unlink() for n in ('m.wav', 'mix.wav', 'fond.wav')]; print('son.m4a', lufs(out / 'son.m4a'), 'LUFS, gain', round(g, 1), 'dB')
    json.dump(rep, open(out / 'repliques.json', 'w'), ensure_ascii=False, indent=1); q = parle > .9; db = lambda x: round(20 * float(np.log10(np.sqrt((x ** 2).mean()) + 1e-9)), 1); print('voix', db(v[q]), 'musique dessous', db((mus * (.62 - .34 * parle)[:, None])[q]), 'bruits dessous', db((fx * .42)[q]), 'dB')
