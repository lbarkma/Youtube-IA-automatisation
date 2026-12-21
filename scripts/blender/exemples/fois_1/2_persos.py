# Persos (cartes 2D façon TOI), un fichier par décor : /tmp/fois/p_K.json, p_G.json, p_G2.json (foule, plus légère), p_M.json
import json, os
from temps import D, DEB, E, FIN, T, parle, w
os.makedirs('/tmp/fois', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1)}; d.update(k); return d
hero = lambda nom, **k: P(nom, '#2f9a4a', {'hair': '#3a2416'}, {'strings': '#e8f4e8'}, graine=1, **k)
mamie = lambda nom, **k: P(nom, '#a85aa0', {'hair': '#e2e2ea'}, {'bun': True, 'glasses': True, 'wrinkles': True, 'cardigan': True, 'lashes': True}, graine=5, pants='#4a4468', **k)
mere = lambda nom, **k: P(nom, '#f0803a', {'hair': '#4a2c1a'}, {'longHair': True, 'lashes': True, 'cardigan': True}, graine=8, **k)
lea = lambda nom, **k: P(nom, '#ff5f8f', {'hair': '#8a3f1e'}, {'longHair': True, 'lashes': True, 'clip': '#ffd23a'}, graine=3, pants='#3f5fb8', **k)
R = DEB
K = [
  mere('mere', parle=parle(2), geste=[[0, 'repos'], [T[1] + .12, 'coucou'], [w(1, 'Tranquille'), 'repos'], [T[2] - .05, 'mains_hanches'], [w(2, 'Va') - .05, 'pointe'], [T[3], 'mains_hanches'], [T[3] + .5, 'facepalm']],
       expr=[[0, 'smile'], [T[2] - .1, 'angry'], [w(2, 'Va'), 'talk'], [T[3], 'stern']]),
  hero('hero_assis', mode='sit', tient=[None, 'phone'], bras_d=[[0, 'telephone']], bras_g=[[0, 'repos'], [w(1, 'Tranquille') + .03, 'pouce'], [T[2] + .3, 'repos'], [w(2, 'Va') + .5, 'hausse']],
       expr=[[0, 'smile'], [w(1, 'Tranquille'), 'content'], [T[2] + .2, 'tired']]),
  hero('hero_part', parle=parle(3), tient=[None, None], bras_d=[[0, 'repos'], [T[3] + .05, 'salut']], bras_g=[[0, 'repos']], marche=2.2, marche_t=[[T[3] + .1, D]], expr=[[0, 'smile'], [T[3], 'grin']]),
]
json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 300, 'persos': K}, open('/tmp/fois/p_K.json', 'w'))
G = [
  lea('lea', parle=parle(5), tient=[None, 'billet'], bras_d=[[0, 'gobelet'], [T[4] - .1, 'gobelet'], [R['g2'] + .35, 'poing'], [R['g3'], 'gobelet'], [w(5, 'Mon'), 'poing'], [R['g7'], 'coeur']],
      bras_g=[[0, 'coeur'], [T[4] - .1, 'repos'], [T[5], 'coeur'], [R['g5b'], 'hausse'], [R['g7'], 'supplie'], [R['g8'] + .15, 'coeur'], [T[7], 'salut']],
      marche=1.9, marche_t=[[R['g9'] + .1, R['g9b']]],
      expr=[[0, 'triste'], [T[4] - .1, 'smile'], [R['g3'], 'content'], [R['g4'], 'smile'], [T[5] - .05, 'triste'], [R['g5b'], 'nervous'], [w(5, 'Mon'), 'triste'], [R['g8'], 'smile']]),
  lea('lea_quai', tient=['valise', None], bras_g=[[0, 'porte']], bras_d=[[0, 'coeur'], [T[1], 'visiere'], [R['g12'] + .7, 'coeur'], [R['g13'], 'coeur'], [w(19, 'dire'), 'salut']],
      expr=[[0, 'triste'], [T[1], 'nervous'], [R['g12'] + .7, 'triste'], [R['g13'], 'triste'], [w(19, 'dire'), 'larme']]),
  hero('hero', parle=parle(6), tient=[None, None], tient_t=[[0, [None, None]], [R['g9b'], [None, 'phone']]],
       bras_d=[[0, 'repos'], [R['a3'] + .05, 'joue'], [T[1], 'repos'], [T[6], 'coeur'], [R['g9b'], 'telephone'], [R['g11'], 'telephone']],
       bras_g=[[0, 'repos'], [R['a3'] + .05, 'joue'], [T[1], 'repos'], [R['g4'], 'bouche'], [T[5], 'repos'], [T[6] - .02, 'pouce'], [T[7], 'repos'], [R['g10'], 'joue'], [R['g11'] + .7, 'gratte']],
       expr=[[0, 'shock'], [T[1], 'smile'], [R['g4'], 'think'], [T[5] + .2, 'triste'], [T[6] - .05, 'grin'], [T[7], 'triste'], [R['g9b'], 'smile'], [R['g10'], 'shock'], [R['g11'], 'nervous'], [w(9, 'imagines'), 'scared']],
       sourcils=[[R['g10'], R['g10'] + .3]]),
]
json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 300, 'persos': G}, open('/tmp/fois/p_G.json', 'w'))
CAP = {'hat': 'cap', 'cap': '#1a3a8a'}
G2 = [
  P('x_agent', '#1f3f8a', CAP, {'topStyle': 'zip'}, geste=[[0, 'mains_hanches'], [T[4] + 1, 'pointe']], expr=[[0, 'smile']]),
  P('x_filme', '#e86a9a', {'hair': '#e0b050'}, {'longHair': True, 'lashes': True}, tient=[None, 'phone'], bras_d=[[0, 'telephone']], expr=[[0, 'smile']]),
  P('x_gamin', '#f05a3a', {'hair': '#e0b050', 'build': 'kid'}, {'hairStyle': 'curly'}, tient=['glace', None], bras_g=[[0, 'gobelet']], bras_d=[[0, 'pointe']], expr=[[0, 'grin']]),
  P('x_papa', '#2aa0a0', {'hair': '#1a1410'}, {'topStyle': 'shirt', 'mustache': '#1a1410'}, bras_g=[[0, 'repos']], bras_d=[[0, 'hanche']], expr=[[0, 'smile']]),
  P('x_cafe', '#e0b040', {'hair': '#a0522d'}, {}, tient=[None, 'cafe'], bras_d=[[0, 'gobelet'], [T[4] + .6, 'boit'], [T[4] + 1.6, 'gobelet']], expr=[[0, 'content']]),
  P('x_bob', '#7a4ad0', {'hair': '#1a1410'}, {'hairStyle': 'bob', 'lashes': True}, geste=[[0, 'bras_croises'], [T[5], 'coucou']], expr=[[0, 'smile']]),
  P('x_marche1', '#d0583a', {'hair': '#3a2416'}, {'topStyle': 'puffer'}, marche=1.6, tient=[None, 'valise'], bras_d=[[0, 'porte']], expr=[[0, 'neutral']]),
  P('x_marche2', '#3a7ad0', {'hair': '#e0b050'}, {'bun': True, 'lashes': True}, marche=1.7, tient=['sac', 'phone'], bras_g=[[0, 'porte']], bras_d=[[0, 'joue']], expr=[[0, 'talk']], parle=[[0, D]]),
  P('x_marche3', '#4aa050', {'hair': '#a0522d'}, {'glasses': True}, marche=1.5, tient=['croissant', None], bras_g=[[0, 'gobelet']], expr=[[0, 'whistle']]),
  P('x_quai1', '#2a5bd0', {'hair': '#1a1410'}, {'topStyle': 'zip'}, tient=['valise', None], bras_g=[[0, 'porte']], bras_d=[[0, 'telephone']], expr=[[0, 'neutral']]),
  P('x_quai2', '#f0c030', {'hair': '#a0522d'}, {'longHair': True, 'lashes': True}, tient=[None, 'sac'], bras_d=[[0, 'porte']], bras_g=[[0, 'salut']], expr=[[0, 'smile']]),
]
json.dump({'fps': 24, 'duree': D, 'echelle': 1, 'marge': 250, 'persos': G2}, open('/tmp/fois/p_G2.json', 'w'))
M = [
  mamie('mamie', parle=parle(8, 11, 15, 17),
    geste=[[0, 'coucou'], [T[1], 'repos'], [T[7], 'coucou'], [R['m0'], 'mains_hanches'], [R['ph3'], 'frotte'], [T[9], 'repos'], [T[11] - .1, 'joues'], [T[11] + .45, 'mains_hanches'], [w(11, 'Non'), 'victoire'], [R['m4'], 'frotte'],
           [T[13] + .5, 'supplie'], [T[14], 'joues'], [w(14, 'Cent'), 'mains_bouche'], [w(14, 'CINQ'), 'victoire'], [T[15], 'pointe'], [T[16], 'coeur'], [R['ph4'], 'repos'], [T[17], 'supplie'], [R['m15'], 'repos'], [w(18, 'Dix'), 'coeur'], [R['m15b'], 'frotte'], [R['m16'], 'coucou'], [T[20] - .05, 'coucou']],
    expr=[[0, 'smile'], [T[1], 'smile'], [T[8], 'grin'], [R['ph3'], 'triste'], [T[10], 'neutral'], [T[11] - .1, 'shock'], [T[11] + .4, 'laugh'], [R['m4'], 'triste'], [T[13] + .5, 'shock'], [w(13, 'dimanches', fin=True), 'relief_open'], [w(14, 'CINQ'), 'laugh'],
          [T[15], 'grin'], [T[16], 'laugh'], [R['ph4'], 'content'], [T[17] - .05, 'nervous'], [R['m15'], 'triste'], [w(18, 'Dix'), 'larme'], [R['m16'], 'smile'], [T[20] - .05, 'smile']]),
  hero('hero', parle=parle(10, 13), tient=[None, None], tient_t=[[0, [None, None]], [T[16] - .05, [None, 'part']], [R['ph4'], [None, 'phone']], [R['m14b'], [None, None]]], marche=3.4, marche_t=[[R['m1'] - .2, R['m2']], [R['m14b'] + .05, R['m14b'] + .7]],
       geste=[[0, 'repos'], [T[10], 'joues'], [T[11] + .2, 'supplie'], [w(11, 'Non'), 'repos'], [R['m5'] + .2, 'frotte'], [R['m8'], 'coeur'], [T[13], 'coeur'], [w(13, 'Promis'), 'pouce'], [T[14], 'victoire'], [T[15], 'repos'], [T[16] - .05, ['repos', 'gobelet']], [R['ph4'], ['gratte', 'telephone']], [R['m14'], ['joue', 'telephone']], [R['m14b'], 'repos'], [R['m14c'], 'gratte'], [R['m15b'], 'joues'], [R['m16'], 'repos']],
       expr=[[0, 'scared'], [T[11] + .4, 'dazed'], [R['m4'], 'triste'], [R['m8'], 'shock'], [T[13], 'smile'], [T[14], 'laugh'], [T[15], 'grin'], [T[16], 'laugh'], [R['ph4'], 'shock'], [R['m14'] + .5, 'nervous'], [R['m15'], 'shock'], [R['m15b'], 'scared'], [R['m16'], 'triste']]),
]
json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': M}, open('/tmp/fois/p_M.json', 'w'))
