# Minutage de « Et si tu connaissais la DERNIÈRE phrase que chacun te dira ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# M = l'entrée de Mamie, R = la rue en pente avec Théo, P = ton placard
PLANS, DEB, FIN = m.plans([(0, 'M', 'a0'), (.55, 'M', 'a1'), (w(0, 'DERNIÈRE') - .08, 'M', 'a2'), (w(0, 'phrase') - .06, 'M', 'a3'), (w(0, 'chacun') - .06, 'R', 'a4'),
  (T[1] - .10, 'R', 'b1'), (w(1, 'sans') - .06, 'R', 'b2'), (E[1] + .06, 'R', 'b3'), (T[2] - .08, 'R', 'c1'), (w(2, "c'est") - .06, 'R', 'c1b'), (w(2, 'Donc') - .10, 'P', 'c2'), (w(2, 'caché') - .06, 'P', 'c3'), (w(2, 'vélo') - .06, 'P', 'c4'),
  (T[3] - .08, 'M', 'd1'), (T[4] - .10, 'M', 'd2'), (w(4, 'quand') - .04, 'M', 'd3'), (T[5] - .08, 'M', 'e1'), (w(5, 'dit') - .02, 'M', 'e2'), (w(5, 'dimanche') - .06, 'M', 'e3'),
  (T[6] - .10, 'M', 'f1'), (w(6, 'Si') - .10, 'M', 'f2'), (w(6, 'elle', 1) - .10, 'M', 'f3'), (T[7] - .10, 'M', 'g1'), (T[8] - .06, 'M', 'h1'), (w(8, 'Salut') - .06, 'M', 'h2'), (E[8] + .04, 'M', 'h3'),
  (T[9] - .06, 'M', 'i1'), (w(9, 'Un') - .24, 'M', 'i2'), (w(9, 'Deux') - .08, 'M', 'i3'), (T[10] - .10, 'M', 'j1'), (w(10, 'tend') - .06, 'M', 'j2'), (w(10, 'sans') - .06, 'M', 'j3'),
  (T[11] - .10, 'M', 'k1'), (T[12] - .10, 'M', 'k2'), (T[13] - .12, 'M', 'l1'), (w(13, 'tant') - .10, 'M', 'l2'), (T[14] - .10, 'M', 'm1'), (w(14, 'Deux', 1) - .10, 'M', 'm2'), (w(14, 'pas') - .06, 'M', 'm3'),
  (T[15] - .10, 'M', 'n1'), (w(15, 'pour') - .06, 'M', 'n2'), (w(15, 'Rappelle') - .14, 'M', 'n3'), (T[16] - .10, 'M', 'o1'), (w(16, 'phrase') - .10, 'M', 'o2'),
  (T[17] - .08, 'M', 'v1'), (w(17, 'B') - .08, 'M', 'v3'), (w(17, 'encore') - .06, 'M', 'v4'), (E[17] + .16, 'M', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
