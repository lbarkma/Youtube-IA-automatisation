"""Piscine de la fac façon TOI (22/12), pour les Shorts ET les longues : vue EN COUPE, on voit sous l'eau et le bord en même temps.

    import decor_piscine as PI
    P = PI.piscine(sc, fps, duree)     # P['fond'] : assis (mode 'sit') sur un transat au fond du bassin ; P['fond_d'] à côté ; P['bord_g'], P['bord'], P['bord_d'] : debout sur la plage
    PI.lumiere(sc)
    PI.bulles(sc, fps, duree, (x, y, z), nom)   # colonne de bulles qui monte de la bouche

La vitre du bassin est en y = 0 : TOUTES les caméras restent devant (y < -0,1), la teinte de l'eau est portée par la vitre.
Surface de l'eau en z = 0, fond en z = -FOND, plage (bord) derrière le bassin à partir de y = LARGE.
"""
import math
import os

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, tuyau, uni
from decor_salon_noel import boule

TMP = '/tmp/decor_piscine'; ENCRE = '#2b2470'; R90 = math.pi / 2; FOND, LARGE = 2.25, 1.9


def _verre(nom, haut, bas, a_haut, a_bas, z0, z1):
    """Voile d'eau : transparent mélangé à une couleur, plus dense vers le fond (pas de volume : rapide et sans bruit)."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ'); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value, mr.inputs[2].default_value = z0, z1; L.new(geo.outputs['Position'], sep.inputs[0]); L.new(sep.outputs['Z'], mr.inputs[0])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[6].default_value = (*NT.lin(bas), 1); mix.inputs[7].default_value = (*NT.lin(haut), 1); L.new(mr.outputs[0], mix.inputs[0])
    em = N.new('ShaderNodeEmission'); L.new(mix.outputs[2], em.inputs[0]); tr = N.new('ShaderNodeBsdfTransparent'); al = N.new('ShaderNodeMapRange'); al.inputs[3].default_value, al.inputs[4].default_value = a_bas, a_haut; L.new(mr.outputs[0], al.inputs[0])
    sh = N.new('ShaderNodeMixShader'); L.new(al.outputs[0], sh.inputs[0]); L.new(tr.outputs[0], sh.inputs[1]); L.new(em.outputs[0], sh.inputs[2]); o = N.new('ShaderNodeOutputMaterial'); L.new(sh.outputs[0], o.inputs[0]); return m


def _plan(nom, V, m):
    me = bpy.data.meshes.new(nom); me.from_pydata(V, [], [tuple(range(len(V)))]); me.materials.append(m); o = NT.lier(bpy.data.objects.new(nom, me)); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; return o


def _caustiques():
    """Filets de lumière qui dansent sur le carrelage (dessinés une fois, la texture glisse)."""
    p = f'{TMP}/caustiques.png'
    if os.path.exists(p): return p
    os.makedirs(TMP, exist_ok=True); n = 768; g = np.random.default_rng(3); pts = g.uniform(0, n, (70, 2)); y, x = np.mgrid[0:n, 0:n].astype(np.float32); d1 = np.full((n, n), 1e9, np.float32); d2 = d1.copy()
    x2, y2 = x + 14 * np.sin(y * 2 * math.pi / n * 5), y + 14 * np.sin(x * 2 * math.pi / n * 4)
    for a, b in pts:
        for i in (-n, 0, n):
            for j in (-n, 0, n):
                d = np.hypot(x2 - a - i, y2 - b - j); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    v = np.clip(1 - (d2 - d1) / 13, 0, 1) ** 1.6; Image.fromarray((v * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)).save(p); return p


def _carreaux(fps, duree):
    """Carrelage du bassin : joints clairs, turquoise, reflets de lumière qui bougent."""
    m = bpy.data.materials.new('carreaux_eau'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .5
    geo = N.new('ShaderNodeNewGeometry'); tc = N.new('ShaderNodeTexCoord'); br = N.new('ShaderNodeTexBrick'); br.offset = 0; br.inputs['Color1'].default_value = (*NT.lin('#35bfe4'), 1); br.inputs['Color2'].default_value = (*NT.lin('#28acdc'), 1); br.inputs['Mortar'].default_value = (*NT.lin('#c8f6ff'), 1); br.inputs['Scale'].default_value = 1; br.inputs['Mortar Size'].default_value = .012; br.inputs['Brick Width'].default_value = br.inputs['Row Height'].default_value = .22
    im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(_caustiques(), check_existing=True); im.projection = 'BOX'; im.projection_blend = .2; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.62, .62, .62); L.new(geo.outputs['Position'], mp.inputs[0]); L.new(mp.outputs[0], im.inputs[0])
    for f, v in ((1, (0, 0, 0)), (int(duree * fps) + 1, (.05 * duree, .035 * duree, .02 * duree))): mp.inputs['Location'].default_value = v; mp.inputs['Location'].keyframe_insert('default_value', frame=f)
    for layer in nt.animation_data.action.layers:
        for fc in layer.strips[0].channelbags[0].fcurves:
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    # le carrelage suit la face : (x, z) au mur du fond, (x, y) au sol, (y, z) sur les côtés
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs[0]); no = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], no.inputs[0]); absn = []
    for i in range(2): a = N.new('ShaderNodeMath'); a.operation = 'ABSOLUTE'; L.new(no.outputs[(0, 2)[i]], a.inputs[0]); g = N.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; L.new(a.outputs[0], g.inputs[0]); absn.append(g.outputs[0])
    def choix(t, a, c): q = N.new('ShaderNodeMix'); L.new(t, q.inputs[0]); L.new(a, q.inputs[2]); L.new(c, q.inputs[3]); return q.outputs[0]
    u = choix(absn[0], sep.outputs['X'], sep.outputs['Y']); v = choix(absn[1], sep.outputs['Z'], sep.outputs['Y']); co = N.new('ShaderNodeCombineXYZ'); L.new(u, co.inputs[0]); L.new(v, co.inputs[1]); L.new(co.outputs[0], br.inputs['Vector'])
    L.new(br.outputs['Color'], b.inputs['Base Color']); L.new(im.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .55; return m


def _sapin_plat(x, y, z, h):
    """Sapin enneigé découpé, derrière une vitre."""
    for k in range(3):
        for m, e, dz in ((uni('#3f9a78', .8, 0, .25), 1, 0), (uni('#ffffff', .8, 0, .5), .62, .16)):
            w, b = h * (.30 - .07 * k) * e, z + h * (.12 + .26 * k); me = bpy.data.meshes.new('sp'); q = y - .002 * (k + 1) - (.001 if dz else 0); t = b + h * .38; me.from_pydata([(x - w, q, t - (t - b) * e), (x + w, q, t - (t - b) * e), (x, q, t)], [], [(0, 1, 2)]); me.materials.append(m); NT.lier(bpy.data.objects.new('sp', me))


def bulles(sc, fps, duree, pos, nom='bul', n=14, haut=None, graine=1, plages=None):
    """Bulles qui montent en se balançant jusqu'à la surface, en boucle. plages = [(t0, t1)] où elles existent."""
    g = np.random.default_rng(graine); m = uni('#eafcff', .08, 0, .9); x, y, z = pos; H = -z - .04 if haut is None else haut
    for i in range(n):
        o = boule(f'{nom}{i}', (0, 0, 0), g.uniform(.012, .042), m, seg=14); v, f, dx, dy = g.uniform(.55, .95), 1 - int(g.uniform(0, 2.2) * fps), g.uniform(-.10, .10), g.uniform(-.12, .02)
        while f < duree * fps + 1:
            k = int(H / v * fps)
            for u in np.linspace(0, 1, 6): o.location = (x + dx * u + .035 * math.sin(9 * u + i), y + dy * u, z + H * u); o.keyframe_insert('location', frame=round(f + u * k))
            o.scale = (.4,) * 3; o.keyframe_insert('scale', frame=f); o.scale = (1,) * 3; o.keyframe_insert('scale', frame=f + max(3, k // 3)); f += k + 1
        if plages is not None:
            o.hide_render = True; o.keyframe_insert('hide_render', frame=1)
            for a, b in plages: o.hide_render = False; o.keyframe_insert('hide_render', frame=max(1, round(a * fps) + 1)); o.hide_render = True; o.keyframe_insert('hide_render', frame=round(b * fps) + 1)


def _panneau(L, nom, fond, encre='#ffffff', w=1200, h=300, taille=150):
    os.makedirs(TMP, exist_ok=True); p = f'{TMP}/{nom}.png'; im = Image.new('RGB', (w, h), fond); d = ImageDraw.Draw(im)
    for i, t in enumerate(L):
        n = taille
        while d.textlength(t, font=_font(n)) > w * .9: n -= 4
        d.text((w / 2, h / 2 + (i - (len(L) - 1) / 2) * taille * 1.12), t, font=_font(n), fill=encre, anchor='mm')
    im.save(p); return p


def piscine(sc, fps=24, duree=10, transats=((-.05, .84),)):
    X, Y1, H = 4.6, 6.4, 4.4; eau = _carreaux(fps, duree); bl, inox, fo = uni('#fff8ea', .4), uni('#d8dfe8', .18, .9), uni('#2b3a6a', .4, .3); dal = MP.matiere('dalles', '#ffe2b0', .55, varie=.08); mur = MP.matiere('crepi', '#ffd9a0', .8, varie=.08); bleu = uni('#1f7fc8', .4)
    # bassin (coupe) : fond, mur du fond, côtés ; margelle ; ligne noire du couloir au sol, échelle
    boite('b_fond', (-X, 0, -FOND - .1), (X, LARGE, -FOND), eau, 0); boite('b_mur', (-X, LARGE, -FOND), (X, LARGE + .1, -.02), eau, 0); [boite('b_cote', (s * X - .05, 0, -FOND), (s * X + .05, LARGE, 0), eau, 0) for s in (-1, 1)]
    boite('b_frise', (-X, LARGE - .012, -.30), (X, LARGE + .02, -.10), bleu, 0); boite('b_ligne', (-X, .86, -FOND), (X, 1.06, -FOND + .006), uni('#1f5fa8', .5), 0)
    boite('marg', (-X, LARGE - .10, .06), (X, LARGE + .32, .17), bl, .03); boite('marg_b', (-X, LARGE - .02, -.02), (X, LARGE + .3, .07), bleu, 0); boite('plage', (-X, LARGE + .3, 0), (X, Y1, .15), dal, 0)
    for x in (2.05, 2.5): tuyau('ech', [(x, LARGE - .10, -1.3), (x, LARGE - .10, .75), (x, LARGE + .05, .95), (x, LARGE + .30, .95), (x, LARGE + .42, .8), (x, LARGE + .42, .15)], .024, inox)
    [boite('ech_m', (2.05, LARGE - .14, -.35 - .32 * i), (2.5, LARGE - .06, -.31 - .32 * i), inox, .008) for i in range(4)]
    # sous le bassin : la coupe continue (dalle, terre et cailloux), jamais de vide gris
    boite('c_dalle', (-X, .02, -FOND - .34), (X, LARGE, -FOND - .1), MP.matiere('crepi', '#d8d2c4', .8), 0); boite('c_terre', (-X, .03, -FOND - 3), (X, LARGE, -FOND - .34), MP.matiere('terre', '#a8683a', .8), 0); g = np.random.default_rng(8)
    [boule('c_cail', (g.uniform(-3, 3), .02, -FOND - g.uniform(.5, 1.6)), g.uniform(.05, .13), uni(('#d8b48a', '#8a5030', '#c89060')[i % 3], .8), (1.3, .3, .9), 14) for i in range(34)]
    # objets coulés au fond : anneaux de plongée, lunettes, pièce
    for i, (x, y, c) in enumerate(((-1.15, 1.2, '#ff5a4a'), (-.95, 1.42, '#ffd23a'), (1.2, 1.35, '#ff8ac0'))): tuyau(f'anneau{i}', [(x + .1 * math.cos(a), y + .1 * math.sin(a), -FOND + .03) for a in np.linspace(0, 6.3, 28)], .022, uni(c, .4))
    for x, y in transats:   # transats posés au fond du bassin : on s'y assoit comme à la plage (assise à 0,33 m)
        z = -FOND; toile = [uni('#ff6a4a', .6), uni('#fff6e4', .6)]
        for k in range(5): boite('tr_a', (x - .25 + .1 * k, y - .02, z + .30), (x - .15 + .1 * k, y + .42, z + .335), toile[k % 2], .008); d = boite('tr_d', (-.05, 0, 0), (.05, .03, .86), toile[k % 2], .008); d.location = (x - .20 + .1 * k, y + .40, z + .30); d.rotation_euler.x = -.42
        for sd in (-1, 1): boite('tr_p', (x + sd * .27 - .02, y - .02, z + .29), (x + sd * .27 + .02, y + .44, z + .34), bl, .01); [boite('tr_p', (x + sd * .27 - .02, q, z), (x + sd * .27 + .02, q + .04, z + .30), bl, .008) for q in (y, y + .38)]; d = boite('tr_m', (-.02, 0, 0), (.02, .04, .92), bl, .008); d.location = (x + sd * .27, y + .40, z + .29); d.rotation_euler.x = -.42
    # eau : voile de la vitre, voile près du mur (profondeur), surface vue par la tranche, rayons de lumière
    v = _verre('eau_v', '#6fe0f6', '#1468c0', .10, .26, -FOND, 0); _plan('eau_vitre', [(-X, 0, -FOND), (X, 0, -FOND), (X, 0, 0), (-X, 0, 0)], v); v2 = _verre('eau_v2', '#7fe4f8', '#1a78cc', .10, .44, -FOND, 0); _plan('eau_fond', [(-X, LARGE - .16, -FOND), (X, LARGE - .16, -FOND), (X, LARGE - .16, -.02), (-X, LARGE - .16, -.02)], v2)
    s = bpy.data.materials.new('surface'); s.use_nodes = True; b = s.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*NT.lin('#5fdcf0'), 1); b.inputs['Roughness'].default_value = .06; b.inputs['Alpha'].default_value = .62; b.inputs['Emission Color'].default_value = (*NT.lin('#8ff0ff'), 1); b.inputs['Emission Strength'].default_value = .22
    nx, ny = 150, 26; xs, ys = np.linspace(-X, X, nx), np.linspace(0, LARGE - .1, ny); me = bpy.data.meshes.new('surf'); me.from_pydata([(x, y, 0) for y in ys for x in xs], [], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]); me.materials.append(s); [setattr(p, 'use_smooth', True) for p in me.polygons]; so = NT.lier(bpy.data.objects.new('surface', me)); so.visible_shadow = False
    for k, (h, ec, vi) in enumerate(((.030, .95, .035), (.016, .42, -.055))):   # deux vagues qui se croisent
        w = so.modifiers.new(f'v{k}', 'WAVE'); w.use_normal = False; w.height, w.width, w.narrowness, w.speed = h, ec, 2.2 / ec, abs(vi); w.start_position_x, w.start_position_y = (-6, 3)[k], (-2, 5)[k]; w.time_offset = -4000; w.use_cyclic = True
    # liseré clair de la surface contre la vitre : c'est lui qui dit « ici, c'est l'eau »
    P = [(x, -.012, .014 * math.sin(x * 5.2) + .010 * math.sin(x * 11.3 + 1)) for x in np.linspace(-X, X, 240)]; lis = tuyau('lisere', P, .017, uni('#ffffff', .3, 0, 1.0)); lis.location.x = 0; lis.keyframe_insert('location', frame=1)
    for i in range(int(duree * 2) + 2): lis.location = (0, 0, .012 * math.sin(i * 1.9)); lis.keyframe_insert('location', frame=1 + i * fps // 2)
    r = _verre('rayon', '#f4ffff', '#9ff0ff', .20, .0, -FOND, 0)
    for i, (x, l) in enumerate(((-1.75, .20), (-1.0, .34), (-.15, .22), (.7, .36), (1.55, .24), (2.3, .3))): o = _plan(f'rayon{i}', [(x, 1.45 + .04 * i, -.02), (x + l, 1.45 + .04 * i, -.02), (x + l * 2.2 + .75, 1.45 + .04 * i, -FOND), (x + .62, 1.45 + .04 * i, -FOND)], r); [(setattr(o, 'location', (.10 * math.sin(k * 1.3 + i), 0, 0)), o.keyframe_insert('location', frame=1 + k * fps)) for k in range(int(duree) + 2)]
    # ligne d'eau (flotteurs rouges et blancs)
    P = np.linspace(-X, X, 92); [cylindre('flot', (x, 1.62, .012), .045, .045, .092, uni('#ff4a3a' if (i // 4) % 2 else '#ffffff', .4), 14, .008, axe=(1, 0, 0)) for i, x in enumerate(P)]
    # plage : plots de départ, bouées au mur, bancs, panneaux, horloge, grandes baies vitrées, plantes
    boite('mur_f', (-X, Y1, 0), (X, Y1 + .2, H), mur, 0); boite('mur_b', (-X, Y1 - .03, .15), (X, Y1, 1.15), uni('#35b8c8', .4), .004); boite('mur_l', (-X, Y1 - .05, 1.15), (X, Y1, 1.22), bl, .01); boite('plaf', (-X, -3.5, H), (X, Y1, H + .1), MP.matiere('planches', '#ffeccc', .8, varie=.05), 0); [boite('poutre', (x - .11, -3, H - .30), (x + .11, Y1, H), MP.matiere('planches', '#e0a060', .45), .02) for x in (-3.2, -1.1, 1.1, 3.2)]
    for s in (-1, 1): boite('mur_c', (s * X - .1, LARGE, 0), (s * X + .1, Y1, H), mur, 0)
    for i, (a, c) in enumerate(((-4.2, -2.35), (-2.15, -.3), (2.3, 4.2))):   # baies vitrées sur la neige
        boite('baie', (a, Y1 - .035, 1.5), (c, Y1 - .02, 3.8), uni('#8fc4f4', .3, 0, .62), 0); [_sapin_plat(x, Y1 - .042, 1.5, h) for x, h in ((a + .32, 1.0), (a + .72, .72), (c - .30, 1.15), (c - .70, .8))]; [boite('baie_m', q0, q1, bl, .012) for q0, q1 in (((a - .06, Y1 - .09, 1.42), (a + .03, Y1, 3.88)), ((c - .03, Y1 - .09, 1.42), (c + .06, Y1, 3.88)), ((a, Y1 - .09, 1.42), (c, Y1, 1.52)), ((a, Y1 - .09, 3.78), (c, Y1, 3.88)), (((a + c) / 2 - .025, Y1 - .08, 1.5), ((a + c) / 2 + .025, Y1, 3.8)), ((a, Y1 - .08, 2.75), (c, Y1, 2.80)))]
        [boule('b_ng', (a + .1 + .17 * j, Y1 - .04, 1.56), .09 + .03 * math.sin(j * 1.7 + i), uni('#ffffff', .9), (1.3, .3, .8), 14) for j in range(int((c - a) / .17))]
    for i, x in enumerate((-3.0, -1.5, 3.2)): boite('plot', (x - .24, LARGE + .32, .15), (x + .24, LARGE + .78, .52), bl, .03); boite('plot_d', (x - .26, LARGE + .28, .52), (x + .26, LARGE + .82, .58), bleu, .02); image(f'plot_n{i}', _panneau([str(i + 1)], f'plot{i}', '#fff8ea', '#1f7fc8', 300, 300, 240), .26, .26, (x, LARGE + .31, .34), (R90, 0, 0), emit=.15)
    image('pan', _panneau(['PISCINE DE LA FAC'], 'piscine', '#1f7fc8'), 1.96, .49, (1.05, Y1 - .07, 3.45), (R90, 0, 0), emit=.35); image('regle', _panneau(['INTERDIT', 'DE COURIR'], 'regle', '#ffd23a', ENCRE, 700, 420, 130), .84, .50, (.45, Y1 - .07, 1.95), (R90, 0, 0), emit=.2)
    cylindre('horl', (1.65, Y1 - .06, 2.1), .30, .30, .06, bleu, 40, .01, axe=(0, 1, 0)); cylindre('horl_f', (1.65, Y1 - .08, 2.1), .25, .25, .03, bl, 40, 0, axe=(0, 1, 0)); [tuyau('aig', [(1.65, Y1 - .10, 2.1), (1.65 + a, Y1 - .10, 2.1 + c)], .012, uni(k, .5)) for a, c, k in ((.10, .10, ENCRE), (-.02, .2, ENCRE), (.12, -.14, '#e8203a'))]
    def bouee(x, y, z, R=.26):
        for k in range(8): A = np.linspace(k * math.pi / 4, (k + 1) * math.pi / 4, 9); tuyau('bouee', [(x + R * math.cos(a), y, z + R * math.sin(a)) for a in A], .062, uni('#ff4a3a' if k % 2 else '#ffffff', .45))
    bouee(-2.25, Y1 - .10, .92 + .55); bouee(2.25, Y1 - .10, 1.47)
    for x0 in (-2.0, 1.2): [boite('banc', (x0, Y1 - .62 + .13 * k, .55), (x0 + 1.5, Y1 - .52 + .13 * k, .59), MP.matiere('planches', '#d8904a', .4, (0, 90, 0)), .01) for k in range(3)]; [boite('banc_p', (x, Y1 - .6, .15), (x + .06, Y1 - .26, .55), fo, .01) for x in (x0 + .15, x0 + 1.3)]
    for i, (x, c) in enumerate(((-1.7, '#ff8ac0'), (-1.2, '#ffd23a'), (1.7, '#5ac878'))): boite('serv', (x - .16, Y1 - .60, .59), (x + .16, Y1 - .30, .68), uni(c, .9), .03)
    boule('ballon', (2.95, 4.2, .43), .28, uni('#ffffff', .4), seg=32); [boule('ballon_b', (2.95, 4.2, .43), .283, uni(c, .4), (1, 1, .28), 32) for c in ('#ff4a3a',)]
    for i in range(5): boite(f'planche{i}', (3.55, 4.6 + .09 * i, .15), (3.95, 4.66 + .09 * i, .95), uni(('#ff5a4a', '#ffd23a', '#5ac878', '#3f8cff', '#ff8ac0')[i], .5), .02)
    for i, x in enumerate((-3.9, 3.95)): FAC.pot(f'pl{i}', (x, 5.7, .15), .28, .5, ('#58ae50', '#3f8f2c', '#8fd06a'), 5 + i, '#fff0dc')
    for i, (x, y) in enumerate(((-1.7, 2.6), (.0, 3.6), (1.7, 2.6), (0, 1.0))): tuyau('su_f', [(x, y, H), (x, y, 3.75)], .009, fo); cylindre('su', (x, y, 3.52), .24, .08, .24, uni('#ff7a4a', .4), 28, .01); boule('su_a', (x, y, 3.53), .10, uni('#fff0c0', .3, 0, 5), seg=18)
    # lumières : plage chaude, bassin froid éclairé d'en haut et de face
    _l = FAC._lampe; _l('pi_haut', 170, 3.6, (1, .93, .80), (0, 3.0, 4.2)); _l('pi_dev', 95, 2.6, (1, .95, .88), (-.8, -1.9, 2.9), (52, 0, -10)); _l('pi_baie', 60, 3, (.82, .92, 1), (-2.4, Y1 - .4, 2.8), (-78, 0, 0)); _l('pi_eau', 90, 2.4, (.72, .96, 1), (0, .95, -.05)); _l('pi_eau_d', 62, 2.4, (.82, .97, 1), (.2, -2.2, -.6), (84, 0, 0))
    return {'fond': (-.05, .80, -FOND), 'fond_g': (-.46, .80, -FOND), 'fond_d': (.46, .88, -FOND), 'bord_g': (-.62, LARGE + .62, .15), 'bord': (0, LARGE + .75, .15), 'bord_d': (.62, LARGE + .62, .15)}


def lumiere(sc): FAC.lumiere(sc)


if __name__ == '__main__':   # contrôle : python decor_piscine.py sortie_dir [pct]
    import sys
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; out = sys.argv[1]; piscine(sc); lumiere(sc); bulles(sc, 24, 10, (0, .7, -.9)); sc.frame_set(60)
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[2]) if len(sys.argv) > 2 else 50; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; c.transparent_max_bounces = 16; r.image_settings.file_format = 'JPEG'
    for n, p, v, l in (('coupe', (0, -4.2, .35), (0, 1.5, .05), 24), ('eau', (.2, -1.6, -1.0), (0, 1.0, -1.05), 24), ('bord', (0, -.6, 1.6), (0, 3, 1.35), 24)):
        k = bpy.data.cameras.new(n); k.lens = l; k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 24; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/pi_{n}.jpg'; bpy.ops.render.render(write_still=True)
