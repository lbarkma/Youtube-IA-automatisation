# Chapitre 9 (répliques 258 à 299) : l'hôpital, le camion, la troisième coloc, le dimanche à quatre assiettes, Odette. Voir scripts/blender/mise_en_scene.py.
import math
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import roles as RO
from commun import ASS, CHI, KID, cuisine, gerard, lampe, lieu, nombres
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan
def places(p): return {k: v for k, v in p.items() if isinstance(v, tuple) or callable(v)}


# ---------------------------------------------------------------- A : la chambre d'hôpital
def chambre(s, f):
    import bpy
    p = lieu(s, f, 'hopital')
    for o in bpy.data.objects:   # trop de blanc sur blanc
        if o.type == 'LIGHT': o.data.energy *= .62
    return {**places(p), 'plaf': (.2, 1.2, 2.9), 'mt_v': (-.15, 1.95, .80)}


f.decor('A', chambre, cast={'mamie': dict(robe=True), 'maman': dict(age=True)})
P('A', 258, va((-.15, -2.35, 1.80), (-.15, -2.1, 1.75), (-.15, 1.7, 1.18), 24), hero='repos|gratte /tired ~assis @lit_g >mamie', mamie='repos|repos /tired ~assis @lit_d >hero')
P('A', '258:Le-0.1', pres('pompier', 1.40, 8, v=.02, lens=33), hero=None, mamie=None, pompier='v|poing /stern @pompier >cam')
P('A', '258:une-0.1', va((-.9, -2.35, 1.75), (-.7, -2.2, 1.72), (.45, 1.0, 1.25), 26), pompier='index_haut|poing /stern @(-.45,-.25) >d', mamie='repos|repos /nervous ~assis @lit_d >g')
P('A', '258:Il-0.1', pres('mamie', 1.75, 0, v=.10, lens=34), pompier=None, mamie='sangle|repos /nervous ~assis @lit_d >g ; [258:regardant] hausse|repos /sly >cam')
P('A', 259, va((-.15, -1.75, 1.62), (-.15, -1.45, 1.60), (-.15, 1.4, 1.12), 27), maman='tend|tend /sad ~assis @maman >cam', hero='repos|repos /tired ~assis @lit_g >maman', mamie='repos|repos /tired ~assis @lit_d >maman')
P('A', '259:et-0.1', va((.25, .75, 1.35), (.15, .95, 1.28), (-.15, 1.95, .78), 38), maman=None, hero=None, mamie=None)
P('A', 260, pres('maman', 1.35, 6, v=.03, lens=34), maman='repos|repos /sad ~assis @maman >(1.2,-1,.9)')
P('A', 261, pres('hero', 1.75, 0, v=.10, lens=35), maman=None, hero='repos|repos /triste ~assis @lit_g >cam')
P('A', 262, duo('maman', 'hero', 2.35, 6, v=.04, lens=30), maman='tend|coeur /triste ~assis @maman >hero', hero='repos|repos /sad ~assis @lit_g >maman')
P('A', 263, pres('hero', 1.60, 10, v=.08, lens=35), maman=None, hero='repos|repos /larme ~assis @lit_g >d')
P('A', '263:dans-0.1', pres('maman', 1.20, 4, v=.03, lens=35), hero=None, maman='repos|coeur /gonfle ~assis @maman >cam')
P('A', 264, va((-1.6, -2.2, 1.72), (-1.4, -2.1, 1.72), (1.9, -.35, 1.45), 26), maman='repos|coeur /sad ~droit @(.6,-.7)->fenetre >(3.2,-.4,1.6)')
P('A', '264:Alors-0.1', pres('hero', 1.70, -8, v=.10, lens=34), maman=None, hero='repos|repos /think ~assis @lit_g >mamie')
P('A', 265, duo('hero', 'mamie', 3.1, 0, v=.10, lens=31), hero='tend|repos /neutral ~assis @lit_g >mamie', mamie='repos|repos /calm ~assis @lit_d >plaf')
P('A', "265:L'ampoule-0.1", pres('hero', 1.60, 6, v=.08, lens=35), mamie=None, hero='index_haut|repos /suspicious ~assis @lit_g >mamie')
P('A', 266, pres('mamie', 1.75, -4, v=.12, lens=34), hero=None, mamie='hausse|repos /calm ~assis @lit_d >plaf')
P('A', '266:Les-0.1', pres('mamie', 1.50, 8, v=.10, lens=36), mamie='repos|index_haut /sly ~assis @lit_d >cam')
P('A', 267, pres('hero', 1.55, 4, v=.08, lens=34), mamie=None, hero='hausse|hausse /shock ~assis @lit_g >mamie')
P('A', 268, pres('mamie', 1.45, -6, v=.10, lens=36), hero=None, mamie='repos|repos /triste ~assis @lit_d >(.9,-.6,.7) ; [268:raison] repos|coeur /smile_closed')
P('A', 269, pres('hero', 1.50, 6, v=.08, lens=36), mamie=None, hero='repos|coeur /larme ~assis @lit_g >mamie')
P('A', 270, duo('mamie', 'hero', 2.95, 0, v=.10, lens=32), hero='repos|coeur /larme ~assis @lit_g >mamie', mamie='tend|repos /smile_closed ~assis @lit_d >hero')


# ---------------------------------------------------------------- B : le camion devant la maison
def camion(s, f):
    import decor_vehicules as DV, objets as O
    p = lieu(s, f, 'dehors', garage=90, voiture=True, porte=75); DV.camion((5.6, -9.0, 0), 180, porte=0, longueur=6.5, texte='GEORGES DÉMÉNAGE', cabine='#e8503a')
    for n, a, b in ((1, '276:signe-0.1', '276:qui'), (2, '276:qui', '276:Et')): o = O.decalque(f'contrat{n}', O.contrat(n), 1.10, .90, (-1.2, -7.4, 1.46), (90, 0, 0), .35); O.montrer(o, f, (a, b))
    return {**places(p), 'h': (.10, -6.25, .10), 'k': (-.95, -6.25, .10), 'pr': (1.55, -6.25, .10), 'm': (.75, -6.25, .10), 'mais': (.5, 0, 2.6), 'cam_v': (5.0, -8.6, 1.9), 'gara': (5.6, -.4, 1.2)}


f.decor('B', camion, cast={'mamie': dict(), 'karim': dict(cire=True), 'maman': dict(age=True)})
P('B', 271, va((-3.6, -10.9, 1.95), (-3.2, -10.5, 1.90), (2.6, -6.2, 1.55), 25), hero='repos|repos /tired @(-1.7,-6.25,.10)->(-.4,-6.25,.10) >d', mamie='repos|repos /calm +-|sac @(-.6,-6.25,.10)->(.75,-6.25,.10) >d')
P('B', '271:le#1-0.1', va((-1.4, -10.4, 1.85), (-.6, -10.6, 1.85), (5.4, -8.2, 1.75), 26), hero=None, mamie=None)
P('B', '271:et-0.1', pres('proprio', 1.50, 8, v=.02, lens=32), proprio='tend|repos /sad @pr >cam')
P('B', 272, duo('proprio', 'mamie', 2.35, 0, v=.05, lens=29), proprio='hausse|hausse /sad @pr >mamie', mamie='repos|repos /calm +-|sac @m >proprio')
P('B', '272:Quatre-0.1', pres('proprio', 1.30, 10, v=.03, lens=34), mamie=None, proprio='v|v /tired >cam ; [272:plus] repos|repos /sad >mais')
P('B', 273, va((-.4, -8.3, 1.55), (-.3, -8.0, 1.60), (.6, .0, 2.4), 25), proprio=None)
P('B', '273:Je#1-0.1', pres('karim', 1.45, 4, v=.03, lens=33), karim='repos|repos /tired +carton_h|- @k >cam')
P('B', '273:Et-0.1', duo('karim', 'hero', 2.30, 0, v=.04, lens=29), karim='repos|menton /think +-|- @k >mais ; [273:même] repos|menton /grin >hero', hero='menton|repos /think @h >mais ; [273:même] menton|repos /grin >karim')
P('B', 274, pres('karim', 1.25, -6, v=.03, lens=34), hero=None, karim='coeur|coeur /grin @k >cam')
P('B', 275, pres('hero', 1.30, 8, v=.03, lens=33), karim=None, hero='montre|repos /sly +cle_voiture|- @h >cam')
P('B', '275:voiture-0.1', va((3.4, -5.0, 1.62), (3.7, -4.5, 1.60), (5.8, 1.0, .95), 27), hero=None)
P('B', 276, duo('hero', 'proprio', 2.40, 0, v=.05, lens=29), hero='tend|repos /stern +-|contrat_loc @(.55,-6.25,.10) >proprio', proprio='hausse|hausse /shock @pr >hero')
P('B', '276:signe-0.1', va((-1.2, -8.75, 1.50), (-1.2, -8.62, 1.48), (-1.2, -7.4, 1.46), 34), hero=None, proprio=None)
P('B', '276:Et-0.1', duo('hero', 'mamie', 2.35, 0, v=.06, lens=29), hero='tend|repos /smile +-|contrat_loc @h >mamie', mamie='repos|repos /suspicious +-|sac @(1.15,-6.25,.10) >hero')
P('B', 277, pres('hero', 1.25, 4, v=.03, lens=34), mamie=None, hero='tend|repos /grin +-|contrat_loc @h >cam')
P('B', '277:Il-0.1', va((-.4, -8.55, 1.62), (-.4, -8.35, 1.62), (-.4, -6.25, 1.36), 27), hero='repos|v /grin +-|contrat_loc @h >cam', karim='volant|volant /laugh @k >cam')
P('B', 278, pres('mamie', 1.35, -4, v=.10, lens=33), hero=None, karim=None, mamie='repos|pointe /suspicious +-|sac @(1.15,-6.25,.10) >cam_v ; [278:camion] repos|repos /triste >hero')
P('B', 279, pres('demenageur', 1.50, 6, v=.02, lens=32), mamie=None, demenageur='hausse|hausse /tired @(3.6,-6.35,.10) >cam')
P('B', '279:il#1-0.1', va((-.6, -9.4, 1.70), (-.7, -9.1, 1.70), (1.3, -5.6, 1.40), 26), demenageur='gobelet|gobelet /tired +-|carton_c @(3.2,-6.35,.10)->portail_h >cam', mamie='victoire|victoire /grin +-|- @(-.35,-6.3,.10) >demenageur')


# ---------------------------------------------------------------- C : le dimanche suivant
def dimanche(s, f):
    import decor_mamie as DM, decor_mamie_lieux as ML, objets as O
    p = cuisine(s, f, 'adulte', couvert=False, chaud=True, casq=False, gateau=False)
    import bpy; from mathutils import Vector
    for o in list(bpy.data.objects):   # le verre du milieu : la place du gâteau
        if o.name.split('.')[0] in ('ve', 've_c') and math.hypot(*[(b := o.matrix_world @ (sum((Vector(v) for v in o.bound_box), Vector()) / 8)).x, b.y - .30]) < .2: bpy.data.objects.remove(o)
    for x, y, a in ((-.62, 1.32, 18), (.62, 1.32, -18)): DM.chaise('chf', (x, y + .07, 0), a, '#d8985a', '#e87a8a')
    for i, (x, y, pl) in enumerate(((-.44, .58, 0), (.46, .62, 1), (-.28, 1.0, 1), (.28, 1.0, 1))):
        a = DM.assiette((x, y, .752), bool(pl), .85) if pl else O.assiette_raisins((x, y, .752))
        if not pl: b = DM.assiette((x, y, .752), True, .85); O.montrer(b, f, ('280', '282-0.1'), ('292:mange-0.1', '300')); O.montrer(a, f, ('282-0.1', '292:mange-0.1'))
    g = ML.gateau_emballe((0, .30, .752), '8 MARS', -4, True, 1.15); O.montrer(g, f, ('280', '282-0.1')); c5 = O.gateau((0, .30, .752)); O.montrer(c5, f, ('282-0.1', '300'))
    c = DM.casquette((-2.88, .92, 1.62), 90, 1.0); c.rotation_euler = (1.45, 0, 1.5708); O.boite_gerard((.38, 2.90, 1.155), 1.0)
    gerard(s, f, (.38, 2.885, 1.21), (('280', 'fier'), ('294', 'rond'), ('299', 'juge')), .36, regard=[('280', 0), ('294', -1), ('299:Alors', 1)]); gerard(s, f, (-.06, 2.90, 1.17), (('299', 'juge'),), .30, plages=[('299:Alors-0.1', '300')], nom='perroquet', bec='crochu', regard=[('299', -1)], couleurs={'corps': '#3ab04a', 'aile': '#2f8ad8', 'clair': '#ffe04a', 'raie': '#e8503a', 'tete': '#e8503a', 'cou': '#ffc62e', 'cou2': '#ff8a2a', 'bec': '#fff0c0', 'pattes': '#7a7a8a'})
    lampe(s, f, (.95, 1.0, 2.15), 10, .3, '#ff3040', plages=[('283', '284'), ('293', '294')])
    return {**places(p), 'mam': (-.62, 1.32, .50), 'kar': (.62, 1.32, .50), 'cq': (-2.86, .92, 1.66), 'gv': (.38, 2.9, 1.38), 'ha': (.98, .62, 2.35), 'pg': (0, .30, .84), 'ra': (-.44, .56, .78), 'por': (2.2, -2.9, 1.5), 'mv': (1.25, -.75, 0)}


f.decor('C', dimanche, cast={'maman': dict(age=True), 'karim': dict()})
P('C', 280, va((.15, -2.55, 1.95), (.10, -2.2, 1.90), (0, .9, 1.12), 24), hero='repos|gobelet /smile +-|fourchette ~assis @leo >karim', mamie='tend|repos /smile ~assis @mamie_s >maman', maman='repos|repos /smile ~assis @mam >mamie', karim='repos|gobelet /laugh +-|fourchette ~assis @kar >hero')
P('C', '280:cheminée-0.3', va((-.9, -.6, 1.62), (-1.1, -.4, 1.58), (-2.5, .35, 1.05), 28), hero=None, mamie=None, maman=None, karim=None)
P('C', '280:et-0.1', va((.12, 1.35, 1.52), (.14, 1.7, 1.48), (.38, 2.95, 1.36), 34))
P('C', 281, va((.10, -.75, 1.42), (.05, -.60, 1.36), (0, .30, .84), 34))
P('C', '281:Cinquante-0.1', va((-.05, -.95, 1.55), (-.05, -.75, 1.54), (0, 1.32, 1.22), 27), maman='repos|croise_b /laugh ~assis @mam >karim', karim='victoire|victoire /shock ~assis @kar >cam')
P('C', 282, va((-.62, -.20, 1.28), (-.58, -.08, 1.24), (-.44, .56, .78), 36), maman=None, karim=None)
P('C', '282:Et-0.1', va((-.2, -1.55, 1.52), (-.2, -1.35, 1.50), (.10, .75, 1.14), 27), hero='repos|gobelet /smile ~assis @leo >mamie', mamie='bouche|repos /smug ~assis @mamie_s >maman', maman='repos|repos /smile ~assis @mam >mamie')
P('C', 283, pres('hero', 1.30, 24, v=.03, lens=35), mamie=None, maman=None, hero='repos|repos /think ~assis @leo >mamie ; [283:juste] repos|repos /nervous >ha')
P('C', 284, pres('mamie', 1.50, -12, v=.14, lens=34), hero=None, mamie='gobelet|repos /stern +fourchette|- ~assis @mamie_s >(.4,.3,.8)')
P('C', 285, pres('hero', 1.35, 18, v=.02, lens=34), mamie=None, hero='repos|gobelet /suspicious +-|fourchette ~assis @leo >mamie')
P('C', 286, pres('mamie', 1.45, -8, v=.14, lens=35), hero=None, mamie='gobelet|repos /calm +fourchette|- ~assis @mamie_s >cam ; [286:casquette] pointe|repos /smile_closed +-|- >cq')
P('C', '286:pour-0.1', va((-1.2, .55, 1.66), (-1.6, .65, 1.68), (-2.88, .92, 1.64), 36), mamie=None)
P('C', 287, pres('hero', 1.25, 26, v=.02, lens=35), hero='repos|repos /think ~assis @leo >cq')


# ---------------------------------------------------------------- D : le portail, vu cette fois par Papi
def portail(s, f):
    p = lieu(s, f, 'dehors', heure='soir')
    p['apres'] = lambda: nombres(f, [('leo8_b', [('287', '1')], KID, dict(taille=1.25, plages=[('288', '288:lisait-0.3')], pulse=[('288:cheveux', '288:lisait-0.3')]))])
    return {**places(p), 'pa': (.42, -6.15, .10), 'le': (1.34, -6.18, .10), 'haut_l': (1.34, -6.18, 2.0)}


f.decor('D', portail, cast={'papi': dict(bas=True), 'papi_n': dict(nu=True), 'leo8_b': dict(basse=True), 'papi_v': dict(nu=True)})
P('D', '287:Et-0.1', va((1.35, -10.4, 1.75), (1.15, -9.9, 1.70), (.85, -5.6, 1.45), 27), papi='repos|repos /calm ~accroupi @pa >haut_l')
P('D', '287:portail-0.1', pres('papi', 1.35, 12, v=.0, lens=35), papi='repos|repos /triste ~accroupi @pa >haut_l')
P('D', 288, va((.55, -7.4, 1.42), (.70, -7.5, 1.44), (1.34, -6.15, 1.30), 30), papi=None, leo8_b='repos|repos /smile @le >cam')
P('D', '288:lisait-0.3', va((.98, -8.45, 1.35), (.95, -8.2, 1.33), (.88, -6.1, 1.20), 32), papi_n='tend|tend /larme ~accroupi @(.88,-6.0) >cam', leo8_b='tend|tend /neutral @(.90,-6.28) >dos')
P('C', 289, pres('hero', 1.25, 16, v=.02, lens=35), hero='repos|repos /triste ~assis @leo >(.0,.3,.8)')


# ---------------------------------------------------------------- E : ce soir-là, l'évier
def evier(s, f): p = cuisine(s, f, 'adulte', heure='soir', couvert=False, chaud=False, casq=False, gateau=False); return {**places(p), 'ev': (2.05, .55, 0), 'cote_e': (1.15, .85, 0)}


P('C', 290, pres('mamie', 1.55, -10, v=.14, lens=34), hero=None, mamie='repos|repos /triste ~assis @mamie_s >cq')
P('C', "290:C'est-0.1", va((-1.5, .60, 1.66), (-1.8, .68, 1.67), (-2.88, .92, 1.64), 38), mamie=None)
f.decor('E', evier, cast={'papi_n': dict(nu=True)})
P('E', '290:Et-0.1', va((-.3, -1.4, 1.62), (.0, -1.2, 1.62), (1.95, .55, 1.42), 30), papi_n='gobelet|frotte /triste +verre|torchon @ev >cam')
P('C', '290:Il#3-0.1', pres('mamie', 1.35, 4, v=.12, lens=36), mamie='repos|coeur /larme ~assis @mamie_s >cam')
P('C', 291, pres('hero', 1.25, 20, v=.02, lens=35), mamie=None, hero='repos|repos /sad ~assis @leo >mamie')
P('C', 292, pres('mamie', 1.50, -6, v=.14, lens=34), hero=None, mamie='hausse|repos /smile_closed ~assis @mamie_s >hero')
P('C', '292:mange-0.1', va((-.05, -1.45, 1.52), (-.05, -1.25, 1.50), (0, .68, 1.16), 28), hero='repos|repos /triste ~assis @leo >mamie', mamie='tend|repos /smile ~assis @mamie_s >hero')
P('C', 293, pres('hero', 1.30, 14, v=.0, lens=35), mamie=None, hero='repos|gobelet /smile_closed +-|fourchette ~assis @leo >(-.4,.5,.75)')
P('C', '293:Je#1-0.1', pres('hero', 1.12, 6, v=.02, lens=35), hero='repos|gobelet /larme +-|fourchette ~assis @leo >(-.4,.5,.75) ; [293:chaud] repos|bouche /relief')
P('C', 294, va((.05, -2.1, 1.75), (.05, -1.9, 1.72), (0, .85, 1.18), 26), hero='repos|gobelet /shock +-|fourchette ~assis @leo >por', mamie='repos|repos /shock ~assis @mamie_s >por', maman='repos|repos /shock ~assis @mam >por', karim='repos|bouche /shock ~assis @kar >por')


# ---------------------------------------------------------------- F : la porte, Odette
def porte(s, f):
    p = lieu(s, f, 'dehors', porte=85); p['apres'] = lambda: nombres(f, [('odette', [('295', '6000')], 95 + 45, dict(taille=1.15, plages=[('299-0.1', '299:Alors')], pulse=[('299:écrit', '299:Alors')]))])
    gerard(s, f, (1.36, -1.72, 1.24), (('295', 'fier'), ('296', 'indigne'), ('298', 'juge')), .26, plages=[('295-0.1', '299:Alors-0.05')], nom='perroquet', bec='crochu', regard=[('295', 0)], couleurs={'corps': '#3ab04a', 'aile': '#2f8ad8', 'clair': '#ffe04a', 'raie': '#e8503a', 'tete': '#e8503a', 'cou': '#ffc62e', 'cou2': '#ff8a2a', 'bec': '#fff0c0', 'pattes': '#7a7a8a'})
    import decor_mamie_lieux as ML; ML.valise((1.74, -1.58, .02), -10)   # la troisième, celle qui ne tient pas dans ses mains
    return {**places(p), 'od': (1.10, -1.62, .02), 'v1': (1.95, -1.75, .02), 'mm': (.05, -1.50, .02), 'll': (-.85, -1.50, .02)}


f.decor('F', porte, cast={'odette': dict(paille=True)})
P('F', 295, va((1.6, -5.0, 1.60), (1.45, -4.5, 1.58), (1.05, -1.4, 1.22), 28), mamie=None, maman=None, karim=None, hero=None, odette='repos|repos /smug +valise|valise @od >cam')
P('F', '295:trois-0.2', pres('odette', 1.55, 4, v=.10, lens=33), odette='repos|repos /smug +valise|valise @od >cam')
P('F', 296, pres('odette', 1.40, -4, v=.12, lens=34), odette='mains_hanches /angry +-|- @od >cam')
P('F', 297, pres('mamie', 1.35, 6, v=.12, lens=38), odette=None, mamie='repos|bouche /shock @mm >cam')
P('F', 298, va((.2, -4.4, 1.60), (.1, -4.1, 1.58), (.15, -1.5, 1.28), 27), mamie='repos|gratte /nervous @mm >odette', odette='tend|repos /stern +valise|- @od >mamie', hero='tend|tend /nervous @ll >odette')
P('F', "298:C'est-0.1", pres('hero', 2.1, 6, v=-.16, lens=31), mamie=None, odette=None, hero='repos|repos /pained +valise|valise ~effort @ll >cam')
P('F', 299, pres('odette', 1.75, 0, v=.34, lens=30), hero=None, odette='mains_hanches /smug +-|- @od >cam')
P('C', '299:Alors-0.1', va((.30, 1.15, 1.55), (.36, 1.45, 1.50), (.45, 2.95, 1.38), 32), karim=None, maman=None)
P('C', '299:chercher-0.1', va((.6, -2.6, 1.72), (.55, -2.3, 1.70), (.30, .4, 1.28), 26), hero='repos|repos /smile_closed +assiette_propre|- ~droit @mv >cam', mamie='repos|repos /laugh ~assis @mamie_s >maman', maman='repos|croise_b /laugh ~assis @mam >karim', karim='repos|gobelet /grin ~assis @kar >maman')
f.jouer()
