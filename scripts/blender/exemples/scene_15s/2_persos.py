# Scène de 15 s « le piano de la gare », montée comme TOI (21/12) : persos 2D (près : échelle 2, loin : échelle 1).
# Histoire : tu t'assois au piano de la gare, personne ne fait attention… puis toute la gare s'arrête pour t'écouter.
# Chaque perso a SON action et ses émotions qui changent (méthode §17-18) ; les regards sont calculés dans 3_scene.py.
import json, os
os.makedirs('/tmp/s15/p', exist_ok=True)
D = 15.0
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair=None, x=None, **k):
    o = {'jacket': jacket, 'pants': k.pop('pants', '#2a2f45')}
    if hair: o.update(hair)
    d = {'nom': nom, 'o': o, 'x': x or {}, 'opts': dict(W, **k.pop('opts', {})), 'graine': k.pop('graine', len(nom) * 7 % 31 + 1)}
    d.update(k); return d
H1, H2, H3, H4 = {'hair': '#3a2416'}, {'hair': '#e0b050'}, {'hair': '#1a1410'}, {'hair': '#a0522d'}
CAP = {'hat': 'cap', 'cap': '#1a3a8a'}
JOUE = [[0.8, 10.6]]   # le piano joue de 0,8 s à l'accord final (10,6 s) : son.json suit les mêmes temps
HERO = dict(opts={'white': True, 'hairOnWhite': False}, graine=1)
pres = [
  # toi, au piano : de dos (plans pris derrière) et de profil vers le clavier (plans pris devant) ; un seul visible par plan
  P('hero_dos', '#2f9a4a', None, {'strings': '#e8f4e8'}, mode='sit', dos=True, joue=JOUE,
    bras_g=[[0, [0.05, 0.42, 0.0, 0.55]], [10.9, 'victoire']], bras_d=[[0, [0.05, 0.42, 0.0, 0.55]], [10.9, 'victoire']], **HERO),
  P('hero_face', '#2f9a4a', None, {'strings': '#e8f4e8'}, mode='sit', corps=0.7, joue=JOUE, regard=[[0, 0.55], [9.9, 0.0]],
    bras_g=[[0, [0.32, 0.52, 0.66, 0.60]], [10.9, 'victoire']], bras_d=[[0, [0.32, 0.52, 0.66, 0.60]], [10.9, 'victoire']],
    expr=[[0, 'calm'], [0.8, 'content'], [5.0, 'smug'], [8.0, 'grin'], [10.6, 'laugh']], sourcils=[[2.6, 2.9], [9.95, 10.3]], **HERO),
  P('enfant', '#f05a3a', H2, {'hairStyle': 'curly'}, o_build=True, rythme=126,
    geste=[[0, 'repos'], [3.55, 'mains_bouche'], [5.6, 'repos'], [10.9, 'danse']], expr=[[0, 'neutral'], [3.45, 'shock'], [6.0, 'smile'], [10.8, 'laugh']]),
  P('filmeuse', '#e86a9a', H2, {'longHair': True, 'lashes': True}, tient=[None, 'phone'],
    bras_d=[[0, 'telephone'], [3.9, 'filme']], expr=[[0, 'neutral'], [3.0, 'shock'], [6.5, 'smile'], [10.8, 'laugh']]),
  P('couple_a', '#8a4ad0', H1, {'topStyle': 'shirt'}, bras_d=[[0, 'repos'], [0.6, 'paume'], [1.8, 'repos'], [10.9, 'victoire']],
    expr=[[0, 'talk'], [2.2, 'smile'], [6.4, 'shock'], [8.5, 'grin'], [10.8, 'laugh']], parle=[[0.4, 2.0]]),
  P('couple_b', '#d04a8a', H4, {'longHair': True, 'lashes': True},   # mains libres : celle qui touche ne tient rien
    expr=[[0, 'smile'], [3.0, 'shock'], [5.8, 'talk'], [6.8, 'grin'], [10.8, 'laugh']], parle=[[5.9, 6.6]], applaudit=[[11.1, D]]),
  P('vendeur', '#2aa0a0', CAP, {'topStyle': 'zip'}, tient=[None, 'cafe'], tient_t=[[0, [None, 'cafe']], [9.2, [None, None]]],
    bras_d=[[0, 'gobelet'], [9.25, 'repos']], expr=[[0, 'smile'], [8.3, 'talk'], [9.4, 'smile'], [10.8, 'laugh']], parle=[[8.3, 8.8]],
    applaudit=[[11.3, D]]),
  P('client', '#e0b040', H3, {'hairStyle': 'short'}, tient=[None, None], tient_t=[[0, [None, None]], [9.2, [None, 'cafe']]],
    bras_d=[[0, 'repos'], [9.2, 'gobelet'], [12.2, 'boit']], expr=[[0, 'shock'], [9.0, 'shock'], [10.8, 'grin']]),
  P('clappeur', '#f0c030', H3, {'topStyle': 'puffer'}, geste=[[0, 'bras_croises'], [5.0, 'reflechit'], [8.0, 'repos']], applaudit=[[10.8, D]],
    expr=[[0, 'suspicious'], [5.0, 'think'], [7.0, 'smile'], [10.8, 'laugh']], rythme=104),
  P('glace', '#3a7ad0', H4, {'hairStyle': 'bob', 'lashes': True}, rythme=104, tient=['glace', None], bras_g=[[0, 'gobelet']],
    bras_d=[[0, 'repos'], [11.2, 'pouce']], expr=[[0, 'content'], [4.0, 'whistle'], [10.8, 'laugh']]),
  P('bouquet', '#4a5ad0', H3, {}, tient=['bouquet', None], bras_g=[[0, 'gobelet']], bras_d=[[0, 'repos'], [7.2, 'tend'], [8.1, 'repos']],
    expr=[[0, 'think'], [4.5, 'shock'], [7.0, 'smile'], [10.8, 'grin']]),
  P('agent', '#1f3f8a', CAP, {'topStyle': 'zip'}, geste=[[0, 'mains_hanches'], [11.3, 'deux_pouces']],
    expr=[[0, 'stern'], [6.0, 'think'], [8.5, 'smile'], [10.8, 'laugh']]),
  # passants pressés qui S'ARRÊTENT (marche_t) puis regardent le piano
  P('marcheur1', '#d0583a', H1, {}, marche=1.6, marche_t=[[0, 3.2]], tient=[None, 'valise'], bras_d=[[0, 'porte']],
    expr=[[0, 'neutral'], [3.3, 'shock'], [8.0, 'smile'], [10.8, 'laugh']]),
  P('marcheur2', '#2a8a4a', H3, {'topStyle': 'puffer'}, marche=1.6, marche_t=[[0, 4.0]], tient=['sac', 'phone'], bras_g=[[0, 'porte']],
    bras_d=[[0, 'joue'], [4.1, 'telephone'], [5.0, 'filme']], expr=[[0, 'talk'], [4.1, 'shock'], [10.8, 'laugh']], parle=[[0, 3.5]]),
  P('marcheur3', '#c07830', H2, {'hairStyle': 'bob'}, marche=1.5, marche_t=[[0, 2.6]], tient=['croissant', None], bras_g=[[0, 'gobelet']],
    bras_d=[[0, 'repos'], [11.0, 'v']], expr=[[0, 'smile'], [2.7, 'shock'], [10.8, 'laugh']]),
]
for p in pres:
    if p.pop('o_build', False):
        p['o']['build'] = 'kid'
loin = [
  P('lecteur', '#e0b040', H4, {}, mode='sit', tient=['journal', None], bras_g=[[0, 'lit']], regard=[[0, -0.2]],
    expr=[[0, 'suspicious'], [5.0, 'think'], [9.0, 'smile']]),
  P('terrasse_a', '#7a4ad0', H2, {'bun': True}, mode='sit', tient=[None, 'cafe'], bras_d=[[0, 'gobelet'], [1.4, 'boit'], [2.2, 'gobelet'], [7.0, 'boit'], [7.8, 'gobelet']],
    expr=[[0, 'laugh'], [1.4, 'content'], [4.0, 'shock'], [10.8, 'laugh']]),
  P('terrasse_b', '#3a7ad0', H3, {}, mode='sit', bras_d=[[0, 'paume'], [1.0, 'repos'], [2.4, 'paume'], [3.5, 'repos']], applaudit=[[11.0, D]],
    expr=[[0, 'talk'], [1.4, 'grin'], [4.0, 'shock'], [10.8, 'laugh']], parle=[[0, 1.3], [2.4, 3.5]]),
  P('borne', '#5a8ab0', H1, {}, dos=True, bras_d=[[0, 'repos'], [0.8, 'paume'], [1.4, 'repos'], [2.6, 'paume'], [3.2, 'repos']], joue=[[0.8, 1.4], [2.6, 3.2]]),
  P('kiosque', '#c8402f', H4, {'longHair': True, 'lashes': True}, tient=['journal', None], bras_g=[[0, 'lit']], applaudit=[[11.4, D]],
    expr=[[0, 'think'], [3.5, 'shock'], [7.5, 'smile'], [10.8, 'laugh']]),
  P('voyageur_a', '#2a5bd0', H3, {}, dos=True, tient=['valise', None], bras_g=[[0, 'porte']]),
  P('voyageur_b', '#e05a3a', H2, {'longHair': True}, dos=True, tient=[None, 'sac'], bras_d=[[0, 'porte']]),
  P('banc_tel', '#4aa050', H1, {}, mode='sit', tient=[None, 'phone'], bras_d=[[0, 'telephone'], [5.0, 'filme']], expr=[[0, 'smug'], [4.5, 'shock'], [10.8, 'laugh']]),
  P('marcheur4', '#8a3422', H4, {}, marche=1.3, tient=[None, 'cafe'], bras_d=[[0, 'gobelet']], expr=[[0, 'whistle']]),   # lui ne s'arrête pas
  P('marcheur5', '#f0a830', CAP, {}, marche=1.4, tient=['billet', None], bras_g=[[0, 'gobelet']], expr=[[0, 'nervous']]),   # en retard pour son train
]
json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'persos': pres}, open('/tmp/s15/p/pres.json', 'w'))
json.dump({'fps': 24, 'duree': D, 'echelle': 1, 'persos': loin}, open('/tmp/s15/p/loin.json', 'w'))
print(len(pres), len(loin))
