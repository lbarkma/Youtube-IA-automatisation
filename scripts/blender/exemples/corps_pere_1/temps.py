# Minutage de « Et si tu te réveillais dans le corps de ton PÈRE ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# M = la salle de bains au miroir et la chambre à 4 h 30, E = l'entrepôt et sa salle de pause, S = le salon le soir
PLANS, DEB, FIN = m.plans([(0, 'M', 'a0'), (w(0, 'dans') - .04, 'M', 'a1'), (w(0, 'le', 1) - .06, 'S', 'a2'), (w(0, 'traité') - .02, 'S', 'a3'),
  (T[1] - .08, 'M', 'b1'), (w(1, 'réveil') - .06, 'M', 'b2'), (T[2] - .10, 'M', 'c1'), (w(2, "C'est") - .06, 'M', 'c2'),
  (T[3] - .08, 'M', 'd1'), (w(3, 'liste') - .10, 'M', 'd2'), (w(3, 'Et') - .06, 'M', 'd3'), (w(3, 'Le') - .06, 'M', 'd4'),
  (T[4] - .14, 'E', 'e1'), (T[5] - .06, 'E', 'f1'), (w(5, "T'es") - .06, 'E', 'f2'), (w(5, 'rien') - .06, 'E', 'f3'),
  (T[6] - .08, 'E', 'g1'), (w(6, 'Tu', 1) - .06, 'E', 'g2'), (T[7] - .08, 'E', 'h1'), (w(7, 'La') - .06, 'E', 'h2'),
  (T[8] - .12, 'E', 'i1'), (w(8, 'repenses') + .38, 'M', 'i2'), (T[9] - .06, 'E', 'j1'),
  (T[10] - .20, 'E', 'k1'), (w(10, 'manger') - .04, 'E', 'k2'), (w(10, 'Dans') - .04, 'E', 'k3'), (w(10, 'une') - .10, 'E', 'k4'),
  (T[11] - .14, 'S', 'l1'), (w(11, 'Tu') - .04, 'S', 'l2'), (w(11, 'enfin') + .10, 'S', 'l3'), (w(11, 'Et') - .06, 'S', 'l4'), (w(11, "quelqu'un") - .10, 'S', 'l5'), (w(11, 'Toi') - .08, 'S', 'l6'),
  (T[12] - .08, 'S', 'm1'), (w(12, "T'as") - .05, 'S', 'm2'), (T[13] - .06, 'S', 'n1'), (w(13, 'Et') - .08, 'S', 'n2'),
  (T[14] - .10, 'S', 'o1'), (w(14, 'comme') - .04, 'S', 'o2'), (w(14, "qu'un") - .04, 'S', 'o3'),
  (T[15] - .16, 'S', 'p1'), (w(15, 'Il', 1) - .08, 'S', 'p2'), (T[16] - .10, 'S', 'q1'), (E[16] + .04, 'S', 'q2'),
  (T[17] - .08, 'S', 'r1'), (w(17, 'porte') - .10, 'S', 'r2'), (T[18] - .14, 'S', 's1'), (w(18, 'Quatre') - .06, 'S', 's2'), (w(18, 'Tout') - .06, 'S', 's3'),
  (T[19] - .12, 'S', 't1'), (w(19, 'il') - .06, 'S', 't2'), (E[19] + .10, 'S', 't3'),
  (T[20] - .10, 'S', 'v1'), (w(20, 'B') - .06, 'S', 'v2'), (E[20] + .02, 'S', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
