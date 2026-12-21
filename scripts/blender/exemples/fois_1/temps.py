# Minutage de « combien de FOIS il te reste à voir chaque personne ? » (TikTok 9:16). minutage.json = vraies voix
# (prep_short.py) ; sans lui, durées estimées (essais d'image avant les voix).
import json, os, re, unicodedata
ICI = os.path.dirname(os.path.abspath(__file__)); FPS = 24
if os.path.exists(ICI + '/minutage.json'):
    M = json.load(open(ICI + '/minutage.json')); L = M['lines']
else:
    L, t = [], 0.0
    for sc in json.load(open(ICI + '/../../../../data/shorts-blender/fois_1.json'))['scenes']:
        for l in sc['lines']:
            tx = re.sub(r'\[[^\]]*\]\s*', '', l['text']); ws = [w for w in tx.split() if re.search(r'\w', w)]; d = len(ws) / 3.5 + .2
            L.append({'who': l['who'], 'text': tx, 'start': t, 'end': t + d, 'words': [{'word': w, 'start': t + d * i / len(ws), 'end': t + d * (i + 1) / len(ws)} for i, w in enumerate(ws)]}); t += d + .06
    M = {'duration': t + .5, 'lines': L}
T = [l['start'] for l in L]; E = [l['end'] for l in L]
D = round(M['duration'] * FPS) / FPS; N = int(round(D * FPS))
F = lambda t: int(round(t * FPS)) + 1
_n = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
def w(i, mot, k=0, fin=False):
    """Instant où le mot est dit dans la réplique i (k-ième fois)."""
    r = [x for x in L[i]['words'] if _n(x['word']) == _n(mot)]
    if not r: r = [x for x in L[i]['words'] if _n(mot) in _n(x['word'])]
    assert len(r) > k, (i, mot, [x['word'] for x in L[i]['words']])
    return r[k]['end' if fin else 'start']
parle = lambda *ii: [[T[i] + .03, E[i] - .05] for i in ii]
# ---------------------------------------------------------------- découpage : (début, décor, plan)
q = lambda t: round(t * FPS) / FPS
H = E[0]   # accroche : un plan toutes les ~0,9 s
PLANS = [(0, 'M', 'a0'), (H * .27, 'G', 'a1'), (H * .52, 'G', 'a2'), (H * .77, 'G', 'a3'),
  (T[1], 'K', 'k1'), (w(1, 'Tranquille'), 'K', 'k2'), (T[2], 'K', 'k3'), (w(2, 'Va'), 'K', 'k4'), (T[3], 'K', 'k5'),
  (T[4], 'G', 'g1'), (w(4, 'Léa'), 'G', 'g2'), (w(4, 'Au'), 'G', 'g3'), (w(4, 'deux') - .08, 'G', 'g4'),
  (T[5], 'G', 'g5'), (w(5, 'ce') - .05, 'G', 'g5b'), (w(5, 'Mon'), 'G', 'g6'), (w(5, 'Tu'), 'G', 'g7'), (T[6], 'G', 'g8'),
  (T[7], 'G', 'g9'), (w(7, 'Et'), 'G', 'g9b'), (w(7, "t'appelle"), 'G', 'ph1'), (w(7, 'un', 1), 'G', 'g10'), (T[8], 'G', 'ph2'), (w(8, "J'ai"), 'M', 'm0'), (w(8, 'Mais'), 'G', 'ph3'),
  (T[9], 'G', 'g11'), (w(9, 'cours'), 'M', 'm1'), (T[10], 'M', 'm2'), (T[11], 'M', 'm3'), (w(11, 'Mais'), 'M', 'm4'),
  (T[12], 'M', 'm5'), (w(12, 'Ce'), 'M', 'm6'), (w(12, "C'est"), 'M', 'm7'), (w(12, 'TOI'), 'M', 'm8'), (T[13], 'M', 'm9'),
  (T[14], 'M', 'm10'), (T[15], 'M', 'm13'), (T[16], 'M', 'm13b'), (w(16, 'ris') - .1, 'M', 'm13c'), (w(16, 'Dix-sept') - .05, 'M', 'ph4'), (w(16, 'Elle'), 'M', 'm13d'), (w(16, 'Ta'), 'M', 'ph5'), (w(16, 'La'), 'G', 'g12'), (w(16, 'lèves') - .3, 'M', 'm14'), (T[17], 'M', 'm14b'), (w(17, 'Tu', 1), 'M', 'm14c'), (T[18], 'M', 'm15c'), (w(18, 'Léa'), 'G', 'g14'), (w(18, 'Et'), 'M', 'm15'),
  (T[19], 'M', 'm15b'), (w(19, 'A') - .05, 'M', 'm16'), (w(19, 'B') - .05, 'G', 'g13'), (T[20], 'M', 'm17')]
PLANS = [(q(t), s, n) for t, s, n in PLANS]
DEB = {n: t for t, _, n in PLANS}; FIN = {n: (PLANS[i + 1][0] if i + 1 < len(PLANS) else D) for i, (_, _, n) in enumerate(PLANS)}
APPEL = [(DEB[n], FIN[n]) for n in ('ph1', 'ph2', 'ph3')]   # Mamie est aussi rendue (décor M) pour l'écran du téléphone
def images(dec):
    """Plages d'images à rendre pour un décor."""
    pl = [(F(a), F(FIN[n]) - 1) for a, s, n in PLANS if s == dec] + ([(F(a), F(b) - 1) for a, b in APPEL] if dec == 'M' else [])
    out = []
    for a, b in sorted(pl):
        if out and a <= out[-1][1] + 1: out[-1][1] = max(b, out[-1][1])
        else: out.append([a, b])
    return out
if __name__ == '__main__':
    for t, s, n in PLANS: print(f'{t:6.2f} {FIN[n] - t:5.2f} {s} {n}')
    print('durée', D, {s: sum(b - a + 1 for a, b in images(s)) for s in 'KGM'})
