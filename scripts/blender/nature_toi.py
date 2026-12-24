"""Végétation, ciel et montagnes façon TOI (21/12), pour tous les décors extérieurs (Shorts et longues).

Relevé TOI « grand-mère » : trois couches dans chaque extérieur. Devant : touffes d'herbe et fleurs. Milieu : buissons et
arbres en FEUILLES (des milliers de petites feuilles claires dessus, sombres dessous, jamais une boule lisse). Fond : sapins
en étages dentelés, collines, montagnes enneigées, ciel bleu franc à nuages ronds. Soleil dur, bas et chaud ; ombres nettes.

    import nature_toi as NT
    NT.ciel(sc, heure='jour'); NT.soleil(sc, azimut=-35, hauteur=42)
    NT.buisson('b1', (3, 4, 0), r=0.6)             NT.arbre('a1', (5, 9, 0), h=4.5, saison='printemps')
    NT.sapin('s1', (0, 18, 0), h=6)                NT.gazon('pre', zone=lambda x, y: y > 2, boite=(-9, -4, 9, 8), n=30000)
    NT.fleurs(...), NT.grimpant(...), NT.montagnes(...), NT.collines(...), NT.tournesol(...)
Tout est en maillages fusionnés (feuille = 1 polygone, sans transparence : rapide dans Cycles). Les plantes d'une même
espèce partagent leur maillage (copies liées) : 40 sapins coûtent le prix de 3.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

from matieres_peintes import bruit, rgb

_M, _G = {}, {}
lin = lambda h: np.array(rgb(h) if isinstance(h, str) else h, np.float32) ** 2.2
SAISONS = {   # (feuilles sombres, moyennes, claires, fleurs éventuelles)
    'ete': (['#1f6a24', '#358c2c', '#6cc040'], None), 'printemps': (['#4f8a30', '#79ad3c', '#a8d050'], ['#f7c3d3', '#fbe0e6', '#f3a6c0']),
    'automne': (['#a8500f', '#e08a18', '#fbc02c'], None), 'fonce': (['#164f28', '#22702f', '#3f9a3c'], None),
    'colza': (['#4f7a20', '#7aa42c', '#b4cf48'], None)}


def lier(o):
    bpy.context.scene.collection.objects.link(o); return o


def matiere_sommets(rough=0.9, translucide=0.0, nom='feuilles'):
    """Couleur portée par les sommets (attribut « coul ») : une seule matière pour toute la végétation."""
    k = (nom, rough, translucide)
    if k in _M:
        return _M[k]
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'coul'; nt.links.new(a.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = 0.15
    if translucide:   # la lumière traverse un peu les feuilles : ombres vertes et chaudes, jamais noires
        nt.links.new(a.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = translucide
    _M[k] = m
    return m


def maille(nom, V, F, C, Nn=None, mat=None):
    """Maillage depuis des tableaux : V (n,3), F (m,k) polygones à k côtés, C (n,3) couleur linéaire, Nn normales d'ombrage."""
    me = bpy.data.meshes.new(nom); V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); m, k = F.shape
    if Nn is not None:   # face retournée si son sens contredit la normale d'ombrage : sinon Cycles l'éclaire à l'envers (feuilles et fleurs presque noires)
        Nn = np.asarray(Nn, np.float32); a, b, c = V[F[:, 0]], V[F[:, k // 3]], V[F[:, 2 * k // 3]]; F = np.where((np.cross(b - a, c - a) * Nn[F].mean(1)).sum(1)[:, None] < 0, F[:, ::-1], F)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(m * k); me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(m); me.polygons.foreach_set('loop_start', np.arange(0, m * k, k, dtype=np.int32))
    me.update(calc_edges=True)
    ca = me.color_attributes.new('coul', 'FLOAT_COLOR', 'POINT'); c4 = np.ones((len(V), 4), np.float32); c4[:, :3] = np.clip(C, 0, 1); ca.data.foreach_set('color', c4.ravel())
    if Nn is not None:
        me.polygons.foreach_set('use_smooth', np.ones(m, bool)); me.normals_split_custom_set_from_vertices([tuple(v) for v in np.asarray(Nn, float)])
    me.materials.append(mat or matiere_sommets(translucide=0.12)); return me


def _unit(v):
    return v / np.maximum(1e-6, np.linalg.norm(v, axis=-1, keepdims=True))


def feuilles(P, Nrm, taille, coul, r, ombrage=None, allonge=1.5, pli=0.25):
    """Une feuille à 6 sommets par point : posée à plat sur la surface (normale Nrm) avec un peu de désordre."""
    n = len(P); Nj = _unit(Nrm + 0.55 * r.standard_normal((n, 3))); t = _unit(np.cross(Nj, r.standard_normal((n, 3)))); b = np.cross(Nj, t)
    s = (taille * r.uniform(0.7, 1.3, n))[:, None]; L, w = s * allonge, s * 0.5
    prof = [(0, 0, 0), (0.3, 1, pli), (0.7, 0.8, pli), (1, 0, -0.1), (0.7, -0.8, pli), (0.3, -1, pli)]
    V = np.stack([P + t * L * (u - 0.5) + b * w * v + Nj * s * z for u, v, z in prof], 1).reshape(-1, 3)
    F = np.arange(n * 6).reshape(n, 6); C = np.repeat(coul, 6, 0) * np.tile([[0.82], [1], [1.06], [1.12], [1], [0.94]], (n, 1))
    No = np.repeat(_unit((ombrage if ombrage is not None else Nrm) + 0.25 * r.standard_normal((n, 3))), 6, 0)
    return V, F, C, No


def _colorer(P, Nrm, pal, r, zmin, zmax):
    """Claires en haut (soleil), sombres en bas et dans les creux : le volume se lit même dans l'ombre."""
    D, M, Cl = (lin(c) for c in pal); k = 0.5 * (Nrm[:, 2] + 1) * 0.6 + 0.4 * (P[:, 2] - zmin) / max(1e-3, zmax - zmin) + 0.16 * r.standard_normal(len(P))
    k = np.clip(k, 0, 1)[:, None]
    return np.where(k < 0.5, D + (M - D) * k * 2, M + (Cl - M) * (k * 2 - 1)) * (1 + 0.12 * r.standard_normal((len(P), 1)))


def _sphere(n, r):
    v = _unit(r.standard_normal((n, 3))); return v


def touffe(nom, boules, n=2500, taille=0.09, pal=None, fleurs=None, part_fleurs=0.5, graine=1, aplati=0.9):
    """Masse de feuilles sur des boules [(x, y, z, rayon)] : buisson, houppier. Cœur sombre opaque dedans."""
    r = np.random.default_rng(graine); B = np.array(boules, np.float32); pal = pal or SAISONS['ete'][0]
    pr = B[:, 3] ** 2 / (B[:, 3] ** 2).sum(); q = r.choice(len(B), n * 2, p=pr); nr = _sphere(n * 2, r); esp = np.array([1, 1, aplati])
    P = B[q, :3] + nr * esp * B[q, 3:4] * r.uniform(0.92, 1.08, (n * 2, 1))
    libre = np.ones(n * 2, bool)
    for i, b in enumerate(B):   # pas de feuilles à l'intérieur des autres boules
        libre &= (q == i) | (np.linalg.norm((P - b[:3]) / esp, axis=1) > b[3] * 0.95)
    P, nr = P[libre][:n], nr[libre][:n]; z0, z1 = P[:, 2].min(), P[:, 2].max(); C = _colorer(P, nr, pal, r, z0, z1)
    if fleurs:
        f = r.random(len(P)) < part_fleurs; pf = np.stack([lin(c) for c in fleurs])[r.integers(0, len(fleurs), len(P))]
        ombre = 0.62 + 0.38 * np.clip(0.5 * (nr[:, 2:3] + 1) + 0.1, 0, 1); C = np.where(f[:, None], pf * ombre, C)
    V, F, C, No = feuilles(P, nr, taille, C, r)
    # cœur : sphères sombres (icosaèdres subdivisés → grille simple)
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 13)[:-1], np.linspace(0.02, np.pi - 0.02, 8)); S = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)], -1).reshape(-1, 3)
    fs = np.array([[j * 12 + i, (j + 1) * 12 + i, (j + 1) * 12 + (i + 1) % 12, j * 12 + (i + 1) % 12] for j in range(7) for i in range(12)])
    Vc = np.concatenate([b[:3] + S * esp * b[3] * 0.93 for b in B]); Fc = np.concatenate([fs + 96 * i for i in range(len(B))])
    D = (lin(pal[0]) * 0.55 + (0.5 * part_fleurs * lin(fleurs[2]) if fleurs and part_fleurs > 0.4 else 0)) * np.ones((len(Vc), 1)); Nc = np.tile(S, (len(B), 1))
    a = maille(nom, V, F, C, No); c = maille(nom + '_coeur', Vc, Fc, D, Nc)
    return a, c


def poser(meshes, nom, pos, rot=0.0, ech=1.0):
    o = None
    for i, me in enumerate(meshes if isinstance(meshes, (list, tuple)) else [meshes]):
        p = lier(bpy.data.objects.new(f'{nom}_{i}' if i else nom, me)); p.location = pos; p.rotation_euler.z = rot; p.scale = (ech,) * 3; o = o or p
    return o


def _cache(k, f):
    if k not in _G:
        _G[k] = f()
    return _G[k]


def buisson(nom, pos, r=0.6, saison='ete', graine=1, fleurs=None, part=0.35, rot=None):
    v = graine % 3
    def fab():
        q = np.random.default_rng(v + 10); b = [(0, 0, 0.62, 0.62)] + [(math.cos(a) * 0.45, math.sin(a) * 0.45, q.uniform(0.35, 0.55), q.uniform(0.4, 0.55)) for a in np.arange(5) * 1.2566 + v]
        return touffe(f'buisson_{saison}_{v}', b, 4200, 0.075, SAISONS[saison][0], fleurs or SAISONS[saison][1], part, v)
    return poser(_cache(('b', saison, v, str(fleurs)), fab), nom, pos, graine * 1.7 if rot is None else rot, r / 0.95)


def _tube(pts, rayons, n=9, plis=0.0):
    pts = np.asarray(pts, np.float32); V, Nn = [], []
    for i, p in enumerate(pts):
        t = _unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); a = _unit(np.cross(t, [0.3, 1, 0.1])); b = np.cross(t, a)
        for k in range(n):
            w = 2 * np.pi * k / n; d = a * math.cos(w) + b * math.sin(w); V.append(p + d * rayons[i] * (1 + plis * (k % 2))); Nn.append(d)
    F = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(pts) - 1) for k in range(n)]
    return np.array(V, np.float32), np.array(F), np.array(Nn, np.float32)


def arbre(nom, pos, h=4.5, saison='ete', graine=1):
    """Arbre à houppier de feuilles (haut 1 unité ≈ 4,5 m, mis à l'échelle), tronc évasé à écorce rayée."""
    v = graine % 3
    def fab():
        q = np.random.default_rng(v + 30); b = [(0, 0, 3.2, 1.05)]
        for a in np.arange(7) * 0.8976 + v:
            b.append((math.cos(a) * q.uniform(0.8, 1.1), math.sin(a) * q.uniform(0.8, 1.1), q.uniform(2.6, 3.4), q.uniform(0.55, 0.8)))
        for a in np.arange(3) * 2.1 + v:
            b.append((math.cos(a) * 0.5, math.sin(a) * 0.5, q.uniform(3.8, 4.1), q.uniform(0.5, 0.65)))
        T = touffe(f'arbre_{saison}_{v}', b, 9000, 0.13, SAISONS[saison][0], SAISONS[saison][1], 0.72, v)
        P = [(0, 0, -0.1), (0.03, 0, 0.25), (0.07, 0.02, 1.0), (0.02, 0, 1.9), (0, 0, 2.9)]; Vv, F, Nn = _tube(P, [0.36, 0.23, 0.17, 0.15, 0.1], 14, 0.10)
        C = np.where((np.arange(len(Vv)) % 2 == 0)[:, None], lin('#5d3b22'), lin('#8a5c36')); tr = maille(f'tronc_{v}_{saison}', Vv, F, C, Nn)
        return list(T) + [tr]
    return poser(_cache(('a', saison, v), fab), nom, pos, graine * 2.1, h / 4.5)


def sapin(nom, pos, h=6.0, graine=1, neige=False):
    """Sapin en étages : couronnes de branches pendantes dentelées, pointes claires, creux sombres."""
    v = graine % 3
    def fab():
        r = np.random.default_rng(v + 50); V, F, C, Nn = [], [], [], []; D, M, L = lin('#0f4a30'), lin('#1c6e3c'), lin('#4fa64c'); W = lin('#f4f8ff')
        for e in range(9):
            z = 0.9 + e * 0.56; R = 1.35 * (1 - e / 9.6) ** 0.9; H = 0.95 * (1 - 0.35 * e / 9); nb = 20 - e
            for couche, (kr, dz) in enumerate(((1.0, 0.0), (0.80, 0.16))):
                for k in range(nb):
                    a = 2 * np.pi * (k + 0.5 * couche + r.uniform(-.12, .12)) / nb; da = np.pi / nb * 1.45; rr = R * kr * r.uniform(0.9, 1.1); i = len(V)
                    d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-math.sin(a), math.cos(a), 0])
                    V += [np.array([0, 0, z + H]), d * rr * 0.62 + s * rr * 0.62 * math.tan(da) + [0, 0, z + H * 0.30 + dz], d * rr + [0, 0, z - 0.14 + dz], d * rr * 0.62 - s * rr * 0.62 * math.tan(da) + [0, 0, z + H * 0.30 + dz]]
                    F += [[i, i + 1, i + 2, i + 3]]; t = r.uniform(0.85, 1.2); bout = (W if neige else L) if couche else M
                    C += [D * t, M * 0.8 * t, bout * t, M * 0.8 * t]; n = _unit(d + [0, 0, 0.75]); Nn += [n, _unit(n + 0.35 * s), n, _unit(n - 0.35 * s)]
        Vv, Ft, Nt = _tube([(0, 0, -0.1), (0, 0, 1.6)], [0.17, 0.12], 8); i = len(V)
        return [maille(f'sapin_{v}_{neige}', np.array(V), np.array(F), np.array(C), np.array(Nn)), maille(f'sapin_t{v}_{neige}', Vv, Ft, np.tile(lin('#6b4426'), (len(Vv), 1)), Nt)]
    return poser(_cache(('s', v, neige), fab), nom, pos, graine * 1.3, h / 6.3)


def gazon(nom, zone, boite, n=30000, pal=('#2f7a1c', '#5cae2e', '#b2dc58'), h=(0.05, 0.13), graine=1, sol=lambda x, y: 0 * x, touffes=0.7):
    """Brins d'herbe pliés (2 quadrilatères), groupés en touffes, là où zone(x, y) est vraie."""
    r = np.random.default_rng(graine); x0, y0, x1, y1 = boite; nt = max(1, n // 14)
    cx, cy = r.uniform(x0, x1, nt), r.uniform(y0, y1, nt); q = r.integers(0, nt, n); g = r.random(n) < touffes
    x = np.where(g, cx[q] + r.normal(0, 0.06, n), r.uniform(x0, x1, n)); y = np.where(g, cy[q] + r.normal(0, 0.06, n), r.uniform(y0, y1, n))
    k = zone(x, y); x, y, g = x[k], y[k], g[k]; m = len(x); H = r.uniform(*h, m) * np.where(g, 1.25, 0.7); a = r.uniform(0, 2 * np.pi, m); w = 0.0075 + 0.05 * H
    lean = r.uniform(0.15, 0.7, m) * H; ld = r.uniform(0, 2 * np.pi, m); B = np.stack([x, y, sol(x, y)], 1); s = np.stack([np.cos(a), np.sin(a), 0 * a], 1) * w[:, None]
    L = np.stack([np.cos(ld) * lean, np.sin(ld) * lean, H], 1); mid = B + L * [0.35, 0.35, 0.6]; tip = B + L
    V = np.stack([B - s, B + s, mid + s * 0.8, tip, mid - s * 0.8], 1).reshape(-1, 3); F = np.arange(m * 5).reshape(m, 5); t = r.uniform(0.85, 1.2, (m, 1))
    D, M, C = (lin(c) for c in pal); Cc = np.stack([D * t, D * t, M * t, C * t, M * t], 1).reshape(-1, 3)
    No = np.repeat(_unit(np.array([0, -0.25, 1.0]) + 0.3 * r.standard_normal((m, 3))), 5, 0)
    return lier(bpy.data.objects.new(nom, maille(nom, V, F, Cc, No)))


def fleurs(nom, points, coul=('#ffffff', '#ffd23a', '#f58ab0'), coeur='#f5b020', taille=0.035, h=0.16, graine=1, petales=7):
    """Petites fleurs sur tige aux points (x, y, z) : la touche claire du premier plan chez TOI."""
    r = np.random.default_rng(graine); V, F, C, Nn = [], [], [], []
    for p in points:
        p = np.array(p, float); H = h * r.uniform(0.7, 1.25); s = taille * r.uniform(0.8, 1.25); c = lin(coul[r.integers(0, len(coul))]); n = _unit(np.array([r.normal(0, .35), -0.7 + r.normal(0, .3), 0.8])); u = _unit(np.cross(n, [1, 0.1, 0])); v = np.cross(n, u); t = p + [0, 0, H]
        def q(a, b, cc, d, col, no):
            i = len(V); V.extend([a, b, cc, d]); F.append([i, i + 1, i + 2, i + 3]); C.extend([col] * 4); Nn.extend([no] * 4)
        q(p - [.004, 0, 0], p + [.004, 0, 0], t + [.004, 0, 0], t - [.004, 0, 0], lin('#3f8a24'), [0, -1, .3])
        for k in range(petales):
            a = 2 * np.pi * k / petales; d = u * math.cos(a) + v * math.sin(a); e = -u * math.sin(a) + v * math.cos(a)
            q(t, t + d * s * 0.7 + e * s * 0.36, t + d * s * 1.15, t + d * s * 0.7 - e * s * 0.36, c * r.uniform(0.9, 1.05), n)
        for k in range(3):
            a = np.pi * k / 3; d = (u * math.cos(a) + v * math.sin(a)) * s * 0.34; e = (-u * math.sin(a) + v * math.cos(a)) * s * 0.34
            q(t + n * .004 - d - e * .5, t + n * .004 + d - e * .5, t + n * .004 + d + e * .5, t + n * .004 - d + e * .5, lin(coeur), n)
    return lier(bpy.data.objects.new(nom, maille(nom, np.array(V), np.array(F), np.array(C), np.array(Nn))))


def grimpant(nom, points, epais=0.16, n=2600, taille=0.055, fleurs_=('#f6b0be', '#fbd8dc', '#e8788e'), part=0.24, graine=1, normale=(0, -1, 0)):
    """Rosier grimpant : feuilles et fleurs autour d'une ligne [(x, y, z, largeur)], épaisses côté rue."""
    r = np.random.default_rng(graine); A = np.array(points, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A[:, :3], axis=0), axis=1))]; s = r.uniform(0, d[-1], n)
    B = np.stack([np.interp(s, d, A[:, i]) for i in range(4)], 1); nn = np.array(normale, float); lat = _unit(np.cross(nn, [0, 0, 1])); e = r.uniform(-1, 1, n); bosse = 0.72 + 0.28 * np.sin(s * 5 + graine) * np.cos(s * 2.3)
    o = np.sqrt(np.clip(1 - e ** 2, 0, 1)) * bosse; P = B[:, :3] + lat * (e * B[:, 3] * bosse)[:, None] + nn * (epais * o * r.uniform(0.75, 1.1, n))[:, None] + [0, 0, 1] * r.normal(0, .05, (n, 1))
    No = _unit(nn * (0.35 + o)[:, None] + lat * e[:, None] * 0.8 + [0, 0, 0.45]); k = np.clip(0.35 + 0.35 * No[:, 2] + 0.3 * o + 0.18 * r.standard_normal(n), 0, 1)[:, None]
    D, M, L = (lin(c) for c in SAISONS['ete'][0]); C = np.where(k < .5, D + (M - D) * 2 * k, M + (L - M) * (2 * k - 1)); f = r.random(n) < part
    C = np.where(f[:, None], np.stack([lin(c) for c in fleurs_])[r.integers(0, len(fleurs_), n)], C); P = P + nn * np.where(f, 0.03, 0)[:, None]
    return lier(bpy.data.objects.new(nom, maille(nom, *feuilles(P, No, taille, C, r))))


def relief(nom, boite, nx, ny, haut, couleur, mat=None):
    """Terrain : haut(x, y) → z, couleur(x, y, z, pente) → (n,3)."""
    x, y = np.meshgrid(np.linspace(boite[0], boite[2], nx), np.linspace(boite[1], boite[3], ny)); z = haut(x, y)
    gy, gx = np.gradient(z, (boite[3] - boite[1]) / (ny - 1), (boite[2] - boite[0]) / (nx - 1)); Nn = _unit(np.stack([-gx, -gy, np.ones_like(z)], -1)).reshape(-1, 3)
    i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel(); F = np.stack([i, i + 1, i + nx + 1, i + nx], 1)
    C = couleur(x.ravel(), y.ravel(), z.ravel(), 1 - Nn[:, 2]); return lier(bpy.data.objects.new(nom, maille(nom, np.stack([x, y, z], -1).reshape(-1, 3), F, C, Nn, mat)))


def _ech(b, x, y, pas):
    n = b.shape[0]; u, v = (x / pas) % 1 * n, (y / pas) % 1 * n; i, j = u.astype(int) % n, v.astype(int) % n; fu, fv = u - np.floor(u), v - np.floor(v)
    return (b[j, i] * (1 - fu) + b[j, (i + 1) % n] * fu) * (1 - fv) + (b[(j + 1) % n, i] * (1 - fu) + b[(j + 1) % n, (i + 1) % n] * fu) * fv


def montagnes(y=95, large=130, haut=38, graine=1, neige=0.5):
    """Chaîne de pics aux arêtes franches : roche bleutée en bas, neige au-dessus, flanc éclairé / flanc bleu."""
    r = np.random.default_rng(graine); b1 = bruit(200 + graine, 1.9, n=512); b2 = bruit(210 + graine, 1.5, n=512); pics = []
    x = -large
    while x < large:
        pics.append((x, y + r.uniform(-8, 14), haut * r.uniform(0.5, 1.0), r.uniform(0.9, 1.35))); x += r.uniform(13, 24)
    def H(X, Y):
        z = np.zeros_like(X)
        for px, py, h, p in pics:
            a = np.arctan2(Y - py, X - px); d = np.hypot(X - px, (Y - py) * 0.9) * (1 + 0.20 * np.sin(a * 5 + px) + 0.10 * np.sin(a * 11 + py)); z = np.maximum(z, h - d * p * 1.15 * (1 + 0.0 * a))
        w = np.clip(z / haut, 0, 1); return z + w * 11 * (np.abs(_ech(b1, X, Y, 55) - 0.5) * -2 + 0.5) + w * 3 * (_ech(b2, X, Y, 24) - 0.5) - 1.5
    def coul(X, Y, Z, p):
        k = np.clip((Z / haut - neige + 0.28 * (_ech(b2, X, Y, 30) - 0.5) - 0.25 * (p - 0.45)) * 9, 0, 1)[:, None]; t = _ech(b2, X, Y, 12)[:, None]
        bas = np.clip(1 - Z / (haut * 0.22), 0, 1)[:, None]; ro = lin('#7f8ea6') * (0.75 + 0.5 * t); ro = ro * (1 - bas) + lin('#5f9a5a') * bas
        return ro * (1 - k) + lin('#dfe9f7') * k
    return relief('montagnes', (-large, y - 45, large, y + 40), 520, 150, H, coul)


def collines(y=(16, 60), large=70, haut=5.5, graine=1, pal=('#3f8f2c', '#7cc044'), sol=None):
    b = bruit(230 + graine, 2.2, n=512); c = bruit(231 + graine, 1.4, n=512)
    H = lambda X, Y: np.clip((Y - y[0]) / (y[1] - y[0]), 0, 1) ** 1.2 * haut * (0.55 + 0.9 * _ech(b, X, Y, 95)) - 0.04
    o = relief('collines', (-large, y[0], large, y[1] + 12), 240, 130, H, lambda X, Y, Z, p: lin(pal[0]) * (1 - (k := np.clip(_ech(c, X, Y, 34) * 0.8 + Z / haut * 0.3, 0, 1)[:, None])) + lin(pal[1]) * k)
    return o, H


def _nuages(W, H, graine, couvert=9):
    """Nuages ronds et empilés (cumulus de dessin animé) : (opacité, lumière)."""
    from PIL import Image, ImageDraw, ImageFilter
    r = np.random.default_rng(graine); al = Image.new('L', (W, H), 0); lu = Image.new('L', (W, H), 205); da, dl = ImageDraw.Draw(al), ImageDraw.Draw(lu)
    for _ in range(couvert):
        cx, cy, L = r.uniform(0, W), H * r.uniform(0.30, 0.445), W * r.uniform(0.018, 0.045)
        for ton, dy, k in ((186, 0.0, 1.0), (214, -0.22, 0.92), (238, -0.42, 0.8), (255, -0.62, 0.62)):
            q = np.random.default_rng(int(cx))
            for i in range(15):
                u = q.uniform(-1, 1); R = L * (0.42 * (1 - 0.65 * abs(u)) + 0.08) * q.uniform(0.75, 1.1) * k; x = cx + u * L * 1.35; yy = cy - R * 0.45 + dy * L * 0.5
                for ox in (-W, 0, W):
                    bx = [x + ox - R, yy - R, x + ox + R, min(yy + R, cy + L * 0.10)]
                    if bx[3] > bx[1]:
                        da.ellipse(bx, fill=255); dl.ellipse(bx, fill=ton)
    return (np.asarray(i.filter(ImageFilter.GaussianBlur(W / 2200)), np.float32) / 255 for i in (al, lu))


CIELS = {'jour': ('#2f7fe0', '#a9dcf7', '#ffffff', '#b9cdee', 1.0), 'soir': ('#4a4aa8', '#ffb070', '#ffd9a8', '#c87a92', 0.75),
         'nuit': ('#0a1440', '#28468c', '#5a72b8', '#2c4182', 0.7), 'matin': ('#4f9ae8', '#ffe2b4', '#fff4e0', '#e8b8a8', 0.95)}


def ciel(sc, heure='jour', dossier='/tmp/matieres_peintes', graine=5, cles=None, force=1.0):
    """Ciel peint (dégradé franc + cumulus). cles = [(image, 'jour'), (image, 'nuit'), …] : la lumière du ciel change avec le temps."""
    from PIL import Image
    os.makedirs(dossier, exist_ok=True); W, H = 4096, 2048; hs = [heure] if not cles else list(dict.fromkeys(k for _, k in cles)); chem = {}
    for h in hs:
        p = chem[h] = os.path.join(dossier, f'ciel_{h}_{graine}.png')
        if os.path.exists(p):
            continue
        al, lu = _nuages(W, H, graine); hau, bas, cl, om, _ = CIELS[h]; t = np.clip(1 - np.arange(H) / (H * 0.5), 0, 1)[:, None, None] ** 0.55
        c = rgb(bas) * (1 - t) + rgb(hau) * t; c = np.broadcast_to(c, (H, W, 3)).copy(); k = ((lu - 0.72) / 0.28).clip(0, 1)[..., None]; a = al[..., None] * (0.35 if h == 'nuit' else 0.96)
        c = c * (1 - a) + (rgb(om) * (1 - k) + rgb(cl) * k) * a
        if h == 'nuit':
            r = np.random.default_rng(3); ys, xs = r.integers(0, int(H * .46), 1500), r.integers(0, W, 1500); s = r.uniform(.4, 1, 1500)[:, None]
            for dy in (0, 1):
                for dx in (0, 1):
                    c[ys + dy, (xs + dx) % W] = np.maximum(c[ys + dy, (xs + dx) % W], s * (1 - al[ys, xs])[:, None])
        c[H // 2 + 30:] = rgb('#8fae70') * (0.35 if h == 'nuit' else 0.9); Image.fromarray((c * 255).astype(np.uint8)).save(p)
    w = bpy.data.worlds.new('ciel_peint'); sc.world = w; w.use_nodes = True; nt = w.node_tree; L = nt.links; bg = nt.nodes['Background']
    def env(h):
        e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(chem[h], check_existing=True); v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'SCALE'
        L.new(e.outputs[0], v.inputs[0]); v.inputs['Scale'].default_value = CIELS[h][4]; return v.outputs[0]
    s = env(hs[0])
    if cles:
        for (f0, h0), (f1, h1) in zip(cles, cles[1:]):
            if h0 == h1:
                continue
            m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.inputs[0].default_value = 0; m.inputs[0].keyframe_insert('default_value', frame=f0); m.inputs[0].default_value = 1; m.inputs[0].keyframe_insert('default_value', frame=f1)
            L.new(s, m.inputs[6]); L.new(env(h1), m.inputs[7]); s = m.outputs[2]
    L.new(s, bg.inputs[0]); bg.inputs[1].default_value = force
    return w


def soleil(sc, azimut=-35, hauteur=42, force=4.6, coul='#ffe3b0', dur=0.7):
    """Soleil bas, chaud, ombres nettes. azimut 0 = derrière la caméra qui regarde +Y ; négatif = il vient de la gauche."""
    S = bpy.data.lights.new('soleil', 'SUN'); S.energy = force; S.angle = math.radians(dur); S.color = tuple(lin(coul)); o = lier(bpy.data.objects.new('soleil', S))
    orienter_soleil(o, azimut, hauteur); vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = 0; return o


def orienter_soleil(o, azimut, hauteur):
    a, h = math.radians(azimut), math.radians(hauteur); d = Vector((-math.sin(a) * math.cos(h) * -1, -math.cos(a) * math.cos(h), math.sin(h)))
    o.rotation_mode = 'XYZ'; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()


def tournesol(nom, pos, graine=1, regarde=(0.25, -1, -0.12), petales=20):
    """Tournesol GÉANT (4,6 m) : tige qui ondule, grandes feuilles nervurées, cœur à graines en spirale. Origine au pied :
    échelle 0 → 1 = il pousse. Renvoie l'objet racine."""
    r = np.random.default_rng(graine); V, F, C, Nn = [], [], [], []; H = 4.6
    z = np.linspace(-0.1, H, 26); P = np.stack([0.11 * np.sin(z * 1.5), 0.07 * np.sin(z * 1.1 + 1), z], 1); Vt, Ft, Nt = _tube(P, np.interp(z, [0, 0.4, H], [0.15, 0.105, 0.07]), 12, 0.06)
    Ct = np.where((np.arange(len(Vt)) % 12 < 6)[:, None], lin('#4d9a2a'), lin('#67b636')); root = lier(bpy.data.objects.new(nom, maille(nom + '_tige', Vt, Ft, Ct, Nt))); root.location = pos
    def grille(f, nu, nv, col):   # surface paramétrée → quads
        u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij'); G = f(u, v); du = np.gradient(G, axis=0); dv = np.gradient(G, axis=1); no = _unit(np.cross(du, dv)); i0 = sum(len(x) for x in V); i = np.arange(nu * nv).reshape(nu, nv)
        V.append(G.reshape(-1, 3)); Nn.append(no.reshape(-1, 3)); C.append(col(u, v).reshape(-1, 3)); F.append(np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4) + i0)
    for k, zz in enumerate([0.55, 0.95, 1.35, 1.8, 2.25, 2.75, 3.3]):   # feuilles en cœur, nervure claire, bout qui retombe
        a = k * 2.4 + 0.3; s = 1.0 - 0.09 * k; d = np.array([math.cos(a), math.sin(a), 0]); e = np.array([-math.sin(a), math.cos(a), 0]); c0 = np.array([0.11 * math.sin(zz * 1.5), 0.07 * math.sin(zz * 1.1 + 1), zz])
        def f(u, v, d=d, e=e, s=s, c0=c0):
            w = 0.36 * s * np.sin(np.pi * np.clip(u * 0.95 + 0.05, 0, 1) ** 0.62) * (u > 0.12) + 0.018; return c0 + d * (u * 1.05 * s)[..., None] + e * (v * w)[..., None] + np.array([0, 0, 1.0]) * ((0.42 * u - 0.75 * u ** 2.2 + 0.10 * np.abs(v) + 0.015 * np.sin(u * 40)) * s)[..., None]
        grille(f, 34, 15, lambda u, v: np.where((np.abs(v) < 0.07)[..., None] | (np.abs(((u - 0.45 * np.abs(v)) * 5) % 1 - 0.5) < 0.10)[..., None], lin('#a6d860'), lin('#3f9328') * (0.8 + 0.4 * u[..., None])))
    n = _unit(np.array(regarde, float)); a1 = _unit(np.cross([0, 0, 1], n)); a2 = np.cross(n, a1); top = P[-1] + n * 0.10 + [0, 0, 0.05]
    for couche, (nb, L, w, c1, c2, rec) in enumerate(((petales, 0.72, 0.135, '#f59a10', '#ffc21e', -0.02), (petales, 0.60, 0.12, '#ffb414', '#ffe04a', 0.05))):
        for k in range(nb):
            a = 2 * np.pi * (k + 0.5 * couche) / nb; d = a1 * math.cos(a) + a2 * math.sin(a); e = -a1 * math.sin(a) + a2 * math.cos(a); L2 = L * r.uniform(0.9, 1.1); tw = r.uniform(-.25, .25)
            grille(lambda u, v, d=d, e=e, L2=L2, tw=tw: top + d * (0.34 + u * L2)[..., None] + e * (v * w * np.sin(np.pi * np.clip(0.12 + 0.88 * u, 0, 1)) ** 0.7)[..., None] + n * (rec + 0.16 * u - 0.24 * u ** 2 + 0.045 * np.abs(v) + tw * v * 0.12)[..., None], 9, 5,
                   lambda u, v: lin(c1) * (1 - u[..., None]) + lin(c2) * u[..., None] * (1 - 0.18 * (np.abs(v) < 0.2)[..., None]))
    grille(lambda u, v: top + (a1 * np.cos(v * np.pi)[..., None] + a2 * np.sin(v * np.pi)[..., None]) * (u * 0.43)[..., None] + n * (0.15 - 0.11 * u ** 2)[..., None], 6, 33, lambda u, v: lin('#5a3216') * (0.7 + 0.6 * u[..., None]))
    m = 420; i = np.arange(m); rr = 0.41 * np.sqrt((i + .5) / m); th = i * 2.39996; G = top + (a1 * np.cos(th)[:, None] + a2 * np.sin(th)[:, None]) * rr[:, None] + n * (0.165 - 0.11 * (rr / .43) ** 2)[:, None]; k = (rr / .41)[:, None]; gc = lin('#3a1f10') * (1 - k) + lin('#b8691e') * k
    o2 = lier(bpy.data.objects.new(nom + '_graines', maille(nom + '_graines', *feuilles(G, np.tile(n, (m, 1)), 0.024, gc * r.uniform(.75, 1.3, (m, 1)), r, pli=-0.3)))); o2.parent = root
    grille(lambda u, v: top - n * (0.02 + 0.10 * (1 - u))[..., None] + (a1 * np.cos(v * np.pi)[..., None] + a2 * np.sin(v * np.pi)[..., None]) * (0.08 + u * 0.34)[..., None], 4, 25, lambda u, v: np.tile(lin('#3f9328'), u.shape + (1,)))
    o1 = lier(bpy.data.objects.new(nom + '_fleur', maille(nom + '_fleur', np.concatenate(V), np.concatenate(F), np.concatenate(C), np.concatenate(Nn)))); o1.parent = root
    root['tete'] = [float(v) for v in top]; return root
