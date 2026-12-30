# Chapitre 8 (scènes 26 à 28) : Adrien en travers de la porte, les cinq bocaux, la page trois, la rue la nuit. Voir scripts/blender/mise_en_scene.py.
import math
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import lieux as L
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan
ROT = 'rotation_euler'; BOC, HB = L.BOC, L.HB
X5 = (-.70, -.44, -.18, .08, .34); YB = .98; NOMS = ('ENTÊTEMENT', 'MÉFIANCE', 'PARIS', 'CLÉS', 'RETARD'); Z = .99 + .018   # la rangée des cinq bocaux, dans l'ordre où on les vide
NEZ = (-.46, .22, 1.66)   # le nez du héros penché sur la rangée


# ================================================================ 26 : la porte, vue de la rue
def rue(s, f):
    import objets as O
    p = L.rue(s, f, 'soir'); Y = 7.86; r = O.raide_parle(f, '247:devant-0.05', 'E250+0.2', [('248', 'E248'), ('250', 'E250')], 'angry', 0, 'raide_p')
    t0, t1 = f.t('247:devant'), f.t('247:sens'); K = [(t0 + (t1 - t0) * i / 8, (4.1 + .02 * (i % 2), 6.9 + (Y - 6.9) * i / 8, 1.62 + .04 * (i % 2))) for i in range(9)]; t = t1 + .1
    while t < f.t('E250') + .1: K.append((t, (4.1 + (.035 if len(K) % 2 else -.02), Y - (.05 if len(K) % 2 else 0), 1.62))); t += .17
    O.bouger(r, f, K, 'LINEAR'); return {**p, 'tete': (4.95, Y, 1.62), 'corps': (4.1, Y, 1.62)}


f.decor('R', rue, cast={'malo': dict(cle=None), 'adrien': dict(pansements=True)})


def boutique(s, f):
    import bpy, objets as O, decor_defauts as DD
    p = L.boutique(s, f, 'soir', gratuit=False, pendule='20:00', calendrier=True, porte=1); h = p['horloge']
    h.regler([('247', '19:57'), ('256', '19:58'), ('263:cinquante-neuf', '19:59'), ('264', '20:00'), ('268', '20:02'), ('271', '20:04'), ('273', '20:06')] + [(f.t('273') + .12 * i, '20:%02d' % (6 + i)) for i in range(1, 15)], f)
    D = p['porte_ob']; z = math.degrees(D.rotation_euler.z) + 1; O.bouger(D, f, [(t, (0, 0, z - a)) for t, a in (('247', 0), ('247:devant-0.7', 0), ('247:devant-0.3', 100), ('251', 100), ('252', 0))], 'BEZIER', ROT); O.dehors()
    tr = O.adrien_raide('angry', (.06, -2.92, 1.52), 180, 'raide_i'); O.montrer(tr, f, ('249', '250')); O.bouger(tr, f, [(f.t('249') + .16 * i, (.06 + (.05 if i % 2 else -.03), -2.92, 1.52)) for i in range(14)], 'LINEAR')
    # les cinq bocaux ouverts, étiquetés
    J = [DD.bocal_vide((x, YB, .99), .34, 0, n) for x, n in zip(X5, NOMS)]
    for j in J:
        for o in list(j.children_recursive):
            if o.name.startswith('bv_k'): o.scale = (.001,) * 3   # les couvercles gêneraient la rangée
    O.montrer(J[4], f, ('251:aligne', '265:celui-là')); [O.montrer(j, f, ('251:aligne', '266')) for j in J[:4]]
    for i, j in enumerate(J): O.bouger(j, f, [('251:aligne', (X5[i], YB + .16, .99)), (f.t('251:aligne') + .16 * i, (X5[i], YB + .16, .99)), (f.t('251:aligne') + .16 * i + .18, (X5[i], YB, .99))])

    def revient(ob, i, tombe, part, coul, ech):
        """Le défaut tombe dans son bocal, puis s'envole en fumée vers ton nez."""
        x = X5[i]; T, Q = f.t(tombe), f.t(part); O.montrer(ob, f, (T, Q)); O.saute(ob, f, [(T, (x, YB, 1.85)), (T + .38, (x, YB, Z)), (T + .60, (x, YB, Z)), (Q, (x, YB, Z))])
        for k in range(4): g = O.fumee((x, YB, Z + .1), coul, 7, .055 - .006 * k, 3 + k); a = Q + .10 * k; O.montrer(g, f, (a, a + .62)); O.bouger(g, f, [(a, (x, YB, Z + .08)), (a + .30, (x * .7 + NEZ[0] * .3, .72, 1.50 + .03 * k)), (a + .60, NEZ)])
    revient(O.chevre((0, 0, 0), .80, -20), 0, '257', '257:respires', '#e8303a', .8); revient(O.mefiance((0, 0, 0), 1.0), 1, '263:méfiance', '263:méfiance+0.75', '#4fae5a', 1.0); revient(O.de((0, 0, 0), 5, ech=.78), 2, '263:paris', '263:reprends', '#f06a3a', .78)
    # à vingt heures : le grand bocal du retard, seul, comme au premier jour
    v = DD.bocal_vide(BOC, HB, 0, 'RETARD'); O.montrer(v, f, ('266', 'E273+9')); y = 1.012; r = O.retard((BOC[0], BOC[1], y), 1.28); O.montrer(r, f, ('273:petite', 'E273+9')); O.saute(r, f, [('273:petite', (BOC[0], BOC[1], 1.95)), ('273:petite+0.42', (BOC[0], BOC[1], y)), ('273:petite+0.70', (BOC[0], BOC[1], y)), ('273:petite+0.86', (BOC[0], BOC[1], y))]); O.souffle_court(r, f, '273:petite+0.9', 'E273+0.2', 1.28)
    c = (.62, -.52, 1.60); w = (.62, .40, 1.44); t = L.ecran('p3', O.page_trois(True), .62, .806, w, c, .5); O.montrer(t, f, ('266:page', '267:Il')); d = L.ecran('doigt', O.doigt(), .10, .20, (.60, .33, 1.30), c, .25); d.rotation_euler.rotate_axis('Z', -.5); O.montrer(d, f, ('267', '267:Il')); O.bouger(d, f, [('267', (.46, .335, 1.26)), ('267:Il', (.72, .335, 1.26))], 'LINEAR')
    return {**p, 'rang': (-.18, YB, 1.18), 'b0': (X5[0], YB, 1.16), 'b2': (X5[2], YB, 1.16), 'b3': (X5[3], YB, 1.16), 'b4': (X5[4], YB, 1.16), 'p3': w, 'p3c': c, 'seuil': (0, -2.15, 0), 'c_h': (-.46, .14, 0), 'c_m': (-1.30, -.05, 0), 'c_a': (.42, .05, 0), 'c_j': (1.12, -.05, 0)}


f.decor('A', boutique, cast={'malo': dict(cle=None), 'adrien': dict(pansements=True), 'hero': {}, 'dame_m': dict(manteau=True)})
P('A', 247, va((-.75, -2.55, 1.75), (-.55, -2.35, 1.72), (.10, 1.8, 1.55), 27), dame_m='repos|index_haut /tired @derr >d')
P('A', '247:manteau', pres('dame_m', 1.40, 4, lens=35), dame_m='frotte /calm >cam')
P('R', '247:devant', va((1.2, 6.55, 1.85), (1.45, 6.70, 1.82), (4.1, 7.7, 1.62), 25, fstop=9), hero='tend|tend /shock @(5.35,7.05) >corps', malo='tend|tend /laugh @(2.75,7.25) >corps')
P('R', 248, va((3.55, 6.80, 1.78), (3.70, 6.86, 1.76), 'tete', 32), hero=None, malo=None)
P('A', 249, va((-.75, .35, 1.75), (-.62, .10, 1.74), (.05, -2.7, 1.55), 27), dame_m=None, malo='tend|tend /laugh @(-.55,-2.05) >(.1,-2.9,1.5)', hero='tend|tend /pained @(.62,-2.05) >(.0,-2.9,1.5)')
P('R', 250, va((3.70, 6.80, 1.70), (3.85, 6.92, 1.68), 'tete', 34))
P('A', 251, va((.55, .55, 1.80), (.45, .35, 1.78), (-.05, -1.9, 1.42), 26), adrien='repos /dazed @(-.05,-1.75) >cam', malo='tend|repos /laugh @(-.95,-1.65) >adrien', hero='repos|tend /smile @(.90,-1.65) >adrien')
P('A', '251:aligne', va((-1.15, .05, 1.55), (-.75, -.05, 1.50), (-.18, YB, 1.18), 30), adrien=None, malo=None, hero=None, dame_m='tend|tend /calm @derr >boc')
P('A', 252, pres('dame_m', 1.45, -6, lens=34), dame_m='index_haut|gobelet /smile +-|feutre @derr >cam')
P('A', 253, va((-.95, 2.1, 1.70), (-.88, 1.95, 1.68), (-.20, .1, 1.50), 30), dame_m=None, hero='pointe|repos /smug @c_h >b0', adrien='repos /think @c_a >b0')
P('A', "253:Sinon", pres('hero', 1.35, 178, lens=35), hero='hausse /smile_closed >cam', adrien=None)
P('A', 254, pres('adrien', 1.45, 184, lens=34), adrien='bras_croises /stern @c_a >cam', hero=None)
P('A', 255, pres('jade', 1.45, 190, lens=34), jade='joues /shock @c_j >cam', adrien=None)
P('A', 256, pres('adrien', 1.35, 176, lens=35), adrien='poing|hausse /pained @c_a >cam', jade=None)
P('A', "256:C'est", pres('adrien', 1.20, 184, lens=36), adrien='index_haut|hanche /angry >cam')
P('A', "256:chèvre", va((.95, 1.95, 1.62), (.80, 1.85, 1.60), (.05, .35, 1.46), 32), adrien='bouche|gobelet /gonfle ~penche @(-.25,.18) >b0')
P('A', 257, objet('b0', 1.00, 10, 8, lens=36, av=.14, h=.05), adrien=None)
P('A', '257:respires', va((.45, 1.95, 1.62), (.35, 1.85, 1.60), (-.55, .50, 1.46), 33), hero='gobelet|gobelet /gonfle ~penche @c_h >b0')
P('A', '257:cogner', pres('hero', 1.30, 176, lens=36), hero='repos /dazed ~droit >cam', secousse=[.0, .5, 14])
P('A', '257:comme', pres('hero', 1.40, 186, v=.02, lens=34), hero='mains_hanches /stern ~fier >cam')
P('A', 258, pres('adrien', 1.45, 180, lens=34), adrien='repos|hausse /smile @c_a >cam', hero=None)
P('A', '258:Prends', va((1.05, .15, 1.60), (.95, .25, 1.56), (.10, YB, 1.14), 34), adrien=None)
P('A', '258:tu', pres('adrien', 1.30, 186, lens=35), adrien='salut|repos /smile_closed >cam')
P('A', 259, pres('hero', 1.40, 170, lens=35), hero='repos /think ~droit >d', adrien=None)
P('A', '259:toujours', pres('malo', 1.45, 184, v=-.10, lens=33), malo='gobelet|repos /smile +cle_b|- @c_m >cam', hero=None)
P('A', 260, pres('hero', 1.35, 180, lens=35), hero='repos /calm >cam', malo=None)
P('A', '260:perdues', va((-1.05, 2.0, 1.66), (-.95, 1.88, 1.64), (.0, .3, 1.42), 31), hero='repos|tend /smile @(-.25,.12) >b3', adrien='repos /shock @(.62,.05) >hero')
P('A', 261, pres('adrien', 1.35, 178, lens=35), adrien='joues /shock @c_a >cam', hero=None)
P('A', 262, pres('hero', 1.20, 180, lens=37), hero='repos /smug @c_h >cam', adrien=None)
P('A', 263, va((.35, -.55, 1.72), (.15, -.40, 1.66), (-.25, YB, 1.20), 30), hero=None)
P('A', '263:paris', va((.95, 2.0, 1.66), (.85, 1.9, 1.62), (-.20, .55, 1.40), 31), adrien='bouche|gobelet /gonfle ~penche @(.30,.18) >b2', hero='gobelet|gobelet /gonfle ~penche @c_h >b2')
P('A', '263:reprends', pres('hero', 1.40, 178, lens=35), hero='index_haut|hanche /grin ~droit >cam', adrien=None)
P('A', '263:cinquante-neuf', objet('pendule', 1.55, 180, -4, lens=36, av=.14), hero=None)
P('A', '263:reste', va((.95, .02, 1.42), (.82, .12, 1.36), 'b4', 36))
P('A', '263:Adrien', va((-.65, 2.0, 1.60), (-.50, 1.9, 1.58), (.36, .4, 1.44), 34), adrien='gobelet|gobelet /gonfle ~penche @(.36,.18) >b4')
P('A', '263:passe', va((.05, 2.50, 1.75), (.05, 2.28, 1.68), (.05, .10, 1.40), 27), adrien='gobelet|gobelet /shock ~penche @(.38,.10) >b4', hero='repos /shock ~penche @(-.28,.10) >b4', malo='repos /shock ~penche @(-.90,.04) >b4', jade='joues /shock ~penche @(1.02,.04) >b4')

# ================================================================ 27 : vingt heures
P('A', 264, objet('pendule', 1.25, 180, -4, lens=38, av=.10), adrien=None, hero=None, malo=None, jade=None)
P('A', 265, pres('dame_m', 1.45, 2, lens=34), dame_m='coeur|repos /triste +- @derr >cam')
P('A', '265:Ce', va((-.45, .15, 1.62), (-.35, .22, 1.58), (.30, 1.35, 1.36), 32), dame_m='tend|tend /triste @(.34,1.80) >b4')
P('A', '265:celui-là', pres('dame_m', 1.30, 6, lens=36), dame_m='repos|gobelet /tired +-|bocal_retard >cam')
P('A', 266, pres('hero', 1.45, 180, lens=34), hero='repos /triste ~droit @c_h >cam', dame_m=None)
P('A', '266:entêtement', pres('hero', 1.30, 174, lens=36), hero='repos /stern ~fier >cam')
P('A', '266:méfiance', pres('hero', 1.05, 180, v=.03, lens=42), hero='repos /think >cam')
P('A', '266:lis', va((-.95, 1.95, 1.68), (-.85, 1.85, 1.66), (-.40, .15, 1.48), 33), hero='repos|gobelet /stern ~droit +-|contrat >cam')
P('A', '266:page', fixe('p3c', 'p3', 40), hero=None)
P('A', '267:Il', pres('hero', 1.35, 180, lens=35), hero='index_haut|gobelet /smug +-|contrat >cam')
P('A', "267:C'est", pres('hero', 1.20, 186, lens=36), hero='pointe|gobelet /stern +-|contrat >cam')
P('A', 268, pres('dame_m', 1.40, -4, lens=35), dame_m='visiere|repos /shock +- @derr >cam', hero=None)
P('A', '268:vous#1', pres('dame_m', 1.25, 4, lens=36), dame_m='repos /think >cam')
P('A', 269, pres('hero', 1.40, 176, lens=35), hero='repos|gobelet /smile_closed +-|contrat >cam', dame_m=None)
P('A', '269:premier', va((-1.3, 1.85, 1.72), (-1.15, 1.72, 1.70), (-.05, .6, 1.42), 28), hero='index_haut|gobelet /smug +-|contrat >cam', dame_m=None)
P('A', '269:retards', pres('hero', 1.20, 184, lens=37), hero='index_haut|gobelet /grin +-|contrat >cam')
P('A', 270, pres('dame_m', 1.40, 0, lens=35), dame_m='frotte /tired @derr >cam', hero=None)
P('A', 271, va((.65, .15, 1.72), (.55, -.05, 1.66), (.0, -2.1, 1.05), 27), dame_m=None, hero='bras_croises /stern ~assis +- @(.0,-2.05,.42) >cam')
P('A', "271:J'ai#1", pres('hero', 1.35, 178, lens=35), hero='bras_croises /smile_closed ~assis >cam')
P('A', 272, objet('pendule', 1.75, 180, -4, lens=34, av=.12), hero=None)
P('A', '272:soupire', pres('dame_m', 1.40, 0, lens=35), dame_m='repos /tired @derr >cam')
P('A', '272:enlève', va((-.35, .10, 1.72), (-.25, .20, 1.70), (.35, 1.9, 1.52), 31), dame_m=None, dame='repos|paume /smile +-|manteau @(.30,1.80) >d')
P('A', 273, va((-.55, .55, 1.70), (-.45, .42, 1.68), (0, -2.7, 1.72), 24), dame=None, hero='bras_croises /tired ~assis @(.0,-2.05,.42) >cam')
P('A', '273:petite-0.12', objet((BOC[0], BOC[1], 1.26), 1.25, 8, 6, lens=36, av=.10), hero=None)
P('A', '273:essoufflée', va((-.18, -.95, 1.52), (-.18, -.62, 1.44), (-.18, 1.3, 1.36), 31), hero='joues /laugh ~penche @(-.55,1.72) >boc', adrien='repos /shock ~penche @(.18,1.72) >boc', malo='bras_haut|repos /laugh ~penche @(-1.15,1.80) >boc', jade='clap_a|clap_b /laugh ~penche @(.80,1.80) >boc')


# ================================================================ 28 : la rue, la nuit
def nuit(s, f):
    p = L.rue(s, f, 'nuit'); return {**p, 'dep': (-1.0, 3.6, 0), 'loin': (-9.5, 3.4, 0), 'stop': (-8.0, 3.5, 0)}


f.decor('N', nuit, cast={'malo': dict(cle=None), 'adrien': dict(pansements=True), 'hero': {}})
P('N', 274, va((1.4, -.4, 2.0), (1.1, .0, 1.95), (-1.6, 5.6, 1.45), 24, fstop=9), adrien='repos|gobelet /smile +-|boite @(-2.25,3.85) >hero', hero='repos /smile @(-1.25,4.05) >adrien', malo='repos /calm @(-.45,3.75) >adrien', jade='salut|repos /smile @(.30,3.60) >adrien')
P('N', '274:Adrien', pres('adrien', 1.45, 12, lens=34), adrien='repos|gobelet /smile_closed +-|boite >cam', hero=None, malo=None, jade=None)
P('N', '274:Il', pres('adrien', 1.35, -6, lens=35), adrien='salut|gobelet /calm >cam')
P('N', "274:s'en", va((1.2, 2.6, 1.72), (1.0, 2.75, 1.70), (-6.5, 3.8, 1.35), 30, fstop=8), adrien='repos|gobelet /calm +-|boite @(-1.9,3.7)->(-7.0,3.6) >dos')
P('N', 275, pres('malo', 1.50, -8, lens=33), malo='hanche|hanche /think @(-.45,3.75) >cam', adrien=None)
P('N', '275:dix', va((1.05, 2.55, 1.74), (.90, 2.60, 1.73), (-4.1, 3.9, 1.42), 28), malo='hanche|hanche /smug @(-.45,3.75) >dos', adrien='repos|gobelet /calm +-|boite @(-5.6,3.7)->(-7.4,3.6) >dos')
P('N', 276, pres('malo', 1.30, 0, lens=35), malo='salut|hanche /laugh >cam', adrien=None)
P('N', 277, pres('adrien', 1.60, 16, v=-.10, lens=32), malo=None, adrien='repos|gobelet /shock +-|boite @(-7.4,3.6) >cam')
P('N', '277:cherche', pres('adrien', 1.45, 4, v=-.12, lens=33), adrien='hanche|gobelet /nervous +-|boite >cam')
P('N', '277:chaussure', va((-7.9, .85, 1.55), (-7.85, 1.05, 1.52), (-7.4, 3.6, 1.28), 32), adrien='gobelet|gobelet /think ~saute +chaussure|boite >cam')
P('N', 278, pres('adrien', 1.35, -10, lens=35), adrien='hausse /nervous ~droit +- >cam')
P('N', 279, pres('malo', 1.50, 6, v=-.24, lens=33), adrien=None, malo='gobelet|repos /smug +cle_b|- @(-.45,3.75) >cam')
P('N', '279:monte', va((-9.6, 2.4, 1.72), (-9.4, 2.6, 1.70), (-3.0, 3.9, 1.38), 27, fstop=9), malo='gobelet|repos /laugh +cle_b|- @(-3.6,4.0)=>(-5.9,3.9) >cam', hero='repos /laugh @(-2.9,3.3)=>(-5.1,3.3) >cam', jade='repos /laugh @(-2.3,4.75)=>(-4.5,4.75) >cam', adrien='hausse /smile @(-7.3,4.6) >malo')
f.jouer()
