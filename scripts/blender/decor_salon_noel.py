"""Salon de réveillon façon TOI (22/12) : sapin décoré, cheminée allumée, fenêtre sur la neige, grande table dressée ;
et la vitrine d'une bijouterie le soir. Fait pour les Shorts ET les longues.

    import decor_salon_noel as SN
    P = SN.salon(sc, fps=24, duree=50)        # P['places'] = pieds des 4 convives DERRIÈRE la table (z négatif = assis)
    V = SN.vitrine(sc, prix='400 €')          # bijouterie, posée loin du salon (SN.VITRINE)
    SN.lumiere(sc)                            # ciel du soir, vue Standard

La pièce : x de -3.3 à 3.3, mur du fond en y = 3.1, on filme depuis y < 0 (le mur de devant n'existe pas). La nappe tombe
jusqu'au sol : les cartes des convives descendent de 0,40 m derrière elle, ils ont l'air assis sans dessin spécial.
noel=False : le même salon sans sapin, chaussettes, guirlandes ni cadeaux (le reste de l'année).
"""
import math
import os

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import _font, image
from decor_maison_campagne import blocs, boite, cylindre, pot, tuyau, uni

VITRINE = (40.0, 0.0)
TMP = '/tmp/salon_noel'


def boule(nom, c, r, m, ech=(1, 1, 1), seg=20):
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, seg + 1)[:-1], np.linspace(0, np.pi, seg // 2 + 1)); S = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)], -1).reshape(-1, 3)
    F = [[j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg] for j in range(seg // 2) for i in range(seg)]
    me = bpy.data.meshes.new(nom); me.from_pydata([tuple(p) for p in S * r * np.array(ech)], [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(m)
    o = NT.lier(bpy.data.objects.new(nom, me)); o.location = c; return o


def _dehors(p, soir=True):
    """Village sous la neige au crépuscule : collines blanches, maisons allumées, sapins."""
    if os.path.exists(p):
        return p
    W, H = 1200, 1200; r = np.random.default_rng(5); t = np.linspace(0, 1, H)[:, None, None]; a, b, c = (MP.rgb(x) for x in ('#3a4fa8', '#8f86d8', '#ffc4a0'))
    im = np.broadcast_to(np.where(t < .5, a + (b - a) * t * 2, b + (c - b) * (t * 2 - 1).clip(0, 1)), (H, W, 3)); im = Image.fromarray((im * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for _ in range(60):
        x, y = r.integers(0, W), r.integers(0, 420); d.ellipse([x, y, x + 5, y + 5], fill='#fff6d8')
    for k, (y0, amp, col) in enumerate(((640, 60, '#a9b4ec'), (740, 50, '#c9d2f8'), (880, 40, '#eef3ff'))):
        xs = np.arange(0, W + 20, 20); ys = y0 + amp * np.sin(xs / (170 + 40 * k) + k * 2); d.polygon([(0, H)] + list(zip(xs.tolist(), ys.tolist())) + [(W, H)], fill=col)
        for x in r.integers(20, W - 40, 9 - 2 * k):
            y = y0 + amp * math.sin(x / (170 + 40 * k) + k * 2) + 14; h = 60 + 34 * k
            for e in range(3):
                yy = y - h * .28 * e; w = h * (.36 - .09 * e); d.polygon([(x - w, yy), (x + w, yy), (x, yy - h * .5)], fill='#2f5f86' if k < 2 else '#2a6a5a'); d.polygon([(x - w * .5, yy - h * .25), (x + w * .5, yy - h * .25), (x, yy - h * .5)], fill='#ffffff')
        if k:
            for x in r.integers(60, W - 200, 3):
                y = y0 + amp * math.sin(x / (170 + 40 * k) + k * 2) + 26; s = 56 + 44 * k; d.rectangle([x, y - s, x + s * 1.5, y], fill='#c8703f' if x % 2 else '#d89a5a', outline='#2b2470', width=4)
                d.polygon([(x - s * .2, y - s), (x + s * 1.7, y - s), (x + s * .75, y - s * 1.75)], fill='#ffffff', outline='#2b2470'); [d.rectangle([x + s * q, y - s * .7, x + s * (q + .32), y - s * .3], fill='#ffd45a', outline='#2b2470', width=3) for q in (.22, .92)]
    os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p); return p


def _cadre_famille(p, k):
    im = Image.new('RGB', (400, 480), ('#ffe9c0', '#d6efff', '#ffdfe6')[k]); d = ImageDraw.Draw(im); I = '#2b2470'
    for x, s, c, ch in (((140, 1.0, '#f0803a', '#4a2c1a'), (270, .7, '#c8323a', '#3a2416')), ((200, 1.0, '#a85aa0', '#e2e2ea'),), ((200, .85, '#c8323a', '#3a2416'),))[k]:
        y = 470; h = 330 * s; d.rounded_rectangle([x - 62 * s, y - h * .55, x + 62 * s, y + 40], 30, fill=c, outline=I, width=8); d.ellipse([x - 78 * s, y - h, x + 78 * s, y - h * .47], fill='#ffffff', outline=I, width=8)
        d.chord([x - 84 * s, y - h * 1.05, x + 84 * s, y - h * .5], 180, 360, fill=ch, outline=I, width=8); [d.ellipse([x + e - 9 * s, y - h * .74, x + e + 9 * s, y - h * .64], fill=I) for e in (-28 * s, 28 * s)]; d.arc([x - 26 * s, y - h * .68, x + 26 * s, y - h * .56], 20, 160, fill=I, width=7)
    os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p); return p


def paquet(nom, pos, t, papier, ruban, rot=0.0):
    """Cadeau emballé : ruban croisé et nœud. Renvoie l'objet racine (déplaçable)."""
    x, y, z = 0, 0, 0; w, l, h = t; R = bpy.data.objects.new(nom, None); NT.lier(R); m, rb = uni(papier, .45), uni(ruban, .35)
    L = [boite(nom + '_b', (-w / 2, -l / 2, 0), (w / 2, l / 2, h), m, .012), boite(nom + '_r1', (-w * .09, -l / 2 - .004, -.001), (w * .09, l / 2 + .004, h + .005), rb, .003), boite(nom + '_r2', (-w / 2 - .004, -l * .09, -.002), (w / 2 + .004, l * .09, h + .006), rb, .003)]
    for a in (-.6, .6, 2.5, 3.8):
        o = boule(nom + '_n', (.055 * math.cos(a), .055 * math.sin(a), h + .035), .045, rb, (1.3, .55, .6), 14); o.rotation_euler = (0, -.4, a); L.append(o)
    L.append(boule(nom + '_n0', (0, 0, h + .03), .026, rb, seg=12))
    for o in L:
        o.parent = R
    R.location = pos; R.rotation_euler.z = rot; return R


def sapin_decore(pos, h=2.45, fps=24, duree=10, graine=2):
    x, y, z = pos; NT.sapin('sapin_noel', (x, y, z + .28), h, graine); r = np.random.default_rng(3); k = h / 6.3
    cylindre('sapin_pot', (x, y, z), .2, .26, .34, uni('#c8323a', .5), bis=.02); cylindre('sapin_pot_b', (x, y, z + .27), .275, .275, .06, uni('#ffd23a', .35, .5), bis=.012)
    zb = z + .28; R = lambda u: k * 1.35 * max(.05, 1 - u) ** .9 * 1.02   # rayon du feuillage à la hauteur relative u (0 = bas)
    cols = ['#e8203a', '#ffc21e', '#3f8cff', '#ff6fa0', '#ffffff']; n = 58
    for i in range(n):
        u = (i + .5) / n * .9; a = i * 2.39996; rr = R(u); zz = zb + k * (.95 + u * 5.0) - .02
        boule(f'boule_sapin{i}', (x + rr * math.cos(a), y + rr * math.sin(a), zz), .042 - .012 * u, uni(cols[i % 5], .18, .15), seg=16)
    for fam in range(3):   # ampoules : trois familles qui clignotent à tour de rôle
        m = bpy.data.materials.new(f'ampoule{fam}'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, .8, .35, 1); b.inputs['Emission Color'].default_value = (1, .72, .25, 1); s = b.inputs['Emission Strength']
        for f in range(0, int(duree * fps) + 12, 12):
            s.default_value = 7 if (f // 12) % 3 != fam else 2; s.keyframe_insert('default_value', frame=f + 1)
        for i in range(fam, 84, 3):
            u = i / 84 * .92; a = i * .47; rr = R(u) * 1.05; boule(f'ampoule{i}', (x + rr * math.cos(a), y + rr * math.sin(a), zb + k * (.85 + u * 5.1)), .017, m, seg=10)
    import bmesh
    from decor_maison_campagne import _obj
    bm = bmesh.new(); pts = [(math.sin(j * math.pi / 5) * (.15 if j % 2 == 0 else .065), math.cos(j * math.pi / 5) * (.15 if j % 2 == 0 else .065)) for j in range(10)]; c1, c2 = bm.verts.new((0, -.045, 0)), bm.verts.new((0, .045, 0)); v = [bm.verts.new((px, 0, pz)) for px, pz in pts]
    for j in range(10):
        bm.faces.new((c1, v[j], v[(j + 1) % 10])); bm.faces.new((c2, v[(j + 1) % 10], v[j]))
    o = _obj('etoile_sapin', bm, uni('#ffd23a', .25, .2, 1.4)); o.location = (x, y, zb + h * 1.0 + .06)


def _guirlande(nom, pts, r=.075, n=900, graine=1, ampoules=0):
    """Guirlande de sapin naturelle le long d'une ligne de points, avec baies rouges et petites lumières."""
    P = np.array(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = max(2, int(d[-1] / (r * 1.1))); g = lambda s: np.array([np.interp(s, d, P[:, i]) for i in range(3)])
    NT.poser(NT.touffe(nom, [(*g(d[-1] * i / (m - 1)), r) for i in range(m)], n, .05, ['#0f4a30', '#1f7a40', '#58ae50'], ['#e8203a', '#ff5a4a', '#c8182e'], .10, graine), nom, (0, 0, 0))
    for i in range(ampoules):
        c = g(d[-1] * (i + .5) / ampoules); boule(f'{nom}_l{i}', (c[0], c[1] - r * 1.02, c[2] - .02), .016, uni('#ffd070', .3, 0, 6), seg=10)


def cheminee(x, y, fps, duree, noel=True):
    """Cheminée en pierre, manteau en bois, feu qui danse. x = milieu, y = plan du mur."""
    p, mo = MP.matiere('pierre', echelle=.55), MP.matiere('moellons', echelle=.5); bo = MP.matiere('planches', '#8a4e28', .5, (0, 90, 0)); f = y - .42
    for s in (-1, 1):
        boite('chem_pied', (x + s * .72 - .2, f, 0), (x + s * .72 + .2, y, 1.12), p, .03)
    boite('chem_linteau', (x - .92, f - .02, .92), (x + .92, y, 1.2), p, .03); boite('chem_hotte', (x - .72, y - .3, 1.3), (x + .72, y, 2.8), mo, .03); boite('chem_manteau', (x - 1.02, f - .1, 1.2), (x + 1.02, y, 1.31), bo, .02)
    boite('chem_fond', (x - .54, y - .05, 0), (x + .54, y - .03, .95), uni('#4a2c26', .9), 0); boite('chem_atre', (x - .95, f - .42, 0), (x + .95, y, .05), MP.matiere('dalles', '#c8a888', .5), .015)
    for i, (dx, dz, an) in enumerate(((-.12, .11, 5), (.13, .11, -6), (0, .2, 12))):
        c = cylindre(f'buche{i}', (0, 0, -.27), .06, .055, .54, MP.matiere('planches', '#6a3a20', .3), 14, .008); c.location = (x + dx, y - .22, dz + .05); c.rotation_euler = (0, math.radians(90 + an), 0)
    r = np.random.default_rng(8)
    for i in range(9):   # flammes : gouttes émissives qui s'étirent
        q = i % 3; col = ('#ff6a1e', '#ffa51e', '#ffe27a')[q]; h = (.36, .27, .16)[q] * r.uniform(.8, 1.15); o = cylindre(f'flamme{i}', (0, 0, 0), .075 - .018 * q, .002, h, uni(col, .5, 0, (2.0, 2.6, 3.4)[q]), 14); o.location = (x + r.uniform(-.24, .24), y - .24 - .035 * q, .2)
        for k in range(0, int(duree * fps) + 4, 4):
            o.scale = (r.uniform(.8, 1.2), 1, r.uniform(.7, 1.25)); o.rotation_euler = (0, r.uniform(-.14, .14), 0); o.keyframe_insert('scale', frame=k + 1); o.keyframe_insert('rotation_euler', frame=k + 1)
    L = bpy.data.lights.new('feu', 'POINT'); L.color = (1, .5, .18); L.shadow_soft_size = .2; lo = NT.lier(bpy.data.objects.new('feu', L)); lo.location = (x, f - .12, .45)
    for k in range(0, int(duree * fps) + 5, 5):
        L.energy = 34 * r.uniform(.8, 1.15); L.keyframe_insert('energy', frame=k + 1)
    z = 1.315
    for i, dx in enumerate((-.62, .02, .6)):   # photos de famille sur le manteau
        w = (.27, .2, .2)[i]; boite(f'cadre_ch{i}', (x + dx - w / 2 - .025, y - .42, z), (x + dx + w / 2 + .025, y - .39, z + w * 1.2 + .05), uni('#b8862a', .3, .6), .008); image(f'photo_ch{i}', _cadre_famille(f'{TMP}/famille{i}.png', i), w, w * 1.2, (x + dx, y - .425, z + w * .6 + .025), (math.pi / 2, 0, 0), emit=.3)
    for dx, h in ((-.3, .2), (.3, .15), (-.9, .22), (.9, .17)):
        cylindre('cire', (x + dx, y - .38, z), .032, .032, h, uni('#fff1d8', .5), 18, .006); cylindre('mecheflamme', (x + dx, y - .38, z + h), .013, .001, .05, uni('#ffb030', .4, 0, 7), 10)
    if noel:
        _guirlande('guir_ch', [(x - 1.0, f - .06, 1.25), (x - .5, f - .1, 1.12), (x, f - .06, 1.24), (x + .5, f - .1, 1.12), (x + 1.0, f - .06, 1.25)], .06, 1500, 4, 14)
        for i, (dx, c) in enumerate(((-.62, '#e8203a'), (-.21, '#2f9a4a'), (.21, '#e8203a'), (.62, '#3f7ac8'))):   # chaussettes
            m, bl = uni(c, .85), uni('#ffffff', .9); yy = f - .16; boite('chau_h', (x + dx - .07, yy, .74), (x + dx + .07, yy + .05, 1.0), m, .025); boite('chau_p', (x + dx - .07, yy, .66), (x + dx + .16, yy + .05, .79), m, .03); boite('chau_r', (x + dx - .085, yy - .012, .97), (x + dx + .085, yy + .062, 1.05), bl, .02)


def _table(noel=True):
    x0, x1, y0, y1, z = -2.1, 2.15, .32, 1.12, .76; nap, rou = uni('#fbf3e6', .85), uni('#d0283a', .8); r = np.random.default_rng(6)
    boite('nappe_dessus', (x0, y0, z - .03), (x1, y1, z), nap, .012)
    V, F, N = [], [], []; n = 260   # nappe qui tombe en plis jusqu'au sol, devant et sur les côtés
    pts = [(x0, y1), (x0, y0), (x1, y0), (x1, y1)]; seg = [np.linspace(pts[i], pts[i + 1], (40, n, 40)[i]) for i in range(3)]; Q = np.concatenate(seg); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    nr = np.concatenate([np.tile(v, (k, 1)) for v, k in (((-1, 0), 40), ((0, -1), n), ((1, 0), 40))]).astype(float); m = len(Q)
    for j, zz in enumerate((z - .006, z - .1, .42, .02)):
        a = (0, .012, .03, .05)[j]; onde = a * np.sin(s * 17 + .6 * np.sin(s * 3)); P = Q + nr * (.012 + a * .6 + onde)[:, None]; V += [(*p, zz) for p in P]; tg = np.stack([-nr[:, 1], nr[:, 0]], 1); N += [(*v, .05) for v in nr - tg * (a * 17 * np.cos(s * 17))[:, None] * .7]
    F = [[j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1] for j in range(3) for i in range(m - 1)]
    NT.lier(bpy.data.objects.new('nappe_tombe', NT.maille('nappe_tombe', V, F, np.ones((len(V), 3)), NT._unit(np.array(N)), nap)))
    boite('chemin', (x0 + .04, y0 + .27, z + .001), (x1 - .04, y1 - .27, z + .006), rou, .002); boite('bas_nappe', (x0 + .1, y0 + .06, 0), (x1 - .1, y1, z - .05), nap, 0)
    for i, x in enumerate((-1.25, -.42, .42, 1.25)):   # quatre couverts
        for (rr, h, c, zz) in ((.135, .012, '#c8323a' if noel else '#7fb8d8', 0), (.11, .02, '#ffffff', .012)):
            cylindre('assiette', (x, y1 - .15, z + zz), rr * .85, rr, h, uni(c, .3), 32, .004)
        cylindre('verre_p', (x + .2, y1 - .13, z), .03, .012, .012, uni('#dff2ff', .1), 20); cylindre('verre_t', (x + .2, y1 - .13, z + .01), .005, .005, .07, uni('#dff2ff', .1), 10); cylindre('verre_c', (x + .2, y1 - .13, z + .08), .022, .036, .075, uni(('#ffcf5a', '#e8405a')[i % 2], .12), 20, .004)
        boite('serviette', (x - .24, y1 - .21, z + .004), (x - .16, y1 - .07, z + .016), uni('#2f9a4a' if noel else '#ffd23a', .85), .006)
    # au milieu : bûche, dinde, clémentines, bougies basses
    bx, by = -.86, .62; boite('plat_buche', (bx - .27, by - .1, z + .006), (bx + .27, by + .1, z + .018), uni('#f4f7ff', .25), .006)
    c = cylindre('buche_noel', (0, 0, -.22), .068, .068, .44, MP.matiere('planches', '#7a4322', .22), 24, .012); c.location = (bx, by, z + .085); c.rotation_euler = (0, math.pi / 2, 0)
    for s in (-1, 1):
        for q, col in ((.062, '#f6dcae'), (.042, '#8a5230'), (.022, '#f6dcae')):
            d = cylindre('buche_bout', (0, 0, 0), q, q, .004 + (.062 - q) * .1, uni(col, .7), 22, axe=(s, 0, 0)); d.location = (bx + s * .221, by, z + .085)
    for i in range(7):
        boule('buche_neige', (bx - .18 + i * .06, by + .01 * (-1) ** i, z + .152), .024, uni('#ffffff', .8), (1.2, 1.2, .6), 12)
    for dx in (-.1, .1):
        boule('buche_baie', (bx + dx, by, z + .175), .018, uni('#e8203a', .2), seg=12)
    tx, ty = .86, .62; cylindre('plat_dinde', (tx, ty, z + .006), .19, .23, .02, uni('#f4f7ff', .25), 40, .005); br = uni('#c8702a', .35); boule('dinde', (tx, ty, z + .115), .125, br, (1.25, .95, .8), 26)
    for s in (-1, 1):
        boule('dinde_c', (tx + .09, ty - s * .09, z + .1), .06, br, (1.3, .8, .9), 18); d = cylindre('dinde_os', (tx + .15, ty - s * .1, z + .12), .012, .015, .09, uni('#fff1d8', .5), 12, axe=(1, -s * .2, .5)); boule('dinde_bout', (tx + .235, ty - s * .115, z + .165), .02, uni('#fff1d8', .5), seg=12)
    for i in range(12):
        a = i * math.pi / 6; boule('dinde_t', (tx + .19 * math.cos(a), ty + .175 * math.sin(a), z + .04), .023, uni('#e8302a' if i % 3 else '#7ac05a', .3), seg=12)
    cx = 0; cylindre('coupe', (cx, .62, z + .006), .09, .15, .07, uni('#3f7ac8', .3), 30, .006)
    for i in range(9):
        a = i * 2.4; q = .075 if i < 6 else .03; boule('clementine', (cx + q * math.cos(a), .62 + q * math.sin(a), z + (.09 if i < 6 else .135)), .036, uni('#ff9a1e', .5), (1, 1, .88), 16)
    for x in (-1.75, -.42, .42, 1.62):
        cylindre('bougie_p', (x, .5, z + .006), .045, .04, .015, uni('#e8b030', .25, .7), 20, .004); cylindre('bougie', (x, .5, z + .02), .017, .017, .1, uni('#d0283a', .5), 14, .003); cylindre('bougie_f', (x, .5, z + .122), .011, .001, .042, uni('#ffb030', .4, 0, 7), 10)


def salon(sc, fps=24, duree=10, noel=True):
    mur = MP.matiere('crepi', '#f2b56a', .7, varie=.10); lam = MP.matiere('planches', '#3f8f86', .45); cim = MP.matiere('planches', '#fbf0dc', .3, (0, 90, 0)); pout = MP.matiere('planches', '#8a4e28', .6, (0, 0, 90)); Y, X, H = 3.1, 3.3, 2.75
    boite('sol', (-X - .1, -4.5, -.1), (X + .1, Y, 0), MP.matiere('planches', '#c07a42', .9, (0, 0, 90)), 0); boite('plafond', (-X, -2.2, H), (X, Y, H + .1), MP.matiere('crepi', '#fff0d4', .8), 0)
    for i, x in enumerate(np.arange(-2.7, 3.0, 1.08)):
        boite(f'poutre{i}', (x - .07, -2.2, H - .15), (x + .07, Y, H + .02), pout, .02)
    # mur du fond percé d'une fenêtre, murs de côté
    a, b, c, d = -.62, .72, 1.02, 2.26
    for k, (p, q) in enumerate((((-X, 0), (a, H)), ((b, 0), (X, H)), ((a, 0), (b, c)), ((a, d), (b, H)))):
        boite(f'mur_f{k}', (p[0], Y, p[1]), (q[0], Y + .22, q[1]), mur, 0)
    for s in (-1, 1):
        boite(f'mur_c{s}', (s * X - .1, -4.5, 0), (s * X + .1, Y, H), mur, 0); boite(f'lam_c{s}', (s * (X - .1) - .025, -4.5, 0), (s * (X - .1) + .025, Y - .03, .92), lam, .006); boite(f'cim_c{s}', (s * (X - .1) - .05, -4.5, .92), (s * (X - .1) + .05, Y - .03, .99), cim, .012)
    boite('lam_f', (-X + .1, Y - .05, 0), (X - .1, Y + .01, .92), lam, .006); boite('cim_f', (-X + .1, Y - .08, .92), (X - .1, Y + .01, .99), cim, .012); boite('corniche', (-X, Y - .07, H - .2), (X, Y + .01, H - .1), cim, .012)
    # fenêtre : village sous la neige, flocons entre l'image et la vitre, neige sur l'appui
    image('dehors', _dehors(f'{TMP}/dehors.png'), 3.4, 3.4, (.05, Y + 1.7, 1.75), (math.pi / 2, 0, 0), emit=.75); bl = uni('#fff6e4', .5)
    for p, q in (((a, c), (a + .07, d)), ((b - .07, c), (b, d)), ((a, d - .07), (b, d)), ((a, c), (b, c + .07)), (((a + b) / 2 - .035, c), ((a + b) / 2 + .035, d)), ((a, 1.78), (b, 1.82))):
        boite('fen', (p[0], Y - .02, p[1]), (q[0], Y + .07, q[1]), bl, .01)
    boite('fen_appui', (a - .1, Y - .17, c - .06), (b + .1, Y + .02, c), cim, .015); [boule('fen_neige', (x, Y + .13, c + .02), .12, uni('#ffffff', .9), (1.3, .6, .55), 16) for x in np.arange(a + .1, b, .2)]
    for s, x in ((0, a), (1, b)):
        r_ = 16; V, F, Nn = [], [], []
        for j in range(9):
            t = j / 8; lar = 1 - .5 * math.sin(min(1, t / .7) * math.pi / 2) if t < .7 else .5 + (t - .7) * .7
            for i in range(r_):
                u = i / (r_ - 1); V.append((x + (-.16 + .5 * u * lar) * (1 if s == 0 else -1), Y - .1 - .025 * math.sin(u * 24), 2.42 - t * 1.62)); Nn.append(((-.7 if s == 0 else .7) * math.cos(u * 24), -1, 0))
        NT.lier(bpy.data.objects.new('rideau', NT.maille('rideau', V, [[j * r_ + i, j * r_ + i + 1, (j + 1) * r_ + i + 1, (j + 1) * r_ + i] for j in range(8) for i in range(r_ - 1)], np.ones((len(V), 3)), NT._unit(np.array(Nn)), uni('#d0283a', .85))))
    cylindre('tringle', (a - .35, Y - .1, 2.44), .018, .018, b - a + .7, uni('#b8862a', .3, .8), 14, axe=(1, 0, 0)); r = np.random.default_rng(2); ng = uni('#ffffff', .9, 0, .8)
    for i in range(70):
        o = boule(f'flocon{i}', (0, 0, 0), r.uniform(.009, .02), ng, seg=8); x, y, z0, v = r.uniform(-1.2, 1.3), Y + r.uniform(.3, 1.4), r.uniform(0, 2.4), r.uniform(.35, .6); f0 = 1
        while f0 < duree * fps + 1:   # il tombe, remonte d'un coup (hors du cadre), recommence
            n = max(2, int(z0 / v * fps)); o.location = (x, y, .7 + z0); o.keyframe_insert('location', frame=f0); o.location = (x + .15 * math.sin(i), y, .7); o.keyframe_insert('location', frame=f0 + n - 1); f0 += n; z0 = 2.4
        for layer in o.animation_data.action.layers:
            for fc in layer.strips[0].channelbags[0].fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
    cheminee(-2.02, Y, fps, duree, noel)
    # mur du fond à droite : cadres, horloge ; à gauche de la fenêtre : applique
    for i, (x, z, w) in enumerate(((1.12, 1.95, .26), (1.12, 1.5, .22))):
        boite(f'cadre_m{i}', (x - w / 2 - .035, Y - .04, z - w * .6 - .035), (x + w / 2 + .035, Y - .002, z + w * .6 + .035), uni('#8a4e28', .5), .01); image(f'photo_m{i}', _cadre_famille(f'{TMP}/famille{i + 1}.png', i + 1), w, w * 1.2, (x, Y - .046, z), (math.pi / 2, 0, 0), emit=.3)
    # meuble bas à droite, plante, lampe ; fauteuil à gauche
    boite('buffet', (2.62, -1.2, 0), (3.18, .5, .85), MP.matiere('planches', '#b06a38', .45), .02); [boite('buffet_p', (2.6, y, .1), (2.63, y + .5, .75), MP.matiere('planches', '#c88048', .35), .012) for y in (-1.12, -.58, -.04)]
    pot('plante', (2.9, -.9, .85), .12, .18, ('#e8203a', '#ff5a4a', '#c8182e'), 3, '#fbf0dc'); cylindre('lampe_p', (2.9, .1, .85), .07, .03, .22, uni('#3f7ac8', .3), 24, .01); cylindre('lampe_a', (2.9, .1, 1.05), .16, .1, .2, uni('#ffe2a0', .6, 0, 1.2), 24, .004)
    boite('tapis', (-2.4, -.55, 0), (2.5, 1.9, .012), uni('#c8485a', .95), .004); boite('tapis2', (-2.25, -.42, .004), (2.35, 1.78, .016), uni('#f0c890', .95), .004)
    _table(noel)
    if noel:
        sapin_decore((2.35, 2.25, 0), 2.3, fps, duree)
        for i, (x, y, t, p_, rb, ro) in enumerate(((1.72, 2.3, (.34, .3, .26), '#3f7ac8', '#ffffff', .3), (2.1, 1.72, (.3, .26, .2), '#ffd23a', '#e8203a', -.2), (2.62, 1.62, (.36, .3, .32), '#e8203a', '#ffd23a', .15), (1.75, 2.72, (.26, .26, .42), '#2f9a4a', '#ffd23a', 0))):
            paquet(f'cadeau{i}', (x, y, 0), t, p_, rb, ro)
        _guirlande('guir_f', [(a - .3, Y - .16, 2.42), (a, Y - .2, 2.5), ((a + b) / 2, Y - .2, 2.4), (b, Y - .2, 2.5), (b + .3, Y - .16, 2.42)], .055, 1100, 9, 10)
        for k, (xa, xb) in enumerate(((-3.1, 0.0), (0.0, 3.1))):   # guirlande lumineuse sous la première poutre
            P = [(xa + (xb - xa) * u, 1.35, H - .17 - .28 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 25)]; tuyau(f'fil{k}', P, .005, uni('#2b3a50', .6)); [boule('amp_fil', (p[0], p[1], p[2] - .03), .024, uni(('#ffd070', '#ff8a5a', '#8fd0ff', '#ffe9a0')[i % 4], .3, 0, 4), seg=10) for i, p in enumerate(P[1:-1:2])]
    # lumière : suspension chaude, grande source douce devant, lueur bleue par la fenêtre
    for n, e, s, col, lo, ro in (('salon_devant', 105, 3.2, (1, .92, .8), (-.6, -2.0, 2.45), (52, 0, -10)), ('salon_haut', 60, 2.6, (1, .84, .6), (0, 1.0, 2.55), (0, 0, 0)), ('salon_fen', 45, 1.2, (.62, .74, 1), (.05, Y - .15, 1.7), (-90, 0, 0)), ('salon_mur', 26, 1.6, (1, .8, .55), (.9, 2.0, 2.5), (-35, 0, 0))):
        L = bpy.data.lights.new(n, 'AREA'); L.energy = e; L.size = s; L.color = col; o = NT.lier(bpy.data.objects.new(n, L)); o.location = lo; o.rotation_euler = [math.radians(v) for v in ro]; o.visible_camera = False
    z = -.40; return {'places': {'g': (-1.25, 1.62, z), 'mg': (-.42, 1.52, z), 'md': (.42, 1.62, z), 'd': (1.25, 1.52, z)}, 'z_table': .76}   # en quinconce : deux cartes voisines ne sont jamais dans le même plan


def vitrine(sc, prix='400 €', pancarte=('FERME', '19 H 00'), heure='18:50'):
    """Devanture de bijouterie : bague sur son coussin, prix, pancarte, neige sur le rebord. Renvoie la position de la bague."""
    ox, oy = VITRINE; Q = lambda x, y, z: (ox + x, oy + y, z); bo = MP.matiere('planches', '#7a2438', .5); cim = uni('#ffd98a', .3, .4)
    boite('vit_sol', Q(-4, -4, -.1), Q(4, 0, 0), MP.matiere('dalles', '#b8bcd8', .5), 0); boite('vit_bas', Q(-1.5, -.12, 0), Q(1.5, .1, .8), bo, .02); boite('vit_haut', Q(-1.5, -.15, 2.1), Q(1.5, .1, 2.75), bo, .02); boite('vit_fond', Q(-1.5, .95, .7), Q(1.5, 1.0, 2.2), uni('#2f2a68', .8), 0); boite('vit_plan', Q(-1.5, 0, .74), Q(1.5, 1, .84), uni('#e8405a', .9), .01)
    [boite('vit_mont', Q(x - .06, -.13, .75), Q(x + .06, .08, 2.15), bo, .015) for x in (-1.45, 1.45)]; [boite('vit_mur', Q(x0, -.1, 0), Q(x0 + 2.6, .15, 3.4), MP.matiere('pierre', echelle=.7), 0) for x0 in (-4.1, 1.5)]; boite('vit_mur_h', Q(-1.6, -.08, 2.7), Q(1.6, .15, 3.4), MP.matiere('pierre', echelle=.7), 0)
    im = Image.new('RGB', (1500, 260), '#7a2438'); d = ImageDraw.Draw(im); d.text((750, 125), 'BIJOUTERIE', font=_font(190), fill='#ffd98a', anchor='mm'); os.makedirs(TMP, exist_ok=True); im.save(TMP + '/enseigne.png'); image('vit_ens', TMP + '/enseigne.png', 2.5, .433, Q(0, -.17, 2.42), (math.pi / 2, 0, 0), emit=.5)
    # coussin + bague
    bx, by, bz = 0, .34, .84; boite('coussin', Q(bx - .17, by - .13, bz), Q(bx + .17, by + .15, bz + .13), uni('#fff4e8', .9), .055, seg=5); boite('coussin_f', Q(bx - .012, by - .135, bz + .1), Q(bx + .012, by + .155, bz + .132), uni('#ffd0dc', .9), .003)
    t = np.linspace(0, 2 * np.pi, 41); c = Q(bx, by, bz + .215); tuyau('bague_or', [(c[0] + .085 * math.cos(a), c[1], c[2] + .085 * math.sin(a)) for a in t], .0125, uni('#ffc02a', .12, 1), 14)
    di = uni('#c8f4ff', .02, 0, .9); cylindre('diam_b', (c[0], c[1], c[2] + .088), .004, .042, .04, di, 8); cylindre('diam_h', (c[0], c[1], c[2] + .128), .042, .026, .018, di, 8)
    im = Image.new('RGB', (520, 300), '#fffaf0'); d = ImageDraw.Draw(im); d.rectangle([8, 8, 511, 291], outline='#2b2470', width=12); d.text((260, 150), prix, font=_font(170), fill='#e8203a', anchor='mm'); im.save(TMP + '/prix.png'); image('vit_prix', TMP + '/prix.png', .30, .173, Q(.30, .16, .945), (math.radians(80), 0, math.radians(-8)), emit=.4)
    im = Image.new('RGB', (560, 460), '#fffaf0'); d = ImageDraw.Draw(im); d.rectangle([8, 8, 551, 451], outline='#2b2470', width=14); d.text((280, 130), pancarte[0], font=_font(130), fill='#2b2470', anchor='mm'); d.text((280, 310), pancarte[1], font=_font(150), fill='#e8203a', anchor='mm'); im.save(TMP + '/pancarte.png'); image('vit_panc', TMP + '/pancarte.png', .44, .361, Q(.02, .10, 1.62), (math.pi / 2, 0, 0), emit=.45); tuyau('vit_fil', [Q(-.12, .11, 1.79), Q(.02, .11, 1.98), Q(.16, .11, 1.79)], .005, uni('#2b2470', .5))
    for i, (x, y, col) in enumerate(((-.62, .5, '#3f8cff'), (.72, .55, '#2f9a4a'), (-.95, .35, '#ffd23a'), (1.02, .34, '#ff6fa0'))):   # autres écrins, flous
        boite(f'ecrin{i}', Q(x - .1, y - .07, .84), Q(x + .1, y + .07, .93), uni(col, .7), .02); boule(f'perle{i}', Q(x, y, .96), .032, uni('#ffffff', .15), seg=14)
    _guirlande('guir_v', [Q(-1.4, -.17, 2.1), Q(-.7, -.2, 1.98), Q(0, -.17, 2.1), Q(.7, -.2, 1.98), Q(1.4, -.17, 2.1)], .06, 1500, 12, 18); [boule('vit_neige', Q(x, -.1, .82), .12, uni('#ffffff', .9), (1.4, .8, .45), 16) for x in np.arange(-1.4, 1.45, .2)]
    for n, e, s, col, lo, ro in (('vit_int', 26, .8, (1, .86, .62), Q(0, .45, 2.05), (0, 0, 0)), ('vit_rue', 46, 2.5, (.75, .82, 1), Q(-1.2, -2.6, 2.6), (55, 0, -22))):
        L = bpy.data.lights.new(n, 'AREA'); L.energy = e; L.size = s; L.color = col; o = NT.lier(bpy.data.objects.new(n, L)); o.location = lo; o.rotation_euler = [math.radians(v) for v in ro]
    return Q(bx, by, bz + .24)


def lumiere(sc, force=.55):
    w = bpy.data.worlds.new('soir_noel'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.62, .62, .95, 1); b.inputs[1].default_value = force
    vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = 0


if __name__ == '__main__':   # contrôle : python decor_salon_noel.py sortie_dir [pct]
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; salon(sc); vitrine(sc); lumiere(sc); r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    from mathutils import Vector
    for n, p, v, l in (('large', (0, -3.3, 1.75), (0, 1.6, 1.25), 26), ('gauche', (.6, -.5, 1.35), (-1.6, 2.2, 1.3), 28), ('droite', (-.3, -.5, 1.35), (1.7, 2.0, 1.3), 28), ('table', (.2, -.5, 1.9), (0, .9, .8), 28), ('vitrine', (VITRINE[0] - .05, -1.1, 1.25), (VITRINE[0], .34, 1.15), 32)):
        if len(sys.argv) > 3 and n not in sys.argv[3]: continue
        k = bpy.data.cameras.new(n); k.lens = l; k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 24; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{sys.argv[1]}/{n}.jpg'; bpy.ops.render.render(write_still=True)
