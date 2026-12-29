"""Le salon de la famille le soir : porte d'entrée, commode, canapé, porte de TA chambre, façon TOI (29/12), Shorts ET longues :

    import decor_salon_papa as SP
    P = SP.salon(sc, '20:00')                       # P['entree'] : sur le pas de la porte ; P['papa'], P['toi'] : debout face à face ; P['canape'] : assis ; P['commode'] (x, y, z) ; P['chambre'] : devant ta porte
    SP.ouvrir(P['porte'], fps, [(0, 88), (2.4, 0)]) # porte d'entrée (à gauche) ; P['porte_ch'] : celle de ta chambre (à droite)
    SP.lumiere(sc)
    SP.enveloppe(pos, rot, dehors=.05)              # l'enveloppe « SON VOYAGE », billets qui dépassent
On filme vers +Y. De gauche à droite : entrée (x = -1,55), commode (x = -.35), canapé (x = 1,15), chambre (x = 2,85).
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import matieres_peintes as MP
import nature_toi as NT
from decor_canape import sofa
from decor_fac import _lampe, lumiere as _lum
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import _dehors, boule

R90 = math.pi / 2; TMP = '/tmp/decor_salon_papa'; ENCRE = '#2b2470'; Y, H, XG, XD = 3.0, 2.7, -2.5, 3.7


def _porte(xc, coul, clair, l=.92, hp=2.05, plaque=None):
    """Porte sur gonds à gauche, face vers -Y. Rend son axe."""
    a, b = xc - l / 2, xc + l / 2; cr = uni('#fff3e0', .5); [boite('po_c', p, q, cr, .014) for p, q in (((a - .10, Y - .06, 0), (a, Y + .12, hp + .10)), ((b, Y - .06, 0), (b + .10, Y + .12, hp + .10)), ((a - .10, Y - .06, hp), (b + .10, Y + .12, hp + .10)))]
    L = [boite('po', (a + .005, Y - .02, .02), (b - .005, Y + .03, hp - .005), uni(coul, .45), .012)] + [boite('po_p', (x0, Y - .035, z0), (x1, Y - .015, z1), uni(clair, .45), .014) for x0, x1 in ((a + .10, xc - .05), (xc + .05, b - .10)) for z0, z1 in ((.18, .86), (1.06, 1.88))] + [boule('po_b', (b - .09, Y - .07, .98), .042, uni('#ffc62e', .22, .8, .05)), tuyau('po_t', [(b - .09, Y - .02, .98), (b - .09, Y - .07, .98)], .015, uni('#ffc62e', .22, .8), 10)]
    if plaque:
        os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (640, 360), '#ffd23a'); d = ImageDraw.Draw(im); d.rectangle([14, 14, 626, 346], outline=ENCRE, width=14); d.text((320, 184), plaque, font=_font(130), fill=ENCRE, anchor='mm'); im.save(f'{TMP}/pl.png'); L.append(image('po_pl', f'{TMP}/pl.png', .44, .2475, (xc, Y - .040, 1.62), (R90, .06, 0), emit=.12))
    e = NT.lier(bpy.data.objects.new('po_axe', None)); e.location = (a, Y, 0); bpy.context.view_layer.update()
    for o in L: o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
    return e


def ouvrir(axe, fps, cles):
    """cles = [(seconde, degrés)] : la porte s'ouvre vers l'extérieur de la pièce (vers +Y). Pour un saut à une coupe : deux clés, (t - .06, avant), (t, après)."""
    for t, a in cles: axe.rotation_euler.z = math.radians(a); axe.keyframe_insert('rotation_euler', index=2, frame=int(round(t * fps)) + 1)


def enveloppe(pos, rot=(R90, 0, 0), dehors=.05, l=.26, mot=('SON', 'VOYAGE'), emit=.05):
    """Enveloppe kraft écrite à la main, billets verts qui dépassent en haut."""
    os.makedirs(TMP, exist_ok=True); W, HH = 900, 600; im = Image.new('RGB', (W, HH), '#f2c98a'); d = ImageDraw.Draw(im); d.line([(0, 0), (W / 2, 210), (W, 0)], fill='#c8965a', width=10); [d.text((W / 2, 330 + 150 * i), t, font=_font(160), fill=ENCRE, anchor='mm') for i, t in enumerate(mot)]; im.save(f'{TMP}/env.png')
    h = l * HH / W; r = NT.lier(bpy.data.objects.new('env', None)); O = [boite('env_b', (-l / 2, -h / 2, -.008), (l / 2, h / 2, 0), uni('#e0b070', .8), .002), image('env_i', f'{TMP}/env.png', l * .985, h * .98, (0, 0, .005), (0, 0, 0), emit=emit)]
    for k in range(4): a, b = -.085 + .012 * k, h / 2 - .06 + dehors - .009 * k; O += [boite('env_bi', (a, b - .06, -.006 + .0012 * k), (a + .15, b + .05, -.0052 + .0012 * k), uni(('#6ac86a', '#7fd67a')[k % 2], .7), .001), boite('env_bj', (a + .055, b + .012, -.0051 + .0012 * k), (a + .095, b + .038, -.0048 + .0012 * k), uni('#eafbe0', .7), 0)]
    for o in O: o.parent = r
    r.location = pos; r.rotation_euler = rot; return r


def salon(sc, heure='20:00'):
    os.makedirs(TMP, exist_ok=True); cr = uni('#fff3e0', .5); bo = MP.matiere('planches', '#b8743a', .45, (0, 90, 0)); mu = MP.matiere('crepi', '#ffb98a', .8, varie=.08); or_ = uni('#ffc62e', .22, .8, .05); fo = uni('#2b2f5a', .4, .3)
    PO = ((-1.55, .92), (2.85, .92)); boite('sol', (XG, -4, -.1), (XD, Y, 0), MP.matiere('planches', '#c88a50', .6), 0); bords = [XG, PO[0][0] - .47, PO[0][0] + .47, PO[1][0] - .47, PO[1][0] + .47, XD]
    [boite('mur', (bords[i], Y, 0), (bords[i + 1], Y + .1, H), mu, 0) for i in (0, 2, 4)]; [boite('mur', (x - .48, Y, 2.05), (x + .48, Y + .1, H), mu, 0) for x, _ in PO]; [boite('mur', (min(x, x + s * .1), -4, 0), (max(x, x + s * .1), Y, H), mu, 0) for x, s in ((XG, -1), (XD, 1))]; boite('plaf', (XG, -4, H), (XD, Y, H + .1), uni('#fff0e0', .9, 0, .04), 0)
    [boite('pli', (bords[i] + (.1 if i else 0), Y - .025, 0), (bords[i + 1] - (.1 if i < 4 else 0), Y, .13), cr, .01) for i in (0, 2, 4)]; boite('cor', (XG, Y - .05, H - .09), (XD, Y, H), cr, .012); [boite('ray', (x, Y - .003, .13), (x + .10, Y + .001, H - .09), uni('#ffc79e', .85), 0) for x in np.arange(XG + .1, XD, .42) if not any(abs(x + .05 - q) < .64 for q, _ in PO)]
    # dehors : nuit, neige et maisons allumées ; ta chambre : bleu nuit
    image('nuit', _dehors(f'{TMP}/dehors_{os.getpid()}.png'), 3.2, 3.2, (PO[0][0], Y + 1.6, 1.2), (R90, 0, 0), emit=.85); boite('pal', (PO[0][0] - 1, Y, -.1), (PO[0][0] + 1, Y + 1.6, -.004), uni('#dfe6ff', .9), 0); boite('ch_f', (2.0, Y + 1.6, 0), (XD, Y + 1.7, H), uni('#3f4fa8', .8), 0); boite('ch_s', (2.0, Y, -.1), (XD, Y + 1.6, -.004), uni('#7a5a8a', .8), 0); _lampe('ch_l', 12, .6, (.6, .7, 1), (2.85, Y + .9, 2.3))
    p1, p2 = _porte(PO[0][0], '#2f6fc8', '#4a8ae0'), _porte(PO[1][0], '#3fae5a', '#5ac876', plaque='PRIVÉ'); boite('paill', (PO[0][0] - .40, Y - .62, .002), (PO[0][0] + .40, Y - .12, .016), uni('#a8683a', .95), .004)
    # portemanteau, commode, horloge, photos
    boite('pat', (-.98, Y - .04, 1.62), (-.80, Y, 1.70), bo, .008); boule('pat_b', (-.89, Y - .08, 1.66), .024, or_)
    boite('co', (-.80, Y - .44, .08), (.12, Y - .02, .86), bo, .02); boite('co_h', (-.83, Y - .47, .86), (.15, Y, .90), uni('#8a4a24', .4), .012); [boite('co_t', (-.76, Y - .455, z), (.08, Y - .43, z + .21), uni('#d08a4a', .45), .012) for z in (.12, .37, .62)]; [boule('co_b', (x, Y - .47, z + .105), .020, or_, seg=12) for x in (-.55, -.13) for z in (.12, .37, .62)]
    im = Image.new('RGB', (900, 380), '#1c1030'); d = ImageDraw.Draw(im); d.text((450, 186), heure, font=_font(290), fill='#ffd23a', anchor='mm'); q = f'{TMP}/h.png'; im.save(q); boite('ho', (-.74, Y - .30, .905), (-.44, Y - .16, 1.05), uni('#e8303a', .35), .03, seg=4); image('ho_i', q, .255, .1077, (-.59, Y - .302, .978), (R90, 0, 0), emit=1.2)
    from decor_appart import _portrait
    try: ph = _portrait('papa_toi', [(180, 1.0, '#3f6fb8', '#4a3626', False, True), (335, .74, '#2f9e4a', '#3a2416', False, False)], '#ffe0a0')
    except Exception as ex: print('portrait', ex); ph = None
    if ph: w = .52; boite('ph_c', (-.33 - w / 2 - .035, Y - .035, 1.36), (-.33 + w / 2 + .035, Y - .005, 1.36 + w + .07), bo, .012); image('ph', ph, w, w, (-.33, Y - .042, 1.395 + w / 2), (R90, 0, 0), emit=.15)
    cylindre('lp', (.0, Y - .22, .90), .06, .045, .04, or_, 24, .005); cylindre('lp_t', (.0, Y - .22, .94), .012, .012, .15, or_, 10); cylindre('lp_a', (.0, Y - .22, 1.07), .13, .085, .17, uni('#ffe08a', .6, 0, 2.4), 28); _lampe('lp_l', 12, .2, (1, .80, .48), (.0, Y - .42, 1.18), genre='POINT')
    # canapé, tapis, table basse, plante, lampadaire, fenêtre
    sofa(1.18, 2.42, 1.9, '#6a62d8', ('#ffd23a', '#ff8a7a')); cylindre('tapis', (.55, 1.15, .001), 1.35, 1.35, .012, uni('#ff8a7a', .95), 60, .003); cylindre('tapis2', (.55, 1.15, .010), 1.12, 1.12, .008, uni('#fff0d0', .95), 60, .002); cylindre('tapis3', (.55, 1.15, .014), .96, .96, .008, uni('#ffb07a', .95), 60, .002)
    a, b, z0, z1 = .72, 1.62, 1.28, 2.24; image('vue', _dehors(f'{TMP}/dehors_{os.getpid()}.png'), b - a, z1 - z0, ((a + b) / 2, Y - .010, (z0 + z1) / 2), (R90, 0, 0), emit=.85); [boite('fen', p, q, cr, .010) for p, q in (((a - .06, Y - .06, z0 - .06), (a, Y, z1 + .06)), ((b, Y - .06, z0 - .06), (b + .06, Y, z1 + .06)), ((a, Y - .06, z1), (b, Y, z1 + .06)), ((a - .08, Y - .12, z0 - .07), (b + .08, Y, z0)), (((a + b) / 2 - .018, Y - .045, z0), ((a + b) / 2 + .018, Y, z1)))]
    for s in (-1, 1): [cylindre('rid', ((a + b) / 2 + s * (.52 + .05 * i), Y - .09 - .015 * (i % 2), .95), .040, .036, 1.46, uni('#e8504a', .85), 14) for i in range(4)]
    tuyau('rid_t', [(a - .22, Y - .09, 2.42), (b + .22, Y - .09, 2.42)], .014, or_, 10); pot('pl', (2.26, 2.72, 0), .13, .26, ('#3f9a5a', '#6fc46a', '#9ae07a'), 7, '#ffd23a')
    _lampe('sp_h', 42, 1.7, (1, .86, .66), (.5, 1.0, H - .06)); _lampe('sp_g', 26, 1.0, (1, .86, .66), (-1.5, 1.2, H - .06)); _lampe('sp_d', 22, 1.0, (1, .86, .66), (2.85, 1.2, H - .06)); _lampe('sp_v', 60, 2.8, (1, .93, .85), (-.4, -2.5, 2.2), (64, 0, -8))
    return {'porte': p1, 'porte_ch': p2, 'entree': (-1.55, 2.55, 0), 'papa': (-.42, 1.55, 0), 'toi': (.46, 1.60, 0), 'canape': (1.18, 1.86, .10), 'commode': (-.30, Y - .30, .90), 'chambre': (2.70, 2.10, 0)}


def lumiere(sc): _lum(sc, 'jour'); sc.world.node_tree.nodes['Background'].inputs[1].default_value = .34


if __name__ == '__main__':   # contrôle : python decor_salon_papa.py sortie_dir pct
    import sys
    from plans_toi import controle
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = salon(sc); lumiere(sc); ouvrir(P['porte'], 24, [(0, 80)]); x, y, z = P['commode']; enveloppe((x, y - .02, z + .088), (R90 - .16, 0, 0)); [cylindre('perso', P[q], .24, .17, 1.72 if q != 'canape' else 1.3, uni(c, .7), 24, .05) for q, c in (('papa', '#3f6fb8'), ('canape', '#2f9e4a'))]
    controle(sc, sys.argv[1], int(sys.argv[2]), [('sa1', (.35, -1.2, 1.5), (.35, 3, 1.35), 23), ('sa2', (-1.45, -.2, 1.5), (-1.45, 3, 1.4), 25), ('sa3', (2.6, -.1, 1.5), (2.7, 3, 1.4), 25), ('sa4', (-.30, 1.55, 1.25), (-.30, 2.7, .98), 26)])
