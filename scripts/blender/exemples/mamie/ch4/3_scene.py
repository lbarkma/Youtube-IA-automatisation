# Chapitre 4 (répliques 71 à 107) : Karim, Gérard, la voiture verte, dix-huit jours, le dimanche entouré. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import roles as RO
from commun import ASS, CHI, KID, cuisine, dans_voiture, defauts, gerard, lieu, nombres
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan


# ---------------------------------------------------------------- A : le palier de Léo ; B : chez Léo
f.decor('A', lambda s, f: defauts('lieux').palier(s, f, heure='soir', avec_armoire=False), cast={'karim_s': dict(foot=True, sol=1)})
P('A', 71, va((.35, -1.9, 1.62), (.10, -1.75, 1.55), (-1.55, .0, 1.12), 27), hero='hausse|repos /shock ~penche @(-.95,.30) >karim_s', karim_s='repos|gobelet /sad +-|sachet_glace ~assis @(-2.0,.15,.05) >hero')
P('A', '71:Et-0.1', pres('karim_s', 1.45, 12, v=.12, lens=33), hero=None, karim_s='repos|gobelet /pained +-|sachet_glace ~assis >cam')


def chez_leo(s, f):
    import objets as O
    L = defauts('lieux'); p = L.chez_toi(s, f, lum='soir', heure='soir', crochets_=1, cles=(False,), bureau=False); c, w = (.62, -1.60, 1.62), (.62, -.72, 1.46)
    t = L.ecran('visites', O.visites(), .30, .50, w, c, .5); O.montrer(t, f, ('77:tout-0.1', '78'))
    p['apres'] = lambda: nombres(f, [('karim_a', [('72', '9400'), ('E94', '9399')], 95 + ASS, dict(taille=.9, plages=[('73', '78')], pulse=[('75', '76')]))]); return p


f.decor('B', chez_leo, cast={'karim_a': dict(foot=True), 'karim_d': dict()})
P('B', 72, va((-.35, -2.0, 1.70), (-.20, -1.75, 1.68), (.35, .05, 1.40), 25), karim_a='bras_haut|gobelet /cry_open +-|sachet_glace ~assis @a_o >hero', hero='repos|repos /nervous ~assis @a_e >karim_a')
P('B', '72:cousin-0.1', pres('karim_a', 1.35, -6, v=.0, lens=34), hero=None, karim_a='tend|gobelet /angry +-|sachet_glace ~assis >cam ; [72:lunettes] deux_pouces /sad +-|-')
P('B', 73, pres('hero', 1.35, 8, v=.02, lens=34), karim_a=None, hero='repos|coeur /nervous ~assis @a_e >(-.4,.05,2.35)')
P('B', 74, duo('karim_a', 'hero', 2.55, 0, v=.04, lens=30), karim_a='paume|repos /smirk ~assis @a_o >hero', hero='repos|repos /shock ~assis >karim_a')
P('B', '74:Je#1-0.1', pres('karim_a', 1.50, -4, h=.02, v=.20, lens=34), hero=None, karim_a='coeur|index_haut /think ~assis >cam')
P('B', 75, pres('hero', 1.25, 6, v=.02, lens=35), karim_a=None, hero='repos|pointe /smile ~assis >(-.4,.05,2.35)')
P('B', 76, pres('karim_a', 1.75, -4, h=.02, v=.20, lens=31), hero=None, karim_a='bras_haut|bras_haut /shock ~assis >cam ; [76:coloc] tend|tend /grin')
P('B', 77, va((-.35, -2.0, 1.70), (-.25, -1.85, 1.68), (.45, .05, 1.42), 26), hero='repos|menton /tired ~assis >cam', karim_a='tend|repos /grin +tel|- ~assis >hero')
P('B', '77:tout-0.1', va((.62, -1.58, 1.62), (.62, -1.50, 1.61), (.62, -.72, 1.46), 38), hero=None, karim_a=None)
P('B', 78, duo('karim_a', 'hero', 2.45, 0, v=.04, lens=30), hero='repos|facepalm /tired ~assis >cam', karim_a='hausse|repos /smirk ~assis >hero')


# ---------------------------------------------------------------- C : chez Mamie, le lendemain soir : la radio, le rami, le poêle
def cuis(s, f):
    import objets as O
    p = cuisine(s, f, 'adulte', heure='soir', couvert=False, chaud=True); gerard(s, f, (.16, 2.955, 1.17), (('79', 'juge'), ('84', 'rond'), ('85', 'juge')), .31, [('84', '86')], toque=[('84:tous', '84:tous+0.16'), ('84:tous+0.3', '84:tous+0.46'), ('84:tous+0.6', '84:tous+0.76')], regard=[('84', -.6)], haut=[('84', -.5)])
    a = O.part_raisins((-.42, .60, .752)); O.montrer(a, f, ('85', '86')); g = O.gateau((.10, .55, .752)); O.montrer(g, f, ('81', '86'))
    p['apres'] = lambda: nombres(f, [('mamie', [('79', '21')], CHI, dict(taille=.9)), ('mamie_a', [('79', '21')], CHI + ASS, dict(taille=.85))])
    return {**p, 'radio': (-2.7, -1.70, 1.1), 'pres_r': (-1.95, -1.55, 0), 'po': (-1.62, -.45, 0), 'po_v': (-2.5, .35, 1.1), 'fen': (.30, 2.15, 0), 'reb': (.16, 2.9, 1.3), 'part': (-.42, .60, .77), 'mur': (-1.2, -.35, 0)}


f.decor('C', cuis)
P('C', 79, va((.0, -2.1, 1.65), (-.1, -1.8, 1.65), (.05, 1.6, 1.42), 26), mamie='tend|repos /smile @table_n >hero', hero='repos|salut /smile @(-.75,1.55) >mamie')
P('C', '79:parle-0.1', pres('mamie', 1.55, 60, v=.12, lens=32), hero=None, mamie='index_haut|repos /angry @pres_r >radio')
P('C', '79:triche-0.1', pres('mamie_a', 1.50, -24, v=.10, lens=33), mamie=None, mamie_a='gobelet|gobelet /smug +cartes|carte ~assis @mamie_s >cam')
P('C', '79:quelqu-0.1', va((-.9, .10, 1.35), (-1.25, .16, 1.32), (-2.5, .35, 1.12), 30), mamie_a=None)
P('C', 80, va((-.05, -1.7, 1.62), (-.15, -1.5, 1.62), (-1.60, .10, 1.42), 28), hero='tend|repos /scared +cuillere_bois|- ~choc @(-1.35,.05) >g')
P('C', 81, pres('mamie_a', 1.55, -18, v=.10, lens=32), hero=None, mamie_a='gobelet|repos /calm +cartes|- ~assis @mamie_s >(.3,.4,1.0)')


# ---------------------------------------------------------------- D : le toit
def toit(s, f):
    p = lieu(s, f, 'toit_gerard'); gerard(s, f, (0, -.06, 1.42), (('82', 'dort'), ('82:pigeon', 'indigne'), ('82:nid', 'juge'), ('82:Papi', 'triste')), .62, gonfle=[('82:pigeon-0.1', 0), ('82:pigeon+0.2', 1), ('82:nid', .3)], regard=[('82', .6), ('82:nid', -.7), ('82:Papi', .5)]); return {**p, 'g': (0, -.06, 1.85)}


f.decor('D', toit)
P('D', 82, va((.75, -3.0, 2.05), (.55, -2.55, 2.0), (0, 0, 1.78), 32))
P('D', '82:nid-0.3', va((-1.9, -3.7, 2.7), (-2.3, -3.9, 2.8), (0, .2, 1.65), 26))
P('C', '82:Depuis-0.1', va((-1.35, .10, 1.42), (-1.55, .16, 1.38), (-2.52, .35, 1.10), 33), mamie_a=None)
P('C', 83, pres('hero', 1.45, 40, v=.02, lens=33), hero='tend|repos /sad ~droit @po >po_v ; [83:hiver] tend|repos /shock >mamie')
P('C', 84, pres('mamie', 1.45, -30, v=.14, lens=33), hero=None, mamie='hausse|repos /neutral ~droit @fen >cam')
P('C', '84:lui-0.1', va((-.55, 1.35, 1.62), (-.40, 1.50, 1.60), (.18, 2.95, 1.46), 33), mamie=None)
P('C', '84:tous-0.35', va((.62, 1.75, 1.55), (.55, 1.9, 1.54), (.17, 2.95, 1.42), 36))
P('C', 85, duo('hero_a', 'mamie_a', 2.35, 0, v=.10, lens=30), hero_a='gobelet|repos /neutral +cuillere|- ~assis @leo >part', mamie_a='tend|repos /smile_closed ~assis @mamie_s >hero_a')
P('C', "85:raisins-0.35", objet('part', .72, -6, 46, lens=38, av=.12), hero_a=None, mamie_a=None)
P('C', '85:petit-0.1', pres('hero_a', 1.30, 36, v=-.02, lens=34), hero_a='gobelet|repos /sad +cuillere|- ~assis @leo >part')
P('C', '85:et-0.1', va((.42, 1.75, 1.58), (.38, 1.95, 1.56), (.17, 2.95, 1.44), 38), hero_a=None)


# ---------------------------------------------------------------- E : le garage, la bâche
def garage(s, f):
    import effets_toi as FX, objets as O
    p = dans_voiture(lieu(s, f, 'garage', bache=True), haut=.12); b = p.pop('bache'); O.montrer(b, f, ('86', '86:petite+0.9')); O.bouger(b, f, [('86', (0, 0, 0)), ('86:petite', (0, 0, 0)), ('86:petite+0.35', (-2.4, -.2, .45)), ('86:petite+0.9', (-6.5, -.6, -.4))], 'LINEAR'); FX.poussiere(s.sc, f.fps, f.t('86:petite') + .15, (.6, -1.5, 1.2), 12, .2, .8)
    g = O.gateau((*p['bord'][:2], p['bord'][2] + .02), 1.0); O.montrer(g, f, ('88:pose+0.15', '90'))
    p['apres'] = lambda: nombres(f, [('mamie_g', [('86', '20')], CHI, dict(taille=.9)), ('mamie', [('86', '20')], CHI + ASS, dict(taille=.7))]); return {**p, 'cote': (-.6, -2.0, 0), 'cote2': (1.0, -2.05, 0), 'gat': (*p['bord'][:2], p['bord'][2] + .08)}


f.decor('E', garage)
P('E', 86, va((3.2, -2.95, 1.72), (2.95, -2.85, 1.70), (.2, -1.4, 1.38), 27), hero='repos|gratte /nervous @cote >mamie_g', mamie_g='mains_hanches /suspicious @cote2 >hero')
P('E', "86:raté-0.1", pres('hero', 1.40, 4, v=.03, lens=34), mamie_g=None, hero='v|repos /sad @cote >cam')
P('E', '86:Alors-0.1', va((3.4, -2.8, 1.85), (3.2, -2.7, 1.80), (-.2, -.2, 1.05), 24), hero='repos|repos /shock @(-1.9,-2.3) >mamie_g', mamie_g='tend|repos /smile @(2.0,-2.1) >hero')
P('E', '86:petite-0.1', va((3.6, -2.7, 1.75), (3.35, -2.6, 1.70), (.1, .0, 1.05), 24), hero=None, mamie_g=None)
P('E', 87, va((3.55, -2.35, 1.72), (3.35, -2.25, 1.70), (.1, -.2, 1.42), 32), mamie='tend|repos /smile ~assis @passager >cam ; [87:Tu] coeur|coeur /grin +-|sac')
P('E', 88, va((3.35, .85, 1.78), (3.15, .78, 1.76), (.35, .0, 1.42), 33), mamie='tend|repos /calm ~assis @passager >gat', hero='volant|volant /nervous ~assis @siege >gat')
P('E', '88:juste-0.1', objet('gat', 1.15, 78, 16, lens=36, av=.1), mamie=None, hero='volant|volant /scared ~assis @siege >gat')
P('E', 89, va((2.75, -1.25, 1.72), (2.60, -1.2, 1.71), (.2, -.46, 1.45), 36), hero=None, mamie='index_haut|repos /stern ~assis @passager >cam')


# ---------------------------------------------------------------- F : dans les rues du village ; G : le retour, la nuit tombe
def route(s, f):
    import objets as O
    t = f.t; p = dans_voiture(lieu(s, f, 'roule', f.fps, [(t('90'), 0), (t('90:démarre'), 0), (t('90:démarre') + .35, 2.2), (t('90:démarre') + .7, 2.5), (t('91'), 2.6), (t('91:première'), 2.8), (t('91:première') + 1.6, 7), (t('91:Troisième') if 0 else t('91:tour'), 16), (t('91:freine'), 36), (t('91:doucement') + .5, 41), (t('93'), 41.5)]), haut=.12)
    b = p['bord']; g = O.gateau((b[0], b[1] - .25, b[2] + .02), 1.0); O.montrer(g, f, ('90', '90:finit+0.05'), ('91', '92:Quand')); O.saute(g, f, [('90', (b[0], b[1] - .25, b[2] + .02)), ('90:démarre+0.1', (b[0], b[1] - .25, b[2] + .02)), ('90:finit+0.05', (b[0] - .75, b[1] - .45, b[2] + .02))], g=9.0); O.bouger(g, f, [('91-0.05', (b[0], b[1], b[2] + .02))]); [setattr(k, 'interpolation', 'CONSTANT') for k in ()]
    x, y, z = p['toit_v']; gerard(s, f, (x - .1, y, z - .01), (('91', 'dort'),), .46, [('91', '93')], gonfle=[('91', .5)])
    return {**p, 'gat': (b[0], b[1], b[2] + .1), 'gg': (x - .1, y, z + .28), 'loin': (30, -1.6, 1.3)}


f.decor('F', route)
P('F', 90, va((3.35, -1.60, 2.0), (3.25, -1.60, 2.0), (.2, -1.6, 1.50), 33), hero='volant|volant /gonfle ~assis @siege >loin', mamie='gobelet|repos /calm +-|sac ~assis @passager >loin', secousse=[(8, 12, 16, .05, 0)])
P('F', '90:finit-0.05', va((2.7, -2.75, 1.85), (2.55, -2.7, 1.84), (.2, -2.05, 1.45), 36), hero=None, mamie='repos|gobelet /smug +-|sac ~assis @passager >cam')
P('F', 91, va((3.0, -.55, 1.85), (2.85, -.60, 1.84), (.35, -1.45, 1.45), 32), hero='volant|volant /tired ~assis @siege >gat', mamie='index_haut|repos /smile ~assis @passager >gat')
P('F', '91:Au-0.1' if 0 else '91:troisième-0.25', va((6.6, -2.3, 1.95), (6.0, -2.2, 1.90), (.1, -1.5, 1.25), 29), hero='volant|volant /smile ~assis @siege >loin', mamie='repos|repos /smile ~assis @passager >loin')
P('F', '91:même-0.1', va((2.9, -4.3, 2.35), (2.6, -4.0, 2.32), (-.25, -1.6, 2.10), 32))
P('F', 92, va((2.6, -2.6, 1.78), (2.45, -2.5, 1.77), (.2, -2.05, 1.46), 35), hero=None, mamie='repos|coeur /calm ~assis @passager >loin ; [92:comme] repos|coeur /smile_closed >cam')


def retour(s, f):
    p = dans_voiture(lieu(s, f, 'roule', f.fps, [(f.t('93'), 0), (f.t('E93') + .5, 26)], heure='soir', file=3), haut=.12); return {**p, 'loin': (30, -1.6, 1.3)}


f.decor('G', retour, heure='soir') if 0 else f.decor('G', retour)
P('G', 93, va((3.0, -2.75, 1.85), (2.8, -2.6, 1.84), (.2, -1.75, 1.45), 32), mamie='repos|repos /dort ~assis @passager >cam' if 0 else 'repos|repos /content ~assis @passager >(1.2,-3.4,1.2)', hero='volant|volant /smile ~assis @siege >mamie')
P('G', '93:roule-0.1', va((3.1, -.95, 1.85), (2.95, -.95, 1.84), (.2, -1.15, 1.48), 36), mamie=None, hero='volant|volant /nervous ~assis @siege >loin')
P('G', '93:Derrière-0.1', va((4.4, -2.0, 2.2), (6.0, -2.2, 2.9), (-3.0, -1.6, 1.0), 25), hero='volant|volant /smile ~assis @siege >loin', mamie='repos|repos /content ~assis @passager >loin')


# ---------------------------------------------------------------- H : le portail, mercredi soir, 18
def portail(s, f):
    import objets as O
    p = lieu(s, f, 'dehors', 'soir', heure='soir'); po = p['portail']; T = ['97:ouvre', '97:sors', '97:rentre', '97:ressors', '97:rentre#1']; O.bouger(po, f, [('94', (0, 0, 0))] + [(f.t(t) + d, (0, 0, a)) for i, t in enumerate(T) for d, a in ((-.12, 0 if i % 2 == 0 else 70), (.12, 70 if i % 2 == 0 else 15))] + [('98', (0, 0, 0)), ('100', (0, 0, 0))] + [(f.t('100') + .12 * i, (0, 0, (0, 26, -8)[i % 3])) for i in range(16)] + [('101', (0, 0, 0))], 'LINEAR', 'rotation_euler')
    for i, sg in ((0, -1), (1, 1)): b = p[f'battant{i}']; r = 0 if i == 0 else 180; O.bouger(b, f, [('94', (0, 0, r)), ('99-0.05', (0, 0, r)), ('99+0.25', (0, 0, r + sg * 82))], 'LINEAR', 'rotation_euler')
    p['apres'] = lambda: nombres(f, [('mamie_f', [('94', '20'), ('94:Mardi', '19'), ('94:Mercredi#1', '18')], CHI, dict(taille=1.0, pulse=[('94:Lundi', '95'), ('98', '98:Les')]))]); return {**p, 'dedans_p': (.96, -4.55, .05), 'dehors_p': (.96, -6.15, .10), 'tete': (-2.46, .62, 2.25), 'pp': (1.02, -5.95, .10), 'fen_a': (-2.40, .40, .34)}


f.decor('H', portail)
P('H', 94, va((2.3, -9.0, 1.62), (2.1, -8.7, 1.62), (.9, -5.8, 1.42), 28), hero='repos|menton /smile @dehors_p >cam', voisin=None)
P('H', '94:je#1-0.1', pres('hero', 1.35, 6, v=.03, lens=34), hero='v|index_haut /think >cam')
P('H', '94:Lundi-0.1', va((-1.1, -3.4, 1.82), (-1.25, -2.9, 1.86), (-2.35, .3, 2.0), 32), hero=None, mamie_f='repos|salut /smile @fen_m >cam')
P('H', 95, pres('hero', 1.40, 4, v=.03, lens=34), mamie_f=None, hero='repos|paume /neutral @dehors_p >cam')
P('B', '95:Karim-0.1', pres('karim_a', 1.75, -4, h=.02, v=.20, lens=31), hero=None, karim_a='repos|bras_haut /grin +-|- ~assis @a_o >cam')
P('H', '95:Et-0.1', va((-.9, -3.0, 1.85), (-1.1, -2.6, 1.88), (-2.35, .3, 2.02), 34), hero=None, mamie_f='coeur|repos /smile @fen_m >cam')
P('H', 96, pres('hero', 1.35, 5, v=.03, lens=34), mamie_f=None, hero='repos|repos /smile @dehors_p >cam')
P('H', '96:Donc-0.1', pres('hero', 1.10, 2, v=.02, lens=36), hero='repos|repos /scared >cam')
P('H', 97, va((3.6, -8.7, 1.7), (3.4, -8.4, 1.7), (.9, -5.4, 1.30), 27), hero='tend|repos /think @dehors_p >porte_v ; [97:ouvre] tend|repos /think @dehors_p->dedans_p ; [97:sors] repos /stern @dedans_p=>dehors_p ; [97:rentre] repos /stern @dehors_p=>dedans_p ; [97:ressors] repos /gonfle @dedans_p=>dehors_p ; [97:rentre#1] repos /gonfle @dehors_p=>dedans_p', voisin='repos /suspicious @(-.75,-6.6,.10) >hero')
P('H', 98, va((-1.4, -1.9, 1.95), (-1.5, -1.6, 1.98), (-2.42, .4, 2.10), 37), hero=None, voisin=None, mamie_f='repos|repos /suspicious @fen_m >cam')
P('H', '98:Les-0.1', pres('hero', 1.35, 172, v=.03, lens=34), mamie_f=None, hero='repos|repos /tired ~fatigue @dedans_p >tete')
P('H', 99, va((-1.2, -2.9, 1.80), (-1.35, -2.5, 1.82), (-2.35, .2, 1.95), 33), hero=None, mamie_f='index_haut|repos /suspicious @fen_a >cam')
P('H', 100, va((2.2, -8.0, 1.62), (2.1, -7.7, 1.62), (.95, -5.6, 1.35), 30), mamie_f=None, hero='tend|tend /shock ~effort @(.75,-5.95,.10) >tete ; [100:grince] tend|tend /grin')


# ---------------------------------------------------------------- I : la cuisine, le lendemain : le calendrier, les carottes
def cal(s, f):
    import objets as O
    p = cuisine(s, f, 'adulte', heure='jour', couvert=False, casq=True, cercle=28, barres=10); c = O.carottes((-.02, .58, .752)); O.montrer(c, f, ('107:mange-0.3', '108')); d = O.carottes((-1.70, 2.62, .94), 60, .22, .16); O.montrer(d, f, ('101', '107:mange-0.3'))
    gerard(s, f, (.16, 2.955, 1.17), (('107', 'juge'), ('107:même', 'indigne')), .31, [('107:même-0.2', '108')], toque=[('107:même', '107:même+0.2')], regard=[('107', -.7)], haut=[('107', -.6)])
    ob = DO_doigt(p); O.montrer(ob, f, ('101:Dix-0.05', '102')); y = lambda i: 1.74 - (66 + 78 * (i % 7)) * .36 / 600; z = lambda i: 1.182 - (178 + 74 * (i // 7)) * .324 / 540; K = [10, 11, 12, 13, 14, 17, 20, 24, 27]; a, b = f.t('101:Dix'), f.t('101:dimanche'); O.bouger(ob, f, [(a + (b - a) * i / (len(K) - 1), (2.27, y(k), z(k) - .060)) for i, k in enumerate(K)], 'LINEAR')
    p['apres'] = lambda: nombres(f, [('mamie', [('101', '18')], CHI, dict(taille=.9)), ('mamie_a', [('101', '18')], CHI + ASS, dict(taille=.85))])
    return {**p, 'ev': (-1.62, 2.04, 0), 'fr': (1.80, .95, 0), 'cal': (2.29, 1.56, 1.02), 'cal_v': (2.29, 1.38, 1.0), 'rond': (2.29, 1.74 - (66 + 78 * 6) * .36 / 600, 1.182 - (178 + 74 * 3) * .324 / 540)}


def DO_doigt(p):
    import objets as O
    return O.decalque('doigt', defauts('objets').doigt(), .055, .11, (2.20, 1.5, 1.0), (90, 0, -90), .2)


f.decor('I', cal)
P('I', 101, va((.35, -2.1, 1.68), (.30, -1.8, 1.68), (.30, 1.8, 1.42), 25), mamie='poing|gobelet /calm +carotte|rape ~droit @ev >(-1.7,2.7,.95)', hero='repos|menton /think @fr >cal')
P('I', '101:Dix-0.1', va((1.42, 1.50, 1.12), (1.52, 1.50, 1.10), (2.30, 1.53, 1.01), 34), hero=None, mamie=None)
P('I', '101:et-0.1', va((1.62, 1.44, 1.03), (1.80, 1.44, 1.01), (2.30, 1.44, .985), 38))
P('I', 102, pres('hero', 1.35, 6, v=.03, lens=34), hero='repos|repos /nervous ~droit @fr >mamie')
P('I', 103, pres('mamie', 1.35, 20, v=-.02, lens=34), hero=None, mamie='poing|gobelet /shock +carotte|rape @ev >cam')
P('I', 104, va((-.15, .25, 1.66), (-.28, .42, 1.66), (-1.62, 2.1, 1.55), 30), mamie='poing|gobelet /shock +carotte|rape @ev >dos')
P('I', 105, pres('hero', 1.25, 2, v=.03, lens=35), mamie=None, hero='repos|menton /suspicious @fr >mamie')
P('I', 106, pres('mamie', 1.40, 24, v=.10, lens=33), hero=None, mamie='poing|gobelet /nervous +carotte|rape ~penche @ev >cam')
P('I', 107, pres('mamie', 1.30, 16, v=.0, lens=34), mamie='poing|gobelet /stern +carotte|rape ~droit @ev >cam')
P('I', '107:mange-0.3', va((.0, -1.75, 1.72), (.0, -1.5, 1.70), (0, .75, 1.25), 27), mamie=None, mamie_a='gobelet|repos /smile +fourchette|- ~assis @mamie_s >hero_a', hero_a='gobelet|repos /pained +fourchette|- ~assis @leo >cam')
P('I', '107:même-0.2', va((.42, 1.55, 1.60), (.36, 1.75, 1.58), (.17, 2.95, 1.44), 37), mamie_a=None, hero_a=None)
f.jouer()
