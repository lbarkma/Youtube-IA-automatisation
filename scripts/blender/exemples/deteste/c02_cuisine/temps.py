# Minutage du chapitre 2 « la cuisine et Biscuit » (16:9). minutage.json vient de 1_assembler.py. Décor unique : A = l'appartement, le soir après la fête.
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[k]) for k in (1, 3)]
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
A = lambda t, n: (t, 'A', n)
PLANS, DEB, FIN = m.plans([A(0, 'a0'), A(w(0, 'dedans') - .05, 'a1'), A(T[1], 'a2'), A(T[2], 'b1'), A(w(2, 'Pour'), 'b2'), A(w(2, 'dernier') - .1, 'b3'), A(w(2, 'Devant') - .1, 'b4'),
  A(T[3], 'c1'), A(T[4], 'd1'), A(w(4, 'Bizarre') - .15, 'd2'), A(T[5], 'e1'), A(w(5, 'Tu') - .1, 'e2'), A(T[6], 'f1'), A(T[7], 'g1'), A(w(7, 'robe') - .1, 'g2'), A(w(7, 'Donc') - .15, 'g3'),
  A(T[8], 'h1'), A(w(8, 'elle') - .1, 'h2'), A(T[9], 'i1'), A(w(9, 'poubelles') - .25, 'i2'), A(T[10], 'j1'), A(w(10, 'chien') - .25, 'j2'), A(w(11, '100') - .15, 'k1'),
  A(T[12], 'l1'), A(w(12, 'minutes'), 'l2'), A(w(12, '0') - .1, 'l3'), A(w(12, 'lèche') - .1, 'l4'), A(T[13], 'm1'), A(w(13, 'hypocrite') - .1, 'm2')])
images = m.images
if __name__ == '__main__': m.liste()
