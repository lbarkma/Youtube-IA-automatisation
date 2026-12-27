# Minutage de « Et si tu voyais combien de FOIS ta petite sœur te demandera encore de JOUER ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# H = la chambre du héros (jour), C = la chambre de la petite sœur (cabane, soir), E = l'entrée de la maison, porte ouverte
PLANS, DEB, FIN = m.plans([(0, 'C', 'a0'), (.58, 'C', 'a1'), (w(0, 'petite') - .15, 'C', 'a2'), (w(0, 'encore') - .1, 'C', 'a3'),
  (T[1] - .06, 'H', 'b1'), (w(1, 'trois') - .1, 'H', 'b2'), (T[2] - .04, 'H', 'c1'), (T[3] - .04, 'H', 'c2'), (w(3, 'révise') - .08, 'H', 'c3'),
  (T[4] - .06, 'H', 'd1'), (T[5] - .06, 'H', 'd2'), (T[6] - .04, 'H', 'd3'), (T[7] - .06, 'H', 'e1'), (w(7, 'Et') - .1, 'H', 'e2'), (w(7, 'plus') - .1, 'H', 'e3'),
  (T[8] - .1, 'C', 'f1'), (w(8, 'Elle') - .1, 'C', 'f2'), (w(8, 'vieux') - .1, 'C', 'f3'), (T[9] - .06, 'C', 'g1'), (w(9, 'jamais') - .1, 'C', 'g2'),
  (T[10] - .06, 'C', 'h1'), (w(10, 'UN') - .08, 'C', 'h2'), (T[11] - .06, 'C', 'h3'), (w(11, 'On') - .08, 'C', 'h4'),
  (T[12] - .06, 'C', 'k1'), (w(12, "C'est") - .08, 'E', 'k2'), (w(12, 'avec') - .08, 'E', 'k3'), (T[13] - .06, 'E', 'k4'), (w(13, 'Un') - .1, 'E', 'k5'), (w(13, 'Tu') - .1, 'E', 'k6'),
  (T[14] - .12, 'E', 'l1'), (w(14, 'On') - .1, 'E', 'l2'), (E[14] + .04, 'E', 'l3'), (T[15] - .06, 'E', 'm1'), (w(15, 'toujours') - .1, 'E', 'm2'),
  (T[16] - .06, 'C', 'v1'), (w(16, 'jouer') - .08, 'C', 'v2'), (w(16, 'B') - .08, 'E', 'v3'), (E[16] + .20, 'C', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
