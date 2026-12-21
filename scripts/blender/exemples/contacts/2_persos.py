# Persos du test « contacts » (21/12) : main posée sur l'épaule, gobelet passé de main à main (tient_t), boit
import os
os.makedirs('/tmp/ct', exist_ok=True)
import json
D = 4.0
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    o = {'jacket': jacket, 'pants': k.pop('pants', '#2a2f45')}; o.update(hair or {})
    d = {'nom': nom, 'o': o, 'x': x, 'opts': dict(W), 'graine': len(nom) * 7 % 31 + 1}; d.update(k); return d
pres = [
  P('lui', '#8a4ad0', {'hair': '#3a2416'}, {'topStyle': 'shirt'}, expr=[[0, 'talk'], [0.9, 'shock'], [1.3, 'laugh']], parle=[[0.1, 0.8]],
    bras_d=[[0, 'repos'], [0.2, 'paume'], [0.8, 'repos']]),
  P('elle', '#d04a8a', {'hair': '#a0522d'}, {'longHair': True, 'lashes': True}, expr=[[0, 'smile'], [0.8, 'grin'], [1.6, 'laugh']], parle=[[0.9, 1.5]]),
  P('vendeur', '#2aa0a0', {'hat': 'cap', 'cap': '#1a3a8a'}, {'topStyle': 'zip'}, tient=[None, 'cafe'], tient_t=[[2.0, [None, 'cafe']], [3.0, [None, None]]],
    expr=[[0, 'smile'], [2.6, 'grin']], bras_d=[[0, 'gobelet'], [3.0, 'repos']]),
  P('client', '#f05a3a', {'hair': '#e0b050'}, {'hairStyle': 'curly'}, tient=[None, None], tient_t=[[2.0, [None, None]], [3.0, [None, 'cafe']]],
    expr=[[0, 'neutral'], [3.0, 'grin']], bras_d=[[0, 'repos'], [3.0, 'gobelet'], [3.5, 'boit']]),
]
json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'persos': pres}, open('/tmp/ct/pres.json', 'w'))
