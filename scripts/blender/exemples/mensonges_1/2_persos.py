# Persos (cartes 2D façon TOI) : /tmp/mens/p_S.json (réveillon), /tmp/mens/p_K.json (souvenirs dans la cuisine)
import json, os
from temps import D, DEB, E, FIN, T, parle, w
os.makedirs('/tmp/mens', exist_ok=True)
TIENT_H, DEVANT, DEVANT2 = [.46, .22, .44, -.16], [.30, .34, -.16, .02], [.34, .30, -.10, -.06]   # objet montré à côté du visage ; paquet tenu à deux mains au-dessus de la table
OFFRE = [.46, .02, .80, -.24]
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair, x, **k):
    d = {'nom': nom, 'o': dict({'jacket': jacket, 'pants': k.pop('pants', '#3a5088')}, **hair), 'x': x, 'opts': W, 'graine': k.pop('graine', len(nom) * 7 % 31 + 1)}; d.update(k); return d
hero = lambda nom, **k: P(nom, '#c8323a', dict({'hair': '#3a2416'}, **k.pop('o', {})), {'topStyle': 'sweater', 'stripe': '#ffffff'}, graine=1, **k)
mamie = lambda nom, **k: P(nom, '#a85aa0', {'hair': '#e2e2ea'}, {'bun': True, 'glasses': True, 'wrinkles': True, 'cardigan': True, 'lashes': True}, graine=5, pants='#4a4468', **k)
mere = lambda nom, **k: P(nom, '#f0803a', {'hair': '#4a2c1a'}, {'longHair': True, 'lashes': True, 'cardigan': True}, graine=8, **k)
lea = lambda nom, **k: P(nom, '#ff5f8f', {'hair': '#8a3f1e'}, {'longHair': True, 'lashes': True, 'clip': '#ffd23a'}, graine=3, pants='#3f5fb8', **k)
R = DEB
S = [
  mere('mere', parle=parle(0, 9, 11, 14), tient=[None, None], tient_t=[[0, [None, None]], [R['f2'] - .02, [None, 'cadeau']], [T[10], [None, None]]],
    geste=[[0, 'coeur'], [w(0, 'Jamais') - .1, 'hausse'], [T[1], 'repos'], [R['a4'], 'joues'], [T[2], 'repos'], [R['d1'], 'mains_hanches'], [R['e1'] + .3, 'joues'], [T[9], 'frotte'], [w(9, 'Allez') - .1, 'mains_hanches'], [R['f2'] - .02, ['coeur', OFFRE]], [T[10] + .1, 'mains_bouche'], [w(10, 'Mais'), 'frotte'],
           [T[11], 'pouce'], [T[12], 'gratte'], [w(12, 'Et'), 'repos'], [T[13], 'dos'], [T[14], 'frotte'], [R['j3'], 'dos'], [R['k1'], 'supplie'], [T[16], 'coeur'], [R['p1'], 'repos'], [R['p2'], 'coeur'], [T[20] - .04, 'coeur']],
    expr=[[0, 'smile'], [w(0, 'Jamais') - .1, 'grin'], [T[1], 'smile'], [R['a4'], 'nervous'], [T[2], 'smile'], [R['d1'], 'smile'], [R['d2'] + .5, 'nervous'], [T[8], 'shock'], [T[9], 'nervous'], [w(9, 'Allez') - .1, 'grin'], [T[10], 'content'], [w(10, 'Mais'), 'nervous'],
          [T[11], 'grin'], [T[12], 'nervous'], [T[13] - .05, 'shock'], [T[14], 'nervous'], [R['j3'], 'triste'], [R['k1'], 'triste'], [R['p1'], 'smile'], [R['p2'], 'triste'], [T[20] - .04, 'smile']], sourcils=[[w(0, 'Jamais'), E[0]], [w(12, 'Un'), w(12, 'plus')]]),
  hero('hero', parle=parle(8, 10, 13), tient=[None, None], tient_t=[[0, [None, None]], [T[10] - .02, [None, 'console']], [T[11], [None, None]], [R['k1'], [None, 'cadeau']], [T[16], [None, None]], [R['m2'], [None, 'liasse']]],
    geste=[[0, 'repos'], [R['a4'], 'joues'], [T[2], 'coucou'], [T[3], 'menton'], [T[5], 'repos'], [R['c2'] + .2, 'deux_pouces'], [T[6], 'coeur'], [T[7], 'repos'], [R['d2'], 'joues'], [T[8], 'pointe'], [R['e2'], 'hausse'], [T[9], 'bras_croises'], [R['f2'] + .2, 'supplie'], [T[10] - .02, ['victoire', TIENT_H]], [R['g2'], ['hausse', TIENT_H]],
           [T[11], 'reflechit'], [T[13], 'pointe'], [w(13, 'bague') - .1, 'supplie'], [R['k1'], [DEVANT2, DEVANT]], [T[16], 'mains_bouche'], [T[16] + 1.0, 'coeur'], [R['m2'], ['repos', 'paume']], [R['p1'], ['joue', 'paume']]],
    expr=[[0, 'smile'], [R['a4'], 'shock'], [T[2], 'smile'], [T[3], 'think'], [T[4], 'smile'], [T[5], 'grin'], [T[6], 'content'], [T[7], 'neutral'], [R['d2'], 'shock'], [T[8], 'angry'], [R['e2'], 'angry'], [R['f2'] + .2, 'shock'], [T[10] - .05, 'laugh'], [R['g2'], 'think'], [T[11], 'think'], [T[12], 'think'], [T[13], 'nervous'], [w(13, 'bague'), 'triste'],
          [R['k1'], 'think'], [T[16], 'triste'], [T[16] + .8, 'larme'], [R['m2'], 'triste'], [w(18, 'quatre'), 'shock'], [R['p1'], 'nervous']], sourcils=[[R['d2'], R['d2'] + .3], [R['a4'], R['a4'] + .3]]),
  mamie('mamie', parle=parle(3), tient=[None, None],
    geste=[[0, 'coucou'], [R['a2'], 'mains_hanches'], [T[2], 'coucou'], [T[3], ['repos', 'pointe']], [w(3, 'Je') - .05, 'coeur'], [T[4], 'mains_bouche'], [T[5], 'repos'], [T[8], 'joues'], [T[9], 'repos']],
    expr=[[0, 'smile'], [T[2], 'grin'], [T[3], 'smile'], [T[4], 'nervous'], [T[5], 'smile'], [T[8], 'shock'], [T[9], 'nervous'], [T[10], 'smile'], [T[14], 'triste']]),
  lea('lea', parle=parle(5), tient=[None, None], tient_t=[[0, [None, None]], [T[5] - .05, [None, 'skis']], [T[7], [None, None]], [R['p1'], [None, 'skis']]],
    geste=[[0, 'coeur'], [R['a3'], 'coucou'], [T[2], 'repos'], [T[5] - .05, ['victoire', 'poing']], [R['c2'], ['hausse', 'poing']], [T[6], ['coeur', 'poing']], [T[7], 'repos'], [T[8], 'mains_bouche'], [T[9], 'repos'], [T[10], 'coeur'], [R['p1'], ['repos', 'poing']], [R['p3'], ['salut', 'poing']]],
    expr=[[0, 'smile'], [T[5] - .05, 'laugh'], [R['c2'], 'grin'], [T[6], 'content'], [T[8], 'shock'], [T[9], 'smile'], [T[14], 'nervous'], [R['p1'], 'smile'], [R['p3'], 'grin']]),
]
json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': S}, open('/tmp/mens/p_S.json', 'w'))
kid = lambda nom, **k: hero(nom, o={'build': 'kid'}, **k)
K = [
  mere('mere', parle=parle(17), tient=[None, None], tient_t=[[0, [None, 'part']], [R['n2'], [None, None]], [R['n3'], ['facture_m', None]]],
    geste=[[0, ['coeur', 'tend']], [R['n2'], ['repos', 'facepalm']], [w(17, 'fatiguée') + .1, ['repos', 'pouce']], [R['n3'], ['repos', 'repos']], [w(17, 'va') - .05, ['repos', 'pouce']]],
    expr=[[0, 'smile'], [R['n2'], 'tired'], [w(17, 'fatiguée') + .25, 'smile'], [R['n3'], 'nervous'], [w(17, 'bien') - .1, 'smile']]),
  kid('petit', tient=[None, None], geste=[[0, 'supplie'], [R['n2'], 'repos'], [R['n3'], 'coucou']], expr=[[0, 'smile'], [R['n1'] + .7, 'laugh'], [R['n2'], 'think'], [R['n3'], 'smile']]),
]
json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'marge': 330, 'persos': K}, open('/tmp/mens/p_K.json', 'w'))
