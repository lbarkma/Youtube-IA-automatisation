# Chapitre 8 (répliques 222 à 257) : le dimanche entouré, la nuit du poêle, les sept pas, le jardin. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import roles as RO
from commun import ASS, CHI, KID, cuisine, defauts, gerard, lampe, lieu, nombres
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan


# ---------------------------------------------------------------- A : dehors, le dimanche matin ; B : le couloir
def matin(s, f):
    p = lieu(s, f, 'dehors', garage=90, voiture=True, cartons_=2, voisins=True); g = p['garage'] if isinstance(p.get('garage'), tuple) else (4.6, -.8, .05)
    p['apres'] = lambda: nombres(f, [('mamie', [('222', '1')], CHI, dict(taille=.85))]); return {**{k: v for k, v in p.items() if isinstance(v, tuple) or callable(v)}, 'g1': (3.2, -1.6, .05), 'g2': (4.7, -1.45, .05), 'v1': (-1.0, -6.35, .10), 'v2': (.15, -6.35, .10), 'j1': (-3.2, -2.3, .02), 'j2': (-1.6, -2.3, .02)}


f.decor('A', matin)
P('A', 222, va((-.3, -4.6, 1.60), (-.2, -4.3, 1.60), (.80, -1.5, 1.36), 32), mamie='coucou /smile @(.96,-1.5,.05) >cam')
P('A', '222:Donc-0.1', va((2.2, -9.2, 1.65), (2.0, -8.7, 1.65), (.96, -5.8, 1.35), 28), mamie=None, hero='repos|gobelet /stern +-|oreiller @(.96,-7.0,.10)->portail_h >cam')
P('A', '222:et-0.1', pres('hero', 1.35, 5, v=.03, lens=34), hero='index_haut|gobelet /stern +-|oreiller @portail_h >cam')
P('A', 223, va((-1.9, -5.0, 1.62), (-1.9, -4.7, 1.62), (-1.9, -1.6, 1.25), 26), mamie='repos|gobelet /calm @(-2.7,-2.3,.02)->(-1.0,-2.3,.02) >d', hero='repos|repos /suspicious +-|- @(-3.55,-2.35,.02)->(-1.85,-2.35,.02) >mamie')
P('A', '223:Je#1-0.1', va((4.2, -4.9, 1.62), (4.2, -4.6, 1.62), (4.4, -.6, 1.30), 26), mamie='repos|repos /suspicious @(4.0,-1.5,.05)->(5.3,-1.5,.05) >d', hero='repos|repos /nervous @(3.15,-1.55,.05)->(4.45,-1.55,.05) >mamie')
P('A', '223:Je#2-0.1', va((-.1, -9.3, 1.62), (-.1, -9.0, 1.62), (-.1, -6.2, 1.35), 28), mamie='tend|repos /shock @(-.05,-6.5,.10) >voisine', hero='repos|repos /smile @(-.95,-6.35,.10) >mamie', voisine='tend|gobelet /tired +-|machine_coudre @(1.15,-6.45,.10) >mamie')
P('A', '223:parce-0.1', pres('voisine', 1.35, 6, v=.02, lens=33), mamie=None, hero=None, voisine='tend|gobelet /pained +-|machine_coudre @(1.15,-6.45,.10) >cam')


def coul(s, f):
    p = lieu(s, f, 'couloir', cartons_=2, nu=True); p.pop('marches'); [p.pop(k, 0) for k in ('porte', 'wc', 'cuis')]
    p['apres'] = lambda: nombres(f, [('mamie', [('222', '1')], CHI, dict(taille=.85))]); return {**p, 'w_v': (-1.9, 1.0, 1.2), 'ass': (-1.02, .62, .03), 'mw': (-.95, .75, 0)}


f.decor('B', coul, cast={'hero_s': dict(sol=1)})
P('B', 224, va((.55, -2.2, 1.64), (.45, -1.9, 1.64), (-.85, .9, 1.42), 28), voisine=None, mamie='index_haut|repos /stern @mw >hero', hero='repos|repos /shock @(.10,.35) >mamie')
P('B', 225, va((.35, -1.9, 1.25), (.25, -1.65, 1.20), (-.95, .75, .85), 29), mamie=None, hero=None, hero_s='repos|paume /smile ~assis @ass >w_v')
P('B', 226, pres('hero_s', 1.55, 20, v=.10, lens=32), hero_s='repos|oreille /pained ~assis @ass >cam ; [226:exprès] repos|repos /laugh')


# ---------------------------------------------------------------- C : la cuisine vide, le soir
def soir(s, f):
    import objets as O
    p = cuisine(s, f, 'adulte', heure='soir', couvert=False, chaud=False, cartons=3, nu=True, gateau=False, vide=True, casq=False)
    for h, m, a, b in ((12, 0, '227', '227:À#1'), (18, 0, '227:À#1', '228'), (23, 59, '228', '228:passer'), (0, 1, '228:passer', '231')): o = O.decalque(f'pend{h}', O.pendule(h, m), .56, .56, (-2.965, -.95, 1.86), (90, 0, 90), .2); O.montrer(o, f, (a, b))
    p['apres'] = lambda: nombres(f, [('mamie_a', [('222', '1')], CHI + ASS, dict(taille=.9))]); return {**{k: v for k, v in p.items() if isinstance(v, tuple) or callable(v)}, 'pend': (-2.9, -.95, 1.86), 'rad': (.15, 2.9, .6)}


f.decor('C', soir, cast={'mamie_a': dict(), 'hero_a': dict()})
P('C', 227, va((-.9, -.95, 1.70), (-1.3, -.95, 1.74), (-2.96, -.95, 1.84), 34), hero_s=None)
P('C', '227:J\'ai-0.1', duo('hero_a', 'mamie_a', 2.4, 0, v=.08, lens=29), hero_a='gobelet|repos /suspicious +cuillere|- ~assis @leo >cam', mamie_a='mains_hanches /tired ~assis @mamie_s >hero_a')
P('C', 228, va((-1.35, -.95, 1.76), (-1.75, -.95, 1.80), (-2.96, -.95, 1.86), 36), hero_a=None, mamie_a=None)
P('C', '228:Le-0.1', pres('hero_a', 1.35, 14, v=.02, lens=34), hero_a='repos|repos /scared +-|- ~assis @leo >pend ; [228:Il] repos|coeur /relief')
P('C', 229, pres('mamie_a', 1.50, -10, v=.16, lens=33), hero_a=None, mamie_a='hausse|repos /smile ~assis @mamie_s >hero_a')
P('C', 230, pres('hero_a', 1.40, 12, v=.02, lens=33), mamie_a=None, hero_a='repos|repos /laugh ~assis @leo >mamie_a ; [230:trois] repos|coeur /relief')
P('C', '230:Le-0.1', va((.15, -.10, 1.30), (.15, .25, 1.20), (.15, 2.9, .72), 32), hero_a=None)
P('C', '230:il-0.1', duo('hero_a', 'mamie_a', 2.45, 0, v=.06, lens=29), hero_a='croise_a|croise_b /pained ~assis @leo >cam', mamie_a='croise_a|croise_b /calm ~assis @mamie_s >hero_a')


# ---------------------------------------------------------------- D : la nuit, le poêle rallumé
def nuit(s, f):
    import bpy, objets as O
    p = cuisine(s, f, 'adulte', heure='nuit', ampoule=False, feu=True, couvert=False, chaud=False, cartons=3, nu=True, gateau=False, vide=True, casq=False); L = defauts('lieux'); PL = [('231', '249:ampoule')]
    lampe(s, f, (-1.9, .2, 1.5), 16, .6, '#ff8a3a', plages=PL); lampe(s, f, (-.6, -1.6, 2.3), 5, 1.5, '#ff9a5a', plages=PL)
    lampe(s, f, (0, .55, 2.35), 90, .7, '#ffe8b8', plages=[('249:ampoule', '251')]); lampe(s, f, (0, -1.8, 2.4), 70, 1.6, '#ffe8c8', plages=[('249:ampoule', '251')]); am = O.ampoule3d((0, .60, 1.86), 1.6, True); O.montrer(am, f, ('249:ampoule', '251'))
    n = max(3, round((f.t('240') - f.t('239')) / .8)); dt = (f.t('240') - f.t('239')) / n
    for i in range(n): e = L.ecran(f'coupe{i}', O.coupe_cheminee(i % 3), 1.10, .619, (-.10, .05, 1.45), (-.10, -1.1, 1.45), .55); O.montrer(e, f, (f'239+{dt * i:.2f}' if i else '239-0.1', f'239+{dt * (i + 1):.2f}' if i < n - 1 else '240'))
    gerard(s, f, (.38, 2.885, 1.17), (('233', 'juge'), ('234', 'indigne')), .36, [('233', '236')], toque=[('233:trois', '233:trois+0.16'), ('233:trois+0.35', '233:trois+0.51'), ('233:trois+0.7', '233:trois+0.86')], gonfle=[('233', .3), ('234:tout', 1)], regard=[('233', -.5)])
    for o in bpy.data.objects:   # il fait nuit : le feu, un peu de lune, et l'ampoule changera tout
        if o.type == 'LIGHT' and o.name.split('.')[0] in ('cu_d', 'cu_h'): o.data.energy *= .35
    s.sc.world.node_tree.nodes['Background'].inputs[1].default_value = .13
    m = O.couchee(f, 'mamie_c', 1.25, (-.75, -.35, 1.12), 90); O.montrer(m, f, ('246:Elle-0.1', '250:et-0.1')); O.bouger(m, f, [('246:Elle-0.1', (.70, -.56, 1.12)), ('247-0.05', (.60, -.56, 1.12)), ('247', (.55, -.56, 1.12)), ('248-0.05', (-.10, -.59, 1.12)), ('248:et-0.15', (-.10, -.59, 1.12)), ('249-0.05', (-1.05, -.47, 1.12)), ('249', (-1.30, 1.0, 1.12)), ('250-0.05', (-1.30, 1.0, 1.12)), ('250', (-1.05, 1.30, 1.12)), ('250:et-0.1', (.15, 1.66, 1.14))], 'LINEAR')
    lm = p.pop('casquette_o', None)
    p['apres'] = lambda: nombres(f, [('mamie_a', [('231', '1')], CHI + ASS, dict(taille=1.0, clignote=[('241:s\'éteint', '246')]))])
    return {**{k: v for k, v in p.items() if isinstance(v, tuple) or callable(v)}, 'poe': (-2.25, .35, .62), 'gv': (.38, 2.9, 1.38), 'mam': (.98, .62, 1.3), 'pm': (-.55, -.85, 0), 'sol1': (-.5, -.9, 0), 'inter': (1.95, 1.2, 1.3), 'fe': (.12, 2.0, 0)}


f.decor('D', nuit, cast={'hero_a': dict(gilet=True), 'hero': dict(gilet=True), 'mamie_a': dict(chemise=True)})
P('D', 231, va((.75, -1.9, 1.62), (.55, -1.6, 1.60), (-.85, .6, 1.30), 28), hero_a='repos|repos /tired ~assis @leo >cam', mamie_a=None)
P('D', "231:j'ai-0.1", pres('hero_a', 1.35, 12, v=.0, lens=34), hero_a='repos|coeur /smile ~assis @leo >cam')
P('D', 232, pres('hero_a', 1.25, 16, v=.02, lens=35), hero_a='repos|repos /content ~assis @leo >cam')
P('D', 233, va((.10, .6, 1.55), (.12, 1.1, 1.52), (.38, 2.95, 1.40), 34), hero_a=None)
P('D', 234, va((.30, 1.5, 1.50), (.24, 1.85, 1.46), (.38, 2.95, 1.38), 36))
P('D', '234:comme-0.1', va((.20, 2.25, 1.44), (.18, 2.38, 1.42), (.38, 2.95, 1.38), 34))
P('D', 235, pres('hero_a', 1.40, 22, v=.02, lens=33), hero_a='repos|gratte /tired ~assis @leo >(.9,1.6,1.4)')
P('D', 236, pres('hero_a', 1.30, 18, v=.02, lens=34), hero_a='repos|index_haut /think ~assis @leo >(.9,1.6,1.4)')
P('D', '236:Et-0.1', va((.15, .55, 1.15), (.15, .85, 1.05), (.15, 2.9, .70), 34), hero_a=None)
P('D', '236:Alors-0.1', pres('hero_a', 1.20, 10, v=.02, lens=35), hero_a='repos|repos /shock ~assis @leo >poe')
P('D', 237, va((-.55, -.05, 1.30), (-1.0, .05, 1.10), (-2.45, .35, .78), 30), hero_a=None)
P('D', 238, pres('mamie_a', 1.60, -10, v=.14, lens=32), mamie_a='gobelet|repos /content +allumettes|- ~assis @mamie_s >cam')
P('D', "238:Elle#1-0.1", pres('mamie_a', 1.45, -14, v=.0, lens=36), mamie_a='gobelet|repos /content +allumettes|- ~assis @mamie_s >cam')
P('D', '239-0.1', va((-.10, -1.12, 1.45), (-.10, -1.04, 1.45), (-.10, .05, 1.45), 37), mamie_a=None)
P('D', '239:donc-0.1', va((-.16, -.86, 1.40), (-.24, -.80, 1.36), (-.24, .05, 1.36), 37))
P('D', 240, duo('hero', 'mamie_a', 2.25, 4, v=.02, lens=29), hero='tend|repos /scared ~penche @(-.05,-.42) >mamie_a', mamie_a='gobelet|repos /content +allumettes|- ~assis @mamie_s >cam')
P('D', 241, pres('mamie_a', 1.50, -8, v=.18, lens=33), hero=None, mamie_a='gobelet|repos /content +allumettes|- ~assis @mamie_s >cam')
P('D', '241:Au-0.1', pres('mamie_a', 1.30, 6, v=.38, lens=31), mamie_a='gobelet|repos /content +allumettes|- ~assis @mamie_s >cam')
P('D', 242, va((-.4, -2.6, 1.30), (-.25, -2.5, 1.20), (-.05, .2, .95), 25), mamie_a='gobelet|repos /content +-|- ~assis @mamie_s >cam', hero='repos|oreille /pained ~accroupi @(-.35,-.70) >cam', secousse=[(0, 200, 1.4, .05, 0)])
P('D', '242:La-0.1', pres('hero', 1.45, 6, v=.02, lens=31), mamie_a=None, hero='repos|oreille /dazed ~accroupi >cam', secousse=[(0, 120, 1.2, .06, 0)])
P('D', '242:et-0.1', va((-2.3, 2.2, 1.62), (-2.2, 2.0, 1.62), (.4, -2.4, .95), 24), hero=None)
P('D', 243, pres('hero', 1.30, 10, v=.0, lens=33), hero='repos|repos /stern ~accroupi @(-.35,-.70) >cam')
P('D', '243:Sept-0.1', va((-1.35, .75, .85), (-1.15, 1.0, .90), (.30, 2.95, 1.35), 27), hero=None)
P('D', 244, va((-.95, 2.15, 1.10), (-1.05, 1.95, 1.05), (-1.42, .0, .78), 27), hero='tend|repos /stern ~quatre @(-1.35,-.75)->(-1.45,.75) >cam')
P('D', '244:Je-0.1', va((1.3, -.9, 1.60), (1.2, -.6, 1.58), (-.6, 1.4, 1.12), 27), hero='tend|tend /stern ~saute @(-1.05,1.15)->(-.55,1.65) >gv')
P('D', '244:Et-0.1', va((.95, .35, 1.55), (.85, .5, 1.55), (.0, 2.2, 1.55), 28), hero='tend|repos /pained ~penche @(-.15,2.05) >gv')


# ---------------------------------------------------------------- E : dehors, la fenêtre, puis l'herbe
def jardin(s, f):
    import objets as O
    p = lieu(s, f, 'dehors', 'nuit', heure='nuit', voisins=True); [O.montrer(o, f, (f'256:tellement+{.1 + .3 * i:.2f}', 'E257')) for i, o in enumerate(p['fenetres'])]
    for i, sg in ((0, -1), (1, 1)): b = p[f'battant{i}']; r = 0 if i == 0 else 180; O.bouger(b, f, [('242', (0, 0, r)), ('245+0.1', (0, 0, r)), ('245+0.35', (0, 0, r + sg * 88))], 'LINEAR', 'rotation_euler')
    gerard(s, f, (-2.0, -.10, 1.30), (('245', 'indigne'),), .42, [('245', '246')], vole=[("245:L'air", '246')]); g = s.co('gerard'); O.bouger(g, f, [('245', (-2.0, -.10, 1.30)), ("245:L'air", (-2.0, -.10, 1.30)), ("245:L'air+0.9", (-1.5, -1.6, 2.5)), ('246', (.3, -4.2, 4.2))])
    m = O.couchee(f, 'mamie_c', 1.30, (-2.0, -.12, 1.42), 90); O.montrer(m, f, ('250:et', '251')); O.bouger(m, f, [('250:et', (-2.0, .30, 1.30)), ('251-0.4', (-2.0, -.55, 1.18))])
    n = O.couchee(f, 'mamie_c', 1.30, (-2.15, -2.55, .33), 90); O.montrer(n, f, ('251', '251:gilet')); q = O.couchee(f, 'mamie_g', 1.30, (-2.15, -2.55, .33), 90); O.montrer(q, f, ('251:gilet', '255'))
    lampe(s, f, (-2.0, -2.9, 2.3), 34, .9, '#ffc890'); lampe(s, f, (-1.9, -4.4, 2.2), 26, 1.4, '#a8c0ff')
    ch = O.decalque('lu', O.chiffre('1')[0], .001, .001, (0, 0, -5)); lampe(s, f, (-2.9, -2.6, 1.9), 40, .4, '#ff3040', plages=[('252', '254')])
    for i in range(14): a = f'254+{.32 * i:.2f}'; lampe(s, f, (1.2 + 1.6 * (i % 2), -9.2, 2.6), 320, 1.0, '#3a6aff', plages=[(a, f'254+{.32 * i + .16:.2f}')])
    [lampe(s, f, (x, -10.6, 2.6 + .8 * (i % 2)), 60, .8, '#ffd890', plages=[(f'256:tellement+{.1 + .4 * i:.2f}', 'E257')]) for i, x in enumerate((-3.6, -.6, 2.4, 5.0))]
    p['apres'] = lambda: nombres(f, [('mamie_s', [('251', '1'), ('257:devient+0.45', '2')], CHI + 40, dict(taille=1.15, plages=[('257-0.1', 'E257')], pulse=[('257:hésite', 'E257')]))])
    return {**{k: v for k, v in p.items() if isinstance(v, tuple) or callable(v)}, 'dedf': (-2.0, .50, .34), 'hh': (-1.30, -2.20, .02), 'ms': (-2.30, -2.30, .05), 'hs': (-1.45, -2.28, .05), 'haut_m': (-2.3, -2.3, 1.9), 'doigt': (-2.0, -2.6, .4)}


f.decor('E', jardin, cast={'hero': dict(gilet=True), 'hero_j': dict(), 'mamie_s': dict(sol=1)})
P('E', 245, va((-1.2, -3.0, 1.70), (-1.4, -2.6, 1.70), (-2.0, .2, 1.72), 32), hero='tend|tend /shock ~droit @dedf >cam')
P('E', "245:L'air-0.1", va((-.6, -4.2, 1.60), (-.4, -4.5, 1.70), (-1.6, -.4, 2.1), 28), hero='bras_haut|repos /relief @dedf >cam')
P('D', 246, va((.9, -2.3, 1.62), (.8, -2.0, 1.60), (1.05, .8, 1.32), 27), hero='repos|repos /gonfle ~droit @(.95,1.95)->(1.62,1.0) >mamie_a', mamie_a='repos|repos /content ~assis @mamie_s >cam')
P('D', '246:Je#1-0.1', va((1.25, -1.75, 1.60), (1.25, -1.55, 1.58), (1.28, .6, 1.32), 30), hero='tend|tend /gonfle ~penche @(1.62,.42) >mamie_a', mamie_a='repos|repos /content ~assis @mamie_s >cam')
P('D', '246:Elle-0.1', va((.60, -2.72, 1.62), (.60, -2.58, 1.62), (.60, -.42, 1.32), 27), mamie_a=None, hero='gobelet|gobelet /gonfle ~droit @(.55,-.44)->(.45,-.44) >cam')
P('D', 247, va((.15, -2.75, 1.45), (.05, -2.7, 1.42), (.08, -.42, 1.22), 25), hero='gobelet|gobelet /pained @(.40,-.44)->(-.25,-.47) >cam', secousse=[(0, 90, 1.6, .03, 0)])
P('D', '247:et-0.1', va((.35, -2.2, .46), (.15, -2.2, .44), (.03, -.45, .32), 28), hero='gobelet|gobelet /pained >cam')
P('D', 248, pres('hero', 1.55, -4, v=.0, lens=31), hero='gobelet|gobelet /think @(-.25,-.47) >cam')
P('D', '248:et-0.1', va((-.75, -2.75, 1.62), (-.9, -2.6, 1.62), (-.75, -.42, 1.32), 26), hero='gobelet|gobelet /calm @(-.25,-.47)->(-1.20,-.35) >cam')
P('D', 249, va((-1.15, -1.3, 1.62), (-1.15, -1.1, 1.62), (-1.35, 1.1, 1.38), 28), hero='gobelet|gobelet /nervous @(-1.45,1.12) >cam')
P('D', "249:l'ampoule-0.25", va((-1.0, -1.35, 1.52), (-.95, -1.15, 1.54), (-.65, .9, 1.70), 25), hero='gobelet|gobelet /shock @(-1.45,1.12) >(0,.6,2.0)')
P('D', 250, va((-.25, -1.2, 1.72), (-.15, -.7, 1.70), (-.25, 1.6, 1.38), 26), hero='gobelet|gobelet /grin @(-1.20,1.42)->(.0,1.78) >gv')
P('E', '250:et-0.1', va((-1.0, -3.6, 1.62), (-1.2, -3.3, 1.60), (-2.0, .0, 1.42), 30), hero='gobelet|gobelet /gonfle @(-2.0,.42,.34)->(-2.0,-.43,.02) >cam')
P('E', 251, va((-1.2, -5.4, 1.45), (-1.35, -5.0, 1.40), (-1.90, -2.3, 1.0), 28), hero='tend|telephone /scared +-|tel ~accroupi @hh >(-2.4,-2.6,.4)', hero_j=None)
P('E', '251:et-0.1', va((-1.0, -4.5, 1.35), (-1.1, -4.3, 1.30), (-1.85, -2.3, .95), 30), hero='tend|tend /sad +-|- ~accroupi @hh >(-2.4,-2.6,.4)')
P('E', 252, pres('hero_j', 1.40, 6, v=.04, lens=33), hero=None, hero_j='repos|repos /triste ~accroupi @hh >d')
P('E', "252:J'ai-0.1", pres('hero_j', 1.25, -10, v=.02, lens=34), hero_j='repos|visiere /triste ~accroupi @hh >cam')
P('E', 253, pres('hero_j', 1.25, 4, v=.02, lens=34), hero_j='coeur|coeur /cry ~accroupi @hh >(-2.4,-2.6,.4)')
P('E', 254, va((-2.0, -2.2, 1.6), (-1.8, -2.6, 1.62), (.6, -9.5, 1.7), 25), hero_j=None)
P('E', '254:Et-0.1', pres('hero_j', 1.35, 6, v=.02, lens=33), hero_j='tend|repos /shock ~accroupi @hh >(-2.4,-2.6,.4)')
P('E', 255, pres('mamie_s', 1.45, 0, v=.12, lens=33), hero_j=None, mamie_s='repos|index_haut /tired ~assis @ms >cam')
P('E', 256, va((-1.2, -5.1, 1.45), (-1.35, -4.7, 1.40), (-1.85, -2.2, .98), 29), mamie_s='repos|repos /smile_closed ~assis @ms >hero_j', hero_j='tend|coeur /cry_open ~accroupi @hs >mamie_s')
P('E', '256:tellement-0.1', va((-1.4, -4.3, 1.75), (-1.2, -4.8, 1.80), (.9, -10.2, 2.1), 25), mamie_s=None, hero_j=None)
P('E', '256:là-0.35', pres('hero_j', 1.30, 4, v=.02, lens=34), mamie_s=None, hero_j='repos|coeur /larme ~accroupi @hs >haut_m')
P('E', '257-0.1', va((-1.9, -4.7, 1.40), (-2.1, -4.3, 1.42), (-2.25, -2.2, 1.18), 34), hero_j=None, mamie_s='repos|coeur /tired ~assis @ms >cam ; [257:devient] repos|coeur /smile_closed')
f.jouer()
