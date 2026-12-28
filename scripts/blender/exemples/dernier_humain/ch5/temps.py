# Minutage du chapitre 5 (6:52 à 9:53) : P = la place et le portique, B = la boulangerie, M = l'amphi, C = le garage (souvenirs), F = la fête à l'appartement, les plans du frigo (Q) sont tournés dans le décor de la place. minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[k]) for k in (1, 3)]
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
P, B, M, C, Z, Q = [(lambda d: lambda t, n: (t, d, n))(d) for d in 'PBMCFP']
PLANS, DEB, FIN = m.plans([
  # vendredi : la file, le compteur, les petits pois
  P(0, 'a1'), P(w(0, 'Il') - .08, 'a2'), P(w(0, 'En') - .08, 'a3'), P(T[1] - .05, 'b1'), P(w(1, '1') - .10, 'b2'), P(w(1, 'Vert') - .10, 'b3'), P(T[2] - .10, 'c1'), P(w(2, 'Autour') - .08, 'c2'), P(T[3] - .05, 'd1'), P(T[4] - .25, 'e1'), P(w(4, 'Ton') - .10, 'e2'),
  P(T[5] - .30, 'f1'), P(T[6] - .05, 'g1'), P(T[7] - .25, 'h1'), P(w(7, 'Puis') - .08, 'h2'), P(w(7, 'Puis', 1) - .08, 'h3'), P(T[8] - .30, 'i1'), P(w(8, 'Il') - .08, 'i2'), P(T[9] - .10, 'j1'), P(w(9, 'Il') - .08, 'j2'),
  P(T[10] - .20, 'k1'), P(w(10, 'Pas') - .08, 'k2'), P(w(10, 'Un', 1) - .08, 'k4'), P(w(10, 'Et') - .08, 'k3'), P(T[11] - .05, 'l1'), P(E[11] - .35, 'l2'), P(T[12] - .05, 'm1'), P(E[12] + .10, 'm2'), P(T[13] - .15, 'n1'), P(w(13, 'Ta') - .08, 'n2'), P(w(13, 'Longtemps') - .10, 'n3'),
  # tout le monde s'accuse
  P(T[14] - .30, 'o1'), P(T[15] - .20, 'o2'), P(T[16] - .10, 'q1'), P(T[17] - .05, 'r1'), P(T[18] - .05, 's1'), P(T[19] - .05, 't1'), P(T[20] - .05, 'u1'), P(T[21] - .15, 'v1'), P(w(21, '412') - .08, 'v2'),
  P(T[22] - .25, 'w1'), P(T[23] - .30, 'x1'), P(w(23, "C'est") - .06, 'x2'),
  # les souvenirs
  B(T[24] - .35, 'y1'), B(w(24, 'Tu') - .08, 'y2'), B(w(24, 'Avec') - .08, 'y3'), P(T[25] - .05, 'z1'), P(w(25, 'Tous') - .08, 'z2'), M(T[26] - .05, 'aa1'), C(T[27] - .05, 'bb1'), C(w(27, 'grille') - .30, 'bb2'),
  P(T[28] - .25, 'cc1'), P(T[29] - .05, 'dd1'), P(w(29, 'Ils') - .08, 'dd2'), P(w(29, 'Le') - .08, 'dd3'), P(T[30] - .20, 'ee1'), P(w(30, 'Tu') - .08, 'ee2'), P(w(30, "C'est") - .08, 'ee3'), P(T[31] - .40, 'ff1'), P(w(31, 'Tu') - .08, 'ff2'),
  # l'inspecteur
  P(T[32] - .60, 'gg1'), P(w(32, 'Tous') - .12, 'gg2'), P(w(32, 'La') + .22, 'gg3'), P(T[33] - .15, 'hh1'), P(w(33, 'Derrière') - .08, 'hh2'), P(T[34] - .05, 'ii1'), P(w(34, "C'est") - .10, 'ii2'), P(T[35] - .50, 'jj1'), P(w(35, 'Une') - .08, 'jj2'), P(T[36] - .20, 'kk1'),
  P(T[37] - .50, 'll1'), P(w(37, 'Puis') - .10, 'll2'), P(w(37, 'Puis', 1) - .10, 'll3'), P(w(37, 'Puis', 2) - .10, 'll4'), P(T[38] - .25, 'mm1'), P(w(38, 'Les') - .08, 'mm2'), P(T[39] - .30, 'nn1'), P(E[39] + .20, 'nn2'), P(T[40] - .15, 'oo1'), P(w(40, 'Inspecteur') - .08, 'oo2'), P(w(40, 'où') - .08, 'oo3'),
  P(T[41] - .05, 'pp1'), P(w(41, 'Moi') - .08, 'pp2'), P(w(41, 'Je', 1) - .08, 'pp3'), P(T[42] - .25, 'qq1'), P(w(42, 'Numéro') - .10, 'qq2'),
  # la fête
  Z(T[43] - .40, 'rr1'), Z(w(43, 'Monsieur') - .08, 'rr2'), Z(T[44] - .05, 'ss1'), Z(w(44, 'Humains') - .15, 'ss2'), Z(T[45] - .15, 'tt1'), Z(T[46] - .05, 'uu1'), Z(T[47] - .20, 'vv1'), Z(w(47, 'Deux') - .10, 'vv2'), Z(w(47, 'Ses') - .08, 'vv3'),
  Q(T[48] - .05, 'ww1'), Q(w(48, 'On') - .20, 'ww2'), Q(w(48, 'Dessous') - .08, 'ww3'), Z(T[49] - .45, 'xx1'), Z(T[50] - .05, 'xx2'), Z(T[51] - .30, 'zz1'), Z(w(51, "L'écran") - .10, 'zz2'), Z(T[52] - .40, 'zz3'), Z(T[53] - .40, 'ac1'), Z(w(53, 'Et') - .08, 'ac2'), Z(T[54] - .35, 'ad1')])
images = m.images
if __name__ == '__main__': m.liste()
