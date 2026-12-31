# Première minute de « MAMIE » : le 3 au-dessus de Mamie, puis Léo petit qui découvre ses chiffres. Voir scripts/blender/mise_en_scene.py.
# La scène 0 est rejouée à l'identique plus tard dans le film : décor A, places et caméras à reprendre tels quels.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]; REPO = str(ICI.parents[4])
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan
KID, ASS = 330, 125   # haut de la tête d'un enfant debout (px du dessin) ; de combien elle descend assise


def nombres(f, L):
    """Pose les chiffres rouges, orange, verts au-dessus des têtes : L = [(perso, clés, haut, options)]."""
    from chiffres_toi import Chiffres, ORANGE, ROUGE, VERT
    N = Chiffres(f.s.sc, f.s.C, REPO, dossier='/tmp/chiffres_mamie', couleur=lambda n: ROUGE if n < 10 else ORANGE if n < 1000 else VERT)
    for q, c, h, k in L: N.poser(q, [(f.t(t) if isinstance(t, str) else t, v) for t, v in c], haut=h, **{'fois': False, **{a: ([(f.t(x) - f.av, f.t(y) - f.av) for x, y in b] if a in ('plages', 'pulse') else b) for a, b in k.items()}})
    N.installer()


# ---------------------------------------------------------------- A : la cuisine de Mamie, aujourd'hui
def cuisine(s, f):
    import decor_mamie as DM, decor_village_interieurs as VI, objets as O
    p = DM.cuisine(s.sc, 'adulte'); VI.lumiere(s.sc, 'jour'); a = DM.assiette((-.44, .62, .752), True); O.montrer(a, f, ('2:refroidit-0.05', '3'))
    p['apres'] = lambda: nombres(f, [('mamie', [('0-0.6', '3')], 118, dict(fois=True, taille=1.2, pulse=[('0:FOIS', '1'), ('1:écrit', '1:reste')], plages=[('0', '1:reste-0.1'), ('2', '2:refroidit-0.05')])), ('mamie', [('0', '3')], 80, dict(fois=True, taille=.95, pulse=[('1:reste', '2')], plages=[('1:reste-0.1', '2')])), ('mamie', [('0', '3')], 112, dict(fois=True, taille=.8, plages=[('2:refroidit-0.05', '3')]))])
    return {**p, 'sert': (-.40, 1.50, 0), 'table_n': (.92, 1.42, 0), 'chaud': (1.55, 1.72, 0), 'tete_leo': (-.98, .62, 2.3)}


f.decor('A', cuisine)
P('A', 0, va((-.92, -1.25, 1.62), (-.80, -.98, 1.62), (.28, 1.55, 1.34), 25, fstop=10), hero='repos|gobelet /smile +-|fourchette ~assis @leo >dos', mamie='repos|salut /smile_closed ~droit @table_n >cam')
P('A', '0:FOIS', va((.30, .52, 1.60), (.50, .72, 1.61), (1.55, 1.72, 1.66), 30), hero=None, mamie='repos|coeur /smile @chaud >cam')
P('A', 1, pres('hero', 1.45, 78, lens=34), hero='repos|gobelet /shock +-|fourchette ~assis @leo >mamie', mamie=None)
P('A', '1:écrit-0.1', va((.02, .30, 1.60), (.12, .42, 1.62), (1.55, 1.72, 1.64), 30), mamie='repos|repos /smile @chaud >dos', hero=None)
P('A', '1:reste-0.1', pres('mamie', 1.62, -48, h=.02, v=.24, lens=34, av=.34), mamie='paume|repos /smile +assiette_chaude|- >cam')
P('A', 2, epaule('hero', 'mamie', -1, recul=1.35, ecart=1.35, h=.10, lens=30), hero='repos|gobelet /shock +-|fourchette ~assis @leo >mamie', mamie='repos|paume /calm +-|assiette_chaude @sert >tete_leo ; [2:Mange] repos|paume /smile +-|assiette_chaude >hero')
P('A', '2:refroidit-0.05', va((1.26, -.24, 1.74), (1.10, -.14, 1.72), (-.70, .98, 1.47), 27), hero='repos|gobelet /nervous +-|fourchette ~assis @leo >mamie', mamie='tend|repos /smile_closed +-|- @sert >hero ; [2:refroidit+0.35] repos|coeur /smile_closed')


# ---------------------------------------------------------------- B : la même cuisine, vingt-deux ans plus tôt
def cuisine_bebe(s, f):
    import decor_mamie as DM, decor_village_interieurs as VI
    p = DM.cuisine(s.sc, 'bebe'); VI.lumiere(s.sc, 'jour')
    p['apres'] = lambda: nombres(f, [('maman', [('3', '21000')], 95 + ASS, dict(taille=.68, plages=[('3', '3:Au')])), ('papa', [('3', '19800')], 95 + ASS, dict(taille=.68, plages=[('3', '3:Au')]))])   # jamais ceux de Mamie et de Papi
    return p


f.decor('B', cuisine_bebe, cast={'leo3_b': dict(bebe=True), 'mamie_j': dict(jeune=True), 'papi_v': dict(bas=True), 'maman': dict(manteau=False)})
P('B', 3, va((.10, .72, 1.42), (.06, .58, 1.40), (0, -.55, 1.12), 34), leo3_b='gobelet|repos /laugh +cuillere_puree|- ~assis @bebe >cam')
P('B', '3:ces-0.1', va((-.42, -.62, 1.52), (-.34, -.50, 1.52), (.80, 1.02, 1.46), 26), leo3_b=None, maman='repos|salut /smile_closed ~assis @maman >cam', papa='salut|repos /grin ~assis @papa >cam')
P('B', '3:Au-0.1', va((-.35, .62, 1.38), (-.28, .50, 1.36), (0, -.55, 1.14), 34), maman=None, papa=None, leo3_b='victoire|bras_haut /shock +-|- ~assis @bebe >(.5,1.2,2.2) ; [3:demander] bras_haut|victoire /laugh >(-.5,1.2,2.2)')
P('B', '3:quoi-0.1', va((.96, -.13, 1.36), (.88, -.07, 1.35), (-.82, .93, 1.22), 30), leo3_b=None, mamie_j='repos|salut /smile_closed ~assis @mamie >cam', papi='repos|repos /smile ~assis @papi >cam ; [3:quoi+0.12] repos|visiere /smile')
P('B', '3:parce-0.1', va((.02, .60, 1.36), (.0, .46, 1.34), (0, -.55, 1.16), 33), mamie_j=None, papi=None, leo3_b='pointe|repos /talk ~assis @bebe >(.6,1.2,1.7) ; [3:savais] hausse|hausse /grin >cam')

# ---------------------------------------------------------------- C : la maternelle, le jour de la rentrée
TOUS = {f'h{i:02d}': n for i, n in zip(range(1, 18), (152, 167, 158, 163, 151, 169, 155, 160, 154, 166, 157, 162, 153, 168, 159, 164, 156))}
MUR = (('160', -2.30, 1.72, .30), ('152', -1.62, 1.66, .27), ('167', -.98, 1.74, .28), ('158', -2.34, 1.34, .27), ('163', -1.66, 1.28, .30), ('151', -2.30, .95, .27))


def tableau(f, quand=None):
    """Les nombres à la craie ; quand = {texte: instant d'apparition} (sinon déjà là)."""
    import decor_ecole as DE, objets as O; L = {}
    for i, (t, x, z, h) in enumerate(MUR): L[t] = DE.craie('cr' + t, t, x, z, h, graine=i + 2)
    for i, c in enumerate('14600'):   # le nombre de Karim, chiffre par chiffre : il sort du tableau
        h = (.50, .56, .62, .74, .86)[i]; L['k%d' % i] = DE.craie(f'crk{i}', c, (-.36, -.02, .48, 1.32, 2.02)[i], (1.22, 1.26, 1.24, 1.30, 1.34)[i], h, '#ffe27a', graine=20 + i)
    L['un'] = DE.craie('cr1', '1', -1.62, .92, .30, '#ff9ab8', graine=5)
    for k, t in (quand or {}).items(): O.montrer(L[k], f, (t, f'E{f.n0 + len(f.m.L) - 1}'))
    return L


def classe(s, f):
    import decor_ecole as DE, objets as O, effets_toi as FX, math
    p = DE.maternelle(s.sc); DE.lumiere(s.sc, 'jour')
    Q = {'160': '9:dessinés-0.2', '152': '9:dessinés+0.15', '167': '9:au+0.05', '158': '9:tableau', '163': '9:tableau+0.2', '151': '9:tableau+0.4', 'un': '10', **{f'k{i}': f'9:fini{.0 + .17 * (i - 2):+.2f}' for i in range(5)}}; tableau(f, Q)
    lx, ly, _ = p['leo_t']   # le doigt qui dessine : un bâton, un escargot, un rond, dans l'air à côté de lui
    for t, c, dx in (('7:bâton', '1', -.42), ('7:escargot', '6', -.02), ('7:rond', '0', .40)):
        o = DE.craie('air' + c, c, lx - dx, 1.22, .32, '#3a7bff', graine=3, y=ly + .10); o.rotation_euler = (math.pi / 2, 0, math.pi); O.montrer(o, f, (t + '-0.1', 'E7+0.3'))
    p['apres'] = lambda: (nombres(f, [('maitresse', [('6', '160')], 95, dict(taille=1.1, plages=[('6', '7'), ('8', '8:Et')])), ('karim3', [('9:un-0.1', '14600')], KID, dict(taille=.74, plages=[('9:un-0.1', '9:que-0.1')])), ('enzo', [('10', '1')], KID, dict(taille=.95))]
                                          + [(h, [('8:Et-0.1', str(n))], KID, dict(taille=.54, plages=[('8:Et-0.1', '9')])) for h, n in TOUS.items()]), decolle(f))
    return {**p, 'pat': (-3.05, 2.35, 0), 'ec': (-.98, 3.42, 0), 'ec_mur': (2.22, 3.42, 0), 'k_fier': (.15, 1.65, 0), 'ami': (1.25, 3.10, 0), 'ami_k': (.62, 3.05, 0), 'enz': (-.10, 1.35, 0), 'plafond': (-1.05, 2.4, 6), 'maitresse_v': (-1.05, 2.95, 1.65), 'devant': (.55, 2.55, 0), 'file2': [(.55 + .02 * (-1) ** i, 2.06 - .40 * i, 0) for i in range(17)]}


def decolle(f):
    """Le doigt levé si haut que Léo quitte sa chaise (décalage de la carte, sans toucher à ses places)."""
    import math
    o = f.s.co('leo3'); a, b = f.t('4:levé-0.15'), f.t('5') - .08; F = lambda t: int(round(t * f.fps)) + 1
    for i in range(F(a), F(b) + 1):
        t = (i - 1) / f.fps - a; k = min(1, t / .22); o.delta_location = (.012 * math.sin(t * 19) * k, 0, (.21 * (1 - (1 - k) ** 3) + .018 * math.sin(t * 13)) if t > 0 else 0); o.keyframe_insert('delta_location', frame=i)
    o.delta_location = (0, 0, 0); o.keyframe_insert('delta_location', frame=F(b) + 1)


f.decor('C', classe)
f.groupe('classe', list(TOUS)); G = ['repos /smile ~assis @sieges >maitresse', 'gobelet|repos /neutral ~assis @sieges >maitresse', 'coeur /smile ~assis @sieges >voisin']
P('C', 4, va((-2.3, 3.45, 1.95), (-1.9, 3.15, 1.88), (.35, -.6, .72), 23, fstop=10), maitresse='repos|index_haut /smile @(-.55,2.45) >dos', leo3='repos /smile ~assis @leo >maitresse', karim3='repos /smile ~assis @karim >maitresse', enzo='repos /neutral ~assis @enzo >maitresse', classe=G)
P('C', '4:levé-0.25', va((1.32, .62, .74), (1.24, .50, .76), (.75, -.52, .80), 27), maitresse=None, leo3='hanche|bras_haut /laugh ~assis @leo >maitresse_v')
P('C', 5, va((.30, 3.25, 1.62), (.36, 2.95, 1.56), (.50, .35, .82), 27, fstop=9), leo3='repos|pointe /neutral ~droit @leo_t >maitresse_v', classe=['repos /neutral ~assis @sieges >leo3', 'gobelet|repos /shock ~assis @sieges >leo3', 'repos /think ~assis @sieges >leo3'], karim3='repos /shock ~assis @karim >leo3', enzo='repos /neutral ~assis @enzo >leo3')
P('C', '5:chiffres-0.1', pres('leo3', 1.15, 172, h=.05, lens=35), leo3='repos|index_haut /think @leo_t >maitresse_v')
P('C', 6, pres('maitresse', 1.45, 8, v=.16, lens=34), maitresse='coeur|repos /smile ~droit @maitresse >leo3', classe=None, karim3=None, enzo=None)
P('C', 7, pres('leo3', 1.5, 180, v=.30, lens=33, av=.06), maitresse=None, leo3='repos|index_haut /neutral @leo_t >cam ; [7:bâton-0.1] repos|pointe /neutral ; [7:escargot-0.1] repos|index_haut /think ; [7:rond-0.1] repos|index_haut /smug')
P('C', 8, pres('maitresse', 1.5, 12, v=.12, lens=33), maitresse='repos|menton /think ~droit @maitresse >plafond', leo3=None)
P('C', '8:Et-0.1', va((-.78, 3.62, 1.98), (-.66, 3.42, 1.90), (.52, 1.55, .66), 23, fstop=9), maitresse=None, leo3='mains_hanches /smug ~fier @devant >cam', classe=['repos /smile ~droit @file2 >leo3', 'repos|salut /laugh ~droit @file2 >leo3', 'coeur /smile ~droit @file2 >leo3'])
P('C', '8:parce-0.1', va((-1.9, 1.9, 1.15), (-1.9, .75, 1.12), (.55, 1.75, .98), 28, vise2=(.55, .60, .98), fstop=9), classe=['repos|pointe /laugh ~droit @file2 >(-1.9,1.3,1.6)', 'repos|index_haut /shock ~droit @file2 >voisin', 'gratte /think ~droit @file2 >(.5,3.5,2.0)', 'mains_bouche /laugh ~droit @file2 >voisin'])
P('C', 9, va((-.55, 1.35, 1.16), (-.80, 1.62, 1.16), (-1.50, 3.9, 1.26), 27, fstop=8), classe=None, leo3='repos|bras_haut /smile +-|craie ~droit @ec >gg')
P('C', '9:un-0.1', pres('karim3', 1.35, 178, v=.20, lens=34), leo3=None, karim3='mains_hanches /smile ~fier @k_fier >cam')
P('C', '9:que-0.1', va((.95, .95, 1.36), (1.40, .75, 1.38), (.92, 3.9, 1.26), 24, vise2=(1.18, 3.9, 1.26), fstop=9), karim3=None, leo3='bras_haut|repos /pained +craie|- ~droit @ec_mur >gg')
P('C', "9:s'appelait-0.1", pres('karim3', 1.0, 176, v=.02, lens=36), leo3=None, karim3='pouce /laugh ~fier @k_fier >cam')
P('C', '9:décidé-0.2', duo('leo3', 'karim3', 1.35, 0, v=.10, lens=33), leo3='repos|repos /shock +craie|- ~droit @ami >karim3', karim3='tend|coeur /laugh ~penche @ami_k >leo3 ; [9:meilleurs] coeur|tend /smile_closed')
P('C', 10, pres('enzo', 1.35, 178, v=.20, lens=34), leo3=None, karim3=None, enzo='repos /neutral ~droit @enz >(-.1,3.5,2.6) ; [10:avait] repos|index_haut /think >(-.1,3.5,2.6) ; [10:tout-0.1] hausse /sad >cam')
P('C', '10:pleuré-0.2', pres('enzo', 1.12, 172, v=.16, lens=34), enzo='poing|poing /cry ~droit @enz >cam')


# ---------------------------------------------------------------- D : le lendemain matin
def lendemain(s, f):
    import bpy, decor_ecole as DE, objets as O
    p = DE.maternelle(s.sc, enzo='vide'); DE.lumiere(s.sc, 'jour'); tableau(f); O.montrer(DE.dessin_craie('maison', -.98, 1.12, .34), f, ('11', 'E12'))
    e = next(o for o in bpy.data.objects if o.name.startswith('pr_ENZO')); O.montrer(e, f, ('10', '11:nouvelle-0.1')); return {**p, 'pat_m': (-3.72, -.62, 0), 'pat_e': (-3.72, -.26, 0), 'pat_l': (-3.15, -1.75, 0), 'un': (-1.62, 3.85, .92)}


f.decor('D', lendemain)
P('D', '10:Et-0.1', va((-2.55, -.55, 1.22), (-2.85, -.78, 1.20), (-4.55, -1.18, 1.02), 30))
P('D', "10:n'est-0.1", va((-3.30, -1.10, 1.16), (-3.45, -1.13, 1.16), (-4.55, -1.20, 1.14), 34))
P('D', 11, va((-2.05, -1.55, 1.52), (-2.20, -1.45, 1.50), (-4.05, -.66, 1.36), 28), maitresse='repos|pointe /smile_closed ~droit @pat_e >cam')
P('D', '11:enfants-0.1', va((-1.12, 2.15, 1.18), (-1.05, 2.35, 1.17), (-.98, 3.9, 1.14), 34), maitresse=None)
P('D', '11:nouvelle-0.1', pres('maitresse', 1.55, 66, v=-.16, lens=33), maitresse='paume|index_haut /laugh +etiquette_enzo|- ~droit @pat_m >cam')
P('D', 12, va((-1.95, -1.05, 1.20), (-2.10, -1.08, 1.18), (-4.2, -1.45, .98), 30), maitresse=None, leo3='repos|menton /think ~droit @pat_l >patere_enzo')
P('D', '12:petit-0.1', objet('un', 1.35, 0, 4, lens=40, av=.22))
P('D', '12:Même-0.1', pres('leo3', 1.0, 58, lens=36, av=.16), leo3='repos|menton /neutral ~droit @pat_l >(-1.6,3.8,1.0) ; [12:moi] gratte /think >cam')


# ---------------------------------------------------------------- E : le soir, les parents convoqués
def soir(s, f):
    import decor_ecole as DE
    p = DE.maternelle(s.sc, enzo='colle', soir=True); DE.lumiere(s.sc, 'soir'); tableau(f); [DE.petite_chaise('pcp', (x, 2.29, 0), 0, c) for x, c in ((.35, '#ffc62e'), (1.42, '#4fb4ff'))]
    p['apres'] = lambda: nombres(f, [('maman', [('13', '21000')], 95 + ASS, dict(taille=.85, plages=[('14', '15')])), ('papa', [('13', '19800')], 95 + ASS, dict(taille=.85, plages=[('14', '15')]))])
    return {**p, 'pa': (1.42, 2.10, .31), 'ma': (.35, 2.10, .31), 'mt': (-.85, 2.0, 0), 'l': (2.55, 2.55, 0)}


f.decor('E', soir, cast={'papa': dict(basse=75), 'maman': dict(basse=60)})
P('E', 13, va((.55, -1.15, 1.42), (.62, -.80, 1.38), (.42, 2.4, 1.12), 25, fstop=9), maitresse='supplie /nervous ~droit @mt >maman', maman='repos /nervous ~assis @ma >maitresse', papa='repos /smile ~assis @pa >maitresse')
P('E', '13:Comme-0.1', va((2.95, -.05, .92), (2.80, .10, .92), (.95, 2.10, .80), 28), maitresse=None, maman='repos /neutral ~assis @ma >papa', papa='repos /pained ~assis @pa >cam')
P('E', '13:genoux-0.15', pres('papa', 1.05, 4, v=-.10, lens=36), papa='repos /nervous ~assis @pa >g ; [13:hauteur] repos /shock >maman ; [13:oreilles] repos /pained >cam', maman=None)
P('E', 14, pres('maitresse', 1.25, -6, lens=36), maitresse='supplie /nervous ~penche @mt >cam', papa=None)
P('E', '14:au-0.1', duo('maman', 'papa', 1.75, 0, v=.10, lens=31), maitresse=None, maman='repos /think ~assis @ma >(.35,1.9,4)', papa='repos /think ~assis @pa >(1.42,1.9,4)')
P('E', 15, pres('papa', 1.35, -10, lens=35), papa='repos /think ~assis @pa >maitresse ; [15:il] repos /grin', maman=None)
P('E', '15:bien', duo('maman', 'papa', 1.55, -6, v=-.02, lens=34), maman='repos /stern ~assis @ma >papa', papa='repos /grin ~assis @pa >maitresse')
f.insert('craie0', '9:fini+0.10', "9:s'appelait-0.1", '9:fini+0.06')   # la main finit le dernier zéro sur le mur
f.insert('craie1', '10:juste', '10:tout+0.02', '9:tableau+0.5')   # « juste un bâton »
f.jouer()
