"""Intérieurs du village de Valbrume façon TOI (28/12) : de VRAIES pièces à quatre murs, la caméra peut se retourner.

    import decor_village_interieurs as VI
    P = VI.poste(sc) ; VI.mairie(sc) ; VI.cuisine(sc, chaud=False) ; VI.chambre(sc, 'soir') ; VI.coiffeur(sc) ; VI.boulangerie(sc, four=True)
    VI.lumiere(sc, 'jour' | 'soir')
Repère : pièce centrée en (0, 0), sol à z = 0 ; mur du fond (nord) en y = +D. _mur(cap, fn) construit fn() comme si c'était le mur nord puis le tourne :
180 = mur sud (la porte de la rue), 90 = ouest, -90 = est. Les vues par les fenêtres sont des images de la vraie place (exemples/peur/vues).
"""
import math
import os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_fac as FAC
import decor_village as DV
import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import boule
from decor_village import affiche, groupe, noms, quad

R90 = math.pi / 2; ENCRE = '#2b2470'; VUES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exemples', 'peur', 'vues'); _l = FAC._lampe


def _vue(o):
    """La vue par une fenêtre brille d'elle-même et ignore les lampes de la pièce : jamais brûlée."""
    nt = o.data.materials[0].node_tree; b = nt.nodes['Principled BSDF']; [nt.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0; return o


def _mur(cap, fn, *a, **k):
    av = noms(); r = fn(*a, **k); groupe('mur', av, (0, 0, 0), cap); return r


def _coque(X, D, H, murs, sol, plafond='#fff2dc', plinthe='#fbf3e6', moulure=True):
    """Sol, plafond et quatre murs (murs = une matière, ou quatre : nord, est, sud, ouest), plinthes et corniche."""
    if not isinstance(murs, (list, tuple)): murs = [murs] * 4
    boite('sol', (-X - .2, -D - .2, -.1), (X + .2, D + .2, 0), sol, 0); boite('plafond', (-X - .2, -D - .2, H), (X + .2, D + .2, H + .1), uni(plafond, .9, 0, .12), 0)
    boite('m_n', (-X, D, 0), (X, D + .2, H), murs[0], 0); boite('m_s', (-X, -D - .2, 0), (X, -D, H), murs[2], 0); boite('m_e', (X, -D, 0), (X + .2, D, H), murs[1], 0); boite('m_o', (-X - .2, -D, 0), (-X, D, H), murs[3], 0); pl = uni(plinthe, .55)
    for z0, z1, e in ((0, .13, .03), (H - .09, H, .05)) if moulure else ((0, .13, .03),): boite('pl', (-X, D - e, z0), (X, D, z1), pl, .01); boite('pl', (-X, -D, z0), (X, -D + e, z1), pl, .01); boite('pl', (X - e, -D, z0), (X, D, z1), pl, .01); boite('pl', (-X, -D, z0), (-X + e, D, z1), pl, .01)


def _fenetre(D, x0, x1, z0, z1, vue, cadre='#fbf3e6', rideau=None, emit=1.0, petits=True, nb=1):
    """Fenêtre dans le mur nord : image de la place derrière, dormant, petits bois, tablette, rideaux froncés."""
    c = uni(cadre, .5); L, H = x1 - x0, z1 - z0; p = os.path.join(VUES, vue + '.jpg'); r = L / H; im = Image.open(p); w, h = im.size; q = min(w, h * r), min(h, w / r); im = im.crop((int((w - q[0]) / 2), int(h - q[1]) // 2, int((w + q[0]) / 2), int((h + q[1]) / 2))); os.makedirs(DV.TMP, exist_ok=True); f = f'{DV.TMP}/vue_{vue}_{round(r * 100)}.png'; im.save(f)
    _vue(image('fe_vue', f, L, H, ((x0 + x1) / 2, D - .012, (z0 + z1) / 2), (R90, 0, 0), emit=emit))
    for a, b in (((x0 - .08, D - .08, z0 - .08), (x0, D, z1 + .08)), ((x1, D - .08, z0 - .08), (x1 + .08, D, z1 + .08)), ((x0, D - .08, z1), (x1, D, z1 + .08)), ((x0 - .13, D - .16, z0 - .09), (x1 + .13, D, z0))): boite('fe', a, b, c, .012)
    if petits: [boite('fe_v', (x0 + L * (i + 1) / (nb + 1) - .02, D - .06, z0), (x0 + L * (i + 1) / (nb + 1) + .02, D, z1), c, .006) for i in range(nb)]; boite('fe_h', (x0, D - .055, z0 + H * .5 - .018), (x1, D, z0 + H * .5 + .018), c, .006)
    if rideau:
        ri = uni(rideau, .85); zt = z1 + .20; tuyau('fe_t', [(x0 - .32, D - .13, zt), (x1 + .32, D - .13, zt)], .014, uni('#ffd23a', .3, .6)); [boule('fe_tb', (x, D - .13, zt), .035, uni('#ffd23a', .3, .6), seg=12) for x in (x0 - .34, x1 + .34)]
        for s in (0, 1):
            V = []; n, k = 30, 10; a0 = x0 - .30 if s == 0 else x1 - .10
            for i in range(n + 1):
                for j in range(k + 1): u, v = i / n, j / k; pince = 1 - .38 * math.sin(math.pi * min(1, v * 1.25)) ** 2 * (v > .02); W = .40 * pince; x = (a0 + u * W) if s == 0 else (a0 + .40 - W + u * W); V.append((x, D - .13 + .028 * math.cos(u * 2 * math.pi * 5), zt - .02 - v * (zt - z0 + .16)))
            me = bpy.data.meshes.new('fe_r'); me.from_pydata(V, [], [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)]); me.materials.append(ri); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); NT.lier(bpy.data.objects.new('fe_r', me))


def _porte(D, x0, x1, h=2.15, bois='#b8482e', vitre=None, cadre='#fbf3e6', ouverte=0, vue=None, nom='porte'):
    """Porte pleine à panneaux, ou vitrée (vitre = nom d'une vue). Rend l'objet qui pivote."""
    c = uni(cadre, .5); m = MP.matiere('planches', bois, .5); L = x1 - x0; [boite('po_c', a, b, c, .012) for a, b in (((x0 - .10, D - .07, 0), (x0, D, h + .10)), ((x1, D - .07, 0), (x1 + .10, D, h + .10)), ((x0 - .10, D - .07, h), (x1 + .10, D, h + .10)))]
    if ouverte: boite('po_n', (x0, D - .012, 0), (x1, D - .002, h), uni('#4a3a48', .9), 0)
    av = noms()
    if vitre:
        [boite('po_m', a, b, m, .012) for a, b in (((0, -.05, .01), (.13, 0, h - .01)), ((L - .13, -.05, .01), (L, 0, h - .01)), ((0, -.05, .01), (L, 0, .62)), ((0, -.05, h - .16), (L, 0, h - .01)))]; im = Image.open(os.path.join(VUES, vitre + '.jpg')); w, H = im.size; q = H * (L - .26) / (h - .78); im = im.crop((int(w * .5 - q / 2), 0, int(w * .5 + q / 2), H)); f = f'{DV.TMP}/porte_{vitre}.png'; os.makedirs(DV.TMP, exist_ok=True); im.save(f); _vue(image('po_vue', f, L - .26, h - .78, (L / 2, -.012, .62 + (h - .78) / 2), (R90, 0, 0), emit=1.0)); boite('po_b', (.13, -.055, 1.30), (L - .13, -.01, 1.35), m, .006)
    else: boite('po_m', (0, -.045, .01), (L, 0, h - .01), m, .012); [boite('po_p', (a, -.062, z0), (b, -.04, z1), MP.matiere('planches', bois, .5, clarte=1.15), .014) for a, b in ((.10, L / 2 - .05), (L / 2 + .05, L - .10)) for z0, z1 in ((.18, .92), (1.08, h - .16))]
    boule('po_b', (L - .08, -.09, 1.02), .036, uni('#ffd23a', .25, .8), seg=14); cylindre('po_r', (L - .08, -.045, 1.02), .045, .045, .012, uni('#ffd23a', .25, .8), 18, .002, (0, -1, 0)); return groupe(nom, av, (x0, D - .01, 0), -ouverte)


def cadre(nom, pos, L=.42, H=.54, img=None, dos=False, bois='#8a5a3a', rot=0, emit=.2):
    """Cadre au mur. dos=True : retourné, on voit le carton, les agrafes et la ficelle. Rend l'objet complet (on peut le retourner : rotation Z)."""
    av = noms(); b = MP.matiere('planches', bois, .5); e = .045; [boite('ca_m', p, q, b, .008) for p, q in (((-L / 2 - e, -.035, -H / 2 - e), (-L / 2, 0, H / 2 + e)), ((L / 2, -.035, -H / 2 - e), (L / 2 + e, 0, H / 2 + e)), ((-L / 2, -.035, H / 2), (L / 2, 0, H / 2 + e)), ((-L / 2, -.035, -H / 2 - e), (L / 2, 0, -H / 2)))]
    if dos:
        boite('ca_d', (-L / 2, -.022, -H / 2), (L / 2, -.012, H / 2), uni('#c89a68', .95), .003); [boite('ca_ag', (x - .012, -.030, z - .006), (x + .012, -.020, z + .006), uni('#c8d0e0', .3, .7), .002) for x in (-L * .36, 0, L * .36) for z in (-H / 2 + .02, H / 2 - .02)]; tuyau('ca_fi', [(-L / 2 + .02, -.032, H * .22), (0, -.034, H * .34), (L / 2 - .02, -.032, H * .22)], .005, uni('#f0e0c0', .8), 6); [boule('ca_vi', (s * (L / 2 - .02), -.032, H * .22), .012, uni('#c8d0e0', .3, .7), seg=10) for s in (-1, 1)]; boite('ca_et', (-.07, -.026, -H * .22), (.07, -.021, -H * .10), uni('#fff6e2', .9), .002)
    elif img: image('ca_i', img, L, H, (0, -.014, 0), (R90, 0, 0), emit=emit)
    r = groupe(nom, av, pos, rot); return r


def chaise(nom, pos, cap=0, bois='#c8803f', assise='#e8503a'):
    av = noms(); b = MP.matiere('planches', bois, .5, (0, 90, 0)); [cylindre('ch_p', (x, y, 0), .022, .028, .45, b, 14, .004) for x in (-.19, .19) for y in (-.18, .18)]; boite('ch_a', (-.23, -.22, .44), (.23, .22, .48), b, .015); boite('ch_c', (-.20, -.19, .48), (.20, .19, .52), uni(assise, .9), .018); [cylindre('ch_m', (x, .20, .46), .022, .02, .52, b, 14, .004) for x in (-.19, .19)]; [boite('ch_t', (-.20, .185, z), (.20, .215, z + .07), b, .01) for z in (.62, .74, .90)]; return groupe(nom, av, pos, cap)


def _suspension(x, y, H, coul='#ff7a4a', z=2.25, e=5):
    tuyau('su_f', [(x, y, H), (x, y, z + .24)], .009, uni(ENCRE, .5)); cylindre('su', (x, y, z), .21, .06, .24, uni(coul, .4), 28, .01); boule('su_a', (x, y, z + .03), .075, uni('#fff0c0', .3, 0, e), seg=18)


def colis(pos, t=(.4, .3, .28), cap=0, ruban='#ffc62e', nom='colis', texte=True):
    av = noms(); x, y, z = t; g = int(abs(sum(pos)) * 97) % 3; boite('co', (-x / 2, -y / 2, 0), (x / 2, y / 2, z), uni(('#d9a866', '#c8925a', '#e4bc80')[g], .8), .012); boite('co_r', (-.03, -y / 2 - .003, -.0), (.03, y / 2 + .003, z + .003), uni(ruban, .5), .002)
    if texte: boite('co_e', (x * .12, -y / 2 - .004, z * .42), (x * .42, -y / 2 - .001, z * .80), uni('#ffffff', .8), 0); [boite('co_l', (x * .15, -y / 2 - .006, z * (.70 - .09 * i)), (x * (.38 - .05 * i), -y / 2 - .003, z * (.72 - .09 * i)), uni(ENCRE, .8), 0) for i in range(3)]
    return groupe(nom, av, pos, cap)


def _calendrier(mois='OCTOBRE', payes=('OCTOBRE', 'NOVEMBRE', 'DÉCEMBRE')):
    os.makedirs(DV.TMP, exist_ok=True); W, H = 900, 1200; im = Image.new('RGB', (W, H), '#fffaf0'); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 470], fill='#ffc62e')
    d.ellipse([610, 60, 800, 250], fill='#fff0b0'); d.polygon([(0, 470), (200, 250), (420, 470)], fill='#e0803a'); d.polygon([(240, 470), (520, 190), (840, 470)], fill='#c85a2e'); d.polygon([(560, 470), (780, 300), (900, 400), (900, 470)], fill='#f0a040'); d.rectangle([330, 330, 450, 470], fill='#fff0d8'); d.polygon([(310, 335), (390, 260), (470, 335)], fill='#8a3a2a')
    d.rectangle([0, 470, W, 640], fill='#e8402e'); d.text((W / 2, 555), mois, font=_font(140), fill='#ffffff', anchor='mm'); [d.text((90 + 120 * i, 690), 'LMMJVSD'[i], font=_font(56), fill='#22409a', anchor='mm') for i in range(7)]
    for j in range(1, 32):
        c, r = (j + 2) % 7, (j + 2) // 7; x, y = 90 + 120 * c, 770 + 84 * r; d.text((x, y), str(j), font=_font(54), fill=ENCRE if c < 5 else '#e8402e', anchor='mm')
        if j < 5: d.line([x - 36, y - 30, x + 36, y + 30], fill='#e8402e', width=9); d.line([x - 36, y + 30, x + 36, y - 30], fill='#e8402e', width=9)
        if j == 5: d.ellipse([x - 46, y - 40, x + 46, y + 40], outline='#3f8ed0', width=8)
    p = f'{DV.TMP}/calendrier.png'; im.save(p); return p


def poste(sc, heure='jour', pile=True):
    """Bureau de poste jaune et bleu : guichet, mur de casiers pleins de lettres, calendrier d'octobre, colis en piles, porte vitrée sur la place."""
    X, D, H = 3.7, 3.7, 3.15; soir = heure != 'jour'; vu = 'nuit' if soir else 'jour'; ja, bl, bc = uni('#ffc62e', .45), uni('#2f55b8', .45), uni('#fff6e2', .5); bo = MP.matiere('planches', '#c8803f', .45, (0, 90, 0)); bf = MP.matiere('planches', '#e0a05a', .5); cr = MP.matiere('crepi', '#ffe7ae', .8, varie=.07); g = np.random.default_rng(5)
    _coque(X, D, H, cr, MP.matiere('damier', None, .8, varie=.05)); [boite('lam', a, b, bl, .006) for a, b in (((-X, D - .02, .13), (X, D, 1.0)), ((X - .02, -D, .13), (X, D, 1.0)), ((-X, -D, .13), (-X + .02, D, 1.0)))]; [boite('lis', a, b, ja, .008) for a, b in (((-X, D - .04, 1.0), (X, D, 1.06)), ((X - .04, -D, 1.0), (X, D, 1.06)), ((-X, -D, 1.0), (-X + .04, D, 1.06)))]
    def nord():
        x0, x1, z0, z1, nx, nz = -3.25, .95, 1.12, 2.66, 11, 5; boite('cs_f', (x0, D - .05, z0), (x1, D - .02, z1), uni('#8a5a34', .8), 0)
        [boite('cs_m', (x0 + (x1 - x0) * i / nx - .014, D - .34, z0), (x0 + (x1 - x0) * i / nx + .014, D, z1), bo, .004) for i in range(nx + 1)]; [boite('cs_h', (x0 - .03, D - .35, z0 + (z1 - z0) * j / nz - .014), (x1 + .03, D, z0 + (z1 - z0) * j / nz + .014), bo, .004) for j in range(nz + 1)]
        w, h = (x1 - x0) / nx, (z1 - z0) / nz
        for i in range(nx):
            for j in range(nz):
                a, b = x0 + w * i + .03, z0 + h * j + .016
                if g.random() < .14: continue
                for k in range(g.integers(2, 6)): e = .045 + .008 * k; boite('le', (a + .05 * k, D - .31 + g.uniform(0, .04), b), (a + .05 * k + .035, D - .06, b + g.uniform(.15, .24)), uni(('#ffffff', '#fff0d0', '#ffd9a8', '#cfe6ff', '#ffc8c8')[g.integers(0, 5)], .8), .002)
        boite('cs_e', (x0, D - .36, z1 + .02), (x1, D - .02, z1 + .26), ja, .015); image('cs_t', affiche('tri', [('TRI DU COURRIER', 130, 80)], 1500, 160, '#ffc62e', '#22409a'), 2.2, .235, ((x0 + x1) / 2, D - .365, z1 + .14), (R90, 0, 0), emit=.2)
        image('cal', _calendrier(), .62, .826, (1.50, D - .02, 1.78), (R90, 0, 0), emit=.25); cylindre('cal_c', (1.50, D - .02, 2.21), .02, .02, .04, uni('#c8d0e0', .3, .7), 12, 0, (0, -1, 0)); _porte(D, 2.25, 3.15, 2.15, '#2f55b8'); image('pr', affiche('prive', [('ÉTAGE', 90, 62)], 380, 124, '#fff6e2', '#22409a', '#22409a'), .34, .111, (2.70, D - .075, 1.72), (R90, 0, 0), emit=.2)
    _mur(0, nord)
    # guichet
    y0, y1 = 1.35, 1.98; boite('gu', (-2.9, y0, 0), (1.15, y1, .98), ja, .02); [boite('gu_p', (-2.8 + .665 * i, y0 - .022, .12), (-2.22 + .665 * i, y0, .86), uni('#ffd96a', .45), .016) for i in range(6)]; boite('gu_h', (-2.98, y0 - .08, .98), (1.23, y1 + .05, 1.05), bo, .015); boite('gu_b', (-2.9, y0 - .03, 0), (1.15, y0, .10), bl, .008)
    boite('ba', (-2.55, y0 + .15, 1.05), (-2.10, y1 - .08, 1.12), uni('#c8d0e0', .3, .5), .01); boite('ba2', (-2.60, y0 + .12, 1.14), (-2.05, y1 - .05, 1.16), uni('#e8eef6', .3, .4), .006); boite('ba3', (-2.45, y0 + .10, 1.05), (-2.20, y0 + .15, 1.12), uni('#22304a', .4, 0, .3), .006); colis((-2.32, y0 + .33, 1.16), (.34, .26, .20))
    cylindre('so', (.60, y0 + .20, 1.05), .055, .06, .018, bo, 22, .003); boule('so_c', (.60, y0 + .20, 1.075), .048, uni('#ffd23a', .2, .8), (1, 1, .75), 20); boule('so_b', (.60, y0 + .20, 1.118), .010, uni('#ffd23a', .2, .8), seg=8); cylindre('ta', (.88, y0 + .30, 1.05), .035, .03, .05, uni(ENCRE, .5), 16, .004); cylindre('ta_m', (.88, y0 + .30, 1.10), .014, .022, .07, bo, 14, .004); boite('ta_e', (.96, y0 + .22, 1.05), (1.10, y0 + .38, 1.075), uni('#3a4468', .6), .006)
    [boite('li', (-1.55 + .012 * i, y0 + .38 + .01 * i, 1.05 + .012 * i), (-1.25 + .012 * i, y0 + .56, 1.06 + .012 * i), uni(('#ffffff', '#fff0d0', '#cfe6ff')[i % 3], .8), .002) for i in range(7)]; cylindre('st', (-1.75, y0 + .22, 1.05), .045, .045, .11, uni('#e8503a', .5), 18, .004); [tuyau('st_c', [(-1.75 + .01 * i, y0 + .22, 1.10), (-1.77 + .03 * i, y0 + .20 + .01 * i, 1.26)], .007, uni(('#2f55b8', '#3fae5a', '#ffc62e')[i], .5), 6) for i in range(3)]
    def ouest():
        for z in (1.18, 1.72, 2.26): boite('et', (-1.7, D - .44, z), (2.4, D, z + .035), bo, .008)
        x = -1.6; k = 0
        for z in (1.215, 1.755, 2.295):
            x = -1.55
            while x < 2.1: w = g.uniform(.28, .46); colis((x + w / 2, D - .23, z), (w, .30, g.uniform(.20, .40)), 0, ('#ffc62e', '#e8503a', '#3f8ed0')[k % 3]); x += w + g.uniform(.04, .12); k += 1
        image('af', affiche('colis', [('UN COLIS ?', 130, 130), ('UN SOURIRE !', 130, 290)], 900, 420, '#3f8ed0', '#ffffff', '#ffffff'), 1.0, .467, (-2.5, D - .012, 1.8), (R90, 0, 0), emit=.2)
    _mur(90, ouest)
    if pile:
        for (x, y), L in (((-3.1, -.6), 4), ((-2.65, -1.25), 3), ((-3.15, -1.6), 2), ((-2.45, -.35), 2)):
            z = 0
            for i in range(L): t = (.62 - .06 * i, .50 - .04 * i, .38 - .03 * i); colis((x + .03 * (-1) ** i, y, z), t, (-1) ** i * (6 + 3 * i), ('#ffc62e', '#e8503a', '#3f8ed0')[(i + L) % 3]); z += t[2] + .003
    def est():
        image('af2', affiche('valb', [('VALBRUME', 150, 120), ('SES MONTAGNES, SON MARCHÉ', 60, 640)], 900, 720, '#7ec8f0', '#ffffff', '#ffffff', dessin=lambda d, w, h: (d.polygon([(0, 560), (260, 250), (520, 560)], fill='#4a8a5a'), d.polygon([(300, 560), (600, 200), (900, 560)], fill='#3a7a4e'), d.rectangle([0, 560, w, h], fill='#e8803a'))), 1.35, 1.08, (.6, D - .012, 1.86), (R90, 0, 0), emit=.2)
        boite('bq', (-.4, D - .52, .40), (1.6, D - .06, .46), bo, .015); [boite('bq_p', (x, D - .48, 0), (x + .06, D - .10, .42), bl, .01) for x in (-.3, 1.44)]; boite('bq_d', (-.4, D - .10, .62), (1.6, D - .05, .92), bo, .015); boite('ho', (-1.7, D - .06, 1.80), (-1.1, D - .01, 2.40), bl, .10); cylindre('ho_c', (-1.4, D - .06, 2.10), .25, .25, .015, bc, 40, .004, (0, -1, 0)); a = math.radians(60); tuyau('ho_h', [(-1.4, D - .085, 2.10), (-1.4 + .13 * math.cos(a), D - .085, 2.10 + .13 * math.sin(a))], .011, uni(ENCRE, .5), 6); tuyau('ho_m', [(-1.4, D - .09, 2.10), (-1.4, D - .09, 2.30)], .008, uni(ENCRE, .5), 6)
    _mur(-90, est); pot('pl', (3.2, 2.9, 0), .24, .42, ('#58ae50', '#3f8f2c', '#8fd06a'), 5, '#2f55b8'); pot('pl2', (3.25, -3.1, 0), .26, .46, ('#58ae50', '#3f8f2c', '#8fd06a'), 9, '#ffc62e')
    def sud(): _porte(D, -.55, .55, 2.25, '#2f55b8', 'sol_' + vu); _fenetre(D, 1.15, 3.0, .85, 2.35, 'sol_' + vu, '#2f55b8', None, 1.0, True, 1); _fenetre(D, -3.0, -1.15, .85, 2.35, 'sol_' + vu, '#2f55b8', None, 1.0, True, 1); boule('cl', (.30, D - .12, 2.40), .05, uni('#ffd23a', .2, .8), seg=14)
    _mur(180, sud); boite('pai', (-.7, -3.3, .0), (.7, -2.5, .018), uni('#c8503a', .9), .006)
    for x, y in ((-1.7, 1.6), (.4, 1.6), (0, -1.4)): _suspension(x, y, H, '#2f55b8', 2.45, 6 if soir else 4)
    e = (1, .86, .62) if soir else (1, .95, .84); _l('po_h', 150, 2.6, e, (-.4, .4, 3.05)); _l('po_n', 60, 1.8, e, (-1.2, 2.7, 3.0)); _l('po_s', 75, 2.4, e, (0, -2.4, 3.0)); _l('po_f', 34 if not soir else 14, 1.8, (.82, .92, 1) if not soir else (.5, .6, 1), (1.6, -3.4, 1.7), (88, 0, 0))
    return {'guichet': (-.75, 2.45, 0), 'devant': (-.55, .55, 0), 'comptoir': (-.75, 1.62, 1.05), 'piles': (-2.5, -.9, 0), 'calendrier': (1.50, 3.68, 1.78), 'banc': (3.25, -.6, .46), 'porte': (0, -3.0, 0), 'casiers': (-1.1, 3.0, 0)}


def mairie(sc, lampe=True):
    """Le bureau du maire, la nuit : boiseries, bibliothèque, lampe de banquier, grande fenêtre sur la place derrière le fauteuil."""
    X, D, H = 3.3, 3.3, 3.3; bo = MP.matiere('planches', '#8a4a2a', .45); b2 = MP.matiere('planches', '#a8602e', .5, (0, 90, 0)); mu = MP.matiere('crepi', '#7a3a48', .8, varie=.06); do = uni('#ffd23a', .25, .7); g = np.random.default_rng(8)
    _coque(X, D, H, mu, MP.matiere('planches', '#b8743a', .6), '#f0dcc0', '#6a3420')
    for cap in (0, 90, -90, 180): _mur(cap, lambda: [boite('lb', (x, D - .035, .13), (x + .50, D, 1.12), bo, .008) for x in np.arange(-X, X - .3, .52)] + [boite('lh', (-X, D - .06, 1.12), (X, D, 1.19), bo, .012)])
    def nord():
        _fenetre(D, -.85, .85, .95, 2.60, 'mairie_nuit', '#8a4a2a', '#a82a3a', 1.1, True, 1)
        for s, c in ((-1, ('#2f55b8', '#ffffff', '#e8402e')), (1, ('#22409a', '#22409a', '#22409a'))):   # drapeaux sur hampe
            x = s * 1.62; tuyau('dr_h', [(x, D - .25, 0), (x, D - .25, 2.55)], .018, do, 8); boule('dr_b', (x, D - .25, 2.58), .035, do, seg=12); [quad('dr', [(x + .02 + .13 * i, D - .25 - .03 * (i % 2), 2.45 - .05 * i), (x + .15 + .13 * i, D - .25 - .03 * ((i + 1) % 2), 2.40 - .05 * i), (x + .12 + .10 * i, D - .24, 1.25 - .04 * i), (x + .02 + .10 * i, D - .24, 1.30 - .04 * i)], uni(c[i], .8)) for i in range(3)]
        os.makedirs(DV.TMP, exist_ok=True)
    _mur(0, nord)
    def bib():
        x0, x1 = -2.1, 2.1; boite('bi_f', (x0, D - .06, 0), (x1, D - .02, 2.85), uni('#4a2418', .8), 0); [boite('bi_m', (x - .03, D - .38, 0), (x + .03, D, 2.88), b2, .008) for x in np.linspace(x0, x1, 4)]
        for z in (.10, .68, 1.24, 1.80, 2.34, 2.86):
            boite('bi_p', (x0, D - .38, z), (x1, D, z + .035), b2, .006)
            if z > 2.8: continue
            for c in range(3):
                a = x0 + .05 + (x1 - x0) / 3 * c; b = a + (x1 - x0) / 3 - .1
                while a < b - .05:
                    if g.random() < .08: a += .12; continue
                    w, h = g.uniform(.035, .07), g.uniform(.30, .46); boite('lv', (a, D - .30, z + .035), (a + w, D - .07, z + .035 + h), uni(('#a82a3a', '#2f55b8', '#2f7a4a', '#c8923a', '#6a3a6a', '#e8d8b0')[g.integers(0, 6)], .7), .004); boite('lv_o', (a + .004, D - .303, z + .07 + h * .6), (a + w - .004, D - .298, z + .085 + h * .6), do, 0); a += w + .004
    _mur(90, bib)
    def est(): p = affiche('ville', [('VALBRUME', 80, 60)], 700, 520, '#e8d8a8', '#6a3420', '#6a3420', dessin=lambda d, w, h: (d.line([(60, 300), (240, 260), (420, 340), (640, 280)], fill='#3f8ed0', width=22), [d.rectangle([90 + 60 * i, 150 + 46 * (i % 4), 126 + 60 * i, 178 + 46 * (i % 4)], fill=('#c8503a', '#e0a040')[i % 2]) for i in range(9)], [d.rectangle([110 + 60 * i, 390 + 30 * (i % 2), 146 + 60 * i, 416 + 30 * (i % 2)], fill=('#c8503a', '#7a5ab0')[i % 2]) for i in range(8)])); cadre('plan', (0, D, 1.98), 1.35, 1.0, p); [cadre('dip', (s * 1.25, D, 1.98), .40, .52, affiche('dip', [('MAIRE', 90, 110), ('DE L’ANNÉE', 60, 210), ('20 ANS', 70, 330)], 400, 520, '#fff6e2', '#8a3a2a', '#ffc62e')) for s in (-1, 1)]; boite('bu', (-1.6, D - .5, 0), (1.6, D - .04, .84), b2, .02); [boite('bu_t', (-1.52 + .78 * i, D - .52, .12), (-.82 + .78 * i, D - .49, .74), bo, .012) for i in range(4)]; [cylindre('co_p', (x, D - .28, .84), .07, .03, .06, do, 18, .004) and cylindre('co_t', (x, D - .28, .90), .04, .11, .20, do, 24, .006) for x in (-1.1, .2)]; pot('fo', (1.1, D - .28, .84), .11, .18, ('#58ae50', '#3f8f2c', '#8fd06a'), 4, '#a82a3a')
    _mur(-90, est); _mur(180, lambda: _porte(D, -.55, .55, 2.35, '#8a4a2a', cadre='#6a3420'))
    # tapis, bureau, fauteuils
    boite('ta', (-1.9, -1.9, .002), (1.9, 1.9, .016), uni('#a82a3a', .95), .006); boite('ta2', (-1.7, -1.7, .010), (1.7, 1.7, .020), uni('#ffc88a', .95), .006); boite('ta3', (-1.58, -1.58, .014), (1.58, 1.58, .024), uni('#8a2433', .95), .006)
    y0, y1 = .55, 1.35; [boite('bu_c', (a, y0 + .06, .02), (b, y1 - .04, .74), b2, .015) for a, b in ((-1.15, -.60), (.60, 1.15))]; boite('bu_f', (-.60, y0 + .06, .22), (.60, y0 + .11, .74), bo, .01); boite('bu_h', (-1.25, y0, .74), (1.25, y1, .81), b2, .02); boite('bu_s', (-.55, y0 + .10, .808), (.55, y1 - .10, .816), uni('#2f6a4a', .8), .004); [boite('bu_p', (a, y0 + .038, z), (b, y0 + .062, z + .20), bo, .012) for a, b in ((-1.09, -.66), (.66, 1.09)) for z in (.08, .30, .52)]
    av = noms(); boite('ti', (.64, y1 - .06, .54), (1.11, y1 - .03, .71), bo, .010); boule('ti_b', (.875, y1 - .01, .625), .022, do, seg=12); boite('ti_f', (.66, y1 - .50, .54), (1.09, y1 - .06, .56), b2, .004); [boite('ti_c', (x, y1 - .50, .55), (x + .015, y1 - .06, .68), b2, .003) for x in (.66, 1.075)]; tiroir = groupe('tiroir', av)   # côté du maire : glisse vers +Y
    cylindre('lb_s', (-.88, .98, .81), .11, .10, .025, do, 28, .006); cylindre('lb_p', (-.88, .98, .83), .012, .012, .30, do, 12); cylindre('lb_a', (-1.04, .98, 1.15), .085, .085, .32, uni('#2f9a5a', .3, 0, .30 if lampe else .1), 28, .02, (1, 0, 0)); boite('tel', (.72, .80, .81), (1.02, 1.08, .87), uni('#22202e', .4), .02); tuyau('tel_c', [(.70, .94, .93), (.78, .94, .96), (.96, .94, .96), (1.04, .94, .93)], .024, uni('#22202e', .4), 10); boite('sb', (-.16, .62, .815), (.16, .70, .87), do, .008); image('sb_t', affiche('sb', [('M. VASSEUR', 80, 60)], 520, 120, '#ffd23a', '#4a2418'), .30, .055, (0, .618, .843), (R90, 0, 0), emit=.2)
    [boite('pa', (.30 + .01 * i, .84, .815 + .006 * i), (.52 + .01 * i, 1.12, .820 + .006 * i), uni('#fff6e2', .9), .001) for i in range(4)]
    boite('fa', (-.36, 1.95, .28), (.36, 2.55, .52), uni('#8a2433', .6), .06); boite('fa_d', (-.38, 2.42, .40), (.38, 2.62, 1.42), uni('#8a2433', .6), .07); [boite('fa_b', (s * .42 - .07, 1.95, .50), (s * .42 + .07, 2.55, .72), uni('#6a1c28', .6), .05) for s in (-1, 1)]; [boule('fa_c', (x, 2.415, z), .014, do, seg=8) for x in (-.2, 0, .2) for z in (.75, .98, 1.21)]; cylindre('fa_p', (0, 2.25, .04), .05, .05, .26, uni('#4a2418', .5), 14)
    chaise('ch', (-.15, -.75, 0), 180, '#8a4a2a', '#8a2433')
    if lampe: _l('ma_l', 20, .22, (1, .80, .48), (-.88, .98, 1.08), (0, 0, 0)); _l('ma_h', 78, 2.4, (1, .78, .52), (-.3, .2, 3.15))
    _l('ma_f', 34, 1.5, (.50, .62, 1), (0, 3.1, 1.8), (90, 0, 0)); _l('ma_d', 62, 2.6, (.80, .72, 1), (0, -2.9, 2.6), (52, 0, 0))
    return {'maire': (0, 1.62, 0), 'fauteuil': (0, 2.15, .52), 'toi': (-.15, -.35, 0), 'chaise': (-.15, -.75, .52), 'bureau': (0, .95, .816), 'fenetre': (0, 2.75, 0), 'porte': (0, -2.7, 0), 'tiroir': tiroir}


def cuisine(sc, chaud=False, photo=None, envers=False):
    """La cuisine de madame Rose. chaud=False : 12 degrés, lumière bleutée, poêle éteint ; True : le radiateur marche, tout est doré. photo = image dans le cadre."""
    X, D, H = 3.0, 3.0, 2.85; bo = MP.matiere('planches', '#d8985a', .45, (0, 90, 0)); cr = uni('#fff0dc', .5); ve = uni('#6fb89a', .5); ro = uni('#e87a8a', .6); os.makedirs(DV.TMP, exist_ok=True)
    im = Image.new('RGB', (1024, 1024), '#ffe9c8'); d = ImageDraw.Draw(im)   # papier peint à petites fleurs
    for i in range(8):
        for j in range(8):
            x, y = 64 + 128 * i + (64 if j % 2 else 0), 64 + 128 * j; [d.ellipse([x + 17 * math.cos(a) - 11, y + 17 * math.sin(a) - 11, x + 17 * math.cos(a) + 11, y + 17 * math.sin(a) + 11], fill=('#f09aa8', '#f4b860')[(i + j) % 2]) for a in np.arange(0, 6.2, 2 * math.pi / 5)]; d.ellipse([x - 9, y - 9, x + 9, y + 9], fill='#fff6d0'); d.ellipse([x + 24, y + 22, x + 46, y + 34], fill='#8fc48a')
    im.save(f'{DV.TMP}/papier.png')
    _coque(X, D, H, uni('#ffe9c8', .9), MP.matiere('damier', None, .7, varie=.05), '#fff2dc'); [_mur(c, lambda c=c: [image(f'pap{c}{k}', f'{DV.TMP}/papier.png', 1.5, 1.72, (-X + .75 + 1.5 * k, D - .004, 1.90), (R90, 0, 0), emit=.05) for k in range(4)] + [boite('so_b', (-X, D - .02, .13), (X, D, 1.0), ve, .004), boite('so_l', (-X, D - .045, 1.0), (X, D, 1.06), cr, .008)] + [boite('so_r', (x, D - .026, .16), (x + .03, D - .016, .98), uni('#8fd0b4', .5), .002) for x in np.arange(-X + .1, X, .24)]) for c in (0, 90, -90, 180)]
    def nord():
        _fenetre(D, -.55, .85, 1.18, 2.25, 'haut_jour', '#fff0dc', '#e87a8a', 1.0, True, 1); boite('jar', (-.6, D - .30, 1.10), (.9, D - .02, 1.16), cr, .01); [pot(f'ge{i}', (-.35 + .5 * i, D - .17, 1.16), .075, .11, ('#e8402e', '#ff7a50', '#c82a2a'), i + 2, '#c8623a') for i in range(3)]
        # radiateur en fonte sous la fenêtre
        fo = uni('#fff6e8', .35, .1) if not chaud else uni('#ffe9d0', .35, .1); [boite('ra', (-.42 + .115 * i, D - .20, .20), (-.33 + .115 * i, D - .06, .92), fo, .035) for i in range(11)]; [tuyau('ra_t', [(-.45, D - .13, z), (.88, D - .13, z)], .024, fo, 10) for z in (.27, .85)]; cylindre('ra_r', (.93, D - .13, .24), .035, .035, .06, uni('#e8503a', .4), 16, .006, (1, 0, 0)); tuyau('ra_p', [(.96, D - .13, .27), (1.02, D - .13, .20), (1.02, D - .13, 0)], .016, uni('#c87a4a', .3, .6), 8)
        # thermomètre
        boite('th', (1.10, D - .035, 1.32), (1.32, D - .005, 1.98), bo, .02); boite('th_v', (1.19, D - .045, 1.45), (1.23, D - .03, 1.90), uni('#ffffff', .2), .008); k = .36 if chaud else .20; boite('th_r', (1.197, D - .049, 1.42), (1.223, D - .04, 1.42 + .42 * (k + .12)), uni('#e8202e', .3), .004); boule('th_b', (1.21, D - .042, 1.42), .028, uni('#e8202e', .3), seg=14); image('th_t', affiche('th' + str(chaud), [('21°' if chaud else '12°', 150, 90)], 260, 180, '#fff6e2' if chaud else '#cfe6ff', '#c8402e' if chaud else '#22409a'), .16, .11, (1.21, D - .04, 1.96), (R90, 0, 0), emit=.3)
        # évier et buffet haut
        boite('ev', (-2.95, D - .62, 0), (-.85, D, .88), cr, .015); [boite('ev_p', (-2.88 + .69 * i, D - .64, .10), (-2.27 + .69 * i, D - .61, .80), ro, .014) and boule('ev_b', (-2.34 + .69 * i, D - .66, .62), .022, uni('#ffd23a', .3, .6), seg=10) for i in range(3)]; boite('ev_h', (-2.97, D - .66, .88), (-.83, D, .94), bo, .012); boite('ev_c', (-2.0, D - .52, .90), (-1.35, D - .14, .945), uni('#c8d8e8', .2, .5), .02); tuyau('ev_r', [(-1.68, D - .08, .94), (-1.68, D - .08, 1.20), (-1.68, D - .24, 1.24), (-1.68, D - .28, 1.16)], .017, uni('#c8d0e0', .15, .8), 10)
        boite('eh', (-2.95, D - .34, 1.62), (-.95, D, 1.66), bo, .01); boite('eh2', (-2.95, D - .34, 2.10), (-.95, D, 2.14), bo, .01); [cylindre('as', (-2.75 + .30 * i, D - .10, 1.80), .13, .13, .015, uni(('#ffffff', '#cfe6ff', '#ffe0e4')[i % 3], .3), 28, .004, (0, -1, .25)) for i in range(6)]; [cylindre('bo', (-2.75 + .27 * i, D - .16, 2.14), .075, .075, .19, uni(('#e8503a', '#ffb21e', '#8a5ad0', '#5ac878')[i % 4], .3), 20, .008) and cylindre('bo_c', (-2.75 + .27 * i, D - .16, 2.33), .08, .08, .03, cr, 20, .005) for i in range(7)]
        # cuisinière
        boite('cu', (1.72, D - .62, 0), (2.50, D - .02, .88), cr, .02); boite('cu_f', (1.80, D - .64, .16), (2.42, D - .61, .62), uni('#3a3a4a', .3, 0, .0 if not chaud else .15), .02); tuyau('cu_p', [(1.82, D - .68, .68), (2.40, D - .68, .68)], .013, uni('#c8d0e0', .2, .8), 8); [cylindre('cu_b', (1.84 + .13 * i, D - .645, .79), .028, .024, .03, uni('#e8503a', .4), 14, .004, (0, -1, 0)) for i in range(5)]; [cylindre('cu_g', (x, y, .88), .095, .095, .014, uni('#2b2b3a', .6), 24, .003) for x in (1.93, 2.29) for y in (D - .46, D - .18)]; cylindre('ca', (1.93, D - .46, .895), .105, .115, .15, uni('#e8503a', .3), 28, .012); cylindre('ca_c', (1.93, D - .46, 1.045), .117, .09, .03, uni('#e8503a', .3), 28, .006); boule('ca_b', (1.93, D - .46, 1.09), .02, uni('#2b2b3a', .5), seg=10); boite('ho', (1.68, D - .5, 1.95), (2.54, D, 2.12), cr, .03)
    _mur(0, nord)
    def ouest(): cadre('photo', (.35, D, 1.72), .62, .78, photo or affiche('photo_', [('?', 200, 300)], 500, 630, '#cfe6ff', ENCRE), dos=envers, emit=.3); boite('co', (-1.6, D - .42, 0), (-.5, D - .02, .92), bo, .02); [boite('co_t', (-1.53 + .52 * i, D - .44, .12), (-1.06 + .52 * i, D - .41, .82), MP.matiere('planches', '#e8b070', .5), .012) for i in range(2)]; boite('ra', (-1.40, D - .30, .92), (-.95, D - .12, 1.20), uni('#c8623a', .5), .03); cylindre('ra_h', (-1.27, D - .305, 1.06), .08, .08, .01, uni('#ffe2a8', .6), 24, .002, (0, -1, 0)); pot('fl', (-.70, D - .22, .92), .06, .14, ('#ffd23a', '#ffffff', '#ff8a5a'), 3, '#3f8ed0'); [cadre(f'pp{i}', (1.3 + .5 * i, D, 1.55 + .28 * (i % 2)), .28, .34, affiche(f'cl{i}', [('CLASSE', 50, 40), ('19' + str(78 + 6 * i), 50, 300)], 300, 360, ('#ffe0a0', '#cfe6ff', '#ffd0d8')[i], ENCRE, dessin=lambda d, w, h: [(d.ellipse([30 + 62 * k, 120 + 60 * (k % 2), 78 + 62 * k, 168 + 60 * (k % 2)], fill='#f7dcc8'), d.rectangle([34 + 62 * k, 168 + 60 * (k % 2), 74 + 62 * k, 222 + 60 * (k % 2)], fill=('#e8503a', '#3f8ed0', '#3fae5a', '#ffc62e')[k])) for k in range(4)])) for i in range(3)]
    _mur(90, ouest)
    def est():   # porte-manteau (celui qu'elle prend pour toi)
        x = .5; tuyau('pm', [(x, D - .55, 0), (x, D - .55, 1.80)], .028, bo, 12); [tuyau('pm_b', [(x, D - .55, 1.62), (x + .20 * math.cos(a), D - .55 + .20 * math.sin(a), 1.74)], .016, bo, 8) for a in np.arange(.4, 6.4, 1.57)]; [tuyau('pm_p', [(x, D - .55, .16), (x + .26 * math.cos(a), D - .55 + .26 * math.sin(a), .02)], .02, bo, 8) for a in np.arange(.4, 6.4, 1.57)]; cylindre('pm_c', (x + .02, D - .55, 1.80), .15, .15, .02, uni('#6a4a38', .8), 28, .006); boule('pm_c2', (x + .02, D - .55, 1.82), .10, uni('#6a4a38', .8), (1, 1, .85), 20)
        if chaud: cylindre('pm_m', (x + .06, D - .62, .72), .24, .10, .90, uni('#8a5ab0', .9), 20, .03)
        else: cylindre('pm_e', (x - .12, D - .66, 1.05), .05, .045, .55, uni('#3f8ed0', .9), 14, .02)
        image('cale', affiche('dimanche', [('DIMANCHE', 80, 70), ('18 H', 170, 230)], 420, 360, '#fff6e2', '#e8402e', '#e8402e'), .40, .343, (-.7, D - .012, 1.75), (R90, 0, 0), emit=.2)
    _mur(-90, est); _mur(180, lambda: (_porte(D, -.50, .50, 2.12, '#3f8ed0'), _fenetre(D, 1.2, 2.3, 1.1, 2.1, 'sol_jour', '#fff0dc', '#e87a8a')))
    # table ronde, nappe à carreaux, chaises
    n = 96; [cylindre('na', (0, .55, .735), .74, .74, .012, uni('#fff6ee', .9), 64, .004)]; V = [];
    for i in range(n + 1): a = 2 * math.pi * i / n; r = .74 + .035 * math.sin(9 * a); V += [(.74 * math.cos(a), .55 + .74 * math.sin(a), .742), (r * 1.03 * math.cos(a), .55 + r * 1.03 * math.sin(a), .50 + .03 * math.sin(9 * a + 1))]
    me = bpy.data.meshes.new('na_b'); me.from_pydata(V, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]); me.materials.append(uni('#e87a8a', .9)); me.polygons.foreach_set('use_smooth', [True] * n); NT.lier(bpy.data.objects.new('na_b', me)); [cylindre('na_r', (0, .55, .7475 + .0005 * i), R, R, .0012, uni(c, .9), 64) for i, (R, c) in enumerate(((.68, '#e87a8a'), (.64, '#e6dcd6'), (.30, '#e87a8a'), (.27, '#e6dcd6')))]; cylindre('ta_p', (0, .55, 0), .07, .05, .72, bo, 20, .01); cylindre('ta_s', (0, .55, 0), .30, .24, .05, bo, 32, .01)
    chaise('ch_g', (-.98, .62, 0), 90, '#d8985a', '#e87a8a'); chaise('ch_d', (.98, .62, 0), -90, '#d8985a', '#e87a8a'); _suspension(0, .55, H, '#e87a8a', 2.02, 4 if chaud else 2.0); [cylindre('tap', (0, .55, .001 + .003 * i), R, R, .005, uni(c, .95), 64) for i, (R, c) in enumerate(((1.45, '#6fb89a'), (1.30, '#fff0dc'), (1.15, '#e87a8a')))]
    if chaud: _l('cu_h', 72, 2.2, (1, .84, .58), (0, .4, 2.75)); _l('cu_d', 58, 2.4, (1, .88, .68), (0, -2.6, 2.4), (56, 0, 0)); _l('cu_r', 10, .8, (1, .6, .3), (.2, 2.6, .5), (80, 0, 0))
    else: _l('cu_h', 58, 2.2, (.66, .82, 1), (0, .4, 2.75)); _l('cu_d', 52, 2.4, (.72, .85, 1), (0, -2.6, 2.4), (56, 0, 0))
    _l('cu_f', 40, 1.2, (.80, .92, 1), (.15, 2.8, 1.75), (90, 0, 0)); return {'rose': (-.95, .95, 0), 'toi': (.95, .95, 0), 'chaise_rose': (-.98, .62, .50), 'chaise_toi': (.98, .62, .50), 'table': (0, .55, .752), 'photo': (-2.98, .35, 1.72), 'radiateur': (.2, 2.4, 0), 'porte': (0, -2.4, 0), 'fenetre': (.15, 2.2, 0), 'manteau': (2.45, -.5, 0)}


def chambre(sc, heure='soir', lampe=True):
    """Ta chambre au-dessus de la poste : mansarde bleue, petit lit, commode, grande fenêtre sur la place. lampe=False : éteinte, tout vient du lampadaire dehors."""
    X, D, H = 2.6, 2.7, 2.7; soir = heure != 'jour'; mu = MP.matiere('crepi', '#7f9cf2', .8, varie=.08); bo = MP.matiere('planches', '#c8803f', .45, (0, 90, 0)); cr = uni('#fbf3e6', .55); g = np.random.default_rng(3)
    _coque(X, D, H, mu, MP.matiere('planches', '#d09a5c', .7), '#ffe8cc'); [boite('pou', (-X, y - .08, H - .16), (X, y + .08, H + .02), MP.matiere('planches', '#a8602e', .5, (0, 90, 0)), .015) for y in (-1.6, 0, 1.6)]
    def nord(): _fenetre(D, -.95, .75, .95, 2.20, 'haut_' + ('nuit' if soir else 'jour'), '#fbf3e6', '#ffc62e', 1.25 if soir else 1.0, True, 1)
    _mur(0, nord)
    # lit contre le mur est, couette bleue et orange
    boite('li_c', (1.52, -.35, .12), (2.56, 1.92, .36), bo, .03); boite('li_t', (1.50, 1.88, .12), (2.58, 1.97, 1.02), bo, .035); boite('li_p', (1.50, -.42, .12), (2.58, -.35, .66), bo, .03); boite('li_m', (1.56, -.30, .36), (2.54, 1.86, .53), uni('#fbf6ff', .9), .05)
    n, k = 26, 14; V = []
    for i in range(n + 1):
        for j in range(k + 1): u, v = i / n, j / k; x = 1.47 + 1.12 * v; y = -.33 + 1.55 * u; b = min(1, 9 * v) ; z = .34 + .275 * b + .022 * math.sin(6 * u * math.pi) * math.sin(3 * v * math.pi) + .012 * g.random(); V.append((x, y, z))
    me = bpy.data.meshes.new('couette'); me.from_pydata(V, [], [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)]); [me.materials.append(uni(c, .9)) for c in ('#ff8a5a', '#ffd98a')]; me.polygons.foreach_set('material_index', [(i // 4) % 2 for i in range(n) for j in range(k)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); NT.lier(bpy.data.objects.new('couette', me)); boule('ore', (2.05, 1.58, .62), .30, uni('#ffffff', .9), (1.2, .68, .38), 26)
    boite('tn', (1.02, 1.55, 0), (1.44, 1.95, .50), uni('#ff8a5a', .5), .02); boite('tn_t', (1.07, 1.53, .24), (1.39, 1.56, .42), uni('#ffa27a', .5), .012); boule('tn_b', (1.23, 1.515, .33), .018, uni('#ffd23a', .3, .6), seg=10); cylindre('la_p', (1.23, 1.76, .50), .07, .05, .03, cr, 24, .005); cylindre('la_t', (1.23, 1.76, .53), .013, .013, .16, cr, 12); cylindre('la_a', (1.23, 1.76, .67), .15, .09, .18, uni('#ffe08a', .6, 0, 3.0 if lampe and soir else .15), 28)
    def ouest():
        _porte(D - .1, -2.2, -1.35, 2.05, '#e8a05a'); boite('com', (-.7, D - .58, 0), (.7, D - .12, .92), bo, .02); [boite('com_t', (-.64, D - .60, .08 + .27 * i), (.64, D - .57, .31 + .27 * i), MP.matiere('planches', '#e0a05a', .5, (0, 90, 0)), .014) and [boule('com_b', (s * .32, D - .615, .195 + .27 * i), .02, uni('#ffd23a', .3, .6), seg=10) for s in (-1, 1)] for i in range(3)]; boite('sac', (.05, D - .50, .92), (.45, D - .22, 1.30), uni('#e8503a', .8), .08); boite('mir', (-.45, D - .13, 1.15), (.05, D - .10, 1.85), bo, .03); boite('mir_v', (-.40, D - .14, 1.20), (0, D - .125, 1.80), uni('#b8dcf4', .05, .9), .02); boite('ar', (1.2, D - .70, 0), (2.4, D - .1, 2.15), MP.matiere('planches', '#e0a05a', .5), .02); [boite('ar_p', (1.24 + .58 * i, D - .725, .08), (1.78 + .58 * i, D - .70, 2.08), bo, .014) and boule('ar_b', (1.74 + .12 * i, D - .75, 1.08), .022, uni('#ffd23a', .3, .6), seg=10) for i in range(2)]
    _mur(90, ouest)
    def sud(): [image(f'af{i}', affiche(f'ch{i}', L, 420, 560, c, e, '#ffffff'), .52, .69, (x, D - .012, 1.65), (R90, r, 0), emit=.12) for i, (L, c, e, x, r) in enumerate((([('ROUTE 66', 90, 280)], '#ff8a5a', '#ffffff', -1.4, .05), ([('MON', 100, 220), ('1ER JOB', 90, 340)], '#ffc62e', ENCRE, -.6, -.04)))]; boite('etg', (.6, D - .26, 1.55), (2.2, D, 1.60), bo, .01); x = .7
    def est():   # le long du lit : lambris, une affiche du village, des ampoules en guirlande
        [boite('lam', (-D + .02 + .225 * i, X - .035, .12), (-D + .215 + .225 * i, X + .01, 1.12), uni(('#fbe3c0', '#f6d8ae')[i % 2], .7), .012) for i in range(24)]; boite('lam_h', (-D, X - .06, 1.12), (D, X + .01, 1.19), uni('#fff6e2', .55), .01)
        image('af_v', affiche('ch_v', [('BIENVENUE', 74, 90), ('VALBRUME', 104, 480), ('300 maisons', 50, 550)], 480, 620, '#2f9ad0', '#ffffff', '#ffffff', lambda d, w, h: (d.polygon([(40, 400), (170, 210), (300, 400)], fill='#ffd98a'), d.polygon([(190, 400), (320, 170), (450, 400)], fill='#ff8a5a'), d.ellipse([330, 130, 410, 210], fill='#fff0b0'))), .62, .80, (.75, X - .012, 1.78), (R90, .035, 0), emit=.10); image('af_c', affiche('ch_c', [('DODO', 130, 210)], 420, 420, '#ffc62e', ENCRE, '#ffffff'), .50, .50, (-.45, X - .012, 1.72), (R90, -.05, 0), emit=.10)
        P = [(-D + .1 + (2 * D - .2) * u, X - .05, 2.42 - .16 * abs(math.sin(3 * math.pi * u))) for u in np.linspace(0, 1, 49)]; tuyau('gl_f', P, .007, uni('#4a4458', .6)); [boule('gl_a', (q[0], q[1] - .01, q[2] - .05), .036, uni(('#ffd98a', '#ff9a6a', '#ffe6a8')[i % 3], .4, 0, 2.4 if soir and lampe else .3), (1, 1, 1.2), 12) for i, q in enumerate(P[1:-1:3])]
    _mur(-90, est)
    _mur(180, sud); [boite('liv', (-.75 - .075 * i, -D + .04, 1.60), (-.69 - .075 * i, -D + .22, 1.60 + g.uniform(.2, .3)), uni(('#e8503a', '#3f7ac8', '#2f9a4a', '#ffc21e', '#8a5ad0')[i % 5], .7), .004) for i in range(9)]; boule('glo', (-1.85, -D + .14, 1.74), .12, uni('#4fb4ff', .4)); [cylindre('tap', (-.25, .35, .001 + .004 * i), R, R, .006, uni(c, .95), 64) for i, (R, c) in enumerate(((1.10, '#5a4ab8'), (.95, '#ff8a5a'), (.76, '#ffd98a')))]; chaise('ch', (-1.2, 1.9, 0), 60, '#c8803f', '#ffc62e')
    if soir and lampe: _l('c_t', 9, .2, (1, .78, .45), (1.23, 1.5, .85)); _l('c_h', 72, 2.0, (1, .84, .60), (0, .2, 2.45)); _l('c_d', 48, 2.2, (1, .88, .74), (-.3, -2.4, 2.2), (56, 0, 0)); _l('c_f', 12, 1.0, (.55, .66, 1), (-.1, 2.5, 1.6), (90, 0, 0))
    elif soir: _l('c_f', 42, 1.0, (1, .80, .50), (-.1, 2.5, 1.9), (-78, 0, 0)); _l('c_d', 22, 2.4, (.55, .64, 1), (-.3, -2.4, 2.2), (56, 0, 0)); _l('c_h', 14, 2.0, (.55, .64, 1), (0, .2, 2.45))
    else: _l('c_h', 88, 2.0, (1, .96, .88), (0, .2, 2.45)); _l('c_f', 60, 1.2, (.90, .96, 1), (-.1, 2.5, 1.7), (88, 0, 0)); _l('c_d', 50, 2.2, (1, .95, .86), (-.3, -2.4, 2.2), (56, 0, 0))
    return {'milieu': (-.25, .35, 0), 'lit': (1.75, .75, .58), 'fenetre': (-.1, 2.05, 0), 'porte': (-2.1, -1.75, 0), 'oreiller': (2.05, 1.45, .72), 'chaise': (-1.2, 1.9, .52)}


def coiffeur(sc):
    """Le salon du coiffeur : fauteuil tourné vers la caméra (elle est à la place du miroir), vitrine sur la place au fond."""
    X, D, H = 2.7, 2.7, 2.95; ros, tur, cr = uni('#ff8ab0', .5), uni('#3fb0a8', .45), uni('#fff6ee', .5); bo = MP.matiere('planches', '#d8985a', .45, (0, 90, 0)); ch = uni('#c8d0e0', .18, .8)
    _coque(X, D, H, MP.matiere('crepi', '#ffd0dc', .8, varie=.06), MP.matiere('damier', None, .8, varie=.05)); [_mur(c, lambda: [boite('la', (-X, D - .02, .13), (X, D, .95), tur, .004), boite('ls', (-X, D - .045, .95), (X, D, 1.01), cr, .008)]) for c in (0, 90, -90)]
    _mur(0, lambda: (_fenetre(D, -2.35, .45, 1.05, 2.45, 'sol_jour', '#3fb0a8', None, 1.0, True, 2), _porte(D, 1.05, 2.05, 2.2, '#3fb0a8', 'sol_jour'), image('en', affiche('coif', [('RUEFFIOC', 150, 90)], 1100, 180, '#ffd0dc', '#c83a6a'), 1.9, .31, (-.95, D - .012, 2.72), (R90, 0, 0), emit=.4), boule('clo', (1.9, D - .1, 2.36), .05, uni('#ffd23a', .2, .8), seg=14)))
    def cote():
        for x in (-1.2, .3): boite('mi_c', (x - .48, D - .05, 1.12), (x + .48, D - .01, 2.30), cr, .03); boite('mi', (x - .42, D - .06, 1.18), (x + .42, D - .045, 2.24), uni('#b8dcf4', .04, .95), .02); [boule('mi_a', (x + s * .45, D - .07, z), .038, uni('#fff0c0', .3, 0, 5), seg=12) for s in (-1, 1) for z in (1.25, 1.50, 1.75, 2.0, 2.2)]; boite('ta', (x - .55, D - .38, .86), (x + .55, D - .02, .92), bo, .012); [cylindre('fl', (x - .42 + .13 * i, D - .20, .92), .035, .035, .12 + .05 * (i % 3), uni(('#ff5a8a', '#4fb4ff', '#ffd23a', '#7ed957', '#b06aff')[i % 5], .2), 16, .006) and cylindre('fb', (x - .42 + .13 * i, D - .20, 1.04 + .05 * (i % 3)), .016, .016, .04, cr, 10) for i in range(7)]
    _mur(90, cote)
    def est(): boite('et', (-1.6, D - .3, 1.35), (1.4, D, 1.39), bo, .008); boite('et2', (-1.6, D - .3, 1.85), (1.4, D, 1.89), bo, .008); [(boule('te', (-1.35 + .52 * i, D - .16, 1.52), .10, uni('#f7dcc8', .5), (1, .9, 1.2), 18), boule('pe', (-1.35 + .52 * i, D - .14, 1.60), .125, uni(('#5a3420', '#e8b04a', '#c8502a', '#2a2a2e', '#b06aff', '#ff8ab0')[i], .6), (1, .95, .8), 18)) for i in range(6)]; [boite('se', (-1.5 + .42 * i, D - .28, 1.89), (-1.15 + .42 * i, D - .04, 1.96 + .05 * (i % 3)), uni(('#ffffff', '#ff8ab0', '#8fd0c8')[i % 3], .95), .03) for i in range(7)]; image('ta', affiche('tarif', [('COUPE', 90, 90), ('12 €', 130, 230), ('BARBE', 90, 370), ('8 €', 130, 500)], 460, 600, '#fff6e2', '#c83a6a', '#c83a6a'), .55, .717, (2.0, D - .012, 1.7), (R90, 0, 0), emit=.2)
    _mur(-90, est)
    cylindre('fa_s', (0, .0, 0), .30, .28, .05, ch, 40, .012); cylindre('fa_p', (0, 0, .05), .06, .06, .30, ch, 20); boite('fa_a', (-.32, -.28, .35), (.32, .30, .50), uni('#e8405a', .35), .06); boite('fa_d', (-.31, .24, .48), (.31, .36, 1.05), uni('#e8405a', .35), .06); [boite('fa_b', (s * .38 - .05, -.22, .62), (s * .38 + .05, .28, .70), uni('#e8405a', .35), .035) and tuyau('fa_t', [(s * .38, 0, .42), (s * .38, 0, .64)], .02, ch, 8) for s in (-1, 1)]; boite('fa_r', (-.20, -.52, .16), (.20, -.38, .20), ch, .012)
    cylindre('ch_p', (-1.5, .7, 0), .25, .25, .03, ch, 5, .005); cylindre('ch_t', (-1.5, .7, 0), .02, .02, .75, ch, 12); [boite('ch_b', (-1.72, .5, z), (-1.28, .9, z + .03), tur, .02) for z in (.42, .75)]; [cylindre('ch_f', (-1.65 + .1 * i, .7, .78), .03, .03, .16, uni(('#ff5a8a', '#4fb4ff', '#ffd23a')[i], .2), 14, .005) for i in range(3)]; [tuyau('cv', [(.55 + .09 * math.cos(q * 2.4), .62 + .09 * math.sin(q * 2.4), .012), (.60 + .12 * math.cos(q), .60 + .10 * math.sin(q), .016)], .004, uni('#5a3420', .8), 5) for q in range(5)]
    [_suspension(x, .3, H, '#3fb0a8', 2.35, 4) for x in (-1.2, 1.2)]; _l('co_h', 92, 2.4, (1, .95, .88), (0, -.2, 2.85)); _l('co_d', 70, 2.4, (1, .95, .90), (0, -2.4, 2.4), (58, 0, 0)); _l('co_f', 55, 1.8, (.88, .95, 1), (-.9, 2.5, 1.8), (88, 0, 0))
    return {'fauteuil': (0, .02, .50), 'coiffeur': (.12, .62, 0), 'porte': (1.55, 2.2, 0), 'miroir': (0, -1.4, 1.5)}


def boulangerie(sc, four=True, soir=False):
    """« Chez Sandrine » : comptoir et pains de decor_boulangerie, le gros four à gauche (four=False : un carré propre par terre), la porte au sud, la vraie place par les vitres."""
    import decor_boulangerie as BO
    _pan = BO._panneau; BO._panneau = lambda L, n, *a, **k: _pan(['CHEZ SANDRINE'] if L == ['AU BON PAIN'] else L, n, *a, **k)
    try: P = BO.boulangerie(sc)
    finally: BO._panneau = _pan
    for o in list(bpy.data.objects):
        if o.name.split('.')[0] in ('rue_v', 'tb', 'tb_p', 'tasse', 'cr_t', 'plaf_x') or o.name.startswith(('ne_', 'neige', 'fl_n')): bpy.data.objects.remove(o)
    X, D, H = 3.4, 4.0, 3.2; mur = MP.matiere('crepi', '#ffdca0', .8, varie=.08); me = uni('#2f8f86', .5); v = 'sol_nuit' if soir else 'sol_jour'
    im = Image.open(os.path.join(VUES, v + '.jpg')); w, h = im.size; os.makedirs(DV.TMP, exist_ok=True); im.crop((0, 0, w, int(w * 2.6 / 3.5))).save(f'{DV.TMP}/bo_vue.png'); _vue(image('bo_vue', f'{DV.TMP}/bo_vue.png', 3.5, 2.6, (X + .02, 1.55, 1.3), (R90, 0, -R90), emit=1.0))
    boite('mur_s', (-X, -D - .2, 0), (X, -D, H), mur, 0); boite('lam_s', (-X, -D, 0), (X, -D + .03, 1.1), me, .004)
    _mur(180, lambda: (_porte(D - .03, -.55, .55, 2.25, '#2f8f86', v), _fenetre(D - .03, 1.2, 3.0, .95, 2.4, v, '#fff6e4', None, 1.0, True, 1), _fenetre(D - .03, -3.0, -1.2, .95, 2.4, v, '#fff6e4', None, 1.0, True, 1), boule('clochette', (.35, D - .16, 2.42), .055, uni('#ffd23a', .2, .8), seg=16)))
    av = noms(); x0, x1, y0, y1 = -3.28, -2.18, -.75, .85; st, no = uni('#c8d4e4', .22, .6), uni('#2b2b40', .5)   # le four : inox, trois portes vitrées qui rougeoient, manomètre, cheminée
    boite('fo', (x0, y0, .08), (x1, y1, 2.12), st, .05); [boite('fo_p', (x1 - .01, y0 + .10, .24 + .60 * i), (x1 + .03, y1 - .34, .74 + .60 * i), no, .02) and boite('fo_v', (x1 + .02, y0 + .18, .31 + .60 * i), (x1 + .04, y1 - .42, .67 + .60 * i), uni('#ff7a1a', .3, 0, .55), .01) and tuyau('fo_m', [(x1 + .08, y0 + .16, .70 + .60 * i + .035), (x1 + .08, y1 - .40, .70 + .60 * i + .035)], .016, uni('#ffd23a', .25, .7), 8) for i in range(3)]
    [cylindre('fo_b', (x1, y1 - .17, z), .05, .042, .04, uni('#e8503a', .4), 18, .006, (1, 0, 0)) for z in (.45, .70, 1.05)]; cylindre('fo_c', (x1, y1 - .17, 1.45), .10, .10, .03, uni('#fffaf0', .3), 28, .006, (1, 0, 0)); tuyau('fo_a', [(x1 + .035, y1 - .17, 1.45), (x1 + .035, y1 - .12, 1.50)], .008, uni('#e8303a', .4), 6); cylindre('fo_t', (-2.75, .05, 2.12), .16, .16, 1.10, st, 24, .01); [cylindre('fo_r', (x, y, 0), .05, .05, .08, no, 14, .004) for x in (x0 + .12, x1 - .12) for y in (y0 + .12, y1 - .12)]; fo = groupe('four', av)
    if not four: [setattr(o, 'hide_render', True) for o in fo.children]; boite('propre', (x0, y0, .001), (x1, y1, .010), MP.matiere('damier', '#ffffff', .8, varie=.0, clarte=1.25), 0); tuyau('propre_t', [(x0, y0, .012), (x1, y0, .012), (x1, y1, .012), (x0, y1, .012)], .008, uni('#c8a878', .9), 6); cylindre('trou', (-2.75, .05, H - .012), .17, .17, .01, no, 24, 0)
    _l('bo_sud', 70, 2.6, (1, .92, .80), (0, -2.6, 3.0)); return {**P, 'four': fo, 'carre': (-2.73, .05, .012), 'porte': (0, -3.2, 0), 'mur_file': (2.6, -1.6, 0), 'client': (-.62, 1.15, 0)}


def lumiere(sc, heure='jour'):
    """Ambiance douce ; les lampes sont posées par chaque pièce."""
    w = bpy.data.worlds.new('int_' + heure); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (1, .94, .86, 1) if heure == 'jour' else (.55, .55, .85, 1); b.inputs[1].default_value = .36 if heure == 'jour' else .22
    vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = 0


VUES_TEST = {'poste': [((.9, -2.9, 1.65), (-.6, 2.6, 1.35), 24), ((-2.6, 2.6, 1.7), (.8, -3, 1.2), 22), ((2.6, -.4, 1.6), (-3.2, .2, 1.3), 24)], 'mairie': [((.9, -2.7, 1.6), (-.2, 2.6, 1.25), 24), ((-1.6, 2.5, 1.7), (.8, -2.4, 1.1), 22)], 'cuisine': [((.4, -2.5, 1.55), (-.1, 2.6, 1.2), 24), ((2.3, -.6, 1.6), (-3, .5, 1.4), 26)], 'chambre': [((-.6, -2.4, 1.6), (.4, 2.4, 1.1), 22), ((1.9, 2.0, 1.6), (-1.8, -1.6, 1.1), 22)], 'boulangerie': [((.6, -3.4, 1.6), (-.7, 3, 1.35), 24), ((-.6, 3.3, 1.7), (.4, -3.8, 1.2), 22), ((2.6, -2.4, 1.6), (-3, .4, 1.1), 26)], 'coiffeur': [((-.1, -2.3, 1.45), (0, 2.4, 1.3), 24)]}

if __name__ == '__main__':   # contrôle : python decor_village_interieurs.py poste|mairie|… sortie [pct] [soir|chaud]
    import sys
    from mathutils import Vector
    q, out = sys.argv[1:3]; op = sys.argv[4] if len(sys.argv) > 4 else ''; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    {'poste': lambda: poste(sc, op or 'jour'), 'mairie': lambda: mairie(sc), 'cuisine': lambda: cuisine(sc, op == 'chaud'), 'chambre': lambda: chambre(sc, 'soir', op != 'noir'), 'coiffeur': lambda: coiffeur(sc), 'boulangerie': lambda: boulangerie(sc, op != 'vide')}[q](); lumiere(sc, 'soir' if q == 'mairie' or op in ('soir', 'noir') else 'jour')
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1920, 1080; r.resolution_percentage = int(sys.argv[3]) if len(sys.argv) > 3 else 40; c = sc.cycles; c.samples = 6; c.use_denoising = True; c.denoising_quality = 'FAST'; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for i, (p, v, l) in enumerate(VUES_TEST[q]): k = bpy.data.cameras.new('c'); k.lens = l; o = NT.lier(bpy.data.objects.new('c', k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/{q}{op}{i}.jpg'; bpy.ops.render.render(write_still=True)
