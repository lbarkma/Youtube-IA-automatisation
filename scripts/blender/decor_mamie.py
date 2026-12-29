"""Chez Mamie et autour (28/12), Shorts ET longues :

    import decor_mamie as DM
    P = DM.entree(sc, fps, saisons=[(0, 'hiver'), (12.4, 'ete')])   # son entrée : porte rouge au fond, portemanteau à gauche, à droite le coin téléphone
                                                                    # (chaise, couverture, petite lampe, téléphone à cadran) sous la fenêtre aux saisons
    DM.nuit(P, fps, [(0, False), (30.2, True), (33.0, False)])      # la même entrée la nuit : seule la petite lampe reste allumée
    PO.ouvrir(P, fps, [(0, 0), (9.1, 88), (9.5, 0)])                # la porte d'entrée (decor_porte.ouvrir)
    P = DM.pente(sc)                                                # une rue en pente, le matin : on est en haut, la ville est en bas
    P = DM.placard(sc)                                              # un placard ouvert plein de manteaux, avec un vélo rouge caché dessous
    DM.gateau((x, y, z), manque=2) ; DM.part_gateau((x, y, z), rot) ; DM.assiette((x, y, z))   # le gâteau aux fraises, en vraies parts qu'on peut animer
    DM.lumiere(sc, 'entree'|'pente'|'placard')
On filme vers +Y. entree : 'g', 'c', 'd' (devant la porte), 'tel' (assis sur la chaise), 'dehors' ; 'coin' = ce qu'il faut viser pour le coin téléphone.
pente : 'g', 'd', 'velo' (en haut de la rue). placard : 'g', 'd' (devant).
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_fac as FAC
import decor_porte as PO
import matieres_peintes as MP
import nature_toi as NT
from decor_boulangerie import _panneau
from decor_camion import _maison
from decor_cuisine import _vue
from decor_garage import profil
from decor_hall_gare import image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_papi import photo, velo
from decor_salon_noel import boule

TMP = '/tmp/decor_mamie'; ENCRE = '#2b2470'; R90 = math.pi / 2; X, Y, H = 2.30, 3.0, 2.75
FX0, FX1, FZ0, FZ1 = 1.02, 2.02, 1.42, 2.30   # la fenêtre au-dessus du coin téléphone


def _papier(p):
    """Papier peint à petites roses, comme chez toutes les mamies."""
    W, HH = 1600, 1100; im = Image.new('RGB', (W, HH), '#f7c3b4'); d = ImageDraw.Draw(im)
    for i in range(0, W, 200): d.rectangle([i, 0, i + 100, HH], fill='#f9d0c0')
    for j, y in enumerate(range(40, HH + 60, 110)):
        for x in range(50 + 100 * (j % 2), W + 60, 200):
            for a in (.5, 2.6): d.ellipse([x + 30 * math.cos(a) - 15, y + 26 * math.sin(a) - 9, x + 30 * math.cos(a) + 15, y + 26 * math.sin(a) + 9], fill='#8fbf8a')
            for a in np.linspace(0, 2 * math.pi, 6)[:-1]: d.ellipse([x + 14 * math.cos(a) - 13, y + 14 * math.sin(a) - 13, x + 14 * math.cos(a) + 13, y + 14 * math.sin(a) + 13], fill='#ee8f98')
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill='#fff0c8')
    im.save(p); return p


def _manteau(x, y, z, c, l, m=None):
    m = m or uni(c, .85); cylindre('man', (x, y, z - l), .155, .110, l, m, 28, .05); boule('epa', (x, y, z - .03), .5, m, (.27, .19, .15), 22); boule('col', (x, y - .04, z + .02), .5, m, (.17, .16, .10), 18)
    [tuyau('man_m', [(x + s * .11, y - .02, z - .05), (x + s * .165, y - .03, z - .22), (x + s * .172, y - .03, z - l * .72)], .043, m, 12) for s in (-1, 1)]; [boule('bou', (x, y - .148 - .008 * i, z - .2 - .16 * i), .015, uni('#ffc62e', .25, .7, .1), seg=10) for i in range(3)]


def _telephone(x, y, z, k=1.0):
    """Téléphone à cadran rouge, le combiné posé dessus."""
    r = NT.lier(bpy.data.objects.new('telephone', None)); ro, cr, n = uni('#e0283a', .22), uni('#fff6e4', .4), uni('#2a2440', .5)
    L = [boite('t_b', (-.115, -.10, 0), (.115, .10, .035), ro, .02), cylindre('t_c', (0, .0, .03), .108, .060, .085, ro, 36, .012), cylindre('t_d', (0, -.052, .078), .062, .062, .014, cr, 36, .003, (0, -.72, .69)), cylindre('t_e', (0, -.063, .089), .024, .024, .006, ro, 24, .002, (0, -.72, .69))]
    L += [cylindre('t_o', (.043 * math.cos(a), -.064 + .043 * .69 * math.sin(a), .0895 + .043 * .72 * math.sin(a)), .0085, .0085, .003, n, 12, 0, (0, -.72, .69)) for a in np.linspace(-.6, 4.2, 10)]
    L += [boite('t_f', (s * .05 - .012, .0, .11), (s * .05 + .012, .05, .148), ro, .006) for s in (-1, 1)] + [tuyau('t_h', [(-.105, .02, .150), (-.07, .02, .170), (0, .02, .177), (.07, .02, .170), (.105, .02, .150)], .019, ro, 14)] + [cylindre('t_g', (s * .112, .02, .122), .036, .030, .030, ro, 22, .008) for s in (-1, 1)]
    L.append(tuyau('t_fil', [(-.112 - .012 * math.cos(9 * u), .02 + .012 * math.sin(9 * u), .12 - .112 * min(1, u * 1.6) - (0 if u < .62 else 0)) for u in np.linspace(0, 1, 60)], .0045, n, 6))
    for o in L: o.parent = r
    r.location = (x, y, z); r.scale = (k,) * 3; return r


def entree(sc, fps=24, saisons=((0, 'hiver'),), heure=(18, 10)):
    os.makedirs(TMP, exist_ok=True); cr = uni('#fff6e6', .55); bo = MP.matiere('planches', '#b8743a', .45, (0, 90, 0)); lam = uni('#8fd0c4', .6); rai = uni('#6cb8aa', .7); or_ = uni('#ffc62e', .25, .7, .1); mur = uni('#f7c3b4', .85)
    boite('sol', (-X, -4, -.1), (X, Y, 0), MP.matiere('planches', '#d8a05e', .7), 0); boite('plaf', (-X, -4, H), (X, Y, H + .1), uni('#ffeed8', .9, 0, .10), 0); [boite('mur_c', (min(s * X, s * (X + .2)), -4, 0), (max(s * X, s * (X + .2)), Y, H), mur, 0) for s in (-1, 1)]
    [boite('mur_f', p, q, mur, 0) for p, q in (((-X, Y, 0), (PO.A - .06, Y + .2, H)), ((PO.B + .06, Y, 0), (X, Y + .2, H)), ((PO.A - .1, Y, 2.50), (PO.B + .1, Y + .2, H)))]
    pp = _papier(f'{TMP}/papier.png'); im = Image.open(pp); W, HH = im.size; K = W / 2.30   # même échelle de fleurs partout
    for i, (x0, x1, z0, z1) in enumerate(((-X, PO.A - .13, .98, H), (PO.B + .13, X, .98, H), (PO.A - .13, PO.B + .13, 2.55, H))):
        a = int(((x0 + X) % 1.2) * K) % 200; q = im.crop((a, 0, a + int((x1 - x0) * K), min(HH, int((z1 - z0) * K)))); im2 = Image.new('RGB', (int((x1 - x0) * K), int((z1 - z0) * K)), '#f7c3b4'); im2.paste(q, (0, 0)); im2.paste(im.crop((a, 0, a + im2.width, max(1, im2.height - q.height))), (0, q.height)); im2.save(f'{TMP}/pap{i}.png'); image(f'pap{i}', f'{TMP}/pap{i}.png', x1 - x0, z1 - z0, ((x0 + x1) / 2, Y - .004, (z0 + z1) / 2), (R90, 0, 0), emit=.05)
    for a, b in ((-X, PO.A - .13), (PO.B + .13, X)): boite('lam', (a, Y - .03, 0), (b, Y, .92), lam, .004); boite('cim', (a, Y - .06, .92), (b, Y, .99), cr, .012); boite('pli', (a, Y - .05, 0), (b, Y, .12), cr, .01); [boite('rai', (x, Y - .034, .16), (x + .012, Y, .88), rai, 0) for x in np.arange(a + .12, b, .19)]
    boite('cor', (-X, Y - .06, H - .11), (X, Y, H), cr, .015); [boite('lam_c', (min(s * X, s * (X - .03)), -4, 0), (max(s * X, s * (X - .03)), Y, .92), lam, .004) for s in (-1, 1)]; [boite('cim_c', (min(s * X, s * (X - .06)), -4, .92), (max(s * X, s * (X - .06)), Y, .99), cr, .012) for s in (-1, 1)]
    # porte d'entrée et dehors : la rue change avec les saisons, comme la fenêtre
    e, ch = PO._porte(Y, True, ()); boite('deh_s', (-1.6, Y + .12, -.12), (1.6, Y + 1.5, -.01), MP.matiere('dalles', '#c8b8c8', .8), .02); fen = {}
    for s in {s for _, s in saisons}:
        v = _vue(f'{TMP}/vue_{s}.png', s); fen[s] = [image('vue_' + s, v, 1.50, 1.27, ((FX0 + FX1) / 2, Y - .010, (FZ0 + FZ1) / 2 + .02), (R90, 0, 0), emit=.95 if s != 'hiver' else .85), image('rue_' + s, v, 4.4, 3.7, (0, Y + 1.6, 1.25), (R90, 0, 0), emit=.95 if s != 'hiver' else .85)]
        im = Image.open(v); w, h = im.size; k = (FX1 - FX0) / (FZ1 - FZ0) * h / w; im.crop((int(w * .16), 0, int(w * .16 + min(1, k) * w * .84), int(h * .84))).save(f'{TMP}/vuef_{s}.png'); bpy.data.objects.remove(fen[s][0], do_unlink=True); fen[s][0] = image('vue_' + s, f'{TMP}/vuef_{s}.png', FX1 - FX0, FZ1 - FZ0, ((FX0 + FX1) / 2, Y - .010, (FZ0 + FZ1) / 2), (R90, 0, 0), emit=.95 if s != 'hiver' else .85)
        for o in fen[s]:
            for t, q in saisons: o.hide_render = q != s; o.keyframe_insert('hide_render', frame=int(round(t * fps)) + 1)
    [boite('fen', p, q, cr, .010) for p, q in (((FX0 - .07, Y - .07, FZ0 - .07), (FX0, Y, FZ1 + .07)), ((FX1, Y - .07, FZ0 - .07), (FX1 + .07, Y, FZ1 + .07)), ((FX0, Y - .07, FZ1), (FX1, Y, FZ1 + .07)), ((FX0 - .12, Y - .15, FZ0 - .08), (FX1 + .12, Y, FZ0)), (((FX0 + FX1) / 2 - .02, Y - .05, FZ0), ((FX0 + FX1) / 2 + .02, Y, FZ1)), ((FX0, Y - .05, 1.86), (FX1, Y, 1.895)))]
    ri = uni('#fffaf0', .8); tuyau('trin', [(FX0 - .16, Y - .11, FZ1 + .14), (FX1 + .14, Y - .11, FZ1 + .14)], .012, or_)
    for s, x0 in ((-1, FX0 - .12), (1, FX1 - .10)): [cylindre('rid', (x0 + .045 * i, Y - .10 - .018 * (i % 2), FZ0 - .02), .034, .028, FZ1 + .14 - FZ0, ri, 12) for i in range(5)]
    [boite('fest', (FX0 - .16 + .13 * i, Y - .145, FZ1 + (.0 if i % 2 else -.03)), (FX0 - .16 + .13 * (i + 1), Y - .125, FZ1 + .15), ri, .01) for i in range(10)]
    # le coin téléphone : chaise en bois, couverture à carreaux, guéridon, téléphone à cadran, petite lampe, photo de toi
    cx, cy = 1.32, 2.44; ja = uni('#e8a03a', .55)
    boite('ch_a', (cx - .24, cy - .24, .43), (cx + .24, cy + .22, .48), bo, .015); boite('ch_c', (cx - .22, cy - .23, .48), (cx + .22, cy + .19, .54), uni('#e8506a', .9), .028)
    [boite('ch_p', (cx + a * .205 - .022, cy + b * .195 - .022, 0), (cx + a * .205 + .022, cy + b * .195 + .022, .43 if b < 0 else 1.08), bo, .008) for a in (-1, 1) for b in (-1, 1)]; [boite('ch_d', (cx - .19, cy + .175, z), (cx + .19, cy + .21, z + .10), bo, .012) for z in (.66, .82, .97)]
    K = ('#4f7fd8', '#fff3dc', '#e8506a', '#fff3dc'); np_ = 7; e_ = .076   # couverture à carreaux : pliée sur le dossier, un pan jusque sur l'assise, des franges
    for i in range(np_):
        x0 = cx - e_ * np_ / 2 + e_ * i
        for j in range(7): c = K[(i + j) % 4] if (i + j) % 2 else ('#e8506a' if j % 2 else '#4f7fd8'); z = 1.12 - .076 * j; boite('couv', (x0, cy + .118 - .006 * j, z - .077), (x0 + e_, cy + .165, z), uni(c, .95), .004)
        boite('couv_h', (x0, cy + .118, 1.112), (x0 + e_, cy + .262, 1.140), uni(K[i % 4], .95), .008); boite('couv_r', (x0, cy + .232, .66), (x0 + e_, cy + .262, 1.13), uni(K[(i + 1) % 4], .95), .006)
        boite('couv_s', (x0, cy - .16, .535), (x0 + e_, cy + .13, .565), uni(K[(i + 2) % 4], .95), .006); [tuyau('fra', [(x0 + .02 + .036 * k, cy - .16, .55), (x0 + .02 + .036 * k, cy - .205, .545), (x0 + .02 + .036 * k, cy - .255, .47)], .006, uni('#fff3dc', .95), 6) for k in (0, 1)]
    gx, gy, gz = 1.88, 2.42, .74; cylindre('gue', (gx, gy, gz - .035), .27, .27, .035, bo, 40, .01); cylindre('gue_n', (gx, gy, gz), .235, .235, .004, uni('#fffaf0', .9), 40, .001); cylindre('gue_p', (gx, gy, 0), .035, .03, gz - .03, bo, 18); cylindre('gue_s', (gx, gy, 0), .18, .06, .06, bo, 30, .01)
    [boule('gue_d', (gx + .25 * math.cos(a), gy + .25 * math.sin(a), gz - .002), .020, uni('#fffaf0', .9), seg=10) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]
    t = _telephone(gx - .07, gy - .10, gz + .004, 1.12)
    cylindre('la_p', (gx + .13, gy + .06, gz + .004), .06, .045, .03, or_, 24, .005); cylindre('la_t', (gx + .13, gy + .06, gz + .03), .011, .011, .15, or_, 10); ab = uni('#ffb84a', .6, 0, 1.7); cylindre('la_a', (gx + .13, gy + .06, gz + .165), .125, .075, .15, ab, 28, .004)
    pl = FAC._lampe('ma_lampe', 5.5, .14, (1, .74, .40), (gx + .02, gy - .16, gz + .40), genre='POINT')
    # photo de toi au mur, horloge, portemanteau, tapis, petit banc à chaussures
    w, h = .30, .225
    for i, (k, x, z) in enumerate(((1, .80, 1.94), (3, .80, 1.62))): boite('ca_c', (x - .13, Y - .035, z - .115), (x + .13, Y, z + .115), bo, .008); image(f'ca{i}', photo(k), .225, .18, (x, Y - .040, z), (R90, 0, 0), emit=.12)
    hx, hz = -.92, 2.24; cylindre('ho_b', (hx, Y - .005, hz), .165, .165, .035, bo, 40, .008, (0, -1, 0)); cylindre('ho', (hx, Y - .042, hz), .135, .135, .006, uni('#fffaf0', .5), 40, 0, (0, -1, 0)); [tuyau('ho_m', [(hx + q * math.sin(j * math.pi / 6), Y - .052, hz + q * math.cos(j * math.pi / 6)) for q in (.100, .120)], .005, uni(ENCRE), 6) for j in range(12)]
    aig = {}
    for nom, l, g, ep in (('h', .068, (heure[0] % 12 + heure[1] / 60) * 30, .010), ('m', .104, heure[1] * 6, .007)):
        o = tuyau('aig', [(0, 0, 0), (0, 0, l)], ep, uni(ENCRE), 8); r = NT.lier(bpy.data.objects.new('aig_' + nom, None)); o.parent = r; r.location = (hx, Y - .060, hz); r.rotation_euler.y = math.radians(g); aig[nom] = r
    boite('pat', (-2.02, Y - .05, 1.68), (-.84, Y - .02, 1.82), bo, .012); [boule('pat_b', (x, Y - .10, 1.74), .032, or_) for x in (-1.84, -1.43, -1.02)]; _manteau(-1.84, Y - .15, 1.66, '#a85aa0', .92); _manteau(-1.43, Y - .15, 1.66, '#4f7fd8', .74); boule('cha', (-1.02, Y - .15, 1.72), .5, uni('#ffd98a', .9), (.34, .30, .05), 24); boule('cha2', (-1.02, Y - .16, 1.76), .5, uni('#ffd98a', .9), (.19, .18, .16), 22); cylindre('cha3', (-1.02, Y - .16, 1.735), .098, .092, .03, uni('#e8506a', .8), 24)
    boite('ban', (-1.98, Y - .42, .34), (-.90, Y - .08, .40), bo, .012); [boite('ban_p', (x, y, 0), (x + .06, y + .06, .34), bo, .006) for x in (-1.94, -1.0) for y in (Y - .40, Y - .18)]
    for x, c in ((-1.70, '#e8506a'), (-1.24, '#5a4a8a')): [boule('pan', (x + s * .075, Y - .25, .045), .5, uni(c, .9), (.10, .25, .09), 18) for s in (-1, 1)]
    for i, (a, b, c) in enumerate(((0, 0, '#c84a6a'), (.08, .08, '#ffe2a8'), (.14, .14, '#c84a6a'))): cylindre('tap', (0, 1.35, .004 * i), 1.10 - a, 1.10 - b, .008, uni(c, .95), 64, .003)
    image('paill', _panneau(['BIENVENUE'], 'paill_m', '#b87a3a', '#3a2450', 1000, 460, 170), .84, .38, (0, Y - .34, .014), (0, 0, 0)); pot('pl', (2.06, 1.62, 0), .13, .22, ('#58ae50', '#3f8f2c', '#8fd06a'), 3, '#fff3dc')
    cylindre('pla', (0, .5, H - .05), .17, .17, .05, uni('#fff0c0', .4, 0, 3.0), 32, .01)
    ls = [FAC._lampe('ma_h', 58, 1.8, (1, .86, .66), (0, .7, H - .12)), FAC._lampe('ma_d', 82, 2.4, (1, .94, .86), (-.7, -2.5, 2.3), (62, 0, -14)), FAC._lampe('ma_f', 16, .9, (1, .86, .66), (1.2, 1.3, 2.5), (30, 0, 0))]
    return {'axe': e, 'sens': -1, 'chaines': {}, 'g': (-.42, 1.35, 0), 'c': (0, 1.35, 0), 'd': (.42, 1.35, 0), 'tel': (cx, cy - .30, -.02), 'dehors': (0, Y + .75, 0), 'coin': (1.58, 2.42, .86), 'lampes': ls, 'petite': pl, 'aig': aig, 'telephone': t}


def heures(P, fps, cles):
    """cles = [(t, h, min)] : l'horloge change d'heure d'un coup."""
    for t, h, m in cles:
        for n, g in (('h', (h % 12 + m / 60) * 30), ('m', m * 6)):
            r = P['aig'][n]; r.rotation_euler.y = math.radians(g); r.keyframe_insert('rotation_euler', index=1, frame=int(round(t * fps)) + 1)
    for r in P['aig'].values(): _marche(r)


def _marche(o):
    ad = o.animation_data
    if ad and ad.action:
        for fc in FAC._fcurves(ad.action) if hasattr(FAC, '_fcurves') else _fc(ad): [setattr(k, 'interpolation', 'CONSTANT') for k in fc.keyframe_points]


def _fc(ad):
    a = ad.action
    if hasattr(a, 'fcurves'): return list(a.fcurves)
    return [fc for la in a.layers for st in la.strips for cb in st.channelbags for fc in cb.fcurves]


def nuit(P, fps, cles, fond=.03):
    """cles = [(t, True/False)] : la nuit, les plafonniers s'éteignent, il ne reste que la petite lampe du téléphone. fond = part de lumière gardée."""
    w = bpy.context.scene.world
    for l in P['lampes'] + [P['petite']]:
        d = l.data if hasattr(l, 'data') else l; base = d.energy
        for t, n in cles: d.energy = base * ((fond if l is not P['petite'] else 1.7) if n else 1); d.keyframe_insert('energy', frame=int(round(t * fps)) + 1)
        _marche(d); d.energy = base
    b = w.node_tree.nodes['Background'].inputs[1]; base = b.default_value
    for t, n in cles: b.default_value = base * (.22 if n else 1); b.keyframe_insert('default_value', frame=int(round(t * fps)) + 1)
    _marche(w.node_tree); m = bpy.data.objects.get('pla')


def _rampe(nom, x0, x1, y0, y1, dz, m, p=.0, z0=0.0, n=30):
    """Bande de sol qui plonge à partir de y0 (pente douce puis forte)."""
    z = lambda y: z0 + dz(y); ys = np.linspace(y0, y1, n); V = [(x, y, z(y)) for y in ys for x in (x0, x1)] + [(x, y, z(y) - .3) for y in ys for x in (x0, x1)]; k = 2 * n
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)] + [(2 * i + k, 2 * i + 2 + k, 2 * i + 3 + k, 2 * i + 1 + k) for i in range(n - 1)] + [(2 * i + s, 2 * i + 2 + s, 2 * i + 2 + s + k, 2 * i + s + k) for i in range(n - 1) for s in (0, 1)] + [(0, 1, 1 + k, k)]
    me = bpy.data.meshes.new(nom); me.from_pydata(V, [], F); uv = me.uv_layers.new(); [setattr(uv.data[l.index], 'uv', (V[l.vertex_index][0] * .25, V[l.vertex_index][1] * .25)) for l in me.loops]; me.materials.append(m); me.update(); return NT.lier(bpy.data.objects.new(nom, me))


def pente(sc):
    """En haut d'une rue très en pente : la chaussée plonge vers une petite ville, un panneau de descente, des maisons de plus en plus basses."""
    os.makedirs(TMP, exist_ok=True); dz = lambda y: 0.0 if y < 1.9 else -.40 * (y - 1.9) - .02 * min(3, y - 1.9) ** 2
    _rampe('chau', -2.0, 2.0, -5, 34, dz, MP.matiere('crepi', '#8a88b0', .8, varie=.12), n=80); [_rampe('trot', a, b, -5, 34, dz, MP.matiere('dalles', '#d8c4b8', .8), z0=.12, n=80) for a, b in ((-3.4, -2.0), (2.0, 3.4))]; [_rampe('herbe', a, b, -5, 34, dz, uni('#7cc85a', .9), z0=.05, n=60) for a, b in ((-16, -3.4), (3.4, 16))]
    for y in np.arange(-3.4, 30, 1.7): _rampe('ligne', -.06, .06, y, y + .85, dz, uni('#fff6dc', .8), z0=.006, n=8)
    for i, (x, y, l, h, c, t) in enumerate(((-5.2, 4.6, 2.8, 2.9, '#ffb070', '#c84a4a'), (5.2, 5.0, 2.8, 2.7, '#8fc8f0', '#5a5ab8'), (-5.3, 9.4, 2.9, 3.0, '#ffe08a', '#b8583a'), (5.3, 10.0, 2.9, 3.0, '#f0a0b8', '#8a4a90'), (-5.4, 15, 3.0, 3.2, '#a8d8a0', '#c85a4a'), (5.4, 15.6, 3.0, 3.0, '#ffc890', '#5a6ac0'))):
        n0 = set(bpy.data.objects); _maison(x, 0, l, h + 1.6, c, t, i); r = NT.lier(bpy.data.objects.new('mais', None))
        for o in set(bpy.data.objects) - n0 - {r}:
            if o.parent is None: o.parent = r
        r.location = (0, y, dz(y) - 1.6)
    [NT.arbre(f'arb{i}', (x, y, dz(y)), h, 'ete', i + 1) for i, (x, y, h) in enumerate(((-3.9, 3.0, 2.6), (3.95, 3.4, 2.4), (-3.9, 7.6, 3.0), (4.0, 8.0, 3.0)))]
    boite('plaine', (-60, 47, -40), (60, 47.2, 1.0), uni('#86cc66', .9, 0, .12), 0); NT.collines(y=(48, 90), large=80, haut=9, graine=2)
    for i, x in enumerate(np.arange(-20, 20, 2.5)):   # la ville tout en bas
        y, h = 33 + (i % 3) * 2.2, 3.4 + (i * 7 % 5) * .8; boite('ville', (x, y, -18), (x + 2.2, y + 2, -16 + h), uni(('#ffd0a0', '#fff0c0', '#f7a8b4', '#a8ccf4')[i % 4], .8, 0, .18), .05); profil('ville_t', [(x - .2, -16 + h), (x + 2.4, -16 + h), (x + 1.1, -14.8 + h)], y - .1, y + 2.1, uni(('#d85a4a', '#5a6ac8', '#c8783a')[i % 3], .8, 0, .10), .02, 1)
        [boite('ville_f', (x + .35 + .85 * a, y - .04, -17 + h - 1.1 * k), (x + .80 + .85 * a, y, -16.4 + h - 1.1 * k), uni('#5a6ab8', .5), 0) for a in (0, 1) for k in (0, 1)]
    # le panneau « descente dangereuse » au bord, le caniveau, une bouche d'incendie
    im = Image.new('RGBA', (620, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon([(310, 18), (604, 540), (16, 540)], fill='#e8203a', outline=ENCRE, width=10); d.polygon([(310, 104), (530, 494), (90, 494)], fill='#fffaf0'); d.polygon([(200, 300), (440, 460), (180, 460)], fill=ENCRE); im.save(f'{TMP}/pan.png')
    tuyau('pan_p', [(1.62, 2.1, .0), (1.62, 2.1, 2.05)], .03, uni('#c8d0e4', .4, .5), 12); _signe(f'{TMP}/pan.png', (1.62, 2.06, 1.98), .66, .60)
    NT.ciel(sc, 'jour', force=.9); NT.soleil(sc, azimut=-35, hauteur=48, force=3.6); FAC._lampe('pe_dev', 110, 3.0, (1, .95, .86), (-.8, -2.6, 3.0), (52, 0, -12))
    return {'g': (-.62, 1.10, 0), 'c': (0, 1.10, 0), 'd': (.55, 1.10, 0), 'velo': (.30, 1.32, 0)}


def _signe(p, pos, w, h):
    """Image détourée (transparente autour), éclairée par la scène."""
    me = bpy.data.meshes.new('signe'); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    m = bpy.data.materials.new('signe'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True); nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .5
    me.materials.append(m); o = NT.lier(bpy.data.objects.new('signe', me)); o.location = pos; return o


def placard(sc):
    """Ton placard grand ouvert : une tringle pleine de manteaux, et le vélo de Théo dessous, qui dépasse."""
    os.makedirs(TMP, exist_ok=True); cr = uni('#fff6e6', .55); bo = MP.matiere('planches', '#c8803f', .45, (0, 90, 0)); mur = MP.matiere('crepi', '#8f9af0', .8, varie=.10); or_ = uni('#ffc62e', .25, .7, .1); YP = 2.2; a, b, h = -.98, .98, 2.18
    boite('sol', (-3, -4, -.1), (3, YP + 1.2, 0), MP.matiere('planches', '#d09a5c', .7), 0); [boite('mur', p, q, mur, 0) for p, q in (((-3, YP, 0), (a, YP + .2, 2.8)), ((b, YP, 0), (3, YP + .2, 2.8)), ((a, YP, h), (b, YP + .2, 2.8)))]; boite('plaf', (-3, -4, 2.8), (3, YP + .2, 2.9), uni('#ffeed8', .9, 0, .1), 0); [boite('mur_c', (min(s * 2.6, s * 2.8), -4, 0), (max(s * 2.6, s * 2.8), YP, 2.8), mur, 0) for s in (-1, 1)]
    [boite('cad', p, q, cr, .012) for p, q in (((a - .10, YP - .05, 0), (a, YP + .02, h + .10)), ((b, YP - .05, 0), (b + .10, YP + .02, h + .10)), ((a - .10, YP - .05, h), (b + .10, YP + .02, h + .10)))]; [boite('pli', (p, YP - .04, 0), (q, YP, .14), cr, .01) for p, q in ((-3, a - .1), (b + .1, 3))]
    fo = uni('#ffb868', .85); boite('in_f', (a, YP + .95, 0), (b, YP + 1.0, h), fo, 0); [boite('in_c', (min(x, x + s * .04), YP, 0), (max(x, x + s * .04), YP + 1.0, h), fo, 0) for s, x in ((-1, a), (1, b))]; boite('in_h', (a, YP, h - .02), (b, YP + 1.0, h + .02), fo, 0); boite('eta', (a, YP + .15, 1.84), (b, YP + .95, 1.88), bo, .008)
    [boite('cart', (x, YP + .30, 1.88), (x + w, YP + .75, 1.88 + q), uni(c, .85), .012) for x, w, q, c in ((-.90, .46, .22, '#e8b070'), (-.34, .40, .17, '#8fd0c4'), (.28, .52, .24, '#e8b070'))]
    tuyau('tri', [(a, YP + .50, 1.74), (b, YP + .50, 1.74)], .016, or_, 12); r = np.random.default_rng(3)
    for i, (x, c, l) in enumerate(((-.78, '#e8506a', .78), (-.52, '#2f9e4a', .70), (-.26, '#ffc62e', .84), (.02, '#4f7fd8', .72), (.30, '#a85aa0', .82), (.56, '#ff8a4a', .74), (.80, '#4fb4a8', .80))): tuyau('cin', [(x, YP + .50, 1.75), (x, YP + .50, 1.68)], .008, or_, 6); _manteau(x, YP + .50 + .02 * (i % 2), 1.66, c, l)
    v = velo((.10, YP + .10, .02), -.10, 1.22); v.rotation_euler.x = math.radians(-7)
    for s, x in ((-1, a), (1, b)):   # portes pliantes grandes ouvertes
        o = boite('pp', (0, -.02, .02), (.92, .02, h - .02), uni('#fff0d8', .5), .012); q = [boite('pp_p', (.10, -.032 if s > 0 else .018, z0), (.82, -.018 if s > 0 else .032, z1), uni('#ffe2b8', .5), .010) for z0, z1 in ((.16, .98), (1.12, 2.02))]
        for k in q: k.parent = o
        o.location = (x, YP - .05, 0); o.rotation_euler.z = math.radians(-98 if s < 0 else -82)
    for i, (R, c) in enumerate(((1.15, '#ff8a5a'), (.98, '#ffe2a8'))): cylindre('tap', (0, .85, .004 * i), R, R, .008, uni(c, .95), 60, .003)
    FAC._lampe('pl_h', 66, 2.0, (1, .92, .80), (0, .4, 2.68)); FAC._lampe('pl_d', 92, 2.6, (1, .95, .88), (-.7, -2.4, 2.3), (62, 0, -12)); FAC._lampe('pl_i', 9, .5, (1, .86, .62), (0, YP + .35, 1.80), (20, 0, 0))
    return {'g': (-.55, 1.25, 0), 'c': (0, 1.15, 0), 'd': (.55, 1.25, 0), 'velo': v, 'vise': (.10, YP + .1, .55)}


def lumiere(sc, lieu='entree'):
    if lieu != 'pente': FAC.lumiere(sc, 'soir')
    else:
        vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = 0


def part_gateau(pos=(0, 0, 0), rot=0.0, r=.165, angle=44):
    """Une part de gâteau aux fraises (pointe en pos, tourne avec rot) : biscuit, confiture, crème, fraise. Renvoie l'objet parent (à déplacer ou animer)."""
    v = NT.lier(bpy.data.objects.new('part', None)); n = 8; A = [math.radians(-angle / 2 + angle * i / n) for i in range(n + 1)]
    for z0, z1, c, q in ((0, .046, '#e8a45a', 1.0), (.046, .058, '#ff6f9a', 1.012), (.058, .100, '#e8a45a', 1.0), (.100, .128, '#fff3e2', 1.03)):
        P = [(0, 0)] + [(q * r * math.cos(a), q * r * math.sin(a)) for a in A]; k = len(P); V = [(x, y, z) for z in (z0, z1) for x, y in P]; F = [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
        me = bpy.data.meshes.new('part'); me.from_pydata(V, [], F); me.materials.append(uni(c, .6)); o = NT.lier(bpy.data.objects.new('part', me)); b = o.modifiers.new('b', 'BEVEL'); b.width = .004; b.segments = 2; o.parent = v
    for o in (boule('part_f', (r * .66, 0, .148), .026, uni('#e8203a', .25), (1, 1, 1.15), 18), boule('part_c', (r * .30, 0, .134), .016, uni('#ffffff', .5), seg=12)): o.parent = v
    v.location = pos; v.rotation_euler.z = rot; return v


def gateau(pos, manque=0, assiette=True):
    """Le gâteau rond de Mamie (8 parts), dont « manque » parts déjà servies, sur son plat à pied."""
    x, y, z = pos; O = []
    if assiette: O += [cylindre('plat', (x, y, z), .10, .06, .045, uni('#7fc4ff', .3), 32, .006), cylindre('plat_h', (x, y, z + .045), .215, .225, .016, uni('#f4f7ff', .25), 44, .005)]; z += .061
    return O + [part_gateau((x + .006 * math.cos(a), y + .006 * math.sin(a), z), a) for a in [math.radians(-90 + 45 * (i + .5)) for i in range(manque, 8)]]


def assiette(pos, coul='#7fc4ff', r=.13): x, y, z = pos; return [cylindre('assiette', (x, y, z), r * .65, r, .014, uni(coul, .3), 40, .004), cylindre('assiette_c', (x, y, z + .010), r * .78, r * .80, .005, uni('#ffffff', .3), 40, .001)]


if __name__ == '__main__':   # contrôle : python decor_mamie.py sortie_dir pct entree|pente|placard
    import sys
    from mathutils import Vector
    out, pct, q = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 24
    if q == 'entree': P = entree(sc, 24, [(0, 'hiver'), (1, 'ete'), (2, 'automne'), (3, 'hiver')]); lumiere(sc); nuit(P, 24, [(0, False), (4, True)]); heures(P, 24, [(0, 18, 10), (4, 3, 20)]); PO.ouvrir(P, 24, [(0, 0), (1.9, 0), (2, 85), (2.9, 85), (3, 0)])
    else: P = {'pente': pente, 'placard': placard}[q](sc); lumiere(sc, q); q == 'pente' and velo(P['velo'], 0, 1.3)
    for n in ('g', 'd'): cylindre('perso', P[n], .22, .16, 1.72, uni('#a85aa0' if n == 'd' else '#2f9e4a', .7), 24, .05)
    V = {'entree': [('large', (0, -1.7, 1.5), (.15, 2, 1.35), 24, 0), ('duo', (.1, -.6, 1.5), (.25, 2, 1.4), 26, 1), ('ouverte', (.1, -.4, 1.5), (0, 3, 1.35), 24, 2.5), ('coin', (1.3, .75, 1.25), P.get('coin'), 26, 0), ('tel', (1.72, 1.60, 1.12), (1.85, 2.4, .86), 28, 0), ('nuit', (1.2, .35, 1.35), (1.50, 2.6, 1.15), 24, 4.5)],
         'pente': [('large', (0, -1.9, 1.6), (0, 3, 1.1), 24, 0), ('duo', (-.1, -.6, 1.55), (.1, 2, 1.3), 26, 0), ('bas', (-.9, .3, 1.9), (0, 8, -1.0), 24, 0)], 'placard': [('large', (0, -1.5, 1.5), (0, 2.2, 1.15), 24, 0), ('duo', (0, -.6, 1.5), (0, 2.2, 1.2), 26, 0), ('velo', (-.2, .75, .95), (.10, 2.3, .55), 26, 0)]}[q]
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(pct); c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; c.transparent_max_bounces = 32; r.image_settings.file_format = 'JPEG'
    for n, p, v, l, t in V:
        sc.frame_set(int(t * 24) + 1); ca = bpy.data.objects.new(n, bpy.data.cameras.new(n)); sc.collection.objects.link(ca); ca.location = p; ca.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); ca.data.lens = l; ca.data.sensor_fit = 'HORIZONTAL'; ca.data.sensor_width = 24; sc.camera = ca; r.filepath = f'{out}/{q}_{n}.jpg'; bpy.ops.render.render(write_still=True)
