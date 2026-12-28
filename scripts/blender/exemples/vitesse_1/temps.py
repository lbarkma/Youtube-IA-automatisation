# Minutage de « Et si tu choisissais ta VITESSE chaque matin ? » (Short du 28/12, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# B = boulangerie, A = amphi (partiel), G = gymnase
PLANS, DEB, FIN = m.plans([(0, 'B', 'a0'), (w(0, 'moi') - .1, 'B', 'a1'), (T[1], 'B', 'h1'), (w(1, 'vitesse') - .1, 'B', 'h2'), (w(1, 'chaque') - .05, 'B', 'h3'), (T[2], 'B', 't1'), (w(2, 'turbo') - .1, 'B', 't2'),
  (T[3], 'B', 'b1'), (w(3, 'rendu') - .1, 'B', 'b2'), (w(3, 'parti') - .1, 'B', 'b3'), (w(3, 'Mais') - .1, 'B', 'b4'),
  (T[4], 'A', 'c1'), (w(4, 'tu') - .1, 'A', 'c2'), (w(4, 'maximale') - .1, 'A', 'c3'), (T[5], 'A', 'd1'), (w(5, 'Il') - .1, 'A', 'd2'), (T[6], 'A', 'e1'), (w(6, 'deux') - .1, 'A', 'e2'), (T[7], 'A', 'f1'), (w(7, 'fume') - .1, 'A', 'f2'), (w(7, 'tellement') - .15, 'A', 'f3'),
  (T[8], 'G', 'g1'), (w(8, 'traverses') - .15, 'G', 'g2'), (w(8, 'en') - .1, 'G', 'g3'), (T[9], 'G', 'i1'), (w(9, 'Mais') - .1, 'G', 'i2'), (T[10], 'G', 'j1'), (w(10, 'moi') - .1, 'G', 'j2'), (w(10, 'vitesse') - .1, 'G', 'j3'),
  (T[11], 'G', 'k1'), (w(11, 'avances') - .1, 'G', 'k2'), (w(11, 'au') - .05, 'G', 'k3'), (T[12], 'G', 'l1'), (w(12, 'rends-moi') - .1, 'G', 'l2'), (w(12, 'ma') - .1, 'G', 'l3'),
  (T[13], 'G', 'v1'), (w(13, 'vitesse') - .05, 'G', 'v2'), (w(13, 'B') - .05, 'G', 'v3'), (w(13, 'celle') - .05, 'G', 'v4'), (w(13, 'Dis-le') - .05, 'G', 'v5')])
images = m.images
if __name__ == '__main__': m.liste()
