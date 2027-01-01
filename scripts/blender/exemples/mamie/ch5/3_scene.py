# Chapitre 5 (répliques 108 à 144) : maman, la fausse tombola, le permis et les cartons, la marche, les trente et un cercles. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import roles as RO
from commun import ASS, CHI, KID, cuisine, dans_voiture, defauts, gerard, lieu, nombres
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan


# ---------------------------------------------------------------- A : le centre de santé
def sante(s, f):
    import decor_mamie_lieux as ML, objets as O
    p = lieu(s, f, 'sante'); ch, tr = p['chaises'], p['trou']; [p.pop(k) for k in ('panneau', 'velo', 'plaque', 'porte_psy', 'chaises') if k in p]
    for n, pl in ((True, [('117', '119:cligne'), ('119:cligne+0.18', '119:cligne+0.42'), ('119:cligne+0.6', '121:Et'), ('122', '123')]), (False, [('119:cligne', '119:cligne+0.18'), ('119:cligne+0.42', '119:cligne+0.6'), ('121:Et', '122')])): o = O.decalque(f'oeil{n}', O.oeil(n), .20, .20, (tr[0] - .035, tr[1], tr[2]), (90, 0, 90), .35); O.montrer(o, f, *pl)
    for q, (x, c, g) in enumerate(((2.62, 90, dict(coul='#f4f6ff', bas='#4fc0b0')), (3.28, -90, dict(coul='#f4f6ff', bas='#26264a')))): o = ML.souliers((x, -1.35, 0), c, **g); o = o if hasattr(o, 'children') else o[0]; O.montrer(o, f, ('113', '114'))
    p['apres'] = lambda: nombres(f, [('mamie', [('115', '16')], CHI, dict(taille=.95, pulse=[('122:écrit', '123')])), ('mamie_a', [('115', '16')], CHI + ASS, dict(taille=.85))])
    return {**p, 'pres_m': (2.45, -1.05, 0), 'maman_c': (3.35, -1.05, 0), 'ch3': ch[3], 'ch1': ch[1], 'ch4': ch[4], 'ch0': ch[0], 'sol_c': (2.95, -1.35, .02), 'trou_v': tr, 'milieu': (.2, .9, 0), 'loin_e': (5.5, -.1, 1.4), 'selle': p['selle']}


f.decor('A', sante, cast={'maman': dict(blouse=True), 'mamie': dict(manteau=True), 'mamie_a': dict(manteau=True)})
P('A', 108, va((.9, -2.75, 1.68), (1.3, -2.6, 1.68), (2.9, -.6, 1.38), 27), hero='repos /nervous @(.6,-.9)=>pres_m', maman='repos|repos /neutral +carnet|- @maman_c >hero')
P('A', 109, pres('hero', 1.40, 8, v=.03, lens=34), maman=None, hero='repos|paume /scared @pres_m >maman')
P('A', 110, pres('maman', 1.45, -10, v=.03, lens=34), hero=None, maman='hausse|repos /suspicious +-|carnet @maman_c >hero')
P('A', 111, duo('hero', 'maman', 1.75, 0, v=.02, lens=23), hero='repos|repos /sad >maman', maman='repos|repos /think +-|carnet >hero')
P('A', 112, pres('maman', 1.35, -6, v=.03, lens=34), hero=None, maman='poing|repos /sad +-|carnet >d')
P('A', 113, objet('sol_c', 1.25, 0, 34, lens=32, av=.1), maman=None)
P('A', 114, pres('maman', 1.50, -10, v=.03, lens=33), maman='repos|index_haut /neutral @maman_c >hero')
P('A', '114:La-0.1', duo('hero', 'maman', 1.75, 0, v=.0, lens=22), hero='repos|menton /tired @pres_m >maman', maman='tend|tend /shock >hero ; [114:fenêtre] hausse|hausse /tired')
P('A', '114:Ou-0.1', pres('maman', 1.30, -8, v=.03, lens=34), hero=None, maman='repos|menton /think >cam ; [114:Elle#2] repos|index_haut /sly >hero')
P('A', 115, pres('maman', 1.30, 6, v=.03, lens=34), maman='montre|repos /sly +ticket_tombola|- @(.6,-.6) >cam')
P('A', '115:Et-0.1', va((-1.0, -2.75, 1.62), (-.8, -2.45, 1.60), (-.1, 1.1, 1.30), 26), maman=None, mamie='bras_haut|repos /grin +ticket_tombola|sac @(-.1,.6) >cam', voisin='clap_a /smile ~assis @ch1 >mamie', voisine='clap_b /smile ~assis @ch4 >mamie', odette='repos|repos /stern ~assis @ch0 >mamie')
P('A', '115:Premier-0.1', pres('mamie', 1.25, 4, v=.10, lens=34), mamie='montre|repos /smile +ticket_tombola|sac >cam', voisin=None, voisine=None, odette=None)
P('A', 116, pres('mamie_a', 1.50, 8, v=.12, lens=33), mamie=None, mamie_a='repos|repos /sad ~assis @ch3 >cam')
P('A', 117, va((-2.95, -2.75, 1.55), (-3.15, -2.6, 1.55), (-3.70, -.3, 1.32), 28), mamie_a=None, hero='repos|chut /nervous @(-3.85,-.35) >(-2.0,-.35,1.4)')
P('A', '117:parce-0.1', va((-1.0, -.55, 1.30), (-1.35, -.45, 1.26), (-3.3, -.50, 1.12), 34), hero='repos|repos /nervous @(-3.62,-.30) >trou_v')
P('A', 118, pres('maman', 1.55, 20, v=.03, lens=33), hero=None, maman='repos|pointe /smile +-|cuillere_bois @(-2.35,-1.15) >(-1.0,.2,1.4)')
P('A', 119, pres('mamie', 1.35, -12, v=.10, lens=34), maman=None, mamie='repos|menton /suspicious +-|- @mamie_lit >cam')
P('A', '119:Et-0.1', objet('trou_v', .85, 90, 2, lens=38, av=.12), mamie=None)
P('A', 120, va((-.35, -2.7, 1.72), (.0, -2.5, 1.70), (1.25, -.3, 1.42), 31), mamie='volant|volant /smile ~assis @selle >(-1,-1.5,1.4)')
P('A', '120:côte-0.6', pres('mamie', 1.30, -16, v=.10, lens=34), mamie='volant|index_haut /calm ~assis @selle >cam')
P('A', 121, va((-.9, -2.7, 1.62), (-.8, -2.45, 1.62), (.0, 1.0, 1.32), 27), mamie='coeur|index_haut /grin ~droit @(-.1,.6) >cam', voisin='clap_a /shock ~assis @ch1 >mamie', voisine='clap_b /smile ~assis @ch4 >mamie', odette='croise_a|croise_b /stern ~assis @ch0 >mamie')
P('A', '121:Et-0.1', va((-1.3, -.40, 1.12), (-1.65, -.34, 1.08), (-3.3, -.42, 1.02), 36), mamie=None, voisin=None, voisine=None, odette=None, hero='repos|repos /tired @(-3.62,-.30) >trou_v')
P('A', 122, va((-2.75, -2.7, 1.55), (-2.65, -2.5, 1.55), (-3.25, -.65, 1.42), 32), hero='repos|coeur /relief @(-3.0,-1.05) >(1,-.6,1.4)')
P('A', '122:sauf-0.1', va((-1.3, -1.35, 1.62), (-.7, -1.1, 1.62), (3.0, -.1, 1.45), 36), hero=None, mamie='repos|repos /smile +-|sac @(1.3,-.55)->(3.4,-.1) >loin_e')


# ---------------------------------------------------------------- B : le permis, la voiture ; C : devant la maison
def route(s, f):
    t = f.t; p = dans_voiture(lieu(s, f, 'roule', f.fps, [(t('123'), 0), (t('123:Donc') + 3, 40)]), haut=.12); return {**p, 'loin': (30, -1.6, 1.3)}


f.decor('B', route)
P('B', 123, va((3.1, -1.05, 1.86), (2.9, -1.05, 1.85), (.2, -1.15, 1.48), 34), hero='volant|montre /grin +-|permis ~assis @siege >cam')
P('B', '123:parce-0.1', va((3.4, -1.05, 1.80), (3.2, -1.05, 1.80), (.2, -1.15, 1.48), 38), hero='volant|volant /nervous +-|- ~assis @siege >loin')
P('B', '123:Donc-0.1', va((6.6, -2.3, 1.95), (6.0, -2.2, 1.90), (.1, -1.5, 1.25), 29), hero='claque|volant /grin ~assis @siege >cam')


def rue(s, f):
    p = lieu(s, f, 'dehors', voisins=True); p['apres'] = lambda: nombres(f, [('mamie', [('123', '14')], CHI, dict(taille=1.0, pulse=[('123:14', '124')]))]); return p


f.decor('C', rue, cast={'mamie': dict(gants=True)})
P('C', '123:klaxonnant+0.7', va((2.2, -4.3, 1.70), (1.9, -3.8, 1.68), (.96, -.45, 1.55), 30), mamie='clap_a|clap_b /grin @seuil >cam')
P('C', '123:14-0.9', pres('mamie', 1.55, 2, v=.16, lens=33), mamie='clap_a|clap_b /smile @seuil >cam')


# ---------------------------------------------------------------- D : la cuisine, les cartons
def cuis(s, f):
    import objets as O
    L = defauts('lieux'); p = cuisine(s, f, 'adulte', couvert=False, chaud=True, cercle=28, barres=14, cartons=1, nu=True); t = L.ecran('photo_l', O.photo_retournee(), .60, .42, (-.10, .20, 1.45), (-.10, -.75, 1.55), .3); O.montrer(t, f, ('127:Sur-0.1', '128'))
    c = O.carottes((-.02, .55, .752), 60, .20, .15); O.montrer(c, f, ('130:râpe-0.3' if 0 else '130', '131'))
    p['apres'] = lambda: nombres(f, [('mamie', [('123', '14')], CHI, dict(taille=.9))]); return {**p, 'cart': (-2.62, -1.05, .9), 'dev_c': (-1.75, -1.30, 0), 'coin_c': (-1.75, -.55, 0)}


f.decor('D', cuis)
P('D', 124, va((.9, -.2, 1.68), (.6, -.4, 1.66), (-2.1, -1.2, 1.25), 27), hero='tend|repos /shock +cle1|- @(-.75,-1.15) >cart')
P('D', 125, pres('hero', 1.40, 24, v=.03, lens=34), hero='repos|paume /nervous +-|- >mamie', mamie='repos|repos /calm +journal_verre|- @coin_c')
P('D', 126, pres('mamie', 1.45, 40, v=.12, lens=33), hero=None, mamie='gobelet|gobelet /calm +journal_verre|- @coin_c >cam')
P('D', 127, va((-.1, -2.2, 1.62), (-.15, -1.9, 1.62), (-.85, -.4, 1.42), 28), mamie='montre|repos /smile +photo_dos|- @(-1.3,-.35) >hero', hero='repos|gratte /nervous @(-.2,-.35) >mamie')
P('D', '127:Sur-0.1', va((-.10, -.52, 1.52), (-.10, -.45, 1.51), (-.10, .20, 1.45), 38), mamie=None, hero=None)
P('D', 128, pres('hero', 1.45, 10, v=.03, lens=33), hero='gobelet|repos /sad +photo_dos|- @(-.2,-.5) >d')
P('D', '128:Je-0.1', va((.55, -2.3, 1.64), (.40, -1.9, 1.64), (.1, .9, 1.35), 27), hero='gobelet|repos /sad +photo_dos|- @(-.55,-.35) >mamie', mamie='repos|gobelet /whistle +-|torchon @(.92,1.42) >(2.3,1.6,1)')
P('D', 129, pres('hero', 1.25, 6, v=.02, lens=35), mamie=None, hero='gobelet|repos /sad +photo_dos|- >d')
P('D', 130, va((.5, -1.3, 1.62), (.35, -1.0, 1.60), (.05, 1.4, 1.30), 32), hero=None, mamie='poing|gobelet /calm +carotte|rape @(.0,1.35) >cam')


# ---------------------------------------------------------------- E : l'escalier, la troisième marche
def esc(s, f):
    import decor_mamie_lieux as ML, objets as O
    p = lieu(s, f, 'couloir', cartons_=1, marche='cassee'); m = p.pop('marches')
    import bpy; [O.montrer(o, f, ('131', '131:craque-0.25'), ('131:Je#1-0.1', '132'), ('133', '134')) for o in list(bpy.data.objects) if o.name.startswith('carton_k') and o.location.y < -2.7]  # la pile où se tient la caméra
    c = ML.cartons([(1.30, -.80, 1.0, 10)], ('CUISINE',)); c = c[0] if isinstance(c, (list, tuple)) else c
    if c is not None: O.montrer(c, f, ('131:craque', '133')); O.saute(c, f, [('131:craque', (1.30, -.7, 1.45)), ('131:craque+0.45', (.62, -1.5, .75)), ('131:craque+0.8', (.25, -2.05, .02)), ('131:craque+1.1', (-.05, -2.35, .02))], tour=(0, 160, 0) if 0 else (0, 0, 60))
    p['apres'] = lambda: nombres(f, [('mamie', [('123', '14')], CHI, dict(taille=.9))]); return {k: v for k, v in {**p, 'm2': (1.28, -1.10, .47), 'm3': (1.26, -.85, .66), 'bas': (.28, -1.35, 0), 'm3_v': (1.30, -.80, .70), 'bas2': (-.15, -1.10, 0), 'mam': (.42, -.75, 0)}.items() if isinstance(v, tuple) or callable(v)}


f.decor('E', esc)
P('E', 131, va((-1.1, -2.9, 1.70), (-.95, -2.75, 1.72), (.85, -.9, 1.50), 26), hero='tend|repos /nervous @(-.25,-1.75)->bas >mamie', mamie='gobelet|gobelet /calm +-|carton_h @(1.30,-1.62,.22)->m3 >(1.3,2,2.5)')
P('E', '131:craque-0.25', va((-.35, -2.65, 1.25), (-.10, -2.55, 1.15), 'm3_v', 36), hero=None, mamie=None, secousse=[(3, 6, 14, .03, 0)])
P('E', '131:Je#1-0.1', va((-1.0, -2.8, 1.62), (-.85, -2.6, 1.62), (.80, -1.0, 1.48), 30), hero='tend|tend /scared ~effort @bas >mamie', mamie='bras_haut|bras_haut /shock +-|- @m2 >hero')
P('E', 132, pres('hero', 1.35, -8, v=.03, lens=34), mamie=None, hero='index_haut|coeur /scared ~droit @bas2 >cam')
P('E', 133, pres('mamie', 1.45, -12, v=.12, lens=33), hero=None, mamie='tend|tend /stern ~droit @mam >cam ; [133:Je] repos|coeur /calm')


# ---------------------------------------------------------------- F : chez Léo, le plan aux trente et un cercles
def chez_leo(s, f):
    import objets as O
    L = defauts('lieux'); p = L.chez_toi(s, f, lum='soir', heure='soir', crochets_=1, cles=(False,), bureau=False)
    for n, a, b in ((0, '134', '135'), (3, '135', '135:marche'), (9, '135:marche', '135:prise'), (16, '135:prise', '135:tapis'), (24, '135:tapis', '135:minuit'), (31, '135:minuit', '145')): o = O.decalque(f'plan{n}', O.plan_maison(n), 1.72, 1.29, (1.92, 2.965, 1.78), (90, 0, 0), .28); O.montrer(o, f, (a, b))
    p['apres'] = lambda: nombres(f, [('karim', [('135', '9391')], 95, dict(taille=.8, plages=[('135', '137')]))]); return {**p, 'plan': (1.92, 2.90, 1.78), 'pl_g': (.72, 2.30, 0), 'pl_d': (2.75, 2.05, 0), 'poele': (2.24, 2.90, 1.27), 'dev': (.9, 1.75, 0), 'dev2': (1.95, 1.75, 0)}


f.decor('F', chez_leo, cast={'hero_n': dict(noir=True)})
P('F', 134, va((1.2, -1.6, 1.72), (1.35, -1.1, 1.72), (1.65, 2.6, 1.62), 27), hero='repos|menton /think @pl_g >plan')
P('F', '134:Quelqu-0.1', pres('hero', 1.35, 6, v=.03, lens=34), hero='repos|index_haut /scared >cam')
P('F', 135, va((1.95, .2, 1.70), (1.95, .7, 1.72), (1.95, 2.9, 1.76), 30), hero=None)
P('F', '135:La#1-0.1', va((1.55, -1.1, 1.72), (1.6, -.8, 1.72), (1.75, 2.6, 1.62), 28), hero='tend|repos /stern +feutre|- @pl_g >plan', karim='tend|repos /stern +feutre|- @pl_d >plan')
P('F', '135:À-0.1', va((1.92, .9, 1.76), (1.92, .5, 1.76), (1.92, 2.9, 1.76), 30), hero=None, karim=None)
P('F', 136, pres('karim', 1.40, 4, v=.03, lens=34), karim='pointe|repos /suspicious +-|feutre @pl_d >cam')
P('F', 137, va((.75, -.3, 1.66), (.75, -.1, 1.66), (.80, 2.0, 1.35), 31), karim=None, hero='hausse|hausse /stern +-|- @dev >cam ; [137:glisse] bras_haut|bras_haut /shock ~choc ; [137:part] tend|tend /pained ~penche')
P('F', 138, pres('karim', 1.45, -8, v=.03, lens=34), hero=None, karim='pointe|repos /think +feutre|- @(2.72,2.25) >poele')
P('F', 139, duo('hero', 'karim', 2.35, 0, v=.02, lens=30), hero='index_haut|gobelet /calm +-|feutre ~droit @dev >karim', karim='repos|repos /suspicious +-|- @dev2 >hero')
P('F', '139:Il#1-0.1', objet('poele', 1.05, 0, 4, lens=40, av=.14), hero=None, karim=None)
P('F', 140, va((2.24, 1.85, 1.32), (1.94, .55, 1.74), (2.24, 2.9, 1.28), 32, vise2=(1.92, 2.9, 1.76)))
P('F', 141, pres('karim', 1.55, 0, v=.14, lens=32), karim='hausse|repos /tired ~assis @a_o >cam')
P('F', 142, pres('hero_n', 1.22, 4, v=.05, lens=30), karim=None, hero_n='bras_haut|bras_haut /stern @milieu >cam')
P('F', 143, pres('karim', 1.35, 0, v=.14, lens=34), hero_n=None, karim='repos|repos /shock ~assis @a_o >cam')
P('F', 144, pres('hero_n', 1.25, 0, v=.05, lens=34), karim=None, hero_n='repos|index_haut /sly @milieu >cam')
f.jouer()
