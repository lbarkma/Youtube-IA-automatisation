# Chapitre 2 (scènes 2 à 4) : le camion, la méfiance, le palier. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import lieux as L
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan
PORTE = -102   # degrés d'une porte ouverte
ETA = (1.22, 2.70, 1.46)   # la place du bocal « RETARD » sur l'étagère


def rue(s, f):
    import objets as O
    p = L.rue(s, f); c = O.onze_euros((-.62, 3.05, .006), 1.5, 10); O.montrer(c, f, ('18', 'E18')); b = O.rangees_billets((.10, 3.02, .008), 2, 5, .25); O.montrer(b, f, ('18:poses', 'E18')); q = p['pancarte']
    O.bouger(q, f, [(f'20+{.55 * i:.2f}', (0, 9 * (-1) ** i * .93 ** i, 0)) for i in range(14)], quoi='rotation_euler'); return {**p, 'pieces': (-.55, 3.05, .02)}


f.decor('A', rue)
f.groupe('passants', ['h12', 'h13', 'h16', 'h17'])
# ---- 2 : le camion jaune, onze euros, un bouton et quatre mille euros
P('A', 16, va((-1.1, -.2, 2.2), (-.9, .2, 2.1), (1.5, 5.4, 1.75), 24, fstop=9), malo='salut|repos /grin @(1.2,3.15) >hero', hero='repos|salut /smile @(-1.9,5.2)->(-.3,3.9) >malo')
P('A', '16:camion', va((5.6, 1.5, 1.55), (5.0, 1.6, 1.6), (2.0, 5.3, 1.9), 26, fstop=9), hero=None, malo=None)
P('A', '16:crêpes', va((-.2, 2.2, 1.55), (.1, 2.35, 1.7), (1.6, 5.2, 3.2), 28, fstop=9))
P('A', '16:vendre', objet('panneau', 1.5, 8, 2, lens=40, av=.12), hero=None, malo=None)
P('A', '16:rêvez', fixe((1.95, 5.75, 2.10), (1.90, 3.1, 1.72), 27), hero='joues /smile @(1.45,3.05) >(1.7,6,2.2)', malo='coeur /laugh @(2.40,3.05) >(2.0,6,2.2)')
P('A', 17, pres('malo', 1.9, -14, lens=30), malo='tend|gobelet /laugh @(1.45,3.05) >(2.2,5,1.5)', hero=None)
P('A', '17:Et', va((.2, .7, 1.7), (.35, .95, 1.7), (1.0, 3.3, 1.55), 29), malo='pointe|repos /grin @(1.75,3.05) >hero', hero='repos /think @(.25,3.05) >malo')
P('A', '17:parce', pres('hero', 1.35, 12, lens=36), hero='hausse /laugh @(.25,3.05) >malo', malo=None)
P('A', '17:fait', pres('malo', 1.4, -10, lens=35), malo='pouce /grin >hero', hero=None)
P('A', 18, va((-.6, .7, 1.45), (-.6, .95, 1.35), (-.6, 3.2, 1.05), 29), hero='tend|repos /think ~accroupi @(-1.10,3.35) >pieces', malo='repos|tend /think ~accroupi @(-.05,3.35) >pieces')
P('A', '18:onze-0.3', objet('pieces', .95, 0, 66, lens=36, av=.10), hero=None, malo=None)
P('A', '18:poses', objet((-.14, 3.04, .02), 1.25, 0, 60, lens=34, av=.12), hero=None)
P('A', 19, pres('malo', 1.35, -12, v=-.20, lens=35), malo='joues /shock ~accroupi @(-.05,3.35) >cam')
P('A', 20, pres('hero', 1.35, 18, v=-.20, lens=35), hero='pouce|repos /calm +- ~accroupi @(-1.10,3.35) >malo', malo=None)
P('A', '20:boutique', va((-.4, 6.55, 1.8), (.3, 6.85, 1.85), (3.1, 9, 2.1), 24, fstop=9), hero=None)
P('A', '20:achète', objet('pan', 1.35, -14, 3, lens=38, av=.16))
P('A', 21, pres('malo', 1.4, -10, lens=35), malo='reflechit /think ~droit @(1.75,3.05) >cam', hero=None)
P('A', '21:toi', va((.2, .7, 1.7), (.35, .95, 1.7), (1.0, 3.3, 1.55), 29), malo='tend|coeur /laugh ~penche @(1.65,3.05) >hero', hero='hausse /grin @(.25,3.05) >malo')
P('A', 22, pres('hero', 1.5, 12, lens=34), hero='gobelet|gobelet /calm +liasse50|proprio @(.25,3.05) >cam', malo=None)
P('A', '22:quatre', pres('malo', 1.4, -10, lens=35), malo='menton /grin ~droit @(1.75,3.05) >cam', hero=None)
P('A', '22:camion', va((.7, .3, 1.35), (.9, .7, 1.45), (1.7, 5.0, 2.15), 25, fstop=9), hero='victoire /laugh +- @(1.15,3.05) >cam', malo='bras_haut|bras_haut /laugh @(2.25,3.05) >cam')


def boutique(s, f):
    import decor_defauts as DD, objets as O
    p = L.boutique(s, f, gratuit=False, trou=((1.22, 1.46), (1.05, 1.46), (1.38, 1.46))); e = DD.bocal('violet', ETA, .36, True, 'RETARD'); O.montrer(e, f, ('23', '30:acheter')); BOC, HB = L.BOC, L.HB; v = DD.bocal_vide(BOC, HB); O.montrer(v, f, ('26', '27:Elle')); q = O.bocal_plein(None, BOC); O.montrer(q, f, ('27:Elle', '29+9')); z = 1.012
    m = O.mefiance((BOC[0], BOC[1], z), 1.35); O.montrer(m, f, ('27:tombe', '29+9')); x, y = BOC[:2]; O.saute(m, f, [('27:tombe', (x, y, 1.98)), ('27:tombe+0.42', (x, y, z)), ('27:tombe+0.70', (x, y, z)), ('27:Elle+0.15', (x, y, z)), ('27:Elle+0.45', (x, y, z + .055)), ('27:Elle+0.62', (x, y, z)), ('27:couvercle', (x, y, z)), ('27:couvercle+0.3', (x, y, z + .055)), ('27:couvercle+0.45', (x, y, z))])
    c = (.62, -.50, 1.62); w = (.62, .40, 1.40); t = L.ecran('sms', O.coeur(O.telephone('jade', 'Jade', [('Salut, le serveur\naux excuses !', 'g'), ('Tu fais équipe avec moi,\nau quiz de jeudi\nprochain ?', 'g')]), 180, 1060, 62), .30, .50, w, c, .5); O.montrer(t, f, ('26:écrit-0.1', '26:Et'))
    pg = O.decalque('page', O.page_trois(), .34, .442, (.22, .99, 1.00), (0, 0, -6), .2); O.montrer(pg, f, ('28:Tout', '29+9')); k = O.decalque('sign', O.feuille_img('sign', [('ton nom', 150, 400, 100, '#22409a', 'mm')], (800, 200), (0, 0, 0, 0), (0, 0, 0, 0)), .16, .04, (.27, .825, 1.004), (0, 0, -6), .2); O.montrer(k, f, ('29:signes-0.15', '29+9'))
    return {**p, 'main': (1.86, 2.02, 0), 'mur': (1.75, 7, 1.6), 'sms': w, 'sms_c': c, 'page': (.22, .99, 1.0), 'papa_p': (.95, -.75, 0)}


f.decor('B', boutique, cast={'hero': {}})
P('B', 23, va((-1.05, -2.85, 1.72), (-.95, -2.72, 1.71), (.22, .1, 1.60), 22, fstop=8), hero='repos|gobelet /smug ~droit @(-.72,-.80)->(-.55,-.45) >papa', papa='repos /tired ~fatigue @(.95,-.55) >dame', dame='repos /shock @derr >papa', gosse_0='bras_haut|bras_haut /laugh ~assis @(.95,-.50,2.02) >hero', gosse_1='tend|repos /laugh @(.40,-.62) >papa', gosse_2='repos|tend /grin @(1.55,-.60) >papa')
P('B', '23:Devant-0.1', va((.2, -2.85, 1.75), (.35, -2.7, 1.74), (.95, -.3, 1.84), 19, fstop=8), papa='repos /tired ~fatigue @(.95,-.55) >cam', gosse_0='bras_haut|bras_haut /laugh ~assis @(.95,-.50,2.02) >cam', gosse_1='tend|repos /laugh @(.40,-.62) >papa', gosse_2='repos|tend /grin @(1.55,-.60) >papa', hero=None, dame=None)
P('B', '23:grammes', pres('papa', 1.75, 0, v=.30, lens=26), papa='index_haut|repos /dazed @(.95,-.55) >cam', gosse_0='joue|joue /grin ~assis @(.95,-.50,2.02) >cam')
P('B', '23:bain', va((1.5, -2.88, 1.75), (1.4, -2.75, 1.75), (.95, -.3, 1.86), 20), papa='supplie /triste @(.95,-.55) >cam', gosse_0='salut|salut /laugh', gosse_1='repos|tend ~saute /laugh @(.36,-.62) >papa', gosse_2='tend|repos ~saute /laugh @(1.58,-.60) >papa')
P('B', 24, va((1.15, 2.32, 1.78), (1.05, 2.22, 1.75), (-.12, .3, 1.55), 27), hero='repos|coeur /stern +-|contrat @client >dame', dame=None)
P('B', '24:trois', pres('hero', 1.5, 192, lens=34), hero='lit|lit /think +-|contrat >dame', dame=None)
P('B', '24:notice', pres('hero', 1.15, 176, lens=38), hero='index_haut|repos /smug >cam')
P('B', 25, pres('dame', 1.55, -10, lens=34), dame='repos /smile @derr >hero ; [25:Celui-là] repos|tend /smile_closed +-|bocal_v', hero=None)
P('B', '25:deux', pres('dame', 1.15, 4, lens=38), dame='repos|tend /smug >hero')
P('B', 26, pres('hero', 1.5, 186, lens=34), hero='reflechit /think +- @client >(-1.5,2.8,2.2)', dame=None, papa=None, gosse_0=None, gosse_1=None, gosse_2=None)
P('B', '26:écrit-0.1', fixe('sms_c', 'sms', 42), hero=None)
P('B', '26:équipe', fixe((.62, .02, 1.60), (.62, .40, 1.36), 40))
P('B', '26:Et', pres('hero', 1.45, 160, lens=34), hero='repos|lit /nervous +-|tel_jade @client >g')
P('B', '26:sûrement', pres('hero', 1.1, 178, lens=38), hero='repos|coeur /stern >d')
P('B', 27, va((-1.55, 1.75, 1.72), (-1.42, 1.65, 1.70), (-.12, .62, 1.50), 31), hero='gobelet|gobelet /gonfle +- ~penche @client >boc')
P('B', '27:tombe-0.12', objet((L.BOC[0], L.BOC[1], 1.24), 1.20, 8, 6, lens=36, av=.10), hero=None)
P('B', '27:Elle', objet((L.BOC[0], L.BOC[1], 1.27), 1.00, -8, 6, lens=38, av=.08))
P('B', 28, pres('dame', 1.7, -12, lens=33), dame='tend|repos /smile +contrat|- @derr >hero')
P('B', '28:Tout', va((.29, .14, 1.62), (.27, .27, 1.56), (.22, .98, 1.0), 38), dame=None)
P('B', 29, pres('hero', 1.35, 170, lens=36), hero='repos /think @(.35,.28) >page')
P('B', '29:Mais', pres('dame', 1.25, 8, lens=37), dame='joues /smile_closed +- @derr_d >hero', hero=None)
P('B', '29:alors', va((-.10, .30, 1.50), (-.03, .42, 1.42), (.24, .89, 1.0), 40), dame=None)
# ---- et le même acheteur, à chaque fois
P('B', 30, pres('dame', 1.25, 6, lens=38), dame='chut /smile +- @derr >cam', hero=None)
P('B', "30:c'est", va((.95, -.10, 1.95), (1.00, .15, 1.92), (1.30, 2.50, 1.62), 30), dame=None, inconnu='repos|tend /neutral @main >mur ; [30:acheter-0.1] repos|tend +-|bocal_retard')
P('B', '30:acheter+0.35', va((1.00, .70, 1.80), (1.02, .95, 1.76), (1.25, 2.70, 1.62), 32), inconnu='repos|tend @(1.78,1.80) >mur')


def palier(s, f):
    import bpy, math, decor_defauts as DD, objets as O
    p = DD.palier(s.sc); DD.lumiere(s.sc, 'jour')
    A, OU = p['adrien'], p['toi']; za, zt = (math.degrees(q.rotation_euler.z) for q in (A, OU))   # les portes pivotent sur leurs gonds
    O.bouger(OU, f, [('31', (0, 0, zt + PORTE)), ('31:claque-0.12', (0, 0, zt + PORTE)), ('31:claque+0.10', (0, 0, zt))], 'LINEAR', 'rotation_euler')
    O.bouger(A, f, [('40:voisin-0.4', (0, 0, za)), ('40:voisin-0.05', (0, 0, za + PORTE)), ('42:Mais-0.80', (0, 0, za + PORTE)), ('42:Mais-0.75', (0, 0, za + PORTE * .55)), ('42:Mais-0.22', (0, 0, za))], 'BEZIER', 'rotation_euler')
    from decor_salon_noel import boule; from decor_maison_campagne import uni   # à la fin, un œil s'ouvre derrière l'œilleton : il écoute
    for n, d, q, c in (('oe_b', 0, (.35, 1.25, .95), uni('#ffffff', .3, 0, .5)), ('oe_i', .010, (.35, .62, .62), uni('#6a4a2a', .3)), ('oe_p', .015, (.35, .34, .34), uni('#16112e', .2))): e = boule(n, (2.612 - d, 0, 1.82), .0255, c, q, 20); O.montrer(e, f, ('42:il#1', '42:tout-0.05'), ('42:tout+0.08', 'E42+1'))
    a = p['armoire']; x, y, z = a.location; K = [('37', x)] + [(f'37+{.12 * i:.2f}', x + (.012 if i % 2 else 0)) for i in range(1, 7)] + [('39', x)] + [(f'39+{.10 * i:.2f}', x + (.016 if i % 2 else 0)) for i in range(1, 9)]; O.bouger(a, f, [(t, (v, y, z)) for t, v in K])
    return {**{k: v for k, v in p.items() if isinstance(v, tuple)}, 'p12': (-2.05, .0, 0), 'p13': (2.12, .0, 0), 'centre': (-.35, -.45, 0), 'malo_p': (.55, -.45, 0), 'esc': (-.22, 1.75, 0), 'arm': (-.44, .85, 1.5), 'oeil13': (2.63, 0, 1.82), 'fond': (-1.7, -.9, 0)}


f.decor('C', palier, cast={'hero': dict(chaussettes=True)})
P('C', '30:Et', va((-1.75, -1.75, 1.95), (-1.62, -1.66, 1.93), (.45, -.20, 1.50), 30), inconnu='repos|repos /neutral @(-.70,-.55) >malo', malo='coeur /laugh @(.75,-.05) >inconnu')
P('C', '30:meilleur', va((.9, -1.9, 1.75), (.6, -1.75, 1.72), (-1.35, -.85, 1.45), 32), hero='repos /triste @(-1.32,-1.02) >malo', malo=None, inconnu=None)
# ---- 4 : le palier, en rentrant
P('C', 31, va((1.70, -1.05, 1.75), (1.35, -.98, 1.72), (-1.7, .02, 1.28), 25, fstop=8), hero='repos|repos /tired +poubelle @p12->(-1.25,-.25) >cam')
P('C', '31:chaussettes', va((-.60, -1.75, .42), (-.72, -1.60, .40), (-1.25, -.25, .18), 34), hero='repos|repos @(-1.25,-.25) >cam')
P('C', '31:porte', va((-.10, -1.9, 1.75), (-.2, -1.8, 1.75), (-1.55, .0, 1.55), 30), hero='victoire|repos /shock ~choc @(-1.25,-.25) >p12', secousse=[.05, .3, 12])
P('C', '31:encore', pres('hero', 1.6, 12, lens=34), hero='frotte /nervous +- @(-1.25,-.25) >cam')
P('C', '31:Parce', pres('hero', 1.4, 4, lens=36), hero='hausse /nervous @(-1.25,-.25) >cam')
P('C', 32, va((-.15, -2.42, 1.75), (-.10, -2.28, 1.73), (-.40, .40, 1.30), 23, fstop=8), hero='repos /smile @(-1.55,-.5) >malo', malo='repos|salut /grin @(-.22,.45)->(.1,-.35) >hero')
P('C', '32:double', pres('malo', 1.0, 4, v=-.45, h=-.30, lens=40), malo='repos|repos /smile @(.1,-.35) >cam', hero=None)
P('C', 33, pres('malo', 1.6, -8, lens=34), malo='index_haut|repos /tired >hero')
P('C', 34, pres('hero', 1.5, 14, lens=35), hero='mains_hanches /smug @(-1.05,-.5) >malo', malo=None)
P('C', 35, va((-.40, -2.42, 1.78), (-.36, -2.32, 1.77), (-.30, .10, 1.45), 25), malo='repos|pouce /think +- >hero', hero='repos /smile @(-1.05,-.5) >arm')
P('C', 36, va((.55, -2.42, 1.95), (.50, -2.30, 1.92), (-.16, 1.0, 1.35), 21, fstop=9), hero='tend|tend /pained ~penche @(1.22,.42) >arm', malo='bras_croises /tired +- @(-1.45,-.25) >hero')
P('C', '36:depuis', va((.10, -1.35, 1.62), (.18, -1.20, 1.62), (.95, .55, 1.52), 34), hero='tend|tend /dazed ~fatigue @(1.02,.55) >arm', malo=None)
P('C', '36:tout', va((-.30, -2.35, .95), (-.34, -2.15, .92), (-.45, .9, .72), 25, fstop=8), hero=None, h09='gobelet|gobelet /pained ~quatre @(.30,.90)->(-1.50,.90) >porte12', h04='gobelet|gobelet /stern ~quatre @(1.52,.60)->(-.18,.80) >porte12')
P('C', 37, va((.95, -2.40, 1.70), (.90, -2.22, 1.68), (.55, .55, 1.45), 25), h09=None, h04=None, hero='tend|tend /pained ~penche @(1.24,.42) >arm', malo=None)
P('C', 38, pres('malo', 1.7, -14, lens=32), malo='hausse /think +- @(1.85,-.10) >hero', hero=None)
P('C', 39, va((1.05, -2.20, 1.62), (.95, -2.0, 1.62), (.45, .60, 1.45), 27), hero='tend|tend /angry ~penche @(1.02,.55) >arm', malo=None)
P('C', '39:dis', va((.45, -2.42, 1.65), (.45, -2.25, 1.64), (.42, -.1, 1.42), 26), hero='mains_hanches /laugh ~droit @(-.12,-.1) >malo', malo='coeur /laugh +- @(.98,-.1) >hero')
P('C', 40, va((-1.75, -2.10, 1.85), (-1.60, -2.0, 1.83), (.95, .0, 1.45), 26, fstop=8), hero='coeur /laugh @(-.12,-.1) >malo', malo='mains_hanches /laugh +- @(.98,-.1) >hero')
P('C', '40:voisin', pres('adrien', 2.1, -62, lens=30), adrien='repos|gobelet /calm +chaussette_carre @p13 >hero', hero=None, malo=None)
P('C', '40:chaussette', pres('adrien', 1.35, -70, v=-.30, h=-.10, lens=35), adrien='repos|gobelet /calm +chaussette_carre @p13 >hero')
P('C', '40:repassée', pres('hero', 1.45, 24, lens=35), hero='repos|gobelet /think +chaussette_carre @(.45,-.35) >cam', adrien=None)
P('C', 41, pres('malo', 1.5, 20, lens=35), malo='coeur /smile_closed @(.95,-.6) >adrien', hero=None)
P('C', 42, pres('adrien', 1.45, -70, lens=35), adrien='repos /smile_closed +- @p13 >hero', malo=None, hero=None)
P('C', '42:depuis', va((-1.75, -2.25, 2.05), (-1.60, -2.15, 2.0), (.95, .1, 1.40), 23, fstop=8), adrien='repos /calm @p13 >hero', hero='pouce /laugh @(.05,-.35) >malo', malo='coeur /laugh +- @(-.75,-.35) >hero')
P('C', '42:et', va((-.10, -2.42, 1.80), (-.02, -2.36, 1.78), (.42, .0, 1.42), 19.5), adrien='repos /triste @p13 >hero', hero='hausse /laugh @(.05,-.35) >malo', malo='coeur /laugh +- @(-.80,-.20) >hero')
P('C', '42:Mais-0.75', va((.55, -.35, 1.72), (.72, -.28, 1.72), (2.7, .02, 1.50), 27), hero=None, malo=None, adrien=None)
P('C', '42:Mais', objet('oeil13', .80, -90, 2, lens=48, av=.36), hero=None, malo=None, adrien=None)
f.jouer()
