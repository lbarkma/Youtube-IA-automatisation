# Minutage de « Et si tu pouvais respirer SOUS L'EAU ? » (Short du 27/12, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# P = piscine (jour 1), A = amphi, Q = piscine (Léa au fond, puis le choix)
PLANS, DEB, FIN = m.plans([(0, 'P', 'p1'), (w(0, 'Remonte') - .05, 'P', 'p2'), (w(0, "c'est") - .02, 'P', 'p3'), (T[1], 'P', 'h1'), (w(1, 'sous') - .1, 'P', 'h2'),
  (T[2], 'P', 'q1'), (w(2, 'tu') - .05, 'P', 'q2'), (w(2, 'Pour') - .1, 'P', 'q3'), (T[3], 'P', 'r1'), (w(3, 'je') - .1, 'P', 'r2'), (w(3, 'ici') - .1, 'P', 'r3'),
  (T[4], 'P', 's0'), (w(4, 'Quarante') - .1, 'P', 's1'), (w(4, 'Record') - .1, 'P', 's2'), (T[5], 'P', 't1'), (w(5, 'appelle') - .1, 'P', 't2'), (T[6], 'P', 'u1'), (w(6, 'poisson') - .1, 'P', 'u2'),
  (T[7], 'A', 'a1'), (w(7, 'ta', 1) - .1, 'A', 'a2'), (w(7, 'tout') - .1, 'A', 'a3'), (T[8], 'A', 'b1'), (w(8, "l'étudiant") - .05, 'A', 'b2'), (w(8, 'Une') - .1, 'A', 'b3'),
  (T[9], 'A', 'c1'), (w(9, 'mais') - .1, 'A', 'c2'), (T[10], 'A', 'd1'), (w(10, 'Moi') - .08, 'Q', 'd2'), (w(10, 'depuis') - .05, 'Q', 'd3'), (w(10, 'Bienvenue') - .1, 'Q', 'd4'),
  (T[11], 'Q', 'v0'), (w(11, 'A') - .05, 'Q', 'v1'), (w(11, 'olympique') - .05, 'Q', 'v2'), (w(11, 'B') - .05, 'Q', 'v3'), (w(11, 'tout') - .05, 'Q', 'v4'), (w(11, 'Dis-le') - .05, 'Q', 'v5')])
images = m.images
if __name__ == '__main__': m.liste()
