# Chapitre 5 (scènes 14 à 17) : ta place est prise, page trois, chez Adrien. Voir scripts/blender/mise_en_scene.py.
import math
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import lieux as L
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan
PORTE = -102


def nuit(s, f): return L.chez_toi(s, f, heure='soir', bureau=False)


f.decor('F', nuit, cast={'hero': dict(pyjama=True)})
# ---- 14 : le quiz sans toi
P('F', 121, va((2.4, -1.9, 1.95), (2.2, -1.75, 1.92), (-.2, .3, 1.15), 23, fstop=9), hero='repos /calm ~assis @a_n >cam')
P('F', '121:Un', pres('hero', 1.55, 10, lens=34), hero='repos /think ~droit @(-1.05,1.75) >(3,.8,1.5)')
P('F', '121:bouchons', pres('hero', 1.35, 0, lens=35), hero='oreille /stern >cam')


def cafe(s, f):
    import objets as O
    p = L.cafe(s, f, heure='soir', barres=12); h = p['horloge']; h.regler([('121', '19:19'), ('126:garçon-0.1', '19:19'), ('126:garçon', '19:20')], f); x, y = 2.35 - .98, 1.60
    D_ = (x - .26, y, .93); v = O.veste(D_, -14); O.montrer(v, f, ('121', '122:veste'), ('123', '126:garçon')); v2 = O.veste(D_, -52, nom='veste2'); O.montrer(v2, f, ('122:veste', '123')); return {**p, 'ves': (x - .22, y, 1.12), 'tab': (2.35, 1.55, 1.05)}


f.decor('A', cafe, cast={'malo': dict(cle=None)})
f.groupe('salle', ['h02', 'h05', 'h06', 'h08', 'h10'])
P('A', '121:Alors', va((-2.9, -1.6, 1.85), (-2.6, -1.5, 1.82), (.3, .6, 1.40), 24, fstop=9), hero='repos|gobelet /smile +-|verre ~droit @(-.9,-.55)->(.45,.55) >jade', malo='repos /laugh ~assis @a_e >jade', jade='coeur|repos /laugh ~assis @a_n >malo', h05='repos /smile ~assis @a_t3_e >hero')
P('A', 122, va((.55, -.35, 1.72), (.75, -.20, 1.68), (2.30, 1.75, 1.28), 29), hero=None, malo='repos /grin >jade', jade='clap_a|clap_b /laugh >malo', h05=None)
P('A', '122:veste', objet('ves', 1.75, -52, 4, lens=38, av=.12), malo=None, jade=None)
P('A', 123, pres('hero', 1.40, -24, lens=35), hero='repos|gobelet /think +-|verre @(1.05,.75) >d')
P('A', 124, pres('jade', 1.45, -10, lens=34), jade='joues /nervous >hero', hero=None)
P('A', '124:Mais', va((.80, -.55, 1.66), (.92, -.42, 1.64), (2.30, 1.75, 1.30), 28), jade='repos|tend /smile >hero', malo='repos /smile >hor')
P('A', 125, pres('malo', 1.40, -24, lens=35), malo='index_haut|repos /smile >hor', jade=None)
P('A', '125:Jamais', objet('hor', 1.30, 0, -4, lens=38, av=.10), malo=None)
P('A', 126, objet('hor', 1.05, 0, -4, lens=40, av=.05))
P('A', '126:garçon', va((.65, 1.2, 1.70), (.45, .95, 1.68), (0, -2.9, 1.42), 28), adrien='bras_haut|repos /shock @(0,-2.75)=>(.05,-1.35) >cam')
P('A', 127, pres('adrien', 1.65, 176, lens=32), adrien='hanche|repos /tired ~penche @(.05,-1.30) >cam')
P('A', '127:canard', pres('adrien', 1.40, 184, lens=34), adrien='pointe|hausse /nervous ~droit >cam')
P('A', 128, pres('malo', 1.45, -24, lens=34), malo='pointe|coeur /laugh >adrien', adrien=None)
P('A', '128:immeuble', va((.80, -.45, 1.62), (.90, -.32, 1.60), (2.30, 1.75, 1.28), 28), malo='coeur /laugh ~assis >jade', jade='joues /laugh >malo')
P('A', 129, pres('adrien', 1.50, 180, lens=33), adrien='bras_haut|bras_haut /triste >cam', malo=None, jade=None)
P('A', 130, va((.20, -3.0, 2.05), (.15, -2.85, 2.00), (.05, 1.2, 1.22), 19, fstop=9), adrien='hausse /smile @(-.75,-.05) >karim', hero='repos|gobelet /calm +-|verre @(.75,.35) >cam', malo='coeur /laugh ~assis @a_e >adrien', jade='joues /laugh ~assis @a_n >adrien', karim='pointe|repos /laugh ~assis @a_k_e >adrien', h06='coeur /laugh ~assis @a_k_o >adrien')
P('A', '130:Tu', va((.75, -1.55, 1.70), (.75, -1.05, 1.68), (.75, .55, 1.56), 33), hero='repos|gobelet /think +-|verre >cam', adrien=None, karim=None, h06=None, malo=None, jade=None)
P('A', "130:C'est", pres('hero', 1.15, 0, lens=38), hero='repos|gobelet /triste +-|verre >cam')
P('A', 131, pres('karim', 1.55, 24, lens=33), karim='gobelet|repos /grin +moutarde|- >cam', hero=None, h06='repos /grin ~assis @a_k_o >karim')
P('A', 132, pres('adrien', 1.40, 8, lens=35), adrien='gobelet|gobelet /grin +cuillere|moutarde @(-.55,-.35) >cam', karim=None, h06=None)
P('A', 133, pres('adrien', 1.40, 2, lens=35), adrien='bouche|gobelet /pained +cuillere|moutarde >cam')
P('A', '133:monde', va((.2, -2.75, 1.60), (.1, -2.6, 1.58), (-.45, .3, 1.55), 23, fstop=9), adrien='bras_haut|bras_haut /laugh +moutarde|- >cam', karim='bras_haut|bras_haut /shock ~droit @(-1.75,.30) >adrien', h02='clap_a|clap_b /laugh @(-2.45,.75) >adrien', malo='victoire /laugh ~saute @(.35,.45) >adrien', jade='clap_a|clap_b /laugh ~droit @(1.10,.75) >adrien', h10='bras_haut|bras_haut /laugh @(-1.15,1.05) >adrien')
P('A', '133:Puis', pres('adrien', 1.60, 10, v=-.10, lens=32), adrien='hanche|hanche /think +- >cam', karim=None, h02=None, malo=None, jade=None, h10=None)
P('A', 134, pres('adrien', 1.45, 4, lens=34), adrien='hausse /triste >cam')
P('A', 135, pres('malo', 1.50, -10, lens=34), malo='coeur|repos /laugh ~droit @(.45,-.20) >adrien', adrien=None)
P('A', '135:ficelle', pres('malo', 1.60, -4, v=-.32, lens=33), malo='repos|gobelet /grin +-|cle_b >cam')
P('A', '135:bleue', pres('malo', 1.15, 4, h=-.30, v=-.62, lens=36), malo='repos|gobelet /smile >adrien')


def crochets(s, f):
    p = L.chez_toi(s, f, heure='soir'); return p


f.decor('H', crochets)
P('H', '135:tienne', objet('crochets', 1.05, -90, 3, lens=38, av=.16))
P('A', 136, va((.10, -2.75, 1.70), (.12, -2.55, 1.68), (.15, -.3, 1.44), 28), adrien='repos /laugh @(-.45,-.35) >hero', hero='repos|gobelet /triste +-|verre @(.85,-.30) >adrien', malo=None)
P('A', "136:C'est", pres('adrien', 1.35, 10, lens=35), adrien='repos /shock >hero', hero=None)
P('A', 137, pres('adrien', 1.25, 6, lens=36), adrien='salut|repos /nervous >hero')


def boutique(s, f):
    import objets as O
    p = L.boutique(s, f, 'soir', pendule='20:00', calendrier=True); e = O.etiquette_adrien()
    for i, c in enumerate((None,) * 5): O.bocal_plein(c, (-.80 + .29 * i, .98, .99), .80, 0, e)
    p['horloge'].mettre('18:12'); c = (.62, -.52, 1.60); w = (.62, .40, 1.44); t = L.ecran('p3', O.page_trois(True), .62, .806, w, c, .5); O.montrer(t, f, ('142', '142:vient')); return {**p, 'boc5': (-.22, .98, 1.14), 'boc2': (-.22, .84, 1.12), 'p3': w, 'p3c': c}


f.decor('B', boutique, cast={'hero': {}})
# ---- 15 : page trois
P('B', 138, va((-1.0, -2.45, 1.75), (-.8, -1.7, 1.70), (-.20, 1.0, 1.32), 27, fstop=8), hero='repos /pained @(.95,-2.1)=>(.55,-.10) >boc5', dame='repos /calm @derr_g >hero')
P('B', '138:tes', va((-.95, .02, 1.42), (-.35, .02, 1.40), (-.22, .98, 1.17), 31), hero=None, dame=None)
P('B', '138:Adrien', objet((-.22, .86, 1.13), .56, 0, 4, lens=42, av=.06))
P('B', 139, pres('hero', 1.45, 188, lens=34), hero='gobelet|gobelet /shock +bocal_v|bocal_v @client >dame')
P('B', 140, pres('dame', 1.55, -8, lens=33), dame='repos|gobelet /calm +-|cahier @derr_d >hero', hero=None)
P('B', '140:garder', pres('dame', 1.35, 6, lens=35), dame='index_haut|gobelet /smile +-|cahier >hero')
P('B', '140:Vous', va((1.10, .10, 1.66), (1.02, .22, 1.64), (.80, 1.86, 1.42), 31), dame='repos|gobelet /smug +-|cahier >hero')
P('B', 141, pres('hero', 1.35, 176, lens=35), hero='coeur|repos /triste +- @client >dame', dame=None)
P('B', "141:C'est", pres('hero', 1.20, 184, lens=36), hero='supplie /nervous >dame')
P('B', 142, fixe('p3c', 'p3', 40), hero=None)
P('B', '142:vient', pres('dame', 1.40, -6, lens=35), dame='index_haut|repos /calm +- @derr >hero')
P('B', '142:souffle', objet('boc5', 1.15, 14, 12, lens=30, av=.10), dame=None)
P('B', '142:rendez', pres('dame', 1.30, 8, lens=36), dame='repos|tend /calm >hero')
P('B', 143, pres('hero', 1.35, 180, lens=35), hero='repos /nervous @client >dame', dame=None)
P('B', 144, pres('dame', 1.25, 0, lens=36), dame='repos /stern >hero', hero=None)
P('B', '144:trente', objet('calendrier', 1.35, -90, 4, lens=36, av=.14), dame=None)
P('B', '144:vingt', objet('pendule', 1.55, 180, -4, lens=36, av=.14))


def palier(s, f):
    import objets as O
    p = L.palier(s, f, 'nuit', avec_armoire=False, rayure=True); A = p['adrien']; z = math.degrees(A.rotation_euler.z); x0, y0, z0 = A.location; k = 'rotation_euler'
    N = [(f'145:cogne+{.09 * i:.2f}', (x0 + (.018 if i % 2 else 0), y0, z0)) for i in range(7)] + [('E145', (x0, y0, z0)), ('148', (x0, y0, z0))] + [(f'148:tour+{.10 * i:.2f}', (x0 + (.012 if i % 2 else 0), y0, z0)) for i in range(7)] + [('E148', (x0, y0, z0))]; O.bouger(A, f, [('145', (x0, y0, z0))] + N, 'LINEAR')
    K = [('145', 0), ('149:ouvre-0.35', 0), ('149:ouvre+0.12', PORTE), ('E149', PORTE), ('163', 0)]
    for a, b in (('163:sonnes', '163:dit'), ('163:dit', '163:réponds')): K += [(a, PORTE * .30), (a + '+0.16', PORTE * .85), (b + '-0.04', PORTE * .85)]   # la porte s'ouvre à chaque plan, « non »
    K += [('163:réponds', PORTE * .6), ('163:réponds+0.25', 0)]
    O.bouger(A, f, [(t, (0, 0, z + d)) for t, d in K], 'LINEAR', k); return {**p, 'dev': (1.35, -.10, 0), 'm_h': (.98, 1.50, .60), 'm_m': (.98, 2.20, .60)}


f.decor('C', palier, cast={'adrien': dict(pansements=True)})
# ---- 16 : la porte d'en face
P('C', 145, va((-1.35, -1.85, 1.80), (-1.0, -1.75, 1.78), (1.9, .0, 1.50), 27, fstop=8), hero='repos /calm @(-.35,-.75)->(1.35,-.45) >oeil13')
P('C', '145:sonnes', pres('hero', 1.45, -30, lens=34), hero='repos|tend /stern @(1.80,-.45) >d')
P('C', '145:cogne', objet((2.55, 0, 1.45), 1.45, -88, 4, lens=30, av=.10), hero=None, secousse=[.0, .5, 10])
P('C', 146, va((1.05, -1.65, 1.70), (1.15, -1.50, 1.68), (2.15, .05, 1.55), 32), hero='oreille|repos /shock @(2.05,-.12) >(2.7,0,1.6)')
P('C', '146:cherche', objet('oeil13', 1.05, -90, 2, lens=42, av=.10), hero=None)
P('C', 147, va((.95, -1.35, 1.66), (1.05, -1.25, 1.65), (2.05, -.10, 1.55), 35), hero='repos|hausse /think @(2.00,-.15) >oeil13')
P('C', 148, objet((2.55, .10, 1.40), 1.30, -86, 3, lens=32, av=.12), hero=None)
P('C', '148:avant', va((.55, -1.45, 1.70), (.68, -1.38, 1.70), (2.05, -.25, 1.56), 32), hero='menton /triste @(1.75,-.42) >d')
P('C', '149', va((1.0, -1.7, 1.66), (1.1, -1.55, 1.65), (2.1, -.05, 1.52), 31), hero='repos /think @(1.75,-.30) >oeil13')
P('C', '149:ouvre', va((.05, -.50, 1.70), (.25, -.42, 1.69), (2.45, .02, 1.52), 32), adrien='gobelet|repos /triste +cle_beurre|- @(2.32,-.05) >hero', hero=None)


def chez_lui(s, f):
    p = L.chez_adrien(s, f, heure='soir', desordre=True); return {**p, 'ch': (.62, -.55, .75), 'tb2': (1.05, -.55, .92)}


f.decor('D', chez_lui, cast={'adrien': dict(pansements=True)})
# ---- 17 : une chaise, une assiette, un verre
P('D', 150, va((.55, -2.5, 1.70), (.70, -2.35, 1.66), (1.10, -.5, .92), 30))
P('D', '150:milieu', va((1.8, -2.55, 1.55), (1.45, -2.35, 1.60), (.15, 1.1, 1.38), 22, fstop=9), hero='repos /shock @(-1.35,-.45)->(-.70,-.15) >arm', adrien='repos /nervous @(-1.95,-.70) >hero')
P('D', 151, pres('hero', 1.50, 12, lens=33), hero='tend|repos /shock @(-.55,.25) >arm', adrien=None)
P('D', 152, pres('adrien', 1.45, 0, lens=34), adrien='gobelet|gobelet /smile @(-1.60,-.40) >cam', hero=None)
P('D', '152:démonté', pres('adrien', 1.25, 8, lens=36), adrien='repos|hausse /smile_closed >hero')
P('D', 153, va((.10, -2.35, 1.60), (.18, -2.2, 1.58), (.75, -.4, 1.36), 30), hero='repos /think ~assis @a_c >adrien', adrien=None)
P('D', 154, va((2.35, -2.2, 1.70), (2.2, -2.15, 1.68), (-.4, -.3, 1.28), 25, fstop=8), hero='repos /calm >adrien', adrien='repos /triste @(-1.15,-.30) >hero')
P('D', '154:Il#1', va((.6, -2.3, 1.70), (.3, -2.2, 1.70), (-1.75, -.1, 1.42), 27), hero=None, adrien='repos /triste @(-1.15,-.30)->(-2.15,-.10) >dos')
P('D', "154:l'œilleton", va((-1.55, .95, 1.74), (-1.70, .82, 1.75), (-3.05, -.18, 1.68), 31), adrien='repos|pointe /triste @(-2.55,-.45) >d', hero=None)
P('D', 155, pres('adrien', 1.40, 34, lens=35), adrien='repos /triste @(-2.35,-.30) >oeil')


def judas(s, f):
    import decor_defauts_lieux as DL
    p = L.palier(s, f, 'nuit', avec_armoire=False, rayure=True); DL.judas((2.52, -.02, 1.80), (-1.05, .25, 1.28)); return {**p, 'm_h': (.98, 1.50, .60), 'm_m': (.98, 2.20, .60), 'c': (2.52, -.02, 1.80), 'v': (-1.05, .25, 1.28)}


f.decor('G', judas, cast={'hero': {}, 'malo': dict(pyjama=True)})
P('G', '155:rire', fixe('c', 'v', 20), hero='gobelet|coeur /laugh +as_crepes|- @(-1.25,-.30) >malo', malo='coeur /laugh @(-1.05,.62) >hero')
P('D', '155:Moi', pres('adrien', 1.30, 28, lens=36), adrien='coeur|repos /triste >cam')
P('D', "155:J'ai", pres('hero', 1.45, -30, lens=34), hero='repos /triste ~assis @a_c >adrien', adrien=None)
P('D', 156, pres('adrien', 1.35, 22, lens=35), adrien='oreille|repos /think @(-2.05,-.40) >cam', hero=None)
P('D', '156:sort', pres('adrien', 1.35, 10, lens=35), adrien='gobelet|repos /calm +liasse50|- >cam')
P('D', '156:essayé', pres('adrien', 1.30, 16, lens=35), adrien='repos|gobelet /smile +-|bocal_retard >cam')
f.decor('K', lambda s, f: L.cafe(s, f, heure='soir', barres=12), cast={'malo': dict(cle=None)})
P('K', '156:premier', va((.65, 1.2, 1.70), (.45, .95, 1.68), (0, -2.9, 1.42), 28), adrien='bras_haut|repos /tired @(0,-2.75)=>(.05,-1.45) >cam')
P('K', '156:demandé', va((-1.35, -2.2, 1.66), (-1.2, -2.05, 1.65), (.35, -.4, 1.45), 28), adrien='coeur|repos /shock @(-.25,-.65) >malo', malo='tend|salut /grin @(.95,-.35) >adrien')
P('K', '156:appelais', pres('adrien', 1.30, -10, lens=36), adrien='coeur|repos /smile >cam', malo=None)
P('D', 157, pres('hero', 1.40, -6, lens=35), hero='repos /triste ~assis @a_c >tb2', adrien=None)
P('D', 158, va((-.55, -2.4, 1.66), (-.45, -2.25, 1.65), (-.30, -.4, 1.46), 27), hero='tend|repos /nervous ~droit @(.35,-.75) >adrien', adrien='repos /triste +-|- @(-1.10,-.45) >hero')
P('D', '158:Avant', pres('hero', 1.35, 12, lens=35), hero='index_haut|repos /stern >adrien', adrien=None)
P('D', 159, pres('adrien', 1.40, -10, lens=35), adrien='tend|repos /triste @(-1.10,-.45) >ch', hero=None)
P('D', '160', va((.35, -2.25, 1.60), (.45, -1.95, 1.50), (1.05, -.5, .90), 32), adrien=None)
P('D', 161, pres('adrien', 1.35, -6, lens=35), adrien='bras_croises /stern >hero')
P('D', 162, pres('hero', 1.30, 10, lens=36), hero='repos /smile_closed @(.35,-.75) >adrien', adrien=None)
P('C', 163, va((-.35, -1.55, 1.72), (-.15, -1.48, 1.71), (1.9, -.1, 1.52), 29), hero='repos /dazed @(1.25,-.30) >cam', adrien=None)
P('C', '163:sonnes', va((.05, -1.85, 1.70), (.15, -1.75, 1.70), (1.85, -.10, 1.50), 28), hero='tend|repos /calm @(1.12,-.02) >d', adrien='index_haut|repos /stern +-|- @(2.30,-.05) >hero')
P('C', '163:dit', va((.95, -1.45, 1.70), (1.02, -1.38, 1.70), (2.30, -.06, 1.60), 34), adrien='index_haut|repos /angry >hero', hero=None)
P('C', '163:réponds', pres('hero', 1.35, 20, lens=35), hero='repos /smile_closed @(1.25,-.35) >adrien', adrien=None)
P('C', "163:d'accord", pres('hero', 1.20, 6, lens=36), hero='repos /dazed >cam')
f.jouer()
