# Chapitre 4 (scènes 14 à 18) : l'appel au père, la nuit du bal, la fontaine, Inès te croit. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent)]
import commun as CO
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan; CIVIL = {'hero': dict(sacoche=False)}
FONT = (-3.4, -.28, .56)   # debout sur la margelle de la fontaine
DEVANT = {'marchand': (-5.1, -2.9, 0), 'ines': (-2.7, -3.0, 0), 'sandrine': (-1.5, -3.6, 0)}
CERCLE = [p for p in CO.arc((-3.4, -.9), 60, 2.3, 6.6, 70, 290, graine=4) if not (abs(p[1] + 1.9) < .75 and p[0] > -3) and all((p[0] - a) ** 2 + (p[1] - b) ** 2 > .72 for a, b, _ in DEVANT.values())][:30]
f.groupe('foule', CO.FOULE[:30])


# ---- 14 et 16 : la chambre, et le parking au bout du fil
def chambre(s, f):
    import objets as O
    p = CO.chambre(s, f, [[0, 'dort'], [f.t('155:tout'), 'juge'], [f.t('E155'), 'dort']])
    O.montrer(O.tas_enveloppes(16, (1.45, .20, .585), .26, 7, .22), f, ('152', '163')); return p


def parking(s, f):
    import decor_village as DV, decor_village_rue as VR, objets as O
    p = VR.parking(s.sc, 'soir', 72); DV.lumiere(s.sc, 'soir'); __import__('decor_fac')._lampe('gp', 330, 3.4, (1, .90, .78), (2.6, -6.4, 3.6), (62, 0, 0)); g = O.guepe((2.45, .62, 1.62), 3.0); O.montrer(g, f, ('136:une', '137'), ('162:suis', '163')); O.ailes(g, f, '136', '163')
    O.bouger(g, f, [('136:une', (2.10, .55, 2.15)), ('136:est', (2.35, .72, 1.95)), ('136:entrée', (2.45, .80, 1.90)), ('162:suis', (2.45, .75, 1.80)), ('E162', (2.30, .55, 2.05))]); return p


def souvenir(s, f):
    import decor_village as DV, decor_village_rue as VR, objets as O
    p = VR.feu(s.sc, f.fps, f.D, f.t('148:tombe')); DV.lumiere(s.sc, 'nuit')
    def apres():
        def bras(t): x, y, z = f.pieds('papa_j', t); return (x + .02, y - .10, 1.18)
        CO.bascule(s, f, 'sandrine_j', [('148:ressort', '148:Elle', bras, 38), ('148:Elle', 'E151', (-1.55, .95, .30), 86)])
    return {**p, 'apres': apres}


def route(s, f):
    import decor_village as DV, decor_village_rue as VR
    p = VR.route(s.sc, f.D, f.fps, (f.t('151:premier') - .9, f.t('151:arrête') + .1)); DV.lumiere(s.sc, 'nuit'); return p


f.decor('A', chambre, places={'dos_porte': (-1.75, -1.45, 0), 'bas': (-.1, 9, -3)}, cast=CIVIL)
f.decor('B', parking, places={'toit': (2.35, .15, 0), 'marche': (2.35, .55, .52), 'portiere': (2.75, .25, 1.35), 'debout': (3.3, -.4, 0), 'guepe_v': (2.4, .8, 1.9)})
f.decor('C', souvenir, places={'gat': (-4.35, .85, 0), 'fum': (-1.0, 2.75, 0), 'dedans': (0, 6.2, 0), 'dehors': (0, 1.7, 0), 'pres_s': (-1.05, 1.35, 0), 'v0': (4.6, 1.2, 0), 'v1': (1.15, .95, 0), 'poignee': (.48, 3.92, 1.02), 'bas_p': (0, 4, .2), 'sirene': (12, -6, 1.5), 'deb': (.10, 1.05, 0)},
        cast={'papa_j': dict(jeune=True), 'vasseur_j': dict(jeune=True), 'sandrine_j': dict(jeune=True)})
f.decor('D', route, places={'loin': (.4, -10, 0), 'ici': (.4, -1.0, 0)}, cast={'papa_j': dict(jeune=True)})
P('A', 135, va((-.3, -2.4, 1.75), (-.1, -2.1, 1.7), (-1.6, -1.0, 1.5), 26), hero='repos /neutral @(-1.2,-.9)->dos_porte >(-2.4,-1.8,1.2)')
P('A', '135:quelqu', pres('hero', 1.6, 82, lens=33), hero='appel|repos /nervous +phone| @dos_porte >cam')
P('B', 136, va((3.9, -4.6, 1.5), (3.8, -4.0, 1.5), (2.9, .0, 1.35), 28), papa='appel|salut /laugh +phone| @toit->debout >cam')
P('B', '136:une', va((1.5, -2.2, 2.0), (1.6, -1.8, 2.0), (2.4, .7, 1.85), 36, fstop=5), papa=None)
P('A', 137, pres('hero', 1.45, 10, lens=35), hero='appel|repos /think +phone| @milieu >cam')
P('B', 138, pres('papa', 1.35, 8, v=-.12, lens=34), papa='appel|repos /shock +phone| @debout >cam')
P('B', '138:Tu', va((3.9, -9.8, 1.6), (4.1, -9.4, 1.6), (3.2, -.4, 1.5), 32), papa='appel|repos /sad >g')
P('A', 139, pres('hero', 1.3, -14, lens=36, av=.16), hero='appel|repos /nervous +phone| >g')
P('A', 140, va((-.75, -.5, 1.65), (-.6, -.2, 1.6), (-.1, 2.3, 1.45), 30), hero='appel|repos /neutral +phone| @milieu->fenetre >dos')
P('A', '140:Je', pres('hero', 1.5, -62, lens=34), hero='appel|hausse /neutral @fenetre >cam')
P('B', 141, pres('papa', 1.5, -4, v=-.05, lens=33), papa='appel|victoire /scared +phone| ~choc @debout >cam', secousse=[.25, .6, 14])
P('B', "141:S'ils", pres('papa', 1.2, 10, v=-.12, lens=36), papa='appel|frotte /pained ~droit >cam')
P('A', 142, pres('hero', 1.4, -50, lens=35), hero='appel|paume /think +phone| @fenetre >cam')
P('B', 143, pres('papa', 1.5, 0, v=-.10, lens=33), papa='appel|index_haut /shock +phone| >cam ; [143:qui] appel|coeur /scared')
P('A', 144, va((-.9, -1.6, 1.5), (-.7, -1.4, 1.45), (1.5, .75, 1.25), 28), hero='appel|repos /sad +phone| ~assis @lit >g')

# ---- 15 : la nuit du bal
P('C', 145, va((-1.0, -6.4, 2.1), (-1.4, -5.6, 2.0), (-1.2, 3.6, 2.0), 24, fstop=9), papa_j='gobelet|gobelet /content +part| @gat >d')
P('C', '145:Le', pres('papa_j', 1.6, 8, lens=33, v=-.12), papa_j='gobelet|paume /grin +part| >cam')
P('C', '145:voit-0.4', pres('papa_j', 1.4, -14, lens=35), papa_j='gobelet|repos /shock +part| >(0,4,1)')
P('C', '145:fumée', objet('bas_p', 3.1, -8, 12, lens=34), papa_j=None)
P('C', 146, va((.5, 1.0, 1.5), (.4, 1.5, 1.45), (.1, 4.0, 1.35), 30))
P('C', '146:porte', objet('poignee', .75, 14, 6, lens=42, av=.12), secousse=[.1, .9, 7])
P('C', 147, va((1.3, .1, 1.6), (1.2, .4, 1.55), (-.5, 3.3, 1.35), 30), papa_j='supplie /nervous +- @fum >(.2,4,1.3) ; [147:Pardon] facepalm /pained')
P('C', 148, va((1.7, -2.6, .75), (1.4, -2.2, .75), (0, 3.6, 1.25), 26), papa_j=None, secousse=[.35, .8, 16])
P('C', '148:ressort', va((.5, -3.4, 1.35), (.4, -3.0, 1.35), (0, 2.6, 1.35), 30), papa_j='gobelet|gobelet /pained @dedans->dehors >cam', sandrine_j='repos /calm ~assis @dehors >cam')
P('C', '148:Elle', va((-.3, -2.9, 1.35), (-.5, -2.5, 1.25), (-1.35, 1.1, .85), 30), papa_j='tend|coeur /sad ~accroupi @pres_s >(-1.6,.9,.3)', sandrine_j='repos /calm ~droit @herbe >cam')
P('C', 149, pres('papa_j', 1.6, 6, h=.15, lens=33), papa_j='repos /shock >(1.6,1.0,1.7)')
P('C', '149:monsieur', va((.9, -1.9, .75), (1.0, -1.6, .75), (1.2, .95, 1.35), 30), vasseur_j='gobelet|repos /suspicious +caisse_bal| @v0->v1 >(-1,1,.8)')
P('C', '149:occupe', pres('vasseur_j', 1.45, -6, lens=34, v=-.18), vasseur_j='gobelet|repos /sly +caisse_bal| @v1 >g')
P('C', 150, duo('papa_j', 'vasseur_j', 1.9, 0, lens=31, v=-.08), papa_j='repos /shock ~droit @deb >vasseur_j', vasseur_j='gobelet|tend /stern +caisse_bal| @v1 >papa_j')
P('C', '150:Tout', pres('vasseur_j', 1.25, -10, lens=36), vasseur_j='gobelet|index_haut /stern +caisse_bal| >papa_j')
P('C', '150:prison', pres('papa_j', 1.3, 8, lens=36), papa_j='joues /scared >vasseur_j')
P('C', "150:Va-t'en", duo('papa_j', 'vasseur_j', 2.2, 10, lens=30, v=-.10), papa_j='repos /cry @deb >vasseur_j', vasseur_j='gobelet|pointe /angry +caisse_bal| >sirene')
P('C', '150:ne', pres('vasseur_j', 1.15, -4, lens=38), vasseur_j='gobelet|index_haut /sly +caisse_bal| >cam')
P('C', 151, pres('papa_j', 1.35, 4, lens=35, av=.2), papa_j='repos /cry >cam')
P('D', '151:Alors', va((-1.6, 3.4, 1.4), (-1.5, 4.2, 1.4), (.4, -5.0, 1.35), 30), papa_j='repos /cry_open @loin=>ici >cam')
P('D', '151:premier', va((-1.7, -5.0, 1.5), (-1.5, -4.6, 1.5), (1.0, 7.5, 1.9), 26, fstop=8), papa_j='visiere|repos /shock @ici >dos')
P('D', "151:c'est", pres('papa_j', 1.6, 172, lens=33, v=-.10), papa_j='visiere|coeur /shock @ici >cam')

# ---- 16 : ce que le maire a fait
P('B', 152, va((1.2, -3.5, 1.4), (1.3, -3.1, 1.4), (2.4, .4, 1.3), 29), papa='appel|repos /sad +phone| ~assis @(2.25,.12,.52) >cam')
P('B', '152:Même', pres('papa', 1.35, -24, lens=35), papa='appel|coeur /sad +phone| ~assis @marche >cam')
P('A', 153, pres('hero', 1.45, -30, lens=34), hero='appel|gobelet /think +phone|pour_lui ~assis @lit >(1.5,.2,.7)')
P('A', 154, pres('hero', 1.2, -40, lens=37, av=.16), hero='appel|gobelet /shock +phone|pour_lui >cam')
P('A', 155, va((.0, -1.75, 1.85), (.2, -1.5, 1.75), (1.6, .55, 1.0), 28), hero='appel|gobelet /shock >(1.4,.2,.6)')
P('C', '155:maire', pres('vasseur_j', 1.4, 0, lens=34, v=-.18), vasseur_j='gobelet|coeur /grin +caisse_bal| @v1 >cam', papa_j=None, sandrine_j=None)
P('A', '155:depuis', pres('hero', 1.4, -26, lens=35), hero='appel|gobelet /angry +phone|pour_lui >cam')
P('A', 156, pres('hero', 1.5, -44, lens=34), hero='appel|coeur /nervous +phone| >g')


def fournil(s, f):
    import decor_village_interieurs as VI
    p = VI.boulangerie(s.sc, True, True); VI.lumiere(s.sc, 'soir'); return p


f.decor('H', fournil, places={'coin': (-1.6, 1.15, 0), 'ici': (-.2, .9, 0), 'tablier': (.55, 1.1, 0)})
P('H', '156:Sandrine', pres('sandrine', 1.7, 4, lens=33, v=-.12), sandrine='gobelet|repos /tired +plateau| @comptoir >cam')
P('A', '156:Vasseur', pres('hero', 1.3, -30, lens=36), hero='appel|hausse /angry +phone| >cam')
P('A', 157, pres('hero', 1.25, -46, lens=36, av=.16), hero='appel|repos /sad +phone| >d')
P('A', 158, va((-.9, .1, 1.65), (-.75, .35, 1.6), (.1, 2.4, 1.45), 30), hero='appel|repos /smile +phone| ~droit @fenetre >dos')


def nuit(s, f):
    import decor_village as DV
    p = CO.place(s.sc, 'nuit', ((0, '21:40'),), f.fps); DV.lumiere(s.sc, 'nuit'); return p


f.decor('I', nuit)
P('I', '158:boulangerie', va((-12.3, 1.6, 2.3), (-12.0, 2.3, 2.2), (-10.1, 8.6, 1.9), 28, fstop=9))
P('B', 159, pres('papa', 1.5, -22, lens=34, v=-.10), papa='appel|repos /cry +phone| ~assis @marche >(2.6,-.6,.8)')
P('B', "159:l'entends", pres('papa', 1.15, -34, lens=36, v=-.14), papa='appel|coeur /cry_open +phone|')
P('B', 160, pres('papa', 1.3, -26, lens=36), papa='appel|menton /triste +phone| >cam')
P('A', 161, pres('hero', 1.4, -60, lens=35), hero='appel|repos /smile_closed +phone| @fenetre >cam')
P('B', 162, va((3.9, -3.0, 1.5), (3.7, -2.6, 1.5), (2.8, .1, 1.45), 29), papa='appel|pouce /smile +phone| ~droit @debout >cam')
P('B', '162:quatre', pres('papa', 1.5, 0, lens=34, v=-.10), papa='appel|index_haut /neutral +phone| >cam')
P('B', '162:suis', duo(['papa', 'guepe_v'], None, 1.9, -26, lens=31), papa='appel|repos /nervous +phone| >guepe_v')


# ---- 17 : la fontaine
def marche(s, f):
    import decor_village as DV
    p = CO.place(s.sc, 'jour', ((0, '10:30'),), f.fps); DV.lumiere(s.sc, 'jour'); return p


f.decor('E', marche, places={'pied': (-2.55, -2.1, 0), 'marge': FONT, 'cercle': CERCLE, 'v0': (4.6, -1.9, 0), 'v1': (-1.75, -1.85, 0), 'derriere_v': [(-.9 + .82 * (i % 6) + .4 * (i // 6 % 2), -2.55 - .85 * (i // 6), 0) for i in range(30)], **{k + '_d': v for k, v in DEVANT.items()}}, cast=CIVIL)
P('E', 163, va((-4.1, -7.7, 2.7), (-4.0, -7.1, 2.6), (-2.8, -1.0, 1.5), 25, fstop=9), hero='repos /stern @pied >(-3.4,1.4,1.5) ; [163:montes] @marge', foule=['repos /neutral @cercle >hero', 'bras_croises /nervous @cercle >hero', 'joues /shock @cercle >hero', 'coeur /scared @cercle >hero'], marchand='victoire /scared @marchand_d >hero', ines='bras_croises /nervous @ines_d >hero', sandrine='repos /nervous @sandrine_d >hero')
P('E', '163:fontaine', va((-2.4, -3.4, .7), (-2.6, -3.1, .75), (-3.35, -.3, 1.85), 28), hero='mains_hanches /stern @marge >cam', ines=None, sandrine=None)
P('E', 164, pres('hero', 1.75, -4, h=-.18, lens=31), hero='hausse /shock >cam')
P('E', '164:Je', va((-1.5, .75, 3.0), (-1.8, .85, 3.0), (-3.8, -3.6, 1.0), 26, fstop=8), hero='coeur|hausse /shock >dos', ines='bras_croises /nervous @ines_d >hero', sandrine='repos /nervous @sandrine_d >hero')
P('E', '164:Il', pres('hero', 1.45, 10, h=-.12, lens=34), hero='index_haut|repos /angry >cam')
P('E', "164:C'est", pres('hero', 1.2, -8, h=-.10, lens=36), hero='pointe|repos /angry >d')
P('E', 165, pres('marchand', 1.5, 170, lens=34), marchand='victoire /scared >hero ; [165:baisse] supplie /think')
P('E', '165:pendant', duo('ines', 'sandrine', 1.8, 176, lens=31), ines='bras_croises /think >hero', sandrine='repos /suspicious >hero')
P('E', '165:crois', pres('hero', 1.5, 6, h=-.12, lens=34), hero='supplie /smile >cam')
P('E', 166, va((-3.3, -1.55, 1.65), (-3.2, -1.6, 1.6), (2.0, -1.95, 1.4), 30), vasseur='paume|repos /smile @v0->v1 >cam', hero=None)
P('E', '166:Vous', pres('vasseur', 1.4, 195, lens=35), vasseur='pointe|repos /sly @v1 >(-3.4,-.3,2)')
P('E', 167, pres('marchand', 1.35, 172, lens=35), marchand='victoire /cry_open >hero')
P('E', 168, pres('vasseur', 1.55, 24, lens=33, v=-.10), vasseur='hausse /triste >cam')
P('E', '168:vingt', pres('sandrine', 1.35, 176, lens=35), sandrine='coeur /cry >vasseur')
P('E', '168:Et', va((-4.5, -4.3, 1.8), (-4.35, -4.1, 1.8), (-2.2, -1.1, 1.85), 27), vasseur='pointe|repos /stern >hero', hero='repos /shock @marge >vasseur', foule=None, ines=None, sandrine=None, marchand=None)
P('E', 169, duo('vasseur', 'sandrine', 2.1, 4, lens=30, v=-.10), vasseur='repos|coeur /smile @(-1.9,-2.1) >cam', sandrine='coeur /content @(-1.15,-2.3) >vasseur', hero=None, marchand=None, ines=None)
P('E', '169:autre', pres('hero', 1.6, 0, h=-.15, lens=32), hero='hausse /sad @marge >cam')
P('E', '169:Toi', va((3.8, -7.0, 3.2), (3.3, -6.6, 3.1), (-1.9, -1.8, 1.2), 25, fstop=9), hero='repos /sad >vasseur', foule=['bras_croises /stern @cercle->derriere_v >hero', 'repos /angry @cercle->derriere_v >hero', 'mains_hanches /stern @cercle->derriere_v >hero'], marchand='bras_croises /stern @(-1.0,-1.3) >hero', ines='repos /sad @ines_d >hero')
P('E', '169:leur', pres('hero', 1.3, 0, h=-.15, lens=35), hero='repos /sad >cam')
P('E', 170, va((-3.9, -2.65, 1.6), (-3.65, -2.6, 1.6), (-.9, -2.4, 1.55), 26), vasseur='index_haut|repos /stern >hero', foule=['bras_croises /stern @derriere_v >vasseur', 'repos /neutral @derriere_v >vasseur', 'mains_hanches /content @derriere_v >vasseur'], hero=None, ines=None)
P('E', '170:Mille', pres('vasseur', 1.25, -40, lens=36), vasseur='index_haut|paume /sly >cam')
P('E', 171, pres('hero', 1.5, 8, h=-.1, lens=34), hero='joues /shock @marge >cam', vasseur=None, sandrine=None, marchand=None, ines=None, foule=None)
P('E', "171:c'est", va((-3.0, -6.4, 2.4), (-2.8, -7.2, 2.9), (-3.4, .4, 1.6), 26, fstop=9), hero='repos /sad >(-3.0,-2.4,.2)')


# ---- 18 : Inès te croit
def poste(s, f):
    import math, decor_village_interieurs as VI, objets as O
    p = VI.poste(s.sc, 'soir'); VI.lumiere(s.sc, 'soir'); x, y, z = p['comptoir']; O.tas_enveloppes(14, (x + .85, y - .10, z), .20, 5); O.tas_billets(9, (x + 1.35, y - .05, z + .002), .12, .10)
    for i, (h, dx) in enumerate(((0, 0), (.36, .02), (.68, -.02))):   # la pile qui tombe quand tu recules dedans
        c = VI.colis((1.85 + dx, -.95, h), (.50 - .05 * i, .42 - .04 * i, .34), 6 - 9 * i, ('#e8503a', '#ffc62e', '#3f8ed0')[i], 'pile_t'); a, b = tuple(c.location), (1.85 + (.55, 1.0, -.55)[i] * (1 if i else 0), -.95 - .45 * i, 0)
        if i: O.montrer(c, f, ('172', '183')); O.saute(c, f, [('178:pardon-0.15', a), ('178:pardon+0.45', b)], tour=(0, (150, -200)[i - 1], 0))
    return p


f.decor('G', poste, places={'ici': (-.15, .85, 0), 'entree': (.2, -2.6, 0), 'face': (.15, -.35, 0), 'recule': (1.15, -.85, 0), 'env': (.10, 1.52, 1.09), 'bg': (3.10, -.98, .47), 'bd': (3.10, -.22, .47), 'colis_t': (1.8, -1.0, .5)}, cast=CIVIL)
P('G', 172, va((2.3, -2.6, 1.8), (2.0, -2.3, 1.75), (-.1, .6, 1.3), 26), hero='repos /tired @entree->face >ines', ines='bras_croises /stern @ici >hero')
P('G', 173, pres('ines', 1.5, 6, lens=34), ines='bras_croises /sad >hero ; [173:Alors] pointe|repos /stern', hero=None)
P('G', '173:regardes', duo('hero', 'ines', 1.7, 84, lens=32, v=.0), hero='repos /nervous @(-.10,-.05) >ines', ines='repos /stern @(-.15,.80) >hero')
P('G', 174, pres('hero', 1.2, 168, lens=37), hero='repos /neutral >cam', ines=None)
P('G', 175, objet('env', .95, 6, 40, lens=40, tour=6), hero=None)
P('G', '175:mardi', pres('ines', 1.45, -4, lens=35), ines='menton|repos /think @ici >hero ; [175:voleur] index_haut|repos /smile')
P('G', 176, pres('hero', 1.6, 160, lens=33), hero='gobelet|repos /nervous @face >ines ; [176:vingt] hausse /nervous', ines=None)
P('G', "176:J'y", pres('hero', 1.3, 176, lens=36), hero='gratte /nervous >d')
P('G', 177, pres('ines', 1.35, 4, lens=36), ines='joues /shock @ici >hero ; [177:peur] menton|repos /suspicious >cam', hero=None)
P('G', 178, va((.3, -3.1, 1.6), (.4, -2.9, 1.55), (1.4, -.7, 1.25), 26), hero='victoire /shock @face->recule >ines ; [178:pardon] supplie /nervous @recule >colis_t')
P('G', 179, pres('ines', 1.5, 12, lens=34), ines='repos /suspicious >hero ; [179:excuser] mains_hanches /think', hero=None)
P('G', '179:colis', pres('ines', 1.15, -6, lens=38), ines='mains_bouche /laugh >hero')
P('G', 180, va((-.4, -1.9, 1.5), (-.1, -1.6, 1.45), (3.0, -.6, 1.05), 28), hero='repos /nervous ~assis @bg >ines', ines='repos /smile ~assis @bd >hero')
P('G', "180:Ça", duo('hero', 'ines', 1.6, -90, lens=33, v=.0), hero='repos /smile >ines', ines='repos /smile_closed >cam')
P('G', 181, pres('hero', 1.45, -84, lens=34), hero='gobelet|repos /think +phone| >cam', ines='repos /neutral >hero')
P('G', 182, pres('ines', 1.45, -96, lens=34), ines='tend|repos /stern >hero', hero='gobelet|repos /neutral')
P('G', '182:Personne', duo('hero', 'ines', 1.75, -90, lens=32, v=-.05), ines='paume|repos /sad >cam', hero='repos /sad +- >ines')
P('G', '182:trop', pres('ines', 1.2, -90, lens=36), ines='coeur /nervous >cam')
f.jouer()
