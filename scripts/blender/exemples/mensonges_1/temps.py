# Minutage de « combien de MENSONGES chacun t'a dits ? » (Short du réveillon, 9:16). minutage.json = vraies voix
# (prep_short.py) ; sans lui, durées estimées (essais d'image avant les voix).
import json, os, re, unicodedata
ICI = os.path.dirname(os.path.abspath(__file__)); FPS = 24
if os.path.exists(ICI + '/minutage.json'):
    M = json.load(open(ICI + '/minutage.json')); L = M['lines']
else:
    L, t = [], 0.0
    for sc in json.load(open(ICI + '/../../../../data/shorts-blender/mensonges_1.json'))['scenes']:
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
# S = salon (et vitrine de la bijouterie), K = cuisine des souvenirs ; les plans i… sont des inserts dessinés sur fond flou
PLANS = [(0, 'S', 'a0'), (w(0, 'Jamais') - .05, 'S', 'a0b'), (T[1], 'S', 'a1'), (w(1, 'voyais'), 'S', 'a2'), (w(1, 'MENSONGES') - .05, 'S', 'a3'), (w(1, 'chacun'), 'S', 'a4'),
  (T[2], 'S', 'b1'), (T[3], 'S', 'b2'), (w(3, 'tricoté') - .05, 'S', 'i_etiquette'), (T[4], 'S', 'b4'),
  (T[5], 'S', 'c1'), (w(5, "T'as") - .05, 'S', 'c2'), (T[6], 'S', 'c4'), (T[7], 'S', 'd1'), (w(7, 'quatre') - .08, 'S', 'd2'),
  (T[8], 'S', 'e1'), (w(8, 'depuis') - .05, 'S', 'e2'), (T[9], 'S', 'f1'), (w(9, 'ouvre') - .1, 'S', 'f2'), (T[10], 'S', 'g1'), (w(10, 'Mais') - .05, 'S', 'g2'), (T[11], 'S', 'h1'),
  (T[12], 'S', 'h2'), (w(12, 'main') - .25, 'S', 'i_bague'), (T[13], 'S', 'j1'), (T[14], 'S', 'j2'), (w(14, 'perdue') - .1, 'S', 'j3'),
  (w(15, 'Au') - .05, 'S', 'k1'), (w(15, 'une') - .1, 'S', 'i_recu'), (T[16], 'S', 'm1'), (T[17], 'K', 'n1'), (w(17, 'Je') - .06, 'K', 'n2'), (w(17, 'Tout') - .06, 'K', 'n3'),
  (T[18], 'S', 'v1'), (w(18, 'Et') - .05, 'S', 'm2'), (T[19], 'S', 'p1'), (w(19, 'A') - .05, 'S', 'p2'), (w(19, 'B') - .05, 'S', 'p3'), (T[20], 'S', 'q1')]
PLANS = [(q(t), s, n) for t, s, n in PLANS]
DEB = {n: t for t, _, n in PLANS}; FIN = {n: (PLANS[i + 1][0] if i + 1 < len(PLANS) else D) for i, (_, _, n) in enumerate(PLANS)}
def images(dec):
    """Plages d'images à rendre pour un décor."""
    pl = [(F(a), F(FIN[n]) - 1) for a, s, n in PLANS if s == dec]
    out = []
    for a, b in sorted(pl):
        if out and a <= out[-1][1] + 1: out[-1][1] = max(b, out[-1][1])
        else: out.append([a, b])
    return out
if __name__ == '__main__':
    for t, s, n in PLANS: print(f'{t:6.2f} {FIN[n] - t:5.2f} {s} {n}')
    print('durée', D, {s: sum(b - a + 1 for a, b in images(s)) for s in 'SK'})
