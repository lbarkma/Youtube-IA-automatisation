"""Effets dessinés façon TOI (22/12) : traits de vitesse, nuages de poussière, fumée qui monte.

    import effets_toi as FX
    FX.trainee(sc, fps, t0, (x0, y0, z0), (x1, y1, z1), dur=.45)     # traits lumineux derrière un perso qui vient de filer de p0 à p1
    FX.poussiere(sc, fps, t0, (x, y, z))                             # « pouf » au sol au départ ou à l'arrivée
    FX.choc(sc, fps, t0, (x, y, z))                                  # coup, claque, choc sur du dur : étoile de BD cernée d'encre + traits qui jaillissent
    FX.fumee(sc, fps, [(t0, t1)], (x, y, z))                         # volutes qui montent (feuille brûlante, plat chaud…)
"""
import math
import os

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


def bouffees(coul, dossier='/tmp/matieres_peintes'):
    """Quatre bouffées de fumée dessinées (nuage à festons, deux tons, bord fondu), dans la couleur demandée → matières. La transparence suit la couleur de l'objet (o.color[3])."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    os.makedirs(dossier, exist_ok=True); L = []; T = 512; h = coul.lstrip('#'); base = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
    for k in range(4):
        g = np.random.default_rng(40 + k); C = [(256, 262, 118)] + [(256 + 112 * math.cos(q) * g.uniform(.9, 1.12), 262 + 96 * math.sin(q) * g.uniform(.9, 1.1), g.uniform(62, 92)) for q in np.linspace(0, 2 * math.pi, 9)[:-1] + g.uniform(0, .6)]
        def nappe(dx, dy, e): i = Image.new('L', (T, T), 0); d = ImageDraw.Draw(i); [d.ellipse((x + dx - r * e, y + dy - r * e, x + dx + r * e, y + dy + r * e), fill=255) for x, y, r in C]; return i
        corps = nappe(0, 0, 1).filter(ImageFilter.GaussianBlur(7)); clair = ImageChops.multiply(nappe(-14, -30, .86).filter(ImageFilter.GaussianBlur(12)), corps); im = np.zeros((T, T, 4), np.uint8); c = np.asarray(clair, float)[..., None] / 255
        im[..., :3] = np.clip(base * .78 * (1 - c) + np.clip(base * 1.32 + 14, 0, 255) * c, 0, 255); im[..., 3] = (np.asarray(corps, float) * .90).astype(np.uint8); f = os.path.join(dossier, f'bouffee_{h}_{k}.png'); Image.fromarray(im).save(f)
        m = bpy.data.materials.new('bouffee'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); o = nt.nodes.new('ShaderNodeObjectInfo'); x = nt.nodes.new('ShaderNodeMath'); x.operation = 'MULTIPLY'
        nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .16; b.inputs['Roughness'].default_value = 1; nt.links.new(t.outputs['Alpha'], x.inputs[0]); nt.links.new(o.outputs['Alpha'], x.inputs[1]); nt.links.new(x.outputs[0], b.inputs['Alpha']); L.append(m)
    return L


def _bouffee(m, larg=3.0):
    """Une bouffée dessinée, verticale, face au sud (−Y) ; o.color[3] règle sa transparence."""
    k = larg / 2; me = bpy.data.meshes.new('bouffee'); me.from_pydata([(-k, 0, -k), (k, 0, -k), (k, 0, k), (-k, 0, k)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[j], 'uv', q) for j, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    me.materials.append(m); o = NT.lier(bpy.data.objects.new('bouffee', me)); o.visible_shadow = False; return o


def poussiere(sc, fps, t0, pos, n=9, r=.13, dur=.55, coul='#e8dcc8', graine=1, ecart=1.0):
    """Nuage d'impact : bouffées dessinées qui gonflent, s'écartent et s'effacent (des boules en volume se lisent comme des œufs). ecart < 1 = serrées, à prendre en gros plan."""
    g = np.random.default_rng(graine); f0 = int(round(t0 * fps)) + 1; f1 = f0 + max(6, int(dur * fps * 1.25)); m = bouffees(coul)
    for i in range(n):
        a = math.pi * 2 * i / n; q = r * g.uniform(.8, 1.35); d = g.uniform(.25, .62) * ecart; h = g.uniform(.4, 1); o = _bouffee(m[i % 4]); a0, w = g.uniform(-.6, .6), g.uniform(-.7, .7)
        for u, k, s, al in ((0, .1, .35, .9), (.3, .72, 1.0, .95), (.65, .92, 1.25, .6), (1, 1.05, 1.4, 0)):
            f = int(round(f0 + (f1 - f0) * u)); o.location = (pos[0] + d * k * math.cos(a), pos[1] + d * k * math.sin(a) * .5, pos[2] + q + (.10 + .30 * u) * k * h); o.scale = (q * s,) * 3; o.rotation_euler = (-.12, a0 + w * u, 0); o.color = (1, 1, 1, al)
            for c in ('location', 'scale', 'rotation_euler', 'color'): o.keyframe_insert(c, frame=f)
        _montrer(o, f0, f1)


def _pointes(nom, n, r, creux, m, tour=0.0):
    """Étoile plate à n branches, dessinée dans le plan (x, z) et tournée vers -y."""
    P = [(q * math.sin(a), 0, q * math.cos(a)) for k in range(2 * n) for a, q in ((tour + math.pi * k / n, r * (creux if k % 2 else 1)),)]
    me = bpy.data.meshes.new(nom); me.from_pydata([(0, 0, 0)] + P, [], [(0, 1 + (k + 1) % (2 * n), 1 + k) for k in range(2 * n)]); me.materials.append(m)
    o = NT.lier(bpy.data.objects.new(nom, me)); o.visible_shadow = False; o.visible_diffuse = False; return o


def choc(sc, fps, t0, pos, r=.17, dur=.36, vers=(0, -1, 0), coul='#ffd23a', coeur='#fff6c8', encre='#2b1c4a', graine=1):
    """Coup sur du dur : une étoile de BD cernée d'encre éclate, des traits et trois petites étoiles jaillissent. vers = direction de la caméra."""
    g = np.random.default_rng(graine); f0 = int(round(t0 * fps)) + 1; f1 = f0 + max(6, int(dur * fps)); c = np.array(pos, float); v = np.array(vers, float); v /= np.linalg.norm(v); lac = math.atan2(v[0], -v[1])
    J, B, K = (uni(q, .9, 0, .9) for q in (coul, coeur, encre)); dx = np.array((math.cos(lac), math.sin(lac), 0)); dz = np.array((0, 0, 1.))
    def pose(o, etapes):
        o.rotation_euler = (0, 0, lac)
        for f, p, q in etapes: o.location = tuple(p); o.scale = (q,) * 3; o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        _montrer(o, f0, f1)
    for k, (m, q) in enumerate(((K, 1.16), (J, 1), (B, .55))): pose(_pointes('choc', 9, r * q, .56, m, .2), [(f, c + v * .004 * k, s) for f, s in ((f0, .45), (f0 + 1, 1.12), (f0 + 3, 1), (f1, 0))])
    for i in range(9):
        a = 2 * math.pi * (i + .5) / 9 + g.uniform(-.12, .12); d = dx * math.sin(a) + dz * math.cos(a); petit = i % 3 == 0; R = r * (.30 if petit else .34) * g.uniform(.85, 1.15)
        for k, (m, q) in enumerate(((K, 1.35), (J if petit else B, 1))):
            o = _pointes('choc_e', 5 if petit else 2, R * q, .45 if petit else .16, m, 0 if petit else a)
            pose(o, [(f, c + v * (.014 + .003 * k) + d * r * e, s) for f, e, s in ((f0, .7, .4), (f0 + 2, 1.45, 1), (f0 + (f1 - f0) * 2 // 3, 1.85, .85), (f1, 2.0, 0))])


def gouttelettes(sc, fps, t0, pos, n=18, r=.022, dur=.42, portee=.42, coul='#e4f6ff', graine=1):
    """Postillons d'un éternuement ou petit éclat d'eau : des gouttes partent en éventail dans le plan de l'image (caméra vers +y), ralentissent et tombent.
    À préférer à poussiere() devant un visage, dont l'anneau vu par la tranche ressemble à une moustache blanche."""
    g = np.random.default_rng(graine); f0 = int(round(t0 * fps)) + 1; nb = max(4, int(dur * fps)); m = uni(coul, .35, 0, .35)
    for i in range(n):
        a = math.pi * 2 * (i + g.uniform(-.3, .3)) / n; d = portee * g.uniform(.55, 1.1); k = g.uniform(.55, 1.25); o = boule('goutte', (0, 0, 0), r * k, m, seg=14); o.visible_shadow = False
        for j in range(nb + 1):
            u = j / nb; e = 1 - (1 - u) ** 3; o.location = (pos[0] + d * e * math.cos(a), pos[1] - .10 * e, pos[2] + d * .7 * e * math.sin(a) - .22 * u * u); s = min(1, u * 5) * (1 - max(0, u - .6) / .4) + .001; o.scale = (s,) * 3; o.keyframe_insert('location', frame=f0 + j); o.keyframe_insert('scale', frame=f0 + j)
        _montrer(o, f0, f0 + nb)


def fumee(sc, fps, plages, pos, n=9, h=.55, r=.045, coul='#ffffff', graine=1, lum=.7):
    """lum = lumière propre des volutes : .7 = blanc plat ; .2 = nuage modelé par le soleil (vapeur de train, grosses volutes)."""
    g = np.random.default_rng(graine); m = uni(coul, .9, 0, lum)
    for a, b in plages:
        for i in range(n):
            v = int(g.uniform(.7, 1.0) * fps); f = int(round(a * fps)) + 1 + int(i * v / n); fin = int(round(b * fps)) + 1; o = boule('fumee', (0, 0, 0), r * g.uniform(.7, 1.3), m, seg=14); o.visible_shadow = False; x, y = g.uniform(-.09, .09), g.uniform(-.05, .05); ph = g.uniform(0, 6); d = f
            while f < fin:
                for u in (0, .25, .5, .75, 1): o.location = (pos[0] + x + .05 * math.sin(5 * u + ph), pos[1] + y, pos[2] + h * u); s = (.2, .8, 1.1, .8, 0)[int(u * 4)]; o.scale = (s,) * 3; o.keyframe_insert('location', frame=f + int(u * v)); o.keyframe_insert('scale', frame=f + int(u * v))
                f += v + 1
            _montrer(o, d, fin)


def vapeur(fps, pos, plages, n=3, h=.34, ecart=.10, r=.011, coul='#ffffff'):
    """Vapeur de dessin animé : n filets ondulés qui montent et ondulent (deux dessins par filet, changés quatre fois par seconde). À préférer à fumee(), dont les boules se voient."""
    m = uni(coul, .9, 0, .55)
    for i in range(n):
        x = pos[0] + (i - (n - 1) / 2) * ecart; hh = h * (1 if i % 2 else .78)
        for q in (0, 1):
            c = bpy.data.curves.new('vapeur', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; c.use_fill_caps = True; sp = c.splines.new('POLY'); K = 26; sp.points.add(K - 1)
            for k in range(K):
                u = k / (K - 1); sp.points[k].co = (.030 * math.sin(2 * math.pi * 1.25 * u + math.pi * q + i), 0, hh * u, 1); sp.points[k].radius = .25 + 1.1 * math.sin(math.pi * min(1, .08 + .92 * u)) ** .7
            o = bpy.data.objects.new('vapeur', c); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m); o.location = (x, pos[1], pos[2] + .03); o.visible_shadow = False
            vu = lambda f, v: (setattr(o, 'hide_render', not v), o.keyframe_insert('hide_render', frame=f)); vu(1, False)
            for a, b in plages:
                f, fin, k = int(a * fps) + 1, int(b * fps) + 1, i
                while f < fin: vu(f, k % 2 == q); f += max(2, fps // 4); k += 1
                vu(fin, False)
            for la in o.animation_data.action.layers:
                for fc in la.strips[0].channelbags[0].fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'


def eau(sc, fps, t0, p0, p1, n=70, dur=.26, chute=.55, graine=1, arc=.20):
    """Une carafe d'eau lancée : un jet LIQUIDE (metaballs qui se fondent) part de p0 (le bec), frappe p1 (la tête), éclate en couronne et ruisselle."""
    g = np.random.default_rng(graine); m = bpy.data.materials.new('eau'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    for k, v in (('Base Color', (.16, .56, 1, 1)), ('Roughness', .04), ('Emission Color', (.10, .46, 1, 1)), ('Emission Strength', .35), ('Alpha', .72), ('Coat Weight', 1.0)): b.inputs[k].default_value = v
    F = lambda t: t * fps + 1; a, c = np.array(p0, float), np.array(p1, float); nom = f'eau{graine}goutte'; col = sc.collection

    def meta(r):
        d = bpy.data.metaballs.new(nom); d.resolution, d.render_resolution, d.threshold = .06, .022, .35; e = d.elements.new(); e.radius = r; d.materials.append(m)
        o = bpy.data.objects.new(nom, d); col.objects.link(o); o.visible_shadow = False; return o
    meta(.05).location = (0, 0, -30)   # la base de la famille : fixe, hors champ (c'est elle qui porte le maillage)
    for i in range(n):
        jet = i < n * .72; r = float(g.uniform(.075, .125) if jet else g.uniform(.045, .075)); o = meta(r); d = .30 * i / n if jet else float(g.uniform(.04, .34)); e = g.normal(0, .028 if jet else .075, 3); ang = g.uniform(0, 2 * np.pi)
        s = np.array([.42 * np.cos(ang), -.10 - .22 * abs(np.sin(ang)), g.uniform(.10, .34)]) * g.uniform(.55, 1.15)
        def cle(t, q, ech):
            o.location = tuple(q); o.scale = (ech,) * 3; o.keyframe_insert('location', frame=F(t)); o.keyframe_insert('scale', frame=F(t))
        cle(t0 + d - .02, a, .001)
        for k in range(5): u = k / 4; cle(t0 + d + dur * u, a + (c + e - a) * u + (0, 0, arc * 4 * u * (1 - u)), .55 + .45 * u)
        for k in range(1, 7): u = k / 6; cle(t0 + d + dur + chute * u, c + e + s * u + (0, 0, -1.5 * u * u), 1 - .55 * u if k < 6 else .001)
        _lineaire(o)
