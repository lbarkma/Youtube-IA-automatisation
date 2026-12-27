# Minutage du TikTok « Papi » en version longue (une vraie histoire, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# S = le salon de Papi, P = le même, porte ouverte sur la neige, G = l'étang du souvenir (été). I = page d'album (ecrans.py), posée par 5_final.py : rien à rendre.
PLANS, DEB, FIN = m.plans([(0, 'S', 'a0'), (.56, 'S', 'a1'), (w(0, 'SOUVENIRS') - .1, 'S', 'a2'), (w(0, 'reste') - .1, 'S', 'a3'), (w(0, 'PAPI') - .1, 'S', 'a4'),
  (T[1] - .04, 'S', 'b1'), (w(1, 'Son') - .06, 'S', 'b2'), (w(1, "s'en") - .15, 'S', 'b3'),
  (T[2] - .1, 'S', 'c1'), (w(2, 'raconte') - .1, 'S', 'c2'),
  (T[3] - .06, 'G', 'd1'), (w(3, 'Ton') - .06, 'G', 'd2'), (w(3, 'vélo') - .06, 'G', 'd3'), (w(3, 'et') - .06, 'G', 'd4'), (E[3] + .02, 'G', 'd5'),
  (T[4] - .06, 'S', 'e1'), (w(4, 'mot') - .1, 'S', 'e2'), (w(4, 'cache') - .16, 'S', 'e3'),
  (T[5] - .06, 'S', 'f1'), (w(5, 'son') - .1, 'S', 'f2'), (w(5, 'Six') - .06, 'S', 'f3'), (w(5, 'Cent') - .06, 'S', 'f4'), (w(5, 'Dix') - .06, 'S', 'f5'),
  (T[6] - .1, 'S', 'g1'), (w(6, "C'est") - .1, 'S', 'g2'), (w(6, 'Plus') - .08, 'S', 'g3'), (w(6, 'plus', 1) - .08, 'S', 'g4'),
  (T[7] - .06, 'S', 'h1'), (T[8] - .04, 'S', 'h2'), (w(8, "J'en") - .06, 'S', 'h3'), (w(8, 'histoires') - .06, 'S', 'h4'), (E[8] + .10, 'S', 'h5'),
  (T[9] - .06, 'P', 'i1'), (w(9, 'porte') - .08, 'S', 'i2'), (w(9, 'ne') - .14, 'S', 'i3'), (w(9, 'Pour') - .06, 'P', 'i4'),
  (T[10] - .06, 'S', 'j1'), (w(10, 'ressort') - .16, 'S', 'j2'), (E[10] + .16, 'S', 'j3'),
  (T[11] - .1, 'P', 'k1'), (w(11, 'tu') - .1, 'P', 'k2'), (w(11, 'Au') - .08, 'P', 'k3'), (w(11, 'un') - .06, 'P', 'k4'),
  (T[12] - .08, 'P', 'l1'), (w(12, "C'est") - .1, 'P', 'l2'), (E[12] + .06, 'P', 'l3'), (T[13] - .06, 'P', 'm1'), (w(13, "c'est") - .1, 'P', 'm2'),
  (T[14] - .08, 'P', 'n1'), (w(14, 'petit') - .1, 'P', 'n2'), (w(14, "S'il") - .08, 'P', 'n3'), (w(14, 'vous') - .08, 'P', 'n4'),
  (T[15] - .1, 'S', 'o1'), (w(15, 'Sous') - .08, 'I', 'o2'), (T[16] - .1, 'I', 'o3'),
  (T[17] - .1, 'S', 'p1'), (w(17, 'Tu') - .08, 'S', 'p2'), (w(17, 'ses') - .06, 'I', 'p3'), (w(17, 'Il', 1) - .1, 'S', 'p4'),
  (T[18] - .12, 'I', 'q1'), (T[19] - .08, 'I', 'q2'), (w(19, 'Voila') - .06, 'S', 'q3'), (w(19, 'il', 1) - .06, 'I', 'q4'), (E[19] + .02, 'S', 'q5'),
  (T[20] - .1, 'S', 'r1'), (w(20, "l'étang") - .1, 'S', 'r2'), (w(20, 'Le') - .06, 'G', 'r3'), (w(20, 'et') - .08, 'S', 'r4'), (w(20, 'plouf') - .08, 'G', 'r5'),
  (T[21] - .04, 'S', 's1'), (w(21, 'Vous') - .08, 'S', 's2'), (w(21, 'Vous', 1) - .08, 'S', 's3'),
  (T[22] - .14, 'S', 't1'), (w(22, 'Le') - .1, 'S', 't2'), (E[22] + .06, 'S', 't3'),
  (T[23] - .08, 'S', 'u1'), (w(23, 'souvenir') - .1, 'S', 'u2'), (w(23, 'raconterais') - .1, 'S', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
