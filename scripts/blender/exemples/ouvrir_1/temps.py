# Minutage de « Et si ton PÈRE t'appelait pour te dire de ne PAS lui ouvrir ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
CLIC = E[5] + .10   # l'interrupteur : après, tout est noir
# M = l'entrée, un seul décor ; i_… = ton téléphone par-dessus
PLANS, DEB, FIN = m.plans([(0, 'M', 'i_a'), (.80, 'M', 'a1'), (w(0, 'dire') - .06, 'M', 'a2'), (w(0, 'ouvrir') - .10, 'M', 'a3'),
  (T[1] - .10, 'M', 'i_b'), (w(1, 'Je') - .06, 'M', 'b2'), (w(1, 'ma') - .04, 'M', 'b3'), (E[1] + .06, 'M', 'c1'), (w(2, "J'ai") - .06, 'M', 'c2'),
  (T[3] - .08, 'M', 'd1'), (w(3, 'Même', 1) - .06, 'M', 'i_d'), (w(3, 'Même', 2) - .06, 'M', 'd3'), (T[4] - .10, 'M', 'e1'), (T[5] - .08, 'M', 'f1'), (w(5, 'Éteins') - .08, 'M', 'f2'), (CLIC + .16, 'M', 'f3'),
  (T[6] - .08, 'M', 'g1'), (w(6, 'Tu') - .08, 'M', 'g2'), (T[7] - .08, 'M', 'h1'), (T[8] - .12, 'M', 'i1'), (w(8, "J'ai") - .06, 'M', 'i2'), (E[8] - .02, 'M', 'i_c'),
  (T[9] - .06, 'M', 'j1'), (w(9, 'Une', 0) - .08, 'M', 'j2'), (w(9, 'Que') - .08, 'M', 'j3'), (T[10] - .10, 'M', 'k1'), (w(10, "s'appelait") - .06, 'M', 'k2'),
  (T[11] - .08, 'M', 'l1'), (T[12] - .08, 'M', 'i_m'), (E[12] + .08, 'M', 'm2'), (T[13] - .10, 'M', 'n1'), (w(13, 'Et') - .10, 'M', 'n2'), (w(13, 'sec') - .22, 'M', 'n3'),
  (T[14] - .10, 'M', 'o1'), (T[15] - .08, 'M', 'p1'), (w(15, 'Il') - .06, 'M', 'p2'), (E[15] + .04, 'M', 'p3'),
  (T[16] - .06, 'M', 'q1'), (w(16, 'à') - .06, 'M', 'q2'), (w(16, 'pour') - .06, 'M', 'q3'), (T[17] - .08, 'M', 'v1'), (w(17, 'B') - .08, 'M', 'v3'), (E[17] + .10, 'M', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
