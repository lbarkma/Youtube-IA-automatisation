# Minutage de « Et si tu n'avais que CENT mots par jour ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
mots = lambda i: [x['start'] for x in L[i]['words'] if re.search(r'\w', x['word'])]   # instants des mots que TU dis : le compteur baisse d'un à chacun
assert [len(mots(i)) for i in (1, 6, 8)] == [9, 3, 15], 'le compte de mots ne tombe plus juste'
def decompte(i, depuis): return [(t + .04, str(depuis - k - 1)) for k, t in enumerate(mots(i))]
# C = le campus avec Théo, F = le fast-food, G = la place de la gare, Q = le quai, H = la chambre de Papa ; i_… = ton téléphone
PLANS, DEB, FIN = m.plans([(0, 'C', 'a0'), (w(0, 'CENT') - .06, 'C', 'a2'), (T[1] - .10, 'C', 'b1'), (w(1, 'Alors') - .06, 'C', 'b2'), (w(1, 'match') - .06, 'C', 'b3'),
  (T[2] - .08, 'C', 'c1'), (w(2, 'zéro') - .20, 'C', 'c2'), (w(2, 'Même') - .10, 'C', 'i_m'), (T[3] - .10, 'F', 'd1'), (w(3, 'nulle') - .04, 'F', 'd2'), (T[4] - .10, 'F', 'e1'), (w(4, 'frites') - .10, 'F', 'e3'),
  (T[5] - .12, 'G', 'f1'), (w(5, 'Tu') - .10, 'G', 'f2'), (T[6] - .10, 'G', 'g1'), (T[7] - .12, 'G', 'h1'), (w(7, "l'hôpital") - .08, 'G', 'h2'), (T[8] - .10, 'G', 'i1'), (w(8, 'Juste') - .08, 'G', 'i2'), (w(8, "C'est") - .08, 'G', 'i3'), (E[8] + .04, 'G', 'i4'),
  (T[9] - .06, 'Q', 'j1'), (T[10] - .14, 'Q', 'k1'), (w(10, 'Sauf') - .10, 'Q', 'k2'), (E[10] - .10, 'Q', 'k3'), (T[11] - .06, 'Q', 'l1'), (w(11, "C'est") - .10, 'Q', 'i_p'),
  (T[12] - .10, 'H', 'm1'), (w(12, 'Je') - .10, 'H', 'm2'), (w(12, 'avant') - .10, 'H', 'm3'), (T[13] - .10, 'Q', 'n1'), (w(13, "L'infirmière") - .10, 'H', 'n2'), (w(13, 'prendre') - .08, 'H', 'n3'),
  (T[14] - .10, 'Q', 'o1'), (w(14, 'trois') - .08, 'Q', 'o2'), (w(14, 'ce') - .08, 'H', 'o3'), (T[15] - .10, 'H', 'v1'), (w(15, 'B') - .10, 'Q', 'v3'), (E[15] + .10, 'Q', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
