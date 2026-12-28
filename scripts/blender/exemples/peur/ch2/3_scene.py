# Chapitre 2 (scènes 5 à 8) : l'appel à la mère, le coiffeur, la boulangerie, le maire. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent)]
import commun as CO
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan; f.groupe('foule', CO.FOULE); f.groupe('file', CO.FOULE[:12])
CIVIL = {'hero': dict(sacoche=False)}


# ---- 5 : la chambre au-dessus de la poste, la mère au téléphone, le père et sa guêpe
def facade(s, f):
    import decor_village as DV
    p = CO.place(s.sc, 'nuit', ((0, '21:10'),), f.fps); DV.lumiere(s.sc, 'nuit'); return p


def chambre(s, f):
    import decor_village_interieurs as VI, json
    p = VI.chambre(s.sc, 'soir'); VI.lumiere(s.sc, 'soir')
    js = f'{s.tmp}/chat.json'; json.dump({'fps': 24, 'duree': f.D, 'marge': 250, 'animaux': [{'nom': 'chat', 'espece': 'chat', 'expr': [[0, 'dort'], [f.t('44:chat') - .1, 'juge'], [f.t('E44'), 'dort']], 'queue': [[0, .3]], 'regard': [[0, -1]], 'couleurs': {'poil': '#f2a04a', 'tache': '#c86a1e'}}]}, open(js, 'w'))
    s.animaux(js, {'chat': (2.02, 1.36, .70)}); s.co('chat').scale = (.62,) * 3; return {**p, 'chat_t': (2.02, 1.36, 1.0)}


def chez_maman(s, f):
    import decor_appart as AP, objets as O
    p = AP.appart(s.sc, None, False, O.vue_ville()); AP.lumiere(s.sc); O.pile_linge((-1.02, 1.30, .765), 7); O.pile_linge((.62, 1.36, .765), 4, 3); return {'table_m': p['table'][1], 'dev': (-.32, 2.12, 0)}


def parking(s, f):
    import decor_village as DV, decor_village_rue as VR, objets as O
    p = VR.parking(s.sc, 'jour', 72); DV.lumiere(s.sc, 'jour'); g = O.guepe((2.45, .35, 1.95), 3.2); O.montrer(g, f, ('48:guêpe-0.2', '49')); O.ailes(g, f, '48:guêpe-0.2', '49')
    O.bouger(g, f, [('48:guêpe-0.2', (2.75, .05, 2.25)), ('48:entre', (2.45, .30, 2.05)), ('48:cabine', (2.38, .75, 1.95)), ('48:lui', (2.55, .20, 2.0)), ('E48', (3.6, -.3, 2.3))]); return p


f.decor('A', facade, places={'poste_f': (7.3, 8.2, 4.4)}, cast=CIVIL)
f.decor('B', chambre, places={'entre': (-1.75, -1.55, 0)}, cast=CIVIL)
f.decor('C', chez_maman)
f.decor('D', parking, places={'fier': (3.9, -1.5, 0)})
P('A', 43, va((4.6, -1.8, 1.7), (4.9, -1.2, 2.3), (7.2, 8.2, 1.9), 28, vise2=(7.3, 8.2, 4.3), fstop=9))
P('B', '43:alors', va((-2.2, -2.3, 1.95), (-1.8, -2.0, 1.85), (.9, .9, .95), 24, fstop=8), hero='repos /tired @entre->milieu >lit')
P('B', '43:appelles', pres('hero', 1.75, -42, lens=32), hero='telephone|repos /neutral +phone| ~assis @lit >g')
P('B', 44, pres('hero', 1.45, -36, lens=34), hero='telephone|paume /sad >cam')
P('B', '44:Un', va((-.05, -.35, 1.55), (.15, -.15, 1.5), (1.92, 1.15, .98), 32), hero='telephone|pointe /think >chat_t')
P('C', 45, pres('maman', 1.8, 4, lens=33, v=-.12), maman='telephone|gobelet /neutral +phone|linge @dev >cam')
P('C', "45:Je", pres('maman', 1.35, -10, lens=36), maman='telephone|index_haut /stern +phone| >cam')
P('B', 46, pres('hero', 1.5, -58, lens=34), hero='telephone|menton /think +phone| >d')
P('C', 47, pres('maman', 1.9, 12, lens=33, v=-.12), maman='telephone|gobelet /neutral +phone|linge >(-.3,1.3,.9)')
P('C', '47:Il', pres('maman', 1.45, -6, lens=35), maman='telephone|repos /tired +phone| >cam ; [47:guêpe] telephone|facepalm /tired')
P('D', 48, va((2.6, -6.2, .55), (2.9, -5.2, .65), (3.9, -1.2, 1.6), 26), papa='bras_croises /stern @fier >cam')
P('D', "48:écharpe", pres('papa', 1.35, -14, v=-.22, lens=33), papa='mains_hanches /stern >d')
P('D', '48:conduit', va((-1.6, -8.6, 1.5), (-.6, -8.4, 1.6), (3.4, .6, 1.9), 24, fstop=9), papa='bras_croises /smug @fier >cam')
P('D', '48:guêpe-0.1', va((3.7, -1.9, 2.05), (3.4, -1.5, 2.05), (2.4, .8, 1.95), 36, fstop=4), papa=None)
P('D', "48:lui-0.1", va((4.6, -7.4, 1.5), (5.0, -7.2, 1.5), (4.0, .2, 1.45), 28), papa='victoire /scared @(2.6,.1)=>seul >cam')
P('C', 49, pres('maman', 1.5, 6, lens=35, v=-.08), maman='telephone|gobelet /think +phone|chaussette >(-.2,1.4,1.0) ; [49:remplacement] telephone|gobelet /neutral >cam')
P('B', 50, pres('hero', 1.35, -40, lens=35), hero='telephone|bouche /tired +phone| >cam')
P('C', 51, pres('maman', 1.35, -8, lens=36), maman='telephone|hausse /think +phone| >cam ; [51:Allez] telephone|index_haut /stern')
P('B', '51:coiffeur', pres('hero', 1.55, -30, lens=34), hero='filme|frotte /think +phone| >g')


# ---- 6 : le coiffeur
def salon(s, f):
    import decor_village_interieurs as VI, objets as O
    p = VI.coiffeur(s.sc); VI.lumiere(s.sc, 'jour'); c = O.cheveu((.10, -.42, 1.95)); O.montrer(c, f, ('56:Un-0.1', '56:range')); O.bouger(c, f, [('56:Un-0.1', (.02, -.42, 1.98)), ('56:Un+0.45', (.12, -.42, 1.80)), ('56:seul', (.02, -.42, 1.62)), ('56:range', (.12, -.42, 1.40))]); O.bouger(c, f, [('56:Un-0.1', (0, -20, 0)), ('56:Un+0.45', (0, 25, 20)), ('56:seul', (0, -25, -10)), ('56:range', (0, 20, 10))], quoi='rotation_euler')
    return {**p, 'tiroir': (-1.5, .6, .95)}


def devant_salon(s, f):
    import decor_village as DV, objets as O
    p = CO.place(s.sc, 'jour', ((0, '11:10'),), f.fps); DV.lumiere(s.sc, 'jour'); O.rideau_fer(f, -8.3, 8.0, ('59:Au-0.1', '59:Au+0.35')); return p


f.decor('E', salon, places={'cote': (.72, .52, 0)}, cast=CIVIL)
f.decor('F', devant_salon, places={'coif_d': (-8.35, 7.25, 0), 'toi_d': (-6.75, 6.75, 0), 'marche0': (-5.6, 4.9, 0), 'marche1': (-3.4, 4.3, 0), 'enseigne': (-10.1, 8.2, 3.0)})
P('E', 52, va((1.7, -2.4, 1.75), (1.2, -2.2, 1.65), (-.1, .7, 1.25), 25, fstop=8), hero='repos /neutral ~assis @fauteuil >cam', coiffeur='gobelet|gobelet /nervous +peigne|ciseaux @cote >hero')
P('E', '52:Ses', pres('coiffeur', 1.35, 14, lens=36, v=-.10), coiffeur='bouche|repos /scared +ciseaux|peigne >hero', hero='repos /nervous >d', secousse=[.05, 1.6, 2])
P('E', 53, duo('hero', 'coiffeur', 1.75, -4, lens=32, v=.02), coiffeur='gobelet|gobelet /nervous +peigne|ciseaux >cam', hero='repos /neutral >cam')
P('E', 54, pres('hero', 1.35, 8, lens=35), hero='menton|repos /think >d')
P('E', 55, pres('coiffeur', 1.6, 0, lens=33, v=.04), coiffeur='bras_haut|repos /scared +peigne| ~choc >cam ; [55:jamais] bras_haut|supplie /cry_open')
P('E', 56, va((-.7, -2.4, 1.5), (-.5, -2.2, 1.5), (.30, .3, 1.42), 30), coiffeur='tend|gobelet /nervous +ciseaux|peigne ~penche >hero', hero='repos /tired >cam')
P('E', '56:Un-0.1', fixe((.05, -1.12, 1.70), (.05, -.42, 1.66), 40, fstop=2.8), hero='repos /neutral >(0,-.42,1.6)', coiffeur='mains_bouche /shock >hero')
P('E', '56:range', pres('coiffeur', 1.3, -8, lens=36, v=-.12), coiffeur='gobelet|gobelet /relief +|soie >(.1,.3,1.0)')
P('E', 57, duo('coiffeur', 'hero', 1.45, 10, lens=35, v=.05), coiffeur='bouche|repos /suspicious +- >hero', hero='repos /neutral >cam')
P('E', 58, pres('hero', 1.3, -8, lens=36), hero='hausse /stern >cam')
P('E', 59, pres('coiffeur', 1.6, 0, lens=34), coiffeur='supplie /scared ~choc >cam')
P('F', '59:Au-0.1', va((-7.0, 3.1, 1.7), (-7.1, 3.4, 1.65), (-7.9, 7.6, 1.45), 30), coiffeur='bras_haut /scared @coif_d >hero ; [59:Au+0.5] hanche|frotte /nervous >dos', hero='repos /shock @toi_d >coiffeur')
P('F', 60, pres('hero', 1.75, 6, lens=33), hero='repos|index_haut /think @marche0->marche1 >cam ; [60:Alors] v|repos /think')
P('F', '60:il', va((-1.8, -1.6, 1.6), (-2.2, -.9, 1.6), (-3.6, 4.6, 1.35), 28), hero='bras_croises /suspicious @marche1 >cam', coiffeur='mains_bouche /nervous @(-6.9,6.9) >hero')


# ---- 7 : la farine, Sandrine et Tom
def boulangerie(s, f):
    import decor_village_interieurs as VI, objets as O
    p = VI.boulangerie(s.sc); VI.lumiere(s.sc, 'jour'); O.dessin('pl', (-1.25, 2.62, 1.20), .52, (90, 0, 0), 'plateau')
    b = O.billet('b50', (-.62, 1.80, 1.12), (18, 0, 6), .24); O.montrer(b, f, ('64:rendre', '67')); A, B = (-.62, 1.78, 1.14), (-.70, 2.72, 1.14)
    O.bouger(b, f, [('64:rendre', (-.62, 1.60, 1.25)), ('E64', A), ('66', A), ('66:si', B), ('66:Enfin', B), ('66:non', A), ('66:C\'est', A), ('66:vous', B), ('66:je', B), ('66:rends', A), ('E66', B)])
    c = O.croissant3d((0, 0, -3), 1.5); O.montrer(c, f, ('79:croissant-0.35', '83')); O.saute(c, f, [('79:croissant-0.3', (-.42, -1.62, 1.12)), ('E79', (-.36, -1.72, .07))], .9, (0, 60, 40)); return {**p, 'cr': (-.38, -1.68, .55)}


FILE = [(2.98 - .16 * (i % 2), -3.35 + .47 * i, 0) for i in range(12)]
f.decor('G', boulangerie, places={'filea': FILE, 'toi': (-.62, 1.15, 0), 'toi2': (.95, 1.25, 0), 'tom_c': (-.02, 3.22, .02), 'sand': (-.75, 3.25, .02), 'tom_d': (1.95, 2.35, 0), 'four_v': (-2.2, .0, 1.3), 'panier': (-1.25, 2.6, 1.15), 'entree': (0, -3.0, 0), 'vas1': (-.05, -.6, 0), 'vas2': (-1.30, 1.35, 0), 'vas3': (-.42, -1.75, 0), 'tom_p': (-.35, .35, 0), 'tom_q': (1.15, 1.75, 0), 'porte_v': (.05, -2.95, 0)})
PEUR = ['joues /shock >hero', 'mains_bouche /scared >hero', 'repos /scared >hero', 'coeur /nervous >hero', 'supplie /scared >hero', 'bras_croises /nervous >hero']
P('F', 61, va((-3.2, -2.0, 1.6), (-3.5, -1.4, 1.55), (-5.6, 3.6, 1.3), 30), hero='repos|gobelet /think +|pour_lui_farine @(-3.0,3.6)->(-5.4,3.9) >(-5.5,3.2,1.0)', coiffeur=None)
P('F', '61:pleine', pres('hero', 1.35, 0, lens=36, v=-.16), hero='bouche|gobelet /shock @(-5.4,3.9) >(-5.2,3.0,1.0) ; [61:alors] repos|gobelet /think >g')
P('F', "61:d'où", va((-7.0, 1.6, 1.6), (-7.4, 2.2, 1.7), (-10.0, 8.2, 1.7), 28, vise2=(-10.1, 8.2, 2.7), fstop=8), hero='repos|gobelet /smile @(-7.9,4.4)->(-9.2,6.3) >dos')
P('G', 62, va((-1.9, 3.35, 1.85), (-1.5, 3.2, 1.75), (1.2, -2.2, 1.1), 24, fstop=9), file=[x + ' @filea' for x in PEUR], hero='repos /nervous @entree->(-.35,-.2) >cam', sandrine=None, tom=None)
P('G', '62:contre', va((.3, .9, 1.5), (.2, .1, 1.5), (3.0, -1.4, 1.35), 28), hero=None)
P('G', '62:Derrière', pres('sandrine', 1.75, 22, lens=34, v=-.12), sandrine='gobelet|gobelet /scared +plateau| @sand >toi', hero=None)
P('G', 63, pres('sandrine', 1.45, 14, lens=36, v=-.10), sandrine='gobelet|gobelet /scared +plateau| >toi ; [63:Vous] pointe|repos /cry_open +- >four_v')
P('G', 64, pres('hero', 1.5, 158, lens=34, v=-.10), hero='repos|paume /smile @toi >sandrine ; [64:rendre] tend|repos /smile')
P('G', 65, pres('sandrine', 1.35, 20, lens=36), sandrine='mains_bouche /scared +- >(-.6,1.9,1.1) ; [65:ça] supplie /cry_open >hero')
P('G', 66, duo('hero', 'sandrine', 2.0, 74, lens=30, v=-.10), hero='tend|repos /nervous >sandrine ; [66:C\'est] tend|paume /shock', sandrine='repos|tend /scared >hero')
P('G', 67, va((.25, .95, 1.5), (.15, 1.15, 1.45), (-.10, 3.2, 1.25), 34), tom='repos /think @tom_c >hero', hero=None, sandrine='mains_bouche /shock @(-1.05,3.25,.02) >tom')
P('G', 68, duo('tom', 'sandrine', 1.55, 10, lens=33, v=.0), sandrine='tend|repos /shock @(-.75,3.25,.02) >tom', tom='repos /pained >hero')
P('G', 69, pres('hero', 1.3, 196, lens=35), hero='menton|repos /think ~penche @toi2 >tom_d', sandrine=None, tom=None)
P('G', 70, pres('tom', 1.25, -20, lens=36), tom='paume|repos /neutral @tom_d >hero ; [70:ours] victoire /shock')
P('G', '70:Avec', pres('tom', .95, -26, lens=40), tom='index_haut|repos /suspicious >hero')
P('G', 71, pres('hero', 1.5, 200, lens=34, v=-.12), hero='hausse /nervous ~droit >tom ; [71:finir] frotte|repos /tired')
P('G', 72, pres('tom', 1.1, -18, lens=37), tom='repos /sad >hero')
P('G', 73, duo('hero', 'tom', 1.9, 250, lens=32, v=-.10), hero='repos /smile_closed >tom', tom='gobelet|repos /smile +croissant| >hero')
P('G', '73:regarde', pres('tom', 1.15, -10, lens=37), tom='gobelet|repos /smile >cam')

# ---- 8 : le maire
P('G', 74, va((.5, 1.9, 1.7), (.4, 1.5, 1.65), (.1, -3.0, 1.35), 28), vasseur='repos /smile @(.05,-3.45)->(.02,-1.5) >cam', file=['coeur /relief_open @filea >vasseur', 'victoire /smile >vasseur', 'repos /relief >vasseur', 'coucou /grin >vasseur'], hero=None, tom=None, sandrine=None)
P('G', "74:c'est", pres('vasseur', 1.75, 172, lens=34), vasseur='salut|repos /grin @vas1 >(2.6,-1.0,1.5)')
P('G', 75, va((2.0, -1.2, 1.35), (1.7, -.9, 1.35), (-.35, .3, 1.30), 27), vasseur='repos|tend /neutral @vas1->(-.75,.55) >panier', tom='repos /neutral @tom_p >vasseur ; [75:passer-0.2] victoire /shock ~choc @(-.35,.35)=>(.55,.75) >vasseur')
P('G', "75:il#1", pres('tom', 1.25, 160, lens=35), tom='frotte|repos /angry @(.55,.75) >vasseur')
P('G', '75:prend', pres('vasseur', 1.5, 28, lens=34, v=-.16), vasseur='tend|repos /smug @vas2 >panier ; [75:croissant] gobelet|repos /smug +gros_croissant| >cam')
P('G', 76, duo('hero', 'tom', 1.75, 200, lens=33, v=-.05), hero='bouche|repos /suspicious ~penche @(.98,1.35) >tom', tom='repos /neutral @(1.75,1.85) >hero')
P('G', 77, pres('tom', 1.2, 176, lens=36), tom='gobelet|repos /neutral +croissant| >hero ; [77:sauvé] gobelet|pointe /think ; [77:pardon] gobelet|hausse /neutral')
P('G', 78, pres('hero', 1.35, 188, lens=36), hero='menton|repos /think ~droit >tom')
P('G', '78:Lui', va((.9, .3, 1.5), (.75, -.1, 1.5), (0, -3.1, 1.2), 30), vasseur='gobelet|repos /neutral +gros_croissant| ~choc @porte_v >dos', secousse=[.12, .4, 10], hero=None, tom=None)
P('G', 79, pres('vasseur', 1.7, 176, lens=34), vasseur='gobelet|salut /grin +gros_croissant| ~droit @vas3 >cam ; [79:tête] gobelet|repos /shock')
P('G', '79:croissant-0.3', objet('cr', 1.35, 168, 4, lens=36, av=.20), vasseur=None)
P('G', 80, pres('vasseur', 1.05, 180, lens=40), vasseur='repos /nervous +- @vas3 >cam')
P('G', 81, pres('hero', 1.4, 12, lens=35), hero='repos /neutral @toi2 >cam', tom='repos /think @tom_q >hero')
P('G', 82, pres('vasseur', 1.4, 184, lens=36, v=-.10), vasseur='v|index_haut /nervous >(-.6,-.9,1.1)')
P('G', '82:Venez', pres('vasseur', 1.25, 176, lens=37), vasseur='repos|index_haut /stern >cam')
P('G', '82:Tout', va((1.1, 1.0, 1.55), (1.0, .8, 1.55), (.1, -3.0, 1.35), 30), vasseur='repos /suspicious @vas3->porte_v >cam', hero=None, tom=None)
f.jouer()
