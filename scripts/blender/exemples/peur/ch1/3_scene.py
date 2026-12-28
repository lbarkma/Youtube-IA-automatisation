# Chapitre 1 (scènes 0 à 4) : la place, la poste, la tournée, le gendarme, les enveloppes. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent)]
import commun as CO
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan; f.groupe('foule', CO.FOULE)

TOI = (.2, -.6, 0); LAMPE = (2.3, .6, 0); DOS = (1.86, .30, 0); AUTO = (3.4, -3.4, 0); KV = 1.32   # nos persos font plus de 2 m : la voiture grandit avec eux


def place(s, f):
    import decor_village as DV, decor_vehicules as VE, objets as O
    p = CO.place(s.sc, 'jour', ((0, '8:00'), (f.t(26), '10:20')), f.fps); DV.lumiere(s.sc, 'jour')
    import effets_toi as FX
    FX.choc(s.sc, f.fps, f.t('5:cognes') + .05, (2.10, .40, 1.75), r=.20, vers=(-.4, -1, .1)); O.bouger(p['lampe'].verre, f, [(0, (0, 0, 0)), ('5:cognes+0.05', (0, 0, 0)), ('5:cognes+0.12', (2.4, 0, 0)), ('5:cognes+0.24', (-1.8, 0, 0)), ('5:cognes+0.36', (1.0, 0, 0)), ('5:cognes+0.5', (0, 0, 0))], quoi='rotation_euler')
    o = O.orange((5.2, .9, .075)); O.montrer(o, f, ('5', '10')); O.bouger(o, f, [('8:plus', (5.0, 1.1, .075)), ('8:disparu+0.9', (.9, -2.3, .075))], 'BEZIER'); O.bouger(o, f, [('8:plus', (0, 0, 0)), ('8:disparu+0.9', (0, -1900, 0))], quoi='rotation_euler')
    b = O.poussette((0, 0, 0), 0); O.montrer(b, f, ('8', '9')); O.bouger(b, f, [('8', (-1.0, 2.9, 0)), ('8:bébé-0.1', (-1.0, 2.9, 0)), ('E8+0.12', (6.5, 4.6, 0))], 'LINEAR'); O.bouger(b, f, [('8', (0, 0, 14))], quoi='rotation_euler')
    v = VE.voiture(AUTO, 180, 'gendarme'); v.o.scale = (KV,) * 3; O.montrer(v.o, f, ('26', '34'))
    import decor_ville_robots as V
    vi = DV.quad('vitre_g', [(AUTO[0] + KV * a, AUTO[1] - KV * b, KV * c) for a, b, c in ((.25, .80, 1.0), (-.98, .80, 1.0), (-.42, .74, 1.5), (.25, .74, 1.52))], VE.verre()); O.montrer(vi, f, ('26', '34')); O.bouger(vi, f, [('26', (0, 0, -.68)), ('33:remonte', (0, 0, -.68)), ('33:vitre+0.2', (0, 0, 0))])

    import decor_fac as FAC
    FAC._lampe('gd', 1, 3.2, (1, .93, .82), (.6, -8.2, 3.4), (62, 0, -32)); gd = __import__('bpy').data.objects['gd'].data   # la voiture est à contre-jour : un appoint doux, seulement pour ses plans
    for t, e in ((0, 0), (f.t('26') - .3, 0), (f.t('26') - .25, 420), (f.t('34') - .3, 420), (f.t('34') - .25, 0)): gd.energy = e; gd.keyframe_insert('energy', frame=max(1, int(t * f.fps)))

    def apres():   # le képi vibre : tout le gendarme tremble, de plus en plus
        import bpy, random
        ob = s.co('gendarme'); g = random.Random(3); x, y, z = f.pieds('gendarme', f.t(28))
        for a, b, k in ((28, 'E28', .004), (29, 'E30', .012), (32, 'E32', .018)):
            for i in range(int(f.t(a) * 24) + 1, int(f.t(b) * 24) + 1, 2): ob.location = (x + g.uniform(-k, k), y, z + g.uniform(-k, k) * .7); ob.keyframe_insert('location', frame=i)
    return {'apres': apres, 'vitre_poste': (7.3, 7.35, .10), 'melons': (6.6, 2.3, 1.05), 'derriere': (6.6, 3.34, 0), 'devant': (6.1, 1.55, 0)}


ARC, PAQ = CO.arc(TOI, 36), CO.paquets(36)
f.decor('A', place, places=dict(toi=TOI, dos=DOS, lampe=(2.3, .6, 1.8), arc=ARC, paquets=PAQ, bus=(-9.0, 1.0, 0), bus1=(-7.0, -.2, 0), siege=(AUTO[0] + .10 * KV, AUTO[1] - .40 * KV, .78), fenetre=(AUTO[0] + .42, AUTO[1] - 1.72, 0), landau=(-1.62, 2.74, 0), fuite=(5.9, 4.4, 0), loin=(7.2, 6.4, 0), beauf=(5.0, 3.0, 0)),
        cast={'hero': dict(sacoche=False)})
PEUR = ['joues /shock', 'mains_bouche /scared', 'repos /scared', 'bras_croises /nervous', 'coeur /shock', 'supplie /scared', 'repos|bouche /shock']

# ---- 0 : la place. Toute la ville a peur de toi
P('A', 0, va((.35, -5.6, 1.35), (.25, -4.2, 1.55), (.2, 1.0, 1.45), 26), hero='coucou /smile @toi >cam', foule=[x + ' @arc >hero' for x in PEUR])
P('A', '0:VILLE', pres('h04', 2.3, 0, dx=.3, lens=30), hero=None)
P('A', '0:sans', pres('hero', 1.75, 12, lens=33, tour=-10), hero='hausse /nervous >d ; [0:pourquoi] hausse /shock >cam')
P('A', 1, va((-5.4, -3.6, 1.9), (-5.8, -3.1, 1.8), (-9.2, 1.2, 1.5), 27), hero='repos /smile @bus->bus1 >cam', foule=['pointe|repos /smile @paquets >voisin', 'mains_hanches /laugh @paquets >voisin', 'repos|index_haut /talk @paquets >voisin', 'bras_croises /content @paquets >voisin'])
P('A', '1:et', va((3.0, -7.4, 4.3), (2.6, -7.0, 3.9), (.6, 2.4, .9), 24, fstop=9), hero='repos /smile @toi >d')
P('A', '1:quarante', duo(['h00', 'h01'], None, 2.2, 0, lens=30), foule=['repos /shock >hero', 'bras_croises /scared >hero', 'mains_bouche /shock >hero', 'repos /scared >hero'])
P('A', "1:s'arrêtent", va((.2, -3.9, 2.3), (.2, -3.3, 2.1), (.2, 2.6, 1.3), 24, fstop=8), foule=[x + ' @arc >hero' for x in PEUR], hero='repos /nervous @toi >dos')
P('A', 2, pres('hero', 1.9, -8, lens=33), hero='coucou /smile >cam')
P('A', '2:marchand', va((5.9, -.6, 1.7), (6.1, .2, 1.65), (6.6, 3.2, 1.62), 30), foule=None, marchand='repos /shock @derriere >hero ; [2:lève] victoire /scared')
P('A', 3, pres('marchand', 1.9, 6, lens=34), marchand='repos|tend /scared >cam ; [3:caisse] tend|repos /cry_open')
P('A', '3:beau', va((4.2, -2.3, 1.6), (4.5, -1.7, 1.6), (5.9, 2.4, 1.35), 30), marchand='pointe /scared', h12='supplie /shock @(4.4,1.1)=>devant >cam')
P('A', 4, pres('hero', 1.6, 10, lens=35), hero='coucou /nervous >d', foule=[x + ' @arc >hero' for x in PEUR], marchand=None)
P('A', '4:juste', epaule('hero', 'h04', -1, lens=28, recul=1.1), hero='repos /nervous >h04', foule=['mains_bouche /scared', 'joues /shock', 'supplie /cry_open'])
P('A', 5, va((-1.6, -3.4, 1.6), (-.8, -3.2, 1.6), (1.1, -.1, 1.35), 30), hero='paume /nervous @toi->dos >g')
P('A', '5:cognes', va((-.1, -2.5, 1.7), (.0, -2.3, 1.7), (2.05, .4, 1.6), 33), hero='victoire /shock ~choc >cam', secousse=[.08, .35, 12])
P('A', '5:comme', pres('hero', 1.7, -14, lens=33, dx=.2), hero='gratte /nervous ~droit >lampe')
P('A', 6, duo(['hero', 'lampe'], None, 1.75, -30, lens=34, v=.05), hero='repos|coeur /sad >lampe')
P('A', 7, va((1.2, -1.5, 1.1), (1.3, -1.2, 1.3), (2.3, .6, 3.0), 30, vise2=(2.3, .6, 3.1)), hero=None)
P('A', '7:Dans', pres('hero', 1.55, 14, lens=35), hero='hausse /smug @dos >cam')
P('A', 8, pres('hero', 2.1, 0, lens=30, dx=-.3), hero='repos /smile >d ; [8:retournes] repos /shock >g', foule=None, marchand=None, h12=None)
P('A', '8:plus', va((1.4, -7.6, 3.6), (1.2, -7.2, 3.3), (.3, 2.2, .9), 24, fstop=9), hero='repos /shock @toi >dos')
P('A', '8:disparu', va((.5, -5.3, .55), (.45, -5.1, .55), (1.0, -1.6, 1.0), 26), hero='gratte /think >d')
P('A', '8:monsieur', va((-.6, -3.0, 1.6), (-.5, -2.8, 1.6), (.4, 3.4, 1.1), 27), hero=None, h12='repos /scared @loin=>landau >landau')
P('A', '8:bébé', va((3.3, -2.4, 1.5), (3.7, -2.0, 1.5), (2.6, 3.6, .95), 28, vise2=(4.6, 4.1, .95)), h12='tend /grin @landau=>fuite >fuite')

# ---- 1 : la poste. Inès a peur aussi
P('A', 9, pres('hero', 1.05, 178, lens=30, dx=.1), hero='joues /think @vitre_poste >cam', h12=None)
P('A', '9:regardes-0.1', pres('hero', .85, 184, lens=40), hero='frotte|repos /suspicious >cam')
P('A', '9:pas', pres('hero', 1.0, 180, lens=38), hero='menton|repos /relief >cam')
P('A', '9:braguette', pres('hero', 1.08, 180, v=-.24, lens=23, av=.04), hero='hanche|hanche /nervous >(7.3,8.3,.2) ; [9:fermée] pouce /grin >cam')


def poste(s, f):
    import decor_village_interieurs as VI, objets as O
    p = VI.poste(s.sc, 'jour'); VI.lumiere(s.sc, 'jour'); b = O.balai((-.70, 1.95, 1.42), (-.42, .62, 1.42)); q = O.sacoche((-.40, .60, .74)); [O.montrer(o, f, ('18', '19')) for o in (b, q)]
    for o in (b, q): x, y, z = o.location; O.bouger(o, f, [('18', (x, y + 1.5, z)), ('18:sacoche', (x, y + 1.5, z)), ('18:tend+0.3', (x, y, z)), ('18:bout', (x, y, z + .03)), ('E18', (x, y, z - .02))])
    return p


f.decor('B', poste, places={'recul': (-1.0, 2.78, 0)}, cast={'hero': dict(sacoche=False), 'hero_c': dict(sacoche=False, casquette=True)})
P('B', 10, va((2.4, -2.3, 1.9), (1.9, -1.9, 1.8), (-.6, 1.2, 1.35), 24, fstop=8), hero='repos /smile @(.1,-1.5)->devant >ines', ines='gobelet|gobelet /neutral @guichet +lettre >(-.7,1.6,.9)')
P('B', '10:tu', pres('hero', 1.75, 160, lens=34), hero='mains_hanches /grin @devant >ines')
P('B', '10:Ta', pres('ines', 1.6, 8, lens=34), hero=None, ines='gobelet|gobelet /neutral >(-.7,1.6,.9) ; [10:lève] gobelet|gobelet /smile >hero')
P('B', '10:devient', pres('ines', 1.15, -4, lens=38), ines='bouche|gobelet /shock >hero')
P('B', 11, pres('ines', 1.8, 10, lens=32), ines='supplie /scared +- @guichet->recul >hero')
P('B', 12, pres('hero', 1.5, 172, lens=35), hero='hausse /think >ines')
P('B', 13, epaule('hero', 'ines', 1, lens=30), ines='repos|pointe /nervous >calendrier', hero='repos /think >ines')
P('B', 14, objet('calendrier', 1.05, 8, 0, lens=40))
P('B', '14:octobre+0.15', pres('hero', 1.45, 150, lens=36), hero='repos /neutral >cam')
P('B', 15, pres('hero', 2.0, 168, lens=32), hero='repos|gobelet /smile +lettre >ines', ines='bras_croises /scared @recul >hero')
P('B', '15:on', pres('hero', 1.6, 190, lens=35), hero='index_haut|gobelet /smile >ines')
P('B', 16, pres('ines', 1.35, 2, lens=37), ines='coeur /nervous >hero ; [16:distribuer] mains_bouche /shock')
P('B', 17, pres('hero_c', 1.6, 176, lens=34), hero=None, hero_c='visiere /grin @devant >ines')
P('B', 18, duo('ines', 'hero_c', 2.6, 82, lens=30, v=-.25), ines='tend|porte /scared @guichet >hero_c', hero_c='repos /smile @devant >ines')
P('B', '18:mais', pres('hero_c', 1.5, 168, lens=35, v=-.2), hero_c='tend|repos /smile >ines ; [18:bout] hausse /nervous')


# ---- 2 : la tournée
def rue(s, f):
    import decor_village as DV, decor_village_rue as VR, decor_vehicules as VE, objets as O
    p = VR.rue(s.sc, portes=(78, 0)); DV.lumiere(s.sc, 'jour'); v = VE.velo((0, 0, 0), 90); v.o.scale = (1.22,) * 3; 
    O.bouger(v.o, f, [('19', (.4, -17.5, 0)), ('20', (.4, -10.5, 0)), ('20+0.05', (-1.5, -10.0, 0)), ('25-0.05', (-1.5, -10.0, 0)), ('25', (.6, -9.6, 0)), ('25:quelqu', (.6, -8.0, 0))], 'LINEAR')
    b = O.ballon((8.0, 5.6, .25)); O.montrer(b, f, ('22', '23')); O.bouger(b, f, [('22', (6.4, 4.2, .25)), ('22:Tu-0.1', (8.35, 5.35, .25)), ('22:tires', (8.35, 5.35, .25)), ('E22', (13.75, 5.6, .25))], 'LINEAR'); O.bouger(b, f, [('22', (0, 0, 0)), ('22:Tu-0.1', (0, 800, 0)), ('22:tires', (0, 800, 0)), ('E22', (0, 2700, 0))], 'LINEAR', 'rotation_euler')
    import json
    js = f'{s.tmp}/chien.json'; json.dump({'fps': 24, 'duree': f.D, 'marge': 250, 'animaux': [
        {'nom': 'brutus', 'pose': [[0, 'mort']], 'queue': [[0, 0]], 'oeil': [[f.t('23:mort') - .3, 1]], 'regard': [[0, 1], [f.t('23:mort') + .25, -1]], 'couleurs': {'poil': '#7a7f98', 'tache': '#4a4f68', 'clair': '#e8ecf8'}},
        {'nom': 'chat', 'espece': 'chat', 'expr': [[0, 'juge']], 'queue': [[0, .5]], 'regard': [[0, 0], [f.t(21) + .8, 1], [f.t(21) + 1.9, -1]], 'couleurs': {'poil': '#f2a04a', 'tache': '#c86a1e'}}]}, open(js, 'w'))
    s.animaux(js, {'brutus': (-6.4, -1.2, .10), 'chat': (-2.35, -8.03, 1.98)}); s.co('brutus').scale = (1.9,) * 3; s.co('chat').scale = (.52,) * 3; T = lambda a, b: (f.t(a) - f.av, f.t(b) - f.av); s.visible('brutus', [T('23', '24')]); s.visible('chat', [T('20:chat', '22')]); [setattr(c, 'hide_render', True) for c in s.co('chat').children]; [c.animation_data_clear() for c in s.co('chat').children]
    return {**p, 'selle': (.4, -17.7, .55)}


f.decor('C', rue, places={'porte_h': (-4.35, -8.0, .10), 'toi_p': (-2.35, -8.0, .10), 'sel0': (.4, -17.65, 1.12), 'sel1': (.4, -10.65, 1.12), 'sel2': (.6, -9.75, 1.12), 'sel3': (.6, -8.15, 1.12), 'tir': (7.75, 5.15, .10), 'gard': (12.8, 5.6, .10), 'gard2': (12.7, 3.5, .10), 'chien_toi': (-5.3, -2.35, .10), 'mord': (-3.5, -1.3, 0)}, cast={'hero_c': dict(casquette=True)})
SEL = lambda t: f'(.4,{-17.65 + 7 * (f.t(t) - f.t(19)) / (f.t(20) - f.t(19)):.3f},1.12)'   # assis sur le vélo : la même place que la selle, à chaque coupe
P('C', 19, va((1.7, -9.0, 2.3), (1.6, -8.4, 2.2), (.3, -16.0, 1.2), 30), hero_c=f"gobelet|gobelet /grin ~assis @{SEL(19)}->{SEL('19:toute')} >cam")
P('C', '19:toute', va((2.0, -21.2, 3.9), (1.8, -20.4, 3.6), (.2, -4.0, 1.0), 24, fstop=9), hero_c=f"gobelet|gobelet /grin @{SEL('19:toute')}->{SEL('19:décidé')} >dos")
P('C', '19:décidé', va((2.6, -9.6, 1.9), (2.4, -7.6, 1.9), (.4, -13.0, 1.55), 30, vise2=(.4, -11.0, 1.55)), hero_c=f"gobelet|salut /grin @{SEL('19:décidé')}->{SEL(20)} >cam")
P('C', 20, duo('hero_c', 'h22', 2.2, 8, lens=31, v=.06), hero_c='repos|index_haut /smile ~droit @toi_p >h22', h22='tend|repos /scared @(-3.75,-8.05,.10) >hero_c')
P('C', '20:montre', pres('hero_c', 1.75, 25, lens=33), hero_c='repos|gobelet /shock +montre >h22')
P('C', '20:grille', pres('hero_c', 1.75, 25, lens=33), hero_c='gobelet|gobelet /nervous +montre|grille_pain >h22')
P('C', '20:chat', pres('hero_c', 2.2, 15, lens=32, v=.12), hero_c='gobelet|gobelet /shock >cam')
P('C', 21, pres('hero_c', 2.3, 34, lens=31, v=.12), hero_c='hausse /nervous >h22', h22='supplie /scared')
P('C', "21:c'est", pres('hero_c', 1.9, 10, lens=33, v=.10), hero_c='gobelet|gobelet /sad >h22')
P('C', 22, va((4.0, -1.0, 2.4), (4.6, -.6, 2.3), (9.6, 5.4, .8), 26, fstop=8), hero_c='repos /smile @tir +- >but', h03='repos /scared @gard >hero_c', h22=None, h14='mains_bouche /shock @(10.5,9.8,.1) >hero_c', h25='joues /scared @(9.4,10.2,.1) >hero_c')
P('C', '22:Tu', va((6.3, 1.5, 1.35), (6.5, 1.7, 1.3), (8.1, 5.2, 1.12), 27), hero_c='hausse /grin ~hanche >but')
P('C', '22:avance', va((9.2, 3.6, .5), (9.7, 3.6, .5), (11.2, 5.5, .55), 30, vise2=(12.0, 5.6, .55)), h03='repos /think')
P('C', '22:gardien', va((9.6, 4.9, 1.5), (9.9, 5.0, 1.45), (13.0, 5.0, .85), 30), h03='tend|repos /nervous @gard->gard2 >but')
P('C', '22:laisser', va((10.4, 6.9, 1.6), (10.7, 6.7, 1.5), (13.3, 5.0, .7), 28), h03='victoire /grin @gard2 >cam')
P('C', 23, va((-2.9, -4.3, 1.8), (-3.2, -4.0, 1.75), (-6.0, -1.3, .95), 26), hero_c='frotte /nervous @chien_toi >(-6.3,-1.2,.5)', h03=None, h14=None, h25=None)
P('C', '23:couche', va((-5.2, -4.4, .85), (-5.4, -4.1, .80), (-6.2, -1.2, .50), 32), hero_c=None)
P('C', '23:fait-0.1', objet((-5.45, -1.2, .42), 2.1, 0, 6, lens=40, av=.2))


def entrees(s, f):
    import decor_village_rue as VR, decor_village_interieurs as VI
    p = VR.entrees(s.sc); VI.lumiere(s.sc, 'jour'); return {f'e{i}': (x + .55, .55, 0) for i, x in enumerate(p['x'])} | {f'c{i}': (x, 1.2, 1.72) for i, x in enumerate(p['x'])}


f.decor('D', entrees, cast={'hero_c': dict(casquette=True)})
P('D', 24, (lambda f: (lambda a, b: ((a[0] - .3, -3.6, 1.7), (b[0], -3.4, 1.7), (a[0], 1.2, 1.55), (b[0], 1.2, 1.55), dict(lens=28, fstop=8)))(f.pt('c0'), f.pt('c1'))), hero_c='repos|gobelet /smile +lettre @e1 >c1')
P('D', '24:entrée', pres('hero_c', 1.6, -28, lens=33), hero_c='menton|repos /think +- >c1')
P('D', '24:cadre', lambda f: (lambda c: ((c[0] - .5, -1.2, 1.75), (c[0] - .3, -.7, 1.74), c, c, dict(lens=34, fstop=5.6)))(f.pt('c2')), hero_c=None)
P('D', '24:retourné', lambda f: (lambda a, c: ((a[0], -4.6, 1.9), (a[0], -4.9, 1.9), (a[0], 1.2, 1.45), (a[0], 1.2, 1.45), dict(lens=24, fstop=9)))(f.pt('c1'), 0), hero_c='gratte /think @e1 >c1')
P('C', 25, va((2.7, -11.4, 1.7), (2.6, -10.9, 1.7), (.6, -8.7, 1.35), 30), hero_c='gobelet|gobelet /smile ~assis @sel2->sel3 >(.6,4,1.4)')


def volet(s, f):
    import objets as O, decor_village as DV
    O.volet(f, [('25', 0), ('25:Il', 0), ('25:revenu', .9), ('25:Ça', -.9)]); DV.lumiere(s.sc, 'jour'); return {}


f.decor('E', volet)
P('E', '25:quelqu', va((.10, -2.0, 1.0), (.05, -1.35, .96), (0, .2, .90), 35))
P('C', '25:Ça', pres('hero_c', 1.9, 14, lens=33), hero_c='gobelet|gobelet /scared @sel3 >g')

# ---- 3 : le gendarme n'a peur de rien
P('A', 26, va((-1.2, -8.3, 2.1), (-.9, -7.9, 2.0), (3.0, -3.8, 1.2), 28), hero=None, hero_c='repos /think @(1.0,-6.4)->fenetre >siege', gendarme='gobelet|gobelet /neutral ~assis @siege >(-2,-4,1.4)')
P('A', '26:Alors', va((2.0, -6.5, 1.65), (2.1, -6.3, 1.65), (3.78, -4.35, 1.42), 30), hero_c='repos|poing /smile ~penche @fenetre >gendarme', gendarme='gobelet|gobelet /neutral >(-2,-4,1.4)')
P('A', '26:payé', pres('gendarme', 1.25, -26, lens=33), gendarme='gobelet|gobelet /neutral >hero_c ; [26:peur] gobelet|gobelet /shock >hero_c')
P('A', 27, pres('hero_c', 1.35, -96, lens=33), hero_c='repos|salut /smile >gendarme ; [27:pourquoi] hausse|paume /nervous')
P('A', 28, pres('gendarme', 1.45, -14, lens=33), gendarme='repos|visiere /scared >hero_c')
P('A', '28:Donnez', pres('gendarme', 1.1, -30, lens=35), gendarme='index_haut|gobelet /angry >hero_c')
P('A', 29, pres('hero_c', 1.3, -84, lens=35), hero_c='repos|pointe /think >gendarme')
P('A', '29:tremblez', pres('gendarme', .95, -18, lens=40, v=.06), gendarme='gobelet|gobelet /nervous >(-2,-4,1.4)')
P('A', 30, pres('gendarme', 1.2, -32, lens=33), gendarme='gobelet|gobelet /nervous >hero_c')
P('A', 31, va((1.75, -6.0, 1.6), (1.9, -5.9, 1.6), (3.78, -4.35, 1.42), 30), hero_c='menton|repos /think >(3.0,-3.6,1.0)', gendarme='gobelet|gobelet /shock >(3.0,-3.4,1.0)')
P('A', 32, pres('gendarme', 1.2, -24, lens=34), gendarme='supplie /scared >hero_c')
P('A', '32:En', pres('gendarme', .95, -30, lens=38), gendarme='mains_bouche /cry_open >hero_c')
P('A', 33, va((1.7, -6.9, 1.7), (1.85, -6.75, 1.7), (3.75, -4.3, 1.35), 30), hero_c='hausse /nervous ~droit >gendarme', gendarme='gobelet|gobelet /nervous >(-2,-4,1.4)')
P('A', '33:verrouille', pres('gendarme', 1.15, -22, lens=35), gendarme='gobelet|gobelet /stern >(-2,-4,1.4)')
P('A', '33:La', va((-.9, -7.3, 1.6), (-.6, -7.1, 1.6), (3.3, -4.0, 1.15), 28), hero_c='repos /neutral @fenetre >cam', gendarme='gobelet|gobelet /smile_closed')


# ---- 4 : le soir, trente enveloppes
def poste_soir(s, f):
    import decor_village_interieurs as VI, objets as O
    p = VI.poste(s.sc, 'soir'); VI.lumiere(s.sc, 'soir'); x, y, z = p['comptoir']
    O.sacoche((x + .62, y - .02, z), 8, pleine=9); O.montrer(O.tas_enveloppes(7, (x + .10, y - .05, z), graine=2), f, ('35', '39')); t = O.tas_enveloppes(16, (x - .30, y + .02, z), .20, 5); O.montrer(t, f, ('39', '42'))
    O.montrer(O.tas_billets(14, (x + .22, y - .05, z + .004), .20, .13), f, ('39:Il', '41:Demain')); e = O.billet('b1', (x + .1, 1.0, 1.0)); O.montrer(e, f, ('39:billet-0.1', '39:Il')); O.bouger(e, f, [('39:billet', (-.40, .95, 1.10)), ('39:cinquante', (-.62, .90, .62)), ('39:euros', (-.36, .92, .28)), ('39:terre', (-.50, .90, .012))]); O.bouger(e, f, [('39:billet', (60, 0, 10)), ('39:cinquante', (-40, 20, 60)), ('39:euros', (35, -20, 120)), ('39:terre', (0, 0, 150))], quoi='rotation_euler')
    O.montrer(O.enveloppe_abonne((x + .02, y - .06, z + .12), .36, -4), f, ('40', '41'))
    b = O.balai((-.70, 2.02, 1.42), (-.60, .98, 1.40)); O.montrer(b, f, ('36', '39:Il'), ('39:chacune', '40'), ('40:Fais', '43')); O.bouger(b, f, [('42', tuple(b.location)), ('42:baisse', tuple(b.location)), ('E42', (-.70, 2.02, 1.18))]); r = tuple(__import__('math').degrees(a) for a in b.rotation_euler); O.bouger(b, f, [('42', r), ('42:baisse', r), ('E42', (r[0], r[1] + 16, r[2]))], quoi='rotation_euler')
    return p


f.decor('F', poste_soir, places={'toi': (-.55, .72, 0), 'plan': (-.55, 1.62, 1.07)}, cast={'hero': dict(sacoche=False)})
P('F', 34, va((2.0, -1.9, 1.95), (1.6, -1.5, 1.85), (-.6, 1.6, 1.25), 25, fstop=8), hero='repos /tired @toi >ines', ines='bras_croises /nervous @guichet >hero')
P('F', "34:qu'elle", objet((-.13, 1.60, 1.28), 1.15, 12, 24, lens=38, tour=-10))
P('F', 35, pres('hero', 1.7, 164, lens=33, v=-.12), hero='repos|gobelet /think +pour_lui >ines', ines=None)
P('F', '35:sans', objet('plan', .85, 180, 52, lens=40, tour=8), hero='repos /think')
P('F', '35:Dessus', objet((-.65, 1.57, 1.10), .62, 0, 58, lens=42, av=.12), hero=None)
P('F', 36, pres('hero', 1.5, 168, lens=35), hero='repos|tend /think +pour_lui @toi >ines')
P('F', 37, pres('ines', 1.45, 4, lens=36), ines='repos|gobelet /nervous +- >(-.6,1.0,1.2) ; [37:regarde#1] repos|gobelet /shock >hero ; [37:encore] repos|gobelet /nervous >(-.6,1.0,1.2)', hero=None)
P('F', 38, duo('ines', 'hero', 2.5, 84, lens=30, v=-.10), ines='tend|porte /think >hero', hero='repos|gobelet /neutral >ines')
P('F', 39, pres('hero', 1.55, 200, lens=34, v=-.12), hero='gobelet|gobelet /think +|pour_lui >(-.5,1.2,1.1) ; [39:billet] gobelet|gobelet /shock >g', ines=None)
P('F', '39:Il', objet((-.53, 1.57, 1.07), 1.0, 0, 50, lens=38, tour=10), hero=None)
P('F', '39:chacune', duo('hero', 'ines', 2.4, 78, lens=30), hero='joues /shock +- @toi >(-.6,1.6,1.0)', ines='mains_bouche /scared >(-.6,1.6,1.0)')
P('F', 40, objet((-.73, 1.56, 1.17), .66, 0, 62, lens=40, av=.14), hero=None)
P('F', '40:Fais', pres('hero', 1.35, 178, lens=36), hero='pouce /nervous @toi >cam')
P('F', 41, pres('hero', 1.7, 190, lens=34), hero='hausse /think >ines ; [41:Demain] gobelet|gobelet /smile +|liasse50', ines=None)
P('F', 42, pres('ines', 1.35, 0, lens=37), ines='tend|porte /think >hero')
P('F', '42:première', duo('ines', 'hero', 2.6, 84, lens=30, v=-.10), ines='tend|porte /smile_closed >hero', hero='pouce /smile >ines')
f.jouer()
