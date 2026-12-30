# Chapitre 4 (scènes 10 à 13) : d'accord à tout, les clés perdues, le nuage, le double rendu. Voir scripts/blender/mise_en_scene.py.
import math
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import lieux as L
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan


def cafe(s, f):   # la photo n'est au mur qu'à partir du moment où Bruno l'accroche
    import objets as O
    p = L.cafe(s, f, photo=True, barres=12); O.montrer(p['photo'], f, ('83:Bruno', 999.0)); return p


f.decor('A', cafe, cast={'hero': dict(tablier=True)})
f.groupe('salle', ['h05', 'h06', 'h08'])
# ---- 10 : « d'accord »
P('A', 83, va((-2.3, -2.3, 1.85), (-1.95, -2.1, 1.80), (-.35, 1.2, 1.35), 25, fstop=9), hero='gobelet|gobelet /smile +assiettes|assiettes @(-1.5,.55)->(.4,.25) >cam', h08='repos /smile @(1.45,1.05) >hero')
P('A', '83:Karim', pres('karim', 1.45, 24, lens=34), karim='pointe|repos /smug ~assis @a_k_e >hero', hero=None, h08=None)
P('A', '83:quinze', pres('hero', 1.60, -10, v=-.10, lens=32), hero='gobelet|gobelet /think +assiettes|assiettes @(.4,.25) >karim', karim=None, h06=None)
P('A', '83:toi', pres('hero', 1.25, 8, lens=36), hero='gobelet|gobelet /smile_closed +assiettes|assiettes >cam')
P('A', '83:Tout#1', va((1.15, -3.0, 1.80), (1.12, -2.92, 1.78), (-.72, .55, 1.32), 19.5, fstop=9), karim='joues /shock ~assis @a_k_e >hero', h06='repos /shock ~assis @a_k_o >hero', h08='repos /shock @(1.45,1.05) >hero', hero='gobelet|gobelet /smile +assiettes|assiettes @(.4,.25) >cam')
P('A', '83:Bruno', va((.35, .35, 1.70), (.60, .55, 1.78), (1.42, 3.0, 1.98), 29), hero=None, h08=None, h06=None, karim=None, bruno='bras_haut|bras_haut /smile @(.72,2.45) >pho')
P('A', '83:employé', va((1.95, .45, 1.88), (1.95, .72, 1.90), (1.95, 3.0, 1.95), 31), bruno=None, hero='repos /smile +- @(2.22,2.45) >cam')
P('A', 84, va((-.95, -1.75, 1.72), (-.92, -1.6, 1.71), (-.85, .7, 1.46), 29), bruno='repos|gobelet /smile +-|planning @(-1.35,.65) >hero', hero='repos /smile +- @(-.25,.65) >bruno')
P('A', 85, pres('hero', 1.30, 10, lens=36), hero='repos /smile_closed >bruno', bruno=None)
P('A', 86, pres('bruno', 1.45, -8, lens=34), bruno='index_haut|gobelet /think +-|planning >hero', hero=None)
P('A', 87, pres('hero', 1.30, 10, lens=36), hero='repos /smile_closed >bruno', bruno=None)
P('A', 88, pres('bruno', 1.30, -4, lens=36), bruno='menton|gobelet /shock +-|planning >hero', hero=None)
P('A', 89, pres('hero', 1.30, 10, lens=36), hero='repos /smile_closed >bruno', bruno=None)
P('A', 90, pres('bruno', 1.40, -4, h=-.12, lens=35), bruno='repos|gobelet /dazed +-|planning_plein >cam', hero=None)
P('A', '90:Le', va((1.85, -1.05, 1.72), (1.98, -.90, 1.70), (1.72, 1.7, 1.36), 27), bruno=None, hero='repos|gobelet /smile +-|plateau @(.35,.95)->(1.05,1.15) >jade', jade='lit|lit /calm +-|livre ~assis @a_n >(1.75,.6,1.15)')
P('A', '90:cinéma', pres('hero', 1.35, -18, lens=36), hero='coeur|gobelet /smile +-|plateau >d', jade=None)
P('A', 91, pres('jade', 1.40, 0, lens=35), jade='repos|gobelet /triste +-|livre >hero', hero=None)
P('A', 92, pres('hero', 1.35, -18, lens=36), hero='repos|gobelet /smile_closed +-|plateau >d', jade=None)
P('A', 93, va((2.2, -.55, 1.62), (2.2, -.38, 1.60), (1.65, 1.8, 1.42), 30), jade='index_haut|repos /smile +- >hero', hero='repos|gobelet /smile_closed +-|plateau @(1.05,1.15) >jade')
P('A', '93:demandé', pres('jade', 1.30, 4, lens=36), jade='index_haut|coeur /smile_closed >hero', hero=None)
P('A', '93:samedi', pres('jade', 1.15, -6, lens=38), jade='index_haut|repos /think >hero')
P('A', '93:Là#1', va((2.45, 2.75, 1.62), (2.38, 2.6, 1.60), (-.4, .5, 1.42), 26), jade=None, hero='repos|gobelet /smile +-|plateau @(1.0,1.0)->(-.75,.45) >(-3,0,1.5)')
P('A', '93:essuyer', pres('hero', 1.55, 14, lens=33), hero='frotte /smile_closed +- @(-.75,.55) >cam', jade=None)
P('A', 94, pres('jade', 1.50, 0, lens=34), jade='lit|lit /triste +-|livre_env >(1.75,.6,1.15)', hero=None)


def palier_nuit(s, f):
    p = L.palier(s, f, 'nuit', avec_armoire=False, rayure=True); z = math.degrees(p['toi'].rotation_euler.z)
    import objets as O
    O.bouger(p['toi'], f, [('98:ouvre-0.10', (0, 0, z)), ('98:ouvre+0.35', (0, 0, z - 102))], 'BEZIER', 'rotation_euler')
    return {**p, 'm_h': (.98, 1.42, .60), 'm_m': (.98, 2.07, .60), 'cr': (.80, 1.76, .70)}


f.decor('B', palier_nuit, cast={'malo': dict(pyjama=True)})
# ---- 11 : les marches, à deux heures du matin
P('B', 95, va((.55, -2.2, 1.85), (.30, -2.05, 1.82), (-1.45, .1, 1.35), 25, fstop=8), hero='hausse /tired @(-1.75,-.20) >cam')
P('B', '95:minuit', pres('hero', 1.45, 20, lens=34), hero='frotte /nervous >g')
P('B', '95:clés', pres('hero', 1.30, 14, lens=36), hero='facepalm /triste >cam')
P('B', 96, va((-.60, -2.2, 1.70), (-.62, -2.05, 1.69), (-.85, -.1, 1.46), 28), malo='frotte /tired @(-.30,-.20) >hero', hero='joues /nervous @(-1.45,-.20) >malo')
P('B', 97, pres('hero', 1.40, 16, lens=35), hero='coeur|repos /smile >malo', malo=None)
P('B', 98, va((-.95, -1.75, 1.62), (-1.10, -1.60, 1.60), (-2.20, .10, 1.42), 25), malo='repos|tend /tired +-|cle_r @(-1.80,-.35) >p12', hero=None)
P('B', '98:À', va((-1.85, 1.86, 1.55), (-1.55, 1.86, 1.50), (.95, 1.84, 1.18), 28), hero='repos|gobelet /smile +-|as_crepes ~assis @m_h >malo', malo='repos|gobelet /grin +-|roquefort ~assis @m_m >hero')
P('B', '98:marches', va((2.45, 1.95, 2.45), (2.35, 1.95, 2.35), (-1.6, .7, .95), 24, fstop=9), hero='repos|gobelet /smile +-|as_crepes ~assis @m_h >malo')
P('B', '98:roquefort', pres('malo', 1.40, -84, lens=35), malo='gobelet|gobelet /think +chocolat|roquefort >cam', hero=None)
P('B', 99, pres('malo', 1.25, -92, lens=36), malo='bouche|repos /pained +- >cam')
P('B', 100, pres('hero', 1.45, -96, lens=34), hero='gobelet|index_haut /laugh +as_vide|- >malo', malo=None)
P('B', 101, pres('malo', 1.35, -84, lens=35), malo='index_haut|repos /smug >hero', hero=None)
P('B', 102, va((-1.35, 1.86, 1.48), (-1.18, 1.86, 1.46), (.95, 1.84, 1.20), 30), hero='repos|coeur /smile +- >malo', malo='repos /smile >hero')
P('B', '102:Demain', pres('hero', 1.35, -96, lens=35), hero='repos|gobelet /grin +-|cle_r >malo', malo=None)
P('B', '102:mille', pres('hero', 1.20, -90, lens=37), hero='victoire /laugh +- >malo')
P('B', 103, pres('malo', 1.40, -86, lens=35), malo='repos|lit /triste +-|cle_r >hero', hero=None)
P('B', '103:super', pres('malo', 1.20, -90, lens=37), malo='repos|lit /smile +-|cle_r >hero')
P('B', 104, va((-.2, .25, 1.70), (.55, .12, 1.76), (2.6, 0, 1.80), 34), malo=None, hero=None)
P('B', "104:l'œilleton", objet('oeil13', .85, -90, 2, lens=46, av=.30))


def boutique(s, f):
    import objets as O
    p = L.boutique(s, f); x, y, z = L.BOC; O.bocal_plein('#8fd0ff', L.BOC); n = O.nuage((x, y, z + .20), 1.0); K, R = [], []; t, i = f.t('105'), 0
    while t < f.t('E106') + .5: K.append((t, (x + .045 * math.cos(i * .8), y + .045 * math.sin(i * .8), z + .20 + .015 * math.sin(i * .5)))); R.append((t, (0, 0, 40 * math.sin(i * .8)))); t += .25; i += 1
    O.bouger(n, f, K); O.bouger(n, f, R, quoi='rotation_euler'); r = O.rangees_billets((.28, .98, .992), 3, 6, .20); O.montrer(r, f, ('106', 'E107')); return {**p, 'bil': (.40, .96, 1.02)}


f.decor('C', boutique)
# ---- 12 : le nuage
P('C', 105, objet((L.BOC[0], L.BOC[1], 1.22), 1.10, 10, 7, lens=36, av=.14))
P('C', '105:tourne', objet((L.BOC[0], L.BOC[1], 1.18), .74, -12, 8, lens=39, av=.05))
P('C', '105:oublié', va((-1.45, 1.85, 1.70), (-1.35, 1.75, 1.68), (-.05, .70, 1.45), 30), hero='gratte /think ~penche @client >boc')
P('C', 106, pres('dame', 1.55, -8, lens=34), dame='repos|gobelet /smile +-|cahier @derr >hero', hero=None)
P('C', '106:Vous', va((-.95, .35, 1.65), (-.85, .48, 1.62), (.22, 1.45, 1.42), 31), dame='tend|repos /smile_closed +- >hero')
P('C', 107, pres('hero', 1.40, 186, lens=35), hero='gobelet|pouce /smile +proprio|- @client >cam', dame=None)


def chez_toi_soir(s, f):
    import objets as O
    p = L.chez_toi(s, f, heure='soir'); a = O.boite_camion((.02, -.12, .972), 1.35, 4, True, False); b = O.boite_camion((.02, -.12, .972), 1.35, 4); O.montrer(a, f, ('107', '107:écris')); O.montrer(b, f, ('107:écris', '109+30')); return {**p, 'boi': (.02, -.12, 1.06)}


f.decor('D', chez_toi_soir)
P('D', '107:huit', va((.35, -1.75, 1.78), (.24, -1.6, 1.74), (.10, .2, 1.30), 29), hero='gobelet|repos /smile +liasse50|- @t_n >boi')
P('D', '107:boîte', objet('boi', .78, 8, 30, lens=38, av=.08), hero=None)
P('D', '107:écris', objet('boi', .70, -6, 14, lens=38, av=.08))


def rue(s, f):
    import objets as O
    p = L.rue(s, f, 'soir'); x, y, z = p['panneau']; e = O.feuille_img('vac', [('EN VACANCES', 118, 500, 120, '#22409a', 'mm'), ('retour le 30', 104, 500, 260, '#22409a', 'mm')], (1000, 370), '#fffdf2'); v = O.decalque('vac', e, .62, .23, (x - .02, y - .02, z - .42), (90, 0, 0), .3); O.montrer(v, f, ('108', 'E109')); return p


f.decor('E', rue)
P('E', 108, va((-1.7, 1.1, 1.75), (-1.4, 1.35, 1.72), (-.3, 5.2, 1.40), 25, fstop=9), hero='repos /calm @(-1.5,3.5)->(.05,3.4) >(3,3.4,1.5)')
P('E', '108:poche', pres('hero', 1.45, 12, lens=34), hero='repos|hanche /shock @(.10,3.4) >cam')
P('E', "108:C'est", pres('hero', 1.25, 2, lens=36), hero='coeur|gobelet /laugh +-|cle_r >cam')
P('E', 109, objet((3.67, 4.22, 1.84), 2.05, 10, 0, lens=36, av=.14), hero=None)
P('D', '109:Alors', va((2.0, -1.75, 1.80), (1.8, -1.6, 1.78), (.45, .45, 1.22), 27), hero='lit|gobelet /think +dossier|pen ~assis @a_n >boi')
P('D', '109:tout#1', pres('hero', 1.45, 10, lens=34), hero='menton|gobelet /calm +-|pen >boi')
P('D', '109:quiz', va((-1.35, -1.55, 1.95), (-1.15, -1.45, 1.93), (.6, .75, 1.25), 24, fstop=8), hero='lit|gobelet /tired +dossier|pen >boi')


def dimanche(s, f):
    import objets as O, decor_defauts_lieux as DL
    p = L.chez_toi(s, f, porte=102); po = p['porte']; z = math.degrees(po.rotation_euler.z)
    O.bouger(po, f, [('110', (0, 0, z - 102 * p.get('sens', 1))), ('110:ouvres-0.35', (0, 0, z - 102 * p.get('sens', 1))), ('110:ouvres', (0, 0, z)), ('120:parce', (0, 0, z)), ('E120-0.45', (0, 0, z - 102 * p.get('sens', 1)))], 'BEZIER', 'rotation_euler')
    O.montrer(p['cles'][1], f, ('120:deuxième', 'E120+1')); c = DL.cle3d((0, 0, 0), '#e8303a', 1.25); c.rotation_euler = (math.radians(-90), 0, math.radians(70)); c.location = (.16, -.22, .992); O.montrer(c, f, ('117:pose', '119:pratique')); x, y, zz = p['crochets']
    return {**p, 'cro': (x, y, zz), 'cle_t': (.22, -.20, 1.0), 'seuil': (2.85, .82, 0)}


f.decor('F', dimanche, cast={'malo_b': dict(cle=None)})
# ---- 13 : le double des clés
P('F', 110, va((.55, .35, 1.75), (.72, .42, 1.74), (2.9, .72, 1.52), 28), hero='repos|tend /smile @(1.75,-.05)->(2.05,.05) >seuil', malo='poing|repos /shock @seuil >hero')
P('F', '110:frapper', pres('malo', 1.45, -70, lens=34), malo='poing|repos /shock >hero', hero=None)
P('F', 111, pres('malo', 1.35, -76, lens=35), malo='salut|coeur /grin >hero')
P('F', '111:clés', pres('malo', 1.20, -80, lens=37), malo='repos|coeur /smile >hero')
P('F', 112, va((.75, -1.0, 1.72), (.95, -.92, 1.71), (2.9, -.25, 1.62), 30), hero='repos|pointe /smile @(2.45,.25) >cro', malo=None)
P('F', '112:crochet', objet('cro', .95, -90, 3, lens=40, av=.14), hero=None)
P('F', 113, va((-.35, -1.75, 1.72), (-.22, -1.62, 1.70), (.95, .75, 1.40), 28), malo='hausse /smile @(1.20,.85) >hero', hero='repos /smile @(.10,.85) >malo')
P('F', '113:Et', pres('malo', 1.45, -14, lens=34), malo='gobelet|gobelet /smile +ratures|- >hero', hero=None)
P('F', 114, pres('hero', 1.45, 14, lens=34), hero='repos|tend /smile +-|dossier >malo', malo=None)
P('F', '114:Il', pres('hero', 1.30, 4, h=-.10, lens=35), hero='index_haut|gobelet /smile +-|menu_fini >cam')
P('F', "114:j'ai", pres('hero', 1.40, 16, lens=34), hero='pouce|gobelet /smile_closed +-|menu_fini >malo')
P('F', 115, pres('malo', 1.40, -10, lens=35), malo='gobelet|repos /triste +ratures|- >hero', hero=None)
P('F', 116, epaule('malo', 'hero', -1, ecart=1.35, lens=31), hero='pouce|repos /smile +- >malo', malo='repos /triste +- >hero')
P('F', '116:prévu', pres('hero', 1.25, 12, lens=36), hero='mains_hanches /smile_closed >malo', malo=None)
P('F', 117, pres('malo', 1.45, -8, lens=34), malo='repos /triste >hero', hero=None)
P('F', '117:enlève', pres('malo', 1.25, -4, lens=36), malo='coeur|coeur /triste >cam')
P('F', '117:pose', objet('cle_t', .82, 4, 34, lens=38, av=.12), malo=None)
P('F', '117:côté', va((.95, -1.7, 1.55), (.85, -1.55, 1.52), (.75, .7, 1.30), 30), malo_b='tend|repos /triste @(1.20,.85) >cle_t', hero='repos /smile @(.10,.85) >cle_t')
P('F', 118, va((.55, .25, 1.72), (.65, .30, 1.72), (2.7, .72, 1.52), 30), malo_b='repos|tend /triste @(2.55,.62) >hero', hero=None)
P('F', '118:Au', pres('malo_b', 1.25, -78, lens=36), malo_b='repos|hausse /smile >hero')
P('F', 119, pres('hero', 1.40, 14, lens=35), hero='repos|gobelet /smile_closed +-|cle_r @(.10,.85) >malo_b', malo_b=None)
P('F', 120, va((1.05, -1.1, 1.72), (1.2, -1.0, 1.72), (3.2, -.35, 1.68), 31), hero='repos|tend /smile +- @(2.60,-.05) >cro')
P('F', '120:deuxième', objet('cro', .95, -90, 3, lens=40, av=.12), hero=None)
P('F', '120:parce', va((3.0, -1.25, 1.70), (2.95, -1.35, 1.70), (2.3, .75, 1.52), 25), hero='mains_hanches /smile_closed @(2.45,-.30) >cro', malo_b='repos /triste @(2.90,.82) >dos')
f.jouer()
