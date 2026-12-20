# Écrit les deux JSON de persos (près : échelle 2, loin : échelle 1) pour le test « gare vivante »
import json
D = 4.0
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair=None, x=None, **k):
    o = {'jacket': jacket, 'pants': k.pop('pants', '#2a2f45')}
    if hair: o.update(hair)
    d = {'nom': nom, 'o': o, 'x': x or {}, 'opts': dict(W, **k.pop('opts', {})), 'graine': k.pop('graine', len(nom) * 7 % 31 + 1)}
    d.update(k); return d
H1, H2, H3, H4 = {'hair': '#3a2416'}, {'hair': '#e0b050'}, {'hair': '#1a1410'}, {'hair': '#a0522d'}
CAP = {'hat': 'cap', 'cap': '#1a3a8a'}
pres = [
  P('hero', '#2f9a4a', None, {'strings': '#e8f4e8'}, opts={'white': True, 'hairOnWhite': False}, corps=-0.2, tient=[None, 'phone'],
    bras_g=[[0, 'repos'], [0.3, 'salut'], [0.85, 'repos'], [2.2, 'montre'], [2.75, 'repos']], bras_d=[[0, 'telephone'], [1.45, 'filme'], [2.2, 'telephone'], [2.75, 'filme']],
    regard=[[0, -0.45], [1.3, -0.15], [2.2, -0.35]], expr=[[0, 'smile'], [1.3, 'talk'], [2.1, 'grin'], [3.0, 'laugh']],
    parle=[[0.35, 0.8], [1.4, 2.0], [2.3, 2.8]], sourcils=[[1.45, 1.7], [2.25, 2.45]], graine=1),
  P('gus_dos', '#a0522d', H1, {'hairStyle': 'short'}, mode='sit', dos=True, bras_g=[[0, [0.05, 0.42, 0.0, 0.55]]], bras_d=[[0, [0.05, 0.42, 0.0, 0.55]]], joue=[[0, D]], graine=2),
  P('gus_face', '#a0522d', H1, {}, mode='sit', corps=0.7, bras_g=[[0, [0.30, 0.40, 0.62, 0.30]]], bras_d=[[0, [0.30, 0.40, 0.62, 0.30]]], joue=[[0, D]],
    expr=[[0, 'content'], [3.4, 'grin']], regard=[[0, 0.55]], graine=2),
  P('filmeuse', '#e86a9a', H2, {'longHair': True, 'lashes': True}, corps=0.3, regard=[[0, 0.4]], tient=[None, 'phone'], bras_d=[[0, 'telephone'], [0.6, 'filme']],
    expr=[[0, 'shock'], [1.2, 'smile'], [2.6, 'laugh']]),
  P('clappeur', '#f0c030', H3, {'topStyle': 'puffer'}, corps=-0.3, regard=[[0, -0.5]], applaudit=[[0.7, D]], expr=[[0, 'smile'], [0.7, 'laugh']]),
  P('glace', '#3a7ad0', H4, {'hairStyle': 'bob', 'lashes': True}, corps=0.4, regard=[[0, 0.5]], tient=['glace', None], bras_g=[[0, 'gobelet']], expr=[[0, 'content'], [2.0, 'whistle']]),
  P('cafe', '#2aa0a0', CAP, {'topStyle': 'zip'}, corps=-0.4, regard=[[0, -0.6]], tient=[None, 'cafe'], bras_d=[[0, 'gobelet'], [1.0, 'boit'], [1.7, 'gobelet'], [3.0, 'boit']],
    expr=[[0, 'calm'], [1.8, 'smug']]),
  P('enfant', '#f05a3a', H2, {'hairStyle': 'curly'}, o_build=True, corps=0.3, regard=[[0, 0.6]], bras_g=[[0, 'repos']], bras_d=[[0, 'repos'], [0.5, 'montre']],
    expr=[[0, 'shock'], [1.6, 'laugh']], parle=[[0.6, 1.2]]),
  P('couple_a', '#8a4ad0', H1, {'topStyle': 'shirt'}, corps=0.5, regard=[[0, 0.7]], bras_g=[[0, 'repos'], [0.9, 'paume'], [1.6, 'repos'], [2.8, 'paume']],
    expr=[[0, 'talk'], [1.7, 'laugh']], parle=[[0.2, 1.6], [2.8, 3.6]]),
  P('couple_b', '#d04a8a', H4, {'longHair': True, 'lashes': True}, corps=-0.5, regard=[[0, -0.7]], tient=['sac', None], bras_g=[[0, 'porte']], bras_d=[[0, 'repos'], [1.7, 'joue']],
    expr=[[0, 'smile'], [1.6, 'laugh'], [2.8, 'smile']], parle=[[1.7, 2.7]]),
  P('bouquet', '#4a5ad0', H3, {}, corps=-0.2, regard=[[0, -0.3], [2.0, 0.4]], tient=['bouquet', None], bras_g=[[0, 'gobelet']], expr=[[0, 'think'], [2.0, 'smile']]),
  P('marcheur1', '#d0583a', H1, {}, corps=0.9, regard=[[0, 0.75]], marche=1.7, tient=[None, 'valise'], bras_d=[[0, 'porte']], expr=[[0, 'neutral']]),
  P('marcheur2', '#2a8a4a', H3, {'topStyle': 'puffer'}, corps=-0.9, regard=[[0, -0.75]], marche=1.6, tient=['sac', 'phone'], bras_g=[[0, 'porte']], bras_d=[[0, 'joue']],
    expr=[[0, 'talk']], parle=[[0, 1.5], [2.1, 3.5]]),
  P('marcheur3', '#c07830', H2, {'hairStyle': 'bob'}, corps=0.0, regard=[[0, 0.2]], marche=1.5, tient=['croissant', None], bras_g=[[0, 'gobelet']], expr=[[0, 'smile']]),
]
for p in pres:
    if p.pop('o_build', False):
        p['o']['build'] = 'kid'
loin = [
  P('lecteur', '#e0b040', H4, {}, mode='sit', tient=['journal', None], bras_g=[[0, 'lit']], regard=[[0, -0.2]], expr=[[0, 'suspicious'], [2.0, 'think']]),
  P('terrasse_a', '#7a4ad0', H2, {'bun': True}, mode='sit', corps=0.5, regard=[[0, 0.6]], tient=[None, 'cafe'], bras_d=[[0, 'gobelet'], [1.4, 'boit'], [2.2, 'gobelet']], expr=[[0, 'laugh'], [1.4, 'content']]),
  P('terrasse_b', '#3a7ad0', H3, {}, mode='sit', corps=-0.5, regard=[[0, -0.6]], bras_g=[[0, 'paume'], [1.0, 'repos'], [2.4, 'paume']], expr=[[0, 'talk'], [1.4, 'grin']], parle=[[0, 1.3], [2.4, 3.6]]),
  P('borne', '#5a8ab0', H1, {}, dos=True, bras_d=[[0, 'repos'], [0.8, 'paume'], [1.4, 'repos'], [2.6, 'paume']], joue=[[0.8, 1.4], [2.6, 3.2]]),
  P('agent', '#1f3f8a', CAP, {'topStyle': 'zip'}, corps=-0.2, bras_g=[[0, 'hanche']], bras_d=[[0, 'hanche']], regard=[[0, -0.3], [1.8, 0.3]], expr=[[0, 'stern'], [2.2, 'smile']]),
  P('kiosque', '#c8402f', H4, {'longHair': True, 'lashes': True}, corps=-0.6, regard=[[0, -0.7]], tient=['journal', None], bras_g=[[0, 'lit']], expr=[[0, 'think'], [1.5, 'shock'], [2.5, 'smile']]),
  P('voyageur_a', '#2a5bd0', H3, {}, dos=True, tient=['valise', None], bras_g=[[0, 'porte']]),
  P('voyageur_b', '#e05a3a', H2, {'longHair': True}, dos=True, tient=[None, 'sac'], bras_d=[[0, 'porte']]),
  P('banc_tel', '#4aa050', H1, {}, mode='sit', tient=[None, 'phone'], bras_d=[[0, 'telephone']], regard=[[0, 0.3]], expr=[[0, 'smug'], [1.6, 'laugh']]),
  P('marcheur4', '#8a3422', H4, {}, corps=-0.9, regard=[[0, -0.75]], marche=1.7, tient=[None, 'cafe'], bras_d=[[0, 'gobelet']], expr=[[0, 'whistle']]),
  P('marcheur5', '#f0a830', CAP, {}, corps=0.9, regard=[[0, 0.75]], marche=1.8, tient=['billet', None], bras_g=[[0, 'gobelet']], expr=[[0, 'nervous']]),
]
json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'persos': pres}, open('/tmp/hall/p/pres.json', 'w'))
json.dump({'fps': 24, 'duree': D, 'echelle': 1, 'persos': loin}, open('/tmp/hall/p/loin.json', 'w'))
print(len(pres), len(loin))
