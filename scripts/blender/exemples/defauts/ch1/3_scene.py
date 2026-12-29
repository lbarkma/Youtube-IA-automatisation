# Chapitre 1 (scènes 0 et 1) : la boutique, puis le palier. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import commun as CO
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan

BOC = (-.18, 1.04, .99); HB = .46; ETA = (1.22, 2.70, 1.46)   # le bocal ouvert sur le comptoir ; la place du bocal « RETARD » sur l'étagère


def boutique(s, f):
    import bpy, decor_defauts as DD, objets as O
    p = DD.boutique(s.sc, trou=((1.22, 1.46), (1.05, 1.46), (1.38, 1.46))); DD.lumiere(s.sc, 'jour'); DD.bocal_vide(BOC, HB)
    r = O.retard((BOC[0], BOC[1], 1.012), 1.28, 0); O.montrer(r, f, ('3:petite', 'E4')); z = 1.012
    O.saute(r, f, [('3:petite', (BOC[0], BOC[1], 1.95)), ('3:petite+0.42', (BOC[0], BOC[1], z)), ('3:petite+0.70', (BOC[0], BOC[1], z)), ('3:petite+0.86', (BOC[0], BOC[1], z))]); O.souffle_court(r, f, '3:petite+0.9', 'E4', 1.28)
    b = O.tas_billets(22, (.42, .98, .995), .34, .18); O.montrer(b, f, ('3:pose+0.25', 'E4'))
    q = DD.bocal('violet', ETA, .36, True, 'RETARD'); O.montrer(q, f, ('4', '4:acheter'))
    return {**p, 'boc': (BOC[0], BOC[1], BOC[2] + .22), 'eta': (ETA[0], ETA[1], ETA[2] + .18), 'client': (-.18, .28, 0), 'bas': (-.18, .34, -.62), 'derr': (.10, 1.86, 0), 'main': (2.05, 2.10, 0)}


f.decor('A', boutique)
# ---- 0 : la boutique. Tu vends ton retard
P('A', 0, va((1.30, 2.05, 1.70), (1.05, 1.82, 1.66), (-.16, .45, 1.58), 28), hero='gobelet|gobelet /gonfle ~penche @client >boc')
P('A', '0:VENDRE', va((.55, -2.75, 2.05), (.40, -2.35, 1.95), (-.10, 1.9, 1.55), 23, fstop=9), hero='repos /smile @(-.95,.15) >dame', dame='repos /smile_closed @derr >hero')
P('A', 1, va((1.05, 1.90, 1.62), (.85, 1.75, 1.60), (-.20, .52, 1.52), 33), hero='gobelet|gobelet /gonfle ~penche @client >boc', dame=None)
P('A', '1:sauf', va((-.10, 2.10, 1.28), (-.12, 1.92, 1.27), (-.18, .34, 1.24), 38), hero='repos /shock ~droit @bas >boc')
P('A', '1:rien', va((-.75, 2.05, 1.40), (-.68, 1.92, 1.39), (-.18, .40, 1.28), 36), hero='repos /think @bas >dame')
P('A', 2, pres('dame', 1.85, -8, lens=33), hero=None, dame='bras_croises /smile_closed @derr >hero')
P('A', '2:Les', epaule('hero', 'dame', 1, lens=30), hero='hausse /think @client >dame', dame='index_haut|croise_b /smug >hero')
P('A', 3, va((1.9, 2.2, 1.95), (1.8, 2.1, 1.92), (-.2, .5, 1.35), 27), hero='repos|joue /tired ~fatigue @client >boc', dame=None)
P('A', '3:petite-0.12', objet((BOC[0], BOC[1], 1.26), 1.25, 8, 6, lens=36, av=.10), hero=None)
P('A', '3:essoufflée', objet((BOC[0], BOC[1], 1.15), .74, -6, 7, lens=40, av=.10), hero=None)
P('A', '3:Et', duo('dame', 'hero', 2.3, 62, lens=29, v=-.18), dame='tend|repos /smile_closed +liasse50|- @derr >hero ; [3:pose+0.25] tend|repos +-', hero='repos /shock @client >dame')
P('A', '3:euros', pres('hero', 1.45, 168, lens=36), hero='joues /laugh @client >cam', dame=None)
P('A', 4, pres('dame', 1.25, 6, lens=38), dame='chut /smile @derr >cam', hero=None)
P('A', "4:c'est", va((1.30, 1.42, 1.66), (1.27, 1.54, 1.66), (1.20, 2.72, 1.66), 34), dame=None, inconnu='tend|repos /neutral @main >eta ; [4:acheter] tend|repos +bocal_retard|-')


def palier(s, f):
    import bpy, math, decor_defauts as DD, objets as O
    p = DD.palier(s.sc); DD.lumiere(s.sc, 'jour')
    m = O.decalque('mot', O.mot_proprio(), 1.06, .795, (0, -1.30, 1.70), (90, 0, 0), .35); O.montrer(m, f, ('10', '10:ou')); O.bouger(m, f, [('10', (90, -3, 0)), ('10:lundi', (90, 2, 0)), ('10:ou', (90, -1, 0))], quoi='rotation_euler')
    a = p['armoire']; x, y, z = a.location; K = [('14', x)] + [(f'14+{.12 * i:.2f}', x + (.012 if i % 2 else 0)) for i in range(1, 7)] + [('16', x)] + [(f'16+{.10 * i:.2f}', x + (.016 if i % 2 else 0)) for i in range(1, 9)]; O.bouger(a, f, [(t, (v, y, z)) for t, v in K])
    return {**{k: v for k, v in p.items() if isinstance(v, tuple)}, 'p12': (-2.05, .0, 0), 'p13': (2.12, .0, 0), 'centre': (-.35, -.45, 0), 'malo_p': (.55, -.45, 0), 'esc': (-.22, 1.75, 0), 'arm': (-.44, .85, 1.5), 'oeil13': (2.63, 0, 1.82), 'fond': (-1.7, -.9, 0)}


f.decor('B', palier, cast={'hero': dict(chaussettes=True)})
P('B', '4:Et', va((-1.75, -1.75, 1.95), (-1.62, -1.66, 1.93), (.45, -.20, 1.50), 30), inconnu='repos|repos /neutral @(-.70,-.55) >malo', malo='coeur /laugh @(.75,-.05) >inconnu')
P('B', '4:meilleur', va((.9, -1.9, 1.75), (.6, -1.75, 1.72), (-1.55, -.75, 1.45), 32), hero='repos /triste @fond >malo', malo=None, inconnu=None)
# ---- 1 : le palier, ce matin-là
P('B', 5, va((1.5, -2.1, 1.75), (1.2, -1.9, 1.72), (-1.6, .1, 1.25), 25, fstop=8), hero='repos|gobelet /tired +poubelle @p12->(-1.25,-.25) >cam')
P('B', '5:chaussettes', va((-.60, -1.75, .42), (-.72, -1.60, .40), (-1.25, -.25, .18), 34), hero='repos|gobelet @(-1.25,-.25) >cam')
P('B', '5:porte', va((-.10, -1.9, 1.75), (-.2, -1.8, 1.75), (-1.55, .0, 1.55), 30), hero='victoire|gobelet /shock ~choc @(-1.25,-.25) >p12', secousse=[.05, .3, 12])
P('B', '5:encore', pres('hero', 1.6, 12, lens=34), hero='frotte /nervous +- @(-1.25,-.25) >cam')
P('B', 6, va((-.15, -2.42, 1.75), (-.10, -2.28, 1.73), (-.40, .40, 1.30), 23, fstop=8), hero='repos /smile @(-1.55,-.5) >malo', malo='repos|salut /grin @(-.22,.45)->(.1,-.35) >hero')
P('B', '6:double', pres('malo', 1.0, 4, v=-.45, h=-.30, lens=40), malo='repos|repos /smile @(.1,-.35) >cam', hero=None)
P('B', 7, pres('malo', 1.6, -8, lens=34), malo='index_haut|repos /tired >hero')
P('B', 8, pres('hero', 1.5, 14, lens=35), hero='mains_hanches /smug @(-1.05,-.5) >malo', malo=None)
P('B', 9, va((-.55, -2.42, 1.75), (-.50, -2.32, 1.74), (-.45, -.45, 1.42), 25), malo='repos|tend /tired +-|proprio @(.1,-.4) >hero', hero='repos /think @(-1.05,-.5) >malo')
P('B', 10, va((0, -2.42, 1.70), (0, -2.36, 1.70), (0, -1.30, 1.70), 35), hero=None, malo=None)
P('B', '10:lundi', va((0, -2.22, 1.74), (0, -2.16, 1.74), (.02, -1.30, 1.76), 40))
P('B', '10:ou', pres('hero', 1.35, 8, lens=36), hero='joues /shock @(-1.05,-.5) >cam')
P('B', 11, pres('hero', 1.55, 10, lens=35), hero='hausse /smile @(-1.05,-.5) >cam')
P('B', '11:perdre-0.25', pres('malo', 1.5, -6, lens=35), malo='facepalm /tired @(.1,-.4) >cam', hero=None)
P('B', 12, va((-1.95, -2.05, 1.80), (-1.85, -1.95, 1.78), (.05, .25, 1.45), 27), malo='repos|pouce /think +- >hero', hero='repos /smile @(-1.05,-.5) >arm')
P('B', 13, va((.2, -2.3, 2.0), (.1, -2.05, 1.95), (-.40, 1.2, 1.35), 23, fstop=9), hero=None, malo=None)
P('B', '13:tout', va((-.30, -2.35, .95), (-.34, -2.15, .92), (-.45, .9, .72), 25, fstop=8), h09='gobelet|gobelet /pained ~quatre @(.35,.95)->(-1.75,.95) >porte12', h04='gobelet|gobelet /stern ~quatre @(1.75,1.0)->(-.30,1.0) >porte12')
P('B', 14, va((.95, -2.40, 1.70), (.90, -2.22, 1.68), (.55, .55, 1.45), 25), h09=None, h04=None, hero='tend|tend /pained ~penche @(1.02,.55) >arm', malo=None)
P('B', 15, pres('malo', 1.7, -14, lens=32), malo='hausse /think +- @(1.85,-.10) >hero', hero=None)
P('B', 16, va((1.05, -2.20, 1.62), (.95, -2.0, 1.62), (.45, .60, 1.45), 27), hero='tend|tend /angry ~penche @(1.02,.55) >arm', malo=None)
P('B', '16:dis', va((.45, -2.42, 1.65), (.45, -2.25, 1.64), (.42, -.1, 1.42), 26), hero='mains_hanches /laugh ~droit @(-.12,-.1) >malo', malo='coeur /laugh +- @(.98,-.1) >hero')
P('B', 17, va((-1.75, -2.10, 1.85), (-1.60, -2.0, 1.83), (.95, .0, 1.45), 26, fstop=8), hero='coeur /laugh @(-.12,-.1) >malo', malo='mains_hanches /laugh +- @(.98,-.1) >hero')
P('B', '17:voisin', pres('adrien', 2.1, -62, lens=30), adrien='repos|gobelet /calm +chaussette_carre @p13 >hero', hero=None, malo=None)
P('B', '17:chaussette', pres('adrien', 1.0, -70, v=-.42, h=-.15, lens=40), adrien='repos|gobelet /calm +chaussette_carre @p13 >hero')
P('B', '17:repassée', pres('hero', 1.45, 24, lens=35), hero='repos|gobelet /think +chaussette_carre @(.45,-.35) >cam', adrien=None)
P('B', 18, pres('malo', 1.5, 20, lens=35), malo='coeur /smile_closed @(.95,-.6) >adrien', hero=None)
P('B', 19, pres('adrien', 1.45, -70, lens=35), adrien='repos /smile_closed +- @p13 >hero', malo=None, hero=None)
P('B', '19:et', va((-.10, -2.42, 1.80), (.05, -2.32, 1.78), (.72, .0, 1.42), 22), adrien='repos /triste @p13 >hero', hero='hausse /laugh @(.05,-.35) >malo', malo='coeur /laugh +- @(-.95,-.25) >hero')
P('B', '19:Mais', objet('oeil13', 1.05, -90, 4, lens=40, av=.35), hero=None, malo=None, adrien=None)
f.jouer()
