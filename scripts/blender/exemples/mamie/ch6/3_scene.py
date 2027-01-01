# Chapitre 6 (répliques 145 à 178) : les cambrioleurs à l'envers, le coup de fil, la liste, le portemanteau, le 8. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import roles as RO
from commun import ASS, CHI, KID, cuisine, cuisine_eteinte, defauts, gerard, lampe, lieu, nombres
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan


# ---------------------------------------------------------------- A : dehors, la nuit
def dehors(s, f):
    import objets as O
    p = lieu(s, f, 'dehors', heure='nuit'); cuisine_eteinte()
    for i, sg in ((0, -1), (1, 1)): b = p[f'battant{i}']; r = 0 if i == 0 else 180; O.bouger(b, f, [('145', (0, 0, r)), ('145:entre-0.3', (0, 0, r)), ('145:entre+0.15', (0, 0, r + sg * 82))], 'LINEAR', 'rotation_euler')
    lampe(s, f, (-1.6, -3.4, 2.6), 26, 1.2); return {**p, 'sf': (-2.45, -.62, 0), 'sf2': (-1.45, -.85, 0), 'haut': (-2.3, 0, 4.4), 'fv': (-2.0, .5, 1.6)}


f.decor('A', dehors, cast={'hero': dict(noir=True), 'karim': dict(cire=True)})
P('A', 145, va((2.4, -8.2, 1.72), (2.1, -7.7, 1.72), (.4, -4.6, 1.42), 27), hero='repos|chut /nervous @(.3,-6.25,.10) >karim', karim='repos|repos /smile @(1.45,-6.2,.10) >hero')
P('A', '145:La-0.1', va((-1.0, -4.4, 1.7), (-1.0, -4.2, 1.75), (-1.6, 0, 3.1), 24), hero=None, karim=None)
P('A', '145:On#1-0.1', va((-.5, -4.1, 1.62), (-.8, -3.7, 1.62), (-2.0, -.2, 1.40), 29), hero='tend|tend /stern ~penche @sf >fv', karim='repos|repos /neutral @sf2 >hero')


# ---------------------------------------------------------------- C : le couloir, la nuit (la marche, puis le portemanteau)
def couloir(s, f):
    p = lieu(s, f, 'couloir', heure='nuit', haut_allume=True); m = p.pop('marches'); [p.pop(k, 0) for k in ('porte', 'wc', 'cuis')]
    lampe(s, f, (-.9, -2.2, 1.9), 14, 1.0)
    p['apres'] = lambda: nombres(f, [('mamie', [('168', '9')], CHI, dict(taille=.8))]); return {**p, 'm1': (1.28, -1.40, .235), 'm3_v': (1.30, -.80, .70), 'haut_e': (1.30, .9, 2.7), 'pm': (-.72, -.30, 0), 'dvt': (.28, -.55, 0), 'g': (.05, -1.7, 0), 'k': (.42, -1.55, 0), 'fen_k': (-1.4, -2.0, 1.2)}


f.decor('C', couloir, cast={'hero': dict(noir=True), 'karim': dict(cire=True), 'mamie': dict(robe=True), 'hero_p': dict(noir=True)})

# ---------------------------------------------------------------- B : la cuisine dans le noir (toutes les nuits)
def nuit(s, f):
    import objets as O, decor_mamie as DM
    p = cuisine(s, f, 'adulte', heure='nuit', ampoule=False, couvert=False, chaud=False, gateau=False); L = defauts('lieux'); T = .752
    lampe(s, f, (-.4, -1.4, 2.3), 15, 1.4)
    import bpy; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.split('.')[0] == 've']
    g = O.gateau((.05, .60, T + .01), 1.0); O.montrer(g, f, ('145', '152:mange')); g2 = O.gateau((.05, .60, T + .01), 1.0, raisins=False); O.montrer(g2, f, ('161', '164')); c = O.cloche((.05, .60, T), .21); O.montrer(c, f, ('145', '151'))
    r = O.assiette_raisins((.36, .38, T)); O.montrer(r, f, ('152:mange', '153')); t = O.tasses_thermos((-.50, .66, T)); O.montrer(t, f, ('159', '161'))
    m = L.ecran('mot', O.mot_mamie(), .70, .525, (-.10, .20, 1.45), (-.10, -.75, 1.55), .3); O.montrer(m, f, ('159:un-0.1', '160'))
    li = O.decalque('liste', O.liste_longue(), .30, 1.26, (.0, -.28, .62), (90, 0, 0), .3); O.montrer(li, f, ('161', '161:Et-0.1'))
    for i in range(4): a = O.ampoule3d((-.98 + .15 * i, 2.52, .95), 1.35, False, 20 * i); O.montrer(a, f, ('164', '168'))
    gerard(s, f, (.38, 2.885, 1.17), (('149', 'juge'), ('149:air', 'triste'), ('167', 'juge')), .34, [('149', '150'), ('167:mur-0.05', '168')], regard=[('149', .4), ('149:air', -.4), ('167', .8)])
    return {**p, 'fe': (.12, 2.05, 0), 'fe2': (.95, 2.0, 0), 'gat': (.05, .60, .86), 'ch': (.36, .38, .77), 'th': (-.35, .66, .87), 'pl_n': (.45, -1.0, 0), 'pl_l': (-.72, -.65, 0), 'pl_k': (.72, -.60, 0), 'mur': (.95, 2.25, 0), 'mur_v': (1.35, 2.9, 1.4), 'so': (-1.30, 2.05, 0), 'amp': (-.75, 2.52, 1.0), 'susp': (.0, .5, 2.4), 'gv': (.38, 2.9, 1.36), 'li': (0, -.28, .62)}


f.decor('B', nuit, cast={'hero': dict(noir=True), 'karim': dict(cire=True)})
P('B', '145:Je#0-0.1', pres('hero', 1.50, 0, v=.04, lens=32), hero='hanche|repos /stern +-|lampe_t ~droit @fe >cam', karim=None)
P('B', '145:Karim-0.1', va((.85, .25, 1.62), (.80, .40, 1.62), (.55, 2.0, 1.45), 27), hero='repos|facepalm /tired +- @(-.05,1.9) >karim', karim='bras_haut|bras_haut /grin ~droit @fe2 >cam')
P('B', 146, pres('karim', 1.45, 4, v=.02, lens=33), hero=None, karim='tend|repos /smile @fe2 >cam')
P('B', 147, va((-.2, -2.4, 1.55), (-.1, -2.1, 1.55), (.0, .9, 1.25), 27), karim=None, hero='repos /nervous +-|lampe_t @fe->(.55,1.05) >cam')
P('B', '147:Et-0.1', va((-1.2, -2.5, 1.40), (-1.1, -2.4, 1.45), (-.2, -.7, 1.38), 25), hero='bras_haut|bras_haut /shock +-|lampe_t ~saute @(.35,-.75)->(-.55,-.8) >(-1.5,-1.2,1)')
P('C', 148, va((-1.15, -2.9, 1.55), (-1.05, -2.8, 1.55), (.55, -1.1, 1.28), 24), hero='poing|repos /stern +marteau|- ~accroupi @k >m3_v', karim='poing|repos /think +tournevis|- ~accroupi @(-.35,-1.45) >m3_v')
P('B', '148:Au-0.1', va((.0, -2.2, 1.35), (.0, -2.0, 1.32), (.0, .6, 2.35), 26), hero=None, secousse=[(0, 60, 5, .02, 0)])
P('B', '148:s\'arrête-0.35', va((.1, -2.55, 1.60), (.1, -2.45, 1.60), (.05, -.6, 1.36), 27), hero='bras_haut|repos /scared +marteau|- ~choc @pl_l >(0,.3,2.7)', karim='tend|repos /scared +tournevis|- ~choc @pl_k >(0,.3,2.7)')
P('B', 149, va((.05, 1.2, 1.52), (.10, 1.55, 1.50), (.38, 2.95, 1.42), 34), hero=None, karim=None)
P('B', '149:et-0.1', va((.28, 1.95, 1.47), (.32, 2.15, 1.45), (.38, 2.95, 1.40), 36))
P('B', 150, va((-.15, -2.2, 1.62), (-.10, -1.9, 1.62), (.0, .3, 1.80), 27), hero='bras_haut|repos /think +ampoule|- ~droit @(-.45,-.35) >susp')
P('B', '150:Et-0.1', objet('gat', 1.15, 8, 26, lens=34, av=.12), hero=None)
P('B', 151, pres('karim', 1.45, 0, v=.03, lens=33), karim='repos|gobelet /sly +-|fourchette ~droit @(.45,-.45) >cam')
P('B', 152, duo('hero', 'karim', 2.3, 0, v=.0, lens=30), hero='gobelet|gobelet /calm +part|fourchette ~droit @(-.55,-.45) >karim', karim='gobelet|gobelet /smile +part|fourchette ~droit @(.50,-.45) >hero')
P('B', '152:Et-0.1', objet('ch', .85, -10, 46, lens=38, av=.12), hero=None, karim=None)


# ---------------------------------------------------------------- D : chez Léo, le matin au téléphone ; puis le plan barré
def chez_leo(s, f):
    import objets as O
    L = defauts('lieux'); p = L.chez_toi(s, f, crochets_=1, cles=(False,), bureau=False)
    for n, a, b in ((0, '153', '156'), (1, '156', '159')): e = L.ecran(f'pl{n}', O.appel_plafond(n), .35, .607, (.62, -.85, 1.50), (.62, -1.75, 1.62), .5); O.montrer(e, f, ('153:elle#1-0.1', '154:un') if n == 0 else ('154:un', '155'))
    for n, ba, pl in ((31, False, (('153', '174'),)), (31, True, (('174', '175'),))): o = O.decalque(f'plan{ba}', O.plan_maison(n, barres=ba), 1.72, 1.29, (1.92, 2.965, 1.78), (90, 0, 0), .2); O.montrer(o, f, *pl)
    return {**p, 'dos_k': (.95, 1.35, 0)}


f.decor('D', chez_leo, cast={'hero': dict(), 'karim': dict(foot=True)})
P('D', 153, va((-.35, -2.0, 1.70), (-.25, -1.85, 1.68), (-.35, .05, 1.42), 27), hero='montre|repos /tired +tel|- ~assis @a_o >gg', karim=None)
P('D', '153:elle#1-0.1', va((.62, -1.75, 1.62), (.62, -1.66, 1.61), (.62, -.85, 1.50), 36), hero=None)
P('D', '153:et-0.1', pres('hero', 1.30, 8, v=.04, lens=34), hero='montre|repos /tired +tel|- ~assis @a_o >cam')
P('D', 155, pres('hero', 1.40, 4, v=.05, lens=33), hero='montre|bras_haut /shock +tel|- ~assis @a_o >gg')
P('D', 156, va((-.15, -2.0, 1.70), (-.10, -1.85, 1.70), (.05, .3, 1.46), 26), hero='montre|repos /nervous +tel|- ~assis @a_o >gg', karim='repos|pouce /grin ~droit @(.55,1.05) >cam')
P('D', 157, pres('hero', 1.35, 2, v=.05, lens=34), karim=None, hero='montre|gratte /nervous +tel|- ~assis >gg')
P('D', 158, pres('hero', 1.45, 4, v=.05, lens=33), hero='montre|repos /think +tel|- ~assis >gg')
P('D', '158:encore-0.2', pres('karim', 1.45, 0, v=.03, lens=33), hero=None, karim='repos|repos /shock ~droit @(.55,1.05) >cam')

# ---------------------------------------------------------------- les nuits suivantes
P('B', 159, va((-.2, -2.45, 1.62), (-.2, -2.2, 1.62), (-.05, .3, 1.35), 27), hero='repos|repos /suspicious +-|lampe_t ~droit @(-.80,-.40) >th', karim='repos|repos /suspicious +- ~droit @(.70,-.40) >th')
P('B', '159:un-0.1', va((-.10, -.68, 1.54), (-.10, -.58, 1.53), (-.10, .20, 1.45), 37), hero=None, karim=None)
P('B', 160, va((.45, -2.0, 1.58), (.42, -1.85, 1.58), (.30, .35, 1.36), 28), karim='tend|repos /shock ~droit @(.72,-.25) >th')
P('B', 161, va((-.4, -2.6, 1.50), (-.35, -2.5, 1.46), (-.1, -.28, 1.22), 26), karim=None, hero='bras_haut|repos /shock +- ~droit @(-.72,-.45) >li')
P('B', '161:Et-0.1', objet('gat', 1.0, 6, 30, lens=36, av=.12), hero=None)
P('B', 162, pres('karim', 1.40, 0, v=.03, lens=34), karim='gobelet|repos /suspicious +part|- ~droit @(.45,-.45) >gg')
P('B', 163, va((-.4, .55, 1.35), (-.45, .62, 1.34), (-1.45, 2.05, 1.22), 26), karim=None, hero='poing|tend /calm +tournevis|- ~accroupi @so >cam')
P('B', 164, va((.0, -2.3, 1.62), (.0, -2.05, 1.62), (-.1, .3, 1.75), 27), hero='tend|repos /tired +ampoule|- ~droit @(-.55,-.35) >susp')
P('B', '164:Quand-0.1', pres('hero', 1.40, 2, v=.03, lens=34), hero='tend|repos /suspicious +ampoule|- >gg')
P('B', '164:Je#3-0.1', objet('amp', 1.0, 4, 34, lens=34, av=.12), hero=None)


# ---------------------------------------------------------------- E : chez Karim
def chez_karim(s, f):
    p = defauts('lieux').chez_adrien(s, f, lum='soir', heure='soir'); lampe(s, f, (p['a_c'][0], p['a_c'][1] - .75, 1.55), 30, .3, '#ffe48a', plages=[('165:visse', '167')]); return p


f.decor('E', chez_karim, cast={'karim': dict(foot=True)})
P('E', 165, pres('karim', 1.65, 0, v=.05, lens=31), karim='tend|repos /think +ampoule|- ~assis @a_c >gg ; [165:s\'allume] tend|bras_haut /shock +ampoule_on|-')
P('E', 166, pres('karim', 1.40, -4, v=.05, lens=33), karim='repos|telephone /suspicious +-|tel ~assis @a_c >cam')
P('B', 167, pres('hero', 1.45, 8, v=.03, lens=33), hero='poing|oreille /think +- ~droit @mur >mur_v')
P('B', '167:mur-0.05', va((.15, 1.35, 1.50), (.16, 1.6, 1.48), (.38, 2.95, 1.42), 35), hero=None)

# ---------------------------------------------------------------- la cinquième nuit : le portemanteau
P('C', 168, va((-.9, -2.7, 1.45), (-.75, -2.5, 1.50), (1.25, .9, 2.35), 25), hero=None, karim=None)
P('C', '168:Karim-0.1', va((.9, -2.85, 1.62), (.8, -2.7, 1.62), (-.75, -1.0, 1.30), 26), hero='bras_haut|repos /shock +- ~choc @pm >karim', karim='bras_haut|bras_haut /shock +- ~saute @(-.1,-1.1)=>(-1.35,-2.05) >dos')
P('C', 169, pres('hero_p', 1.75, 24, v=-.04, lens=30), hero=None, karim=None, hero_p='bras_haut|bras_haut /scared ~droit @pm >cam ; [169:portemanteau] bras_haut|bras_haut /stern +chapeau|chapeau')
P('C', 170, va((-1.2, -2.85, 1.62), (-1.05, -2.65, 1.62), (.6, -.55, 1.45), 26), hero_p='bras_haut|bras_haut /stern +chapeau|chapeau @pm >cam', mamie='repos|repos /calm @(1.28,-.95,.70)->(.52,-1.75) >(-.5,-1.9,1.3)')
P('C', '170:Elle#1-0.1', duo('hero_p', 'mamie', 2.35, 14, v=.0, lens=29), hero_p='bras_haut|bras_haut /nervous +chapeau|chapeau >cam', mamie='tend|repos /calm +gilet|- @dvt >hero_p')
P('C', '170:accroche-0.1', pres('hero_p', 1.45, 20, v=.0, lens=33), mamie=None, hero_p='bras_haut|tend /nervous +chapeau|gilet >cam')
P('C', 171, pres('mamie', 1.45, 10, v=.12, lens=33), hero_p=None, mamie='repos|repos /calm @dvt >(-2,-.8,1.4)')
P('C', 172, duo('hero_p', 'mamie', 2.2, 10, v=.02, lens=31), hero_p='bras_haut|tend /triste +chapeau|gilet >cam', mamie='repos|coeur /smile_closed +-|- @dvt >(-2,-1.4,1.4)')
P('C', 173, va((-1.2, -2.85, 1.62), (-1.05, -2.65, 1.62), (.5, -.5, 1.55), 26), hero_p='bras_haut|tend /nervous +chapeau|gilet >cam', mamie='repos|repos /smile_closed +-|- @(.55,-1.7)->(1.28,-1.10,.47) >(1.3,2,2.5)')
P('C', '173:Je-0.1', pres('hero_p', 1.70, 18, v=-.02, lens=31), mamie=None, hero_p='repos|coeur /sad +-|gilet >d ; [173:Il] repos|coeur /smile_closed')


# ---------------------------------------------------------------- le dimanche
P('D', 174, va((1.6, .1, 1.70), (1.9, .7, 1.74), (1.92, 2.9, 1.74), 29), karim=None, hero=None)
P('D', '174:Il-0.1', va((.6, -1.3, 1.70), (.7, -1.1, 1.70), (1.3, 2.0, 1.55), 27), hero='mains_hanches /grin +- ~droit @(.75,2.0) >karim', karim='repos|frotte /pained ~droit @(1.85,1.9) >hero')


def dimanche(s, f): p = lieu(s, f, 'dehors', voisins=True); return {**p, 'tete': (-1.0, 0, 2.6)}


f.decor('F', dimanche)
P('F', 175, va((1.9, -8.6, 1.62), (1.7, -8.2, 1.62), (.96, -5.6, 1.40), 29), hero='tend|repos /grin +bouquet|- @(.96,-7.1,.10)->portail_h >cam')
P('F', '175:lève-0.1', pres('hero', 1.35, 6, v=.0, lens=34), hero='tend|repos /smile +bouquet|- @portail_h >(.5,-3,3)')


def couloir2(s, f):
    p = lieu(s, f, 'couloir', cartons_=2, nu=True); p.pop('marches'); [p.pop(k, 0) for k in ('porte', 'wc', 'cuis')]
    p['apres'] = lambda: nombres(f, [('mamie', [('176', '8')], CHI, dict(taille=1.05, pulse=[('176', '177')]))]); return {**p, 'hm': (-.1, -.55, 0), 'hh': (-.95, -1.15, 0)}


f.decor('G', couloir2)
P('G', '176-0.35', pres('mamie', 1.50, 0, v=.16, lens=33), hero=None, mamie='repos|salut /smile @(-.35,-.45) >cam')
P('G', '176:Exactement+0.15', pres('hero', 1.35, 6, v=.03, lens=34), mamie=None, hero='tend|repos /shock +bouquet|- @(-.35,-1.0) >cam')
P('G', 177, duo('hero', 'mamie', 1.75, 0, v=.10, lens=25), hero='repos|repos /tired +bouquet|- @(-.95,-.62) >mamie', mamie='tend|repos /smile @(-.12,-.62) >hero')
P('G', 178, va((-.25, -2.35, 1.62), (-.25, -2.15, 1.70), (-.7, 1.0, 1.35), 21), hero=None, mamie=None)
f.jouer()
