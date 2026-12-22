"""Effets dessinés façon TOI (22/12) : traits de vitesse, nuages de poussière, fumée qui monte.

    import effets_toi as FX
    FX.trainee(sc, fps, t0, (x0, y0, z0), (x1, y1, z1), dur=.45)     # traits lumineux derrière un perso qui vient de filer de p0 à p1
    FX.poussiere(sc, fps, t0, (x, y, z))                             # « pouf » au sol au départ ou à l'arrivée
    FX.fumee(sc, fps, [(t0, t1)], (x, y, z))                         # volutes qui montent (feuille brûlante, plat chaud…)
"""
import math

import bpy
import numpy as np

import nature_toi as NT
from decor_maison_campagne import uni
from decor_salon_noel import boule


def _lineaire(o, mode='LINEAR'):
    for layer in o.animation_data.action.layers:
        for fc in layer.strips[0].channelbags[0].fcurves:
            for k in fc.keyframe_points: k.interpolation = mode


def _montrer(o, f0, f1):
    for f, v in ((1, f0 > 1), (f0, False), (f1, True)): o.hide_render = v; o.keyframe_insert('hide_render', frame=f)


def _trait(coul):
    """Ruban transparent au départ, plein à l'arrivée ; « fondu » (0-1) l'efface."""
    m = bpy.data.materials.new('trait'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    uv = N.new('ShaderNodeUVMap'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0], sep.inputs[0]); f = N.new('ShaderNodeValue'); f.name = 'fondu'; a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; L.new(sep.outputs['X'], a.inputs[0]); L.new(f.outputs[0], a.inputs[1])
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*NT.lin(coul), 1); e.inputs[1].default_value = 1.1; t = N.new('ShaderNodeBsdfTransparent'); x = N.new('ShaderNodeMixShader'); L.new(a.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); o = N.new('ShaderNodeOutputMaterial'); L.new(x.outputs[0], o.inputs[0]); return m, f


def trainee(sc, fps, t0, p0, p1, dur=.45, haut=1.55, n=11, couls=('#fff6c8', '#ffd23a', '#ffffff', '#7fe0ff'), graine=1, ep=1.0, plat=False):
    """plat = rubans couchés : à utiliser quand la caméra regarde dans l'axe de la course (debout, on ne les verrait que par la tranche)."""
    g = np.random.default_rng(graine); f0 = int(round(t0 * fps)) + 1; f1 = f0 + max(2, int(dur * fps)); a, b = np.array(p0, float), np.array(p1, float); M = {c: _trait(c) for c in couls}
    for i in range(n):
        z = haut * (i + .5) / n + g.uniform(-.04, .04); w = ep * g.uniform(.012, .042); d = a + (b - a) * g.uniform(0, .45); q = np.array((0, g.uniform(-.05, .10), 0)); e = np.array((0, 0, 1.))
        if plat: e = np.cross(b - a, e); e /= np.linalg.norm(e); q = e * g.uniform(-.24, .24)
        h = np.array((0, 0, z)); V = [d + q + h - e * w * .3, b + q + h - e * w, b + q + h + e * w, d + q + h + e * w * .3]
        me = bpy.data.meshes.new('trait'); me.from_pydata([tuple(v) for v in V], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[k], 'uv', c) for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
        me.materials.append(M[couls[i % len(couls)]][0]); o = NT.lier(bpy.data.objects.new('trait', me)); o.visible_shadow = False; o.visible_diffuse = False; _montrer(o, f0, f1)
    for m, f in M.values():
        for k, v in ((f0, .95), (f0 + (f1 - f0) // 3, .8), (f1, 0)): f.outputs[0].default_value = v; f.outputs[0].keyframe_insert('default_value', frame=k)


def poussiere(sc, fps, t0, pos, n=9, r=.13, dur=.55, coul='#fff6e8', graine=1):
    g = np.random.default_rng(graine); f0 = int(round(t0 * fps)) + 1; f1 = f0 + int(dur * fps); m = uni(coul, .9, 0, .45)
    for i in range(n):
        a = math.pi * 2 * i / n; o = boule('pouf', (0, 0, 0), r * g.uniform(.6, 1.15), m, seg=16); o.visible_shadow = False; d = g.uniform(.22, .48)
        for f, k, s in ((f0, .1, .35), (f0 + (f1 - f0) // 3, .75, 1), (f1, 1, 0)): o.location = (pos[0] + d * k * math.cos(a), pos[1] + d * k * math.sin(a) * .6, pos[2] + r * .6 + .16 * k * g.uniform(.4, 1)); o.scale = (s,) * 3; o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        _montrer(o, f0, f1)


def fumee(sc, fps, plages, pos, n=9, h=.55, r=.045, coul='#ffffff', graine=1):
    g = np.random.default_rng(graine); m = uni(coul, .9, 0, .7)
    for a, b in plages:
        for i in range(n):
            v = int(g.uniform(.7, 1.0) * fps); f = int(round(a * fps)) + 1 + int(i * v / n); fin = int(round(b * fps)) + 1; o = boule('fumee', (0, 0, 0), r * g.uniform(.7, 1.3), m, seg=14); o.visible_shadow = False; x, y = g.uniform(-.09, .09), g.uniform(-.05, .05); ph = g.uniform(0, 6); d = f
            while f < fin:
                for u in (0, .25, .5, .75, 1): o.location = (pos[0] + x + .05 * math.sin(5 * u + ph), pos[1] + y, pos[2] + h * u); s = (.2, .8, 1.1, .8, 0)[int(u * 4)]; o.scale = (s,) * 3; o.keyframe_insert('location', frame=f + int(u * v)); o.keyframe_insert('scale', frame=f + int(u * v))
                f += v + 1
            _montrer(o, d, fin)
