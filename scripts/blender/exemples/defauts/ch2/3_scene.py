# Chapitre 2 (scènes 2 à 5) : le café, le camion, la boutique, la méfiance. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import lieux as L
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan


def cafe(s, f):
    import decor_defauts_lieux as DL, objets as O
    from decor_hall_gare import image
    p = L.cafe(s, f, barres=11); p['horloge'].mettre('9:20'); a = image('ard12', DL._ardoise(12), 1.12, .772, (0, 3.4 - .068, 1.86), (1.5708, 0, 0), emit=.18); O.montrer(a, f, ('25:douzième', 'E26+1')); return p


f.decor('A', cafe, cast={'hero': dict(tablier=True)})
f.groupe('clients', ['h05', 'h06', 'h08', 'h09'])
# ---- 2 : au café. Le canard, et le douzième retard
P('A', 20, va((-3.0, 2.5, 2.2), (-2.7, 2.2, 2.1), (-.1, -2.2, 1.30), 24, fstop=8), hero='repos /pained @(0,-2.55)=>(-.3,-.55) >bruno', h05='repos /smile ~assis @a_k_e >hero', h06='repos /neutral ~assis @a_t3_o >hero', h09='repos /smile ~assis @a_t3_e >hero')
P('A', '20:neuf', objet('hor', 1.35, 6, -8, lens=42, av=.12), hero=None)
P('A', '20:café', pres('hero', 1.9, 200, lens=31), hero='frotte /tired ~fatigue @(-.45,-.35) >bruno')
P('A', '20:patron', va((-1.55, -.9, 1.75), (-1.35, -.6, 1.75), (-.75, 1.0, 1.55), 30), hero=None, bruno='gobelet|gobelet /stern +montre|montre ~droit @(-.75,.72) >cam', clients=None)
P('A', '20:montre', pres('bruno', 1.2, 8, lens=36, v=-.24), bruno='gobelet|gobelet /angry')
P('A', 21, pres('hero', 1.5, 196, lens=34), hero='hausse /nervous ~droit @(-.65,-.55) >bruno', bruno=None)
P('A', '21:canard', epaule('bruno', 'hero', 1, ecart=1.45, recul=1.7, lens=32), hero='supplie /laugh >bruno', bruno='repos|repos /stern @(-.75,.72) >hero')
P('A', 22, pres('bruno', 1.5, 10, lens=35), bruno='bras_croises /stern +- >hero', hero=None)
P('A', 23, pres('hero', 1.25, 188, lens=38), hero='index_haut /calm >bruno', bruno=None)
P('A', 24, va((-2.9, 2.6, 2.1), (-2.7, 2.3, 2.05), (.3, -1.5, 1.2), 24, fstop=8), hero='repos /smile @(-.65,-.55) >bruno', h05='coeur /laugh ~assis @a_k_e >hero', h06='coeur /laugh ~assis @a_t3_o >hero', h09='mains_bouche /laugh ~assis @a_t3_e >hero', bruno=None)
P('A', '24:Jade', va((.55, .35, 1.62), (.75, .50, 1.60), (2.35, 1.95, 1.50), 34), jade='lit|lit /grin +-|livre ~assis @a_n >hero', hero=None, h05=None, h06=None, h09=None)
P('A', '24:Sauf', pres('bruno', 1.2, 0, lens=38), bruno='repos /stern >hero', jade=None)
P('A', 25, va((-1.35, 1.35, 1.75), (-1.15, 1.55, 1.78), (.05, 3.2, 1.80), 32), bruno='tend|repos /calm @(.62,2.80) >ard')
P('A', '25:douzième', objet('ard', 1.35, -4, 2, lens=42, av=.10), bruno=None)
P('A', '25:Au', pres('bruno', 1.5, -28, lens=34), bruno='index_haut|repos /stern @(.62,2.80) >cam')
P('A', '25:rends', pres('hero', 1.3, 190, lens=36), hero='joues /shock @(-.65,-.55) >bruno', bruno=None)
P('A', 26, pres('hero', 1.75, 172, v=-.22, lens=33), hero='gobelet|repos /triste +proprio|- @(-.65,-.55) >cam')


def rue(s, f):
    import objets as O
    p = L.rue(s, f); c = O.onze_euros((-.62, 3.05, .006), 1.5, 10); O.montrer(c, f, ('30', 'E31')); q = p['pancarte']
    O.bouger(q, f, [(f'31+{.55 * i:.2f}', (0, 9 * (-1) ** i * .93 ** i, 0)) for i in range(14)], quoi='rotation_euler'); return {**p, 'pieces': (-.55, 3.05, .02)}


f.decor('B', rue, cast={'hero': dict(tablier=True)})
f.groupe('passants', ['h12', 'h13', 'h16', 'h17'])
# ---- 3 : le camion jaune, onze euros et un bouton
P('B', 27, va((-1.1, -.2, 2.2), (-.9, .2, 2.1), (1.5, 5.4, 1.75), 24, fstop=9), malo='salut|repos /grin @(1.2,3.15) >hero', hero='repos|salut /smile @(-1.9,5.2)->(-.3,3.9) >malo')
P('B', '27:camion', va((5.6, 1.5, 1.55), (5.0, 1.6, 1.6), (2.0, 5.3, 1.9), 26, fstop=9), hero=None, malo=None)
P('B', '27:crêpes', va((-.2, 2.2, 1.55), (.1, 2.35, 1.7), (1.6, 5.2, 3.2), 28, fstop=9))
P('B', '27:vendre', objet('panneau', 1.5, 8, 2, lens=40, av=.12), hero=None, malo=None)
P('B', '27:rêvez', fixe((1.95, 5.75, 2.10), (1.90, 3.1, 1.72), 27), hero='joues /smile @(1.45,3.05) >(1.7,6,2.2)', malo='coeur /laugh @(2.40,3.05) >(2.0,6,2.2)')
P('B', 28, pres('malo', 1.9, -14, lens=30), malo='tend|gobelet /laugh @(1.45,3.05) >(2.2,5,1.5)', hero=None)
P('B', '28:Et', va((.2, .7, 1.7), (.35, .95, 1.7), (1.0, 3.3, 1.55), 29), malo='pointe|repos /grin @(1.75,3.05) >hero', hero='repos /think @(.25,3.05) >malo')
P('B', '28:parce', pres('hero', 1.35, 12, lens=36), hero='hausse /laugh @(.25,3.05) >malo', malo=None)
P('B', '28:fait', pres('malo', 1.4, -10, lens=35), malo='pouce /grin >hero', hero=None)
P('B', 29, epaule('malo', 'hero', 1, lens=31), hero='repos|tend /nervous +-|proprio @(.25,3.05) >malo', malo='repos /think @(1.75,3.05) >hero')
P('B', '29:Alors', pres('malo', 1.35, -16, lens=36), malo='repos /triste ~fatigue >(1.0,6,2.2)', hero=None)
P('B', 30, va((-.6, .7, 1.45), (-.6, .95, 1.35), (-.6, 3.2, 1.05), 29), hero='tend|repos /think +- ~accroupi @(-1.10,3.35) >pieces', malo='repos|tend /think ~accroupi @(-.05,3.35) >pieces')
P('B', '30:onze-0.3', objet('pieces', .95, 0, 66, lens=36, av=.10), hero=None, malo=None)
P('B', '30:bouton', objet((-.35, 3.05, .02), .50, 0, 52, lens=40, av=.05))
P('B', 31, pres('hero', 1.35, 24, v=-.20, lens=35), hero='repos|gobelet /think ~accroupi @(-.75,3.35) >pieces ; [31:vois] /shock >pan')
P('B', '31:boutique', va((-.4, 6.55, 1.8), (.3, 6.85, 1.85), (3.1, 9, 2.1), 24, fstop=9), hero=None)
P('B', '31:porte', objet('pan', 1.35, -14, 3, lens=38, av=.16))
P('B', '31:paie', objet('pan', .88, -4, 0, lens=42, av=.10))
P('B', 32, va((3.2, 6.75, 1.75), (2.95, 6.72, 1.72), (.1, 7.45, 1.45), 29), hero='hausse /nervous ~droit @(-.35,7.35)->(.95,7.35) >pan', malo='repos|tend /laugh ~penche @(-1.05,6.5)->(.25,6.5) >hero')


def boutique(s, f):
    import decor_defauts as DD, objets as O
    p = L.boutique(s, f, gratuit=False); BOC, HB = L.BOC, L.HB; v = DD.bocal_vide(BOC, HB); O.montrer(v, f, ('33', '33:tu'), ('39', '40:Elle')); q = O.bocal_plein(None, BOC); O.montrer(q, f, ('40:Elle', '42+9')); z = 1.012
    m = O.mefiance((BOC[0], BOC[1], z), 1.35); O.montrer(m, f, ('40:tombe', '42+9')); x, y = BOC[:2]; O.saute(m, f, [('40:tombe', (x, y, 1.98)), ('40:tombe+0.42', (x, y, z)), ('40:tombe+0.70', (x, y, z)), ('40:Elle+0.15', (x, y, z)), ('40:Elle+0.45', (x, y, z + .055)), ('40:Elle+0.62', (x, y, z)), ('40:couvercle', (x, y, z)), ('40:couvercle+0.3', (x, y, z + .055)), ('40:couvercle+0.45', (x, y, z))])
    # le bocal gratuit, tout en bas, sur sa caisse poussiéreuse
    from decor_maison_campagne import boite, uni
    import matieres_peintes as MP
    gx, gy = -2.35, -2.05; boite('gc', (gx - .42, gy - .26, 0), (gx + .42, gy + .26, .30), MP.matiere('planches', '#b8885a', .5, (0, 90, 0)), .015); b = O.bocal_plein('#b8b4a4', (gx, gy, .30), .86); g = O.gratuit((gx, gy, .322), 1.28)
    for o in (b, g): o.rotation_euler[2] = 2.55 if o is b else 2.55
    import math; e = O.feuille_img('etiq_gratuit', [('GRATUIT', 120, 500, 92, '#c8202e', 'mm'), ('« Regarde les vidéos', 74, 500, 215, '#2b2470', 'mm'), ('sans s’abonner »', 74, 500, 305, '#2b2470', 'mm')], (1000, 390), '#fff6e2'); L.ecran('gr_e', e, .62, .242, (gx + .16, gy + .30, .16), (gx + 1.0, gy + 1.6, .55), .25)
    c = (.62, -.50, 1.62); w = (.62, .40, 1.40); t = L.ecran('sms', O.coeur(O.telephone('jade', 'Jade', [('Salut, le serveur\naux excuses !', 'g'), ('Tu fais équipe avec moi,\nau quiz de jeudi\nprochain ?', 'g')]), 180, 1060, 62), .30, .50, w, c, .5); O.montrer(t, f, ('39:Jade', '39:Et'))
    pg = O.decalque('page', O.page_trois(), .34, .442, (.22, .99, 1.00), (0, 0, -6), .2); O.montrer(pg, f, ('41:Tout', '42+9')); k = O.decalque('sign', O.feuille_img('sign', [('ton nom', 150, 400, 100, '#22409a', 'mm')], (800, 200), (0, 0, 0, 0), (0, 0, 0, 0)), .16, .04, (.27, .825, 1.004), (0, 0, -6), .2); O.montrer(k, f, ('42:signes-0.15', '42+9'))
    return {**p, 'grat': (gx, gy, .55), 'sms': w, 'sms_c': c, 'page': (.22, .99, 1.0), 'papa_p': (.95, -.75, 0)}


f.decor('C', boutique, cast={'hero': {}})
f.groupe('acheteurs', ['h02', 'h10', 'h15'])
# ---- 4 : les autres clients, et le bocal gratuit
P('C', 33, va((-1.75, 1.85, 1.75), (-1.55, 1.70, 1.72), (-.10, .62, 1.50), 30), hero='gobelet|gobelet /gonfle ~penche @client >boc')
P('C', '33:tu', va((.9, 2.35, 2.05), (.7, 2.2, 2.0), (-.3, -1.2, 1.25), 23, fstop=8), hero='repos /shock @(-.55,.05) >h10', h02='repos|gobelet /smile +panier|- @(-2.25,-1.75) >(-2.9,-1.0,1.6)', h10='gobelet|repos /grin +-|panier @(1.75,-1.45) >(3,-1,1.7)', h15='repos|tend /think +-|bocal_paris @(.45,-2.0) >cam')
P('C', '33:parce', va((-2.4, -2.6, 1.9), (-2.1, -2.5, 1.85), (1.2, -.6, 1.4), 25, fstop=8), hero='repos /shock @(-.55,.05) >h10')
P('C', '33:exprès', va((-.6, -2.3, 1.7), (-.8, -2.1, 1.7), (-2.3, -.6, 1.55), 30), h02='tend|repos /laugh +bocal_chevre|panier @(-2.05,-.55) >cam', hero=None, h10=None, h15=None)
P('C', 34, va((.2, -2.85, 1.75), (.35, -2.7, 1.74), (.95, -.3, 1.84), 19, fstop=8), papa='repos /tired ~fatigue @(.95,-.55) >cam', gosse_0='bras_haut|bras_haut /laugh ~assis @(.95,-.50,2.02) >cam', gosse_1='tend|repos /laugh @(.40,-.62) >papa', gosse_2='repos|tend /grin @(1.55,-.60) >papa', h02=None)
P('C', '34:grammes', pres('papa', 1.75, 0, v=.30, lens=26), papa='index_haut|repos /dazed @(.95,-.55) >cam', gosse_0='joue|joue /grin ~assis @(.95,-.50,2.02) >cam')
P('C', '34:bain', va((1.5, -2.88, 1.75), (1.4, -2.75, 1.75), (.95, -.3, 1.86), 20), papa='supplie /triste @(.95,-.55) >cam', gosse_0='salut|salut /laugh', gosse_1='repos|tend ~saute /laugh @(.36,-.62) >papa', gosse_2='tend|repos ~saute /laugh @(1.58,-.60) >papa')
P('C', 35, va((-.6, .3, 1.9), (-1.0, -.3, 1.5), (-2.3, -2.0, .55), 30), papa=None, gosse_0=None, gosse_1=None, gosse_2=None)
P('C', '35:personne', va((-1.55, -1.05, .72), (-1.70, -1.25, .66), (-2.33, -2.03, .46), 36))
P('C', "35:s'abonner", va((-1.75, -1.35, .62), (-1.85, -1.48, .60), (-2.30, -2.0, .40), 40))
P('C', '35:elle', pres('dame', 1.5, 0, lens=34), dame='repos|gobelet /smug +cahier|feutre @derr >cam')
# ---- 5 : la méfiance
P('C', 36, pres('hero', 1.7, 24, h=-.10, v=.12, lens=32), hero='bras_haut|repos /think +billet|liasse50 @(-.95,-.35) >(-1.3,.5,2.6)', dame=None)
P('C', '36:un', pres('hero', 1.5, 8, v=.14, lens=33), hero='bras_haut|repos /stern')
P('C', 37, va((1.15, 2.32, 1.78), (1.05, 2.22, 1.75), (-.12, .3, 1.55), 27), hero='repos|coeur /stern +-|contrat @client >dame', dame=None)
P('C', '37:trois', pres('hero', 1.5, 192, lens=34), hero='lit|lit /think +-|contrat >dame', dame=None)
P('C', '37:notice', pres('hero', 1.15, 176, lens=38), hero='index_haut|repos /smug >cam')
P('C', 38, pres('dame', 1.55, -10, lens=34), dame='repos /smile @derr >hero ; [38:Celui-là] repos|tend /smile_closed +-|bocal_v', hero=None)
P('C', '38:deux', pres('dame', 1.15, 4, lens=38), dame='repos|tend /smug >hero')
P('C', 39, pres('hero', 1.5, 186, lens=34), hero='reflechit /think +- @client >(-1.5,2.8,2.2)', dame=None)
P('C', '39:Jade', fixe('sms_c', 'sms', 42), hero=None)
P('C', '39:équipe', fixe((.62, .02, 1.60), (.62, .40, 1.36), 40))
P('C', '39:Et', pres('hero', 1.45, 160, lens=34), hero='repos|lit /nervous +-|tel_jade @client >g')
P('C', '39:sûrement', pres('hero', 1.1, 178, lens=38), hero='repos|coeur /stern >d')
P('C', 40, va((-1.55, 1.75, 1.72), (-1.42, 1.65, 1.70), (-.12, .62, 1.50), 31), hero='gobelet|gobelet /gonfle +- ~penche @client >boc')
P('C', '40:tombe-0.12', objet((L.BOC[0], L.BOC[1], 1.24), 1.20, 8, 6, lens=36, av=.10), hero=None)
P('C', '40:Elle', objet((L.BOC[0], L.BOC[1], 1.20), .84, -8, 6, lens=38, av=.08))
P('C', 41, pres('dame', 1.7, -12, lens=33), dame='tend|repos /smile +contrat|- @derr >hero')
P('C', '41:Tout', va((.29, .14, 1.62), (.27, .27, 1.56), (.22, .98, 1.0), 38), dame=None)
P('C', 42, pres('hero', 1.35, 170, lens=36), hero='repos /think @(.35,.28) >page')
P('C', '42:Mais', pres('dame', 1.25, 8, lens=37), dame='joues /smile_closed +- @derr_d >hero', hero=None)
P('C', '42:alors', va((-.10, .30, 1.50), (-.03, .42, 1.42), (.24, .89, 1.0), 40), dame=None)
P('C', '42:signes+0.35', pres('hero', 1.3, 176, lens=36), hero='pouce /smile +-|pen @(.35,.28) >dame')
f.jouer()
