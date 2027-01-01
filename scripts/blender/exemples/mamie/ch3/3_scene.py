# Chapitre 3 (répliques 46 à 70) : les chaussures, la cuillère, le 3 (scène 0 rejouée), le portail, la vaisselle. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import roles as RO
from commun import ASS, CHI, KID, cuisine, defile, lieu, nombres, defauts
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan
CAP = {'hero_c': dict(casquette=True), 'hero_b': dict(basse=True)}   # hero_c : la casquette de Papi ; hero_b : visière sur les yeux ; hero : tête nue


def defauts(nom):   # objets de « DÉFAUTS » (écran de téléphone, cartons plein cadre)
    import importlib.util
    q = importlib.util.spec_from_file_location('def_' + nom, str(ICI.parents[1] / 'defauts' / f'{nom}.py')); m = importlib.util.module_from_spec(q); q.loader.exec_module(m); return m


# ---------------------------------------------------------------- A : la rue de Mamie, un dimanche
def rue(s, f):
    import decor_mamie_lieux as ML, objets as O
    p = lieu(s, f, 'dehors', 'jour', casq=True); z = .10
    for i, (g, c, b, a, e, d) in enumerate((('noir', '#22202e', '#4a4a5e', '46:chaussures-0.3', '46:Mon-0.1', 1), ('noir', '#8a3a2a', '#5a4a48', '46:chaussures-0.3', '46:Mon-0.1', -1), ('mocassin', '#7a4424', '#3a3f58', '46:Mon-0.1', '46:Karim-0.1', 1), ('baskets', '#3fae5a', '#2f5a8a', '46:Karim-0.1', '47', 1))):
        o = ML.souliers((0, -6.2, z), 90 * d, c, genre=g, bas=b); O.montrer(o, f, (a, e)); y = -6.2 + .45 * (i == 1); O.marche(o, f, a, e, ((-1.15 if i < 2 else -.62) * d, y, z), (.95 * d if i < 2 else .62, y, z))
    q = ML.souliers((.96, -.52, .37), 0, '#c86ae0', genre='pantoufles', bas='#4a4a68'); O.montrer(q, f, ('47', '47:Parce-0.1'))
    sc = ML.scooter((.6, -8.0, 0), 0); O.montrer(sc, f, ('55', '63')); O.bouger(sc, f, [('55', (-3.2, -8.0, 0)), ('55:Ce-0.1', (.6, -8.0, 0)), ('62:sonner', (.6, -8.0, 0)), ('63', (7.5, -8.0, 0))], 'LINEAR')
    r = p['porte'].rotation_euler.z; O.bouger(p['porte'], f, [('55', (0, 0, 0)), ('63', (0, 0, 0)), ('63+0.35', (0, 0, -100))], quoi='rotation_euler')
    p['apres'] = lambda: nombres(f, [('mamie_f', [('55', '3'), ('55:devenu-0.15', '2'), ('63', '2')], CHI, dict(fois=False, taille=1.0, pulse=[('55:devenu-0.15', '55:devenu+0.8'), ('57', '57:Ce')])), ('mamie', [('55', '3'), ('62', '2')], CHI, dict(taille=1.0))])
    return {**p, 'pas': (.96, -1.35, .05), 'q': (.96, -5.9, .10), 'm1': (1.6, -6.5, .10), 'm2': (.2, -6.5, .10), 'selle': (.24, -8.0, .93), 'pres_s': (1.55, -7.35, 0), 'tete': (-2.46, .62, 2.25), 'arret': (-2.6, -6.3, .10)}


f.decor('A', rue, cast={**CAP, 'hero_s': dict(casquette=True, sac=False)})
P('A', 46, pres('hero_b', 1.55, 6, v=-.02, lens=33), hero_b='repos /neutral @(-2.2,-6.3)->(-1.7,-6.3) >cam ; [46:casquette] repos|visiere /smirk')
P('A', '46:chaussures-0.3', va((-.9, -7.75, .42), (-.6, -7.75, .42), (0, -6.0, .36), 33), hero_b=None)
P('A', '46:Mon-0.1', va((-.35, -7.35, .34), (.0, -7.35, .34), (.10, -6.2, .32), 36))
P('A', '46:Karim-0.1', va((-.25, -7.25, .32), (.1, -7.25, .32), (.20, -6.2, .28), 38))


# ---------------------------------------------------------------- B : la cuisine de Mamie, comme à la scène 0
def cuis(s, f):
    import objets as O
    p = cuisine(s, f, 'adulte'); O.montrer(p['casquette_o'], f, ('51:casquette+0.5', '63'), ('65', '71'))
    import decor_mamie as DM
    a = DM.assiette((-.44, .62, .752), True); O.montrer(a, f, ('52', '53'), ('54:refroidit-0.05', '55')); v = DM.assiette((-1.55, 2.40, .95), False); O.montrer(v, f, ('66:mets+0.3', '67'))
    T = O.mousse((-1.68, 2.66, .955), 60, .34, bulles=16, f=f, quand=('68', '70')); [O.montrer(o, f, ('68-0.2', '70')) for o in T]
    cu = defauts('lieux').ecran('cui', O.cuillere_reflet('3'), .66, .484, (-.10, .40, 1.50), (-.10, -.52, 1.55), .5); O.montrer(cu, f, ('52:Et-0.1', '53'))
    p['apres'] = lambda: nombres(f, [('mamie', [('53', '3')], CHI, dict(fois=True, taille=1.2, pulse=[('53:reste', '54')], plages=[('53', '54')])), ('mamie', [('54', '3')], 112, dict(fois=True, taille=.8, plages=[('54', '55')])), ('mamie', [('58', '2'), ('69', '2')] + defile(f, '69:tourner-0.1', '69:5', 2, 5) + defile(f, '69:12-0.25', '69:12', 6, 12) + defile(f, '69:18-0.25', '69:18', 13, 18), CHI, dict(taille=.9, plages=[('58', '70')], pulse=[('69:tourner-0.1', '70')])), ('mamie_a', [('58', '2')], CHI + ASS, dict(taille=.9))])
    return {**p, 'ev_m': (-1.18, 2.02, 0), 'ev_l': (-2.02, 2.02, 0), 'ev_s': (-1.55, 1.95, 0), 'bol': (-.44, .62, .80), 'buffet': (-1.9, .9, 0), 'chaise_l': (-.98, .62, 1.3), 'evier_v': (-1.68, 2.66, 1.0)}


f.decor('B', cuis, cast=CAP)
P('A', 47, va((.96, -2.35, .72), (.96, -2.05, .68), (.96, -.45, .52), 34))
P('B', '47:Parce-0.1', duo('hero_b', 'mamie', 1.95, -20, v=.0, h=.04, lens=30), hero_b='repos|gobelet /nervous +-|- ~assis @leo >cam', mamie='tend|repos /stern ~penche @(-1.55,.95,0) >hero_b')


# ---------------------------------------------------------------- C : le bus qui passe devant chez Mamie sans s'arrêter
def bus(s, f):
    import objets as O
    OD, L = defauts('objets'), defauts('lieux'); p = lieu(s, f, 'bus_dedans', f.fps, 10); v = p['vue']; v.animation_data_clear(); O.bouger(v, f, [('48', (5.6, v.location.y, v.location.z)), ('48:Depuis', (-3.0, v.location.y, v.location.z)), ('49', (6.0, v.location.y, v.location.z)), ('50', (-1.0, v.location.y, v.location.z)), ('50:Donc', (3.5, v.location.y, v.location.z)), ('51', (.4, v.location.y, v.location.z))], mode='LINEAR')
    c, w = (.55, -1.35, 1.50), (.55, -.45, 1.42); T = ['48:écris-0.1', '48:le-0.05', '48:même+0.1', '48:message+0.1', '49']
    for i in range(4): t = L.ecran(f'sms{i}', OD.telephone(f'mamie{i}', 'Mamie', [('Dimanche prochain,\npromis', 'd')] * (i + 1) if 0 else sum([[('Tu viens dimanche ?', 'g'), ('Dimanche prochain,\npromis', 'd')]] * (i + 1), [])[-6:], heure='18:02'), .30, .50, w, c, .5); O.montrer(t, f, (T[i], T[i + 1]))
    ca = (-.45, -1.30, 1.60)   # la caméra du regard au spectateur
    for nom, png, l, h, pos, a, b in (('un', O.chiffre('1')[0], .30 * O.chiffre('1')[1], .30, (.12, -.20, 1.80), '49:es-0.1', '49:voilà'), ('trois', O.chiffre('300')[0], .26 * O.chiffre('300')[1], .26, (.10, -.20, 1.80), '49:voilà', '50'), ('bt', O.bouton(), .42, .121, (.12, -.20, 1.54), "49:si#1-0.1", '49:voilà'), ('bt2', O.bouton(True), .42, .121, (.105, -.20, 1.54), '49:voilà', '50')): o = L.ecran(nom, png, l, h, pos, ca, .6); O.montrer(o, f, (a, b)); O.bouger(o, f, [(a, .6), (f.t(a) + .14, 1.15), (f.t(a) + .24, 1.0)], quoi='scale')
    p.pop('vue'); return {**p, 'vue_p': (1.4, 1.0, 1.45), 'l': (-.45, .52, .60), 'ecran': w}


f.decor('C', bus, cast=CAP)
P('C', 48, va((.95, -1.70, 1.62), (.80, -1.50, 1.60), (-.10, .60, 1.40), 26), hero_c='repos|menton /smirk ~assis @l >vue_p')
P('C', '48:Depuis-0.1', pres('hero_c', 1.25, 14, v=.04, lens=33), hero_c='gobelet|repos /nervous +tel|- ~assis @l >(-.2,-.4,.9)')
P('C', '48:écris-0.1', va((.55, -1.33, 1.50), (.55, -1.27, 1.49), (.55, -.45, 1.42), 38), hero_c=None)
P('C', 49, va((-.45, -1.30, 1.60), (-.44, -1.20, 1.60), (-.22, .52, 1.55), 27), hero_c='visiere|repos /smile ~assis @l >cam ')
P('C', '49:Tu-0.1', va((-.45, -1.24, 1.60), (-.44, -1.18, 1.60), (-.20, .52, 1.56), 29), hero_c='repos|paume /smile ~assis @l >cam ; [49:Mais] repos|paume /grin')
P('C', 50, pres('hero_c', 1.30, 8, v=.04, lens=33), hero_c='telephone|repos /shock +tel|- ~assis @l >cam ')
P('C', '50:sa-0.1', pres('hero_c', 1.12, -14, v=.03, lens=35), hero_c='telephone|repos /nervous >g')
P('A', '50:Donc-0.1', va((-.9, -9.0, 1.5), (-.4, -8.7, 1.5), (-.3, -5.6, 1.35), 25), hero_c='repos|repos /smile +-|sac_sport @(-1.5,-6.3)->(.75,-6.0) >porte_v')


# ---------------------------------------------------------------- la casquette, la cuillère, le 3
P('B', 51, duo('hero_c', 'mamie', 1.95, -20, v=.02, h=.04, lens=30), hero_c='repos|repos /nervous ~assis @leo >cam', mamie='tend|repos /stern ~penche @(-1.55,.95,0) >hero_c', hero_b=None)
P('B', '51:casquette+0.5', pres('hero', 1.35, 60, v=.02, lens=34), hero_c=None, mamie=None, hero='repos|repos /shock ~assis @leo >cam')
P('B', 52, va((.05, -.75, 1.62), (-.05, -.60, 1.62), (-.93, .62, 1.42), 29), hero='repos|gobelet /nervous +-|cuillere ~assis @leo >bol')
P('B', '52:cuillère-0.3', pres('hero', 1.15, 48, v=-.02, lens=36), hero='repos|gobelet /think +-|cuillere ~assis @leo >g')
P('B', '52:Et-0.1', va((-.10, -.52, 1.55), (-.10, -.42, 1.55), (-.10, .40, 1.50), 40), hero=None)
P('B', 53, pres('hero', 1.45, 78, lens=34), hero='repos|gobelet /shock +-|fourchette ~assis @leo >(.92,1.42,1.7)', mamie=None)
P('B', '53:reste-0.35', va((.30, .52, 1.60), (.50, .72, 1.61), (1.55, 1.72, 1.66), 30), hero=None, mamie='repos|coeur /smile ~droit @chaud >cam')
P('B', 54, epaule('hero', 'mamie', -1, recul=1.35, ecart=1.35, h=.10, lens=30), hero='repos|gobelet /shock +-|fourchette ~assis @leo >mamie', mamie='repos|paume /calm +-|assiette_chaude @sert >tete_leo ; [54:Mange] repos|paume /smile +-|assiette_chaude >hero')
P('B', '54:refroidit-0.05', va((1.26, -.24, 1.74), (1.10, -.14, 1.72), (-.70, .98, 1.47), 27), hero='repos|gobelet /nervous +-|fourchette ~assis @leo >mamie', mamie='tend|repos /smile_closed +-|- @sert >hero')


# ---------------------------------------------------------------- le 3 devient 2
P('A', 55, va((3.0, -10.6, 1.7), (2.7, -10.3, 1.7), (.3, -7.9, 1.25), 29), hero_c=None, karim='bras_haut|volant /laugh +- ~assis @(-3.56,-8.0,.93)->selle >cam')
P('A', '55:Ce-0.1', pres('hero', 1.45, 4, v=.04, lens=33), karim=None, hero='repos|pouce /smile ~droit @pas >cam')
P('A', "55:J'embrasse-0.1", va((.96, -3.1, 1.75), (.96, -2.85, 1.75), (.96, -.5, 1.55), 30), hero='tend|repos /smile_closed ~penche @(.50,-1.05,.05) >mamie', mamie='tend|repos /smile_closed @(1.34,-.50,.37) >hero')
P('A', '55:dis-0.1', va((1.0, -7.9, 1.62), (.98, -7.5, 1.62), (.95, -3.8, 1.40), 32), hero='repos|salut /grin ~droit @(.96,-2.6,.05)->(.96,-4.7,.05) >cam', mamie=None)
P('A', '55:quand-0.25', pres('hero', 1.35, 150, v=.04, lens=34), hero='repos /smile @portail_d >porte_v')
P('A', '55:le#1-0.1', va((-.6, -3.6, 1.72), (-.9, -3.1, 1.76), (-2.2, .3, 1.98), 32), hero=None, mamie_f='repos|salut /smile +torchon|- @fen_m >cam')
P('A', 56, pres('hero', 1.65, 178, v=.0, lens=30), mamie_f=None, hero='bras_haut|bras_haut /shock @portail_h >tete', voisin='repos /suspicious @(.05,-7.5,0) >hero')
P('A', '56:Je-0.1', va((.72, -4.05, 1.72), (.80, -4.2, 1.72), (.99, -6.0, 1.50), 27), hero='index_haut|repos /talk ~droit >tete', voisin='repos /suspicious ~droit @(.05,-7.5,0) >hero')
P('A', '56:mercredi-0.35', pres('hero', 1.30, 172, v=.04, lens=34), voisin=None, hero='victoire|bras_haut /grin >cam')
P('A', 57, va((-1.6, -2.4, 1.86), (-1.75, -2.0, 1.90), (-2.4, .3, 2.05), 34), hero=None, mamie_f='repos|repos /calm +torchon|- @fen_m >(-.5,-3,1.2)')
P('A', '57:Ce-0.1', pres('hero', 1.35, 176, v=.04, lens=34), mamie_f=None, hero='repos|repos /sad >tete')
P('A', '57:Il-0.1', va((-2.15, -1.55, 1.95), (-2.2, -1.35, 1.98), (-2.42, .4, 2.12), 38), hero=None, mamie_f='repos|repos /calm +torchon|- @fen_m >cam')
P('B', 58, va((-.2, .55, 1.62), (-.45, .75, 1.62), (-1.60, 2.10, 1.42), 28), hero=None, mamie_f=None, mamie='gobelet|repos /sad +assiette_propre|torchon ~droit @ev_s >(-1.0,1.0,.9)')
P('B', '58:range-0.2', va((-.5, -.9, 1.65), (-.6, -.7, 1.65), (-1.7, 2.1, 1.55), 27), mamie='tend|repos /triste +assiette_propre|- @ev_s >dos')
P('B', "58:s'assoit-0.4", va((-2.05, -.10, 1.62), (-1.95, .0, 1.60), (.60, .66, 1.20), 25), mamie=None, mamie_a='repos|repos /triste ~assis @mamie_s >chaise_l')
P('A', 59, duo('karim', 'hero', 2.3, 0, v=-.02, lens=30), mamie_f=None, karim='tend|volant /talk +casque|- ~assis @selle >hero', hero='repos /think ~droit @pres_s >karim')
P('A', 60, pres('hero', 1.35, 10, v=.04, lens=34), karim=None, hero='gobelet|repos /neutral +casque|- @pres_s >(.3,-8.6,1.3)')
P('A', '60:fenêtre-0.35', pres('hero', 1.35, 166, v=.04, lens=34), hero='gobelet|repos /sad +casque|- @pres_s >tete')
P('A', '60:et-0.1', duo('karim', 'hero', 2.2, 0, v=-.02, lens=31), karim='tend|repos /shock +- ~assis @selle >hero', hero='tend|repos /smile +casque|- @pres_s >karim')
P('A', 61, va((1.7, -10.9, 1.6), (1.6, -10.6, 1.6), (.85, -6.8, 1.35), 30), karim='repos|gobelet /shock +casque|- ~assis @selle >hero', hero='repos|salut /neutral +- @(1.2,-6.3,.10)->(.96,-4.6,.05) >dos')
P('A', 62, va((2.45, -3.25, 1.85), (2.35, -3.0, 1.85), (1.15, -.75, 1.72), 28), hero='tend|repos /nervous +- ~droit @(.92,-.95,.20) >(1.7,-.1,1.55)', karim='volant|volant /sad +- ~assis @selle')
P('A', '62:sonner', va((1.6, -3.2, 1.8), (1.9, -3.2, 1.8), (2.2, -8.0, 1.15), 24), hero=None, karim='volant|salut /smile ~assis @selle->(7.14,-8.0,.93) >g')


# ---------------------------------------------------------------- la vaisselle
P('A', 63, va((.80, -2.75, 1.62), (.82, -2.45, 1.62), (.96, .5, 1.58), 32), karim=None, mamie='gobelet|repos /shock +torchon|- ~droit @(.96,.40,.345) >cam')
P('A', 64, pres('hero', 1.40, 6, v=.03, lens=33), mamie=None, hero='repos|coeur /shock ~effort @(.92,-1.0,.20) >cam ; [64:La] mains_hanches /grin ~droit')
P('B', 65, va((-.1, .45, 1.62), (-.22, .60, 1.62), (-1.5, 2.1, 1.50), 27), mamie_a=None, mamie='repos|paume /stern ~droit @ev_m >hero', hero='repos|repos /nervous ~droit @(-2.15,1.85,0) >evier_v')
P('B', 66, va((-.45, .35, 1.65), (-.6, .5, 1.65), (-2.0, 2.0, 1.55), 30), hero='tend|repos /think +assiette_propre|- ~droit @ev_l >cam')
P('B', '66:mets-0.1', objet((-1.60, 2.52, .96), 1.15, 12, 44, lens=34), hero=None)
P('B', 67, pres('mamie', 1.35, -14, v=.03, lens=34), mamie='mains_hanches /suspicious ~droit @ev_m >hero ; [67:moment] mains_hanches /smile')
P('B', '67:Puis-0.1', va((1.7, -1.4, 1.65), (1.5, -1.2, 1.64), (-.3, 1.2, 1.40), 27), mamie='tend|tend /smile +-|soupiere @buffet=>(-2.15,1.30,0) >hero', hero='repos /shock ~droit @(-1.35,1.85,0) >mamie')
P('B', '67:elle#2-0.1', pres('hero', 1.45, 10, v=-.04, lens=32), mamie=None, hero='gobelet|gobelet /shock +soupiere|- ~choc @ev_l >cam')
P('B', 68, va((-1.65, -.95, 1.72), (-1.65, -.60, 1.70), (-1.6, 2.2, 1.40), 27), hero='repos /smile +- ~droit @ev_l >dos', mamie='repos /smile ~droit @ev_m >dos')
P('B', '68:Elle-0.1', va((-.3, .35, 1.66), (-.45, .45, 1.66), (-1.6, 2.05, 1.52), 29), mamie='paume|gobelet /laugh +-|verre @ev_m >hero', hero='repos|repos /smile +- @ev_l >mamie')
P('B', '68:exprès-0.1', pres('hero', 1.35, 24, v=.03, lens=34), mamie=None, hero='repos|coeur /laugh @ev_l >cam')
P('B', 69, va((-.5, .30, 1.70), (-.62, .42, 1.72), (-1.45, 2.05, 1.66), 30), hero='repos|repos /smile @ev_l >mamie', mamie='paume|repos /talk +- @ev_m >hero')
P('B', '69:tourner-0.1', pres('mamie', 1.65, -16, h=.02, v=.26, lens=33), hero=None, mamie='paume|repos /laugh @ev_m >cam')


# ---------------------------------------------------------------- D : la rue, le soir, 21
def soir(s, f):
    p = lieu(s, f, 'dehors', 'soir', heure='soir', casq=True); p['apres'] = lambda: nombres(f, [('mamie', [('70', '21')], CHI, dict(taille=1.0, pulse=[('70:21-0.2', 'E70')]))]); return p


f.decor('D', soir)
P('D', 70, va((-1.9, -9.6, 1.6), (-1.6, -9.4, 1.6), (-.6, -6.2, 1.35), 28), hero='repos|repos /grin @(.8,-6.3)->(-1.9,-6.3) >cam')
P('D', '70:sans-0.1', pres('hero', 1.50, -8, v=.04, lens=33), hero='repos|repos /laugh ~danse @(-1.9,-6.3) >cam')
P('D', '70:il-0.1', va((-1.2, -3.4, 1.80), (-1.35, -2.9, 1.84), (-2.3, .3, 2.0), 32), hero=None, mamie='repos|salut /smile_closed ~droit @fen_m >cam')
f.jouer()
