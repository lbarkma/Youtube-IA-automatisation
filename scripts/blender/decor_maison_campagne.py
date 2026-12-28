"""Décor extérieur façon TOI (21/12) : maison de pierre, terrasse, potager, muret, sapins, montagnes. Pour Shorts et longues.

À nous, pas une copie de la maison de TOI : volets bleus, porte jaune, tuiles de terre cuite, moulin sur la colline.
Construit avec matieres_peintes (surfaces) et nature_toi (plantes, ciel, soleil).

    import decor_maison_campagne as DM
    P = DM.maison(sc)               # tout le décor ; P = points utiles (porte, fenêtre, trou du potager, muret…)
Repère : la caméra regarde vers +Y. Façade en y = 2, x ∈ [-7,5 ; 1] ; terrasse y ∈ [0,2 ; 2] ; allée de dalles y ∈ [-1,6 ; 0,2] ;
potager x ∈ [1,6 ; 7], y ∈ [-1 ; 3,6] ; pelouse partout ailleurs ; muret du premier plan en y = -4,6 (option).
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import matieres_peintes as MP
import nature_toi as NT

_U, _N = {}, [0]


def uni(col, rough=0.6, metal=0.0, emit=0.0):
    k = (col, rough, metal, emit)
    if k not in _U:
        m = bpy.data.materials.new('uni_' + col); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; c = tuple(NT.lin(col)) + (1,)
        b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        if emit:
            b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
        _U[k] = m
    return _U[k]


def _obj(nom, bm, m, lisse=False):
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); me.materials.append(m)
    if lisse:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return NT.lier(bpy.data.objects.new(nom, me))


def boite(nom, a, b, m, bis=0.015, rot=None, seg=2):
    """Boîte de coin a à coin b, arêtes adoucies (jamais une arête vive : la lumière doit s'y accrocher). rot = (axe, degrés)."""
    _N[0] += 1; e = 0.0004 * (1 + _N[0] % 7)   # deux faces confondues = plaques NOIRES dans Cycles : chaque boîte a sa taille au dixième de mm près
    a, b = Vector(a) - Vector((e, e, e)), Vector(b) + Vector((e, e, e)); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((a + b) / 2) @ Matrix.Diagonal((*(b - a), 1)))
    if bis:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bis, 0.45 * min(abs(v) for v in b - a)), segments=seg, affect='EDGES', profile=0.6)
    if rot:
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(a + b) / 2, matrix=Matrix.Rotation(math.radians(rot[1]), 3, rot[0]))
    return _obj(nom, bm, m)


def cylindre(nom, base, r1, r2, h, m, n=24, bis=0.0, axe=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r1, radius2=r2, depth=h, matrix=Matrix.Translation((0, 0, h / 2)))
    if bis:
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-5], offset=bis, segments=2, affect='EDGES')
    M = Matrix.Translation(base) @ (Vector(axe).to_track_quat('Z', 'Y').to_matrix().to_4x4() if axe else Matrix())
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts); o = _obj(nom, bm, m, n > 8)
    if n > 8:
        o.data.set_sharp_from_angle(angle=math.radians(40))
    return o


def tuyau(nom, pts, r, m, n=8):
    V, F, Nn = NT._tube(pts, [r] * len(pts), n); me = NT.maille(nom, V, F, np.ones((len(V), 3)), Nn, m); return NT.lier(bpy.data.objects.new(nom, me))


def blocs(nom, x0, x1, y0, y1, z0, z1, m, larg=(0.4, 0.7), graine=1, bis=0.03, axe='x'):
    """Rangée de vraies pierres taillées (couronnement de muret, bord de terrasse) : largeurs et hauteurs un peu inégales."""
    r = np.random.default_rng(graine); a, fin = (x0, x1) if axe == 'x' else (y0, y1)
    while a < fin - 0.05:
        L = min(r.uniform(*larg), fin - a); L = fin - a if fin - a - L < larg[0] * 0.5 else L; j = r.uniform(-0.012, 0.012, 3)
        p = ((a + .006, y0 + j[0], z0), (a + L - .006, y1 + j[1], z1 + j[2])) if axe == 'x' else ((x0 + j[0], a + .006, z0), (x1 + j[1], a + L - .006, z1 + j[2]))
        boite(nom, *p, m, bis, ('Z', r.uniform(-.6, .6))); a += L


def toit(nom, x0, x1, y0, z0, y1, z1, graine=1, pal=('#c4684a', '#d07c56', '#b5583e', '#dd9468', '#a8503a', '#c98a68')):
    """Pan de toit en tuiles une par une (bout arrondi, teintes inégales, léger désordre), du bas (y0, z0) au faîte (y1, z1)."""
    r = np.random.default_rng(graine); L = math.hypot(y1 - y0, z1 - z0); s = np.array([0, y1 - y0, z1 - z0]) / L; n = np.array([0, -s[2], s[1]]); n = n if n[2] > 0 else -n
    rang = 0.235; w = 0.25; V, F, C, Nn = [], [], [], []; k = 5; P = [NT.lin(c) for c in pal]
    for j in range(int(L / rang) + 1):
        for i in range(-1, int((x1 - x0) / w) + 1):
            xc = x0 + (i + 0.5 + 0.5 * (j % 2)) * w
            if xc < x0 or xc > x1:
                continue
            c = P[r.integers(0, len(P))] * r.uniform(.85, 1.15); b = np.array([xc + r.uniform(-.006, .006), y0, z0]) + s * (j * rang - 0.03 + r.uniform(-.012, .012)); lg = min(rang * 1.7, L - j * rang + 0.03); lft = 0.035 + r.uniform(0, .012); q = len(V)
            for t, up in ((0.0, lft), (0.25, lft * 0.9), (1.0, 0.0)):     # profil bombé en travers, bout du bas relevé
                for e in np.linspace(-1, 1, k):
                    V.append(b + [e * w * 0.485, 0, 0] + s * (t * lg + (0.05 * e * e if t == 0 else 0)) + n * (up + 0.032 * (1 - e * e))); C.append(c * (1.12 if t == 0 else 1.0 if t < 1 else 0.7)); Nn.append(n * 1.0 + np.array([e * 0.55, 0, 0]))
            for t in range(2):
                for e in range(k - 1):
                    F.append([q + t * k + e, q + t * k + e + 1, q + (t + 1) * k + e + 1, q + (t + 1) * k + e])
            q2 = len(V)                                                    # tranche visible du bas (épaisseur de la tuile)
            for e in range(k):
                V += [V[q + e], V[q + e] - n * 0.045]; C += [c * 0.9, c * 0.55]; Nn += [-s, -s]
            F += [[q2 + 2 * e, q2 + 2 * e + 1, q2 + 2 * e + 3, q2 + 2 * e + 2] for e in range(k - 1)]
    m = NT.maille(nom, np.array(V), np.array(F), np.array(C), NT._unit(np.array(Nn)), NT.matiere_sommets(0.75, 0.0, 'tuiles')); return NT.lier(bpy.data.objects.new(nom, m))


def pot(nom, pos, r=0.16, h=0.24, fleurs=('#e8402e', '#ff7a50', '#c82a2a'), graine=1, col='#c8623a'):
    x, y, z = pos; cylindre(nom, pos, r * 0.72, r, h, uni(col, 0.8), bis=0.01); cylindre(nom + 'b', (x, y, z + h - 0.05), r * 1.12, r * 1.12, 0.06, uni(col, 0.8), bis=0.012)
    NT.poser(NT.touffe(nom + 'f', [(0, 0, 0, r * 1.25), (r * .7, 0, -.04, r * .8), (-r * .7, 0, -.03, r * .8)], 420, 0.05, NT.SAISONS['ete'][0], fleurs, 0.45, graine), nom + 'p', (x, y, z + h + r * 0.75))


def fenetre(x0, x1, z0, z1, y, volets='#2f62c4', jardiniere=True, allumee=True, graine=1):
    bl = uni('#fbf3e2', 0.5); v = MP.matiere('planches', volets, 0.55); pi = MP.matiere('crepi', '#f3dcae', 0.6); fe = uni('#2a2f45', 0.5, 0.4)
    boite('vitre', (x0, y + .13, z0), (x1, y + .15, z1), uni('#ffd58a' if allumee else '#8fc4e8', 0.15, 0, 0.55 if allumee else 0.1), 0)
    for a, b in (((x0, z0), (x0 + .06, z1)), ((x1 - .06, z0), (x1, z1)), ((x0, z1 - .06), (x1, z1)), ((x0, z0), (x1, z0 + .06)), (((x0 + x1) / 2 - .035, z0), ((x0 + x1) / 2 + .035, z1)), ((x0, z0 + .62 * (z1 - z0)), (x1, z0 + .62 * (z1 - z0) + .035))):
        boite('cadre', (a[0], y + .05, a[1]), (b[0], y + .13, b[1]), bl, 0.008)
    for s in (0, 1):   # rideaux retenus sur les côtés
        r = 14; xs = (x0 + .06, x0 + .36) if s == 0 else (x1 - .06, x1 - .36); V, F, Nn = [], [], []
        for j in range(8):
            t = j / 7; lar = 1 - 0.55 * math.sin(t * math.pi * .75) if t < .7 else 0.52 + (t - .7) * .5
            for i in range(r):
                u = i / (r - 1); V.append((xs[0] + (xs[1] - xs[0]) * u * lar, y + .115 - .012 * math.sin(u * 22), z1 - .06 - t * (z1 - z0 - .1))); Nn.append((-.6 * math.cos(u * 22), -1, 0))
        F = [[j * r + i, j * r + i + 1, (j + 1) * r + i + 1, (j + 1) * r + i] for j in range(7) for i in range(r - 1)]
        NT.lier(bpy.data.objects.new('rideau', NT.maille('rideau', V, F, np.ones((len(V), 3)), NT._unit(np.array(Nn)), uni('#fff2dc', 0.9, 0, .15))))
    blocs('linteau', x0 - .16, x1 + .16, y - .05, y + .1, z1, z1 + .22, pi, (.34, .5), graine, .022); boite('appui', (x0 - .14, y - .12, z0 - .11), (x1 + .14, y + .1, z0), pi, .025)
    for s in (0, 1):   # jambages en pierres alternées, volets ouverts en Z
        z, k = z0, 0
        while z < z1 - .02:
            h = min(.27, z1 - z); w = .22 if (k + s) % 2 else .13; boite('jambage', ((x0 - w) if s == 0 else x1, y - .035, z + .004), (x0 if s == 0 else x1 + w, y + .1, z + h - .004), pi, .02); z += h; k += 1
        w = (x1 - x0) * .5 + .02; a = x0 - .15 - w if s == 0 else x1 + .15; boite('volet', (a, y - .085, z0), (a + w, y - .04, z1), v, .012); q = MP.matiere('planches', volets, .55, (0, 90, 0), clarte=1.12)
        for zz in (z0 + .14, z1 - .24):
            boite('barre', (a + .03, y - .115, zz), (a + w - .03, y - .08, zz + .10), q, .012); boite('gond', (a - .0 if s else a + w - .16, y - .125, zz + .035), (a + .16 if s else a + w, y - .11, zz + .065), fe, .004)
        L = math.hypot(z1 - z0 - .48, w - .1); an = math.degrees(math.atan2(z1 - z0 - .48, w - .1)); c = ((a + a + w) / 2, y - .096, (z0 + z1) / 2 - .05); boite('echarpe', (c[0] - L / 2 + .03, c[1] - .014, c[2] - .045), (c[0] + L / 2 - .03, c[1] + .014, c[2] + .045), q, .01, ('Y', -an if s == 0 else an))
    if jardiniere:
        boite('jardiniere', (x0 + .02, y - .34, z0 - .10), (x1 - .02, y - .12, z0 + .10), MP.matiere('planches', '#e0853a', .5, (0, 90, 0)), .015); L = x1 - x0; r = np.random.default_rng(graine)
        b = [(x, 0, r.uniform(-.02, .05), r.uniform(.12, .17)) for x in np.arange(-L / 2 + .1, L / 2 - .05, .16)]
        NT.poser(NT.touffe('geranium', b, 900, .045, NT.SAISONS['ete'][0], ['#f0412c', '#ff6a3c', '#d42a30'], .5, graine), 'geranium', ((x0 + x1) / 2, y - .24, z0 + .16))


def chou(nom, pos, r=.2, pal=('#3f8a4a', '#79c05a', '#c4e88a'), graine=1):
    q = np.random.default_rng(graine); n = 46; k = np.linspace(0, 1, n); a = np.arange(n) * 2.4; el = .25 + 1.2 * k; d = np.stack([np.cos(a) * np.cos(el), np.sin(a) * np.cos(el), np.sin(el)], 1); P = d * r * (1 - .35 * k)[:, None] * [1, 1, .8] + [0, 0, .03]
    C = NT.lin(pal[0]) * (1 - k[:, None]) + NT.lin(pal[2]) * k[:, None]; NT.poser(NT.maille(nom, *NT.feuilles(P, NT._unit(d * [1, 1, .4] + [0, 0, .3]), r * .8, C, q, allonge=1.05, pli=.2)), nom, pos)


def citrouille(nom, pos, r=.22, graine=1):
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 61)[:-1], np.linspace(0, np.pi, 14)); c = 1 - .13 * np.abs(np.cos(u * 5)) ** 3 * np.sin(v); V = np.stack([np.cos(u) * np.sin(v) * c, np.sin(u) * np.sin(v) * c, np.cos(v) * .74 * (1 - .15 * np.exp(-(v / .4) ** 2)) + .7], -1).reshape(-1, 3) * r
    F = [[j * 60 + i, (j + 1) * 60 + i, (j + 1) * 60 + (i + 1) % 60, j * 60 + (i + 1) % 60] for j in range(13) for i in range(60)]; C = NT.lin('#c8500e') + (NT.lin('#ff9628') - NT.lin('#c8500e')) * ((c.ravel() - .87) / .13)[:, None]; N = V / r - [0, 0, .7]
    o = NT.lier(bpy.data.objects.new(nom, NT.maille(nom, V, F, C, NT._unit(N), NT.matiere_sommets(.45, .08, 'courge')))); o.location = pos; tuyau(nom + 'q', [(pos[0], pos[1], pos[2] + r * 1.3), (pos[0] + .01, pos[1], pos[2] + r * 1.55), (pos[0] + .05, pos[1], pos[2] + r * 1.75)], r * .13, uni('#5a7a2a', .8))


def pelouse(x, y):
    """Vrai là où il y a de l'herbe (ni maison, ni terrasse, ni allée, ni potager, ni gravier)."""
    b = .12 * np.sin(x * 2.1) + .08 * np.sin(x * 5.3 + 1)
    m = (x > -7.9) & (x < 1.45) & (y > .1); al = (y > -1.75 + b) & (y < .3 + b * .4) & (x < 1.75 + .15 * np.sin(y * 4)); p = (x > 1.75 + .1 * np.sin(y * 5)) & (x < 7.2 + .1 * np.sin(y * 4)) & (y > -1.05 + b * .6) & (y < 3.7 + b)
    return ~(m | al | p)


def maison(sc, muret=True, densite=1.0, fond=True):
    pie, dal, dam, ter, gaz = MP.matiere('pierre'), MP.matiere('dalles', sature=1.15), MP.matiere('damier'), MP.matiere('terre'), MP.matiere('herbe')
    cla = MP.matiere('crepi', '#efd3a0', .6); poutre = MP.matiere('planches', '#7a4526', .8, (0, 90, 0)); boisv = MP.matiere('planches', '#8a5230', .8)
    Y = 2.0; x0, x1 = -7.5, 1.0; H = 2.75; prof = 5.0
    # --- sol
    boite('sol_herbe', (-40, -14, -.5), (40, 16.5, 0), gaz, 0); boite('allee', (-20, -1.7, -.2), (1.7, .3, .012), dal, 0)
    bm = bmesh.new(); r = np.random.default_rng(4); xs, ys = np.linspace(1.7, 7.2, 90), np.linspace(-1.05, 3.7, 80); g = [[bm.verts.new((x, y, .02 + .085 * max(0, math.sin((y + .72) * 2 * math.pi / .95)) * min(1, (x - 1.7) * 4, (7.2 - x) * 4) + r.uniform(0, .02))) for x in xs] for y in ys]
    for j in range(79):
        for i in range(89):
            bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    _obj('potager', bm, ter, True)
    boite('terrasse', (x0 - .25, .32, -.1), (x1 + .3, Y + .1, .15), dam, 0); blocs('bord_t', x0 - .3, x1 + .35, .2, .34, -.05, .165, cla, (.7, 1.05), 2, .025); blocs('bord_c', x1 + .24, x1 + .37, .34, Y, -.05, .165, cla, (.6, .8), 3, .025, 'y')
    # --- murs : façade percée (porte, 2 fenêtres), pignons, soubassement
    F1, PO, F2 = (-6.15, -4.95, 1.05, 2.15), (-3.55, -2.6, .15, 2.2), (-1.35, -.15, 1.05, 2.15); e = .3
    def mur(a, b, c, d):
        boite('mur', (a, Y, c), (b, Y + e, d), pie, 0)
    mur(x0, F1[0], 0, H); mur(F1[1], PO[0], 0, H); mur(PO[1], F2[0], 0, H); mur(F2[1], x1, 0, H)
    for f in (F1, PO, F2):
        mur(f[0], f[1], f[3], H)
        if f is not PO:
            mur(f[0], f[1], 0, f[2])
    fz = H + 1.75; ym = Y + prof / 2
    for x in (x0, x1 - e):   # pignons
        bm = bmesh.new(); pts = [(Y + .01, 0), (Y + prof, 0), (Y + prof, H), (ym, fz), (Y + .01, H)]; a = [bm.verts.new((x, y, z)) for y, z in pts]; b = [bm.verts.new((x + e, y, z)) for y, z in pts]; bm.faces.new(a); bm.faces.new(b[::-1])
        for i in range(5):
            bm.faces.new((a[i], b[i], b[(i + 1) % 5], a[(i + 1) % 5]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); _obj('pignon', bm, pie)
    mo = MP.matiere('moellons', echelle=.62); [boite('soubassement', (a, Y - .05, .1), (b, Y + .02, .62), mo, .02) for a, b in ((x0 - .05, PO[0] - .2), (PO[1] + .2, x1 + .05))]; boite('soub_p', (x1 - .02, Y, 0), (x1 + .05, Y + prof, .62), mo, .02)
    for x in (x0, x1):       # chaînes d'angle
        z, k = .62, 0
        while z < H - .1:
            w = .46 if k % 2 else .28; boite('angle', (x - .05 if x == x0 else x - w, Y - .045, z + .005), (x + w if x == x0 else x + .05, Y + (.28 if k % 2 else .46), min(z + .3, H) - .005), cla, .025); z += .3; k += 1
    fenetre(*F1[:2], *F1[2:], Y, graine=1); fenetre(*F2[:2], *F2[2:], Y, graine=2)
    # porte
    jn = MP.matiere('planches', '#f2b01e', .6); boite('porte', (PO[0], Y + .09, PO[2]), (PO[1], Y + .15, PO[3]), jn, .01); [boite('pbarre', (PO[0] + .05, Y + .065, z), (PO[1] - .05, Y + .1, z + .11), MP.matiere('planches', '#d8961a', .6, (0, 90, 0)), .012) for z in (.42, 1.08)]
    xc = (PO[0] + PO[1]) / 2; boite('p_vitre', (xc - .24, Y + .06, 1.42), (xc + .24, Y + .1, 1.98), uni('#ffdf9a', .15, 0, .7), .01); [boite('p_croix', a, b, uni('#fbf3e2', .5), .006) for a, b in (((xc - .28, Y + .045, 1.38), (xc + .28, Y + .09, 1.43)), ((xc - .28, Y + .045, 1.97), (xc + .28, Y + .09, 2.02)), ((xc - .28, Y + .045, 1.4), (xc - .23, Y + .09, 2.0)), ((xc + .23, Y + .045, 1.4), (xc + .28, Y + .09, 2.0)), ((xc - .02, Y + .045, 1.4), (xc + .02, Y + .09, 2.0)), ((xc - .28, Y + .045, 1.68), (xc + .28, Y + .09, 1.72)))]
    cylindre('poignee', (PO[1] - .12, Y + .09, 1.18), .035, .045, .07, uni('#b8862a', .25, .9), axe=(0, -1, 0)); blocs('p_lint', PO[0] - .22, PO[1] + .22, Y - .05, Y + .1, PO[3], PO[3] + .24, cla, (.4, .5), 5, .025); boite('seuil', (PO[0] - .15, Y - .28, .1), (PO[1] + .15, Y + .1, .19), cla, .025)
    for s in (0, 1):
        z, k = PO[2], 0
        while z < PO[3] - .05:
            w = .24 if (k + s) % 2 else .14; boite('p_jamb', (PO[0] - w if s == 0 else PO[1], Y - .035, z + .004), (PO[0] if s == 0 else PO[1] + w, Y + .1, min(z + .29, PO[3]) - .004), cla, .02); z += .29; k += 1
    fe = uni('#23283c', .45, .5); boite('l_bras', (PO[1] + .42, Y - .16, 1.98), (PO[1] + .45, Y, 2.0), fe, .004); cylindre('l_toit', (PO[1] + .435, Y - .17, 1.9), .085, .015, .08, fe, 6); cylindre('l_verre', (PO[1] + .435, Y - .17, 1.72), .05, .065, .18, uni('#ffe6a0', .2, 0, 1.6), 6); cylindre('l_pied', (PO[1] + .435, Y - .17, 1.69), .06, .06, .03, fe, 6)
    # --- toit : tuiles une à une, chevrons, gouttière, faîtière, cheminée
    dy, dz = .5, .5 * (fz - H) / (prof / 2); ya, za = Y - dy, H - dz + .06; boite('volige', (x0 - .3, ya, za - .05), (x1 + .3, ya + .02, za + .02), poutre, .006)
    for sgn in (0, 1):
        A = ((ya, za), (ym, fz + .06)) if sgn == 0 else ((2 * ym - ya, za), (ym, fz + .06)); L = math.hypot(A[1][0] - A[0][0], A[1][1] - A[0][1]); an = math.degrees(math.atan2(A[1][1] - A[0][1], abs(A[1][0] - A[0][0]))); c = ((A[0][0] + A[1][0]) / 2, (A[0][1] + A[1][1]) / 2)
        boite('sous_toit', (x0 - .35, c[0] - L / 2, c[1] - .045), (x1 + .35, c[0] + L / 2, c[1] - .005), MP.matiere('planches', '#8e5a36', .8), 0, ('X', an if sgn == 0 else -an)); toit('tuiles', x0 - .4, x1 + .4, A[0][0], A[0][1], A[1][0], A[1][1], 3 + sgn)
    for x in np.arange(x0 - .2, x1 + .3, .62):
        boite('chevron', (x, ya + .04, za - .11), (x + .09, Y + .1, za - .02), poutre, .01, ('X', math.degrees(math.atan2(dz, dy))))
    tuyau('gouttiere', [(x0 - .42, ya - .06, za - .02), (x1 + .42, ya - .06, za - .02)], .06, uni('#b5673a', .4, .3), 10); tuyau('descente', [(x1 + .2, ya - .06, za - .02), (x1 + .16, Y - .1, za - .35), (x1 + .12, Y - .1, .15)], .04, uni('#b5673a', .4, .3), 10)
    r = np.random.default_rng(8)
    for x in np.arange(x0 - .38, x1 + .3, .36):
        cylindre('faite', (x, ym, fz + .07), .13, .115, .4, uni(['#c4572f', '#d06a3a', '#b54a2a'][r.integers(0, 3)], .8), 14, .012, (1, 0, r.uniform(-.02, .02)))
    boite('cheminee', (-5.4, ym - 1.0, H + .8), (-4.7, ym - .35, fz + .75), MP.matiere('pierre', echelle=.6), .02); blocs('chem_h', -5.5, -4.6, ym - 1.1, ym - .25, fz + .72, fz + .86, cla, (.4, .5), 6, .025); [cylindre('mitron', (x, ym - .68, fz + .85), .1, .08, .28, uni('#c8623a', .8), 14, .01) for x in (-5.22, -4.9)]
    # --- vie de la façade
    NT.grimpant('rosier_g', [(-4.05, Y - .03, .1, .22), (-4.12, Y - .03, 1.2, .30), (-4.0, Y - .03, 1.9, .32), (-3.75, Y - .03, 2.3, .2)], .2, 3600, .06, graine=2); NT.grimpant('rosier_d', [(.62, Y - .05, .1, .24), (.55, Y - .05, 1.1, .32), (.6, Y - .05, 1.9, .3), (.5, Y - .05, 2.3, .2)], .2, 2600, .06, graine=5)
    pot('pot1', (-2.3, 1.65, .15), .17, .27, graine=3); pot('pot2', (-1.95, 1.5, .15), .12, .2, ('#ffd23a', '#ffe680', '#f5a820'), 4, '#3f7ec8'); pot('pot3', (-7.1, 1.6, .15), .18, .3, ('#f58ab0', '#ffc0d4', '#e85a90'), 6)
    ve = uni('#2f62c4', .4, .2)
    def table(x, y, z):
        cylindre('table', (x, y, z + .68), .40, .40, .035, ve, 32, .012); tuyau('t_pied', [(x, y, z + .05), (x, y, z + .68)], .03, ve); [tuyau('t_p', [(x, y, z + .18), (x + .16 * math.cos(a), y + .16 * math.sin(a), z + .08), (x + .3 * math.cos(a), y + .3 * math.sin(a), z)], .018, ve) for a in (.5, 2.6, 4.7)]
    def chaise(x, y, z, rot):
        c, s = math.cos(rot), math.sin(rot); R = lambda u, v, w: (x + c * u - s * v, y + s * u + c * v, z + w); cylindre('assise', R(0, 0, .43), .2, .2, .03, ve, 24, .01); [tuyau('ch_p', [R(u * .13, v * .13, .43), R(u * .19, v * .19, 0)], .013, ve) for u in (-1, 1) for v in (-1, 1)]
        tuyau('ch_d', [R(-.17, .15, .43), R(-.19, .21, .75), R(-.12, .23, .92), R(0, .24, .96), R(.12, .23, .92), R(.19, .21, .75), R(.17, .15, .43)], .014, ve); [tuyau('ch_b', [R(u, .16, .43), R(u, .235, .94)], .009, ve) for u in (-.08, 0, .08)]
    table(-5.4, 1.05, .15); chaise(-6.1, 1.1, .15, math.radians(75)); chaise(-4.75, 1.2, .15, math.radians(-70))
    # --- potager : rangs, étiquettes, tuteurs, brouette de citrouilles
    k = 0
    for j, y in enumerate((-.48, .47, 1.42, 2.37, 3.3)):
        for x in np.arange(2.15, 7.0, .52 if j != 3 else .8):
            k += 1; jx, jy = r.uniform(-.05, .05, 2)
            if (j < 2 and x < 4.1) or (j < 2 and abs(x - 5.7) < .8):
                continue                                                  # place du héros : les deux endroits où l'on plante
            if j in (0, 2):
                chou('chou', (x + jx, y + jy, .10), r.uniform(.17, .23), graine=k, pal=(('#3f8a4a', '#79c05a', '#c4e88a'), ('#5a3a6a', '#8a5a9a', '#c89ad0'))[j == 2 and k % 2])
            elif j == 3:
                citrouille('courge', (x + jx, y + jy, .07), r.uniform(.17, .29), k)
            else:
                b = [(0, 0, h, .13 + .05 * (1 - abs(h - .5))) for h in (.2, .42, .64, .86)] if j == 4 else [(0, 0, .14, .15)]; NT.poser(NT.touffe('plant', b, 420 if j == 4 else 200, .055, NT.SAISONS['fonce'][0], ['#e8301e', '#ff5a34', '#c81e1e'], .13 if j == 4 else 0, k), 'plant', (x + jx, y + jy, .06)); j == 4 and tuyau('tuteur', [(x, y, 0), (x + .02, y, 1.2)], .014, boisv)
    for y, c in ((-.48, '#79c05a'), (1.42, '#c89ad0'), (2.37, '#ff9628')):
        boite('etiq', (1.86, y - .012, .24), (2.06, y + .012, .38), uni('#fff6df', .7), .01, ('Y', 4)); boite('etiq_p', (1.945, y - .01, 0), (1.975, y + .012, .27), boisv, .004); cylindre('etiq_d', (1.96, y - .013, .31), .035, .035, .006, uni(c, .7), 14, axe=(0, -1, 0))
    # --- clôture, arbres, buissons, fond
    for x in np.arange(1.7, 12.5, .3):
        h = .95 + .05 * math.sin(x * 7); boite('piquet', (x, 4.4, 0), (x + .17, 4.44, h), MP.matiere('planches', '#fff3dc', .8), .012); cylindre('pointe', (x + .085, 4.42, h - .02), .085, .0, .12, uni('#f6e6c8', .8), 4)
    [boite('lisse', (1.6, 4.44, z), (12.6, 4.49, z + .09), MP.matiere('planches', '#ead7b4', .8, (0, 90, 0)), .01) for z in (.25, .66)]
    for i, (x, y, q) in enumerate([(1.75, 2.6, .42), (1.7, 3.6, .5), (7.9, 3.7, .6), (8.8, 3.2, .75), (9.8, 3.9, .7), (-8.4, 1.7, .62), (-9.4, 2.4, .8), (-10.6, 1.9, .7), (-8.5, .7, .4), (8.0, -.2, .45), (11.3, 3.0, .8)]):
        NT.buisson(f'bu{i}', (x, y, 0), q, 'ete', i, ['#f58ab0', '#ffd0dc', '#e8608c'] if i in (1, 6, 8) else (['#b9a0f0', '#d8c8ff', '#9478e0'] if i in (2, 9) else None), .3)
    for i, (x, y, h, s) in enumerate([(4.2, 7.6, 4.6, 'printemps'), (9.6, 7.2, 5.2, 'ete'), (7.0, 11.5, 5.4, 'printemps'), (-10.4, 5.5, 5.8, 'ete'), (13.5, 9.5, 5.6, 'printemps'), (-14, 8.5, 6.2, 'printemps'), (1.6, 13.2, 5.0, 'ete')]):
        NT.arbre(f'ar{i}', (x, y, 0), h, s, i)
    P = {'porte': (xc, Y - .3, .15), 'trou': (3.4, -.02, .06), 'trou2': (5.7, .1, .06), 'fenetre': (-.75, Y, 1.6), 'muret_y': -4.6, 'hauteur_toit': fz}
    if fond:
        _, hc = NT.collines((14, 62), 90, 8.5); z_ = lambda x, y: float(hc(np.array([float(x)]), np.array([float(y)]))[0]); r = np.random.default_rng(12); n = 0
        for _ in range(900):
            x, y = r.uniform(-48, 52), r.uniform(15, 50)
            bois = math.sin(x * .17 + 1) + .7 * math.sin(y * .19 + x * .05)
            if bois > -.1 and n < 150:
                n += 1; NT.sapin(f'sap{n}', (x, y, z_(x, y)), r.uniform(4.2, 7.5), n)
        for i in range(12):
            x, y = r.uniform(-30, 34), r.uniform(20, 46); NT.arbre(f'loin{i}', (x, y, z_(x, y)), r.uniform(4, 6), ('ete', 'colza')[i % 2], i)
        NT.montagnes(98, 135, 40); moulin(18.5, 33, z_(18.5, 33) - .3)
    if muret:
        y = P['muret_y']; boite('muret', (-14, y, -.1), (14, y + .34, .42), MP.matiere('moellons', echelle=.7), .02); blocs('muret_h', -14, 14, y - .06, y + .40, .42, .55, cla, (.55, .95), 9, .035)
    # --- herbe et fleurs
    d = densite; NT.gazon('gazon_a', pelouse, (-9, -4.2, 9, 1.0), int(64000 * d), graine=1); NT.gazon('gazon_b', lambda x, y: pelouse(x, y) & (y > .5), (1.4, .5, 13, 9), int(30000 * d), h=(.07, .16), graine=2); NT.gazon('gazon_c', lambda x, y: (y < -4.7) & (y > -9), (-8, -8.5, 8, -4.7), int(26000 * d), h=(.08, .18), graine=3)
    r = np.random.default_rng(21); q = np.stack([r.uniform(-9, 10, 900), r.uniform(-4.1, 8, 900), np.zeros(900)], 1); q = q[pelouse(q[:, 0], q[:, 1])]; am = np.sin(q[:, 0] * 1.7) + np.sin(q[:, 1] * 2.3 + 1) > .1; NT.fleurs('fleurs', q[am][:260], graine=3)
    q = np.stack([r.uniform(-8, 8, 60), r.uniform(-5.4, -4.75, 60), np.zeros(60)], 1); NT.fleurs('fleurs_av', q, ('#ffffff', '#ffd23a', '#ff8a4a'), taille=.05, h=.42, graine=5); q = np.stack([r.uniform(1.4, 1.7, 14), r.uniform(-1.6, 1.8, 14), np.zeros(14)], 1); NT.fleurs('fleurs_bd', q, ('#b48cff', '#ffffff'), h=.2, graine=6)
    return P


def moulin(x, y, z, h=6.5):
    """Le moulin sur la colline : repère de l'histoire, visible au loin (ailes = objet « ailes », animables)."""
    cylindre('moulin', (x, y, z), 1.55, 1.05, h, MP.matiere('crepi', '#fff1d6'), 28); cylindre('moulin_t', (x, y, z + h), 1.3, .08, 1.5, uni('#c4572f', .8), 28); boite('moulin_p', (x - .35, y - 1.62, z), (x + .35, y - 1.4, z + 1.5), uni('#2f62c4', .6), .05); boite('moulin_f', (x - .25, y - 1.38, z + 3.2), (x + .25, y - 1.2, z + 3.8), uni('#ffd58a', .3, 0, .5), .03)
    ax = NT.lier(bpy.data.objects.new('ailes', None)); ax.location = (x, y - 1.75, z + h - .1); ax.rotation_euler.y = .35
    for k in range(4):
        a = boite('aile', (.12, -.03, -.06), (3.6, .03, .06), MP.matiere('planches', '#7a4526', .8, (0, 90, 0)), .01); b = boite('toile', (.7, -.015, .06), (3.5, .015, .72), uni('#fff6e4', .9), .01); lat = [boite('latte', (u, -.03, .0), (u + .05, .03, .74), uni('#8a5230', .8), .005) for u in np.arange(.7, 3.6, .55)]
        for o in [a, b] + lat:
            o.parent = ax; o.rotation_euler.y = k * math.pi / 2
    return ax
