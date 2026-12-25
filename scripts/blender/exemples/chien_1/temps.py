# Minutage de « Et si tu voyais combien de PROMENADES il te reste avec ton CHIEN ? » (Short de janvier, 9:16). minutage.json vient de 1_assembler.py.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# E = l'entrée de l'appartement, P = le parc, V = le cabinet de la vétérinaire ; i_… = écran du téléphone
PLANS, DEB, FIN = m.plans([(0, 'E', 'a0'), (.7, 'P', 'a1'), (w(0, 'PROMENADES') - .1, 'P', 'a2'), (w(0, 'reste') - .1, 'P', 'a3'), (w(0, 'CHIEN') - .1, 'E', 'a4'),
  (T[1], 'E', 'b1'), (w(1, 'trois') - .1, 'E', 'b2'), (T[2], 'E', 'c1'), (E[2] + .02, 'E', 'c2'),
  (T[3], 'E', 'd1'), (w(3, 'copine') - .1, 'E', 'd2'), (w(3, 'clés') - .15, 'E', 'd3'), (T[4], 'E', 'd4'), (w(4, 'appart') - .1, 'E', 'd5'), (w(4, 'On') - .1, 'E', 'd6'), (T[5], 'E', 'd7'),
  (T[6], 'E', 'e1'), (w(6, 'chiffre') - .1, 'E', 'e2'), (w(6, 'Cent') - .1, 'E', 'e3'), (E[6] + .05, 'E', 'e4'),
  (T[7] - .1, 'V', 'f1'), (w(7, 'Il') - .1, 'V', 'f2'), (T[8], 'V', 'g1'), (w(8, 'en') - .1, 'V', 'g2'), (E[8] + .02, 'V', 'g3'),
  (T[9], 'E', 'h1'), (w(9, 'contrat') - .15, 'E', 'i_contrat'), (T[10] - .2, 'E', 'j1'), (w(10, "s'en") - .1, 'E', 'j2'), (w(10, "C'est") - .1, 'E', 'j3'), (E[10] + .1, 'E', 'j4'),
  (T[11] - .1, 'E', 'k1'), (w(11, 'payer') - .1, 'E', 'k2'), (w(11, 'Je') - .1, 'E', 'k3'), (w(11, 'avant') - .1, 'E', 'i_heure'),
  (T[12], 'P', 'v1'), (w(12, 'avec') - .05, 'P', 'v2'), (w(12, 'B') - .05, 'E', 'v3'), (w(12, 'Léa') - .3, 'E', 'v4'), (T[13], 'E', 'q1'), (w(13, 'derrière') - .1, 'E', 'q2')])
images = m.images
if __name__ == '__main__': m.liste()
