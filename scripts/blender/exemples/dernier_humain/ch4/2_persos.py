# Persos du chapitre 4 : /tmp/dh4/p_A.json (appart mercredi), p_B.json (chambre), p_C.json (boulangerie), p_S.json (détecteur de fumée), p_G.json (gare, 23 h 50).
import sys
from pathlib import Path
from temps import D, DEB as R, E, FIN, T, parle, w
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import roles as RO
K = '/tmp/dh4/'; RO.figurants(); S0 = dict(jambes=False); NU = dict(deguise=False)

# ---- A : trois choses à cacher (chaud, cœur, larmes). Le héros est chez lui : ni passoire ni peinture
chante = [[t, t + .34] for t in (T[8] + .1, T[8] + .7, T[8] + 1.3, R['i3'] + .1)]
RO.ecrire(K + 'p_A.json', [
  RO.hero(**NU, tient_t=[[0, [None, None]], [R['c2'], [None, 'pois']]], parle=parle(3), geste=[[0, 'repos'], [R['a2'], ['hanche', 'gratte']], [R['b1'], 'hausse'], [R['c1'], 'mains_hanches'], [R['c2'], ['coeur', 'gobelet']], [R['e1'], ['frotte', 'gobelet']]],
    expr=[[0, 'smile'], [R['a2'], 'think'], [R['b1'], 'think'], [R['c1'], 'grin'], [R['c2'], 'shock'], [R['d1'], 'pained'], [R['e1'], 'nervous']]),
  RO.hero('hero_r', **NU, collier='reveil', parle=parle(7, 9), geste=[[0, 'hausse'], [R['f2'], 'repos'], [R['f3'], 'mains_hanches'], [R['g1'], 'repos'], [R['h1'], 'bras_croises'], [R['i1'], 'dos'], [R['i2'], 'repos'], [R['j1'], ['repos', 'frotte']], [w(9, 'les') - .05, ['repos', 'pointe']], [R['j2'], 'coeur']],
    expr=[[0, 'shock'], [R['f2'], 'suspicious'], [R['f3'], 'grin'], [R['g1'], 'shock'], [R['h1'], 'smug'], [R['i1'], 'neutral'], [R['i2'], 'triste'], [R['i3'], 'larme']]),
  RO.maman(parle=parle(1, 4, 6) + chante, tient_t=[[0, [None, None]], [R['c1'], [None, 'pois']], [R['c2'], [None, None]]],
    geste=[[0, ['hanche', 'repos']], [R['a2'], ['hanche', 'index_haut']], [R['c1'], ['hanche', 'gobelet']], [R['c2'], 'coeur'], [R['e1'], ['hanche', 'v']], [w(4, 'cœur') - .1, ['hanche', 'coeur']], [R['f3'], 'mains_hanches'], [R['g1'], ['hanche', 'index_haut']], [w(6, 'tu') - .1, ['hanche', 'pointe']], [R['h1'], 'bras_croises'], [R['i1'], 'coeur'], [R['j1'], 'joues'], [R['j2'], 'coeur']],
    expr=[[0, 'smile'], [R['a2'], 'think'], [R['b1'], 'stern'], [R['c1'], 'grin'], [R['e1'], 'think'], [R['f3'], 'content'], [R['g1'], 'stern'], [R['h1'], 'sly'], [R['i1'], 'smile_closed'], [R['j1'], 'smile'], [R['j2'], 'content']]),
  RO.puce(geste=[[0, 'coucou'], [R['a2'], 'repos'], [R['c1'], 'mains_bouche'], [R['d1'], 'frotte'], [R['f1'], 'repos'], [R['f3'], 'oreille'], [R['g1'], 'repos'], [R['h1'], 'mains_bouche'], [R['i1'], 'coeur']], expr=[[0, 'grin'], [R['c1'], 'laugh'], [R['f3'], 'pained'], [R['g1'], 'smile'], [R['h1'], 'laugh'], [R['i1'], 'content']]),
], D)

# ---- B : la chambre. Puce écoute ton cœur
RO.ecrire(K + 'p_B.json', [
  RO.hero(**NU, **S0, parle=parle(12, 14), geste=[[0, ['repos', 'lit']], [R['k2'], 'hausse'], [R['l1'], 'repos'], [R['m1'], ['repos', 'gratte']], [R['n1'], 'repos'], [R['o1'], ['repos', 'chut']], [R['o2'], ['repos', 'index_haut']], [w(14, 'Tu') - .1, ['repos', 'chut']], [R['p1'], 'supplie'], [R['q1'], 'coeur']],
    expr=[[0, 'smile'], [R['k2'], 'think'], [R['l1'], 'nervous'], [R['m1'], 'nervous'], [E[12] - .15, 'grin'], [R['n1'], 'smile'], [R['n2'], 'content'], [R['o1'], 'scared'], [R['o2'], 'stern'], [R['p1'], 'nervous'], [R['q1'], 'relief']]),
  RO.puce(**S0, parle=parle(11, 13, 15), geste=[[0, 'victoire'], [R['k2'], 'coeur'], [R['l1'], 'joues'], [R['m1'], ['repos', 'menton']], [R['n1'], ['repos', 'coeur']], [R['n2'], ['repos', 'tend']], [R['o1'], 'mains_bouche'], [R['p1'], ['repos', 'chut']], [R['q1'], ['bras_haut', 'coeur']]],
    expr=[[0, 'laugh'], [R['k2'], 'smile_closed'], [R['l1'], 'shock'], [R['m1'], 'think'], [R['n1'], 'smile'], [R['n2'], 'content'], [R['o1'], 'shock'], [R['p1'], 'stern'], [R['q1'], 'smile_closed']]),
], D)

# ---- C : la boulangerie. Onze clients, onze poum poum
CO = lambda i: [w(24, 'Onze') - .15 + .09 * i, 'coeur']
pa = lambda i, n, k: RO.passant(i, n, geste=[[0, 'repos'], [R['t1'], 'hausse'], [R['u1'], 'repos'], CO(k)], expr=[[0, 'smile'], [R['r1'], 'shock'], [R['u1'], 'nervous'], [R['y1'], 'grin'], [R['z2'], 'sly']])
RO.ecrire(K + 'p_C.json', [
  RO.hero(tient_t=[[0, [None, None]], [R['z1'], [None, 'gros_croissant']]], jambes=[[0, 'droit']], geste=[[0, 'repos'], [R['r2'], 'facepalm'], [R['s1'], 'repos'], [R['s2'], 'mains_bouche'], [R['t3'], 'supplie'], [R['u1'], 'repos'], [R['v1'], 'hausse'], [R['y1'], 'joues'], [R['z1'], ['repos', 'gobelet']], [R['z2'], ['hausse', 'gobelet']]],
    expr=[[0, 'shock'], [R['r2'], 'pained'], [R['s1'], 'scared'], [R['s2'], 'shock'], [R['t3'], 'grin'], [R['u1'], 'nervous'], [R['v1'], 'think'], [R['y1'], 'shock'], [R['z1'], 'content'], [R['z2'], 'smug']]),
  RO.puce(parle=[[R['r2'] + .1, R['s1'] - .2]] + parle(18), jambes=[[0, 'droit'], [w(18, 'POUM') - .05, 'saute'], [E[18] + .1, 'droit']], geste=[[0, ['hanche', 'pointe']], [R['r2'], 'victoire'], [R['s1'], ['hanche', 'pointe']], [w(18, 'POUM') - .05, 'victoire'], [R['s2'], 'mains_hanches'], [R['t1'], 'repos'], [R['y1'], 'victoire'], [R['z1'], 'coucou']],
    expr=[[0, 'grin'], [R['s1'], 'grin'], [w(18, 'POUM') - .05, 'laugh'], [R['s2'], 'smug'], [R['t1'], 'smile'], [R['y1'], 'laugh'], [R['z2'], 'sly']]),
  RO.boulon(parle=parle(20), geste=[[0, 'repos'], [R['t1'], 'mains_bouche'], [R['u1'], ['hanche', 'coeur']], [w(20, "J'ai") - .05, 'coeur'], [R['u2'], ['hanche', 'pouce']], [R['v1'], 'mains_hanches'], CO(0), [R['z1'], ['hanche', 'salut']]], expr=[[0, 'shock'], [R['u1'], 'think'], [w(20, "J'ai") - .05, 'nervous'], [R['u2'], 'grin'], [R['y1'], 'sly'], [R['z1'], 'content'], [R['z2'], 'sly']]),
  RO.klaxon(parle=parle(21), jambes=[[0, 'droit'], [w(21, 'TUT') - .05, 'saute'], [w(21, 'Depuis') - .05, 'droit']], geste=[[0, 'repos'], [R['t1'], 'hausse'], [R['u1'], 'repos'], [R['v1'], ['hanche', 'bras_haut']], [w(21, 'TUT') - .05, 'victoire'], [w(21, 'Depuis') - .05, ['hanche', 'coeur']], [R['w1'], 'repos'], CO(1), [R['z2'], 'deux_pouces']], expr=[[0, 'smile'], [R['r1'], 'shock'], [R['v1'], 'grin'], [w(21, 'Depuis') - .05, 'nervous'], [R['y1'], 'grin'], [R['z2'], 'sly']]),
  RO.turbine(parle=parle(22), geste=[[0, 'coeur'], [R['t1'], 'mains_bouche'], [R['u1'], 'repos'], [R['w1'], 'joues'], CO(2), [R['z2'], ['salut', 'coeur']]], expr=[[0, 'smile'], [R['r1'], 'shock'], [R['u1'], 'think'], [R['w1'], 'laugh'], [R['y1'], 'smile_closed'], [R['z2'], 'sly']]),
  RO.cric(parle=parle(23), tient_t=[[0, [None, 'cle']]], geste=[[0, ['hanche', 'gobelet']], [R['x1'], ['coeur', 'gobelet']], [w(23, 'Rien') - .05, ['hausse', 'gobelet']], [CO(3)[0], ['coeur', 'gobelet']]], expr=[[0, 'neutral'], [R['r1'], 'shock'], [R['x1'], 'think'], [w(23, 'Rien') - .05, 'smug'], [R['y1'], 'content'], [R['z2'], 'sly']]),
  pa(2, 'n2', 4), pa(5, 'n5', 5), pa(7, 'n7', 6), pa(9, 'n9', 7), pa(12, 'n12', 8),
], D)

# ---- S : jeudi soir, le détecteur de fumée. Et les mains de Maman
BIP = [R['aa3'] - .02, R['bb2'] - .02, R['bb4'] - .02]
RO.ecrire(K + 'p_S.json', [
  RO.hero(collier='reveil', marche=1.5, marche_t=[[R['bb1'], R['bb2']]], jambes=[[0, 'droit'], [R['bb3'], 'accroupi'], [R['cc1'], 'droit']],
    geste=[[0, 'repos'], [R['aa2'], ['visiere', 'hanche']], [R['aa3'], 'oreille'], [R['bb1'], 'supplie'], [R['bb2'], 'joues'], [R['bb3'], ['tend', 'repos']], [R['bb4'], 'oreille'], [R['cc1'], 'repos'], [R['ee1'], 'dos'], [R['ee3'], 'repos'], [R['ff1'], 'coeur'], [R['ff2'], 'repos'], [R['gg1'], ['repos', 'sangle']]],
    expr=[[0, 'nervous'], [R['aa3'], 'pained'], [R['bb1'], 'nervous'], [R['bb2'], 'shock'], [R['bb3'], 'stern'], [R['bb4'], 'pained'], [R['cc1'], 'tired'], [R['cc3'], 'shock'], [R['dd1'], 'nervous'], [R['ee1'], 'think'], [R['ee3'], 'shock'], [w(30, 'tremble') - .1, 'triste'], [R['ff1'], 'triste'], [R['ff2'], 'triste'], [R['gg1'], 'stern']]),
  RO.puce(parle=parle(28), geste=[[0, 'oreille'], [R['cc1'], ['repos', 'frotte']], [R['cc2'], ['repos', 'index_haut']], [R['cc3'], 'hausse'], [R['dd1'], 'repos'], [R['ff2'], 'coeur']], expr=[[0, 'pained'], [R['cc1'], 'tired'], [R['cc2'], 'think'], [R['cc3'], 'nervous'], [R['dd1'], 'nervous'], [R['ff2'], 'smile_closed']]),
  RO.maman(parle=parle(29), geste=[[0, 'supplie'], [R['aa3'], 'mains_bouche'], [R['cc1'], 'repos'], [R['cc3'], 'joues'], [R['dd1'], ['hanche', 'coeur']], [w(29, 'Au') - .1, ['hanche', 'pointe']], [R['ee1'], 'frotte'], [R['ff2'], 'coeur']], expr=[[0, 'nervous'], [R['aa3'], 'shock'], [R['cc1'], 'tired'], [R['cc3'], 'shock'], [R['dd1'], 'triste'], [T[29] - .05, 'smile'], [E[29] - .1, 'grin'], [R['ee1'], 'triste'], [R['ff2'], 'neutral']]),
], D)

# ---- G : la gare, 23 h 50. La consigne 12
RO.ecrire(K + 'p_G.json', [
  RO.hero(collier='12', parle=parle(37, 41), marche=1.6, marche_t=[[R['ii1'], FIN['ii1']]], tient_t=[[0, ['valise', None]], [R['hh3'], ['valise', 'billet_train']], [R['ii1'], ['valise', None]], [R['jj1'], [None, 'cle']], [R['jj2'], ['valise', None]], [R['ll1'], [None, None]]],
    geste=[[0, ['porte', 'repos']], [R['hh2'], ['porte', 'sangle']], [R['hh3'], ['porte', 'gobelet']], [R['ii1'], ['porte', 'repos']], [R['jj1'], ['coeur', 'gobelet']], [R['jj2'], ['porte', 'menton']], [R['kk1'], ['porte', 'repos']], [R['kk2'], ['porte', 'bouche']], [R['ll1'], ['repos', 'coeur']], [R['ll2'], 'repos'], [R['mm1'], 'repos'], [R['nn2'], 'coeur'], [R['oo1'], ['repos', 'salut']], [R['oo2'], 'dos'], [R['pp1'], ['repos', 'pointe']], [R['qq1'], 'coeur']],
    expr=[[0, 'triste'], [R['hh2'], 'nervous'], [R['hh3'], 'triste'], [R['ii1'], 'think'], [R['jj1'], 'content'], [R['jj2'], 'suspicious'], [R['kk1'], 'triste'], [R['kk2'], 'shock'], [R['ll1'], 'triste'], [R['ll2'], 'larme'], [R['nn2'], 'larme'], [R['nn3'], 'smile_closed'], [R['oo1'], 'content'], [R['oo2'], 'smile'], [R['pp1'], 'smile'], [R['qq1'], 'content']]),
  RO.maman(parle=parle(36, 38, 39, 42), tient_t=[[0, [None, None]], [R['kk1'], [None, 'pois']], [R['ll1'], [None, None]]], jambes=[[0, 'droit']],
    geste=[[0, 'repos'], [R['ii3'], 'mains_bouche'], [R['ii4'], 'coeur'], [R['kk1'], ['hanche', 'gobelet']], [R['ll1'], 'supplie'], [R['ll2'], 'coeur'], [R['mm1'], ['repos', 'paume']], [R['mm2'], ['coeur', 'repos']], [R['mm3'], 'hausse'], [R['nn1'], ['repos', 'index_haut']], [R['nn2'], 'coeur'], [R['oo1'], ['repos', 'salut']], [R['oo2'], 'dos'], [R['pp1'], 'frotte'], [R['qq1'], 'hausse'], [w(42, 'vieux') - .1, 'coeur']],
    expr=[[0, 'neutral'], [R['ii3'], 'shock'], [R['ii4'], 'content'], [R['kk1'], 'smile'], [R['ll1'], 'triste'], [R['mm1'], 'smile'], [R['mm2'], 'content'], [R['mm3'], 'triste'], [R['nn1'], 'stern'], [R['nn2'], 'smile'], [R['nn3'], 'smile_closed'], [R['oo1'], 'content'], [R['pp1'], 'nervous'], [R['qq1'], 'grin'], [w(42, 'vieux') - .1, 'content']]),
], D)
