"""Le banc de deux amis dans un square enneigé, avec TA maison en face (28/12), Shorts ET longues :

    import decor_banc as BA
    P = BA.square(sc, 24, DUREE)               # banc au premier plan (petit dinosaure gravé sur le dossier), rue, trois maisons ; la tienne a un portail et des cartons devant
    BA.lumiere(sc)
    M = BA.mallette((0, .75, .62), 24, [(0, 0), (.4, 1)])   # mallette noire pleine de billets ; clés (t, ouverture 0..1) ; « UN MILLION » dans le couvercle
    BA.dino(d, x, y, s, corps, trait)          # le même petit dinosaure, à dessiner partout (PIL)
On filme vers +Y. P['g'], P['d'] : debout devant le banc ; P['ag'], P['ad'] : assis ; P['trottoir'] : trottoir d'en face ; P['pg'], P['pd'] : devant le portail (filmer depuis y ≈ 3,4) ; P['grave'] : le dinosaure gravé.
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_camion import _maison
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, tuyau, uni
from decor_salon_noel import boule

TMP = '/tmp/decor_banc'; ENCRE = '#2b2470'; R90 = math.pi / 2; YB = 2.05; MX, MY = 2.3, 8.6   # YB = dossier du banc ; MX, MY = ta maison


def _garde(im, nom):
    os.makedirs(TMP, exist_ok=True); p = f'{TMP}/{nom}.png'; q = f'{p}.{os.getpid()}.png'; im.save(q); os.replace(q, p); return p


def dino(d, x, y, s, corps='#4fc06a', trait=ENCRE, crete='#ffc62e', ep=None):
    """Petit dinosaure debout, de profil, dessiné comme par un enfant. (x, y) = milieu du ventre, s = demi-hauteur."""
    e = ep or max(3, int(s * .09)); P = lambda L: [(x + a * s, y + b * s) for a, b in L]
    for a, b, h in ((-.62, .20, .20), (-.46, -.08, .24), (-.28, -.34, .26), (-.10, -.62, .26), (.08, -.90, .24)): d.polygon(P([(a - .10, b + .14), (a - h, b - h * .7), (a + .14, b - .08)]), fill=crete, outline=trait, width=e)
    q = [(-1.15, .72), (-.70, .42), (-.52, .02), (-.30, -.30), (-.12, -.58), (.02, -.92), (.34, -1.06), (.70, -.96), (.84, -.74), (.74, -.52), (.40, -.46), (.34, -.16), (.42, .16), (.40, .52), (.34, .92), (.10, .92), (.08, .66), (-.16, .66), (-.18, .92), (-.44, .92), (-.46, .60), (-.74, .72)]
    d.polygon(P(q), fill=corps); d.line(P(q + q[:2]), fill=trait, width=e, joint='curve'); d.line(P([(.32, -.10), (.60, -.02), (.62, .10)]), fill=trait, width=e, joint='curve')
    r = .075; d.ellipse([*P([(.40 - r, -.84 - r)])[0], *P([(.40 + r, -.84 + r)])[0]], fill=trait); d.arc([*P([(.42, -.84)])[0], *P([(.78, -.58)])[0]], 20, 140, fill=trait, width=e)


def decalque(nom, im, w, h, loc, rot, emit=0):
    """Dessin PIL transparent (RGBA) collé sur un objet : gravure, feutre, autocollant."""
    o = image(nom, _garde(im, nom + '_' + str(abs(hash(im.tobytes())) % 99999)), w, h, loc, rot, **({"emit": emit} if emit else {})); m = o.data.materials[0].copy(); o.data.materials[0] = m; nt = m.node_tree; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha']); return o


def banc(x=0, y=YB, larg=1.95):
    bo, fe, ng = MP.matiere('planches', '#d07a3c', .45, (0, 90, 0)), uni('#2b3a6a', .4, .3), uni('#f2f5ff', .9); l = larg / 2
    for i in range(3): boite('ba_a', (x - l, y - .50 + .15 * i, .44), (x + l, y - .37 + .15 * i, .49), bo, .012)
    for i in range(3): boite('ba_d', (x - l, y - .02 + .02 * i, .62 + .17 * i), (x + l, y + .03 + .02 * i, .765 + .17 * i), bo, .012)
    for s in (-1, 1): X = x + s * (l - .16); boite('ba_p', (X - .035, y - .50, 0), (X + .035, y + .06, .44), fe, .01); tuyau('ba_m', [(X, y - .02, .44), (X, y + .10, 1.12)], .028, fe, 8); tuyau('ba_ac', [(X, y - .46, .48), (X, y - .48, .70), (X, y - .40, .74), (X, y, .74)], .024, fe, 8)
    boite('ba_n', (x - l, y - .0, 1.095), (x + l, y + .09, 1.145), ng, .03); im = Image.new('RGBA', (800, 340), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    dino(d, 400, 172, 130, '#f0b070', '#5a2a10', '#f0b070', 13); return decalque('ba_g', im, .54, .23, (x, y - .028, .865), (R90 - .10, 0, 0))


def carton(x, y, z, l=.5, p=.4, h=.36, rot=0.0, mot=None, ouvert=False, couche=0.0):
    """Carton de déménagement (scotch, mot au feutre) ; ouvert = rabats levés ; couche = basculé sur le côté (radians)."""
    m, f, s = uni('#d9a566', .85), uni('#b98244', .85), uni('#f0dcb0', .4); e = NT.lier(bpy.data.objects.new('carton', None)); L = [boite('ca', (-l / 2, -p / 2, 0), (l / 2, p / 2, h), m, .012)]
    if ouvert: L += [boite('ca_i', (-l / 2 + .02, -p / 2 + .02, h - .01), (l / 2 - .02, p / 2 - .02, h + .002), uni('#7a5028', .9), 0), boite('ca_r1', (-l / 2 - .13, -p / 2, h - .01), (-l / 2 + .01, p / 2, h + .01), f, .004, ('Y', 28)), boite('ca_r2', (l / 2 - .01, -p / 2, h - .01), (l / 2 + .13, p / 2, h + .01), f, .004, ('Y', -28))]
    else: L += [boite('ca_s', (-l / 2 - .002, -.035, h - .06), (l / 2 + .002, .035, h + .003), s, .002)]
    if mot:
        im = Image.new('RGBA', (600, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im); n = 170
        while d.textlength(mot, font=_font(n)) > 560: n -= 6
        d.text((300, 130), mot, font=_font(n), fill='#5a2a10', anchor='mm'); L.append(decalque('ca_t', im, l * .84, l * .36, (0, -p / 2 - .004, h * .48), (R90, 0, 0)))
    for o in L: o.parent = e
    e.location = (x, y, z); e.rotation_euler = (0, couche, rot); return [e] + L


def mallette(pos, fps=24, cles=((0, 1),), k=1.0):
    """Mallette noire vue de face, posée ; le couvercle s'ouvre vers le fond : liasses vertes, « UN MILLION » en or."""
    n, o, v, b = uni('#24243a', .35, .2), uni('#ffc62e', .25, .5), uni('#6fcf6a', .6), uni('#fff6d0', .7); L, W, H = .74, .46, .13; e = NT.lier(bpy.data.objects.new('mallette', None)); c = NT.lier(bpy.data.objects.new('couvercle', None)); c.parent = e; c.location = (0, W / 2, H)
    F = [boite('ml', (-L / 2, -W / 2, 0), (L / 2, W / 2, H), n, .025), boite('ml_i', (-L / 2 + .03, -W / 2 + .03, H - .02), (L / 2 - .03, W / 2 - .03, H + .004), uni('#7a1e34', .8), 0)] + [boite('ml_f', (s * .22 - .035, -W / 2 - .012, H - .06), (s * .22 + .035, -W / 2 + .01, H + .01), o, .005) for s in (-1, 1)] + [tuyau('ml_p', [(-.10, -W / 2 - .01, .06), (-.09, -W / 2 - .07, .06), (.09, -W / 2 - .07, .06), (.10, -W / 2 - .01, .06)], .013, o, 8)]
    r = np.random.default_rng(4)
    for i in range(5):
        for j in range(3): x, y, z = -.265 + .1325 * i, -.13 + .13 * j, H + .002; a = r.uniform(-.05, .05); q = boite('li', (-.060, -.056, 0), (.060, .056, .052 + r.uniform(0, .02)), v, .006); q.location = (x, y, z); q.rotation_euler.z = a; w = boite('li_b', (-.022, -.0575, .001), (.022, .0575, .078), b, .002); w.location = (x, y, z); w.rotation_euler.z = a; F += [q, w]
    for q in F: q.parent = e
    im = Image.new('RGB', (1000, 600), '#7a1e34'); d = ImageDraw.Draw(im); d.text((500, 180), 'UN', font=_font(210), fill='#ffd84a', stroke_width=12, stroke_fill='#3a0a1a', anchor='mm'); d.text((500, 400), 'MILLION €', font=_font(196), fill='#ffd84a', stroke_width=12, stroke_fill='#3a0a1a', anchor='mm')
    for q in (boite('co', (-L / 2, -W, 0), (L / 2, 0, .06), n, .025), image('co_t', _garde(im, 'million'), L - .07, W - .06, (0, -W / 2, -.004), (math.pi, 0, 0), emit=.35)): q.parent = c
    e.location = pos; e.scale = (k,) * 3
    for t, u in cles: c.rotation_euler.x = -math.radians(104) * u; c.keyframe_insert('rotation_euler', index=0, frame=1 + t * fps)
    return {'tout': e, 'couvercle': c, 'objets': F + list(c.children)}


def square(sc, fps=24, duree=10, neige=True):
    ng = uni('#f0f4ff', .9); da = MP.matiere('dalles', '#d6d2e6', .8); pi = MP.matiere('pierre', '#cfc0c8', .9); cr = uni('#ffffff', .6); r = np.random.default_rng(5)
    NT.relief('sol_neige', (-14, -6, 14, 4.6), 130, 70, lambda x, y: .03 * np.sin(x * 1.4) * np.cos(y * 1.3) + .10 * np.clip((np.abs(x) - 2.0) / 2, 0, 1) - .03, lambda x, y, *a: np.broadcast_to(NT.lin('#eaf0ff'), (*np.shape(x), 3))); boite('allee', (-1.7, -6, -.1), (1.7, 4.4, .012), da, 0)
    g = banc(); [boule('ba_t', (x, YB - .1, 0), q, ng, (1.6, .9, .35), 16) for x, q in ((-1.3, .22), (1.25, .26))]
    # trottoirs, rue, neige tassée
    boite('tr1', (-16, 4.4, -.1), (16, 4.9, .06), da, .02); boite('rue', (-16, 4.9, -.12), (16, 6.6, -.02), uni('#8088b8', .6), 0); [boite('rue_n', (a, y, -.03), (a + 2.6, y + .10, .01), ng, .04) for a in np.arange(-15, 15, 2.8) for y in (4.95, 6.42)]; boite('tr2', (-16, 6.6, -.1), (16, 7.5, .06), da, .02); boite('jard', (-16, 7.5, -.1), (16, 24, .05), ng, 0)
    # ta maison : jaune, volets bleus, porte rouge, portail blanc, cartons
    x, y = MX, MY; _maison(x, y, 3.7, 3.7, '#ffd36a', '#e8eeff', 5); boite('mp', (x - .40, y - .08, .05), (x + .40, y, 1.95), uni('#e8303a', .4), .02); boite('mp_c', (x - .48, y - .10, .05), (x + .48, y - .02, 2.05), cr, .02); boite('mp2', (x - .39, y - .13, .06), (x + .39, y - .07, 1.94), uni('#e8303a', .4), .02); boule('mp_b', (x + .29, y - .15, 1.0), .035, uni('#ffc62e', .3, .6), seg=12)
    boite('mp_t', (x - .75, y - .62, 2.18), (x + .75, y, 2.26), uni('#c8503a', .7), .02); boite('mp_tn', (x - .78, y - .66, 2.25), (x + .78, y, 2.36), ng, .05); boite('mp_s', (x - .6, y - .55, 0), (x + .6, y, .12), pi, .02)
    for s in (-1, 1):
        cylindre('po', (x + s * .78, 7.62, 0), .10, .10, 1.42, uni('#fff4e4', .7), 4, .01); boule('po_n', (x + s * .78, 7.62, 1.48), .15, ng, (1, 1, .7), 16)
        for i in range(9): a = x + s * (1.02 + .22 * i); boite('ba_r', (a - .06, 7.58, .06), (a + .06, 7.62, .92 + .05 * (i % 2)), cr, .015)
        boite('ba_h', (x + s * 1.9 - 1.0, 7.615, .66), (x + s * 1.9 + 1.0, 7.65, .74), cr, .01); boite('ba_h2', (x + s * 1.9 - 1.0, 7.615, .26), (x + s * 1.9 + 1.0, 7.65, .34), cr, .01)
    c = [q for a in (carton(x - 1.08, 7.30, .06, .62, .46, .46, .1, 'CUISINE'), carton(x - 1.06, 7.32, .52, .50, .40, .36, -.15, 'JOUETS'), carton(x + 1.08, 7.30, .06, .62, .46, .50, -.12, 'SALON')) for q in a]
    # voisins, sapins, lampadaires, collines
    [_maison(*q, i + 20) for i, q in enumerate(((-2.6, 9.0, 3.4, 3.4, '#8fc4ea', '#dfe8ff'), (-7.0, 9.4, 3.6, 3.8, '#f29a8a', '#dfe8ff'), (7.0, 9.2, 3.8, 3.5, '#9ad0a0', '#dfe8ff'), (11.4, 9.6, 3.6, 3.8, '#c8a8e0', '#dfe8ff')))]
    [NT.sapin(f'sap{i}', (a, b, 0), h, i, neige=True) for i, (a, b, h) in enumerate(((-2.9, 3.4, 2.8), (3.3, 3.2, 2.5), (-4.8, 2.4, 3.4), (5.2, 2.2, 3.2), (-.35, 9.3, 3.2), (4.75, 9.4, 3.0), (-4.9, 9.6, 3.4)))]
    fo = uni('#2b3a6a', .4, .3); [(cylindre('lp', (a, 4.65, 0), .05, .04, 2.9, fo, 16, .005), cylindre('lp_l', (a, 4.65, 2.9), .09, .16, .32, uni('#fff0c0', .4, 0, 1.6), 6, 0), cylindre('lp_t', (a, 4.65, 3.22), .21, .03, .15, fo, 6, .005), boule('lp_n', (a, 4.65, 3.33), .14, ng, (1.2, 1.2, .5), 14)) for a in (-1.75, 4.2)]
    [boule('col', (a, 34, -3), q, ng, (1.6, .6, .8), 40) for a, q in ((-16, 9), (-2, 7.5), (12, 8.5), (26, 9))]
    if neige: FAC.neige(sc, fps, duree, ((-4.5, 1.7, -.1), (6, 7.4, 5.4)), 240)
    return {'g': (-.52, 1.25, 0), 'c': (0, 1.25, 0), 'd': (.52, 1.25, 0), 'ag': (-.46, YB - .27, .02), 'ad': (.46, YB - .27, .02), 'trottoir': (0, 7.0, .06), 'pg': (MX - .46, 6.95, .06), 'pd': (MX + .46, 6.95, .06), 'maison': (MX, MY, 1.7), 'grave': (0, YB - .03, .865), 'cartons': c, 'grav': g}


def lumiere(sc):
    """Après-midi d'hiver : ciel bleu clair, soleil bas et doré."""
    NT.ciel(sc, 'jour'); vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = 0
    so = bpy.data.objects.new('soleil', bpy.data.lights.new('soleil', 'SUN')); sc.collection.objects.link(so); so.data.energy = 2.6; so.data.angle = .05; so.data.color = (1, .87, .68); so.rotation_euler = (math.radians(50), math.radians(12), math.radians(-32)); FAC._lampe('b_d', 60, 3.0, (1, .93, .86), (-.8, -2.6, 3.0), (56, 0, -12))


if __name__ == '__main__':   # contrôle : python decor_banc.py sortie_dir pct
    import sys
    from plans_toi import controle
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = square(sc); lumiere(sc); [cylindre('perso', P[k], .24, .17, 1.72, uni(c, .7), 24, .05) for k, c in (('pg', '#2f9e4a'), ('pd', '#2a2a34'), ('g', '#7a3fb8'))]
    controle(sc, sys.argv[1], int(sys.argv[2]), [('a_large', (0, -2.0, 1.6), (.2, 4, 1.5), 22), ('c_grave', (.1, .9, 1.05), (0, 2.0, .86), 30), ('d_portail', (MX, 3.9, 1.6), (MX, 7, 1.7), 23), ('e_maison', (-.6, .2, 1.7), (1.9, 8, 1.6), 30)])
