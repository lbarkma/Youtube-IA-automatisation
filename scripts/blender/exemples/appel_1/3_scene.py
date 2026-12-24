# Short du 31/12 « Et si tu voyais depuis combien de JOURS chacun attend ton appel ? » (9:16) : P = cuisine de Papa, U = campus le soir, S = fête de Léa, G = gare.
# L'idée se voit sans le son : Papa seul devant son téléphone, « 212 jours » en rouge ; deux assiettes, une chaise vide.
# Usage : FR=1,2,… python 3_scene.py P|U|S|G <sortie>   (essais : PLAN=a0,p3:.9 PCT=50)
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
    pl = DK.cuisine(s.sc, PH, TMP, saisons=[(1, 'hiver'), (F(R['s1']), 'ete'), (F(R['s2']), 'automne'), (F(R['i_grand']), 'hiver')]); DK.lumiere(s.sc); cartes_toi.INCLINE_MAX = 8.0
    s.cartes(JS, {'pere': pl['papa']}); (px, py, _), A1, A2 = pl['papa'], pl['assiette'], pl['assiette2']; TT = 1.13   # hauteur du visage, assis
    sel = [(px + .26, py - 2.02, 1.34), (px + .25, py - 1.90, 1.34), (px + .24, py, 1.24)]   # cadre de la 1re image et de la dernière (la vidéo boucle)
    S('a0', *sel, lens=25, focus=co('pere'))
    S('a1', (px - .16, py - 1.62, 1.26), (px - .13, py - 1.45, 1.26), (px, py, TT + .20), lens=28, focus=co('pere'))
    S('p1', (px + .75, py - 2.75, 1.55), (px + .62, py - 2.45, 1.50), (px + .30, py, 1.26), lens=25, fstop=5.6, focus=co('pere'))
    S('p2', (px + .10, py - 1.75, 1.24), (px + .08, py - 1.55, 1.24), (px, py, TT + .20), lens=28, focus=co('pere'))
    S('p3', (px - .22, py - 1.62, 1.26), (px - .19, py - 1.52, 1.26), (px, py, TT + .12), lens=28, focus=co('pere'))
    S('p4', (px + .20, py - 1.60, 1.22), (px + .17, py - 1.45, 1.22), (px, py, TT - .06), lens=28, focus=co('pere'))
    S('p5', (px + .32, py - 1.95, 1.30), (px + .30, py - 1.80, 1.30), (px + .16, py, TT), lens=27, focus=co('pere'))
    S('p6', (px - .12, py - 1.42, 1.22), (px - .10, py - 1.24, 1.22), (px, py, TT + .02), lens=29, focus=co('pere'))
    for n in ('s1', 's2', 'i_grand', 's3'): S(n, *sel[:1], (sel[0][0], sel[0][1] + .05, sel[0][2]), sel[2], lens=25, focus=co('pere'))
    S('d1', (px + .30, py - 2.10, 1.45), (.44, -1.55, 1.62), (px + .26, py, 1.22), (.42, .55, .86), lens=23, fstop=8)
    S('d2', (A2[0] - .22, A2[1] - 1.20, 1.52), (A2[0] - .12, A2[1] - .95, 1.42), (A2[0] - .10, A2[1] + .10, .84), lens=26, fstop=5.6)
    S('d3', (A2[0] - .02, A2[1] - .98, 1.34), (A2[0], A2[1] - .84, 1.30), (A2[0], A2[1] + .12, .86), lens=30, fstop=5.6)
    S('p7', (px - .20, py - 1.60, 1.26), (px - .18, py - 1.48, 1.26), (px, py, TT + .02), lens=28, focus=co('pere'))
    S('p8', (px + .16, py - 1.45, 1.24), (px + .14, py - 1.32, 1.24), (px, py, TT + .02), lens=28, focus=co('pere'))
    S('p9', (px + .55, py - 2.35, 1.50), (px + .58, py - 2.55, 1.52), (px + .34, py, 1.22), lens=25, fstop=8, focus=co('pere'))
    S('v1', (px + .10, py - 1.95, 1.28), (px + .08, py - 1.75, 1.28), (px, py, TT + .16), lens=27, focus=co('pere'))
    S('v3', (px + .22, py - 2.0, 1.32), (px + .24, py - 2.25, 1.36), (px + .14, py, TT + .18), lens=26, focus=co('pere'))
    S('q1', (px - .10, py - 1.60, 1.28), (px + .22, py - 2.25, 1.38), (px, py, TT + .20), (px + .22, py, 1.29), lens=26, focus=co('pere'))
    S('q2', (px + .24, py - 2.30, 1.40), *sel[:1], sel[2], lens=25, focus=co('pere'))
    s.C.installer(); X = CH(avance=.35)
    X.poser('pere', [(0, '212'), *roule(R['p2'] + .1, R['p3'] - .1, 212, 0, pas=.05), (R['s1'], '2'), (R['s2'], '120'), (R['i_grand'], '212'), (R['v1'], '0'), *roule(R['v3'] + .08, FIN['v3'] - .1, 0, 212, pas=.05), (w(17, 'qui'), '?')], pulse=[(0, FIN['a1']), (R['p1'], FIN['p1']), (R['v1'], FIN['v1']), (R['q2'], D)],
            plages=[(0, R['p4']), (R['s1'], R['d1']), (R['v1'], D)], **J)
    VISE = {'pere': [[0, (px + .9, -3.0, .9)], [R['p2'], (px - .7, -3.2, 1.2)], [R['p4'], (px + .8, -3.2, 1.1)], [R['p5'], (px - .8, -3.0, 1.1)], [R['s1'], (px + .9, -3.0, .9)], [R['p7'], (px + 1.0, -2.8, 1.0)], [R['p8'], (px - .8, -3.1, 1.2)], [R['p9'], (1.6, -1.4, .8)], [R['v1'], (px - .6, -3.4, 1.3)], [R['v3'], (px + .9, -3.0, .9)]]}

if s.dec == 'U':
    import decor_fac as FAC
    pl = FAC.campus(s.sc, FPS, D); FAC.lumiere(s.sc, 'soir'); (hx, hy, _), (lx, ly, _) = pl['g'], pl['d']; s.cartes(JS, {'hero': pl['g'], 'theo': pl['d']}); s.visible('theo', [(T[1], T[3])])
    S('a3', (hx + .16, hy - 1.62, 1.40), (hx + .13, hy - 1.42, 1.40), (hx, hy, F0 + .02), lens=28, focus=co('hero'))
    S('t1', (.02, -1.55, 1.44), (.02, -1.35, 1.44), (0, hy, 1.50), lens=25, fstop=5.6)
    S('t2', (lx - .2, ly - 1.75, 1.42), (lx - .17, ly - 1.6, 1.42), (lx, ly, F0 + .20), lens=28, focus=co('theo'))
    S('t3', (.06, -1.35, 1.42), (.06, -1.25, 1.42), (.05, hy, 1.40), lens=25, fstop=5.6)
    S('t4', (lx + .16, ly - 1.75, 1.40), (lx + .15, ly - 1.6, 1.40), (lx + .13, ly, F0 - .02), lens=28, focus=co('theo'))
    S('t5', (0, -1.25, 1.40), (0, -1.08, 1.40), (.03, hy, 1.38), lens=25, fstop=5.6)
    S('l3', (hx - .2, hy - 1.75, 1.40), (hx - .17, hy - 1.55, 1.40), (hx, hy, F0 - .08), lens=28, focus=co('hero'))
    S('i_lea', (hx + .1, hy - 1.3, 1.45), (hx + .1, hy - 1.3, 1.45), (hx + .5, hy + 2, 1.3), lens=28, fstop=2)
    S('h1', (hx + .1, hy - 2.1, 1.36), (hx + .08, hy - 1.85, 1.38), (hx, hy, F0 + .10), lens=27, focus=co('hero'))
    s.C.installer(); X = CH(); X.poser('theo', [(0, '0')], plages=[(T[1], R['t3'])], pulse=[(R['t2'], T[2])], **J)
    VISE = {'hero': [[0, (hx + .9, -.8, 1.3)], [T[1], 'theo'], [R['l3'], (hx - .7, -.6, 1.1)], [R['h1'], (hx + .8, -.9, 1.5)]], 'theo': [[0, 'hero'], [R['t2'], (lx - .9, -.8, 1.4)], [T[2], 'hero'], [R['t4'], (lx + .8, -.6, 1.3)], [R['t5'], 'hero']]}

if s.dec == 'S':
    import decor_fete as FE
    pl = FE.salle(s.sc, 'BONNE ANNÉE', 'nouvel_an', FPS, D, haut_titre=.34); FE.lumiere(s.sc); cartes_toi.INCLINE_MAX = 12.0; LE = (-.05, 1.2, 0)
    s.cartes(JS, {'lea': LE, 'ami1': pl['fond_g'], 'ami2': pl['fond_d']}); lx, ly = LE[:2]
    S('a2', (lx + .18, ly - 1.75, 1.42), (lx + .15, ly - 1.55, 1.42), (lx, ly, F0 + .20), lens=28, focus=co('lea'))
    S('l1', (lx - .1, ly - 2.7, 1.45), (lx - .08, ly - 2.45, 1.45), (lx, ly, F0 + .12), lens=25, fstop=5.6, focus=co('lea'))
    S('l2', (lx + .2, ly - 1.7, 1.42), (lx + .17, ly - 1.55, 1.42), (lx, ly, F0 + .20), lens=28, focus=co('lea'))
    S('i_lea', (lx + .04, ly - 1.62, 1.50), (lx + .04, ly - 1.56, 1.50), (lx, ly, F0 + .20), lens=25, focus=co('lea'))
    S('l4', (lx - .18, ly - 1.7, 1.42), (lx - .15, ly - 1.55, 1.42), (lx, ly, F0 + .02), lens=28, focus=co('lea'))
    S('l5', (lx + .1, ly - 2.3, 1.42), (lx + .08, ly - 2.05, 1.44), (lx, ly, F0 + .14), lens=25, fstop=4, focus=co('lea'))
    S('l6', (lx + .2, ly - 1.6, 1.42), (lx + .18, ly - 1.5, 1.42), (lx, ly, F0), lens=29, focus=co('lea'))
    S('l7', (lx - .1, ly - 1.45, 1.42), (lx - .08, ly - 1.28, 1.42), (lx, ly, F0 + .02), lens=30, focus=co('lea'))
    s.C.installer(); X = CH(); t0 = R['i_lea']; X.poser('lea', [(0, '3'), (t0 + .28, '2'), (t0 + .55, '0')], plages=[(0, R['l4'])], **dict(J, haut=121))
    VISE = {'lea': [[0, (lx - .9, -1.0, 1.1)], [R['l2'], (lx + .8, -1.0, 1.1)], [t0, (lx - .5, -1.6, 1.4)], [R['l6'], (lx + .7, -1.0, 1.4)]], 'ami1': (-.6, 1.0, 1.4), 'ami2': (.4, 1.0, 1.4)}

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
    # le tableau que l'on lit : un seul train, le dernier, et l'heure
    im = Image.new('RGB', (1000, 1150), (14, 26, 70)); d = ImageDraw.Draw(im); ft = DG._font
    d.rectangle([0, 0, 1000, 230], fill=(30, 60, 160)); d.text((40, 60), 'IL EST', font=ft(100), fill=(255, 255, 255)); d.text((480, 30), '20:00', font=ft(170), fill=(255, 214, 70))
    d.rectangle([30, 270, 970, 820], fill=(255, 214, 70)); d.text((500, 370), 'DERNIER TRAIN', font=ft(118), fill=(216, 32, 58), anchor='mm'); d.text((500, 580), '20:10', font=ft(290), fill=(20, 26, 70), anchor='mm'); d.text((500, 760), 'CHEZ PAPA', font=ft(96), fill=(20, 26, 70), anchor='mm')
    for i, (h, v) in enumerate((('20:20', 'SUPPRIMÉ'), ('20:45', 'SUPPRIMÉ'))): d.text((40, 870 + 130 * i), h, font=ft(90), fill=(120, 130, 190)); d.text((480, 870 + 130 * i), v, font=ft(90), fill=(120, 130, 190))
    im.save(TMP + '/dernier.png'); DG.box('der_cadre', (2.5, .2, 2.85), (.1, 8.2, 3.75), DG.mat('noir', '#1d1f2a', .4), bevel=.04); DG.image('der', TMP + '/dernier.png', 2.32, 2.67, (.1, 8.08, 3.75), (math.pi / 2, 0, 0), emit=1.0)
    for x in (-.9, 1.1): DG.cyl(f'der_t{x}', .02, 4.4, (x, 8.2, 7.35), DG.mat('fer', '#178a6c', .45, .3))
    for o in [o for o in bpy.data.objects if o.name.startswith('der')]:   # le tableau n'apparaît qu'au moment du dernier train
        for f, v in ((1, True), (F(R['g1']), False)): o.hide_render = v; o.keyframe_insert('hide_render', frame=f)
    for o in [o for o in bpy.data.objects if o.name.startswith(('sol_bord', 'susp_pan_0', 'susp_tige_0'))]: bpy.data.objects.remove(o, do_unlink=True)
    from decor_fac import _lampe; _lampe('quai', 160, 2.5, (1, .86, .62), (-.6, 10.2, 3.6), (40, 0, -20)); _lampe('quai2', 120, 3, (1, .84, .6), (1.6, 14.5, 4.2), (20, 0, 0))
    HE, LE = (-.10, 1.2, 0), (.72, 2.7, 0); hx, hy = HE[:2]; lx, ly = LE[:2]
    s.cartes(JS, {'hero': HE, 'lea': LE}); s.cartes('/tmp/app/p_G2.json', {'x_agent': (-2.4, 5.4, 0), 'x_marche1': (-4, 6.6, 0), 'x_marche2': (4, 5.0, 0), 'x_couple1': (2.1, 6.2, 0), 'x_couple2': (2.75, 6.35, 0)})
    chemin('hero', [(R['g0'], (-1.5, 1.2, 0)), (R['i_liste'], HE), (R['v0'] - .05, HE), (R['v0'], (.30, 12.2, 0))]); s.visible('lea', [(R['g4'], D)])
    chemin('x_marche1', [(0, (-3.8, 6.6, 0)), (T[6], (-3.4, 6.6, 0)), (T[11], (3.9, 6.6, 0)), (D, (-3.4, 6.6, 0))]); chemin('x_marche2', [(0, (3.6, 5.0, 0)), (T[6], (3.2, 5.0, 0)), (T[10], (-3.6, 5.0, 0)), (T[13], (1.8, 5.0, 0)), (D, (-3.6, 5.0, 0))])
    S('g0', (-.5, -1.9, 1.55), (-.25, -1.7, 1.52), (-.7, 1.2, 1.25), (-.15, 1.2, 1.25), lens=25, fstop=5.6, focus=co('hero'))
    FLOU = lambda n: S(n, (hx + .1, hy - 1.2, 1.45), (hx + .1, hy - 1.1, 1.45), (hx + .5, hy + 3, 1.3), lens=28, fstop=2)
    FLOU('i_liste'); FLOU('i_papa')
    S('h2', (hx + .18, hy - 1.75, 1.42), (hx + .15, hy - 1.6, 1.42), (hx, hy, F0 - .06), lens=28, focus=co('hero'))
    S('h3', (hx - .14, hy - 1.5, 1.42), (hx - .12, hy - 1.35, 1.42), (hx, hy, F0 + .0), lens=29, focus=co('hero'))
    FLOU('i_sonne')
    S('h4', (hx + .2, hy - 1.8, 1.42), (hx + .18, hy - 1.65, 1.42), (hx, hy, F0 - .06), lens=28, focus=co('hero'))
    S('h5', (hx - .2, hy - 1.95, 1.44), (hx - .17, hy - 1.7, 1.42), (hx, hy, F0 - .08), lens=28, focus=co('hero'))
    S('h6', (hx + .12, hy - 1.5, 1.42), (hx + .11, hy - 1.42, 1.42), (hx, hy, F0), lens=29, focus=co('hero'))
    S('h7', (hx, hy - 1.95, 1.44), (hx, hy - 1.35, 1.42), (hx, hy, F0 - .02), lens=28, focus=co('hero'))
    S('h8', (hx - .16, hy - 1.7, 1.42), (hx - .12, hy - 1.42, 1.42), (hx, hy, F0 - .02), lens=28, focus=co('hero'))
    S('g1', (.1, 3.2, 1.9), (.1, 3.6, 2.0), (.1, 8.2, 3.72), lens=30, fstop=8)
    S('g2', (.1, 4.3, 2.4), (.1, 4.75, 2.6), (.1, 8.2, 3.68), lens=32, fstop=8)
    S('g3', (hx + .16, hy - 1.7, 1.42), (hx + .14, hy - 1.5, 1.42), (hx, hy, F0), lens=28, focus=co('hero'))
    S('g4', (.24, -1.55, 1.48), (.28, -1.3, 1.48), (.24, 1.9, 1.38), lens=26, fstop=8)
    S('g5', (lx - .14, ly - 1.75, 1.42), (lx - .12, ly - 1.55, 1.42), (lx, ly, F0 - .04), lens=28, focus=co('lea'))
    S('v0', (-.50, 9.2, 1.5), (-.25, 9.7, 1.5), (.62, 12.2, 1.42), lens=26, fstop=8, focus=co('hero'))
    S('v2', (lx + .14, ly - 1.65, 1.42), (lx + .12, ly - 1.5, 1.42), (lx, ly, F0 - .04), lens=28, focus=co('lea'))
    s.visible('hero', [(0, R['g5']), (R['v0'], R['v2'])])
    s.C.installer(); X = CH()
    VISE = {'hero': [[0, 'marche'], [R['i_liste'], (hx + .7, -.6, 1.1)], [R['h3'], (hx - .7, -.6, 1.1)], [R['h4'], (hx + .7, -.6, 1.1)], [R['h6'], (hx - .7, -.6, 1.1)], [R['h8'], (hx + .7, -.6, 1.1)], [R['g3'], (hx - .8, -.5, 1.7)], [R['g4'], (hx + .9, .4, 1.4)], [R['v0'], (3.0, 11.2, 1.6)]], 'lea': [[0, (.0, .6, 1.4)], [R['g5'], (lx - .7, .6, 1.4)], [R['v2'], (lx + .7, .8, 1.4)]],
            'x_agent': (-1, 3, 1.6), 'x_marche1': 'marche', 'x_marche2': 'marche', 'x_couple1': 'x_couple2', 'x_couple2': (1.6, 4.0, 1.4)}

s.rendre(VISE, X)
