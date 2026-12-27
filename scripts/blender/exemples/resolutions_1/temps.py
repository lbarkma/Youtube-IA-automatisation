# Minutage de « Et si chaque RÉSOLUTION du Nouvel An devenait OBLIGATOIRE ? » (Short du 31/12, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# F = réveillon dans la salle des fêtes, A = amphi, S = salon de Maman
PLANS, DEB, FIN = m.plans([(0, 'F', 'a0'), (w(0, 'RÉSOLUTION') - .1, 'F', 'h1'), (w(0, 'Nouvel') - .1, 'F', 'h2'), (w(0, 'OBLIGATOIRE') - .1, 'F', 'h3'), (T[1], 'F', 'a1'), (w(1, 'gâteau') - .1, 'F', 'a2'), (T[2], 'F', 'b1'), (w(2, 'plus') - .1, 'F', 'b2'), (T[3], 'F', 'b3'), (w(3, 'pour') - .1, 'F', 'b4'),
  (T[4], 'A', 'c1'), (w(4, 'crier') - .1, 'A', 'c2'), (T[5], 'A', 'c3'), (w(5, 'vos') - .1, 'A', 'c4'), (T[6], 'S', 'd1'), (w(6, 'tous') - .1, 'S', 'd2'), (T[7], 'S', 'd3'), (w(7, 'courir') - .1, 'S', 'd4'),
  (T[8], 'F', 'e1'), (w(8, 'toujours') - .1, 'F', 'e2'), (T[9], 'F', 'e3'), (w(9, 'deux') - .1, 'F', 'e4'), (w(9, 'Oh') - .1, 'F', 'e5'), (T[10], 'F', 'f1'), (w(10, 'jamais') - .1, 'F', 'f2'), (T[11], 'F', 'f3'), (w(11, 'console') - .2, 'F', 'f4'), (T[12], 'F', 'f5'), (w(12, 'arrêtez') - .1, 'F', 'f6'),
  (T[13], 'S', 'g1'), (w(13, 'aide-moi') - .1, 'S', 'g2'), (T[14], 'F', 'i1'), (w(14, 'effacer') - .1, 'F', 'i2'), (w(14, 'seule') - .1, 'F', 'i3'), (T[15], 'S', 'v1'), (w(15, 'B') - .05, 'F', 'v2'), (T[16], 'F', 'q1'), (w(16, "c'est") - .1, 'F', 'q2')])
images = m.images
if __name__ == '__main__': m.liste()
