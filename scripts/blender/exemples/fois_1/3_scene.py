# TikTok « combien de FOIS il te reste à voir chaque personne ? » (9:16), trois décors : K = cuisine, G = gare, M = chez Mamie.
# Usage : FR=1,2,… python 3_scene.py K|G|M <sortie>   (temps de l'histoire communs aux trois : voir temps.py)
import json, math, os, subprocess, sys
from pathlib import Path
import bpy
from mathutils import Vector
ICI = Path(__file__).resolve().parent; REPO = str(ICI.parents[3]); sys.path[:0] = [REPO + '/scripts/blender', str(ICI)]
import cartes_toi
from cartes_toi import Cartes
from chiffres_toi import Chiffres, roule
from plans_toi import Plans
from temps import APPEL, D, DEB, E, F, FIN, FPS, N, PLANS, T, images, w
DEC, OUT = sys.argv[-2], sys.argv[-1]; PH = REPO + '/etsi/anim3d/ph'; TMP = '/tmp/fois/tex'; os.makedirs(TMP, exist_ok=True)
if os.environ.get('PLAN'): os.environ['FR'] = ','.join(str(F(DEB[n] + float(k or .55) * (FIN[n] - DEB[n]))) for n, _, k in (p.partition(':') for p in os.environ['PLAN'].split(',')))   # essais : PLAN=m9,m10:.9
FR = [int(x) for x in os.environ['FR'].split(',')] if os.environ.get('FR') else [F(t + .55 * (FIN[n] - t)) for t, s, n in PLANS if s == DEC and n[:2] != 'ph']
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
r = sc.render; r.resolution_x, r.resolution_y = 720, 1280
C = Cartes(sc); P = Plans(sc, fps=FPS, flou_toi=2.8); R = DEB

def lineaire(ob, mode='LINEAR'):
    for fc in Cartes._fcs(ob):
        for kp in fc.keyframe_points: kp.interpolation = mode
def chemin(nom, cles, mode='LINEAR'):
    ob = C._ob(nom)
    for t, p in cles: ob.location = p; ob.keyframe_insert('location', frame=F(t))
    lineaire(ob, mode)
def visible(nom, plages):
    ob = C._ob(nom)
    for o in [ob] + list(ob.children):
        cles = {1: False}
        for a, b in plages: cles[F(b)] = False
        for a, b in plages: cles[F(a)] = True
        for f, v in sorted(cles.items()): o.hide_render = not v; o.keyframe_insert('hide_render', frame=f)
def cartes(js, pos):
    """1er passage : une image par perso suffit pour poser les cartes ; elles sont redessinées après orienter()."""
    cfg = json.load(open(js)); K = f'/tmp/fois/cartes_{DEC}'
    if not all(os.path.isdir(f"{K}/{p['nom']}") for p in cfg['persos']):
        json.dump(dict(cfg, duree=1 / FPS), open(js + '.1', 'w')); subprocess.run(['node', REPO + '/scripts/blender/cartes_toi.js', js + '.1', K], check=True)
    for p in cfg['persos']: C.carte(p['nom'], f"{K}/{p['nom']}", pos[p['nom']])
S = lambda n, *a, **k: P.shot(DEB[n], FIN[n], *a, **k)
co = C._ob; V = Vector

# ================================================================================================== cuisine
if DEC == 'K':
    import decor_hall_gare as DG, decor_rue_minuit as DR
    DR.cuisine(sc, PH, TMP); DG.lumiere_toi(sc, PH, soleil=2.5)
    for o in [o for o in bpy.data.objects if any(m in o.name for m in ('cui_cap_', 'sangle', 'poignee', 'cui_vis', 'calendrier', 'cui_dehors', 'cui_etagere', 'cui_casserole', 'cui_dos0'))]: bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.lights['cui_appoint'].energy = 620
    ox, oy = DR.CUISINE; Q = lambda x, y, z: (ox + x, oy + y, z)
    bpy.data.objects['cui_porte'].location.x -= .95; bpy.data.objects['cui_porte'].location.y -= .5; bpy.data.objects['cui_porte'].rotation_euler.z = math.radians(-80)   # porte ouverte
    DR.box('dehors_ciel', (5, .1, 2.6), Q(-.3, 6.5, 2.3), DR.mat('ciel_dehors', '#8fd4ff', .6, emit='#8fd4ff', emit_str=.75)); DR.box('dehors_haie', (5, .4, 1.3), Q(-.3, 6.0, .55), DR.mat('haie', '#4fa83e', .9, emit='#4fa83e', emit_str=.35)); DR.box('dehors_sol', (5, 3.2, .1), Q(-.3, 4.8, -.06), DR.mat('allee_dehors', '#e8c890', .9, emit='#e8c890', emit_str=.3))
    from PIL import Image, ImageDraw   # dessins d'enfant et photos au mur : une vraie maison
    for k, (x, z, c, g) in enumerate(((1.25, 1.75, '#fff6df', '#e8506a'), (1.85, 1.62, '#dff2ff', '#3f8fd0'), (2.4, 1.8, '#fff0c8', '#4ab07a'))):
        im = Image.new('RGB', (300, 360), c); d = ImageDraw.Draw(im); d.ellipse([80, 60, 220, 200], fill=g, outline='#2b2470', width=8); d.rectangle([70, 210, 230, 330], fill=g, outline='#2b2470', width=8); im.save(f'{TMP}/cadre{k}.png')
        DR.box(f'cadre_{k}', (.46, .04, .54), Q(x, 2.98, z), DR.mat('cadre_bois', '#8a4a2a', .5), bevel=.01); DR.image(f'photo_{k}', f'{TMP}/cadre{k}.png', .38, .46, Q(x, 2.95, z), (math.pi / 2, 0, 0), emit=.3)
    JS = ['/tmp/fois/p_K.json']; cartes(JS[0], {'mere': Q(1.55, .75, 0), 'hero_assis': Q(-1.0, -.3, .02), 'hero_part': Q(-.4, .9, 0)})
    visible('hero_assis', [(0, R['k5'])]); visible('hero_part', [(R['k5'], D)])
    chemin('hero_part', [(R['k5'], Q(-.4, .75, 0)), (FIN['k5'] + .3, Q(-.3, 2.9, 0))])
    S('k1', Q(.1, -1.05, 1.5), Q(.22, -.82, 1.5), Q(1.6, .75, 1.6), lens=34, focus=co('mere'))
    S('k2', Q(-.35, -2.0, 1.25), Q(-.4, -1.85, 1.25), Q(-1.0, -.3, 1.12), lens=38, focus=co('hero_assis'))
    S('k3', Q(.45, -.45, 1.45), Q(.55, -.32, 1.45), Q(1.55, .75, 1.58), lens=34, focus=co('mere'))
    S('k4', Q(-1.5, -2.75, 1.65), Q(-1.42, -2.62, 1.63), Q(.3, .3, 1.2), lens=27, fstop=5.6)
    S('k5', Q(1.0, -1.6, 1.5), Q(.95, -1.5, 1.5), Q(.8, 1.5, 1.42), lens=23, fstop=4, focus=co('hero_part'))
    C.installer(); X = Chiffres(sc, C, REPO)
    X.poser('mere', [(0, '6000'), (T[3] + .55, '5999')], haut=75)
    VISE = {'mere': [[0, Q(.05, -1, 1.5)], [T[2] - .1, 'hero_assis'], [T[3], 'hero_part']], 'hero_assis': [[0, Q(-.2, -2, 1.1)], [T[2], 'mere']], 'hero_part': [[0, 'mere']]}

# ================================================================================================== gare
if DEC == 'G':
    import decor_hall_gare as DG
    DG.hall(sc, PH, TMP); DG.lumiere_toi(sc, PH)
    # le tableau que l'on lit : 18:00, gros et simple
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (1000, 1150), (14, 26, 70)); d = ImageDraw.Draw(im); ft = DG._font
    d.rectangle([0, 0, 1000, 150], fill=(30, 60, 160)); d.text((40, 30), 'DÉPARTS', font=ft(80), fill=(255, 255, 255))
    for i, (h, v, c) in enumerate([('17:20', 'LILLE', 0), ('17:42', 'LYON', 0), ('18:00', 'NICE', 1), ('18:15', 'NANTES', 0)]):
        y = 175 + i * 240; d.rectangle([0, y, 1000, y + 222], fill=(255, 214, 70) if c else (22, 36, 92)); d.text((40, y + 45), h, font=ft(120), fill=(20, 26, 70) if c else (255, 214, 70)); d.text((500, y + 45), v, font=ft(110), fill=(20, 26, 70) if c else (255, 255, 255))
    im.save(TMP + '/depart18.png'); DG.box('dep18_cadre', (2.3, .2, 2.62), (0, 9.0, 4.35), DG.mat('noir', '#1d1f2a', .4), bevel=.04); DG.image('dep18', TMP + '/depart18.png', 2.15, 2.47, (0, 8.88, 4.35), (math.pi / 2, 0, 0), emit=1.0)
    for x in (-.9, .9): DG.cyl(f'dep18_t{x}', .02, 4.2, (x, 9.0, 7.7), DG.mat('fer', '#178a6c', .45, .3))
    hf = bpy.data.materials['halle_fond'].node_tree.nodes['Principled BSDF']; hf.inputs['Emission Strength'].default_value = .25; hf.inputs['Base Color'].default_value = DG.hexc('#5fb4e8'); hf.inputs['Emission Color'].default_value = DG.hexc('#6cc0f0')   # fond des quais : ciel bleu, pas un trou blanc
    for o in [o for o in bpy.data.objects if o.name.startswith('sol_bord') or o.name.startswith('susp_pan_0') or o.name.startswith('susp_tige_0')]: bpy.data.objects.remove(o, do_unlink=True)
    JS = ['/tmp/fois/p_G.json', '/tmp/fois/p_G2.json']
    LEA, HER, QUAI = (.95, 2.5, 0), (-.15, 1.2, 0), (.35, 12.4, 0)
    cartes(JS[0], {'lea': LEA, 'lea_quai': QUAI, 'hero': HER})
    X0 = {'x_agent': (-2.6, 5.2, 0), 'x_filme': (2.9, 4.4, 0), 'x_gamin': (-1.5, 3.6, 0), 'x_papa': (-2.1, 3.9, 0), 'x_cafe': (2.1, 6.6, 0), 'x_bob': (-.7, 7.2, 0), 'x_marche1': (-4, 8.6, 0), 'x_marche2': (4, 5.6, 0), 'x_marche3': (-4, -3.5, 0), 'x_quai1': (-1.3, 13.2, 0), 'x_quai2': (1.75, 13.4, 0)}
    cartes(JS[1], X0)
    chemin('x_marche1', [(0, (-3.5, 8.6, 0)), (T[4], (-3.6, 8.6, 0)), (T[7], (4.5, 8.6, 0)), (D, (-4, 8.6, 0))]); chemin('x_marche2', [(0, (3.4, 5.6, 0)), (T[1], (-.5, 5.6, 0)), (T[4], (3.6, 5.6, 0)), (T[6], (-4.5, 5.6, 0)), (D, (5, 5.6, 0))]); chemin('x_marche3', [(0, (-4, -3.5, 0)), (T[5], (-3.0, -3.5, 0)), (T[7], (2.5, -3.5, 0)), (T[10], (-3, -3.5, 0)), (D, (3, -3.5, 0))])
    chemin('lea', [(0, LEA), (R['g9'] + .1, LEA), (R['g9b'], (1.5, 3.9, 0)), (R['g9b'] + 2, (3.6, 8.0, 0))])
    visible('lea', [(R['g1'], R['ph1'])]); visible('lea_quai', [(0, T[1]), (R['g12'], D)])
    visible('hero', [(R['a3'], R['g12'])]); C._ob('hero')
    S('a1', (.02, 9.9, 1.5), (.08, 10.15, 1.5), (.35, 12.4, 1.62), lens=38, focus=co('lea_quai'))
    S('a2', (.35, -1.6, 1.9), (.35, -.9, 1.85), (.05, 5.5, 1.85), lens=30, fstop=8)
    S('a3', (.25, -.55, 1.5), (.2, -.35, 1.5), (-.15, 1.2, 1.45), lens=38, focus=co('hero'))
    S('g1', (.3, -3.4, 1.85), (.3, -2.7, 1.8), (.25, 4.0, 1.75), lens=30, fstop=8)
    S('g2', (.15, .35, 1.5), (.25, .55, 1.5), (.95, 2.5, 1.35), lens=34, focus=co('lea'))
    S('g3', (.55, .1, 1.35), (.6, .3, 1.35), (.95, 2.5, 1.65), lens=36, focus=co('lea'))
    S('g4', (.75, .75, 1.6), (.8, 1.05, 1.65), (.95, 2.5, 1.72), lens=42, focus=co('lea'))
    S('g5', (.5, -.75, 1.6), (.54, -.6, 1.6), (.68, 2.3, 1.6), lens=34, focus=co('lea'))
    S('g5b', (1.55, .55, 1.45), (1.5, .6, 1.45), (.95, 2.5, 1.45), lens=36, focus=co('lea'))
    S('g6', (.5, 4.3, 2.0), (.35, 5.0, 2.4), (0, 9.0, 4.3), lens=36, fstop=8)
    S('g7', (.55, .75, 1.62), (.62, .95, 1.62), (.95, 2.5, 1.55), lens=42, focus=co('lea'))
    S('g8', (.6, 3.3, 1.5), (.52, 3.1, 1.5), (-.15, 1.2, 1.42), lens=38, focus=co('hero'))
    S('g9', (.35, -.35, 1.55), (.5, .1, 1.55), (1.2, 2.9, 1.6), (1.35, 3.6, 1.65), lens=34, focus=co('lea'))
    S('g9b', (.55, -.75, 1.35), (.5, -.6, 1.35), (-.15, 1.2, 1.3), lens=36, focus=co('hero'))
    S('ph1', (-.3, 0, 1.4), (-.3, .15, 1.4), (.2, 5, 1.2), lens=32, fstop=2)
    S('g10', (.1, -.15, 1.5), (.06, .1, 1.5), (-.15, 1.2, 1.46), lens=38, focus=co('hero'))
    S('ph2', (-.3, .15, 1.4), (-.3, .25, 1.4), (.2, 5, 1.2), lens=32, fstop=2)
    S('ph3', (-.3, .25, 1.4), (-.3, .4, 1.4), (.2, 5, 1.2), lens=32, fstop=2)
    S('g11', (.45, -.45, 1.45), (.15, -.05, 1.5), (-.15, 1.2, 1.42), lens=36, focus=co('hero'))
    S('g12', (-.55, 8.9, 1.5), (-.3, 9.4, 1.5), (.35, 12.4, 1.45), lens=32, fstop=4, focus=co('lea_quai'))
    S('g14', (.1, 10.1, 1.55), (.14, 10.35, 1.55), (.35, 12.4, 1.62), lens=38, focus=co('lea_quai'))
    S('g13', (.05, 9.9, 1.5), (.12, 10.3, 1.5), (.35, 12.4, 1.55), lens=36, focus=co('lea_quai'))
    C.installer(); X = Chiffres(sc, C, REPO)
    un = w(4, 'deux')
    X.poser('lea', [(0, ''), (R['g3'] + .1, '57'), *roule(R['g3'] + .18, un, 57, 3, .09), (un + .02, '2'), (w(7, 'un'), '1')], haut=75, pulse=[(un, T[5]), (w(7, 'un'), R['g9b'])], plages=[(0, R['g5']), (R['g5b'], R['g8']), (R['g9'], R['g9b'])])
    X.poser('lea_quai', [(0, '1'), *roule(w(18, 'cinq') - .25, w(18, 'cinq') + .4, 1, 500, .05)], haut=75, plages=[(0, T[1]), (R['g12'], D)], pulse=[(0, T[1]), (R['g12'], R['g14'])])
    for n, v, h in (('x_agent', '240', 75), ('x_filme', '3', 75), ('x_gamin', '12', 330), ('x_papa', '12', 85), ('x_cafe', '58', 75), ('x_bob', '4', 75), ('x_marche1', '2', 75), ('x_marche2', '7', 40), ('x_marche3', '31', 75)): X.poser(n, [(0, v)], haut=h, taille=.85, fois=False, plages=[(0, T[1]), (R['g1'], R['g2'])])
    TRAIN = (3.0, 17, 1.8); tel = lambda: None
    VISE = {'lea': [[0, (3, -2, 1.4)], [R['g3'], (1.0, 0, 1.45)], [T[5] - .1, 'hero']], 'lea_quai': [[0, (-.6, 9, 1.5)], [R['g12'], (-2.5, 8.5, 1.5)], [R['g12'] + .7, TRAIN], [R['g14'], (-.3, 9, 1.5)], [R['g13'] + .6, (.1, 9.6, 1.5)]],
            'hero': [[0, (1.2, 0, 1.6)], [R['g1'], 'lea'], [T[7], (.7, -.6, 1.1)], [R['g10'], (.25, -.4, 1.35)]],
            'x_agent': (-1, 20, 2), 'x_filme': (2.2, 2, 1.2), 'x_gamin': 'x_papa', 'x_papa': 'x_gamin', 'x_cafe': (.5, 3, 1.4), 'x_bob': 'x_cafe', 'x_marche1': 'marche', 'x_marche2': 'marche', 'x_marche3': 'marche', 'x_quai1': (-3, 18, 2), 'x_quai2': (3, 18, 2)}

# ================================================================================================== chez Mamie
if DEC == 'M':
    cartes_toi.INCLINE_MAX = 4.0   # auvent et jardinière juste derrière elle : la carte reste droite (penchée, sa tête passait derrière les fleurs)
    import decor_maison_campagne as DM, nature_toi as NT
    DM.maison(sc)
    NT.ciel(sc, cles=[(1, 'jour'), (F(T[1]), 'jour'), (F(R['ph4']) - 1, 'jour'), (F(R['ph4']), 'soir'), (F(T[20]) - 1, 'soir'), (F(T[20]), 'jour')])
    S_ = NT.soleil(sc)
    for f, a, h, e, c in ((1, -35, 42, 4.6, '#ffe3b0'), (F(R['ph4']) - 1, -35, 42, 4.6, '#ffe3b0'), (F(R['ph4']), -52, 24, 4.6, '#ffc07a'), (F(T[19]) - 1, -52, 24, 4.6, '#ffc07a'), (F(T[20]), -35, 42, 4.6, '#ffe3b0')):
        NT.orienter_soleil(S_, a, h); S_.keyframe_insert('rotation_euler', frame=f); S_.data.energy = e; S_.data.keyframe_insert('energy', frame=f); S_.data.color = tuple(NT.lin(c)); S_.data.keyframe_insert('color', frame=f)
    lineaire(S_); lineaire(S_.data)
    A = bpy.data.lights.new('visage', 'AREA'); A.energy = 90; A.size = 2.5; A.color = (1, .93, .82); ao = bpy.data.objects.new('visage', A); ao.location = (-4.9, -1.2, 2.3); ao.rotation_euler = (math.radians(65), 0, 0); sc.collection.objects.link(ao)   # débouche l'ombre de l'auvent
    for o in list(bpy.data.objects):   # la table avance : Mamie se tient derrière, DEVANT la jardinière
        if o.name.split('.')[0] in ('table', 't_pied', 't_p') and o.name[0] == 't': o.location.y -= .18
    # le gâteau, en vrai, sur la table ; deux assiettes
    tx, ty, tz = -5.4, .87, .865; u = DM.uni
    DM.cylindre('plat', (tx, ty, tz), .2, .22, .02, u('#f4f7ff', .25), 40, .005); DM.cylindre('g_bas', (tx, ty, tz + .02), .165, .165, .075, u('#e8a45a', .8), 40, .012); DM.cylindre('g_rose', (tx, ty, tz + .05), .169, .169, .016, u('#ff8fb0', .6), 40, .004)
    DM.cylindre('g_creme', (tx, ty, tz + .095), .172, .165, .035, u('#fff3e2', .5), 40, .014)
    for i in range(9):
        a = i * 2 * math.pi / 9; bpy.ops.mesh.primitive_uv_sphere_add(radius=.024, location=(tx + .13 * math.cos(a), ty + .13 * math.sin(a), tz + .145), segments=18, ring_count=10); o = bpy.context.object; o.data.materials.append(u('#e8203a', .25)); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.026, location=(tx + .168 * math.cos(a + .3), ty + .168 * math.sin(a + .3), tz + .1), segments=16, ring_count=10); o = bpy.context.object; o.scale.z = 1.5; o.data.materials.append(u('#fff3e2', .5)); bpy.ops.object.shade_smooth()
    for k, (dx, c) in enumerate(((-.045, '#5ab8ff'), (.0, '#ffd23a'), (.045, '#7fe08a'))):
        DM.cylindre('bougie', (tx + dx, ty, tz + .13), .008, .008, .075, u(c, .5), 12); DM.cylindre('flamme', (tx + dx, ty, tz + .208), .009, .001, .03, u('#ffb030', .4, 0, 6), 10)
    for x, y in ((-5.12, .64), (-5.66, .66)): DM.cylindre('assiette', (x, y, tz), .075, .095, .012, u('#7fc4ff', .3), 30, .004)
    JS = ['/tmp/fois/p_M.json']; MAM = (-5.4, 1.34, .15); HER = (-4.42, .85, .15)
    cartes(JS[0], {'mamie': MAM, 'hero': HER})
    chemin('hero', [(0, HER), (R['m1'] - .1, (-.6, -.55, .012)), (R['m2'], (-3.7, -.55, .012))], 'LINEAR')
    ob = co('hero'); f2 = F(R['m2'])
    for f, p in ((f2, HER), (F(R['m14b'] + .05), HER), (F(R['m14b'] + .7), (-3.35, .35, .15)), (F(R['m16']), (-3.35, .35, .15)), (F(R['m17']), HER)): ob.location = p; ob.keyframe_insert('location', frame=f)
    lineaire(ob)
    visible('hero', [(R['m1'], R['m4']), (R['m5'], R['m6']), (R['m8'], R['m13c']), (R['ph4'], R['m16'])])
    sel = [(-5.22, -.42, 1.7), (-5.22, -.36, 1.7), (-5.36, 1.34, 1.7)]   # cadrage de l'accroche, de l'appel et de la fin (la vidéo boucle)
    S('a0', *sel, lens=33, focus=co('mamie'))
    for a, b in APPEL[:2]: P.shot(a, b, (-5.3, -0.32, 1.72), (-5.3, -0.32, 1.72), (-5.4, 1.34, 1.75), lens=34, focus=co('mamie'))
    S('m0', (-5.0, -.55, 1.5), (-5.1, -.35, 1.46), (-5.4, 1.3, 1.5), lens=32, focus=co('mamie'))
    P.shot(*APPEL[2], (-5.3, -0.32, 1.72), (-5.3, -0.24, 1.72), (-5.4, 1.34, 1.75), lens=34, focus=co('mamie'))
    S('m1', (-.6, -3.9, 1.0), (-3.6, -3.9, 1.0), (-.8, -.55, 1.1), (-3.8, -.55, 1.1), lens=30, fstop=4, focus=co('hero'), lineaire=True)
    S('m2', (-5.15, -1.05, 1.4), (-5.05, -.85, 1.42), (-4.55, .85, 1.42), lens=34, focus=co('hero'))
    S('m3', (-5.05, -0.77, 1.55), (-5.1, -0.62, 1.55), (-5.4, 1.34, 1.62), lens=34, focus=co('mamie'))
    S('m4', (-5.15, -0.42, 1.65), (-5.2, -0.17, 1.68), (-5.4, 1.34, 1.72), lens=36, focus=co('mamie'))
    S('m5', (-4.95, -.75, 1.5), (-4.85, -.45, 1.55), (-4.42, .85, 1.52), lens=36, focus=co('hero'))
    S('m6', (-5.3, -0.32, 1.6), (-5.35, 0.08, 1.78), (-5.4, 1.34, 1.75), (-5.4, 1.34, 1.95), lens=36, focus=co('mamie'))
    S('m7', (-3.95, -.9, 1.15), (-4.05, -.7, 1.12), (-5.0, 1.4, 1.35), lens=30, fstop=5.6, focus=bpy.data.objects['ch_d'] if 'ch_d' in bpy.data.objects else None)
    S('m8', (-4.8, -.3, 1.55), (-4.72, .0, 1.58), (-4.36, .85, 1.58), lens=36, focus=co('hero'))
    S('m9', (-4.95, -1.75, 1.5), (-4.95, -1.55, 1.5), (-4.92, 1.2, 1.4), lens=30, fstop=4, focus=co('hero'))
    c1, c2 = w(14, 'Cent'), w(14, 'CINQ')
    P.shot(R['m10'], c1, (-5.3, -0.42, 1.65), (-5.3, -0.32, 1.67), (-5.4, 1.34, 1.75), lens=34, focus=co('mamie'))
    P.shot(c1, c2, (-5.35, -0.04, 1.75), (-5.35, 0.01, 1.76), (-5.4, 1.34, 1.88), lens=36, focus=co('mamie'))
    P.shot(c2, FIN['m10'], (-4.95, -1.9, 1.1), (-4.95, -2.15, 1.05), (-4.95, 1.2, 1.55), lens=28, fstop=4, focus=co('mamie'))
    S('m13', (-4.85, -.75, 1.75), (-4.9, -.55, 1.72), (-5.2, 1.3, 1.28), lens=30, fstop=4, focus=co('mamie'))
    S('m13b', (-4.95, -1.75, 1.45), (-4.92, -1.55, 1.45), (-4.92, 1.1, 1.38), lens=30, fstop=4, focus=co('hero'))
    S('m13c', (-4.8, -.7, 1.35), (-4.95, -.55, 1.4), (-5.3, 1.2, 1.45), lens=30, fstop=4, focus=co('mamie'))
    S('ph4', (-4.7, -.6, 1.6), (-4.7, -.5, 1.6), (-5.2, 1.5, 1.0), lens=30, fstop=2)
    S('m13d', (-4.75, -.25, 1.5), (-4.68, -.05, 1.52), (-4.36, .85, 1.55), lens=36, focus=co('hero'))
    S('ph5', (-4.7, -.6, 1.6), (-4.7, -.5, 1.6), (-5.2, 1.5, 1.0), lens=30, fstop=2)
    S('m14', (-4.9, -.75, 1.5), (-4.8, -.55, 1.52), (-4.42, .85, 1.5), lens=34, focus=co('hero'))
    S('m14b', (-4.25, -2.3, 1.45), (-4.15, -2.2, 1.45), (-4.25, .9, 1.45), lens=25, fstop=4, focus=co('hero'))
    k0, k1, kd, k2 = w(18, 'Mamie') + .1, w(18, 'Cent'), w(18, 'Dix'), w(18, 'UN')
    S('m14c', (-5.15, -.6, 1.6), (-5.18, -.45, 1.62), (-5.4, 1.34, 1.72), lens=34, focus=co('mamie'))
    S('m15c', (-3.2, -1.35, 1.5), (-3.25, -1.2, 1.5), (-3.5, .7, 1.5), lens=30, fstop=4, focus=co('hero'))
    P.shot(R['m15'], k1, (-5.3, -.35, 1.65), (-5.3, -.2, 1.67), (-5.4, 1.34, 1.8), lens=35, focus=co('mamie'))
    P.shot(k1, k2, (-5.25, -.12, 1.7), (-5.28, -.05, 1.72), (-5.4, 1.34, 1.86), lens=36, focus=co('mamie'))
    P.shot(k2, FIN['m15'], (-5.35, .02, 1.78), (-5.35, .15, 1.8), (-5.4, 1.34, 1.92), lens=36, focus=co('mamie'))
    S('m15b', (-3.55, -1.0, 1.5), (-3.5, -.8, 1.52), (-3.35, .35, 1.5), lens=34, focus=co('hero'))
    S('m16', (-5.1, -.85, 1.55), (-5.15, -.7, 1.55), (-5.4, 1.1, 1.58), lens=31, focus=co('mamie'))
    S('m17', (-5.15, -.5, 1.68), *sel[1:], lens=33, focus=co('mamie'))
    C.installer(); X = Chiffres(sc, C, REPO, avance=.55); d = w(14, 'Dix')
    X.poser('mamie', [(0, '1'), (d, '10'), *roule(c1 - .22, c1 + .02, 10, 100, .05), *roule(c2 - .1, c2 + .35, 100, 500, .05), *roule(k0, k1 + .02, 500, 100, .06), (kd, '10'), (k2, '1'), *roule(w(19, 'remonte') - .1, w(19, 'remonte') + .4, 1, 500, .05), (T[20], '1'), (w(20, 'combien'), '?')], haut=20,
            pulse=[(0, T[1]), (R['m6'], R['m7']), (k2, R['m15b']), (w(20, 'combien'), D)], plages=[(0, T[10]), (R['m3'], R['m5']), (R['m6'], R['m8']), (R['m9'], R['ph4']), (R['m14b'], R['m15b']), (R['m16'], D)])
    VISE = {'mamie': [[0, (-5.2, 0, 1.6)], [T[10], 'hero'], [R['m4'], (-4.7, .6, .9)], [T[13], 'hero'], [R['ph4'], 'hero'], [R['m16'], (-5.1, 0, 1.5)]], 'hero': [[0, 'marche'], [R['m2'], 'mamie'], [R['m14'], (-3.2, -1, 1.4)], [R['m14b'], (-2, -1, 1.3)], [R['m14b'] + .8, 'mamie'], [R['m15b'] + .25, (-3.5, -.9, 1.5)]]}

# ================================================================================================== regards, dessin, rendu
SEUL = sorted(FR); X.installer()
for js in JS: C.orienter(VISE, js, N, pas=2, seules=SEUL)
for js in JS:   # jamais un profil pur : de 3/4 on voit les deux yeux, donc l'émotion (sauf ceux qui marchent)
    cfg = json.load(open(js))
    for p in cfg['persos']:
        if 'orient' in p and not p['nom'].startswith('x_marche'): p['orient'] = [[k if p['nom'] == 'hero' and any(a <= i / 24 < b for a, b in p.get('marche_t') or []) else min(k, .55), d_] for i, (k, d_) in enumerate(p['orient'])]   # il court : de profil
    json.dump(cfg, open(js, 'w'))
if os.environ.get('REDESSINE', '1') == '1':
    ps = [subprocess.Popen(['node', REPO + '/scripts/blender/cartes_toi.js', js, f'/tmp/fois/cartes_{DEC}'], env=dict(os.environ, IMAGES=','.join(map(str, SEUL)))) for js in JS]
    assert all(p.wait() == 0 for p in ps)
C.recharger()
r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = int(os.environ.get('ECH', 8)); c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; c.transparent_max_bounces = 16; r.use_persistent_data = False
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; r.resolution_percentage = int(os.environ.get('PCT', 100))
if os.environ.get('SAUVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAUVE'])
os.makedirs(OUT, exist_ok=True)
for f in FR:
    sc.frame_set(f); r.filepath = f'{OUT}/f{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('IMG', f, flush=True)
