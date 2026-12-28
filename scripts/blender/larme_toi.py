"""La larme qui tombe, en volume (goutte bleue brillante), Shorts ET longues :

    from larme_toi import larme
    larme(FPS, [(t, (x, y, z), chute), …])     # à t secondes, elle gonfle au point donné puis tombe de « chute » mètres en accélérant ; y un peu DEVANT le visage
"""
import math

import bpy

import nature_toi as NT
from decor_maison_campagne import uni

GONFLE, TOMBE = .16, .42   # secondes


def goutte(r=.030, n=28, m=22):
    """Goutte pointue vers le haut, centrée sur sa partie ronde."""
    V, Q = [], []
    for j in range(m + 1):
        a = math.pi * j / m; k = r * math.sin(a) * (1 if a > math.pi / 2 else math.sin(a) ** 1.4); z = r * math.cos(a) * (2.1 if a < math.pi / 2 else 1)
        V += [(k * math.cos(2 * math.pi * i / n), k * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    Q = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m) for i in range(n)]
    me = bpy.data.meshes.new('larme'); me.from_pydata(V, [], Q); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(Q)); o = NT.lier(bpy.data.objects.new('larme', me)); me.materials.append(uni('#4fc4ff', .06, 0, .55)); return o


def larme(fps, chutes, r=.030):
    o = goutte(r); o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=0); L = [o]
    for t, (x, y, z), h in chutes:
        for u, k in ((0, 0), (GONFLE, 1), (GONFLE + TOMBE, 1), (GONFLE + TOMBE + 1 / fps, 0)): o.scale = (k,) * 3; o.keyframe_insert('scale', frame=1 + (t + u) * fps)
        for i in range(9): u = i / 8; o.location = (x, y, z - h * u * u); o.keyframe_insert('location', frame=1 + (t + GONFLE + TOMBE * u) * fps)
        o.location = (x, y, z); o.keyframe_insert('location', frame=1 + t * fps)
    return L
