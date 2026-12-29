# Chapitre 3 (scènes 9 à 13) : le maire et ses vingt mille euros, la rue, madame Rose, le souvenir, la photo. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent)]
import commun as CO
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan; f.groupe('foule', CO.FOULE[:18]); PHOTO = str(ICI.parent / 'images/photo_didier.png')
CIVIL = {'hero': dict(sacoche=False)}


# ---- 9 : le bureau du maire
def mairie(s, f):
    import decor_village_interieurs as VI, objets as O
    p = VI.mairie(s.sc); VI.lumiere(s.sc, 'soir'); z = .818; k = O.kraft((-.15, 1.0, z), 6); O.montrer(k, f, ('83:pose', '87:Restez')); O.bouger(k, f, [('83:pose', (-.10, 1.12, z + .28)), ('83:grosse', (-.10, 1.02, z)), ('84:Vous-0.1', (-.10, 1.02, z)), ('84:Vous+0.35', (-.15, .74, z)), ('87:Rien', (-.15, .74, z)), ('87:savez', (-.12, .92, z))])
    t = p['tiroir']; x, y, h = t.location; O.bouger(t, f, [('87:Restez-0.1', (x, y + .30, h)), ('E87-0.45', (x, y + .30, h)), ('E87', (x, y, h))]); k2 = O.kraft((.875, 1.42, .60), 90); O.montrer(k2, f, ('87:Restez-0.1', '88')); O.bouger(k2, f, [('87:Restez-0.1', (.875, 1.40, .84)), ('87:Restez+0.25', (.875, 1.40, .60)), ('E87-0.45', (.875, 1.40, .60)), ('E87', (.875, 1.12, .60))]); return {k_: v for k_, v in p.items() if k_ != 'tiroir'}


def perron(s, f):
    import decor_village as DV
    p = CO.place(s.sc, 'nuit', ((0, '20:20'),), f.fps); DV.lumiere(s.sc, 'nuit'); return p


def volets(s, f):
    import decor_village as DV, objets as O
    O.volet(f, [('88', -1), ('88:sortir', 1)]); DV.lumiere(s.sc, 'nuit'); import decor_fac as FAC; FAC._lampe('vol', 70, 1.6, (.75, .8, 1), (1.6, -2.6, 2.6), (50, 0, 30)); return {'volet': (0, 0, .85)}


f.decor('A', mairie, places={'cle': (.30, -2.35, 0), 'coin': (.62, 1.75, 0), 'vitre': (-.15, 2.35, 0), 'ti': (.875, 1.45, .62)}, cast=CIVIL)
f.decor('B', perron, places={'haut': (-.7, 7.3, .40), 'bas': (-.7, 4.6, 0)}, cast=CIVIL)
f.decor('C', volets)
P('A', 83, va((1.5, 1.9, 1.75), (1.2, 1.5, 1.7), (.0, -2.5, 1.35), 26), hero='repos /neutral @(-.35,-2.0)->toi >cam', vasseur='tend /neutral @cle >dos')
P('A', '83:Le', va((-1.0, -.7, 1.65), (-.85, -.9, 1.65), (.25, -2.45, 1.58), 29), vasseur='tend|repos /sly @cle >dos', hero=None)
P('A', '83:pose', va((1.35, -2.2, 1.65), (1.0, -1.9, 1.6), (-.05, 1.2, 1.2), 26), vasseur='tend|repos /sly @maire >hero', hero='repos /neutral @toi >vasseur')
P('A', 84, pres('vasseur', 1.6, 10, lens=33, v=-.10), vasseur='paume|repos /smile >hero')
P('A', '84:Vous', va((-1.15, -.75, 1.6), (-1.05, -.55, 1.55), (-.05, 1.35, 1.30), 28), vasseur='tend|repos /stern >hero', hero=None)
P('A', 85, pres('hero', 1.5, 172, lens=34), hero='hausse /shock @toi >vasseur')
P('A', "85:Qu'est-ce", pres('hero', 1.2, 184, lens=36), hero='supplie /sad >vasseur')
P('A', 86, epaule('hero', 'vasseur', 1, lens=29, recul=1.45, ecart=1.45), vasseur='menton|repos /suspicious >hero', hero='repos /sad')
P('A', '86:Il', pres('vasseur', 1.45, 6, lens=35), vasseur='repos /think >hero ; [86:comprendre] repos /relief >hero', hero=None)
P('A', '86:rien', pres('vasseur', 1.15, -4, lens=38, av=.2), vasseur='repos /sly >cam')
P('A', 87, pres('vasseur', 1.5, 8, lens=34, v=-.08), vasseur='repos|paume /smile >hero ; [87:savez] index_haut|repos /sly')
P('A', '87:Restez-0.1', objet('ti', 1.05, 150, 40, lens=36), vasseur=None)
P('B', 88, va((-.2, .4, 1.6), (-.4, 1.2, 1.55), (-.7, 6.6, 1.55), 28), hero='repos /sad @haut->bas >cam')
P('C', '88:toute', objet('volet', 1.9, 6, 2, lens=34))
P('A', 89, va((.95, -1.0, 1.75), (.75, -.5, 1.7), (-.1, 2.9, 1.55), 30), vasseur='dos|dos /neutral @vitre >dos', hero=None)
P('A', '89:il', pres('vasseur', 1.4, -8, lens=35), vasseur='menton|repos /sly >cam')
P('A', 90, pres('vasseur', 1.6, 12, lens=34, v=-.12), vasseur='gobelet|pointe /sly +calculatrice| @maire >(-.35,1.1,1.1)')
P('A', '90:Alors', pres('vasseur', 1.15, 0, lens=38, av=.16), vasseur='gobelet|index_haut /grin +calculatrice| >cam')


# ---- 10 : toute la rue a peur, et ça sert
def rue(s, f, meubles=False):
    import decor_village as DV, decor_village_rue as VR, decor_vehicules as VE, objets as O
    p = VR.rue(s.sc, meubles, (0, 0)); DV.lumiere(s.sc, 'jour')
    if not meubles:
        v = VE.voiture((3.45, -6.6, .10), 90, 'ville'); v.o.scale = (1.42, 1.30, 1.50); O.montrer(v.o, f, ('92', '93')); O.bouger(v.o, f, [('92', (3.45, -6.6, .10)), ('92:pousse', (3.45, -6.6, .10)), ('E92+0.3', (3.45, -2.6, .10))], 'LINEAR'); b = O.poussette((3.5, -10.9, .10), 90); b.scale = (1.15,) * 3; O.montrer(b, f, ('92', '93')); O.bouger(b, f, [('92', (3.5, -10.9, .10)), ('E92-0.8', (3.5, -10.9, .10)), ('E92+0.3', (3.5, -9.6, .10))])
        w = VE.velo((1.9, .3, 0), 90); w.o.scale = (1.22,) * 3; O.montrer(w.o, f, ('93', '99')); O.bouger(w.o, f, [('93', (1.9, .3, 0)), ('97-0.12', (1.9, .3, 0)), ('97-0.06', (.2, 1.0, 0)), ('98-0.06', (.2, 6.6, 0)), ('98', (40, 0, 0))], 'LINEAR'); O.montrer(O.fleches((0, -.6, 0)), f, ('98', '99'))
    return p


def rue_meubles(s, f): return rue(s, f, True)


RUE = {'toi': (.3, -10.2, 0), 'mere': (3.5, -11.7, .10), 'pousse': (3.45, -10.15, .10), 'pousse1': (3.45, -6.1, .10), 'm1': (3.55, 2.1, .10), 'm2': (3.75, .95, .10), 'petit': (3.45, 3.35, .10), 'toi_m': (1.35, 1.7, 0), 'sel0': (.2, .85, 1.12), 'sel1': (.2, 6.45, 1.12), 'face': (0, -5.0, 0)}
f.decor('D', rue, places=RUE, cast={'hero_c': dict(casquette=True)})
f.decor('E', rue_meubles, places={'fui0': (-3.55, 4.4, .10), 'fui1': (-3.6, 12.5, .10)})
P('D', 91, va((.9, -9.6, 1.5), (.8, -8.6, 1.5), (.0, -15.0, 1.3), 28), hero='repos /neutral @(0,-17.2)->(0,-13.6) >cam', h00='victoire /scared @(-2.2,-15.2)=>(-3.9,-9.0,.1) >cam', h01='joues /shock @(2.4,-14.4)=>(3.7,-8.8,.1) >cam', h02='repos /scared @(1.7,-16.2)=>(3.9,-19.0,.1) >cam', h05='mains_bouche /shock @(-3.6,-13.0,.1) >hero')
P('D', '91:tu', pres('hero', 1.6, 6, lens=33), hero='hausse /sad @(0,-13.4) >g')
P('D', '91:Alors', pres('hero', 1.4, -10, lens=35), hero='mains_hanches /smug >cam')
P('D', 92, va((-1.6, -13.8, 1.75), (-1.3, -13.0, 1.7), (3.2, -9.0, 1.05), 26), h05='mains_hanches /angry @mere >(3.4,-8,1)', h06='bras_croises /smug @(1.55,-7.7) >cam', hero='repos /neutral @(.4,-17.0)->toi >(3.4,-7,1.2)', h00=None, h01=None, h02=None)
P('D', '92:Tu', pres('hero', 1.35, 10, lens=35), hero='bras_croises /neutral @toi >(3.4,-8,1.2)')
P('D', '92:pousse', va((-1.6, -13.8, 1.55), (-1.45, -13.2, 1.55), (3.1, -9.2, 1.2), 26, vise2=(3.1, -8.7, 1.2)), h06='tend|tend /pained ~penche @pousse->pousse1 >(3.4,8,1.2)', hero=None, h05='coucou /grin @mere >hero')
P('D', 93, va((1.6, -1.3, 1.65), (1.75, -.95, 1.6), (3.62, 2.2, 1.15), 25), morel='gobelet|repos /laugh +gouter| @m1 >h03', morel_b='mains_hanches /laugh @m2 >h03', h03='supplie /cry @petit >morel', hero=None, h05=None, h06=None)
P('D', '93:Tu', va((1.6, 5.4, 1.5), (1.5, 5.0, 1.5), (1.5, 1.0, 1.35), 30), hero='repos /neutral @(1.35,-.6)->toi_m >morel')
P('D', 94, duo('morel', 'morel_b', 2.0, -82, lens=30, v=-.10), morel='gobelet|gobelet /scared +-|gouter @m1 >hero', morel_b='victoire /scared @m2 >hero ; [94:chaud] supplie /shock')
P('D', 95, pres('hero', 1.5, 100, lens=34), hero='hausse /neutral @toi_m >morel')
P('D', 96, va((.0, 4.1, 1.45), (.3, 3.9, 1.4), (3.55, 2.65, 1.12), 28), morel='tend|repos /nervous +- @m1 >h03', morel_b='tend|repos /nervous +gouter| @(3.55,1.35,.10) >h03', h03='gobelet|gobelet /shock +gouter|gouter @petit >morel', hero=None)
P('D', '96:plus', va((.5, 4.9, 1.15), (.8, 4.7, 1.1), (3.5, 2.8, .95), 30), morel='tend|tend /nervous ~accroupi @(3.45,2.55,.10) >(3.4,3.2,.2)', h03='gobelet|gobelet /grin >cam')
P('D', 97, va((.9, 11.2, 1.5), (.8, 10.6, 1.5), (.2, 4.6, 1.5), 30), hero_c='gobelet|gobelet /smug ~assis @sel0->sel1 >cam', morel=None, morel_b=None, h03=None)
P('D', 98, va((1.5, -9.6, 2.0), (1.1, -8.8, 1.9), (0, -.6, 1.55), 27, fstop=8), hero='menton|repos /think @face >dos', hero_c=None)
P('D', '98:profiterais', pres('hero', 1.55, 4, lens=33, dx=-.12), hero='index_haut|repos /smug >cam ; [98:Dis] pointe|repos /grin')
P('E', 99, va((-1.6, -13.5, 1.8), (-.9, -6.5, 1.8), (3.7, -6.8, .9), 26, vise2=(3.7, .4, .9), fstop=8), h04='gobelet|gobelet /tired +lampe| @(3.55,-5.9,.10) >cam', h07='repos /sad @(3.4,-1.7,.10) >cam', h09='bras_croises /nervous @(3.5,2.2,.10) >cam')
P('E', '99:Et', va((.4, 1.6, 1.6), (.2, 2.4, 1.6), (-3.5, 7.4, 1.0), 28), h11='victoire /scared @(-3.35,5.3,.10) >cam', h13='bras_haut /scared @(-3.4,8.6,.10) >cam', h02='supplie /cry_open @(-3.2,10.0,.10) >cam')
P('E', 100, pres('marchand', 1.7, 62, lens=33), marchand='gobelet|gobelet /scared +lampe|lampe @fui0 >cam', h11=None)
P('E', 101, va((.5, .8, 1.6), (.3, 1.4, 1.6), (-3.1, 8.6, 1.25), 29), hero='bouche|hausse /shock @(.1,4.5) >(-3.6,12,1)', marchand='gobelet|gobelet /scared +lampe|lampe @fui0=>fui1 >dos', h13=None, h02=None)


# ---- 11 à 13 : madame Rose
def rue_rose(s, f):
    import decor_village as DV, decor_village_rue as VR, decor_vehicules as VE, objets as O
    p = VR.rue(s.sc, False, (0, 74)); DV.lumiere(s.sc, 'jour'); w = VE.velo((1.9, 21.3, 0), 180); w.o.scale = (1.22,) * 3; O.montrer(w.o, f, ('102', '104')); w2 = VE.velo((0, 17.2, 0), -90); w2.o.scale = (1.22,) * 3; O.montrer(w2.o, f, ('134', 'E134')); return p


def cuisine(s, f):
    import decor_village_interieurs as VI, objets as O, effets_toi as FX
    p = VI.cuisine(s.sc, False, PHOTO); VI.lumiere(s.sc, 'jour'); z = .757; T = (.44, .32, z)
    O.tasse3d(T); O.tasse3d((-.42, .30, z)); g, fl = O.the_verse((.20, .40, z)); O.montrer(g, f, ('104:serve', '105')); O.montrer(fl, f, ('104:serve+0.1', 'E134')); O.bouger(fl, f, [('104:serve+0.1', (.15,) * 3), ('104:côté', (.9,) * 3), ('104:tasse', (1.5,) * 3)], quoi='scale')
    O.montrer(O.dessin('env_r', (.08, .74, z + .004), .28, (0, 0, -14)), f, ('104', 'E134')); sa = O.sacoche((1.02, -.55, 0), 20, 9); O.montrer(sa, f, ('104', '134'))
    b = O.tas_billets(16, (-.30, .20, z + .002), .16, .09); O.montrer(b, f, ('117:Didier', '134')); su = O.dessin('sucr', (.10, .16, z + .115), .22, (90, 0, 0), 'sucrier'); O.montrer(su, f, ('127', '133')); O.bouger(su, f, [('127', (-.20, .12, z + .115)), ('E127', (.30, .12, z + .115)), ('128:cognes-0.1', (.30, .12, z + .115)), ('128:cognes', (.30, .12, z + .17)), ('128:cognes+0.12', (.30, .12, z + .115))])
    FX.vapeur(f.fps, (T[0], T[1], z + .10), [(f.t(104) - f.av, f.t(135) - f.av)]); return p


def souvenir_feu(s, f):
    import decor_village as DV, decor_village_rue as VR
    p = VR.feu(s.sc, f.fps, f.D); DV.lumiere(s.sc, 'nuit'); return p


def souvenir_place(s, f):
    import decor_village as DV
    p = CO.place(s.sc, 'jour', ((0, '18:00'),), f.fps); DV.lumiere(s.sc, 'jour'); return p


def entrees(s, f):
    import decor_village as DV, decor_village_interieurs as VI, decor_village_rue as VR
    p = VR.entrees(s.sc, 3); VI.lumiere(s.sc, 'jour'); return p


def parking(s, f):
    import decor_village as DV, decor_village_rue as VR
    p = VR.parking(s.sc, 'jour', 72); DV.lumiere(s.sc, 'jour'); return p


def classe(s, f):
    import decor_village_interieurs as VI, objets as O
    p = O.classe(f); VI.lumiere(s.sc, 'jour'); return p


T_, R_ = (.98, .62, .50), (-.98, .62, .50)
f.decor('F', rue_rose, places={'monte0': (-.4, 13.8, 0), 'monte1': (-1.0, 18.2, 0), 'devant': (-1.35, 22.55, 0), 'rose_s': (-1.95, 23.75, .24), 'selle': (0, 17.35, 1.12)}, cast={'hero_c': dict(casquette=True)})
f.decor('G', cuisine, places={'t': T_, 'r': R_, 'debout_r': (.16, 1.52, 0), 'tasse': (.32, .36, .80), 'env': (.08, .74, .765), 'thermo': (1.21, 2.6, 1.70), 'photo_v': (-2.95, .35, 1.72), 'mur_faux': (-1.6, 2.9, 1.7), 'devant_photo': (-1.75, .75, 0), 'radi': (.10, 2.10, 0), 'pres_r': (.42, 1.30, 0)}, cast=CIVIL)
f.decor('H', souvenir_feu)
f.decor('I', souvenir_place, places={'perron': (-.7, 6.35, .12), 'auditeurs': [(-3.6 + 1.05 * (i % 6) + .5 * (i // 6), 4.35 - .85 * (i // 6), 0) for i in range(18)]})
f.decor('J', entrees)
f.decor('K', parking, places={'fier': (3.9, -1.5, 0)})
f.decor('L', classe, places={'eleve': (-.45, -.75, 0)}, cast={'papa_e': dict(enfant=True), 'rose_j': dict(chaud=True)})
P('F', 102, va((1.9, 9.6, 1.9), (1.6, 11.0, 1.8), (-.9, 23.0, 2.0), 26, fstop=9), hero='repos /tired @monte0->monte1 >dos')
P('F', '102:Elle', pres('rose', 1.7, 14, lens=33, v=-.10), rose='repos /smile_closed @rose_s >(-1.0,21.5,1.4)', hero=None)
P('F', '102:crie', pres('hero', 1.4, 196, lens=35), hero='repos /shock @devant >rose', rose=None)
P('F', 103, duo('rose', 'hero', 1.9, 82, lens=31, v=-.12), rose='tend|repos /smile @rose_s >(-1.0,21.8,1.5)', hero='repos /smile @devant >rose')
P('F', '103:Entrez', pres('rose', 1.3, 70, lens=35, v=-.06), rose='tend|repos /laugh >cam', hero=None)
P('G', 104, va((1.5, -2.2, 1.7), (1.2, -1.9, 1.6), (.1, .8, 1.15), 26), hero='joues /relief_open ~assis @t >rose', rose='tend|repos /smile +theiere| @debout_r >(1.7,.4,1.3)')
P('G', "104:jusqu'à", objet('tasse', .95, 14, 34, lens=40, av=.14), hero=None, rose=None)
P('G', '104:Elle', pres('hero', 1.4, 6, lens=35), hero='repos /shock @t >(.6,.3,.8)')
P('G', '104:parce', pres('rose', 1.3, -6, lens=35), rose='gobelet|repos /smile +theiere| @debout_r >(2.6,1.2,1.6)')
P('G', 105, va((-1.9, -1.9, 1.65), (-1.75, -1.75, 1.6), (.25, .75, 1.2), 26), rose='menton|repos /suspicious +- @r ~assis >(2.6,-.5,1.5)', hero='repos /neutral >rose')
P('G', 106, pres('hero', 1.45, -8, lens=34, v=-.08), hero='gobelet|salut /smile +theiere| >rose')
P('G', 107, objet('thermo', 1.15, -8, 0, lens=40))
P('G', '107:alors', pres('rose', 1.45, 10, lens=34, v=-.10), rose='frotte /nervous >(.8,.4,1.2)')
P('G', 108, va((-.9, -.4, 1.55), (-.7, -.2, 1.5), (.25, 2.4, 1.1), 30), hero='tend|repos /shock ~penche +- @radi >rose', rose=None)
P('G', 109, pres('rose', 1.35, 6, lens=35), rose='repos|paume /sad @r >(.9,.7,1.2)', hero=None)
P('G', '109:ou', objet('env', .80, 10, 46, lens=40), rose=None)
P('G', '109:Et', pres('rose', 1.15, -6, lens=37), rose='coeur /scared >(.9,.8,1.2)')
P('G', 110, pres('hero', 1.35, 12, h=-.06, v=-.30, lens=33), hero='gobelet|repos /sad ~assis +pour_lui| @t >(.6,.2,.9)')
P('G', '110:Et', objet((1.02, -.55, .28), 1.05, -22, 34, lens=38), hero=None, rose=None)
P('G', 111, duo('hero', 'rose', 1.9, 4, lens=30, v=-.10), hero='hausse /think @t >rose', rose='repos /neutral @r >(1.0,.9,1.2)')
P('G', 112, duo('rose', 'hero', 1.55, -72, lens=32, v=.0), rose='chut|tend /scared ~droit @pres_r >(1.5,.5,1.4)', hero='repos /shock +- @t >rose')
P('G', '112:Monsieur', pres('rose', 1.2, -10, lens=36), rose='bouche|repos /scared >cam', hero=None)
P('G', 113, va((1.7, -.7, 1.6), (1.4, -.4, 1.55), (-.2, 2.3, 1.35), 30), rose='visiere|repos /suspicious @(-.35,2.15) >dos')
P('G', '113:Mais', duo('rose', 'hero', 1.75, -6, lens=31, v=-.08), rose='bouche|repos /smug ~assis @(.10,1.45,.50) >hero', hero='menton|repos /think @t >rose')

P('H', 114, va((-1.2, -6.2, 1.7), (-.8, -5.4, 1.7), (.6, 3.8, 1.9), 24, fstop=9))
P('H', '114:feu-0.2', va((1.8, -3.8, 1.6), (1.7, -3.1, 1.6), (1.4, 3.9, 1.8), 30, fstop=8), secousse=[0, .4, 4])
P('H', '114:il#1', va((-2.6, -4.6, 1.2), (-2.2, -4.2, 1.2), (1.6, 1.6, 1.4), 28), ombre='gobelet|repos +caisse_bal| @(.3,2.0)=>(5.4,-.6) >dos')
P('G', '114:Il#2', pres('rose', 1.2, 6, lens=36), rose='repos|index_haut /stern ~assis @r >(.9,.8,1.2)', hero=None)
P('I', 115, va((-3.0, .1, 2.5), (-2.4, .7, 2.3), (-.7, 6.6, 1.6), 27, fstop=8), vasseur_j='appel|paume /stern +phone| @perron >cam', foule='repos /neutral @auditeurs >dos')
P('I', '115:tous-0.1', pres('vasseur_j', 1.35, -10, lens=35), vasseur_j='appel|index_haut /stern +phone| >cam')
P('I', '115:On', va((-1.2, 2.9, 1.6), (-1.2, 3.15, 1.55), (-1.15, 6.0, 1.45), 31), foule=None, vasseur_j='gobelet|paume /sly +pour_lui| >h02', h02='tend|repos /sad +pour_lui| @(-1.65,5.55) >vasseur_j')
P('G', 116, pres('hero', 1.4, -4, lens=35), hero='menton|repos /think @t >rose')
P('G', 117, pres('rose', 1.4, 8, lens=34), rose='bouche|repos /scared >(.9,.8,1.2)', hero=None)
P('G', '117:Didier', va((-.15, -1.25, 1.55), (-.2, -1.05, 1.5), (-.55, .55, 1.0), 32), rose='pointe|repos /nervous >(-.3,.2,.8)')
P('G', '117:maintenant', pres('rose', 1.15, -4, lens=37), rose='supplie /cry_open >(.9,.8,1.2)')
P('G', 118, pres('hero', 1.35, 0, lens=35, av=.22), hero='gobelet|repos /shock +tasse| @t >cam')
P('G', 119, duo('hero', 'rose', 1.8, 0, lens=31, v=-.10), hero='gobelet|repos /nervous +tasse| >rose', rose='repos /sad @r >(.9,.8,1.2)')
P('G', 120, pres('rose', 1.5, 12, lens=33), rose='repos|pointe /neutral >mur_faux', hero=None)
P('G', "120:qu'on", pres('rose', 1.15, -6, lens=37), rose='index_haut|repos /stern >cam')
P('J', 121, va((-1.2, -2.2, 1.6), (.9, -2.2, 1.6), (-1.0, 1.2, 1.55), 28, vise2=(1.1, 1.2, 1.55)))
P('G', "121:Tu", va((.7, -.45, 1.65), (.35, -.40, 1.65), (-2.9, .45, 1.62), 30), hero='repos /think ~droit @(-.2,.95)->devant_photo >photo_v', rose=None)
P('G', '121:sur', objet('photo_v', 1.15, 90, 0, lens=40, av=.10), hero=None)
P('G', 122, fixe((-1.05, .62, 1.62), (-2.6, .50, 1.60), 30, fstop=9), hero='repos /smile @(-2.25,.98) >cam')
P('I', '122:Voilà', pres('marchand', 1.3, 0, lens=36), marchand='victoire /scared @(4.6,2.0) >cam', vasseur_j=None, h02=None)
P('I', '122:ils-0.1', pres('coiffeur', 1.3, 6, lens=36), coiffeur='joues /shock @(-6.6,6.2) >cam')
P('I', '122:Pour', pres('ines', 1.3, -6, lens=36), ines='mains_bouche /scared @(6.6,6.4) >cam')
P('G', '122:Didier', duo('hero', 'photo_v', 1.35, 62, lens=32, v=.0), hero='hausse /shock +- @(-2.05,1.02) >photo_v')
P('G', 123, pres('hero', 1.45, 58, lens=33, dx=-.15), hero='menton|repos /think +- @(-2.10,.95) >g')
P('G', '123:sur', objet((-2.95, .35, 1.60), .72, 90, 0, lens=42, av=.10), hero=None)
P('K', '123:Et', pres('papa', 1.35, -12, v=-.22, lens=33), papa='mains_hanches /grin @fier >cam')
P('G', "123:tu", pres('hero', 1.25, 50, lens=36), hero='joues /shock @(-2.10,.95) >cam')
P('G', 124, epaule('hero', 'photo_v', 1, lens=33, recul=1.05, ecart=.92), hero='repos /shock @devant_photo >photo_v')
P('G', 125, pres('hero', 1.5, 64, lens=34), hero='coeur /sad >rose', rose=None)
P('G', '125:Hier', duo('hero', 'rose', 1.9, 24, lens=30), hero='paume /sad @(-1.55,.90) >rose', rose='coeur /shock ~droit @(-.45,1.45) >hero')
P('G', 126, duo('rose', 'hero', 1.45, 10, lens=34, v=.02), rose='tend|repos /suspicious @(-.72,1.05) >hero', hero='repos /neutral @(-1.35,.95) >rose')
P('G', '126:retire', duo('rose', 'hero', 1.6, 10, lens=33, v=.0), rose='mains_bouche /scared ~choc @(-.40,1.25) >hero', hero='hausse /sad >rose')
P('G', 127, va((.35, -1.75, 1.55), (.28, -1.55, 1.5), (-.45, 1.0, 1.25), 28), rose='tend|repos /scared ~droit @(-.15,1.45) >hero', hero='repos /shock @(-1.45,.60) >rose')
P('G', 128, pres('hero', 1.5, 20, lens=34), hero='repos /sad @(-1.45,.60) >(-.6,.6,.8)', rose=None)
P('G', '128:Alors', va((.9, -1.9, 1.6), (.7, -1.75, 1.55), (-.35, .6, 1.10), 28), hero='repos /sad @(-1.45,.60)->(-.62,-.42) >g ; [128:cognes] victoire /shock ~choc >(0,.4,.8)', rose='repos /scared @(.25,1.5) >hero')
P('G', 129, pres('hero', 1.45, 158, lens=34, v=-.10), hero='coeur|repos /sad @(-.62,-.42) >(.1,.5,.7)', rose=None)
P('G', 130, pres('rose', 1.35, 4, lens=35), rose='menton|repos /suspicious @(.25,1.5) >hero', hero=None)
P('G', 131, pres('hero', 1.45, 146, lens=34), hero='frotte|repos /nervous ~droit @(-.62,-.42) >(.2,1.5,1.3)')
P('G', 132, pres('rose', 1.25, -4, lens=36), rose='repos /smile_closed >(-.4,-.6,1.4)', hero=None)
P('L', '132:Il', va((.6, -3.9, 1.35), (.4, -3.5, 1.3), (-.25, -.3, 1.25), 30), papa_e='tend|repos /sad +eponge| @eleve >(-.2,0,1.6)', rose_j='mains_hanches /think @(1.15,-.55) >papa_e')
P('G', 133, pres('rose', 1.4, 8, lens=34), rose='menton|repos /think >cam ; [133:bizarre] tend|repos /smile +biscuit| >hero', hero=None)
P('F', 134, va((1.8, 12.6, 1.6), (1.5, 13.0, 1.6), (0, 17.4, 1.55), 30), hero_c='menton|gobelet /think ~assis @selle >d', hero=None, rose=None)
P('A', '134:maire', pres('vasseur', 1.4, 6, lens=35), vasseur='repos|index_haut /sly +- @maire >cam', hero=None)
P('F', '134:Et', pres('hero_c', 1.45, -10, lens=34), hero_c='gobelet|index_haut /think >cam')
P('A', '134:Sauf', pres('vasseur', 1.2, -8, lens=37), vasseur='bras_croises /stern >cam')
P('L', '134:Ton', pres('papa_e', 1.5, 0, lens=34), papa_e='coeur /sad +- @eleve >cam', rose_j=None)
P('F', '134:Même', pres('hero_c', 1.2, 6, lens=36), hero_c='gobelet|index_haut /smile >cam')
f.jouer()
