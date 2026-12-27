"""Le garage de Papa (27/12), Shorts ET longues :

    import decor_garage as DG
    P = DG.garage(sc)                  # voiture de profil, panneau d'outils, étagères, pneus, porte vers la maison
    DG.rayure(P['voiture'])            # une rayure rouge sur la portière (celle qui nous fait face)
    DG.velo_raye((1.0, 1.35, 0), .3)   # le vélo rouge, avec la peinture de la voiture restée sur le guidon
    DG.vase((0, 1.4, 0))               # le vase de Mamie, entier ; DG.vase_casse((0, 1.4, 0)) = en morceaux, fleurs par terre
    DG.frites(P['bocal'])              # des frites qui flottent dans l'aquarium (P = decor_appart.appart(…))
    DG.lumiere(sc)
On filme vers +Y. P['portiere'] : centre de la portière ; 'g', 'c', 'd' : places devant la voiture.
"""
import math, os

import bpy
import bmesh
import numpy as np

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_boulangerie import _panneau
from decor_hall_gare import image
from decor_maison_campagne import _obj, boite, cylindre, tuyau, uni
from decor_salon_noel import boule

ENCRE = '#2b2470'; R90 = math.pi / 2; X, Y, H = 2.95, 4.3, 2.95


def profil(nom, pts, y0, y1, m, bis=.06, seg=3):
    """Silhouette (x, z) épaissie de y0 à y1, arêtes rondes : carrosserie, vitre, fauteuil…"""
    bm = bmesh.new(); a = [bm.verts.new((x, y0, z)) for x, z in pts]; b = [bm.verts.new((x, y1, z)) for x, z in pts]; n = len(pts); bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bis: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bis, segments=seg, affect='EDGES', profile=.6)
    o = _obj(nom, bm, m, True); o.data.set_sharp_from_angle(angle=math.radians(38)); return o


def voiture(pos=(0, 2.05, 0), coul='#fff3dc', prof=1.55):
    """Petite voiture ronde vue de profil, l'avant à gauche. pos = milieu du côté qui nous fait face, au sol. Renvoie sa racine."""
    r = NT.lier(bpy.data.objects.new('voiture', None)); c, n, g, v = uni(coul, .22, .05), uni('#2a2440', .7), uni('#d8dcec', .25, .8), uni('#8fd0f0', .08, 0, .10); L = []
    L.append(profil('caisse', [(-1.90, .30), (-1.98, .50), (-1.94, .72), (-1.72, .86), (-1.02, .95), (1.42, .97), (1.84, .92), (1.96, .74), (1.96, .46), (1.88, .30)], 0, prof, c, .075, 4))
    L.append(profil('cabine', [(-1.04, .90), (-.60, 1.40), (-.42, 1.50), (.78, 1.52), (.98, 1.44), (1.46, .92)], .10, prof - .10, c, .06, 4))
    for k, q in enumerate(([(-.80, 1.00), (-.46, 1.39), (.08, 1.41), (.08, 1.00)], [(.20, 1.00), (.20, 1.41), (.76, 1.41), (1.14, 1.00)])): L.append(profil(f'vitre{k}', q, .088, .12, v, .010, 2)); L.append(tuyau('vitre_j', [(x, .092, z) for x, z in q + q[:1]], .012, n, 8))
    for x in (-1.22, 1.22):
        L += [cylindre('passage', (x, .02, .34), .41, .41, .05, n, 40, .01, (0, -1, 0)), cylindre('pneu_v', (x, .06, .33), .33, .33, .13, uni('#3a3450', .85), 40, .035, (0, -1, 0)), cylindre('jante', (x, -.06, .33), .21, .21, .03, g, 32, .01, (0, -1, 0)), cylindre('moyeu', (x, -.085, .33), .06, .06, .02, uni('#e8203a', .4), 20, .006, (0, -1, 0))]
        L += [cylindre('trou', (x + .135 * math.cos(a), -.088, .33 + .135 * math.sin(a)), .030, .030, .012, n, 14, 0, (0, -1, 0)) for a in np.linspace(0, 2 * math.pi, 6)[:-1]]
    j = lambda q: L.append(tuyau('joint', [(x, -.001, z) for x, z in q], .0065, uni('#8a7a90', .7), 6)); j([(-.86, .95), (-.84, .44), (-.78, .38), (.08, .38), (.14, .44), (.14, .96)]); j([(.14, .44), (.20, .38), (.74, .38), (.80, .46), (1.02, .84), (1.05, .96)])
    L += [boite('poignee_p', (-.10, -.028, .80), (.07, .0, .835), g, .012), boite('poignee_r', (.80, -.028, .80), (.96, .0, .835), g, .012), boite('bas', (-.80, -.018, .29), (.80, .02, .345), n, .012), boite('pare_av', (-2.05, -.03, .30), (-1.84, prof + .03, .43), g, .04), boite('pare_ar', (1.86, -.03, .30), (2.05, prof + .03, .43), g, .04)]
    L += [boule('phare', (-1.86, .10, .68), .12, uni('#fff0b0', .2, 0, 1.2), (.75, .9, 1), 22), boule('feu', (1.91, .10, .74), .09, uni('#ff3a3a', .3, 0, .6), (.6, .9, 1.2), 18), boule('retro', (-.74, -.07, 1.02), .085, c, (.75, .8, .75), 20), boule('volant', (-.42, .5, 1.02), .10, n, (.2, 1, 1), 16)]
    for o in L: o.parent = r
    r.location = pos; return r


def rayure(v, x0=-.70, x1=.06, z=.63, coul='#e8102a'):
    """Des traits rouges parallèles, comme un guidon qui frotte, sur la portière avant. Renvoie les objets (à cacher ou montrer)."""
    m = uni(coul, .5, 0, .12); r = np.random.default_rng(3); L = []
    for k, (dz, a, b, e) in enumerate(((0, 0, 1, .013), (.030, .08, .90, .008), (-.028, .14, .97, .009), (.056, .30, .78, .005), (-.052, .40, .88, .005), (.014, .55, 1.06, .006))):
        q = np.linspace(a, b, 22); L.append(tuyau('rayure', [(x0 + (x1 - x0) * u, .002, z + dz + .10 * u + r.uniform(-.004, .004)) for u in q], e, m, 8))
    for o in L: o.parent = v
    return L


def velo_raye(pos, rot=0.0, k=.92, creme='#fff3dc'):
    """Le vélo rouge : la peinture claire de la voiture est restée sur la poignée et le guidon."""
    import decor_papi as DP
    r = DP.velo(pos, rot, k); c = uni(creme, .5, 0, .1); L = [tuyau('trace', [(.16, -.20, .74), (.19, -.15, .73), (.215, -.11, .721)], .0175, c, 10), boule('trace_p', (.15, -.245, .74), .030, c, (.85, .9, .85), 14)] + [tuyau('trace_g', [(x, -.012, z), (x + d, -.012, z + .003)], .0165, c, 10) for x, z, d in ((-.06, .546, .09), (.08, .554, .11))]
    for o in L: o.parent = r
    return r


def _vase_tour(m):   # profil (rayon, hauteur) tourné
    return [(.075, 0), (.10, .03), (.135, .12), (.140, .20), (.105, .30), (.060, .36), (.058, .40), (.085, .43)]


def vase(pos=(0, 1.4, 0), k=1.0, fleurs=True):
    p = _vase_tour(None); m = uni('#4a8af0', .15); b = uni('#ffffff', .3); L = [cylindre('vase', (0, 0, z0), a, c, z1 - z0 + .001, m, 32) for (a, z0), (c, z1) in zip(p, p[1:])] + [cylindre('vase_b', (0, 0, .155), .1405, .1425, .03, b, 32)]
    if fleurs: L += _bouquet((0, 0, .43))
    r = NT.lier(bpy.data.objects.new('vase', None))
    for o in L: o.parent = r
    r.location = pos; r.scale = (k, k, k); return r


def _bouquet(p, couche=False):
    L = []
    for i, (a, h, c) in enumerate(((-.5, .24, '#ff6fa0'), (0, .30, '#ffd23a'), (.5, .24, '#ff8a4a'), (-.2, .18, '#ffffff'), (.25, .19, '#ff6fa0'))):
        q = (p[0] + math.sin(a) * h, p[1] - .02 * (i % 2), p[2] + math.cos(a) * h); L += [tuyau('tige', [p, q], .008, uni('#3f9a4a', .8), 6), boule('coeur_f', (q[0], q[1] - .03, q[2]), .024, uni('#ffe49a', .6), seg=12)] + [boule('petale', (q[0] + .042 * math.cos(b), q[1], q[2] + .042 * math.sin(b)), .030, uni(c, .7), (1, .5, 1), 12) for b in np.linspace(0, 2 * math.pi, 7)[:-1]]
    return L


def vase_casse(pos=(0, 1.4, 0), k=1.25):
    """Le vase en morceaux : fond debout, éclats bleus, flaque, fleurs tombées."""
    r = NT.lier(bpy.data.objects.new('vase_casse', None)); m, b, e = uni('#4a8af0', .15), uni('#eaf2ff', .4), uni('#a8dcff', .05, 0, .12); g = np.random.default_rng(9); L = [cylindre('flaque', (.03, 0, .002), .25, .25, .005, e, 40, .002), cylindre('flaque2', (.22, -.06, .002), .12, .12, .0055, e, 30, .002), cylindre('fond', (0, .02, .006), .085, .14, .11, m, 9), cylindre('fond_i', (0, .02, .118), .125, .125, .004, b, 9)]
    for i in range(17):
        a, d, t = g.uniform(0, 6.28), g.uniform(.16, .36), g.uniform(.035, .085); bm = bmesh.new(); q = [(t * math.cos(u) * g.uniform(.6, 1.2), t * math.sin(u) * g.uniform(.6, 1.2)) for u in (0, 1.9, 3.8)]; lo = [bm.verts.new((*p, 0)) for p in q]; hi = [bm.verts.new((*p, .014)) for p in q]; bm.faces.new(lo[::-1]); bm.faces.new(hi); [bm.faces.new((lo[j], lo[(j + 1) % 3], hi[(j + 1) % 3], hi[j])) for j in range(3)]
        o = _obj('eclat', bm, m if i % 3 else b); o.location = (d * math.cos(a), d * .62 * math.sin(a), .012 + .02 * (i % 3)); o.rotation_euler = (g.uniform(-.7, .7), g.uniform(-.7, .7), a); L.append(o)
    f = NT.lier(bpy.data.objects.new('fleurs', None))
    for o in _bouquet((0, 0, 0)): o.parent = f
    f.location = (.06, -.10, .06); f.rotation_euler = (math.radians(12), math.radians(78), .25); L.append(f)
    for o in L: o.parent = r
    r.location = pos; r.scale = (k, k, k); return r


def frites(c, r=.17):
    """Frites plantées et flottantes dans le bocal ; c = centre du bocal."""
    m, g = uni('#ffc81e', .5, 0, .25), np.random.default_rng(2); L = []
    for i in range(13):
        a, d = g.uniform(0, 6.28), g.uniform(.0, .085); x, y, z = c[0] + d * math.cos(a), c[1] - .02 + d * .7 * math.sin(a), c[2] + (.10 if i < 8 else -.05) + g.uniform(-.02, .05); o = boite('frite', (-.013, -.013, -.075), (.013, .013, .075), m, .005); o.location = (x, y, z); o.rotation_euler = (g.uniform(-.5, .5), g.uniform(-.8, .8), g.uniform(0, 3)); L.append(o)
    return L


def garage(sc, coul='#fff3dc', enseigne=False):
    """enseigne=True : « GARAGE DE PAPA » au-dessus des outils (format large ; en 9:16 un chiffre passerait devant)."""
    mur, bo = MP.matiere('crepi', '#6fc0b8', .8, varie=.08), MP.matiere('planches', '#c8803f', .45, (0, 90, 0)); cr, me = uni('#fff4de', .5), uni('#8a90b0', .4, .4)
    boite('sol', (-X, -4, -.1), (X, Y, 0), MP.matiere('crepi', '#b4b0c4', .8, varie=.10), 0); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mur, 0); [boite('mur_c', (s * X - .1, -4, 0), (s * X + .1, Y, H), mur, 0) for s in (-1, 1)]; boite('plaf', (-X, -4, H), (X, Y, H + .1), uni('#ffe6c8', .9, 0, .25), 0)
    boite('soub', (-X, Y - .03, 0), (X, Y, 1.0), uni('#4a9a98', .7), .01); boite('cim', (-X, Y - .05, 1.0), (X, Y, 1.06), cr, .01); [boite('poutre', (-X, y, H - .14), (X, y + .15, H + .01), bo, .02) for y in (.2, 2.0, 3.6)]
    [boite('bande', (-2.2, y, .001), (2.2, y + .09, .006), uni('#ffd23a', .8), 0) for y in (1.62, 3.95)]
    # panneau d'outils
    boite('pan', (-1.25, Y - .05, 1.62), (.95, Y - .01, 2.42), uni('#ffd98a', .8), .015); ou, ro, bl = uni('#d0d6e8', .25, .7), uni('#e8503a', .5), uni('#3f7ac8', .5); y = Y - .09
    for i, x in enumerate((-1.05, -.86, -.67)): boite('cle_m', (x - .018, y, 1.76), (x + .018, y + .02, 2.08 + .06 * i), ou, .006); [cylindre('cle_t', (x, y + .02, z), .045, .045, .022, ou, 16, .004, (0, -1, 0)) for z in (1.76, 2.08 + .06 * i)]
    boite('mart_m', (-.42, y, 1.74), (-.38, y + .03, 2.14), bo, .008); boite('mart_t', (-.51, y - .01, 2.12), (-.29, y + .05, 2.21), ou, .012)
    for x, m in ((-.12, ro), (.04, bl), (.20, uni('#4aa050', .5))): cylindre('tourn', (x, y, 2.04), .028, .034, .18, m, 14, .006); cylindre('tourn_t', (x, y, 1.78), .009, .009, .27, ou, 10)
    boite('scie_m', (.42, y, 2.06), (.58, y + .03, 2.24), ro, .02); profil('scie', [(.40, 2.08), (.52, 2.08), (.74, 1.72), (.68, 1.70)], y, y + .012, ou, 0)
    # étagère, cartons, pots de peinture, pneus
    boite('etag', (1.15, Y - .42, 1.78), (2.80, Y, 1.83), bo, .012); boite('etag2', (1.15, Y - .42, 2.36), (2.80, Y, 2.41), bo, .012)
    for x, c in ((1.34, '#ff5a6e'), (1.62, '#4fb4ff'), (1.90, '#ffc62e')): cylindre('pot_p', (x, Y - .2, 1.83), .10, .10, .20, uni('#e8ecf6', .3, .4), 24, .008); cylindre('pot_c', (x, Y - .2, 1.90), .102, .102, .07, uni(c, .6), 24); cylindre('pot_h', (x, Y - .2, 2.03), .09, .09, .008, uni(c, .4), 24)
    [boite('carton', (x, Y - .36, z), (x + w, Y - .04, z + h), uni(c, .85), .012) for x, z, w, h, c in ((2.12, 1.83, .56, .34, '#d8a060'), (1.25, 2.41, .60, .30, '#e0ac70'), (1.98, 2.41, .46, .24, '#c8904f'))]
    for i in range(3): cylindre('pneu_s', (-2.35, 3.55, .02 + .21 * i), .36, .36, .19, uni('#3a3450', .85), 36, .05); cylindre('pneu_t', (-2.35, 3.55, .205 + .21 * i), .17, .17, .008, uni('#1f1a34', .9), 28)
    enseigne and image('nom', _panneau(['GARAGE DE PAPA'], 'garage_papa', '#e8503a', '#ffffff', 1200, 220, 118), 1.55, .285, (-.15, Y - .012, 2.62), (R90, 0, 0), emit=.12)
    [(boite('neon', (x - .55, 1.55, H - .10), (x + .55, 1.67, H - .04), uni('#fff8e8', .4, 0, 4), .02)) for x in (-1.0, 1.0)]
    v = voiture((.10, 2.10, 0), coul); L = FAC._lampe
    L('ga_haut', 130, 3.0, (1, .93, .80), (0, 1.0, 2.75)); L('ga_dev', 150, 3.2, (1, .95, .88), (-.7, -2.5, 2.6), (56, 0, -12)); L('ga_fond', 40, 1.8, (.95, .95, 1), (0, 3.5, 2.7))
    return {'voiture': v, 'portiere': (-.22, 2.10, .66), 'g': (-.52, 1.15, 0), 'c': (0, 1.2, 0), 'd': (.52, 1.10, 0)}


def lumiere(sc): FAC.lumiere(sc)


if __name__ == '__main__':   # contrôle : python decor_garage.py sortie_dir [pct]
    import sys
    from mathutils import Vector
    import decor_appart as DA
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for q in ('garage', 'appart'):
        bpy.ops.wm.read_factory_settings(use_empty=True); import decor_maison_campagne as M_; M_._U.clear(); sc = bpy.context.scene
        if q == 'garage': P = garage(sc); rayure(P['voiture']); velo_raye((1.02, 1.42, 0), .25); V = (('large', (0, -1.9, 1.5), (0, 2, 1.25), 24), ('porte', (-.2, .75, .95), (-.25, 2.1, .66), 28), ('velo', (1.0, .15, 1.0), (1.05, 1.42, .55), 28))
        else: P = DA.appart(sc, None, False); vase_casse((0, 1.15, 0)); frites(P['bocal']); b = P['bocal']; V = (('vase', (0, -.35, 1.0), (0, 1.15, .1), 28), ('salon', (0, -1.7, 1.5), (0, 2, 1.1), 24), ('bocal', (b[0], b[1] - .95, 1.16), (b[0], b[1], 1.03), 28))
        lumiere(sc); r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[2]) if len(sys.argv) > 2 else 45; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
        for n, p, v, l in V:
            ca = bpy.data.objects.new(n, bpy.data.cameras.new(n)); sc.collection.objects.link(ca); ca.location = p; ca.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); ca.data.lens = l; ca.data.sensor_fit = 'HORIZONTAL'; ca.data.sensor_width = 24; sc.camera = ca; r.filepath = f'{out}/{n}.jpg'; bpy.ops.render.render(write_still=True)
