# Minutage de « Et si tout le monde t'OUBLIAIT à minuit… sauf UNE personne ? » (Short, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# S = le salon et ses photos au mur, G = le perron (Léa et sa boîte de photos), K = la cuisine de Maman et son frigo couvert de mots
PLANS, DEB, FIN = m.plans([(0, 'S', 'a0'), (w(0, 'OUBLIAIT') - .06, 'S', 'a1'), (w(0, 'sauf') - .10, 'S', 'a2'), (T[1] - .10, 'S', 'b1'),
  (T[2] - .10, 'S', 'c1'), (w(2, "J'oublie") - .08, 'S', 'c2'), (E[2] + .04, 'S', 'c3'),
  (T[3] - .12, 'G', 'd1'), (w(3, 'toutes') - .10, 'G', 'd2'), (T[4] - .12, 'G', 'e1'), (w(4, "T'avais") - .10, 'G', 'e2'), (w(4, 'Je') - .10, 'G', 'e3'),
  (T[5] - .14, 'K', 'f1'), (w(5, 'Maman') - .10, 'K', 'f2'), (T[6] - .10, 'K', 'g1'), (w(6, 'Tu') - .14, 'K', 'g2'), (w(6, 'Il') - .14 if m.L[6]['words'][0]['word'] != 'Il' else w(6, 'Il', 1) - .14, 'K', 'g3'), (w(6, 'Pas') - .14, 'K', 'g4'),
  (T[7] - .12, 'K', 'h1'), (T[8] - .12, 'K', 'i1'), (w(8, 'Moi') - .10, 'K', 'i2'), (T[9] - .12, 'K', 'j1'), (T[10] - .14, 'K', 'k1'), (w(10, 'Je') - .10, 'K', 'k2'),
  (T[11] - .14, 'K', 'l1'), (w(11, 'Sur') - .10, 'K', 'l2'), (w(11, "l'encre") - .12, 'K', 'l3'), (T[12] - .14, 'K', 'm1'), (w(12, 'repasse') - .10, 'K', 'm2'), (w(12, 'Encore') - .10, 'K', 'm3'), (w(12, 'Encore', 1) - .10, 'K', 'm4'),
  (T[13] - .14, 'K', 'n1'), (w(13, 'même') - .10, 'K', 'n2'), (T[14] - .14, 'K', 'v1'), (w(14, 'B') - .10, 'G', 'v3'), (E[14] + .02, 'K', 'z')])
images = m.images
if __name__ == '__main__': m.liste()
