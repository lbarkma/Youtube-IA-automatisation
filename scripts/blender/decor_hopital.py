"""Chambre d'hôpital chaleureuse (28/12), Shorts ET longues :

    import decor_hopital as HO
    P = HO.chambre(sc, 'soir', horloge='7:45', mot=('OPÉRATION', '8 H 00'))   # ou 'jour' ; mot = tableau blanc au-dessus du lit (None : vide)
    HO.lumiere(sc, 'soir')
On filme vers +Y. 'lit' : le malade assis dans le lit, la couverture cache tout sous la poitrine ; 'chaise' : assis à côté ; 'g', 'd', 'pied' : debout ; 'porte' : sur le seuil.
P['draps'] : couverture (à cacher si le lit est vide) ; P['ecran'] : le moniteur du cœur.
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_boulangerie import _panneau
from decor_camion import dessin
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import _dehors, boule

TMP = '/tmp/decor_hopital'; ENCRE = '#2b2470'; R90 = math.pi / 2


def _moniteur(bpm):
    os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (640, 460), '#152a4a'); d = ImageDraw.Draw(im); Q = [(20, 170)]
    for k in range(3): x = 40 + 200 * k; Q += [(x + 40, 170), (x + 60, 145), (x + 78, 170), (x + 92, 185), (x + 112, 50), (x + 132, 250), (x + 148, 170), (x + 190, 170)]
    d.line(Q, fill='#5cf08a', width=11, joint='curve'); d.line([20, 320, 330, 320], fill='#5ac8ff', width=8); d.text((610, 370), str(bpm), font=_font(150), fill='#5cf08a', anchor='rm'); h = 34; x, y = 390, 372; d.ellipse([x - h, y - h, x, y], fill='#ff5a78'); d.ellipse([x, y - h, x + h, y], fill='#ff5a78'); d.polygon([(x - h + 4, y - 10), (x + h - 4, y - 10), (x, y + h)], fill='#ff5a78'); p = f'{TMP}/mon.png'; im.save(p); return p


def _tableau(mot):
    os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (900, 420), '#fbfdff'); d = ImageDraw.Draw(im); 
    for i, t in enumerate(mot):
        n = 150 if i else 118
        while d.textlength(t, font=_font(n)) > 800: n -= 6
        d.text((450, 130 + 165 * i), t, font=_font(n), fill='#e8203a' if i else '#2f5fc8', anchor='mm')
    p = f'{TMP}/tab.png'; im.save(p); return p


def _couverture(x, y0, y1, l, z, coul='#7fb8f0'):
    """Couverture bombée : les jambes dessous, un revers blanc près de la poitrine, elle retombe sur les côtés."""
    nx, ny = 61, 60; V = []; r = np.random.default_rng(3)
    for j in range(ny):
        v = j / (ny - 1); y = y1 + (y0 - y1) * v
        for i in range(nx):
            u = 2 * i / (nx - 1) - 1; bord = max(0, (abs(u) - .78) / .22); jambe = sum(math.exp(-((u - s * .30) / .26) ** 2) for s in (-1, 1)); pied = math.exp(-((v - .90) / .06) ** 2) * jambe * .09; V.append((x + u * l / 2 * (1 + .04 * bord), y + .008 * math.sin(u * 22) * bord, z + (.17 * (1 - .30 * v) * min(1, jambe) + pied) * (1 - bord) - .30 * bord ** 1.5 + .010 * math.sin(9 * u + 7 * v) * (1 - bord)))
    F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]; me = bpy.data.meshes.new('couv'); me.from_pydata(V, [], F); [me.materials.append(uni(c, .9)) for c in ('#ffffff', coul, '#a8d4fa')]
    for k, q in enumerate(me.polygons): j = k // (nx - 1); q.use_smooth = True; q.material_index = 0 if j < 7 else (2 if (j - 7) % 13 > 9 else 1)
    o = NT.lier(bpy.data.objects.new('couv', me)); s = o.modifiers.new('ep', 'SOLIDIFY'); s.thickness = .035; s.offset = 1; return o


def lit(x=.0, y=2.35, coul='#7fb8f0'):
    """Lit de face, la tête contre le mur (y = tête). Rend la couverture."""
    g, cr, bl = uni('#d0d6ea', .25, .7), uni('#fff6e6', .5), uni('#3f8ad8', .4); l = 1.06; y0 = y - 2.0
    boite('li_s', (x - l / 2, y0, .34), (x + l / 2, y, .46), cr, .02); boite('li_m', (x - l / 2 + .02, y0 + .02, .46), (x + l / 2 - .02, y - .02, .64), uni('#f4f6ff', .9), .06); boite('li_t', (x - l / 2 - .03, y - .02, .40), (x + l / 2 + .03, y + .04, 1.22), bl, .05); boite('li_t2', (x - l / 2 + .08, y - .035, .72), (x + l / 2 - .08, y - .01, 1.12), cr, .04); boite('li_p', (x - l / 2 - .03, y0 - .05, .30), (x + l / 2 + .03, y0 + .01, .80), bl, .05); boite('li_p2', (x - l / 2 + .08, y0 - .062, .40), (x + l / 2 - .08, y0 - .04, .70), cr, .03)
    [(tuyau('li_j', [(x + s * (l / 2 - .06), yy, .34), (x + s * (l / 2 - .06), yy, .09)], .022, g), cylindre('li_r', (x + s * (l / 2 - .06) - .02, yy, .055), .055, .055, .04, uni('#2a2448', .7), 20, .01, (1, 0, 0))) for s in (-1, 1) for yy in (y0 + .12, y - .14)]
    for s in (-1, 1): X = x + s * (l / 2 + .035); tuyau('li_b', [(X, y - .55, .50), (X, y - .55, .86), (X, y - .62, .92), (X, y - 1.12, .92), (X, y - 1.19, .86), (X, y - 1.19, .50)], .018, g); tuyau('li_b2', [(X, y - .55, .72), (X, y - 1.19, .72)], .012, g)
    boule('ore', (x, y - .16, .98), .40, uni('#ffffff', .9), (1.05, .34, .72), 28); return _couverture(x, y0 + .04, y - .56, l + .02, .66, coul)


def _chaise(x, y, r, c='#ff8a5a'):
    e = NT.lier(bpy.data.objects.new('cha', None)); m, b = uni(c, .8), uni('#c8803f', .5)
    for o in [boite('cha_a', (-.27, -.25, .36), (.27, .25, .48), m, .05), boite('cha_d', (-.27, .20, .46), (.27, .30, 1.02), m, .05)] + [boite('cha_b', (s * .30 - .03, -.24, .60), (s * .30 + .03, .26, .65), b, .015) for s in (-1, 1)] + [boite('cha_p', (s * .30 - .025, yy, 0), (s * .30 + .025, yy + .05, .62), b, .01) for s in (-1, 1) for yy in (-.22, .22)]: o.parent = e
    e.location = (x, y, 0); e.rotation_euler.z = r; return e


def chambre(sc, moment='soir', horloge='7:45', mot=None, bpm=72, bloc=True):
    soir = moment == 'soir'; X, Y, H = 2.35, 2.9, 2.75; os.makedirs(TMP, exist_ok=True); cr, bo, g = uni('#fbf6ea', .55), MP.matiere('planches', '#d89a5c', .45, (0, 90, 0)), uni('#d0d6ea', .25, .7); mur = MP.matiere('crepi', '#ffd9a8', .8, varie=.08); bas = uni('#58b8b0', .7)
    boite('sol', (-X, -4, -.1), (X, Y, 0), uni('#e8dcc8', .5), 0); [boite('sol_c', (x, y, .0), (x + .59, y + .59, .002 + .0004 * ((i + j) % 2)), uni('#f6ecd8' if (i + j) % 2 else '#dfeee6', .4), 0) for i, x in enumerate(np.arange(-X, X, .6)) for j, y in enumerate(np.arange(-4, Y, .6))]
    boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mur, 0); [boite('mur_c', (min(s * X, s * (X + .2)), -4, 0), (max(s * X, s * (X + .2)), Y, H), mur, 0) for s in (-1, 1)]; boite('plaf', (-X, -4, H), (X, Y, H + .1), uni('#ffeedb', .9, 0, .04), 0); boite('bas', (-X, Y - .015, 0), (X, Y, 1.0), bas, .003); [boite('bas_c', (s * X - (.015 if s > 0 else 0), -4, 0), (s * X + (.015 if s < 0 else 0), Y, 1.0), bas, .003) for s in (-1, 1)]; boite('cim', (-X, Y - .05, .98), (X, Y, 1.07), bo, .012); [boite('cim_c', (min(s * X, s * (X - .05)), -4, .98), (max(s * X, s * (X - .05)), Y, 1.07), bo, .012) for s in (-1, 1)]
    boite('cor', (-X, Y - .05, H - .10), (X, Y, H), cr, .012); dr = lit(.0, Y - .06)
    # bandeau technique, lampe de lit, tableau blanc, sonnette
    boite('bt', (-.80, Y - .07, 1.36), (.80, Y - .01, 1.50), cr, .02); boite('bt_l', (-.55, Y - .10, 1.475), (.55, Y - .02, 1.525), uni('#ffe9b0', .4, 0, 3.0 if soir else 1.2), .012); [cylindre('bt_p', (x, Y - .07, 1.43), .024, .024, .015, uni(c, .5), 16, .003, (0, -1, 0)) for x, c in ((-.68, '#e8503a'), (-.60, '#3f8ad8'), (.62, '#ffc62e'))]
    if mot: boite('tb', (-.50, Y - .045, 1.91), (.50, Y - .01, 2.41), bo, .012); image('tb_i', _tableau(mot), .92, .43, (0, Y - .052, 2.16), (R90, 0, 0), emit=.18)
    # à droite : perfusion et moniteur ; à gauche : table de nuit, fleurs, verre, dessin d'enfant
    px, py = .92, Y - .55; tuyau('pf', [(px, py, .06), (px, py, 1.95)], .014, g); tuyau('pf_t', [(px - .12, py, 1.90), (px - .10, py, 1.95), (px + .10, py, 1.95), (px + .12, py, 1.90)], .010, g); [tuyau('pf_p', [(px, py, .10), (px + .20 * math.cos(a), py + .20 * math.sin(a), .05)], .014, g) for a in np.linspace(0, 6.283, 6)[:-1]]; boite('pf_s', (px - .19, py - .025, 1.60), (px - .05, py + .025, 1.88), uni('#c8ecff', .15, 0, .25), .03, seg=3); boite('pf_e', (px - .165, py - .030, 1.68), (px - .075, py - .022, 1.77), uni('#ffffff', .6), .002); tuyau('pf_f', [(px - .12, py, 1.60), (px - .12, py - .02, 1.40), (px - .20, py - .10, 1.10), (px - .34, py - .22, .92), (px - .46, py - .32, .86)], .006, uni('#d8f2ff', .2, 0, .2), 6)
    mx = 1.52; boite('mo_t', (mx - .26, Y - .52, 0), (mx + .26, Y - .06, .86), cr, .03); [boite('mo_r', (mx - .22, Y - .535, z), (mx + .22, Y - .515, z + .22), uni('#7fd0c0', .5), .012) for z in (.08, .34, .60)]; [boule('mo_b', (mx, Y - .55, z), .018, g, seg=10) for z in (.19, .45, .71)]; boite('mo', (mx - .30, Y - .42, .95), (mx + .30, Y - .20, 1.41), uni('#fff4e0', .4), .04); boite('mo_p', (mx - .08, Y - .38, .86), (mx + .08, Y - .24, .96), g, .01); ec = image('mo_i', _moniteur(bpm), .50, .36, (mx, Y - .425, 1.18), (R90, 0, 0), emit=1.0)
    nx = -.98; boite('tn', (nx - .24, Y - .48, 0), (nx + .24, Y - .04, .66), bo, .02); boite('tn_t', (nx - .20, Y - .495, .36), (nx + .20, Y - .475, .58), uni('#ffb070', .5), .012); boule('tn_b', (nx, Y - .51, .47), .02, uni('#ffc62e', .3, .6), seg=10); pot('fl', (nx - .10, Y - .22, .66), .075, .15, ('#ff6fa0', '#ffc62e', '#ffffff'), 5, '#4fb4e8'); cylindre('ve', (nx + .13, Y - .30, .66), .032, .040, .11, uni('#c8f0ff', .08, 0, .2), 20, .004)
    image('de', dessin(1), .44, .33, (-1.02, Y - .012, 1.50), (R90, -.05, 0), emit=.12); [boite('de_s', (x - .03, Y - .02, 1.65), (x + .03, Y - .012, 1.675), uni('#ffe27a', .6), 0) for x in (-1.02,)]
    # horloge, fenêtre à gauche au fond, rideau de séparation à droite
    h, m = (int(v) for v in horloge.split(':')); im = Image.new('RGB', (500, 500), '#fffdf2'); d = ImageDraw.Draw(im); [d.line([250 + r * math.sin(a), 250 - r * math.cos(a), 250 + 228 * math.sin(a), 250 - 228 * math.cos(a)], fill=ENCRE, width=18 if i % 3 == 0 else 9) for i in range(12) for a in [i * math.pi / 6] for r in [178 if i % 3 == 0 else 200]]; [d.line([250, 250, 250 + l * math.sin(a), 250 - l * math.cos(a)], fill=c, width=w) for a, l, w, c in (((h % 12 + m / 60) * math.pi / 6, 125, 26, ENCRE), (m * math.pi / 30, 185, 16, '#e8203a'))]; im.save(f'{TMP}/hor.png'); cylindre('ho', (1.52, Y - .01, 2.12), .23, .23, .05, uni('#ff8a5a', .4), 40, .012, (0, -1, 0)); image('ho_i', f'{TMP}/hor.png', .39, .39, (1.52, Y - .064, 2.12), (R90, 0, 0), emit=.3, rond=True)
    fx0, fx1, fz0, fz1 = -2.22, -1.42, 1.18, 2.30; image('vue', _dehors(f'{TMP}/dehors.png') if soir else FAC._post_it('', '#a9defa', 'ciel'), fx1 - fx0, fz1 - fz0, ((fx0 + fx1) / 2, Y - .015, (fz0 + fz1) / 2), (R90, 0, 0), emit=.95)
    [boite('fen', a, b, cr, .010) for a, b in (((fx0 - .07, Y - .07, fz0 - .07), (fx0, Y, fz1 + .07)), ((fx1, Y - .07, fz0 - .07), (fx1 + .07, Y, fz1 + .07)), ((fx0, Y - .07, fz1), (fx1, Y, fz1 + .07)), ((fx0 - .10, Y - .14, fz0 - .08), (fx1 + .10, Y, fz0)), (((fx0 + fx1) / 2 - .02, Y - .05, fz0), ((fx0 + fx1) / 2 + .02, Y, fz1)), ((fx0, Y - .05, 1.72), (fx1, Y, 1.76)))]
    tuyau('rail', [(X - .14, -1.5, 2.42), (X - .14, Y - .1, 2.42)], .014, g); ri = uni('#ffd48a', .85); [cylindre('rid', (X - .14 - .035 * (i % 2), 1.35 + .085 * i, .35), .050, .040, 2.05, ri, 12) for i in range(9)]
    # la chaise, puis la porte du bloc sur le mur de gauche
    _chaise(-.98, 1.35, .55)
    if bloc: boite('po_c', (-X, -.10, 0), (-X + .06, 1.10, 2.20), cr, .012); boite('po', (-X + .05, 0, .02), (-X + .08, 1.0, 2.10), uni('#ff8a5a', .5), .012); cylindre('po_h', (-X + .08, .5, 1.55), .16, .16, .012, uni('#d8f4ff', .2, 0, .8), 32, .003, (1, 0, 0)); image('po_t', _panneau(['BLOC', 'OPÉRATOIRE'], 'bloc', '#e8203a', '#ffffff', 700, 260, 110), .86, .32, (-X + .03, .5, 2.42), (R90, 0, R90), emit=.4); boite('po_b', (-X + .08, .80, .98), (-X + .12, .84, 1.22), g, .01)
    boite('neon', (-.55, .35, H - .035), (.55, .60, H - .002), uni('#fff2d0', .4, 0, 1.6 if soir else 2.6), .01); k = .72 if soir else 1.0; w = (1, .84, .62) if soir else (1, .96, .90)
    FAC._lampe('h_h', 40 * k, 1.8, w, (0, .7, H - .12)); FAC._lampe('h_d', 74 * k, 2.8, (1, .94, .87), (-.8, -2.6, 2.3), (60, 0, -13)); FAC._lampe('h_li', 9, .8, (1, .80, .48), (0, Y - .25, 1.95), (0, 0, 0))
    if soir: FAC._lampe('h_f', 16, .8, (.58, .68, 1), (-1.8, Y - .4, 1.8), (90, 0, 180))
    return {'lit': (0, Y - .40, .20), 'chaise': (-.98, 1.30, .0), 'g': (-.86, 1.15, 0), 'd': (.92, 1.25, 0), 'pied': (.0, .45, 0), 'porte': (-1.75, .5, 0), 'draps': [dr], 'ecran': ec, 'mot': (0, Y - .05, 2.03)}


def lumiere(sc, moment='soir'): FAC.lumiere(sc, 'jour')


if __name__ == '__main__':   # contrôle : python decor_hopital.py sortie_dir pct soir|jour
    import sys
    from mathutils import Vector
    out, q = sys.argv[1], sys.argv[3]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = chambre(sc, q, mot=('OPÉRATION', '8 H 00')); lumiere(sc, q); cylindre('perso', P['lit'], .24, .20, 1.25, uni('#3f7ac8', .7), 24, .05); boule('perso_t', (0, P['lit'][1], 1.62), .26, uni('#ffffff', .6))
    V = [('large', (0, -2.5, 1.6), (0, 2.9, 1.35), 23), ('lit', (.15, -.1, 1.55), (.02, 2.9, 1.35), 24), ('cote', (-1.3, -.4, 1.5), (.35, 2.6, 1.15), 24), ('coin', (.6, .3, 1.5), (1.3, 2.9, 1.35), 24), ('bloc', (.6, -.9, 1.5), (-2.3, .55, 1.45), 20)]
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[2]); c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for n, p, v, l in V:
        ca = bpy.data.objects.new(n, bpy.data.cameras.new(n)); sc.collection.objects.link(ca); ca.location = p; ca.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); ca.data.lens = l; ca.data.sensor_fit = 'HORIZONTAL'; ca.data.sensor_width = 24; sc.camera = ca; r.filepath = f'{out}/h{q}_{n}.jpg'; bpy.ops.render.render(write_still=True)
