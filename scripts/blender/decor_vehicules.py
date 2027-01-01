"""Véhicules façon TOI (28/12) : formes rondes, couleurs franches, assez détaillés pour un gros plan.

    import decor_vehicules as VE
    v = VE.voiture((x, y, 0), cap=0, genre='gendarme' | 'maire' | 'ville' | 'verte')      # l'avant regarde vers +X quand cap = 0
    r = VE.remorque((x, y, 0), cap=0, bache=True) ; c = VE.camion((x, y, 0), phares=True) ; b = VE.bus((x, y, 0)) ; k = VE.velo((x, y, 0))
Chaque véhicule est un objet vide (v.location, v.rotation_euler) : on l'anime, tout suit. Les roues sont dans v['roues'] (rouler(v, …) les fait tourner).
"""
import math

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import decor_fac as FAC
import nature_toi as NT
from decor_hall_gare import image
from decor_maison_campagne import boite, cylindre, tuyau, uni
from decor_salon_noel import boule
from decor_village import affiche, groupe, noms, quad

R90 = math.pi / 2


def coque(nom, profil, larg, m, bis=.09, pince=.0):
    """Carrosserie : profil (x, z) fermé, extrudé sur la largeur, bords arrondis. pince = rétrécit le haut (0,1 = 10 %)."""
    bm = bmesh.new(); zs = [p[1] for p in profil]; z0, z1 = min(zs), max(zs); V = [[bm.verts.new((x, s * larg / 2 * (1 - pince * (z - z0) / (z1 - z0)), z)) for x, z in profil] for s in (-1, 1)]; n = len(profil)
    bm.faces.new(V[0]); bm.faces.new(list(reversed(V[1]))); [bm.faces.new((V[0][i], V[1][i], V[1][(i + 1) % n], V[0][(i + 1) % n])) for i in range(n)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bis: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.y - e.verts[1].co.y) < larg * .5], offset=bis, segments=3, affect='EDGES', profile=.6)
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(32)); return NT.lier(bpy.data.objects.new(nom, me))


def roue(x, y, r, ep=.20, jante='#dfe4ee'):
    """Pneu, flanc, jante à cinq branches ; l'objet rendu tourne autour de son moyeu."""
    p = uni('#2c2a3a', .85); av = noms(); cylindre('ro_p', (0, -ep / 2, 0), r, r, ep, p, 36, .03, (0, 1, 0)); j = uni(jante, .3, .4)
    for s in (-1, 1):
        cylindre('ro_j', (0, s * ep / 2, 0), r * .66, r * .60, .015, j, 28, .004, (0, s, 0)); cylindre('ro_m', (0, s * (ep / 2 + .012), 0), r * .16, r * .12, .02, uni('#8a94a8', .4, .4), 16, .004, (0, s, 0)); [cylindre('ro_t', (r * .40 * math.cos(a), s * (ep / 2 + .010), r * .40 * math.sin(a)), r * .13, r * .13, .008, uni('#4a4a60', .7), 14, 0, (0, s, 0)) for a in np.arange(.3, 6.2, 2 * math.pi / 5)]
    o = groupe('roue', av, (x, y, r)); return o


def rouler(v, cles, fps):
    """cles = [(t, distance parcourue en m), …] : fait tourner toutes les roues comme il faut."""
    for o in v['obj_roues']:
        r = o.location.z
        for t, d in cles: o.rotation_euler.y = d / r; o.keyframe_insert('rotation_euler', frame=int(round(t * fps)) + 1)


class Vehicule(dict):
    """Objet vide + ses roues et pièces mobiles."""
    def __getattr__(self, k): return self[k]


def _finir(nom, av, roues, pos, cap, **k):
    o = groupe(nom, av, pos, cap); return Vehicule(o=o, obj_roues=roues, **k)


def _vitre(P, m): return quad('vh_v', P, m)


def voiture(pos=(0, 0, 0), cap=0, genre='maire', nom=None, phares=False):
    """Berline ronde. gendarme : bleue, bande blanche, gyrophare ; maire : bordeaux, élégante ; conducteur visible (place = siège)."""
    c, c2 = {'gendarme': ('#2f4fb0', '#f4f7ff'), 'maire': ('#a82a48', '#f0d8a8'), 'ville': ('#e8503a', '#fff6e2'), 'verte': ('#8fcf8a', '#fff6e2'), 'bleue': ('#5aa8e8', '#fff6e2'), 'jaune': ('#ffc62e', '#fff6e2')}[genre]; av = noms(); ca = uni(c, .25, .1); no = uni('#2b2b40', .5); gr = uni('#c8d0e0', .25, .7); ve = uni('#a8dcf4', .08, 0, .22); W = 1.72
    coque('vh_b', [(-2.05, .34), (2.02, .34), (2.12, .52), (2.08, .80), (1.75, .92), (.95, 1.00), (-1.62, 1.02), (-2.06, .94), (-2.14, .62)], W, ca, .10)
    quoi = [(-1.42, .98), (1.00, .98), (.42, 1.52), (-.92, 1.54)]; mo = uni(c, .25, .1); L = W - .16
    for s in (-1, 1):   # montants, vitres latérales ouvertes sur l'intérieur
        y = s * (L / 2); [tuyau('vh_mo', p, .035, mo, 8) for p in ([(1.0, y, .99), (.42, y * .90, 1.50)], [(-1.42, y, .99), (-.92, y * .90, 1.52)], [(-.25, y, .99), (-.25, y * .90, 1.53)])]
    coque('vh_t', [(-1.00, 1.50), (.46, 1.49), (.36, 1.57), (-.86, 1.59)], L * .93, ca, .03)
    _vitre([(1.02, -L / 2 + .06, 1.0), (1.02, L / 2 - .06, 1.0), (.45, L * .43, 1.49), (.45, -L * .43, 1.49)], verre()); _vitre([(-1.43, -L / 2 + .06, 1.0), (-1.43, L / 2 - .06, 1.0), (-.93, L * .43, 1.50), (-.93, -L * .43, 1.50)], verre())
    boite('vh_so', (-1.5, -L / 2 + .05, .60), (1.0, L / 2 - .05, .66), no, .01); si = uni('#7a5a48' if genre != 'gendarme' else '#3a4468', .8)
    for y in (-.40, .40):
        for x in (-.12, -.98): boite('vh_si', (x - .24, y - .27, .62), (x + .26, y + .27, .84), si, .05); boite('vh_do', (x - .34, y - .27, .72), (x - .18, y + .27, 1.32), si, .06)
    boite('vh_tb', (.62, -L / 2 + .08, .86), (.98, L / 2 - .08, 1.04), no, .04); vol = cylindre('vh_vo', (.50, .40, 1.02), .17, .17, .025, no, 28, .01, (-.8, 0, .45)); cylindre('vh_vo2', (.49, .40, 1.03), .12, .12, .03, uni('#5a5a78', .6), 24, .005, (-.8, 0, .45))
    ro = [roue(x, y, .36, .22, '#f0f2f8' if genre == 'gendarme' else '#c8a860') for x in (1.32, -1.32) for y in (-W / 2 + .06, W / 2 - .06)]; [cylindre('vh_ar', (x, s * (W / 2 - .02), .40), .45, .45, .05, no, 32, 0, (0, s, 0)) for x in (1.32, -1.32) for s in (-1, 1)]
    bl, rg = uni('#fff6d0', .2, 0, 9 if phares else .8), uni('#ff3a3a', .3, 0, 4 if phares else .5)
    for s in (-1, 1):
        boule('vh_ph', (2.06, s * .60, .72), .15, bl, (.45, 1, .9), 18); boite('vh_fr', (-2.15, s * .60 - .20, .66), (-2.08, s * .60 + .20, .84), rg, .02); boule('vh_re', (.78, s * (W / 2 + .06), 1.06), .09, ca, (.7, 1, .8), 12); boite('vh_po', (.05, s * (W / 2 + .005) - .01, .82), (.24, s * (W / 2 + .005) + .02, .86), gr, .006)
        if phares: q = FAC._lampe('vh_l', phares if phares is not True else 160, .12, (1, .88, .62), (2.2, s * .6, .74), (0, -84, 0)); q.data.spread = math.radians(70)
    boite('vh_cal', (2.08, -.38, .50), (2.15, .38, .66), gr, .02); [boite('vh_ca2', (2.14, -.34 + .12 * i, .52), (2.16, -.31 + .12 * i, .64), no, 0) for i in range(6)]; [boite('vh_pc', (x, -W / 2 + .03, .34), (x + .10, W / 2 - .03, .46), gr, .03) for x in (2.05, -2.16)]
    p = affiche('plaque_' + genre, [({'gendarme': 'GENDARMERIE', 'maire': 'MAIRE 1'}.get(genre, 'AB 123 CD'), 88, 60)], 520, 120, '#ffffff', '#22308a', '#22308a'); image('vh_pl', p, .46, .106, (2.165, 0, .43), (R90, 0, R90), emit=.2); image('vh_pl2', p, .46, .106, (-2.17, 0, .56), (R90, 0, -R90), emit=.2)
    gy = []
    if genre == 'gendarme':
        for s in (-1, 1): boite('vh_ba', (-1.9, s * (W / 2 + .006) - .004, .66), (1.75, s * (W / 2 + .006) + .004, .80), uni(c2, .4), 0); image('vh_ge', affiche('gendarmerie', [('GENDARMERIE', 120, 70)], 900, 140, '#ffffff', '#22308a'), 1.25, .194, (-.30, s * (W / 2 + .014), .73), (R90, 0, 0 if s < 0 else math.pi), emit=.2)
        boite('vh_gb', (-.36, -.42, 1.59), (-.16, .42, 1.63), gr, .01); gy = [boule('vh_gy', (-.26, s * .28, 1.67), .09, uni('#3a7aff', .15, 0, 1.4), (1, 1.3, .8), 16) for s in (-1, 1)]
    else: [boite('vh_ba', (-1.95, s * (W / 2 + .004) - .004, .60), (1.95, s * (W / 2 + .004) + .004, .64), uni(c2, .4), 0) for s in (-1, 1)]; cylindre('vh_at', (-2.18, 0, .36), .035, .035, .16, no, 12, .005, (-1, 0, 0))
    return _finir(nom or 'voiture_' + genre, av, ro, pos, cap, siege=(-.10, .40, .46), gyro=gy, volant=vol)


_VERRE = []


def verre():
    """Verre fin : presque transparent, un léger reflet bleu ; on voit toujours qui conduit."""
    if _VERRE:
        try: _VERRE[0].name; return _VERRE[0]
        except ReferenceError: _VERRE.clear()
    m = bpy.data.materials.new('verre_fin'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.90, .97, 1, 1); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (.7, .9, 1, 1); e.inputs[1].default_value = .7; x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .10; o = N.new('ShaderNodeOutputMaterial'); L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); _VERRE.append(m); return m


def remorque(pos=(0, 0, 0), cap=0, bache=True, nom='remorque'):
    """Remorque à deux roues, caisse en bois, bâche verte bombée (piece mobile v['bache']) ; l'attelage est en +X."""
    av = noms(); bo = NT and __import__('matieres_peintes').matiere('planches', '#b8783a', .5); fe = uni('#4a5068', .4, .5); [boite('re_c', a, b, bo, .012) for a, b in (((-1.3, -.75, .52), (1.1, .75, .60)), ((-1.3, -.78, .55), (1.1, -.72, 1.05)), ((-1.3, .72, .55), (1.1, .78, 1.05)), ((-1.34, -.78, .55), (-1.28, .78, 1.05)), ((1.06, -.78, .55), (1.12, .78, 1.05)))]
    [boite('re_m', (x - .03, s * .80 - .02, .50), (x + .03, s * .80 + .02, 1.08), fe, .005) for x in (-1.2, -.1, 1.0) for s in (-1, 1)]; [tuyau('re_f', [(1.1, s * .5, .55), (1.95, 0, .42)], .04, fe, 8) for s in (-1, 1)]; cylindre('re_at', (1.95, 0, .36), .06, .06, .12, fe, 14, .01); ro = [roue(-.15, s * .90, .32, .18) for s in (-1, 1)]; [boite('re_gb', (-.56, s * .90 - .13, .66), (.26, s * .90 + .13, .70), fe, .02) for s in (-1, 1)]; [boite('re_fe', (-1.36, s * .62 - .08, .62), (-1.33, s * .62 + .08, .72), uni('#ff3a3a', .3, 0, .8), .01) for s in (-1, 1)]
    ba = None
    if bache:
        n, k = 24, 14; V = []; g = np.random.default_rng(3)
        for i in range(n + 1):
            for j in range(k + 1): u, v = i / n, j / k; x = -1.38 + 2.56 * u; b = math.sin(math.pi * v) ** .55 * (math.sin(math.pi * u) ** .4 * .22 + .20) * (1 + .10 * math.sin(u * 17 + v * 5)); V.append((x, -.84 + 1.68 * v, .92 + b + .015 * g.random()))
        me = bpy.data.meshes.new('re_ba'); me.from_pydata(V, [], [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)]); me.materials.append(uni('#3f8a5a', .75)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); ba = NT.lier(bpy.data.objects.new('re_ba', me)); [tuyau('re_co', [(x, -.85, .90), (x, -.5, 1.24), (x, 0, 1.36), (x, .5, 1.24), (x, .85, .90)], .012, uni('#ffd23a', .6), 6) for x in (-.8, 0, .7)]
    return _finir(nom, av, ro, pos, cap, bache=ba)


def camion(pos=(0, 0, 0), cap=0, phares=False, porte=0, nom='camion', longueur=9.0, texte='DIDIER TRANSPORTS', cabine='#2f6fd0'):
    """Trente-huit tonnes : cabine haute orange et bleue, longue remorque. porte = angle d'ouverture de la portière du conducteur (degrés). L'avant regarde +X."""
    av = noms(); ca, bl, no, gr = uni(cabine, .25, .1), uni('#f4f7ff', .4), uni('#2b2b40', .5), uni('#c8d0e0', .22, .7); W = 2.44
    coque('ca_c', [(-1.0, .62), (1.06, .62), (1.14, .9), (1.12, 1.62), (.96, 2.86), (.70, 3.14), (-1.0, 3.20)], W, ca, .09); boite('ca_int', (-.9, -W / 2 + .10, 1.30), (1.04, W / 2 - .10, 1.34), no, 0)
    coque('ca_de', [(-1.0, 3.18), (.62, 3.16), (.30, 3.52), (-1.0, 3.72)], W - .3, uni('#ff8a2a', .3), .08)
    pb = [(1.145, -W / 2 + .16, 1.74), (1.145, W / 2 - .16, 1.74), (1.00, W / 2 - .22, 2.72), (1.00, -W / 2 + .22, 2.72)]; quad('ca_pb', pb, uni('#22345a', .08, .1, .10 if not phares else .02)); quad('ca_pr', [(1.153, -W / 2 + .3, 1.80), (1.153, -W / 2 + .7, 1.80), (1.01, -W / 2 + 1.05, 2.68), (1.01, -W / 2 + .75, 2.68)], uni('#5a80b8', .1, 0, .2))
    [tuyau('ca_eg', [(1.16, y, 1.74), (1.13, y + .34, 2.10)], .014, no, 6) for y in (-.7, .2)]; boite('ca_vi', (.72, -W / 2 + .06, 2.86), (1.16, W / 2 - .06, 2.94), uni('#ff8a2a', .3), .03); [boule('ca_fv', (1.10, y, 2.98), .05, uni('#ffb02e', .2, 0, 3 if phares else .8), (1, 1.4, .8), 12) for y in (-.8, -.4, 0, .4, .8)]
    boite('ca_ca', (1.10, -W / 2 + .30, .96), (1.17, W / 2 - .30, 1.56), gr, .04); [boite('ca_cb', (1.165, -W / 2 + .36, 1.02 + .10 * i), (1.185, W / 2 - .36, 1.06 + .10 * i), no, .004) for i in range(5)]; boite('ca_pc', (1.02, -W / 2 - .02, .42), (1.30, W / 2 + .02, .84), uni('#f4f7ff', .3), .06)
    li = uni('#fff6d0', .2, 0, 14 if phares else .8)
    for s in (-1, 1):
        cylindre('ca_ph', (1.29, s * .86, .64), .17, .17, .05, li, 28, .01, (1, 0, 0)); cylindre('ca_ph2', (1.28, s * .86, .64), .20, .20, .03, gr, 28, .005, (1, 0, 0)); cylindre('ca_p3', (1.17, s * .98, 1.18), .10, .10, .04, li, 20, .005, (1, 0, 0)); tuyau('ca_rb', [(.95, s * W / 2, 2.62), (1.12, s * (W / 2 + .26), 2.58)], .02, no, 6); boite('ca_re', (1.04, s * (W / 2 + .26) - .14, 1.95), (1.14, s * (W / 2 + .26) + .14, 2.60), no, .04)
        if phares: q = FAC._lampe('ca_l', phares if phares is not True else 320, .2, (1, .90, .68), (1.4, s * .86, .66), (0, -87, 0)); q.data.spread = math.radians(60)
    # portière du conducteur, côté -Y : charnière à l'avant
    a2 = noms(); y = -W / 2 - .02; boite('po_b', (-.62, y - .06, .98), (.56, y, 1.78), ca, .04); [tuyau('po_m', p, .035, ca, 8) for p in ([(-.60, y - .03, 1.76), (-.58, y - .03, 2.72), (.36, y - .03, 2.72), (.54, y - .03, 1.76)],)]; quad('po_v', [(-.56, y - .03, 1.78), (.50, y - .03, 1.78), (.34, y - .03, 2.70), (-.55, y - .03, 2.70)], verre()); boite('po_p', (-.52, y - .085, 1.52), (-.30, y - .055, 1.57), gr, .008); po = groupe('portiere', a2, (0, 0, 0)); M = Matrix.Translation((.56, y, 0)); [setattr(o, 'matrix_parent_inverse', M.inverted()) for o in po.children]; po.location = (.56, y, 0); po.rotation_euler.z = math.radians(porte)
    boite('ca_tr', (-.60, y + .005, 1.00), (.52, y + .03, 2.70), uni('#3a3650', .9), 0) if porte else None; [boite('ca_si', a, b, uni('#6a4a8a', .8), .05) for a, b in (((-.46, y - .03, 1.34), (.12, y + .02, 1.62)), ((-.50, y - .03, 1.52), (-.28, y + .02, 2.34)))] if porte else None; [boite('ca_ma', (-.5, y - .10 - .05 * (1 - i), .46 + .30 * i), (.40, y + .1, .52 + .30 * i), gr, .01) for i in range(2)]
    x1 = -1.35; x0 = x1 - longueur; boite('ca_ch', (x0 + .3, -.6, .72), (.6, .6, .96), no, .02); boite('ca_rm', (x0, -W / 2, 1.12), (x1, W / 2, 3.86), bl, .05); [boite('ca_ra', (x0 + .02, s * (W / 2 + .004) - .004, 1.22), (x1 - .02, s * (W / 2 + .004) + .004, 1.50), uni('#ff8a2a', .4), 0) for s in (-1, 1)]; p = affiche('camion_' + texte[:6], [(texte, 150, 110)], 1700, 220, '#f4f7ff', cabine); [image('ca_no', p, 6.2, .80, ((x0 + x1) / 2, s * (W / 2 + .012), 2.6), (R90, 0, 0 if s < 0 else math.pi), emit=.15) for s in (-1, 1)]; [boite('ca_ne', (x, s * W / 2 - .02, 1.12), (x + .05, s * W / 2 + .02, 3.84), gr, .004) for x in (x0 + .02, x1 - .08) for s in (-1, 1)]
    ro = [roue(x, s * (W / 2 - .18), .50, .32) for x in (.42, -2.2) for s in (-1, 1)] + [roue(x0 + d, s * (W / 2 - .18), .50, .32) for d in (1.2, 2.3, 3.4) for s in (-1, 1)]; [boite('ca_gb', (-.12, s * (W / 2 - .16) - .18, 1.04), (.96, s * (W / 2 - .16) + .18, 1.10), no, .02) for s in (-1, 1)]; cylindre('ca_ec', (-1.14, .95, .9), .07, .07, 2.7, gr, 16, .01); cylindre('ca_rs', (-.72, -W / 2 + .30, .62), .28, .28, .85, gr, 24, .03, (-1, 0, 0))
    return _finir(nom, av, ro, pos, cap, portiere=po, siege=(.05, -.62, 1.34), toit=(-5.5, 0, 3.88))


def bus(pos=(0, 0, 0), cap=0, nom='bus', porte=True):
    """Petit car de campagne, vert et crème, grandes vitres. L'avant regarde +X, la porte est côté -Y."""
    av = noms(); a, b, no, gr = uni('#3fa87a', .3, .05), uni('#fff6e2', .35), uni('#2b2b40', .5), uni('#c8d0e0', .22, .7); W, L = 2.3, 7.2; coque('bu_b', [(-L / 2, .42), (L / 2 - .1, .42), (L / 2 + .05, .8), (L / 2 + .02, 1.36), (-L / 2, 1.36)], W, a, .08); coque('bu_h', [(-L / 2, 2.36), (L / 2 - .28, 2.36), (L / 2 - .45, 2.76), (-L / 2 + .1, 2.80)], W - .06, b, .10)
    vi = uni('#8fd0ee', .08, 0, .30); quad('bu_pb', [(L / 2 - .02, -W / 2 + .14, 1.40), (L / 2 - .02, W / 2 - .14, 1.40), (L / 2 - .27, W / 2 - .2, 2.36), (L / 2 - .27, -W / 2 + .2, 2.36)], vi); boite('bu_ar', (-L / 2 + .02, -W / 2 + .14, 1.36), (-L / 2 + .06, W / 2 - .14, 2.38), vi, 0)
    for s in (-1, 1):
        boite('bu_v', (-L / 2 + .1, s * (W / 2 - .06) - .02, 1.38), (L / 2 - .3, s * (W / 2 - .06) + .02, 2.38), vi, 0); [boite('bu_m', (x - .05, s * (W / 2 - .03) - .03, 1.34), (x + .05, s * (W / 2 - .03) + .03, 2.40), b, .01) for x in np.linspace(-L / 2 + .08, L / 2 - .32, 7)]; boite('bu_li', (-L / 2 + .02, s * (W / 2 + .004) - .004, 1.16), (L / 2 - .1, s * (W / 2 + .004) + .004, 1.28), b, 0)
        boule('bu_ph', (L / 2 + .04, s * .78, .82), .16, uni('#fff6d0', .2, 0, 1), (.4, 1, 1), 18); tuyau('bu_r', [(L / 2 - .2, s * W / 2, 2.2), (L / 2 + .12, s * (W / 2 + .2), 2.1)], .018, no, 6); boite('bu_re', (L / 2 + .06, s * (W / 2 + .2) - .10, 1.70), (L / 2 + .13, s * (W / 2 + .2) + .10, 2.10), no, .03)
    boite('bu_ca', (L / 2 + .03, -.55, .60), (L / 2 + .08, .55, 1.0), gr, .02); boite('bu_pc', (L / 2 - .05, -W / 2, .38), (L / 2 + .14, W / 2, .56), gr, .04); p = affiche('bus_v', [('VALBRUME', 130, 80)], 760, 160, '#22304a', '#ffd23a'); image('bu_g', p, 1.3, .27, (L / 2 - .30, 0, 2.55), (R90 - .35, 0, R90), emit=1.0)
    if porte: boite('bu_po', (L / 2 - 1.75, -W / 2 - .012, .50), (L / 2 - .80, -W / 2 + .02, 2.34), no, .01); [boite('bu_pv', (L / 2 - 1.70 + .47 * i, -W / 2 - .03, .62), (L / 2 - 1.30 + .47 * i, -W / 2 - .005, 2.26), vi, .01) for i in range(2)]
    ro = [roue(x, s * (W / 2 - .12), .46, .26, '#fff6e2') for x in (L / 2 - 1.25 - 1.0, -L / 2 + 1.3) for s in (-1, 1)]; [cylindre('bu_pr', (x, s * (W / 2 - .02), .48), .56, .56, .04, no, 32, 0, (0, s, 0)) for x in (L / 2 - 2.25, -L / 2 + 1.3) for s in (-1, 1)]
    return _finir(nom, av, ro, pos, cap)


def velo(pos=(0, 0, 0), cap=0, nom='velo', sacoches=True):
    """Vélo de facteur jaune : panier, sacoches, sonnette. L'avant regarde +X, selle à 0,92 m, guidon à 1,06 m."""
    av = noms(); ja, no, gr = uni('#ffc62e', .3, .1), uni('#2b2b40', .7), uni('#c8d0e0', .22, .7); R = .34; A, B = (-.54, 0, R), (.56, 0, R); pe, se, gu = (-.06, 0, .30), (-.20, 0, .84), (.36, 0, .92); ro = []
    for q in (A, B):
        a2 = noms(); me = [(R * math.cos(t), 0, R * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 37)]; tuyau('ve_p', me, .024, no, 8); tuyau('ve_j', [(x * .92, y, z * .92) for x, y, z in me], .008, gr, 6); [tuyau('ve_r', [(0, 0, 0), (R * .9 * math.cos(t), 0, R * .9 * math.sin(t))], .003, gr, 4) for t in np.linspace(0, 2 * math.pi, 15)[:-1]]; cylindre('ve_m', (0, -.04, 0), .03, .03, .08, gr, 12, .004, (0, 1, 0)); ro.append(groupe('roue_ve', a2, q))
    [tuyau('ve_c', p, r, ja, 10) for p, r in (([A, pe], .016), ([A, se], .014), ([pe, se], .020), ([pe, (.38, 0, .74)], .022), ([se, (.36, 0, .86)], .020), ([gu, (.38, 0, .74), B], .020))]; tuyau('ve_g', [(.26, -.30, 1.04), (.36, -.16, 1.06), (.34, 0, 1.0), (.36, .16, 1.06), (.26, .30, 1.04)], .015, gr, 8); [tuyau('ve_po', [(.25, s * .30, 1.04), (.17, s * .31, 1.03)], .021, no, 8) for s in (-1, 1)]; tuyau('ve_gt', [(.355, 0, .90), (.34, 0, 1.0)], .016, gr, 8)
    boite('ve_s', (-.34, -.09, .86), (-.06, .09, .92), no, .03); cylindre('ve_ts', (-.20, 0, .82), .014, .014, .06, gr, 10); cylindre('ve_pl', (-.06, -.03, .30), .085, .085, .02, gr, 24, .003, (0, -1, 0)); [boite('ve_pd', (-.06 + s * .13 - .05, s * .10 - .04, .30 + s * .10 - .012), (-.06 + s * .13 + .05, s * .10 + .04, .30 + s * .10 + .012), no, .006) for s in (-1, 1)]
    boite('ve_pa', (.46, -.20, .84), (.78, .20, .88), uni('#a8743a', .8), .01); [boite('ve_pc', a, b, uni('#c8904a', .8), .01) for a, b in (((.46, -.21, .88), (.78, -.19, 1.08)), ((.46, .19, .88), (.78, .21, 1.08)), ((.77, -.21, .88), (.79, .21, 1.08)), ((.45, -.21, .88), (.47, .21, 1.08)))]; boule('ve_so', (.30, .12, 1.10), .035, uni('#ff5a4a', .2, .3), seg=12); boule('ve_ph', (.44, 0, .80), .05, uni('#fff6d0', .2, 0, 1), seg=12)
    if sacoches: [boite('ve_sa', (-.80, s * .13 - .06, .36), (-.42, s * .13 + .06, .70), ja, .03) for s in (-1, 1)]; [boite('ve_sr', (-.81, s * .13 - .065, .58), (-.41, s * .13 + .065, .72), uni('#e0a81e', .4), .03) for s in (-1, 1)]; [boite('ve_sb', (-.64, s * .195 - .005, .54), (-.58, s * .195 + .005, .62), no, .003) for s in (-1, 1)]
    boite('ve_pb', (-.80, -.08, .70), (-.36, .08, .725), gr, .006); return _finir(nom, av, ro, pos, cap)


if __name__ == '__main__':   # contrôle : python decor_vehicules.py sortie [pct]
    import sys, os
    import matieres_peintes as MP
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; boite('sol', (-40, -30, -.1), (40, 30, 0), MP.matiere('dalles', '#d8c8a8', .8), 0)
    voiture((-3, 0, 0), -30, 'gendarme'); voiture((3, 0, 0), -150, 'maire'); remorque((6.2, 1.8, 0), -150); camion((0, 9, 0), -20, porte=70); bus((-12, 9, 0), -20); velo((0, -1.8, 0), -35); import decor_village as DV; DV.lumiere(sc, 'jour')
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1920, 1080; r.resolution_percentage = int(sys.argv[2]) if len(sys.argv) > 2 else 40; c = sc.cycles; c.samples = 6; c.use_denoising = True; c.denoising_quality = 'FAST'; c.max_bounces = 4; r.image_settings.file_format = 'JPEG'
    for n, p, v, l in (('tous', (0, -9, 3.2), (-1, 4, 1.2), 24), ('gend', (-1.6, -5.2, 1.6), (-3, 0, .9), 35), ('maire', (4.4, -5.4, 1.9), (4.2, .4, .8), 32), ('velo', (.6, -4.6, 1.1), (0, -1.8, .6), 45)):
        k = bpy.data.cameras.new(n); k.lens = l; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/ve_{n}.jpg'; bpy.ops.render.render(write_still=True)
