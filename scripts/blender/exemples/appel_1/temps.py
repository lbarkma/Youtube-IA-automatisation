# Minutage de « Et si tu voyais depuis combien de JOURS chacun attend ton appel ? » (Short du 31/12, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# P = cuisine de Papa, U = campus le soir (Théo), S = fête de Léa, G = gare ; i_… = écran du téléphone par-dessus le décor flou
PLANS, DEB, FIN = m.plans([(0, 'P', 'a0'), (.72, 'P', 'a1'), (w(0, 'JOURS') - .05, 'S', 'a2'), (w(0, 'attend') - .02, 'U', 'a3'),
  (T[1], 'U', 't1'), (w(1, 'zéro') - .12, 'U', 't2'), (T[2], 'U', 't3'), (w(2, 'pigeon') - .12, 'U', 't4'), (w(2, 'ressemble') - .1, 'U', 't5'),
  (T[3], 'S', 'l1'), (w(3, 'trois') - .1, 'S', 'l2'), (w(3, "l'appelles") - .08, 'U', 'l3'), (T[4], 'U', 'i_lea'), (w(4, 'Ce') - .1, 'S', 'l4'), (w(4, 'Nouvel') - .1, 'S', 'l5'), (w(4, 'Tu') - .1, 'S', 'l6'), (w(4, 'avec') - .05, 'S', 'l7'), (T[5], 'U', 'h1'),
  (T[6] - .1, 'G', 'g0'), (w(6, 'téléphone') - .1, 'G', 'i_liste'), (w(6, 'aussi') - .05, 'G', 'i_papa'), (w(6, 'cent') - .05, 'P', 'p1'), (T[7], 'G', 'h2'), (w(7, 'furieux') - .08, 'G', 'h3'), (E[7] + .12, 'G', 'i_sonne'),
  (T[8] - .12, 'P', 'p2'), (w(8, "T'as") - .06, 'P', 'p3'), (w(8, "T'as", 1) - .06, 'P', 'p4'), (T[9], 'G', 'h4'), (w(9, 'Pourquoi') - .08, 'G', 'h5'), (w(9, 'jamais') - .05, 'P', 'p5'), (w(10, 'Je') - .1, 'P', 'p6'), (E[10] + .06, 'G', 'h6'),
  (T[11] - .1, 'G', 'h7'), (w(11, 'Chaque') - .06, 'P', 's1'), (w(11, 'il') - .06, 'P', 's2'), (w(11, 'ton') - .06, 'P', 'i_grand'), (w(11, 'prénom', fin=True) + .02, 'P', 's3'), (T[12] - .15, 'P', 'd1'), (w(12, 'Deux') - .1, 'P', 'd2'), (E[12] + .25, 'P', 'd3'),
  (T[13] - .1, 'G', 'h8'), (T[14] - .08, 'P', 'p7'), (w(14, "C'est") - .1, 'P', 'p8'), (E[14] + .12, 'P', 'p9'), (T[15], 'G', 'g1'), (w(15, 'pour') - .05, 'G', 'g2'), (w(15, 'dix') - .1, 'G', 'g3'), (w(15, 'Et') - .06, 'G', 'g4'), (w(15, 'Léa') - .08, 'G', 'g5'),
  (T[16], 'G', 'v0'), (w(16, 'dans') - .02, 'P', 'v1'), (w(16, 'B') - .05, 'G', 'v2'), (w(16, 'Léa') - .1, 'P', 'v3'), (T[17], 'P', 'q1'), (w(17, 'ce') - .05, 'P', 'q2')])
# ce que montre l'écran pendant un appel : le décor de l'autre est rendu aussi à ce moment-là
ECRANS = {'i_lea': 'S'}
def images(dec):
    pl = [[F(a), F(FIN[n]) - 1] for a, s, n in PLANS if s == dec or ECRANS.get(n) == dec]; out = []
    for a, b in sorted(pl):
        if out and a <= out[-1][1] + 1: out[-1][1] = max(b, out[-1][1])
        else: out.append([a, b])
    return out
if __name__ == '__main__':
    for t, s, n in PLANS: print(f'{t:6.2f} {FIN[n] - t:5.2f} {s} {n}')
    print('durée', D, {s: images(s) for s in 'PUSG'}, sum(b - a + 1 for s in 'PUSG' for a, b in images(s)))
