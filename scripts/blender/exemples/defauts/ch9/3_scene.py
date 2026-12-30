# Chapitre 9 (scènes 29 à 32) : la crêpe au plafond, le camion à cinq mille, le cinéma, le palier du début. Voir scripts/blender/mise_en_scene.py.
import math
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import lieux as L
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan
ROT = 'rotation_euler'; REV = (-1.54, 2.50, .78); TX, TY = .55, .05


# ================================================================ 29 : le lundi matin
def matin(s, f):
    import objets as O, decor_defauts_lieux as DL
    p = L.chez_toi(s, f, crepes=True, bureau=False, porte=102); p['reveil_h'].regler([('280', '7:20')], f); po = p['porte']; z = math.degrees(po.rotation_euler.z); fe = z - 102 * p.get('sens', 1)
    O.bouger(po, f, [('280', (0, 0, fe)), ('288:lundi-0.35', (0, 0, fe)), ('288:lundi+0.05', (0, 0, z))], 'BEZIER', ROT); O.montrer(p['cles'][1], f, ('E290+5', 'E290+6'))
    c = DL.cle3d((0, 0, 0), L.BLEU, 1.35, 'cle_v'); O.saute(c, f, [('285:lance', (-1.55, -.55, 1.55)), ('285:lance+0.62', (.02, -.75, 1.55))], g=5.0, tour=(0, 620, 0)); O.montrer(c, f, ('285:lance', '285:lance+0.62'))
    O.poubelle((-1.40, -2.45, 0)); d = DL.dossier((0, 0, 0)); d.rotation_euler = (math.radians(68), 0, math.radians(180)); O.saute(d, f, [('287:toute+0.15', (-1.40, -2.38, 1.35)), ('287:toute+0.75', (-1.40, -2.44, .42))], g=6.0); O.montrer(d, f, ('287:toute', "287:n'a"))
    q = DL.siege('sa_chaise', (TX, TY + .84, 0), 0, '#b89a78', '#8fb0d8'); O.montrer(q, f, ('290:poses', 'E290+9')); x, y, zz = p['crochets']
    return {**p, 'rev': REV, 'cro': (x, y, zz), 'seuil': (2.85, .82, 0), 'plafond': (-1.55, -.55, 3.0), 'pou': (-1.40, -2.45, .75), 'piano': (-2.30, -.70, 0)}


f.decor('A', matin, cast={'hero': dict(pyjama=True), 'malo': dict(cle='12')})
P('A', 280, va((.75, -.05, 1.62), (.50, .20, 1.60), (-1.35, 1.8, 1.36), 27), hero='gratte|repos /tired ~droit @(-1.05,1.75) >cam')
P('A', '280:sonné', objet(REV, .78, -8, 6, lens=40, av=.10), hero=None)
P('A', '280:crêpe', pres('hero', 1.40, 30, v=.04, lens=35), hero='repos /smile_closed @(-1.05,1.75) >g')
P('A', '280:seul', pres('hero', 1.20, 24, lens=37), hero='repos /shock >cam')
P('A', 281, va((-.35, -1.95, 1.72), (-.55, -1.80, 1.70), (-2.35, -.55, 1.45), 28), hero=None, malo='poing|repos /smile +poele|- @piano >cam')
P('A', "281:J'ai", pres('malo', 1.35, 40, lens=35), malo='poing|index_haut /grin +poele|- >cam')
P('A', 282, objet('cro', .95, -90, 3, lens=40, av=.14), malo=None)
P('A', '282:ficelle', pres('malo', 1.40, 38, v=-.20, lens=33), malo='repos /smile_closed +- @piano >cam')
P('A', 283, pres('hero', 1.45, 8, v=-.10, lens=34), malo=None, hero='gobelet|repos /think +cle|- @(-.55,-.55) >cam')
P('A', "283:J'ai", pres('hero', 1.25, 0, lens=36), hero='index_haut|repos /smug +- >cam')
P('A', 284, va((-1.35, -2.35, 1.30), (-1.35, -2.20, 1.36), (-1.70, -.55, 2.12), 21), hero=None, malo='poing|index_haut /laugh +poele|- @(-2.10,-.50) >cam')
P('A', 285, va((1.35, -2.1, 1.72), (1.2, -2.0, 1.70), (-.35, -.4, 1.42), 28), hero='gobelet|repos /smile +as_vide|- @(.15,-.85) >malo', malo='repos /smile +- @(-1.75,-.55) >hero')
P('A', '285:lance', va((-.75, -2.65, 1.70), (-.72, -2.55, 1.70), (-.75, -.5, 1.50), 25), hero='gobelet|bras_haut /shock +as_vide|- @(.20,-.75) >malo', malo='bras_haut|repos /laugh @(-1.75,-.55) >hero')
P('A', '285:parce', pres('hero', 1.68, 6, v=-.38, lens=30), hero='gobelet|gobelet /smile +as_vide|cle_b @(.20,-.75) >cam', malo=None)
P('A', '285:face', pres('hero', 1.25, -4, lens=36), hero='pouce|repos /smile_closed +- >cam')
P('A', 286, pres('malo', 1.45, 34, lens=34), hero=None, malo='gobelet|repos /smile +ratures|- @(-1.65,-.60) >cam')
P('A', '286:manque', pres('malo', 1.25, 28, lens=36), malo='repos|index_haut /grin +- >cam')
P('A', 287, pres('hero', 1.45, 62, lens=34), malo=None, hero='gobelet|repos /calm +dossier|- @(-1.75,-1.45) >cam')
P('A', '287:toute', objet('pou', 1.45, 168, 24, lens=36, av=.10, h=.12), hero=None)
P('A', "287:n'a", pres('hero', 1.30, 140, lens=35), hero='hausse /smile +- @(-2.25,-1.95) >cam')
P('A', 288, va((1.75, -1.05, 1.70), (1.62, -1.02, 1.69), (-.5, -.75, 1.42), 28), hero='gobelet|repos /shock +as_vide|- @(-.25,-1.15) >cam', malo='gobelet|repos /shock +crepe|- @(-.75,-.35) >cam')
P('A', '288:lundi', va((.55, -.55, 1.72), (.75, -.42, 1.71), (2.85, .75, 1.42), 29), hero=None, malo=None, adrien='porte|repos /smile +chaise|- @seuil >cam')
P('A', 289, pres('adrien', 1.45, -66, lens=34), adrien='porte|repos /nervous +chaise|- >cam')
P('A', '289:Je', pres('adrien', 1.25, -72, lens=36), adrien='porte|coeur /triste +chaise|- >cam')
P('A', 290, va((-.45, -1.95, 1.72), (-.30, -1.85, 1.70), (1.75, .55, 1.38), 28), adrien='repos /shock +- @(2.45,.80) >hero', hero='tend|porte /smile +-|chaise @(1.80,-1.00)->(1.35,-1.10) >cam')
P('A', '290:poses', va((TX, -2.75, 1.62), (TX, -2.45, 1.60), (TX, .4, 1.20), 25), hero='repos /smile_closed +- ~assis @a_e >adrien', malo='coeur|repos /laugh +- ~assis @a_o >adrien', adrien='coeur|repos /laugh ~assis @(.55,.85,.645) >cam')


# ================================================================ 30 : le camion
def marche():
    """Le marchepied en bois au pied de la cabine : on s'assoit dessus."""
    from decor_maison_campagne import boite, uni
    b, c = uni('#b8793e', .6), uni('#8a5528', .7); boite('mp_t', (4.42, 3.98, .50), (5.48, 4.40, .57), b, .01); [boite('mp_p', (x, 4.02, 0), (x + .07, 4.38, .50), c, .008) for x in (4.48, 5.35)]; boite('mp_b', (4.55, 4.30, .12), (5.35, 4.34, .48), c, .006)


def jour(s, f):
    import bpy, objets as O
    p = L.rue(s, f, 'jour'); q = bpy.data.objects[p['camion']['pancarte']]; q.rotation_euler.y = math.radians(13)
    marche()
    return {**p, 'pas': (4.95, 3.98, .60)}


f.decor('R', jour, cast={'malo': dict(cle='12'), 'adrien': {}, 'hero': {}})
P('R', 291, va((-1.9, .7, 1.85), (-1.55, .95, 1.82), (1.4, 5.0, 1.55), 24, fstop=9), hero='repos /shock @(-.95,3.35)->(-.25,3.30) >camion_c', malo='repos /shock @(-1.85,3.65)->(-1.15,3.60) >camion_c')
P('R', '291:pancarte', objet('panneau', 1.75, 0, -4, lens=36, av=.14), hero=None, malo=None)
P('R', 292, pres('vendeur', 1.50, -10, lens=34), vendeur='dos /smile @(1.55,3.15) >cam')
P('R', '292:Je', pres('vendeur', 1.30, 0, lens=36), vendeur='tend|dos /smug >cam')
P('R', 293, pres('hero', 1.45, 14, lens=34), hero='repos /calm @(.35,3.05) >cam', vendeur=None)
P('R', '293:méfiance', pres('hero', 1.0, 8, v=.03, lens=44), hero='repos /think >cam')
P('R', 294, va((.95, 1.15, 1.70), (.95, 1.30, 1.70), (.95, 3.1, 1.60), 34), hero='mains_hanches /stern ~penche @(.62,3.05) >vendeur', vendeur='repos /nervous ~choc @(1.42,3.15) >hero')
P('R', 295, va((1.6, .9, 1.72), (1.65, 1.05, 1.71), (1.75, 3.2, 1.50), 29), hero=None, vendeur='tend|tend /shock ~choc @(1.45,3.15)->(1.95,3.25) >cam')
P('R', '295:descends', pres('vendeur', 1.35, -8, lens=35), vendeur='bras_croises /stern ~droit >cam')
P('R', 296, va((4.0, 1.35, 1.45), (4.1, 1.55, 1.42), (4.55, 4.0, 1.15), 30), vendeur=None, hero='bras_croises /calm ~assis @pas >cam')


def soir(s, f):
    import objets as O
    import bpy
    p = L.rue(s, f, 'soir'); marche(); X, Y, Zm = .60, 2.35, 1.02; m = O.decalque('paume', O.paume(), .36, .468, (X, Y, Zm), (0, 0, 0), .25); c = O.onze_euros((X - .01, Y - .035, Zm + .004), .52, 8); l = bpy.data.objects.new('l_main', bpy.data.lights.new('l_main', 'AREA')); bpy.context.collection.objects.link(l); l.location = (X, Y - .45, Zm + .55); l.rotation_euler = (math.radians(38), 0, 0); l.data.energy, l.data.size, l.data.color = 2.2, .5, (1, .9, .75); [O.montrer(o, f, ('299:onze-0.3', '300')) for o in (m, c, l)]
    return {**p, 'pas': (4.95, 3.98, .60), 'main': (X, Y + .02, Zm)}


f.decor('S', soir, cast={'malo': dict(cle='12'), 'adrien': {}, 'hero': {}})
P('S', 297, va((2.2, .9, 1.65), (2.5, 1.0, 1.62), (4.35, 4.1, 1.30), 26, fstop=9), hero='bras_croises /calm ~assis @pas >cam', vendeur='repos /tired ~fatigue @(3.15,3.45) >hero')
P('S', '297:Trois', pres('hero', 1.35, 0, lens=35), hero='bras_croises /smug ~assis >cam', vendeur=None)
P('S', '297:supplie', va((3.0, 1.0, 1.40), (3.1, 1.15, 1.38), (4.05, 3.8, 1.10), 28), hero='bras_croises /stern ~assis @pas >vendeur', vendeur='supplie /triste ~accroupi @(3.55,3.35) >hero')
P('S', 298, pres('vendeur', 1.50, -6, lens=33), hero=None, vendeur='supplie /pained ~accroupi >cam')
P('S', '298:laissez', pres('vendeur', 1.35, 4, lens=35), vendeur='joues /triste ~accroupi >cam')
P('S', 299, pres('hero', 1.45, 10, lens=34), vendeur=None, hero='repos /nervous ~droit @(.60,3.05) >cam')
P('S', '299:onze-0.3', objet('main', .62, 0, 62, lens=38, av=.06), hero=None)
P('S', 300, va((.55, .75, 1.72), (.65, .90, 1.71), (1.0, 3.6, 1.48), 28), hero='repos /shock @(.10,3.05) >adrien', malo='repos /shock @(1.95,3.15) >adrien', adrien='repos|gobelet /smile +-|enveloppe @(1.05,3.75) >cam')
P('S', '300:Et', pres('adrien', 1.30, 4, lens=36), hero=None, malo=None, adrien='index_haut|gobelet /smug +-|enveloppe >cam')
P('S', 301, va((1.55, 1.35, 1.95), (1.60, 1.75, 1.98), (1.75, 5.3, 2.02), 30), adrien=None, malo='bras_haut|poing /laugh +-|poele @dedans >cam')
P('S', 302, va((1.05, .75, 1.72), (1.05, .95, 1.70), (1.05, 3.2, 1.45), 29), malo=None, adrien='tend|repos /smile +enveloppe|- @(.55,3.10) >vendeur', vendeur='tend|repos /smile_closed ~droit @(1.65,3.15) >adrien')
P('S', '302:clés', pres('vendeur', 1.45, 0, v=-.30, lens=32), adrien=None, vendeur='gobelet|repos /smile +cle_camion|- @(1.65,3.15) >cam')
P('S', '302:camion', va((1.12, 1.35, 1.42), (1.12, 1.52, 1.38), (1.12, 3.15, 1.20), 36), adrien='repos|tend /smile_closed +- @(.52,3.10) >vendeur', vendeur='repos|gobelet /smile +-|cle_camion @(1.70,3.15) >adrien')
P('S', 303, va((1.0, .35, 1.75), (1.05, .60, 1.72), (1.05, 3.1, 1.38), 25), adrien='tend|repos /shock ~choc @(1.05,3.65) >cam', vendeur='bras_haut|repos /shock ~choc +cle_camion|- @(2.35,3.45) >cam', hero='tend|tend /shock ~penche @(-.55,2.75)=>(.45,2.85) >vendeur', jade='bras_haut|tend /shock ~penche @(.30,2.35)=>(1.05,2.55) >vendeur', malo='tend|tend /shock ~penche @(-1.05,3.45)=>(-.05,3.35) >vendeur')


# ================================================================ 31 : quatre chaises
def cafe(s, f):
    import objets as O
    p = L.cafe(s, f, heure='soir', barres=12, photo='dos', chaises=4); c = (-.6, -.9, 1.60); w = (.1, -.2, 1.44); m = L.ecran('main', O.paume(('18 h 30',)), .50, .65, w, c, .4); O.montrer(m, f, ('309', '309:Malo')); return {**p, 'mc': c, 'mw': w, 'tab': (2.35, 1.55, 1.30)}


f.decor('Q', cafe, cast={'malo': dict(cle='12'), 'adrien': {}, 'hero': {}})
f.groupe('salle', ['h02', 'h05', 'h06', 'h08'])
P('Q', 304, va((3.00, -1.45, 1.80), (2.95, -1.20, 1.76), (2.30, 1.5, 1.22), 25, fstop=9), hero='repos /smile ~assis @a_o >jade', jade='repos /smile ~assis @a_e >hero', malo='salut|repos /laugh ~assis @a_n >adrien', adrien='coeur|repos /laugh ~assis @a_s >d')
P('Q', '304:entêtement', objet('pho', 1.45, 0, -4, lens=36, av=.12), hero=None, jade=None, malo=None, adrien=None)
P('Q', '304:reprends', pres('hero', 1.40, -18, lens=35), hero='menton|repos /smug ~assis @a_o >cam')
P('Q', 305, va((.45, .05, 1.52), (.60, .15, 1.50), (2.35, 1.6, 1.28), 30), hero='joues /smile ~assis @a_o >jade', jade='repos /calm ~assis @a_e >hero')
P('Q', 306, pres('jade', 1.40, -20, lens=35), hero=None, jade='index_haut|repos /smug ~assis >cam')
P('Q', '306:quiz', pres('bruno', 1.60, 0, lens=33), jade=None, bruno='gobelet|repos /laugh +micro|- @(-.75,2.62) >cam')
P('Q', 307, pres('hero', 1.35, -14, lens=35), bruno=None, hero='index_haut|repos /smile ~assis >cam')
P('Q', '307:Samedi', pres('hero', 1.25, -8, lens=36), hero='v|repos /grin ~assis >cam')
P('Q', '307:Un', pres('hero', 1.15, -2, lens=37), hero='supplie /laugh ~assis >cam')
P('Q', 308, pres('jade', 1.40, -16, lens=35), hero=None, jade='gobelet|repos /smile_closed +verre|- ~assis >cam')
P('Q', '308:La', pres('jade', 1.25, -22, lens=36), jade='gobelet|coeur /smile +verre|- >cam')
P('Q', 309, fixe('mc', 'mw', 34), jade=None)
P('Q', '309:Malo', va((1.35, -.35, 1.60), (1.50, -.20, 1.58), (2.85, 1.75, 1.36), 31), malo='repos /think ~assis @a_n >jade', jade='gobelet|repos /smile +verre|- ~assis @a_e >malo')
P('Q', 310, pres('malo', 1.30, -8, lens=36), jade=None, malo='chut|repos /shock ~assis >cam')
P('Q', 311, pres('jade', 1.15, -18, lens=38), malo=None, jade='gobelet|repos /smug +verre|- ~assis >cam')


# ================================================================ 32 : le palier, comme au début
def palier(s, f):
    p = L.palier(s, f, avec_armoire=False, rayure=True); return {**p, 'm_m': (.98, 1.42, .60), 'm_j': (.98, 2.08, .60), 'bas': (-1.45, 1.75, -.55), 'haut_g': (-.62, 1.45, 0), 'mont1': (.62, 1.80, .36)}


f.decor('P', palier, cast={'adrien': dict(chaussettes=True), 'hero': dict(tablier=True, cle='13@' + L.BLEU), 'malo': dict(cle='12')})
P('P', 312, va((.75, -1.60, .42), (.60, -1.75, .60), (1.25, -.25, .18), 32, vise2=(1.25, -.25, .55)), adrien='repos|repos /calm +-|poubelle @(1.25,-.25) >cam')
P('P', "312:quelqu'un", va((-1.70, -1.05, 1.75), (-1.35, -.98, 1.72), (1.7, .02, 1.28), 25, fstop=8), adrien='repos|repos /calm +-|poubelle @p13->(1.25,-.25) >cam')
P('P', '312:porte', va((.10, -1.9, 1.75), (.2, -1.8, 1.75), (1.55, .0, 1.55), 30), adrien='repos|bras_haut /shock ~choc +- @(1.25,-.25) >p13', secousse=[.05, .3, 12])
P('P', '312:encore', pres('adrien', 1.45, -10, lens=34), adrien='frotte /nervous ~droit +- >cam')
P('P', 313, va((-1.15, 1.35, 1.52), (-1.0, 1.40, 1.50), (1.0, 1.90, 1.22), 29), adrien=None, malo='gobelet|repos /grin ~assis +sac_crepes|- @m_m >cam', jade='coeur|repos /smile ~assis @m_j >cam')
P('P', 314, va((-.55, -2.05, 1.72), (-.45, -1.95, 1.70), (.55, .55, 1.28), 28), adrien='gobelet|hanche /smug +crepe|- @(-.40,.20) >cam', malo='gobelet|repos /laugh ~assis +sac_crepes|- @m_m >adrien', jade='repos /laugh ~assis +- @m_j >adrien')
P('P', 315, pres('jade', 1.40, -74, lens=35), adrien=None, malo=None, jade='index_haut|repos /smug ~assis @m_j >cam')
P('P', 316, va((.35, -.35, 1.70), (.25, -.20, 1.68), (-.95, 1.7, 1.05), 27), jade=None, hero='repos /tired @bas=>haut_g >cam')
P('P', '316:ficelle', pres('hero', 1.35, 12, v=-.20, lens=33), hero='repos /tired ~fatigue @(-.55,.25) >cam')
P('P', '316:vingt', pres('hero', 1.35, 0, lens=35), hero='repos /pained ~fatigue >cam')
P('P', 317, pres('hero', 1.30, 8, lens=36), hero='bras_haut|repos /shock ~droit >cam')
P('P', 318, va((-.05, -2.35, 1.55), (.0, -2.2, 1.50), (.35, .75, 1.0), 25), hero='coeur|repos /laugh ~accroupi @(-.95,.25) >cam', adrien='coeur|repos /laugh ~accroupi @(-.20,.05) >cam', malo='bras_haut|repos /laugh ~assis +- @m_m >cam', jade='joues /laugh ~assis @m_j >cam')
P('P', '318:voisine', va((.95, -1.55, 1.72), (.85, -1.40, 1.71), (-.95, 1.2, 1.35), 28), malo=None, jade=None, adrien=None, hero='coeur|repos /laugh ~accroupi @(.55,.15) >cam', h09='repos|repos /triste +courses|courses @(-1.45,1.35)->(-.80,1.30) >d')
P('P', '318:bonjour', pres('h09', 1.40, 0, lens=35), hero=None, h09='repos|repos /triste +courses|courses @(-.35,1.05) >cam')
P('P', '318:continue', va((-1.35, -1.15, 1.72), (-1.28, -1.10, 1.71), (.42, 1.4, 1.42), 25), h09='repos|repos /triste +courses|courses @(.05,1.55)->(.62,1.80,.36) >d', adrien='repos /think ~accroupi @(.10,-.15) >d', malo=None, hero='joues /laugh ~accroupi @(-1.08,.40) >cam')
P('P', 319, va((-.75, -.85, 1.72), (-.62, -.72, 1.72), (.45, 1.35, 1.62), 30), hero=None, adrien='salut|gobelet /smile ~droit +-|courses @(-.42,.80) >cam', h09='repos|repos /shock +-|courses @(.80,1.80,.36) >adrien')
P('P', '319:prénom', pres('h09', 1.15, -28, lens=38), adrien=None, h09='repos|repos /smile +-|courses >cam')
f.jouer()
