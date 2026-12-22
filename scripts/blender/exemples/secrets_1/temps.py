# Minutage de « le plus gros SECRET de chaque personne » (Short du 25/12, 9:16). minutage.json vient de 1_assembler.py.
import json, os, re, unicodedata
ICI = os.path.dirname(os.path.abspath(__file__)); FPS = 24
M = json.load(open(ICI + '/minutage.json')); L = M['lines']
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
# A = amphi, C = cuisine de coloc, M = salon de Mamie, N = campus sous la neige
PLANS = [(0, 'A', 'a0'), (w(0, 'tu') - .05, 'A', 'a0b'), (T[1], 'A', 'a1'), (w(1, 'voyais') + .1, 'A', 'a2'), (w(1, 'gros'), 'A', 'a3'), (w(1, 'chaque') - .05, 'A', 'a4'),
  (T[2], 'A', 'b1'), (w(2, 'vraiment') - .05, 'A', 'b2'), (T[3], 'A', 'b3'), (w(3, 'Tout') - .05, 'A', 'b4'),
  (T[4], 'C', 'c1'), (T[5], 'C', 'c2'), (w(5, 'yaourts') - .3, 'C', 'c3'), (T[6], 'C', 'c4'), (T[7], 'M', 'm1'), (w(7, 'gagnante') - .25, 'M', 'm2'),
  (T[8], 'N', 'n1'), (w(8, 'ta') - .05, 'N', 'n2'), (w(8, 'clignote') - .1, 'N', 'n3'), (T[9], 'N', 'n4'), (w(9, 'Elle') - .1, 'N', 'n5'),
  (T[10], 'N', 'n6'), (w(10, 'secrets') + .1, 'N', 'n7'), (w(10, 'Et') - .05, 'N', 'n8'), (w(10, 'jamais') - .1, 'N', 'n9'), (T[11], 'N', 'p1'), (w(11, 'tu') - .1, 'N', 'p2'),
  (T[12], 'N', 'q1'), (w(12, 'A') - .05, 'N', 'q2'), (w(12, 'B') - .05, 'N', 'q3'), (T[13], 'N', 'r1')]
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
    print('durée', D, {s: sum(b - a + 1 for a, b in images(s)) for s in 'ACMN'})
