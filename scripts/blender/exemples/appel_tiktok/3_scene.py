# Scène en plus de « Papa attend ton appel » pour TikTok (212 messages jamais envoyés) : P = cuisine de Papa, G = gare. Décors et lumières de exemples/appel_1.
# Usage : FR=1,2,… python 3_scene.py P|G <sortie>   (essais : PLAN=k0,m3:.9 PCT=50)
import math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import bpy
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
from chiffres_toi import ORANGE, ROUGE, VERT, Chiffres, roule
from scene_main import Scene
s = Scene(temps, '/tmp/app'); S, co = s.plan, s.co; JS = f'/tmp/app/p_{s.dec}.json'; F0 = 1.42; PH = s.repo + '/etsi/anim3d/ph'; TMP = f'/tmp/app/tex_{s.dec}'
CH = lambda **k: Chiffres(s.sc, s.C, s.repo, dossier=f'/tmp/app/ch_{s.dec}', couleur=lambda n: VERT if n == 0 else ORANGE if n < 10 else ROUGE, **dict(dict(avance=.3), **k)); J = dict(haut=80, fois='jours')

def lineaire(ob):
    from cartes_toi import Cartes
    for fc in Cartes._fcs(ob):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
def chemin(nom, cles):
    ob = co(nom)
    for t, p in cles: ob.location = p; ob.keyframe_insert('location', frame=F(t))
    lineaire(ob)

if s.dec == 'P':
    import decor_cuisine as DK
    pl = DK.cuisine(s.sc, PH, TMP, saisons=[(1, 'hiver'), (F(R['m1']), 'ete'), (F(R['m3']), 'automne'), (F(R['m5']), 'hiver')]); DK.lumiere(s.sc); cartes_toi.INCLINE_MAX = 8.0
    s.cartes(JS, {'pere': pl['papa']}); px, py, _ = pl['papa']; TT = 1.13   # hauteur du visage, assis
    S('k1', (px + .22, py - 1.95, 1.30), (px + .18, py - 1.70, 1.28), (px + .08, py, TT + .02), lens=27, focus=co('pere'))
    S('k2', (px - .12, py - 1.45, 1.24), (px - .10, py - 1.25, 1.24), (px, py, TT + .02), lens=29, focus=co('pere'))
    S('k3', (px + .55, py - 2.35, 1.46), (px + .48, py - 2.12, 1.44), (px + .26, py, 1.24), lens=25, fstop=5.6, focus=co('pere'))
    S('m1', (px + .26, py - 2.02, 1.34), (px + .24, py - 1.92, 1.34), (px + .14, py, 1.28), lens=25, focus=co('pere'))
    S('m2', (px - .16, py - 1.60, 1.24), (px - .13, py - 1.46, 1.24), (px, py, TT + .06), lens=28, focus=co('pere'))
    S('m3', (px + .26, py - 2.02, 1.34), (px + .24, py - 1.92, 1.34), (px + .14, py, 1.28), lens=25, focus=co('pere'))
    S('m4', (px + .24, py - 1.85, 1.28), (px + .22, py - 1.62, 1.28), (px + .17, py, TT - .02), lens=27, focus=co('pere'))
    S('m5', (px + .26, py - 2.02, 1.34), (px + .24, py - 1.92, 1.34), (px + .14, py, 1.28), lens=25, focus=co('pere'))
    S('m6', (px - .14, py - 1.55, 1.24), (px - .10, py - 1.22, 1.22), (px, py, TT + .02), lens=29, focus=co('pere'))
    S('i_mot', (px - .10, py - 1.6, 1.24), (px - .10, py - 1.5, 1.24), (px + .4, py + 2, 1.2), lens=28, fstop=2)
    s.C.installer(); X = CH(avance=.35); X.poser('pere', [(0, '212'), (R['m1'], '12'), (R['m3'], '100'), (R['m5'], '211')], plages=[(R['m1'], R['m2']), (R['m3'], R['m4']), (R['m5'], R['m6'])], pulse=[(R[n], FIN[n]) for n in ('m1', 'm3', 'm5')], **J)
    VISE = {'pere': [[0, (px + .8, -3.2, .8)], [R['k2'], (px - .7, -3.2, 1.2)], [R['k3'], (px + .9, -3.0, .9)], [R['m2'], (px - .8, -3.2, 1.1)], [R['m3'], (px + .9, -3.0, .9)], [R['m6'], (px - .7, -3.2, 1.1)]]}

if s.dec == 'G':
    import decor_hall_gare as DG
    from PIL import Image, ImageDraw
    DG.hall(s.sc, PH, TMP, heure=(20, 0)); DG.lumiere_toi(s.sc, PH, soleil=.5, expo=0); cartes_toi.INCLINE_MAX = 12.0
    # la nuit : ciel bleu nuit derrière la verrière et au bout des quais, lumière chaude des lampes
    nt = s.sc.world.node_tree; b = nt.nodes['Background']
    for l in list(b.inputs['Color'].links): nt.links.remove(l)
    b.inputs['Color'].default_value = DG.hexc('#3a4aa8'); b.inputs['Strength'].default_value = .30; bpy.data.lights['soleil'].color = (.70, .80, 1); bpy.data.lights['appoint'].energy = 520; bpy.data.lights['appoint'].color = (1, .86, .66)
    hf = bpy.data.materials['halle_fond'].node_tree.nodes['Principled BSDF']; hf.inputs['Emission Strength'].default_value = .5; hf.inputs['Base Color'].default_value = DG.hexc('#27327e'); hf.inputs['Emission Color'].default_value = DG.hexc('#27327e')
    vb = bpy.data.materials['verriere'].node_tree
    for n in vb.nodes:
        if n.type == 'BSDF_PRINCIPLED': n.inputs['Emission Color'].default_value = n.inputs['Base Color'].default_value = DG.hexc('#24307a'); [vb.links.remove(l) for k in ('Emission Color', 'Base Color') for l in list(n.inputs[k].links)]
        if n.type == 'EMISSION': [vb.links.remove(l) for l in list(n.inputs['Color'].links)]; n.inputs['Color'].default_value = DG.hexc('#24307a')
    for o in [o for o in bpy.data.objects if o.name.startswith(('sol_bord', 'susp_pan_0', 'susp_tige_0'))]: bpy.data.objects.remove(o, do_unlink=True)
    from decor_fac import _lampe; _lampe('quai', 160, 2.5, (1, .86, .62), (-.6, 10.2, 3.6), (40, 0, -20)); _lampe('quai2', 120, 3, (1, .84, .6), (1.6, 14.5, 4.2), (20, 0, 0))
    HE = (-.10, 1.2, 0); hx, hy = HE[:2]
    s.cartes(JS, {'hero': HE}); s.cartes('/tmp/app/p_G2.json', {'x_agent': (-2.4, 5.4, 0), 'x_marche1': (-4, 6.6, 0), 'x_couple1': (2.1, 6.2, 0), 'x_couple2': (2.75, 6.35, 0)})
    chemin('x_marche1', [(0, (-3.4, 6.6, 0)), (D, (3.9, 6.6, 0))])
    S('k0', (hx + .18, hy - 1.75, 1.42), (hx + .14, hy - 1.5, 1.42), (hx, hy, F0 - .04), lens=28, focus=co('hero'))
    for n in ('i_notif', 'i_liste'): S(n, (hx + .1, hy - 1.2, 1.45), (hx + .1, hy - 1.1, 1.45), (hx + .5, hy + 3, 1.3), lens=28, fstop=2)
    S('k4', (hx - .16, hy - 1.7, 1.42), (hx - .12, hy - 1.48, 1.42), (hx, hy, F0 - .04), lens=28, focus=co('hero'))
    S('k5', (hx + .10, hy - 1.6, 1.42), (hx + .08, hy - 1.32, 1.42), (hx, hy, F0), lens=29, focus=co('hero'))
    s.C.installer(); X = CH()
    VISE = {'hero': [[0, (hx + .7, -.6, 1.1)], [R['k4'], (hx - .7, -.6, 1.1)], [R['k5'], (hx + .6, -.7, 1.1)]], 'x_agent': (-1, 3, 1.6), 'x_marche1': 'marche', 'x_couple1': 'x_couple2', 'x_couple2': (1.6, 4.0, 1.4)}

s.rendre(VISE, X)
