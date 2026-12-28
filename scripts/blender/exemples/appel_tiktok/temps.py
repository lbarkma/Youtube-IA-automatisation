# Minutage de la scène en plus de « Papa attend ton appel » pour TikTok (212 messages jamais envoyés), entre « C'est au cas où » et le dernier train.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from temps_main import Temps
m = Temps(__file__); T, E, D, N, F, FPS, ICI, L, w, parle = m.T, m.E, m.D, m.N, m.F, m.FPS, m.ICI, m.L, m.w, m.parle
# P = cuisine de Papa, G = gare ; i_… = écran du téléphone par-dessus le décor flou
PLANS, DEB, FIN = m.plans([(0, 'G', 'k0'), (w(0, 'Papa') - .06, 'P', 'k1'), (w(0, 'mauvais') - .06, 'P', 'k2'), (E[0] + .05, 'G', 'i_notif'),
  (T[1] + .55, 'G', 'i_liste'), (w(1, 'Un') - .08, 'P', 'k3'), (w(1, 'Jamais') - .08, 'G', 'k4'),
  (T[2] - .12, 'P', 'm1'), (w(2, 'Tu') - .08, 'P', 'm2'), (T[3] - .12, 'P', 'm3'), (w(3, 'gardé') - .1, 'P', 'm4'),
  (T[4] - .12, 'P', 'm5'), (w(4, 'Tu') - .30, 'P', 'm6'), (w(4, 'mon') + .15, 'P', 'i_mot'), (T[5] - .15, 'G', 'k5')])
images = m.images
if __name__ == '__main__': m.liste()
