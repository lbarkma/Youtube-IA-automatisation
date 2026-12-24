# Minutage du chapitre 1 « l'anniversaire » (16:9). minutage.json vient de 1_assembler.py. Décor unique : A = l'appartement.
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[k]) for k in (1, 3)]
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
A = lambda t, n: (t, 'A', n)
FEU = w(6, 'manche') + .10            # la manche prend feu
EAU = w(9, 'carafe') - .05            # Maman lance l'eau
PLANS, DEB, FIN = m.plans([A(0, 'a0'), A(w(0, 'combien') + .1, 'a1'), A(w(0, 'DÉTESTE') - .1, 'a2'), A(T[1], 'b1'), A(w(1, 'gâteau') - .1, 'b2'), A(w(1, 'tête') - .2, 'b3'),
  A(T[2], 'c1'), A(T[3], 'd1'), A(w(3, 'dixneuf') - .3, 'd2'), A(w(3, 'Et') - .05, 'd3'), A(T[4], 'e1'), A(w(4, 'Son') - .1, 'e2'), A(w(4, 'Tu') - .1, 'e3'),
  A(T[5], 'f1'), A(w(5, 'Papi') - .2, 'f2'), A(w(5, "D'ailleurs") - .1, 'f3'), A(w(5, 'dise') - .1, 'f4'), A(T[6], 'g1'), A(w(6, 'Ta') - .05, 'g2'), A(E[6] - .25, 'g3'),
  A(T[7], 'h1'), A(w(7, 'TA') - .1, 'h2'), A(T[8] - .1, 'i1'), A(T[9], 'j1'), A(w(9, 'Théo') - .1, 'j2'), A(w(9, 'il') - .1, 'j3'), A(T[10], 'k1'), A(w(10, 'pas') - .3, 'k2'),
  A(T[11] - .1, 'l1'), A(w(11, '2', 1) - .15, 'l2'), A(T[12], 'm1'), A(w(12, 'Quand', 1) - .1, 'm2'), A(w(12, 'rien') - .5, 'm3'), A(T[13], 'n1'), A(w(13, 'Ce') - .1, 'n2'), A(E[13] - .15, 'n3')])
images = m.images
if __name__ == '__main__': m.liste()
