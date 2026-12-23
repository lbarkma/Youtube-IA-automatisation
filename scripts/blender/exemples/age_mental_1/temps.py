# Minutage de « Et si tu voyais l'ÂGE MENTAL de chacun ? » (Short du 30/12, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# A = amphi, K = chambre et cabane, U = campus avec Léa, B = bal de Mamie
PLANS, DEB, FIN = m.plans([(0, 'A', 'a0'), (w(0, 'voyais') + .2, 'A', 'h1'), (w(0, 'MENTAL') - .1, 'A', 'h2'), (w(0, 'chacun') - .1, 'A', 'h3'), (T[1], 'A', 'a1'), (w(1, 'goûter') - .15, 'A', 'a2'), (T[2], 'A', 'd1'), (w(2, 'six') - .1, 'A', 'd2'), (T[3], 'A', 'd3'), (w(3, 'dinosaure') - .1, 'A', 'd4'),
  (T[4], 'K', 'k1'), (w(4, 'quatre') - .1, 'K', 'k2'), (T[5], 'K', 'k3'), (w(5, 'cabane') - .1, 'K', 'k4'), (w(5, 'draps') - .1, 'K', 'k5'), (T[6], 'K', 's1'), (w(6, 'quarante') - .1, 'K', 's2'), (T[7], 'K', 's3'), (w(7, 'loyer') - .1, 'K', 's4'),
  (T[8], 'K', 'm1'), (w(8, 'dix') - .1, 'K', 'm2'), (T[9], 'K', 'm3'), (w(9, "M'attends") - .1, 'K', 'm4'), (T[10], 'U', 'u1'), (w(10, 'âge') - .1, 'U', 'u2'), (T[11], 'U', 'u3'), (w(11, 'toi') - .1, 'U', 'u4'), (w(11, 'beaucoup') - .1, 'U', 'u5'), (T[12], 'U', 'u6'), (w(12, 'Tu') - .1, 'U', 'u7'), (w(12, 'ciné') - .1, 'U', 'u8'),
  (T[13], 'B', 'b0'), (w(13, 'Mamie') - .1, 'B', 'b1'), (w(13, 'dix') - .1, 'B', 'b2'), (w(13, 'quatre') - .1, 'B', 'b3'), (T[14], 'B', 'b4'), (w(14, 'danser') - .1, 'B', 'b5'), (T[15], 'U', 'v1'), (w(15, 'Léa') - .1, 'U', 'v2'), (w(15, 'B') - .05, 'B', 'v3'), (w(15, 'Mamie') - .1, 'B', 'v4'), (T[16], 'B', 'q1'), (w(16, "c'est") - .1, 'B', 'q2')])
images = m.images
if __name__ == '__main__': m.liste()
