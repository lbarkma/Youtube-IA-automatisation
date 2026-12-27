# Minutage de « Et si tu voyais combien de SOUVENIRS de toi il reste à ton PAPI ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# S = le salon de Papi, P = le même, porte ouverte sur Léa, G = l'étang du souvenir (été)
PLANS, DEB, FIN = m.plans([(0, 'S', 'a0'), (.56, 'S', 'a1'), (w(0, 'SOUVENIRS') - .1, 'S', 'a2'), (w(0, 'reste') - .1, 'S', 'a3'), (w(0, 'PAPI') - .1, 'S', 'a4'),
  (T[1] - .04, 'S', 'b1'), (w(1, 'mille') - .1, 'S', 'b2'), (T[2] - .04, 'S', 'c1'), (w(2, 'nos') - .1, 'S', 'c2'), (T[3] - .06, 'S', 'c3'), (E[3] + .02, 'S', 'c4'),
  (T[4] - .04, 'S', 'd1'), (w(4, 'reste') - .1, 'S', 'd2'), (T[5] - .06, 'S', 'e1'), (w(5, "C'est") - .06, 'S', 'e2'), (w(5, 'pain') + .06, 'S', 'e3'), (T[6] - .1, 'S', 'f1'), (T[7] - .06, 'S', 'g1'),
  (T[8] - .1, 'S', 'h1'), (w(8, "l'album") - .1, 'S', 'h2'), (w(8, 'vélo') - .1, 'G', 'h3'), (w(8, "L'étang") - .08, 'G', 'h4'), (w(8, 'grand') - .08, 'G', 'h5'),
  (T[9] - .06, 'S', 'i1'), (w(9, 'grenouille') - .1, 'G', 'i2'), (T[10] - .06, 'S', 'j1'), (w(10, 'Cinquante') - .06, 'S', 'j2'), (w(10, 'Cent') - .06, 'S', 'j3'),
  (T[11] - .1, 'S', 'k1'), (w(11, 'ne') - .2, 'S', 'k2'), (w(11, 'attendait') - .1, 'S', 'k3'), (w(11, 'raconter') - .3, 'S', 'k4'),
  (T[12] - .06, 'S', 'l1'), (w(12, "n'a") - .2, 'S', 'l2'), (T[13] - .08, 'P', 'm1'), (w(13, "J'ai") - .08, 'P', 'm2'), (E[13] - .1, 'P', 'm3'),
  (w(14, 'regardes') - .2, 'P', 'n1'), (w(14, "l'heure") - .04, 'P', 'n0'), (w(14, 'son') - .1, 'P', 'n2'), (w(14, 'Cinquante') - .08, 'P', 'n3'), (w(14, 'Vingt') - .08, 'P', 'n4'),
  (T[15] - .08, 'P', 'o1'), (w(15, 'Demain') - .08, 'P', 'o2'), (E[15] - .55, 'P', 'o3'),
  (T[16] - .08, 'P', 'p1'), (w(16, 'plus') - .1, 'G', 'p2'), (T[17] - .06, 'S', 'v1'), (w(17, 'B') - .08, 'P', 'v2'), (E[17] + .20, 'S', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
