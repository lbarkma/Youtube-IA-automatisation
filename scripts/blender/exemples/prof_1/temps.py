# Minutage de « Et si tu voyais combien de MERCIS ton PROF a reçus dans sa vie ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# A = la classe le soir du pot de départ, B = la même pendant le cours, C = la chambre de Léa
PLANS, DEB, FIN = m.plans([(0, 'A', 'a0'), (.58, 'A', 'a1'), (w(0, 'MERCIS') - .06, 'A', 'a2'), (w(0, 'PROF') - .06, 'A', 'a3'), (w(0, 'dans') - .06, 'A', 'a4'),
  (T[1] - .06, 'B', 'b1'), (w(1, 'Trois') - .06, 'B', 'b2'), (w(1, 'Un') - .06, 'A', 'b3'),
  (T[2] - .08, 'B', 'c1'), (w(2, 'Retenue') - .08, 'B', 'c2'), (w(2, 'dix') - .08, 'B', 'c3'), (T[3] - .06, 'B', 'd1'), (w(3, 'monsieur') - .04, 'B', 'd2'),
  (T[4] - .20, 'B', 'e1'), (w(4, 'Celui') - .06, 'B', 'e2'),
  (T[5] - .08, 'A', 'f1'), (w(5, 'Trente') - .06, 'A', 'f2'), (w(5, 'Zéro') - .08, 'A', 'f3'),
  (T[6] - .08, 'A', 'g1'), (w(6, 'Assieds') - .08, 'A', 'g2'), (w(6, 'dossier') - .20, 'A', 'g3'),
  (T[7] - .06, 'A', 'h1'), (w(7, 'Date') - .06, 'A', 'h2'), (w(7, 'Tu') - .08, 'A', 'h3'),
  (T[8] - .10, 'A', 'i1'), (w(8, 'La', 1) - .30, 'A', 'i2'), (w(8, "c'était") - .06, 'A', 'i3'),
  (T[9] - .08, 'A', 'j1'), (w(9, 'pas') - .06, 'A', 'j2'), (T[10] - .08, 'A', 'k1'), (T[11] - .12, 'A', 'l1'), (w(11, 'Pour') - .10, 'A', 'l2'),
  (T[12] - .22, 'A', 'm1'), (T[13] - .10, 'A', 'n1'), (w(13, 'Tu') - .08, 'A', 'n2'), (w(13, "J'en") - .06, 'A', 'n3'),
  (T[14] - .08, 'C', 'o1'), (w(14, 'Mon') - .06, 'C', 'o2'), (w(14, "T'as") - .06, 'A', 'o3'),
  (T[15] - .08, 'A', 'p1'), (w(15, 'quel') - .06, 'A', 'p2'), (T[16] - .10, 'A', 'v1'), (w(16, 'avec') - .02, 'A', 'v2'), (w(16, 'B') - .08, 'C', 'v3'), (w(16, 'aider') - .06, 'C', 'v4'), (E[16] + .16, 'A', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
