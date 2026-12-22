# Minutage de « Et si ta CRUSH ressentait TOUT ce que tu ressens ? » (Short du 26/12, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# A = amphi, K = cantine, X = marché de Noël
PLANS, DEB, FIN = m.plans([(0, 'A', 'a0'), (w(0, 'Qui') - .05, 'A', 'a0b'), (T[1], 'A', 'a1'), (w(1, 'crush') - .1, 'A', 'a2'), (w(1, 'tout') - .05, 'A', 'a3'), (w(1, 'tu') - .05, 'A', 'a4'),
  (T[2], 'A', 'b1'), (T[3], 'A', 'b2'), (w(3, 'faim') - .1, 'A', 'b3'),
  (T[4], 'K', 'k1'), (w(4, 'croques') - .1, 'K', 'k2'), (T[5], 'K', 'k3'), (w(5, "l'eau") - .25, 'K', 'k4'), (T[6], 'K', 'k5'), (w(6, 'et') - .05, 'K', 'k6'),
  (T[7], 'X', 'x1'), (w(7, "s'emballe") - .1, 'X', 'x2'), (w(7, 'regarde') - .15, 'X', 'x3'), (T[8], 'X', 'x4'), (w(8, "J'ai") - .05, 'X', 'x5'),
  (T[9], 'X', 'x6'), (w(9, 'ressens') - .1, 'X', 'x7'), (T[10], 'X', 'x8'), (w(10, 'surprise') - .15, 'X', 'x9'), (w(10, 'dans') - .1, 'X', 'x10'),
  (T[11], 'X', 'y1'), (w(11, 'B') - .05, 'X', 'y2'), (w(11, 'Dis-le') - .05, 'X', 'y3')])
images = m.images
if __name__ == '__main__': m.liste()
