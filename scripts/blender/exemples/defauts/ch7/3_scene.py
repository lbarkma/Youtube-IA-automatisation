# Chapitre 7 (scènes 22 à 25) : la journée d'Adrien, le frigo, la boutique à 19 h, le palier, le carrefour aux canards. Voir scripts/blender/mise_en_scene.py.
import math
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import lieux as L
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan
ROT = 'rotation_euler'
VERROU, FRIGO, PHOTO, MUR_H = (-3.19, .40, 1.17), (2.15, 2.3, 1.12), (2.05, 2.30, 1.17), (1.48, 2.93, 2.42)


# ================================================================ 22 : la journée d'Adrien
def avant(s, f):
    import objets as O, decor_defauts_lieux as DL
    import bpy
    p = L.chez_adrien(s, f, reveils=True, photo=True, porte=1); D = p['porte']; z = math.degrees(D.rotation_euler.z) + 1; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('po_n')]; import decor_village_interieurs as VI; VI._l('rv_l', 14, .8, (1, .92, .8), (-1.0, 1.5, 1.7), (40, 0, 0))
    O.bouger(D, f, [(t, (0, 0, z - a)) for t, a in (('211', 0), ('211:part-0.30', 0), ('211:part+0.25', 95), ('E211+0.1', 95), ('212', 0), ('213:ferme-0.6', 40), ('213:ferme', 0))], 'BEZIER', ROT)
    h = DL.horloge(MUR_H, .24, '#5a6a8a'); h.regler([('211', '16:58'), ('212', '17:10'), ('212:dix-huit', '18:00'), ('213', '18:30')], f)
    k = DL.cle3d(VERROU, None, 1.5, 'cle_s'); r = [('213:double-0.4', 0), ('213:double', 0), ('213:double+0.22', 180), ('213:double+0.55', 180), ('213:double+0.77', 360), ('E213', 360)]
    O.bouger(k, f, [(t, (a, 0, 90)) for t, a in r], 'LINEAR', ROT); O.montrer(k, f, ('213:ferme', 'E214+9'))
    return {**p, 'verrou': VERROU, 'lit_s': (-1.75, .42, .60), 'mur_h': MUR_H, 'mant': (-3.0, 1.05, 1.5)}


f.decor('A', avant, cast={'adrien': dict(pansements=True)})
P('A', 211, va((-1.50, 1.45, 1.02), (-.75, 1.45, 1.00), (-1.42, 2.62, .78), 30, vise2=(-.75, 2.62, .78)))
P('A', '211:veut', pres('adrien', 1.60, 0, lens=33), adrien='mains_hanches /smug ~assis @lit_s >cam')
P('A', '211:boutique', pres('adrien', 1.35, 10, lens=35), adrien='index_haut|repos /smile_closed >cam')
P('A', '211:part', va((1.3, -2.25, 1.75), (1.05, -2.1, 1.72), (-2.4, .0, 1.32), 26), adrien='coucou /smile ~droit @(-.9,-.35)->(-2.75,.0) >dos')


def cage(s, f):
    import objets as O
    p = L.palier(s, f, avec_armoire=False, rayure=True); A = p['adrien']; z = math.degrees(A.rotation_euler.z)
    import decor_defauts_lieux as DL
    K = [('212', 0), ('232:ouvre-0.1', 0), ('232:ouvre+0.30', -100), ('E237', -100)]; O.bouger(A, f, [(t, (0, 0, z + d)) for t, d in K], 'BEZIER', ROT)
    c = DL.cle3d((1.35, -.62, 1.2), None, 1.25, 'cle_t'); a = '233:chaussure'; O.saute(c, f, [(a, (1.32, -.60, 1.12)), (a + '+0.42', (1.22, -.95, .05)), (a + '+0.66', (1.12, -1.10, .05)), (a + '+0.80', (1.08, -1.16, .05))], tour=(0, 500, 0)); c.rotation_euler = (0, 0, 0); O.montrer(c, f, (a, 'E233'))
    return {**p, 'bas': (-1.55, 1.75, -.62), 'mi': (-.72, 1.62, -.05), 'arr': (1.35, -.10, 0), 'dev': (1.35, -.30, 0), 'chez': (2.52, -.28, 0), 'bord': (-.60, 1.55, 0)}


f.decor('E', cage, cast={'adrien': dict(pansements=True), 'malo': dict(cle=None)})
MONTE = va((1.55, -2.15, 1.85), (1.45, -2.05, 1.82), (-.35, .9, 1.15), 27)
P('E', 212, MONTE, adrien='repos /smile @mi->arr >p13')
P('A', '212:pour', pres('adrien', 1.75, 62, v=-.22, lens=30), adrien='repos|paume /smile_closed +-|manteau @(-2.45,.95) >cam')
P('E', '212:À#1', MONTE, adrien='repos /tired ~fatigue +- @mi->arr >p13')
P('A', '212:éteindre', pres('adrien', 1.60, 14, lens=33), adrien='tend|tend /think ~droit +- @(1.15,1.35) >d')
P('A', '212:rappelle', pres('adrien', 1.30, 4, lens=36), adrien='menton|repos /dazed >cam')
P('E', 213, MONTE, adrien='repos /dazed ~fatigue @mi->arr >p13')
P('A', '213:chaussette', pres('adrien', 1.50, -8, lens=34), adrien='gobelet|pointe /smile +chaussette_carre|- ~assis @lit_s >cam')
P('A', '213:penser', va((-.35, -1.75, 1.72), (-.55, -1.55, 1.70), (-2.75, .10, 1.42), 28), adrien='repos|tend /calm +-|- ~droit @(-1.9,-.25)->(-2.62,.10) >porte_p')
P('A', '213:double', va((-2.35, -.28, 1.42), (-2.50, -.16, 1.38), (-3.19, .42, 1.12), 36), adrien=None)
P('A', '213:comme', pres('adrien', 1.45, 28, lens=34), adrien='mains_hanches /smile_closed @(-2.45,.0) >cam')
P('A', 214, pres('adrien', 1.60, 20, v=-.10, lens=32), adrien='hanche|hanche /smile >cam')
P('A', '214:juste', pres('adrien', 1.25, 12, lens=36), adrien='coeur|hanche /shock >cam')


def apres(s, f):
    import objets as O, decor_defauts_lieux as DL
    p = L.chez_adrien(s, f, reveils=True, photo=True, desordre=True); h = DL.horloge(MUR_H, .24, '#5a6a8a'); a = f.t('215:dix-neuf'); h.regler([('215', '18:32')] + [(a - .5 + .1 * i, '%d:%02d' % divmod(18 * 60 + 32 + int(33 * i / 12), 60)) for i in range(13)] + [('216', '19:06'), ('217', '19:09'), ('220', '19:12'), ('228', '19:30')], f)
    c = (.2, -2.35, 1.60); w = (.2, -1.45, 1.44); t = L.ecran('voisin', O.telephone('voisin', 'Voisin', [], appel='appeler ?', cheveux='#3a2a22'), .30, .50, w, c, .5); O.montrer(t, f, ("216:s'arrête", '217')); d = O.decalque('tel_pose', O.telephone('voisin', 'Voisin', [], appel='appeler ?', cheveux='#3a2a22'), .10, .167, (1.12, -.40, .972), (0, 0, 78), .5); O.montrer(d, f, ('218', 'E220+0.5'))
    pt = O.decalque('pouce', O.doigt(), .13, .26, (.262, -1.52, 1.27), (0, 0, 0), .25); import mathutils; pt.rotation_euler = (mathutils.Vector(c) - mathutils.Vector(w)).to_track_quat('Z', 'Y').to_euler(); O.bouger(pt, f, [("216:s'arrête", (.30, -1.53, 1.17)), ("216:s'arrête+0.45", (.262, -1.53, 1.255)), ('E216', (.264, -1.53, 1.25))]); O.montrer(pt, f, ("216:s'arrête", '217'))
    return {**p, 'mur_h': MUR_H, 'ph': PHOTO, 'fri': FRIGO, 'tc': c, 'tw': w, 'tpo': (1.12, -.40, .97), 'beurre': (1.57, -.76, 1.0)}


f.decor('B', apres, cast={'adrien': dict(pansements=True)})
P('B', 215, va((-.6, -2.7, 1.95), (-.3, -2.55, 1.90), (.25, .6, 1.10), 24, fstop=9), adrien='visiere|repos /nervous @(-1.7,-.55)=>(.05,-.95) >cam')
P('B', '215:beurre', pres('adrien', 1.45, 12, lens=34), adrien='menton|tend /think ~penche @(1.95,.25) >cam')
P('B', '215:quand', va((2.5, -2.3, 1.80), (2.3, -2.15, 1.75), (-1.2, -.6, .85), 26), adrien='bras_haut|bras_haut /tired ~droit @(-.75,-.55) >cam')
P('B', '215:dix-neuf-0.45', objet('mur_h', 1.25, 0, -6, lens=38, av=.14), adrien=None)
P('B', 216, pres('adrien', 1.45, 8, lens=34), adrien='repos /triste @(-.45,-.45) >cam')
P('B', '216:téléphone', pres('adrien', 1.35, -8, lens=35), adrien='telephone|index_haut /nervous +tel|- >cam')
P('B', "216:s'arrête", fixe('tc', 'tw', 34), adrien=None)
P('B', 217, pres('adrien', 1.25, 0, lens=36), adrien='menton|repos /think +- @(-.45,-.45) >d')
P('B', '217:garde', pres('adrien', 1.15, 6, lens=37), adrien='repos /shock >cam')
P('B', '217:canard', va((1.75, .95, 1.35), (1.95, 1.45, 1.22), 'ph', 34), adrien=None)
P('B', '217:chaise', va((-.55, -1.95, 1.35), (-.35, -1.85, 1.25), (.75, -.5, .82), 32))
P('B', '217:juste', pres('adrien', 1.30, -10, lens=36), adrien='chut|repos /nervous >cam')
P('B', 218, objet('tpo', .85, -28, 34, lens=36, av=.05), adrien=None)
P('B', "218:s'assoit", va((-.2, -2.75, 1.65), (.15, -2.60, 1.62), (1.05, -.3, 1.05), 25), adrien='repos /triste ~assis @a_c >d')
P('B', 219, pres('adrien', 1.35, 16, lens=35), adrien='repos /nervous >d')
P('B', 220, objet('fri', 2.1, 0, 2, lens=30, av=.10), adrien=None)


# ================================================================ 23 : la boutique à dix-neuf heures
def boutique(s, f):
    import bpy, objets as O, decor_defauts as DD
    p = L.boutique(s, f, 'soir', gratuit=False, pendule='19:00', porte=1); p['horloge'].regler([('221', '18:59'), ('221+0.5', '19:00'), ('222', '19:20'), ('224', '19:21'), ('226', '19:25'), ('227', '19:30')], f)
    D = p['porte_ob']; z = math.degrees(D.rotation_euler.z) + 1; O.bouger(D, f, [(t, (0, 0, z - a)) for t, a in (('221', 0), ('222:ouvres-0.1', 0), ('222:ouvres+0.28', 100), ('E225', 100), ('226', 0))], 'BEZIER', ROT); O.dehors()
    # la dame éteint les lampes, une par une
    for k, n, r in (('226', 'b_n', .35), ('226:ranger', 'b_v', .3), ('226:vingt', 'b_h', .55)):
        o = bpy.data.objects.get(n)
        if o: e = o.data.energy; [(setattr(o.data, 'energy', v), o.data.keyframe_insert('energy', frame=int(round(f.t(t) * f.fps)) + 1)) for t, v in ((k, e), (k + '+0.45', e), (k + '+0.55', e * r))]
    c = (.62, -.52, 1.60); w = (.62, .40, 1.44); t = L.ecran('ad', O.telephone('ad', 'Adrien', [], appel=True), .30, .50, w, c, .5); O.montrer(t, f, ('227:téléphone', '228'))
    return {**p, 'tc': c, 'tw': w, 'a_co': (.95, .98, .99), 'seuil': (0, -2.25, 0)}


f.decor('C', boutique, cast={'malo': dict(cle=None), 'hero': {}})
P('C', 221, objet('pendule', 1.55, 180, -4, lens=36, av=.14))
P('C', "221:n'est", va((-.35, -2.6, 1.75), (-.2, -2.45, 1.72), (.0, .4, 1.36), 24, fstop=9), hero='bras_haut|repos /laugh ~saute @(-1.05,-.35) >malo', malo='repos|bras_haut /laugh ~saute @(-.15,-.40) >hero', jade='clap_a|clap_b /laugh ~assis @a_co >hero')
P('C', '222', va((.55, .15, 1.75), (.45, -.05, 1.74), (.0, -2.6, 1.30), 28), hero='bras_haut|tend /laugh ~droit @(-.05,-1.1)->seuil >dos', malo=None, jade=None)


def rue(s, f):
    p = L.rue(s, f, 'jour'); return {**p, 'seuil_b': (4.1, 8.35, .10)}


f.decor('R', rue, cast={'malo': dict(cle=None), 'adrien': dict(pansements=True)})
P('R', "222:l'accueillir", va((2.35, 6.85, 1.74), (2.55, 6.92, 1.73), (4.1, 7.95, 1.52), 29), hero='bras_haut|bras_haut /laugh @(4.1,7.85) >cam')
P('R', '222:personne', va((1.35, 7.0, 1.85), (1.05, 6.95, 1.82), (-8, 3.9, 1.15), 25, fstop=9), hero=None)
P('R', 223, va((2.45, 6.85, 1.72), (2.60, 6.95, 1.71), (4.25, 7.95, 1.56), 29), hero='repos|tend /dazed @(3.85,7.70) >cam', malo='menton|repos /think @(4.45,7.40) >hero')
P('R', 224, pres('hero', 1.20, -58, lens=33), hero='joues /shock >cam', malo=None)
P('R', "224:J'ai", pres('hero', 1.10, -50, lens=35), hero='index_haut|repos /stern >cam')
P('C', 225, pres('jade', 1.45, -10, lens=34), hero=None, jade='menton|repos /triste ~assis @a_co >cam')
P('C', "225:S'il", pres('jade', 1.25, -4, lens=36), jade='repos /nervous >cam')
P('C', 226, va((-.2, -2.3, 1.75), (-.15, -2.0, 1.75), (.35, 1.8, 1.72), 25, fstop=9), dame='bras_haut|repos /calm @(-.55,2.0) >dos', jade='repos /nervous ~assis @a_co >d', hero=None)
P('C', '226:vingt', pres('dame', 1.35, 0, lens=35), dame='index_haut|repos /tired @derr >cam', jade=None)
P('C', 227, pres('hero', 1.45, 180, lens=34), hero='telephone|repos /nervous +tel|- @(-.35,-.55) >cam', dame=None)
P('C', '227:téléphone', fixe('tc', 'tw', 34), hero=None)
P('B', 228, pres('adrien', 1.45, 58, lens=34), adrien='appel|repos /triste ~droit +tel|- @(-2.35,-.10) >cam')
P('C', 229, pres('hero', 1.30, 176, lens=36), hero='appel|repos /think +tel|- @(-.35,-.55) >cam')
P('B', 230, pres('adrien', 1.40, 50, lens=35), adrien='appel|bras_haut /pained +tel|- @(-2.35,-.10) >cam')
P('B', '230:enfermé', va((1.6, -2.4, 1.95), (1.35, -2.25, 1.9), (-2.1, .1, 1.05), 23, fstop=9), adrien='appel|tend /shock >cam')
P('B', '230:vite', pres('adrien', 1.15, 40, lens=38), adrien='appel|poing /pained >cam')
P('R', 231, va((-5.6, 1.3, 1.45), (-5.9, 1.5, 1.45), (-3.4, 3.4, 1.35), 27), malo='gobelet|repos /grin +cle_b|- @(1.6,3.9)=>(-5.6,3.0) >(-9,2,1.4)', hero=None)
P('R', '231:ficelle', pres('malo', 1.75, 0, v=-.24, lens=31), malo='paume|repos /grin +cle_b|- @(-3.2,2.4) >cam')

# ================================================================ 24 : le palier
P('E', 232, va((-.35, -1.95, 1.75), (-.15, -1.85, 1.74), (1.75, .0, 1.40), 27), adrien=None, malo='tend|repos /stern +cle_b|- @(1.45,-.10) >p13', hero='repos /nervous @(.55,-.55) >p13')
P('E', '232:tombe', va((.30, -2.35, 1.70), (.38, -2.2, 1.68), (1.55, -.25, 1.32), 27), adrien='bras_haut|gobelet /shock ~penche +-|chaussure @(2.45,-.25)->(1.85,-.30) >malo', malo='tend|tend /shock +-|- @(1.10,-.10) >adrien', hero='tend|tend /shock @(.62,-.60) >adrien')
P('E', '232:chaussure', pres('adrien', 1.45, -14, v=-.08, lens=33), adrien='repos|gobelet /laugh ~droit +-|chaussure @(1.75,-.35) >cam', malo=None, hero=None)
P('E', 233, pres('adrien', 1.35, -20, lens=35), adrien='index_haut|gobelet /laugh +-|chaussure @(1.55,-.55) >cam')
P('E', '233:chaussure', va((.70, -2.15, 1.20), (.78, -2.02, 1.10), (1.30, -.6, .88), 25), adrien='gobelet|repos /laugh +chaussure|- @(1.55,-.35) >cam')
P('E', 234, pres('hero', 1.40, 6, lens=35), hero='index_haut|repos /shock +- @(.45,-.65) >cam', adrien=None)
P('E', "234:c'est", va((-.6, -2.45, 1.72), (-.75, -2.3, 1.70), (.75, -.5, 1.42), 28), hero='tend|repos /stern @(.55,-.60)->(.05,-.35) >adrien', adrien='repos|gobelet /nervous ~droit +-|chaussure @(1.45,-.50)->(.95,-.35) >hero')
P('E', 235, va((-.15, -1.35, 1.72), (-.22, -1.15, 1.70), (-.85, 1.45, 1.40), 30), hero='hausse /stern @(-.92,1.35) >cam', adrien=None)
P('E', '235:Pourquoi', pres('hero', 1.20, 10, lens=37), hero='menton|repos /think >cam')
P('E', 236, va((.55, -2.35, 1.65), (.45, -2.2, 1.64), (.05, -.05, 1.32), 29), adrien='gobelet|bras_haut /nervous ~saute +chaussure|- @(.10,.05) >cam', hero=None)
P('E', '236:pas', pres('adrien', 1.25, 0, lens=36), adrien='repos /triste ~droit +- >cam')
P('E', 237, va((1.05, -.95, 1.74), (.90, -.80, 1.72), (-.75, 1.4, 1.20), 26), adrien='repos /smile_closed @(-.15,1.15)->(-.55,1.45) >g', hero='tend|tend /shock @(-1.45,1.70,-.42) >adrien')
P('E', '237:Adrien', va((.25, .35, .62), (.12, .45, .55), (-.62, 1.5, .28), 32), adrien='bras_haut|bras_haut /smile ~saute @(-.55,1.45)->(-.80,1.55,-.05) >g')


# ================================================================ 25 : trois carrefours
P('R', 238, va((-5.7, .5, 1.15), (-5.5, .7, 1.12), (-4.4, 3.6, 1.02), 26), adrien='tend|tend /triste ~accroupi @(-4.9,3.4) >cam', hero='supplie /shock @(-3.85,3.75) >adrien', malo=None)
P('R', '238:deuxième', va((-1.5, 3.2, 1.45), (-1.6, 3.45, 1.42), (-1.85, 7.0, 1.12), 25), adrien='visiere|repos /think ~accroupi @(-1.75,6.2) >g', hero='tend|tend /pained @(-.80,6.5) >adrien', malo='facepalm|repos /tired @(-2.75,6.6) >cam')


def carrefour(s, f):
    import decor_defauts_lieux as DL, decor_defauts as DD, objets as O
    p = DL.carrefour(s.sc, 'soir'); DL.lumiere(s.sc, 'soir'); f_ = f; DL.canards(f_, '239', 'E246+0.3', (0, .2), (0, 6.0))
    a, b = '243', '243+0.55'; Y = -2.60; r = O.raide_parle(f, '243', '244:Si', [('243', 'E243')], 'shock', 180, 'raide_a'); O.bouger(r, f, [(a, (.0, Y + .25, 1.24)), (b, (.0, Y + .25, 1.42)), ('E243', (.0, Y + .25, 1.44)), ('244-0.1', (-.05, Y, 2.30)), ('244:Si', (-.05, Y, 2.32))]); O.bouger(r, f, [(a, (0, -88, 180)), (b, (0, -8, 180)), ('E243', (0, -4, 180)), ('244-0.1', (0, 0, 180))], 'BEZIER', ROT)
    m = O.adrien_raide('smug', (-.05, Y, 2.32), 180); O.montrer(m, f, ('244:Si', '245'))
    q = O.adrien_raide('shock', (-.90, -1.2, 2.3), 90, 'raide_c'); t0, tm, t1 = f.t('245'), f.t('245:Malo'), f.t('246'); O.bouger(q, f, [(t0 + (tm - t0) * i / 16, (-.80, -1.20 + 2.4 * i / 16, 2.20 + (.05 if i % 2 else 0))) for i in range(16)] + [(tm + (t1 - tm) * i / 16, (-.44, 1.20 + 2.1 * i / 16, 2.20 + (.05 if i % 2 else 0))) for i in range(17)], 'LINEAR'); O.montrer(q, f, ('245', '246'))
    w = O.adrien_raide('angry', (.75, 5.1, 2.32), 0, 'raide_f'); t2, t3 = f.t('246'), f.t('E246') + .3; O.bouger(w, f, [(t2 + (t3 - t2) * i / 14, (.75, 5.1, 2.32 + (.045 if i % 2 else 0))) for i in range(15)], 'LINEAR'); O.montrer(w, f, ('246', 'E246+1'))
    return {**p, 'cane': (0, .9, .28), 'croix': (-1.6, 7.67, 3.4), 'h_ph': (-1.6, 7.67, 3.05)}


f.decor('S', carrefour, cast={'malo': dict(cle=None), 'adrien': dict(pansements=True)})
P('S', '238:troisième', va((1.6, -4.75, 2.10), (1.25, -4.65, 2.02), (-.2, 1.8, 1.02), 21, fstop=11), hero='repos /shock @(-.35,-3.3)=>(-.35,-2.35) >dos', malo='repos /shock @(.45,-3.4)=>(.40,-2.40) >dos', adrien='repos /smile @(1.15,-3.4)=>(1.10,-2.45) >dos', jade='repos|gobelet /shock +-|boite @(-1.0,-3.0)=>(-.98,-2.10) >dos')
P('S', 239, va((1.75, -.55, .55), (1.55, -.35, .50), (0, .85, .22), 32), hero=None, malo=None, adrien=None, jade=None)
P('S', '239:Un#1', objet('cane', 1.75, 62, 8, lens=36, av=.12, h=.02))
P('S', '239:neuf', va((2.5, 1.4, .62), (2.35, 1.9, .56), (0, 1.1, .15), 26, fstop=9))
P('S', '239:traversent', va((.1, 3.4, .52), (.1, 3.1, .60), (0, -2.6, 1.02), 24, fstop=9), hero='repos /shock @(-.40,-2.55) >cam', malo='joues /laugh @(.45,-2.60) >cam', adrien='coeur|repos /smile @(1.25,-2.60) >cam', jade='repos|gobelet /shock +-|boite @(-1.25,-2.60) >cam')
P('S', 240, pres('jade', 1.45, 180, lens=34), jade='repos|gobelet /tired +-|boite @(-.95,-2.60) >cam', hero=None, malo=None, adrien=None)
P('S', 241, objet('h_ph', 2.4, 0, -14, lens=34, av=.2), jade=None)
P('S', '241:comprends', pres('hero', 1.40, 176, lens=35), hero='menton|repos /think @(-.40,-2.55) >cam')
P('S', "241:qu'Adrien", va((1.9, -3.9, .42), (1.75, -3.8, .40), (.95, -2.65, .32), 30), hero=None, adrien='repos /smile @(1.45,-2.70)->(.95,-2.65) >g')
P('S', '241:arrivera', pres('hero', 1.20, 184, lens=37), hero='index_haut|repos /shock >cam', adrien=None)
P('S', 242, va((.35, 1.1, 1.74), (.30, .85, 1.72), (.0, -2.4, 1.34), 28), hero='tend|tend /stern @(-.95,-2.45) >adrien', adrien='repos /shock @(-.05,-2.5) >cam', malo='tend|tend /laugh @(.85,-2.45) >adrien')
P('S', 243, va((.25, 1.7, 1.74), (.20, 1.45, 1.73), (.0, -2.4, 1.40), 27), hero='tend|tend /stern @(-1.45,-2.45) >cam', malo='tend|tend /laugh @(1.66,-2.45) >cam', adrien=None)
P('S', 244, va((-.55, .75, 1.70), (-.50, .60, 1.70), (-.35, -2.4, 1.86), 30), hero='bras_haut|bras_haut /stern @(-.45,-2.30) >cam', malo='bras_haut|bras_haut /grin @(.65,-2.30) >cam')
P('S', '244:Si', va((-.35, .10, 2.05), (-.60, -.15, 2.12), (-.75, -2.5, 2.20), 33))
P('S', 245, va((3.6, .2, 1.55), (3.55, 1.7, 1.52), (-.4, -.1, 1.42), 22, vise2=(-.4, 1.9, 1.42), fstop=9), hero='bras_haut|bras_haut /shock @(-.62,-.85)->(-.62,1.55) >d', malo='bras_haut|bras_haut /laugh @(-.62,-1.85)->(-.62,.55) >d', jade='repos|gobelet /laugh +-|boite @(-1.45,-2.6)=>(-1.45,-.4) >d')
P('S', '245:Malo', va((-2.6, 4.6, 1.10), (-2.7, 4.8, 1.15), (-.4, 2.2, 1.45), 26), hero='bras_haut|bras_haut /shock @(-.62,1.55)->(-.62,3.65) >cam', malo='bras_haut|bras_haut /laugh @(-.62,.55)->(-.62,2.65) >cam', jade=None)
P('S', 246, va((-.05, 2.0, 1.60), (-.05, 2.2, 1.60), (.10, 4.95, 1.80), 29), malo='bras_haut|bras_haut /laugh @(.0,4.95) >cam', hero=None)
f.jouer()
