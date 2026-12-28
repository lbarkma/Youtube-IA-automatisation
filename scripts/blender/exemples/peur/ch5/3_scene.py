# Chapitre 5 (scènes 19 à 22) : Sandrine n'y croit pas, la remorque la nuit, la leçon de peur, la guêpe dans la cabine. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent)]
import commun as CO
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan; CIVIL = {'hero': dict(sacoche=False)}


# ---- 19 : la boulangerie sans son four
def fournil(s, f):
    import decor_village_interieurs as VI, objets as O
    p = VI.boulangerie(s.sc, True); VI.lumiere(s.sc, 'jour'); d = O.diable((-2.73, .05, 0), 0); fo = p.pop('four'); x, y, z = fo.location
    for o, (x, y, z) in ((fo, (x, y, z + .05)), (d, (-2.73, .05, 0))): O.montrer(o, f, ('183', '190:jamais')); O.bouger(o, f, [('184', (x, y, z)), ('184:deux', (x + .35, y - .1, z)), ('E184', (x + 1.25, y - .55, z)), ('E190', (x + 2.0, y - 1.6, z))])
    O.montrer(O.boite('cag', (-3.15, -.15, .01), (-2.75, .25, .30), O.MP.matiere('planches', '#d9a05a', .5), .01), f, ('190:jamais', 'E191+0.4')); O.carre_propre(f, ('190:jamais', 'E191+0.4')); return p


def depart(s, f):
    import decor_village as DV, decor_vehicules as VE, objets as O
    p = CO.place(s.sc, 'jour', ((0, '16:20'),), f.fps); DV.lumiere(s.sc, 'jour'); c = VE.camion((1.2, 5.0, 0), 0, longueur=6.0, texte='DÉMÉNAGEMENT', cabine='#e8503a'); O.bouger(c.o, f, [('191', (1.2, 5.0, 0)), ('191:place', (6.4, 5.0, 0))], 'LINEAR'); return {}


f.decor('A', fournil, places={'comp': (-.75, 3.25, .02), 'devant_s': (-.55, .95, 0), 'toi': (.55, .35, 0), 'fille': (-1.35, 1.55, 0), 'tom_p': (1.25, 1.35, 0), 'cage': (-2.95, .05, .30), 'dem1': (-.85, -1.35, 0), 'dem2': (-1.05, .95, 0), 'poignet': (-.85, .82, 1.15), 'carre_v': (-2.73, .05, .8)}, cast=CIVIL)
f.decor('B', depart)
P('A', 183, va((.9, -3.1, 1.6), (.6, -2.9, 1.6), (.2, 1.0, 1.35), 27), ines='tend|pointe /stern @(.9,-2.0)->(.0,-.4) >hero', hero='repos|tend /nervous @(1.7,-2.4)->(.85,-.8) >ines')
P('A', '183:Si', pres('ines', 1.45, 10, lens=34), ines='index_haut|repos /think @(.0,-.4) >hero', hero=None)
P('A', 184, duo('ines', 'hero', 1.75, -6, lens=32, v=-.05), ines='repos|tend /neutral @(-.1,-.9) >hero', hero='repos /think @(.75,-.8) >g')
P('A', '184:Mais', va((2.6, -2.5, 1.8), (2.3, -2.2, 1.75), (-1.7, .2, 1.2), 24, fstop=8), h04='tend|tend /pained ~penche @(-3.0,-1.15)->(-1.6,-1.9) >(-2,0,1.2)', h10='tend|tend /pained ~penche @(-1.0,.5)->(.55,.1) >(-2,0,1.2)', sandrine='gobelet|repos /sad @(1.55,-.95) >(-2,0,1.2)', ines=None, hero=None)
P('A', '184:sortir', pres('sandrine', 1.35, 14, lens=36), sandrine='coeur|repos /cry @(1.55,-.95) >(-2,0,1.2)', h04=None, h10=None)
P('A', 185, va((-2.0, -2.2, 1.6), (-1.7, -2.0, 1.55), (.3, .7, 1.35), 28), hero='repos /neutral @(1.1,-.6)->toi >sandrine', sandrine='bras_croises /tired @devant_s >hero')
P('A', "185:C'est", pres('hero', 1.35, 12, lens=36), hero='coeur|repos /sad @toi >cam')
P('A', 186, duo('sandrine', 'tom', 1.75, 6, lens=32, v=-.10), sandrine='bras_croises /stern @devant_s >tom', tom='repos /sad @(.35,1.0) >(.3,.2,.1)', hero=None)
P('A', '186:raconte', pres('tom', 1.15, -8, lens=36), tom='frotte /nervous >(.3,.2,.1)')
P('A', 187, duo('ines', 'sandrine', 1.7, 0, lens=32, v=-.06), ines='tend|repos /sad @(-1.45,1.0) >sandrine', sandrine='repos|tend /sad >ines', tom=None)
P('A', 188, pres('sandrine', 1.35, 6, lens=35), sandrine='menton|repos /tired >cam ; [188:entendu] oreille|repos /shock', ines=None)
P('A', '188:monsieur', pres('sandrine', 1.05, -8, v=-.42, h=-.10, lens=36), sandrine='frotte /sad >(-.6,.4,.8)')
P('A', 189, va((-1.9, -.6, 1.5), (-1.7, -.5, 1.5), (.3, .55, 1.4), 31), hero='tend|repos /nervous +phone| @toi >sandrine', sandrine='repos /neutral >hero')
P('A', 190, pres('sandrine', 1.5, 20, lens=34), sandrine='hausse /shock >hero ; [190:parlerai] pointe|repos /angry', hero=None)
P('A', '190:Dimanche', pres('sandrine', 1.2, 4, lens=36), sandrine='mains_hanches /stern >cam')
P('A', '190:plus', pres('hero', 1.3, -6, lens=36), hero='gobelet|repos /sad +phone| >(.4,-.4,.6)')
P('B', 191, va((-2.6, -5.6, 2.3), (-2.4, -5.2, 2.3), (.6, 5.0, 1.8), 26, fstop=9, vise2=(4.2, 5.0, 1.8)))
P('A', '191:place', va((-.1, -1.7, 1.7), (-.4, -1.45, 1.5), (-2.6, .15, .85), 28), hero=None, sandrine=None, tom='repos /sad @(-1.2,-.5) >carre_v')
P('A', '191:Tom', va((-.7, -1.3, 1.1), (-1.0, -1.0, 1.0), (-2.73, .1, .72), 31), tom='joues /cry ~assis @cage >cam')


# ---- 20 et 21 : la chambre, lampe allumée puis éteinte
def allumee(s, f): return CO.chambre(s, f, [[0, 'dort'], [f.t('206:chat') - .1, 'baille'], [f.t('E206'), 'dort'], [f.t('207'), 'juge']])
def eteinte(s, f): return CO.chambre(s, f, [[0, 'rond']], False)


def remorque(s, f):
    import decor_village as DV, decor_village_interieurs as VI, decor_vehicules as VE, objets as O, nature_toi as NT
    p = O.cour_mairie(); DV.lumiere(s.sc, 'nuit'); v = VE.voiture((3.0, .2, 0), 0, 'maire'); v.o.scale = (1.32,) * 3; r = VE.remorque((-2.35, .2, 0), 0); r.o.scale = (1.25,) * 3
    for i, (x, y, z, c) in enumerate(((-3.3, .55, .76, 4), (-2.5, .55, .76, -6), (-3.3, -.10, .76, 8), (-2.5, -.12, .76, 0), (-1.7, .5, .76, 5))): VI.colis((x, y, z), (.66, .52, .40), c, '#e8c890', 'cart', False) if i % 2 else O.carton_ouvert((x, y, z), c, 6, i)
    b = r.bache; O.montrer(b, f, ('196:lui', '204')); b.scale = (1, .05, 1); O.bouger(b, f, [('196:lui', (1, .05, 1)), ('196:venait', (1, 1, 1))], quoi='scale'); [setattr(o, 'hide_render', False) for o in r.o.children]
    ca = O.carton_ouvert((0, 0, 0), 4, 10, 9); O.montrer(ca, f, ('193', '204')); g = O.np.random.default_rng(12)
    for i in range(22):   # le carton s'ouvre, tout tombe
        a, q = g.uniform(0, 6.28), g.uniform(.15, 1.05); e = O.dessin('chute', (0, 0, 0), .30, (0, 0, g.uniform(-42, 42)), fonce=.95); t0 = .10 + .035 * i; x, y = -4.75 + .85 * q * O.math.cos(a), -.25 + .62 * q * O.math.sin(a); O.montrer(e, f, ('194:ouvre', '204')); O.saute(e, f, [('194:ouvre', (-4.75, .15, 1.05)), (f'194:ouvre+{t0 + .45:.2f}', (x, y, .012 + .004 * i))], tour=(0, 0, g.uniform(-30, 30)))
    av = O.noms(); O.boite('cd_c', (-.10, -.045, -.10), (.10, .045, .07), O.uni('#ffd23a', .25, .8), .02); O.tuyau('cd_a', [(-.06, 0, .06), (-.06, 0, .15), (0, 0, .19), (.06, 0, .15), (.06, 0, .06)], .018, O.uni('#c8d0e0', .2, .9), 10); O.cylindre('cd_t', (0, -.05, -.02), .022, .022, .01, O.uni('#2b2b40', .5), 16, 0, (0, -1, 0)); k = O.groupe('cadenas', av, (-2.35, -.86, 1.06)); O.montrer(k, f, ('197', '204')); O.bouger(k, f, [('197:Demain', (-2.35, -.86, 1.34)), ('197:Demain+0.35', (-2.35, -.86, 1.06))])
    def apres(): CO.portes(f, ca, 'vasseur', [('193', '194:ouvre')], .95); O.bouger(ca, f, [('194:ouvre+0.05', (-4.75, .25, .95)), ('194:ouvre+0.40', (-4.75, .10, .16))]); O.bouger(ca, f, [('194:ouvre', (0, 0, 4)), ('194:ouvre+0.40', (100, 8, 30))], quoi='rotation_euler')
    return {**p, 'apres': apres, 'env_t': (-4.7, -.38, .05), 'cad_v': (-2.35, -.86, 1.10)}


f.decor('C', allumee, places={'vit': (-.35, 1.95, 0), 'vit2': (.45, 1.95, 0), 'arm': (-1.72, 1.55, 0), 'jury': (1.60, .55, .56), 'scene': (-.35, .55, 0)}, cast=CIVIL)
f.decor('D', eteinte, places={'vit': (-.45, 1.95, 0), 'vit2': (.40, 1.95, 0), 'sortie': (-1.75, -1.25, 0), 'retient': (-1.0, -.65, 0), 'bas': (.2, 9, -4)}, cast=CIVIL)
f.decor('E', remorque, places={'sortie': (-1.2, 3.0, .10), 'rem': (-4.75, .35, 0), 'cote': (-3.0, -1.35, 0), 'dev': (-2.35, -1.35, 0)})
P('C', 192, va((-1.2, -2.2, 1.75), (-1.0, -1.9, 1.7), (.1, 1.6, 1.3), 25, fstop=8), hero='menton|repos /think @milieu->(.35,-.1) >d', ines='repos /neutral @vit2 >dos')
P('C', '192:Inès', pres('ines', 1.5, -70, lens=34), ines='oreille|repos /shock @vit2 >g', hero=None)
P('D', 193, duo('hero', 'ines', 1.8, 6, lens=31, v=-.05), hero='repos /shock @(-.55,1.35) >ines', ines='chut|salut /scared @(.35,1.75) >hero')
P('E', 194, va((4.6, -6.4, 6.6), (4.0, -5.8, 6.2), (-2.0, 1.0, .7), 27, fstop=9), vasseur='gobelet|gobelet /nervous @sortie->rem >cam')
P('E', '194:cachette', va((-2.6, -3.7, 1.7), (-2.9, -3.3, 1.65), (-4.6, .4, 1.2), 29), vasseur='gobelet|gobelet /nervous @rem >d')
P('E', '194:enveloppes', va((-5.7, -3.6, 1.35), (-5.5, -3.2, 1.3), (-4.7, .3, .8), 28), vasseur='victoire /shock ~choc @(-4.75,.95) >(-4.7,.0,.1)')
P('E', 195, objet('env_t', 1.15, 4, 52, lens=38, av=.2), vasseur=None)
P('D', '195:Ce', duo('hero', 'ines', 1.6, -28, lens=32, v=.0), hero='bouche|pointe /shock @vit >bas', ines='mains_bouche /shock @vit2 >bas')
P('D', 196, pres('ines', 1.35, -52, lens=35), ines='menton|repos /think >bas ; [196:Bien] index_haut|repos /shock >cam', hero=None)
P('E', "196:tout", va((-4.6, -2.6, 1.9), (-4.3, -2.3, 1.8), (-2.2, .7, 1.1), 29), vasseur='tend|tend /nervous ~penche @cote >(-2.3,-.5,.9) ; [196:demandé] repos /suspicious ~droit >cam')
P('D', 197, pres('hero', 1.4, -40, lens=35), hero='paume|repos /angry @vit >bas', ines=None)
P('E', '197:Demain-0.1', objet('cad_v', 1.05, -10, 10, lens=40, av=.12), vasseur=None)
P('E', '197:soir+0.4', pres('vasseur', 1.35, 8, lens=35, v=-.08), vasseur='repos|index_haut /sly @dev >cam')
P('D', '197:reverra', pres('hero', 1.25, -30, lens=36, av=.18), hero='repos /shock >cam')
P('D', 198, va((-.2, .55, 1.55), (-.35, .30, 1.55), (-1.7, -1.3, 1.4), 30), ines='tend|bras_haut /angry @(-.6,-.1)=>sortie >hero', hero=None)
P('D', 199, duo('hero', 'ines', 1.75, 39, lens=32, v=.0), hero='tend|repos /nervous @retient >ines', ines='repos /shock @sortie >hero')
P('D', '199:Il', pres('hero', 1.35, 168, lens=35), hero='hausse /sad >cam', ines=None)
P('D', 200, pres('hero', 1.45, -62, lens=34, av=.22), hero='menton|repos /think @vit >(-.4,4,1.6)')
P('E', '200:mots', objet('env_t', .80, -6, 58, lens=42, av=.12), vasseur=None)
P('D', 201, pres('hero', 1.3, -34, lens=36), hero='menton|repos /think >bas ; [201:maire] index_haut|repos /shock >cam')
P('D', '201:Et', pres('hero', 1.55, 14, lens=33), hero='repos|paume /smug @(-.3,.9) >cam')
P('D', 202, pres('ines', 1.3, 20, lens=36), ines='hausse /think @(.55,.9) >hero', hero=None)
P('D', 203, duo('hero', 'ines', 1.8, 0, lens=31, v=-.06), hero='mains_hanches /stern @(-.35,.75) >ines', ines='repos /shock @(.55,.9) >hero')
P('D', "203:S'il", pres('hero', 1.3, -8, lens=36, av=.18), hero='poing|repos /stern >cam', ines=None)
P('D', '203:refuse', pres('hero', 1.15, 4, lens=37), hero='index_haut|repos /sly >cam')

P('C', 204, va((-1.7, -1.5, 1.6), (-1.5, -1.35, 1.55), (1.4, .6, 1.15), 28), ines='bras_croises /think ~assis @jury >hero', hero='repos /smile @scene >ines')
P('C', '204:Vas', pres('ines', 1.35, -56, lens=35), ines='pointe|repos /stern >hero', hero=None)
P('C', 205, pres('hero', 1.45, 58, lens=35, v=-.06), hero='victoire /grin ~penche @scene >cam', secousse=[.05, .25, 6])
P('C', '206:chat', objet('chat_t', 1.25, -46, 4, lens=40, av=.10), hero=None, ines=None)
P('C', 207, pres('ines', 1.45, -50, lens=34), ines='hausse /stern ~assis @jury >hero ; [207:attends] bras_croises /stern', hero=None)
P('C', "207:C'est", duo('hero', 'ines', 1.7, 0, lens=32, v=-.02), ines='tend|tend /nervous ~droit @(.55,.55) >hero', hero='repos /neutral ~droit @(-.25,.55) >ines')
P('C', 208, pres('hero', 1.25, 24, lens=36), hero='joues /nervous >cam', ines=None)
P('C', 209, pres('ines', 1.35, -24, lens=35), ines='pointe|repos /angry @(.55,.55) >hero ; [209:même] index_haut|repos /stern', hero=None)
P('C', 210, va((.5, -1.5, 1.5), (.2, -1.3, 1.45), (-1.3, 1.1, 1.15), 28), hero='repos /neutral @(-.55,.75)->arm >ines ; [210:cognes] victoire /shock ~choc', ines=None)
P('C', '210:Tu#2', pres('hero', 1.3, 40, lens=36), hero='poing|poing /pained ~droit >cam', ines=None)
P('C', '210:Inès', pres('ines', 1.25, -30, lens=36), ines='index_haut|repos /suspicious @(.45,.75) >hero', hero=None)
P('C', '210:refermes-0.3', pres('hero', 1.05, 34, lens=38, av=.16), hero='poing|poing /sad >cam')
P('C', 211, pres('ines', 1.4, -16, lens=35), ines='bras_croises /content >hero ; [211:très] pouce /smile', hero=None)
f.teinte('C', 'hero', [('210:cognes', 'red', 0), ('210:cognes+0.6', 'red', .55), ('210:lève', 'red', .8), ('210:refermes', 'violet', .75), ('E211', 'violet', .8)])


# ---- 22 : la cabine et la guêpe
def cabine(s, f):
    import decor_village_rue as VR, objets as O
    p = VR.cabine(s.sc, f.fps, f.D, 14.0); VR.lumiere_cabine(s.sc); g = O.guepe((.30, -.62, 1.16), 1.35); O.montrer(g, f, ('216:petit', 'E220+0.4')); O.ailes(g, f, '216:petit', '217')
    O.bouger(g, f, [('216:petit', (.75, -.30, 1.70)), ('216:bruit', (.35, -.45, 1.45)), ('216:bzzz', (.24, -.66, 1.13)), ('219', (.24, -.66, 1.13)), ('220', (.17, -.50, 1.15)), ('E220', (.10, -.38, 1.20))]); return {**p, 'guepe_v': (.24, -.66, 1.15), 'volant_v': (0, -.30, 1.10)}


f.decor('F', cabine)
P('F', 212, va((.35, -1.55, 1.75), (.25, -1.35, 1.7), (.0, .55, 1.45), 26), papa='gobelet|gobelet /nervous ~assis @papa >cam')
P('F', '212:il', objet('tele', .62, 176, 14, lens=36, av=.06), papa='gobelet|gobelet /nervous')
P('F', 213, pres('papa', 1.33, 4, lens=34, v=-.04), papa='gobelet|gobelet /nervous >cam')
P('F', 214, pres('papa', 1.23, -10, lens=35, v=-.04), papa='gobelet|gobelet /sad >tele')
P('F', 215, pres('papa', 1.33, 6, lens=34, v=-.04), papa='index_haut|gobelet /neutral >cam ; [215:bon] gobelet|gobelet /nervous')
P('F', 216, pres('papa', 1.18, -4, lens=36, v=-.04), papa='gobelet|gobelet /neutral >cam ; [216:petit] gobelet|gobelet /suspicious >d')
P('F', '216:bzzz-0.4', objet('guepe_v', .55, 6, 14, lens=42, av=.05), papa='gobelet|gobelet /scared >guepe_v')
P('F', 217, va((.62, -1.15, 1.42), (.58, -1.05, 1.42), (.02, .35, 1.42), 30), papa='gobelet|gobelet /scared >guepe_v')
P('F', 218, pres('papa', 1.13, 0, lens=37, v=-.04), papa='gobelet|gobelet /scared >guepe_v')
P('F', 219, objet('guepe_v', .48, -8, 16, lens=44, av=.05), papa='gobelet|gobelet /scared >guepe_v')
P('F', 220, pres('papa', 1.28, 6, lens=34, v=-.04), papa='gobelet|gobelet /scared >guepe_v ; [220:Mon] gobelet|gobelet /stern >cam')
f.jouer()
