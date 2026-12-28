# Minutage du chapitre 4 (4:42 à 6:52) : A = l'appartement mercredi, B = la chambre, C = la boulangerie jeudi, D = l'appartement jeudi soir, G = la gare la nuit. minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[k]) for k in (1, 3)]
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
A, B, C, S, G = [(lambda d: lambda t, n: (t, d, n))(d) for d in 'ABCSG']
PLANS, DEB, FIN = m.plans([
  # mercredi soir : trois choses à cacher
  A(0, 'a1'), A(w(0, 'Pour') - .08, 'a2'), A(w(0, 'il') - .08, 'a3'), A(T[1] - .05, 'b1'), A(T[2] - .05, 'c1'), A(w(2, 'Dans') - .10, 'c2'), A(T[3] - .20, 'd1'), A(T[4] - .05, 'e1'), A(T[5] - .05, 'f1'), A(w(5, 'Tic') - .10, 'f2'), A(w(5, 'On') - .08, 'f3'),
  A(T[6] - .22, 'g1'), A(T[7] - .05, 'h1'), A(T[8] - .28, 'i1'), A(w(8, 'quand') - .10, 'i2'), A(E[8] + .20, 'i3'), A(T[9] - .10, 'j1'), A(E[9] + .10, 'j2'),
  # la chambre : poum poum
  B(T[10] - .22, 'k1'), B(w(10, 'Elle') - .08, 'k2'), B(T[11] - .25, 'l1'), B(T[12] - .05, 'm1'), B(T[13] - .05, 'n1'), B(w(13, 'Le', 1) - .08, 'n2'), B(T[14] - .30, 'o1'), B(w(14, "C'est") - .08, 'o2'), B(T[15] - .05, 'p1'), B(T[16] - .15, 'q1'),
  # la boulangerie : onze poum poum
  C(T[17] - .18, 'r1'), C(w(17, 'Elle') - .08, 'r2'), C(T[18] - .05, 's1'), C(E[18] + .05, 's2'), C(T[19] - .10, 't1'), C(w(19, 'Même') - .10, 't2'), C(E[19] + .08, 't3'), C(T[20] - .15, 'u1'), C(w(20, "C'est") - .10, 'u2'),
  C(T[21] - .05, 'v1'), C(T[22] - .05, 'w1'), C(T[23] - .05, 'x1'), C(T[24] - .15, 'y1'), C(w(24, 'Quelle') - .10, 'y2'), C(T[25] - .15, 'z1'), C(w(25, 'Tu', 1) - .10, 'z2'),
  # jeudi soir : le détecteur de fumée
  S(T[26] - .05, 'aa1'), S(w(26, 'Dernier') - .08, 'aa2'), S(w(26, 'Il') - .06, 'aa3'), S(T[27] - .12, 'bb1'), S(w(27, 'Il') - .06, 'bb2'), S(w(27, 'Tu', 1) - .08, 'bb3'), S(w(27, 'Il', 1) - .06, 'bb4'), S(T[28] - .22, 'cc1'), S(w(28, 'Si') - .08, 'cc2'), S(w(28, 'il') - .08, 'cc3'),
  S(T[29] - .35, 'dd1'), S(T[30] - .15, 'ee1'), S(w(30, 'Mais') - .08, 'ee2'), S(w(30, 'Un') - .08, 'ee3'), S(T[31] - .25, 'ff1'), S(w(31, 'elle') - .08, 'ff2'), S(T[32] - .10, 'gg1'),
  # la gare, 23 h 50
  G(T[33] - .30, 'hh1'), G(w(33, 'Tu') - .08, 'hh2'), G(w(33, 'et') - .08, 'hh3'), G(T[34] - .05, 'ii1'), G(w(34, 'La') - .08, 'ii2'), G(w(34, "qu'elle") - .10, 'ii3'), G(w(34, 'Dans') - .10, 'ii4'), G(T[35] - .05, 'jj1'), G(w(35, 'À') - .08, 'jj2'), G(w(35, 'Vides') - .12, 'jj3'),
  G(T[36] - .25, 'kk1'), G(E[36] + .05, 'kk2'), G(T[37] - .30, 'll1'), G(w(37, 'Tu') - .08, 'll2'), G(T[38] - .20, 'mm1'), G(w(38, "J'étais") - .08, 'mm2'), G(w(38, 'Mais') - .08, 'mm3'), G(T[39] - .05, 'nn1'), G(w(39, 'Toi') - .08, 'nn2'), G(E[39] + .10, 'nn3'),
  G(T[40] - .10, 'oo1'), G(w(40, 'Sans') - .10, 'oo2'), G(T[41] - .20, 'pp1'), G(T[42] - .05, 'qq1')])
images = m.images
if __name__ == '__main__': m.liste()
