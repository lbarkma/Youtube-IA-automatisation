"""Short vertical tiré d'une longue déjà rendue : 0 crédit de voix, 0 rendu Blender (règle de Bryan du 29/12/2026, 2e Short à 18 h).

    python extrait_longue.py images fiche.json <longue.mp4> <dossier_voix> <sortie>     → images verticales muettes + voix + sous-titres
    python extrait_longue.py final  fiche.json <longue.mp4> <dossier_voix> <sortie>     → le Short, son fond sans voix et segments.json (autres langues)

dossier_voix : <chapitre>/voix.wav et captions.json refaits par exemples/<longue>/0_bande.py puis <chapitre>/1_assembler.py.
fiche.json : {"longue": "dernier_humain", "chapitres": [...], "segments": [{"de", "a", "images": [[de, a] ou [de, a, {"x": […], "l": …}], …]?}], "cadres": {"n° du plan": [x, …] ou {"x": […], "l": 864}},
              "musiques": [...], "bruits": [...], "choix": [...], "jaune", "hauteurs", "fin": {"images": [de, a], "x": …, "duree": 2.6}}
Tous les temps de « segments » sont ceux de la longue. Un cadre donné dans « images » remplace celui du plan (un doigt levé hors champ, deux cadrages d'un même plan).
Longue dont le son est écrit dans exemples/<longue>/2_son.py (« peur ») : mêmes bruits, pas et ambiances ; "humeurs": [[t, nom], …] remplace "musiques" (sons_ville.musique).
"decalages": {"n° du plan": 1} si sa première image arrive une image plus tard dans le film (sinon : une image au cadre du voisin).
x = centre du cadre dans l'image de 1920 px (plusieurs valeurs = le cadre glisse), l = largeur gardée (700 par défaut).
Le son n'est pas découpé dans la longue : voix seules + bruitages recalés + UNE musique continue, donc aucune coupe audible.
Un morceau de plan de moins de 3 images au bord d'une coupe est remplacé par l'image voisine (sinon : éclair)."""
import importlib.util, json, re, subprocess, sys, wave
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI))
import final_short as FS, son_toi as ST
FPS, W, H, L0 = 24, 1080, 1920, 700


def plans(fiche):
    X = ICI / 'exemples' / fiche['longue']; o, P, OFF = 0., [], {}
    for c in fiche['chapitres']:
        OFF[c] = o
        for p in json.load(open(X / c / 'montage.json'))['plans']: n = round(p['duree'] * FPS); P.append((round(o * FPS), round(o * FPS) + n)); o += n / FPS
    for i, k in fiche.get('decalages', {}).items(): i = int(i); P[i] = (P[i][0] + k, P[i][1]); P[i - 1] = (P[i - 1][0], P[i][0])   # coupe réelle du film à k images du montage.json (arrondi)
    return P, OFF


def suite(fiche, P):
    """Liste des images du Short : (n° d'image de la longue, cadre, avancée 0..1 dans le bout de plan gardé)."""
    out, seg, t = [], [], 0
    quel, C = lambda f: next(i for i, (a, b) in enumerate(P) if a <= f < b), fiche['cadres']
    for s in fiche['segments'] + ([dict(fiche['fin'], fin=True)] if 'fin' in fiche else []):
        N = round(s['duree'] * FPS) if s.get('fin') else round(s['a'] * FPS) - round(s['de'] * FPS); F = []
        for a, b, *c in ([s['images']] if s.get('fin') else s.get('images', [[s['de'], s['a']]])): F += [(f, json.dumps(c[0]) if c else None) for f in range(round(a * FPS), round(b * FPS))]
        F = [F[min(len(F) - 1, int(k * len(F) / N))] for k in range(N)] if s.get('fin') else (F + [F[-1]] * N)[:N]
        Q = [(quel(f), c) for f, c in F]; F = [f for f, _ in F]; blocs = []
        for k, q in enumerate(Q):
            if blocs and blocs[-1][0] == q: blocs[-1][2] = k + 1
            else: blocs.append([q, k, k + 1])
        for i, (q, a, b) in enumerate(blocs):
            if b - a < 3 and len(blocs) > 1:
                src = blocs[i - 1][2] - 1 if i else blocs[1][1]
                for k in range(a, b): F[k], Q[k] = F[src], Q[src]
        for k in range(N): out.append((F[k], Q[k]))
        if not s.get('fin'): seg.append((s['de'], s['a'], t / FPS))
        t += N
    R, i = [], 0
    while i < len(out):
        j = i
        while j < len(out) and out[j][1] == out[i][1]: j += 1
        R += [(*out[k], (k - i) / max(1, j - i - 1)) for k in range(i, j)]; i = j
    return R, seg, t / FPS


def cadre(im, x, l):
    """Bande de l px centrée en x → 1080 de large ; haut et bas prolongés par le décor en miroir, flou, fondu sur la jointure."""
    x0 = min(1920 - l, max(0, x - l / 2)); h = round(1080 * W / l)
    z = im.resize((W, h), Image.LANCZOS, box=(x0, 0, x0 + l, 1080)).filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    if h >= H: return z.crop((0, (h - H) // 2, W, (h - H) // 2 + H))
    m = (H - h) // 2; a = np.pad(np.asarray(z), ((m, H - h - m), (0, 0), (0, 0)), mode='reflect'); f = np.asarray(Image.fromarray(a).resize((W // 6, H // 6)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC)).astype(np.float32)
    y = np.arange(H); k = np.clip(np.minimum(y - m, m + h - 1 - y) / 46, 0, 1)[:, None, None]; k = k * k * (3 - 2 * k)
    return Image.fromarray((a * k + f * (1 - k)).astype(np.uint8))


def _cadre(b, x, l): return cadre(Image.frombytes('RGB', (1920, 1080), b), x, l).tobytes()


def images(fiche, longue, out):
    P, OFF = plans(fiche); R, seg, D = suite(fiche, P); C = fiche['cadres']; manque = sorted({q for _, (q, c), _ in R if not c and str(q) not in C}); assert not manque, ('plans sans cadre', manque)
    e = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-pix_fmt', 'yuv420p', str(out / 'images.mp4')], stdin=subprocess.PIPE)
    d, pos, cache = None, None, None; pool, file = Pool(), []
    for f, q, u in R:
        if cache is None or f != cache[0]:
            if d is None or not 0 <= f - pos < 12:
                if d: d.kill()
                d = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', f'{max(0, f - .5) / FPS:.5f}', '-i', str(longue), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); pos = f
            while pos <= f: b = d.stdout.read(1920 * 1080 * 3); pos += 1
            cache = (f, Image.frombytes('RGB', (1920, 1080), b))
        c = json.loads(q[1]) if q[1] else C[str(q[0])]; c = c if isinstance(c, dict) else {'x': c}; X = c['x']; x = float(np.interp(u, np.linspace(0, 1, len(X)), X)) if len(X) > 1 else X[0]
        file.append(pool.apply_async(_cadre, (cache[1].tobytes(), x, c.get('l', L0))))
        while len(file) > 24: e.stdin.write(file.pop(0).get())
    for r in file: e.stdin.write(r.get())
    pool.close(); e.stdin.close(); assert e.wait() == 0; d.kill(); print(len(R), 'images', round(D, 3), 's')


def deux_son(X):
    """Le 2_son.py d'une longue ; celui de « mamie » n'est qu'un relais vers peur/2_son.py, à charger sans le lancer."""
    import types
    f = X / '2_son.py'; t = f.read_text().replace("'__name__': '__main__'}", "'__name__': 'deux_son'}"); relais = 'exec(compile(code, str(SRC)' in t
    if relais: t = t.replace("'exec'), {'__file__'", "'exec'), M := {'__file__'")
    m = types.ModuleType('deux_son'); m.__file__ = str(f); sys.path.insert(0, str(X)); exec(compile(t, str(f), 'exec'), m.__dict__)
    return types.SimpleNamespace(**m.M) if relais else m


def sons(fiche, voix, out):
    P, OFF = plans(fiche); R, seg, D = suite(fiche, P); X = ICI / 'exemples' / fiche['longue']; sys.path.insert(0, str(X)); SR = ST.SR; v = np.zeros(int(D * SR) + SR, np.float32); caps, B, A = [], [], []
    son = None
    if (X / '2_son.py').exists(): son = deux_son(X); h = son.Heures(); BL = son.bruits(h) + son.pas(h); AL = [(h(q), n, vol) for q, n, vol in son.S.AMBIANCES]; AL = [(q[0], z, *q[1:]) for q, z in zip(AL, [q[0] for q in AL[1:]] + [h.D])]
    ordre = sorted(OFF.items(), key=lambda z: z[1]); fins = [o for _, o in ordre[1:]] + [1e9]
    for (c, o), z in zip(ordre, fins):
        S = [(max(a, o), min(b, z), t + max(0, o - a)) for a, b, t in seg if min(b, z) - max(a, o) > .04]   # un morceau peut courir sur deux chapitres
        if not S: continue
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(Path(voix) / c / 'voix.wav'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout; x = np.frombuffer(raw, np.float32)
        if son: bl, al, o0 = BL, AL, 0
        else:
            for k in ('temps', 'sons'): sys.modules.pop(k, None)
            sys.path.insert(0, str(X / c)); sp = importlib.util.spec_from_file_location('sons', X / c / 'sons.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); sys.path.pop(0); bl, al, o0 = m.B, m.AMB, o
        for a, b, t in S:
            y = x[int((a - o) * SR):int((b - o) * SR)].copy(); f = int(.012 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); v[int(t * SR):int(t * SR) + len(y)] += y
            caps += [dict(w=k['w'], s=round(k['s'] + o - a + t, 3), e=round(min(k['e'] + o, b) - a + t, 3)) for k in json.load(open(Path(voix) / c / 'captions.json')) if a - .03 <= (k['s'] + k['e']) / 2 + o < b]
            B += [[round(max(0, q[0] + o0 - a) + t, 3), *q[1:]] for q in bl if a - (.12 if son else .3) <= q[0] + o0 < b - .05]
            A += [[round(max(p[0] + o0, a) - a + t, 3), round(min(p[1] + o0, b) - a + t, 3), *p[2:]] for p in al if min(p[1] + o0, b) - max(p[0] + o0, a) > .3]
    B = [q for q in B if not any(abs(q[0] - t) < .25 and q[1] == n for t, n in fiche.get('sans_bruits', []))] + fiche.get('bruits', [])
    with wave.open(str(out / 'voix.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(v[:int(D * SR)], -1, 1) * 32767).astype('<i2').tobytes())
    caps.sort(key=lambda k: k['s'])   # les morceaux peuvent être pris dans le désordre de la longue
    json.dump(caps, open(out / 'captions.json', 'w'), ensure_ascii=False); json.dump({'duree': round(D, 3), 'segments': [dict(de=a, a=b, dans_le_short=round(t, 3)) for a, b, t in seg]}, open(out / 'segments.json', 'w'), indent=1)
    return B, A, D, caps


def pistes(B, A, D, humeurs):
    """Bruits + ambiances et musique d'une longue à 2_son.py, recalés sur le Short : {'fx', 'mus'} pour final_short.mixer."""
    import sons_ville as SV
    SR = ST.SR; n = int(D * SR) + 1; fx = np.zeros((n, 2), np.float32)
    for t, nom, vol, d in B:
        b = np.asarray(SV.bruit(nom, d), float); e = min(len(b) // 4, int(.004 * SR)); r = np.linspace(0, 1, e); b[:e] = (b[:e].T * r).T; b[-e:] = (b[-e:].T * r[::-1]).T; ST._place(fx, b, t, vol)
    L = []   # un même lieu sur deux morceaux de suite = une seule ambiance
    for a in sorted(A):
        if L and L[-1][2] == a[2] and a[0] - L[-1][1] < .05: L[-1][1] = a[1]
        else: L.append(list(a))
    for t0, t1, nom, vol in L:
        x = SV.ambiance(nom, t1 - t0); g = min(len(x) // 3, int(.12 * SR)); x[:g] *= np.linspace(0, 1, g)[:, None]; x[-g:] *= np.linspace(1, 0, g)[:, None]; ST._place(fx, x, t0, vol)
    return dict(fx=fx, mus=SV.musique(D + .1, [tuple(q) for q in humeurs], 100))


if __name__ == '__main__':
    quoi, fiche, longue, voix, out = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3], sys.argv[4], Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    if quoi == 'images': images(fiche, longue, out)
    B, A, D, caps = sons(fiche, voix, out); print(round(D, 2), 's ;', ' '.join(c['w'] for c in caps))
    if quoi == 'final':
        M = pistes([[*q, None][:4] for q in B], A, D, fiche['humeurs']) if 'humeurs' in fiche else fiche['musiques']; T = fiche.get('hauteurs', []); choix = [tuple([*c[:4], getattr(FS, c[4])]) for c in fiche.get('choix', [])]
        FS.assembler(str(out / 'images.mp4'), str(out / 'voix.wav'), str(out / 'captions.json'), str(out / 'short.mp4'), D, B, A, M, choix, fiche.get('jaune', ''), fiche.get('bpm', 104), hauteurs=T, miroir=False)
        # fond sans voix pour les autres langues : même durée que le Short, même gain final (−14 LUFS avec la voix)
        mix, fond = FS.mixer(str(out / 'voix.wav'), D, B, A, M, fiche.get('bpm', 104), fond=True); ST.ecrire(mix, str(out / 'mix.wav')); ST.ecrire(fond, str(out / 'fond.wav'))
        lufs = lambda f: float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-i', str(f), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
        g = lufs(out / 'short.mp4') - lufs(out / 'mix.wav'); print('LUFS', lufs(out / 'short.mp4'), 'gain du fond', round(g, 2))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(out / 'fond.wav'), '-af', f'volume={g:.2f}dB,alimiter=limit=.84:level=false', '-t', f'{D:.3f}', '-c:a', 'aac', '-b:a', '256k', str(out / 'fond.m4a')], check=True)
