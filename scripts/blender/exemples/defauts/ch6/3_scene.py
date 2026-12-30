# Chapitre 6 (scènes 18 à 21) : le conseil de guerre, le pari, la porte d'Adrien, le premier « non ». Voir scripts/blender/mise_en_scene.py.
import math
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import lieux as L
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan
PLAN = (.62, -.12, .975)


def chez_toi(s, f):
    import objets as O
    p = L.chez_toi(s, f, heure='soir', bureau=False); c = O.decalque('ctr', O.page_trois(), .30, .39, (.30, -.10, .966), (0, 0, 12), .2); O.montrer(c, f, ('166', 'E177'), ('183', 'E189+1'))
    for k, a, b in ((1, '179', '179:boutique'), (2, '179:boutique', '180:perdu'), (3, '180:perdu', 'E183')): d = O.decalque(f'plan{k}', O.plan_dessin(k), .54, .36, PLAN, (0, 0, -3), .22); O.montrer(d, f, (a, b))
    b = O.boite_camion((.98, -.10, .972), 1.15, -5); O.montrer(b, f, ('184', 'E189+1')); return {**p, 'plan': PLAN, 'boi': (.98, -.10, 1.05), 'con': (.30, -.10, .98)}


f.decor('A', chez_toi, cast={'malo': dict(cle=None)})
# ---- 18 : Malo arrive en cinq minutes
P('A', 164, pres('hero', 1.45, 12, lens=34), hero='telephone|repos /nervous +tel|- @(.10,.95) >cam')
P('A', '164:Il', va((-.55, -1.7, 1.80), (-.35, -1.6, 1.78), (1.95, .6, 1.35), 27, fstop=9), hero=None, malo='hanche|repos /tired @(3.05,.80)=>(1.75,.45) >hero', jade='coeur|repos /tired @(3.55,.95)=>(2.45,.85) >hero')
P('A', '164:sans', pres('malo', 1.50, -10, lens=34), malo='hausse /laugh ~penche >cam', hero=None, jade=None)
P('A', 165, pres('malo', 1.35, -16, lens=35), malo='coeur|repos /nervous ~droit >hero')
P('A', 166, pres('hero', 1.45, 14, lens=34), hero='index_haut|gobelet /stern +-|contrat @(.10,.95) >malo', malo=None)
P('A', '166:lui', pres('hero', 1.30, 6, lens=36), hero='index_haut|gobelet /triste >cam')
P('A', 167, va((1.25, -1.85, 1.55), (1.32, -1.72, 1.53), (1.55, .1, 1.32), 32), jade='menton|repos /think ~assis @a_e >hero', hero=None)
P('A', 168, pres('malo', 1.45, -6, lens=34), malo='index_haut|repos /grin ~assis @a_n >hero', jade=None)
P('A', '168:perd', pres('malo', 1.35, 0, lens=35), malo='v|repos /laugh >hero')
P('A', "168:l'adore", pres('malo', 1.25, 6, lens=36), malo='index_haut|coeur /smile >cam')
P('A', 169, va((.55, -2.75, 1.80), (.55, -2.55, 1.76), (.55, .3, 1.26), 26), malo='index_haut|repos /shock >hero', hero='repos /triste ~assis @a_o >malo', jade='repos /triste ~assis @a_e >malo')
P('A', 170, pres('hero', 1.45, 20, lens=34), hero='repos /triste >d', malo=None, jade=None)
P('A', '170:riiez', objet('crochets', 1.15, -90, 3, lens=38, av=.12))
P('A', 171, pres('malo', 1.45, -4, lens=34), malo='repos|tend /nervous >d', hero=None)
P('A', 172, pres('hero', 1.35, 16, lens=35), hero='repos /triste >malo', malo=None)
P('A', 173, pres('malo', 1.35, 0, lens=35), malo='repos /triste ~fatigue @(.55,.85) >(.55,0,.2)', hero=None)
P('A', 174, pres('hero', 1.25, 10, lens=36), hero='repos /smile >malo', malo=None)
P('A', 175, va((1.05, -1.95, 1.62), (1.12, -1.80, 1.60), (1.35, .1, 1.24), 32), hero='menton|repos /tired +- >jade', jade='tend|gobelet /think +-|contrat ~assis @a_e >hero', malo='repos /triste +- ~assis @a_n >jade')
P('A', 176, pres('hero', 1.40, 14, lens=35), hero='menton|repos /tired +- >jade', malo=None, jade=None)
P('A', 177, pres('malo', 1.50, 0, lens=34), malo='facepalm /tired ~assis @a_n >cam', hero=None)
P('A', '177:poussé', va((-1.15, -1.55, 1.62), (-1.05, -1.45, 1.60), (.55, .45, 1.25), 28), malo='joues /tired >hero', hero='repos /tired >malo', jade='repos|gobelet /triste ~assis @a_e >malo')
# ---- 19 : le pari
P('A', 178, va((.55, -2.75, 1.70), (.45, -2.45, 1.70), (.15, .3, 1.42), 27), hero='index_haut|gobelet /shock +-|feutre ~droit @(-.55,-.10) >cam', malo='repos /shock >hero', jade='repos /shock >hero')
P('A', "178:C'est", pres('hero', 1.40, 8, lens=35), hero='index_haut|gobelet /grin >cam', malo=None, jade=None)
P('A', '178:Il', va((-1.25, -1.9, 1.70), (-1.1, -1.75, 1.68), (.45, .3, 1.32), 28), hero='tend|gobelet /grin >malo', malo='repos /think >hero', jade='repos|gobelet /think >hero')
P('A', '178:vingt', pres('hero', 1.25, 2, lens=36), hero='v|gobelet /laugh >cam', malo=None, jade=None)
P('A', 179, va((.62, -.86, 1.72), (.62, -.72, 1.64), (.62, -.10, .97), 34), hero=None)
P('A', '179:boutique', va((.72, -.66, 1.50), (.74, -.56, 1.44), (.70, -.10, .97), 36))
P('A', "179:S'il", va((-.95, -2.0, 1.72), (-.85, -1.88, 1.70), (.45, .3, 1.28), 28), hero='tend|gobelet /stern +-|feutre @(-.40,-.05) >malo', malo='menton /think >hero', jade='bras_croises /think >hero')
P('A', '179:retard', pres('hero', 1.35, 12, lens=35), hero='pouce|gobelet /grin >cam', malo=None, jade=None)
P('A', 180, pres('jade', 1.45, -8, lens=34), jade='repos|gobelet /smug +-|feutre ~assis @a_e >cam', hero=None)
P('A', '180:perdu', va((.62, -.80, 1.66), (.62, -.66, 1.56), (.62, -.12, .97), 35), jade=None)
P('A', "180:C'est", pres('jade', 1.35, -14, lens=35), jade='hausse /smile +- >hero')
P('A', 181, pres('malo', 1.45, 4, lens=34), malo='bras_croises /think >hero', jade=None)
P('A', 182, pres('hero', 1.35, 10, lens=35), hero='coeur|repos /calm +- @(-.55,-.10) >malo', malo=None)
P('A', '182:Ça', pres('hero', 1.20, 4, lens=36), hero='hausse /smile_closed >cam')
P('A', 183, pres('jade', 1.40, -10, lens=35), jade='pointe|gobelet /stern +-|contrat >hero', hero=None)
P('A', 184, va((.35, -2.30, 1.70), (.38, -2.15, 1.68), (.42, .2, 1.20), 27), hero='repos|tend /triste ~droit @(-.40,-.10) >boi', jade='repos /triste +- >boi', malo='repos /shock >boi')
P('A', '184:deux', pres('hero', 1.40, 12, lens=35), hero='hausse /nervous >jade', jade=None, malo=None)
P('A', '184:Donc', pres('hero', 1.30, 4, lens=36), hero='index_haut|repos /calm >jade')
P('A', 185, pres('jade', 1.35, -12, lens=35), jade='index_haut|repos /think >hero', hero=None)
P('A', 186, pres('hero', 1.35, 6, lens=35), hero='menton|gobelet /think +-|feutre >con', jade=None)
P('A', 187, objet('boi', .72, -6, 16, lens=38, av=.12), hero=None)
P('A', 188, pres('malo', 1.35, 0, lens=35), malo='repos /triste ~assis @a_n >boi')
P('A', 189, va((.30, -1.85, 1.62), (.35, -1.72, 1.60), (.30, .2, 1.40), 31), hero='repos|tend /triste +- @(-.20,.0) >boi', malo='repos /triste >hero')


def palier(s, f):
    import objets as O
    p = L.palier(s, f, avec_armoire=False, rayure=True); A = p['adrien']; z = math.degrees(A.rotation_euler.z); t0 = f.t('193:Sauf'); K = [('190', 0), ('191-0.25', 0), ('191+0.05', -70), ('193:refermer', -70), ('193:refermer+0.30', -14)]
    K += [(t0 + .22 * i, -52 if i % 2 else -16) for i in range(1, 8)] + [(t0 + 1.9, -80), ('197:tenu+0.55', -80), ('197:tenu+0.72', 0)]
    O.bouger(A, f, [(t, (0, 0, z + d)) for t, d in K], 'LINEAR', 'rotation_euler'); return {**p, 'dev': (1.35, -.30, 0), 'e1': (1.00, 1.72, .395), 'e2': (1.89, 1.72, .935), 'chez': (2.34, -.06, 0)}


f.decor('B', palier, cast={'adrien': dict(pansements=True), 'malo': dict(cle=None)})
# ---- 20 : « je viens parier »
P('B', 190, va((-1.10, -1.95, 1.80), (-.85, -1.85, 1.78), (1.75, .3, 1.42), 26, fstop=8), hero='repos|tend /calm @(.75,-.35)->(1.70,-.30) >oeil13', malo='repos /grin ~accroupi @e1 >hero', jade='chut|repos /smile ~accroupi @e2 >hero')
P('B', '190:cachent', va((.55, -.75, 1.62), (.62, -.60, 1.62), (1.32, 1.72, 1.72), 31), hero=None, malo='chut|repos /grin >oeil13', jade='repos /smile_closed >malo')
P('B', 191, va((.65, -1.60, 1.70), (.80, -1.48, 1.70), (2.36, -.08, 1.56), 34), adrien='repos /stern @chez >hero', malo=None, jade=None, hero=None)
P('B', 192, va((2.15, -1.95, 1.68), (2.05, -1.85, 1.67), (1.45, -.25, 1.50), 34), hero='hanche|hanche /smug @(1.40,-.25) >adrien', adrien=None)
P('B', '192:parier', pres('hero', 1.25, 20, lens=36), hero='hanche|hanche /grin >adrien')
P('B', 193, va((.85, -1.50, 1.70), (.98, -1.40, 1.70), (2.40, -.08, 1.58), 36), adrien='joues /shock @(2.24,-.04) >hero', hero=None)
P('B', '193:Sauf', va((.40, -1.85, 1.66), (.50, -1.75, 1.66), (1.98, -.15, 1.48), 28), adrien='tend|tend /pained @chez >cam', hero='repos /smile @(1.30,-.35) >adrien')
P('B', 194, pres('hero', 1.45, 18, lens=34), hero='index_haut|montre /stern @(1.40,-.25) >adrien', adrien=None)
P('B', '194:pas', pres('hero', 1.30, 10, lens=36), hero='repos|gobelet /calm +-|montre >adrien')
P('B', "194:l'heure", va((.25, -1.95, 1.70), (.36, -1.85, 1.69), (1.95, -.25, 1.50), 29), hero='tend|repos /stern +- @(1.02,-.40) >adrien', adrien='bouche|repos /nervous >hero')
P('B', '194:retard', pres('hero', 1.25, 14, lens=36), hero='index_haut|repos /grin >adrien', adrien=None)
P('B', 195, pres('adrien', 1.40, -84, lens=36), adrien='bouche|tend /pained >hero', hero=None)
P('B', '195:Hier', pres('adrien', 1.25, -90, lens=38), adrien='index_haut|bouche /nervous >cam')
P('B', 196, pres('adrien', 1.40, -72, lens=34), adrien='mains_bouche /gonfle @chez >hero')
P('B', '196:sort', va((1.30, -1.25, 1.64), (1.40, -1.16, 1.64), (2.34, -.06, 1.69), 34), adrien='mains_bouche /pained >cam')
P('B', 197, va((.05, -1.95, 1.72), (.15, -1.82, 1.72), (1.95, -.15, 1.48), 27), adrien='bras_haut|bras_haut /angry >cam', hero='joues /smile @(1.10,-.30) >adrien', secousse=[.0, .6, 14])
P('B', 198, pres('malo', 1.55, -6, lens=33), malo='hausse /nervous ~droit @e1 >hero', hero=None, adrien=None)
P('B', 199, va((-.05, -1.85, 1.70), (.05, -1.72, 1.69), (.50, .35, 1.46), 28), hero='gobelet|repos /smile +chaussette_carre|- @(-.10,-.05) >d', malo='repos /think >hero')
P('B', '199:Repassée', pres('hero', 1.35, 8, lens=35), hero='gobelet|index_haut /smile >cam', malo=None)
P('B', "199:c'est", pres('hero', 1.20, 0, lens=36), hero='gobelet|coeur /smile_closed >cam')


def rue(s, f):
    import bpy, objets as O
    p = L.rue(s, f); O.montrer(bpy.data.objects[p['camion']['pancarte']], f, ('200', '200:enlève')); return p


f.decor('C', rue, cast={'malo': dict(cle=None)})
# ---- 21 : le vendeur du camion
P('C', 200, va((-1.9, 1.0, 1.85), (-1.5, 1.25, 1.82), (.2, 4.6, 1.55), 24, fstop=9), hero='repos|gobelet /calm +-|boite @(-1.6,3.2)->(-.35,3.15) >camion_c', malo='hanche|repos /triste @(-2.35,3.75)->(-1.30,3.55) >camion_c', vendeur='bras_haut|bras_haut /smile @(3.30,3.75) >panneau')
P('C', '200:devant', va((.6, .7, 1.75), (.9, .9, 1.74), (2.2, 4.4, 1.70), 26, fstop=9), hero='repos|gobelet /shock @(.35,3.05) >vendeur', malo='repos /shock @(-.55,3.35) >vendeur')
P('C', '200:enlève', va((2.2, 1.55, 1.75), (2.35, 1.72, 1.74), (3.15, 4.0, 1.68), 30), vendeur='repos|gobelet /smile +-|pancarte @(3.05,3.35) >cam', hero=None, malo=None)
P('C', 201, pres('vendeur', 1.50, -14, lens=34), vendeur='gobelet|repos /smile +cle_camion|- @(1.75,3.10) >hero')
P('C', "201:c'est", pres('vendeur', 1.30, -6, lens=36), vendeur='gobelet|tend /smug >hero')
P('C', 202, pres('hero', 1.35, 16, lens=35), hero='repos|gobelet /shock +-|boite @(.35,3.05) >vendeur', vendeur=None)
P('C', '202:parce', va((.95, .75, 1.68), (1.00, .92, 1.67), (1.05, 3.1, 1.46), 29), hero='repos|gobelet /smile >vendeur', vendeur='gobelet|repos /smug +cle_camion|- >hero')
P('C', 203, va((2.35, 1.9, 1.62), (2.2, 2.05, 1.62), (.80, 2.95, 1.52), 31), malo='repos /triste @(.75,2.95) >camion_c', hero=None, vendeur=None)
P('C', 204, pres('malo', 1.45, 10, lens=34), malo='repos /triste @(-.65,3.05) >(0,2,0)')
P('C', '204:Franchement', pres('malo', 1.30, 4, lens=36), malo='hausse /smile >hero')
P('C', 205, pres('hero', 1.40, -14, lens=35), hero='tend|gobelet /think +-|boite >malo', malo=None)
P('C', 206, pres('malo', 1.35, 14, lens=35), malo='hausse /triste >hero', hero=None)
P('C', 207, va((.35, .45, 1.72), (.42, .60, 1.71), (.62, 3.1, 1.44), 26), hero='repos|gobelet /nervous +-|boite >vendeur', vendeur='tend|repos /smile +- >hero', malo='repos /triste @(-.50,3.15) >hero')
P('C', '207:tend', va((.95, 1.75, 1.42), (.98, 1.90, 1.40), (.95, 3.05, 1.24), 34), malo=None)
P('C', 208, pres('hero', 1.40, 6, lens=35), hero='coeur|gobelet /pained ~fatigue >vendeur', vendeur=None)
P('C', 209, pres('malo', 1.35, 12, lens=35), malo='repos /shock >hero', hero=None)
P('C', '209:premier', va((-.2, .55, 1.70), (-.1, .72, 1.69), (.55, 3.1, 1.45), 26), malo='repos /smile >hero', hero='coeur|gobelet /stern ~droit >vendeur', vendeur='tend|repos /shock >hero')
P('C', 210, pres('hero', 1.25, 4, lens=36), hero='index_haut|gobelet /stern >vendeur', malo=None, vendeur=None)
f.jouer()
