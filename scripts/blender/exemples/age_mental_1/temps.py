# Minutage de « Et si tu voyais l'ÂGE MENTAL de chacun ? » (Short du 30/12, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# A = amphi, K = chambre et cabane, U = campus avec Léa, B = bal de Mamie ; i_msg = écran du téléphone
PLANS, DEB, FIN = m.plans([(0, 'B', 'a0'), (w(0, 'voyais') + .2, 'B', 'h1'), (w(0, 'MENTAL') - .05, 'A', 'h2'), (w(0, 'chacun') - .05, 'A', 'h3'), (T[1], 'A', 'a1'), (w(1, 'goûter') - .15, 'A', 'a2'), (T[2], 'A', 'd1'), (w(2, 'six') - .1, 'A', 'd2'), (T[3], 'A', 'd3'), (w(3, 'dinosaure') - .1, 'A', 'd4'),
  (T[4], 'K', 'k1'), (w(4, 'quatre') - .1, 'K', 'k2'), (T[5], 'K', 'k3'), (w(5, 'cabane') - .1, 'K', 'k4'), (w(5, 'draps') - .1, 'K', 'k5'),
  (T[6], 'K', 'm1'), (w(6, 'dix') - .1, 'K', 'm2'), (T[7], 'K', 'm3'), (w(7, "c'est") - .05, 'K', 'm3b'), (w(7, 'Tu') - .1, 'K', 'm4'), (T[8], 'K', 'm5'), (w(8, 'Mamie') - .08, 'K', 'm6'),
  (T[9] - .05, 'U', 'u1'), (w(9, 'âge') - .1, 'U', 'u2'), (T[10], 'U', 'u3'), (w(10, 'toi') - .1, 'U', 'u4'), (w(10, 'beaucoup') - .1, 'U', 'u5'), (T[11], 'U', 'u6'), (w(11, 'Tu') - .1, 'U', 'u7'), (w(11, 'ciné') - .1, 'U', 'u8'), (T[12], 'U', 'u9'),
  (T[13], 'U', 'w1'), (w(13, 'Mamie') - .08, 'U', 'i_msg'), (w(13, 'Et') - .1, 'B', 'b1'), (w(13, 'dix') - .1, 'B', 'b2'), (w(13, 'quatre') - .1, 'B', 'b3'), (T[14] - .2, 'B', 'b4'), (w(14, 'Tu') - .08, 'B', 'b5'), (w(14, "c'est", 1) - .08, 'B', 'b6'),
  (T[15] - .15, 'B', 'c1'), (w(15, 'commence') - .05, 'B', 'c2'), (T[16], 'U', 'v1'), (w(16, 'avec') - .05, 'U', 'v2'), (w(16, 'B') - .05, 'B', 'v3'), (w(16, 'Mamie') - .1, 'B', 'v4'), (T[17], 'B', 'q1'), (w(17, 'promis') - .1, 'B', 'q2')])
images = m.images
if __name__ == '__main__': m.liste()
