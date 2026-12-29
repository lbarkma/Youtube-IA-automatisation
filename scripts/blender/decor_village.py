"""Village français façon TOI (28/12) : la place de Valbrume, visible de tous les côtés, de jour, le soir ou la nuit.

    import decor_village as DV
    P = DV.place(sc, heure='jour')          # tout le décor ; P = points utiles (lampadaire, fontaine, étals, portes, arrêt de bus…)
    DV.lampadaire_histoire(...)             # posé par place() : P['lampe'].etat([(t, True), (t, False)], fps) l'allume et l'éteint
    DV.lumiere(sc, 'jour' | 'soir' | 'nuit')
    DV.voiture(pos, 'gendarme' | 'maire'), DV.remorque(pos), DV.camion(pos), DV.bus(pos)   # chaque véhicule = un objet vide à déplacer

Repère : façades nord en y = 9 (la mairie au milieu), façades sud en y = -9, maisons à l'est en x = 14 ; à l'ouest la place s'ouvre sur
la grande rue (y de -3,2 à 3,2), par où arrivent le bus et le camion. Le sol est à z = 0.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw

import decor_fac as FAC
import decor_maison_campagne as DM
import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import _font, image
from decor_maison_campagne import blocs, boite, cylindre, toit, tuyau, uni
from decor_salon_noel import boule

TMP = '/tmp/decor_village'; ENCRE = '#2b2470'; R90 = math.pi / 2
YF = 9.0
TUILES = (('#c4684a', '#d07c56', '#b5583e', '#dd9468', '#a8503a'), ('#8a5a4a', '#a06a52', '#7a4a3e', '#b07a5e'), ('#5f6a8a', '#707c9c', '#525c7a', '#8490ac'))   # terre cuite, brun, ardoise
# x0, largeur, hauteur de l'égout, mur ('pierre' ou couleur de crépi), bois, enseigne, store, toit
NORD = ((-13.6, 4.4, 5.9, '#ffe0a0', '#b8482e', 'BOULANGERIE', '#e8503a', 0), (-9.2, 3.8, 6.8, '#f4b896', '#3f8f86', 'COIFFEUR', '#e8709a', 1),
        (4.0, 4.2, 6.2, 'pierre', '#2f62c4', 'LA POSTE', '#ffc62e', 2), (8.2, 4.4, 6.9, '#f7cdb0', '#4a8a4a', 'CAFÉ DE LA PLACE', '#4a8a4a', 0))
SUD = ((-13.6, 4.2, 6.6, 'pierre', '#8a4a9a', 'FLEURISTE', '#c08af0', 1), (-9.4, 4.4, 5.8, '#ffd9a0', '#2f62c4', 'POISSONNERIE', '#3f8ed0', 0), (-5.0, 4.6, 6.9, '#f0c0a8', '#4a8a4a', 'LIBRAIRIE', '#3fae7a', 2),
       (-.4, 4.4, 6.1, '#ffe6b8', '#b8482e', 'QUINCAILLERIE', '#e8803a', 0), (4.0, 4.4, 6.8, 'pierre', '#2f4486', 'GENDARMERIE', None, 2), (8.4, 4.4, 5.9, '#f7d0a0', '#e0853a', 'PHARMACIE', '#3fae5a', 1))
AUTOMNE = ('#e08a18', '#fbc02c', '#d8602a', '#c8481e', '#f0a83a')


def affiche(nom, lignes, w, h, fond, encre='#ffffff', bord=None, dessin=None):
    """Panneau peint : lignes = [(texte, taille, y)], centrées, réduites si elles débordent."""
    os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (w, h), fond); d = ImageDraw.Draw(im)
    if bord: d.rounded_rectangle([9, 9, w - 9, h - 9], 24, outline=bord, width=10)
    if dessin: dessin(d, w, h)
    for t, sz, y in lignes:
        while d.textlength(t, font=_font(sz)) > w - 60: sz -= 3
        d.text((w / 2, y), t, font=_font(sz), fill=encre, anchor='mm')
    p = f'{TMP}/{nom}.png'; im.save(p); return p


def quad(nom, P, m):
    me = bpy.data.meshes.new(nom); me.from_pydata(P, [], [tuple(range(len(P)))]); me.materials.append(m); return NT.lier(bpy.data.objects.new(nom, me))


def comble(nom, x0, x1, y0, z0, y1, z1, mur, arr='#8a5a4a'):
    """Le volume sous les tuiles : pignons des deux côtés et pan arrière, pour qu'un toit vu de côté ou de dos ne soit jamais creux."""
    y2 = y1 + (y1 - y0) * .9; e = .05
    for x in (x0 + e, x1 - e): quad(nom + '_p', [(x, y0 + .12, z0 - .02), (x, y1, z1 - .06), (x, y2, z0 - .02)], mur)
    quad(nom + '_a', [(x0, y1, z1), (x1, y1, z1), (x1, y2 + .1, z0), (x0, y2 + .1, z0)], uni(arr, .85)); quad(nom + '_d', [(x0 + e, y0 + .1, z0 - .05), (x1 - e, y0 + .1, z0 - .05), (x1 - e, y1, z1 - .09), (x0 + e, y1, z1 - .09)], uni('#7a5a48', .9)); cylindre(nom + '_f', (x0 - .04, y1, z1 - .02), .10, .10, x1 - x0 + .08, uni(arr, .8), 10, 0, (1, 0, 0))


def groupe(nom, avant, pos=(0, 0, 0), cap=0.0):
    """Réunit tout ce qui a été construit depuis « avant » sous un objet vide : on déplace l'objet vide, tout suit."""
    r = NT.lier(bpy.data.objects.new(nom, None))
    for o in list(bpy.data.objects):
        if o.name not in avant and o is not r and o.parent is None: o.parent = r
    r.location = pos; r.rotation_euler.z = math.radians(cap); return r


def noms(): return {o.name for o in bpy.data.objects}


def _peint(o):
    """Vrai pour un panneau, une affiche, un cadran : son image tient à ses propres coordonnées, on ne le soude pas."""
    return any(n.type == 'TEX_IMAGE' and n.image and TMP in n.image.filepath for m in o.data.materials if m and m.node_tree for n in m.node_tree.nodes)


def fenetre(x0, x1, z0, z1, y, *a):
    """La fenêtre de decor_maison_campagne attend un mur percé ; ici le mur est plein, on l'avance de 16 cm."""
    DM.fenetre(x0, x1, z0, z1, y - .16, *a)


def souder(avant, garder=()):
    """Soude le décor immobile en un seul maillage : Blender synchronise un objet au lieu de milliers à chaque image. Les feuillages partagés restent des copies."""
    L = [o for o in bpy.data.objects if o.name not in avant and o.type == 'MESH' and o.parent is None and not o.children and o.data.users == 1 and o.animation_data is None and not o.modifiers and not any(o.name.startswith(g) for g in garder) and not _peint(o)]
    if len(L) < 2: return
    for o in L:   # même jeu d'attributs pour tous, sinon la soudure met du noir là où il manque
        uv = o.data.uv_layers.active
        if uv: uv.name = 'UVMap'
    with bpy.context.temp_override(active_object=L[0], object=L[0], selected_objects=L, selected_editable_objects=L): bpy.ops.object.join()
    L[0].name = 'decor_soude'


# ---------------------------------------------------------------- façades
def _vitrine(titre, x0, x1, y, bois, k):
    """Le contenu de la vitrine dit le métier, même sans lire l'enseigne."""
    n = 6; g = np.random.default_rng(k + 3); xs = [x0 + .2 + i * (x1 - x0 - .4) / (n - 1) for i in range(n)]; et = ('#ff5a6e', '#ffc62e', '#4fb4ff', '#7ed957', '#ffffff', '#c08af0')
    boite('vi_f', (x0 + .02, y - .030, .62), (x1 - .02, y - .020, 2.18), uni('#ffe2a8', .7, 0, .35), 0); boite('vi_e', (x0 + .02, y - .16, 1.36), (x1 - .02, y - .02, 1.41), bois, .006); boite('vi_s', (x0 + .02, y - .18, .58), (x1 - .02, y - .02, .63), bois, .006)
    for z in (.63, 1.41):
        for i, x in enumerate(xs):
            c = uni(et[(i + k + (z > 1)) % 6], .4)
            if titre == 'BOULANGERIE':
                if z > 1: q = boule('vi_b', (x, y - .10, z + .11), .10, uni('#d8883a', .7), (1.5, .6, .8), 14); boule('vi_b2', (x, y - .12, z + .16), .05, uni('#f0b860', .6), (1.4, .5, .6), 10)
                else: cylindre('vi_t', (x, y - .10, z), .11, .12, .07, uni('#e8b060', .6), 18, .01); boule('vi_g', (x, y - .10, z + .08), .085, uni(('#e8303a', '#ffd23a', '#fff6e2')[i % 3], .3), (1, 1, .5), 12)
            elif titre == 'COIFFEUR': boule('vi_t', (x, y - .10, z + .19), .10, uni('#f7dcc8', .5), (1, .8, 1.15), 14); boule('vi_p', (x, y - .08, z + .27), .115, uni(('#5a3420', '#e8b04a', '#c8502a', '#2a2a2e')[(i + k) % 4], .6), (1, .85, .75), 14); cylindre('vi_c', (x, y - .10, z), .06, .035, .10, uni('#ffffff', .4), 12)
            elif titre == 'LA POSTE': boite('vi_col', (x - .10, y - .15, z), (x + .10, y - .05, z + .14 + .05 * (i % 3)), uni('#d9a866', .7), .01); boite('vi_ru', (x - .015, y - .155, z), (x + .015, y - .045, z + .145 + .05 * (i % 3)), uni('#ffc62e', .5), .002)
            elif titre in ('FLEURISTE', 'PHARMACIE') and titre[0] == 'F': cylindre('vi_p', (x, y - .10, z), .06, .08, .15, uni('#c8623a', .8), 14); [boule('vi_fl', (x + .06 * math.cos(a), y - .10 + .04 * math.sin(a), z + .24 + .03 * math.sin(3 * a)), .05, c, seg=10) for a in np.arange(0, 6, 1.25)]
            elif titre == 'POISSONNERIE': boule('vi_po', (x, y - .10, z + .07), .10, uni(('#7fb8d8', '#ff9a8a')[i % 2], .2), (1.2, .5, .45), 14); quad('vi_q', [(x + .10, y - .10, z + .07), (x + .19, y - .10, z + .14), (x + .19, y - .10, z)], uni('#5a98bc', .3))
            elif titre == 'LIBRAIRIE': [boite('vi_l', (x - .11 + .055 * j, y - .14, z), (x - .065 + .055 * j, y - .05, z + g.uniform(.20, .30)), uni(et[(i + j) % 6], .6), .004) for j in range(4)]
            elif titre == 'CAFÉ DE LA PLACE': cylindre('vi_bo', (x, y - .10, z), .05, .05, .20, uni(('#3a8a4a', '#8a3a2a', '#e8b04a')[i % 3], .15), 14); cylindre('vi_go', (x, y - .10, z + .20), .018, .018, .09, uni('#ffd23a', .4), 10)
            else: cylindre('vi_o', (x, y - .10, z), .08, .06, .18 + .08 * (i % 2), c, 16, .01); boule('vi_o2', (x, y - .10, z + .22 + .08 * (i % 2)), .045, uni('#ffd23a', .4), seg=10)


def _facade(k, spec, nuit):
    x0, w, h, mur, bois, titre, store, tu = spec; x1 = x0 + w; m = (x0 + x1) / 2; y = YF; pier = MP.matiere('pierre', '#e8cda0', .75); chaine = MP.matiere('crepi', '#f3dcae', .6); bo = MP.matiere('planches', bois, .5); laiton = uni('#ffd23a', .3, .5)
    boite('fa_m', (x0, y, 0), (x1, y + 3.2, h), pier if mur == 'pierre' else MP.matiere('crepi', mur, .9, varie=.08), 0)
    for s in (0, 1):   # chaînes d'angle en pierres alternées
        z, j = 0, 0
        while z < h - .05: H = min(.34, h - z); l = .34 if (j + s) % 2 else .20; boite('fa_a', (x0 if s == 0 else x1 - l, y - .045, z + .005), (x0 + l if s == 0 else x1, y + .05, z + H - .005), chaine, .02); z += H; j += 1
    boite('fa_c', (x0, y - .12, 3.02), (x1, y + .02, 3.18), chaine, .02); blocs('fa_s', x0, x1, y - .07, y + .02, 0, .34, pier, (.45, .8), k + 1, .02)
    boite('fa_co', (x0 - .02, y - .20, h - .14), (x1 + .02, y + .05, h + .02), chaine, .03); boite('fa_p1', (x0, y + .1, h), (x1, y + 3.2, h + .1), uni('#7a5a48', .9), 0)
    toit(f'fa_t{k}', x0 - .06, x1 + .06, y - .42, h - .02, y + 2.7, h + 1.75, 20 + k, TUILES[tu]); comble('fa_co', x0, x1, y - .42, h - .02, y + 2.7, h + 1.75, pier if mur == 'pierre' else MP.matiere('crepi', mur, .9, varie=.08), TUILES[tu][0]); cylindre('fa_gt', (x0, y - .44, h - .03), .075, .075, x1 - x0, uni('#8a94a8', .35, .5), 12, 0, (1, 0, 0)); cylindre('fa_de', (x1 - .12, y - .13, 0), .05, .05, h - .1, uni('#8a94a8', .35, .5), 12)
    cx = x0 + (.9 if k % 2 else w - 1.0); boite('fa_ch', (cx - .32, y + 1.5, h + .8), (cx + .32, y + 2.1, h + 2.6), MP.matiere('moellons', '#d8a888', .5), .03); [cylindre('fa_mi', (cx + s * .15, y + 1.8, h + 2.6), .09, .07, .26, uni('#c8623a', .8), 12) for s in (-1, 1)]
    # rez-de-chaussée
    dr = k % 2 == 0; px0, px1 = (x1 - 1.36, x1 - .44) if dr else (x0 + .44, x0 + 1.36); vx0, vx1 = (x0 + .50, x1 - 1.62) if dr else (x0 + 1.62, x1 - .50); chaud = '#ffd98a' if nuit else '#cfeaf6'
    boite('de_b', (vx0 - .12, y - .10, .10), (vx1 + .12, y + .02, .58), bo, .015); [boite('de_p', (a, y - .125, .18), (b, y - .095, .50), MP.matiere('planches', bois, .5, clarte=1.15), .01) for a, b in ((vx0, (vx0 + vx1) / 2 - .05), ((vx0 + vx1) / 2 + .05, vx1))]
    for a, b, c, d in ((vx0 - .12, vx0, .5, 2.42), (vx1, vx1 + .12, .5, 2.42), (vx0 - .12, vx1 + .12, 2.22, 2.42)): boite('de_c', (a, y - .20, c), (b, y + .02, d), bo, .012)
    _vitrine(titre, vx0, vx1, y, bo, k); boite('de_mu', ((vx0 + vx1) / 2 - .022, y - .19, .58), ((vx0 + vx1) / 2 + .022, y - .15, 2.24), bo, .006)
    blocs('de_l', px0 - .18, px1 + .18, y - .06, y + .06, 2.30, 2.56, chaine, (.3, .45), k + 5, .02); boite('de_po', (px0, y - .05, .12), (px1, y, 2.30), bo, .012); boite('de_pv', (px0 + .13, y - .075, 1.05), (px1 - .13, y - .045, 2.10), uni(chaud, .15, 0, .7 if nuit else .25), .01); boite('de_pt', ((px0 + px1) / 2 - .02, y - .085, 1.05), ((px0 + px1) / 2 + .02, y - .05, 2.10), bo, .004); boite('de_pb', (px0 + .13, y - .075, .26), (px1 - .13, y - .045, .88), MP.matiere('planches', bois, .5, clarte=1.15), .012)
    boule('de_bo', ((px1 - .09) if dr else (px0 + .09), y - .10, 1.02), .042, laiton, seg=12); boite('de_ma', (px0 - .12, y - .55, 0), (px1 + .12, y + .02, .12), chaine, .025)
    if store:   # store rayé, un peu creusé, bord festonné
        n = 10; L = (vx1 - vx0 + .5) / n; pr = .95
        for i in range(n):
            c = uni(store if i % 2 == 0 else '#fffaf0', .8); a = vx0 - .25 + i * L; P = [(a + e * L, y - .04 - pr * t, 2.92 - .42 * t - .07 * math.sin(math.pi * t)) for t in (0, .33, .66, 1) for e in (0, 1)]; me = bpy.data.meshes.new('st'); me.from_pydata(P, [], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(3)]); me.materials.append(c); NT.lier(bpy.data.objects.new('st', me))
            quad('st_v', [(a, y - .04 - pr, 2.50), (a + L, y - .04 - pr, 2.50), (a + L, y - .045 - pr, 2.36)] + [(a + L / 2 + L / 2 * math.cos(q), y - .045 - pr, 2.36 - L / 2 * math.sin(q)) for q in np.linspace(0, math.pi, 9)[1:-1]] + [(a, y - .045 - pr, 2.36)], c)
        [tuyau('st_b', [(x, y - .04, 2.30), (x, y - pr, 2.50)], .014, uni('#4a5068', .4, .5), 6) for x in (vx0 - .22, vx1 + .22)]
    if titre:
        W = min(w - 1.0, 3.1); p = affiche(f'ens_{titre[:5]}', [(titre, 150, 112)], 1240, 220, bois if titre != 'LA POSTE' else '#ffc62e', '#fff6e2' if titre != 'LA POSTE' else '#22409a', '#ffe08a' if titre != 'LA POSTE' else '#22409a')
        boite('en_c', (m - W / 2 - .06, y - .20, 3.20), (m + W / 2 + .06, y - .03, 3.20 + W * .177 + .1), bo, .02); image(f'en_{k}_{titre[:4]}', p, W, W * .177, (m, y - .205, 3.25 + W * .0885), (R90, 0, 0), emit=.5 if nuit else .2)
        [boite('en_b', (m + s * W * .33 - .02, y - .55, 3.98), (m + s * W * .33 + .02, y - .05, 4.01), uni('#3a3f58', .4, .5), .004) for s in (-1, 1)]; [boule('en_l', (m + s * W * .33, y - .55, 3.95), .075, uni('#fff0b0', .3, 0, 5.0 if nuit else .5), seg=12) for s in (-1, 1)]
    # étages : vraies fenêtres à volets, jardinières ; la nuit, une sur trois est éteinte
    nb = 2
    for e in range(int((h - 3.4) / 1.75)):
        for i in range(nb):
            c = x0 + w * (.27 + .46 * i); z = 4.22 + e * 1.62
            if z + 1.05 < h - .15: fenetre(c - .38, c + .38, z, z + 1.02, y, bois, (i + e + k) % 2 == 0 and not nuit or (i + k) % 3 == 0, nuit and (i + e + 2 * k) % 3 != 0, k * 7 + e * 2 + i)


def _mairie(sc, nuit, heures, fps):
    """Au milieu du côté nord : perron, grande porte, horloge, drapeaux, clocheton. On sait que c'est la mairie de n'importe où."""
    x0, x1, h, y = -5.4, 4.0, 7.2, YF; m = (x0 + x1) / 2; pier = MP.matiere('pierre', '#f0d8ac', .8); cl = MP.matiere('crepi', '#fff0d0', .6); bo = MP.matiere('planches', '#2f62c4', .5); ardoise = TUILES[2]
    boite('ma_m', (x0, y - .35, 0), (x1, y + 3.4, h), pier, 0); [boite('ma_p', (x - .24, y - .47, 0), (x + .24, y - .30, h), cl, .03) for x in (x0 + .24, m - 1.55, m + 1.55, x1 - .24)]; boite('ma_c', (x0 - .10, y - .62, h - .10), (x1 + .10, y - .2, h + .20), cl, .04); boite('ma_b', (x0, y - .47, 3.42), (x1, y - .3, 3.62), cl, .02); blocs('ma_s', x0, x1, y - .44, y - .3, 0, .42, pier, (.5, .9), 3, .025)
    toit('ma_t', x0 - .1, x1 + .1, y - .70, h + .16, y + 2.6, h + 2.0, 40, ardoise); comble('ma_co', x0, x1, y - .70, h + .16, y + 2.6, h + 2.0, pier, ardoise[0])
    Vv = [(m - 1.95, y - .62, h + .2), (m + 1.95, y - .62, h + .2), (m, y - .62, h + 1.75)]; quad('ma_f', Vv, cl); quad('ma_f1', [(m - 1.95, y - .62, h + .2), (m, y - .62, h + 1.75), (m, y + 1.6, h + 1.75), (m - 1.95, y + 1.6, h + .2)], uni('#707c9c', .8)); quad('ma_f2', [(m + 1.95, y - .62, h + .2), (m, y - .62, h + 1.75), (m, y + 1.6, h + 1.75), (m + 1.95, y + 1.6, h + .2)], uni('#707c9c', .8))
    for s in (-1, 1): boite('ma_fr', (m - 1.08 if s < 0 else m - 1.08 + 2.16 - 2.5, y - .74, 0), (m - 1.08, y - .6, .001), cl, 0) if 0 else None
    tuyau('ma_fb', [(m - 2.02, y - .66, h + .2), (m, y - .66, h + 1.82), (m + 2.02, y - .66, h + .2)], .075, cl, 8)
    for i in range(3): boite('ma_pe', (m - 1.7 - .30 * (2 - i), y - 1.95 + .38 * i, 0), (m + 1.7 + .30 * (2 - i), y - .3, .17 * (i + 1)), cl, .03)
    z = .51; boite('ma_en', (m - 1.12, y - .52, z), (m + 1.12, y - .30, 3.10), cl, .03); boite('ma_po', (m - .92, y - .56, z), (m + .92, y - .5, 2.92), bo, .015)
    for s in (-1, 1): boite('ma_v', (m + s * .46 - .32, y - .59, 1.60), (m + s * .46 + .32, y - .55, 2.74), uni('#ffd98a' if nuit else '#bfe2f4', .15, 0, .8 if nuit else .25), .01); boite('ma_pa', (m + s * .46 - .32, y - .59, .66), (m + s * .46 + .32, y - .55, 1.42), MP.matiere('planches', '#2f62c4', .5, clarte=1.18), .015); boule('ma_bo', (m + s * .08, y - .60, 1.52), .05, uni('#ffd23a', .3, .5), seg=12)
    boite('ma_vm', (m - .02, y - .60, z), (m + .02, y - .55, 2.92), bo, .004)
    for t in range(1, 6): boite('ma_vb', (m - .92, y - .595, 1.60 + .2 * t), (m + .92, y - .585, 1.61 + .2 * t), bo, 0) if t in (2, 4) else None
    p = affiche('mairie', [('MAIRIE', 170, 112)], 900, 220, '#fff0d0', '#22409a', '#c8a860'); image('ma_ens', p, 1.9, .464, (m, y - .485, 3.90), (R90, 0, 0), emit=.45 if nuit else .15); boite('ma_ensc', (m - 1.0, y - .48, 3.64), (m + 1.0, y - .38, 4.16), uni('#c8a860', .5), .02)
    for x in (x0 + 1.15, x1 - 1.15):   # hautes fenêtres du rez-de-chaussée et de l'étage
        for a in (1.25, 4.55): fenetre(x - .45, x + .45, a, a + 1.5, y - .35, '#2f62c4', a > 2 and not nuit, nuit and a > 2, abs(int(a * 3 + x)))
    for s, a in ((-1, -30), (1, 30)):   # drapeaux tricolores en éventail
        q = Vector((m + s * .55, y - .55, 4.30)); d = Vector((s * .55, -.75, .95)).normalized(); e = q + d * 1.7; tuyau('dr_h', [tuple(q), tuple(e)], .022, uni('#c8a860', .4, .4), 8); boule('dr_b', tuple(e), .045, uni('#ffd23a', .3, .5), seg=10)
        for j, c in enumerate(('#2f5fd0', '#ffffff', '#e8303a')):
            n = 6; P = []
            for u in range(n + 1): v = u / n; b = e - d * (.05 + .78 * v); P += [tuple(b + Vector((.02 * math.sin(v * 9 + j), .05 * math.sin(v * 7 + j), -.0)) + Vector((s * .27, -.12, -.16)) * j), tuple(b + Vector((.02 * math.sin(v * 9 + j + 1), .05 * math.sin(v * 7 + j + 1), 0)) + Vector((s * .27, -.12, -.16)) * (j + 1))]
            me = bpy.data.meshes.new('dr'); me.from_pydata(P, [], [(2 * u, 2 * u + 1, 2 * u + 3, 2 * u + 2) for u in range(n)]); me.materials.append(uni(c, .8)); NT.lier(bpy.data.objects.new('dr', me))
    # clocheton et horloge
    cx, cz = m, h + 1.6; boite('cl_t', (cx - .95, y + .2, cz - .6), (cx + .95, y + 2.1, cz + 2.6), cl, .02); boite('cl_c', (cx - 1.08, y + .08, cz + 2.55), (cx + 1.08, y + 2.22, cz + 2.75), pier, .03); t = cylindre('cl_to', (cx, y + 1.15, cz + 2.75), 1.62, .05, 2.1, uni('#5f6a8a', .7), 4, 0); t.data.transform(Matrix.Translation((cx, y + 1.15, 0)) @ Matrix.Rotation(math.radians(45), 4, 'Z') @ Matrix.Translation((-cx, -y - 1.15, 0))); boule('cl_b', (cx, y + 1.15, cz + 4.95), .10, uni('#ffd23a', .3, .5), seg=12)
    return cadran((cx, y + .16, cz + 1.45), .82, nuit, heures, fps)


def cadran(c, r, nuit, heures, fps):
    """Horloge ronde, à l'heure de l'histoire : heures = [(t, 'h:mm'), …]."""
    os.makedirs(TMP, exist_ok=True); x, y, z = c; im = Image.new('RGB', (800, 800), '#fffdf2'); d = ImageDraw.Draw(im)
    for i in range(60): a = i * math.pi / 30; q = 326 if i % 5 else 300; d.line([400 + q * math.sin(a), 400 - q * math.cos(a), 400 + 352 * math.sin(a), 400 - 352 * math.cos(a)], fill=ENCRE, width=6 if i % 5 else 18)
    for i in range(1, 13): a = i * math.pi / 6; d.text((400 + 246 * math.sin(a), 400 - 246 * math.cos(a)), str(i), font=_font(92), fill=ENCRE, anchor='mm')
    im.save(f'{TMP}/cadran.png'); n = 40; me = bpy.data.meshes.new('ho'); me.from_pydata([(r * math.sin(2 * math.pi * i / n), 0, r * math.cos(2 * math.pi * i / n)) for i in range(n)], [], [tuple(reversed(range(n)))]); uv = me.uv_layers.new()
    for l in me.loops: v = me.vertices[l.vertex_index].co; uv.data[l.index].uv = (.5 + v.x / (2.07 * r), .5 + v.z / (2.07 * r))
    mt = bpy.data.materials.new('ho'); mt.use_nodes = True; t = mt.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TMP}/cadran.png'); b = mt.node_tree.nodes['Principled BSDF']; [mt.node_tree.links.new(t.outputs[0], b.inputs[e]) for e in ('Base Color', 'Emission Color')]; b.inputs['Emission Strength'].default_value = 1.1 if nuit else .3; me.materials.append(mt); NT.lier(bpy.data.objects.new('ho', me)).location = (x, y - .10, z)
    cylindre('ho_b', (x, y, z), r * 1.13, r * 1.13, .08, uni('#c8a860', .4, .3), 40, .02, (0, -1, 0)); A = []
    for nom, l, e, ec in (('ho_h', .5, .05, ENCRE), ('ho_m', .76, .034, '#e8203a')): o = boite(nom, (-e, -.03, -.08), (e, 0, l * r), uni(ec, .4), .008); o.location = (x, y - .13 - (.03 if nom == 'ho_m' else 0), z); A.append(o)
    boule('ho_x', (x, y - .18, z), .06, uni('#ffd23a', .3, .4), seg=12)
    for t, s in heures:
        hh, mm = map(int, s.split(':'))
        for o, a in zip(A, (2 * math.pi * ((hh % 12) + mm / 60) / 12, 2 * math.pi * mm / 60)): o.rotation_euler.y = a; o.keyframe_insert('rotation_euler', frame=int(round(t * fps)) + 1)
    for o in A:
        for layer in o.animation_data.action.layers:
            for fc in layer.strips[0].channelbags[0].fcurves: [setattr(k, 'interpolation', 'CONSTANT') for k in fc.keyframe_points]
    return A


# ---------------------------------------------------------------- mobilier de la place
class Lampe:
    """Un lampadaire à l'ancienne ; celui de l'histoire s'allume, grésille et s'éteint."""
    def __init__(self, x, y, allume=False, nuit=False, histoire=False):
        fe = uni('#2f4a5a', .35, .4); av = noms(); cylindre('la_b', (x, y, 0), .20, .13, .42, fe, 20, .02); cylindre('la_b2', (x, y, .42), .14, .10, .10, uni('#c8a860', .4, .4), 20, .01); cylindre('la_p', (x, y, .5), .075, .055, 2.75, fe, 16, .005); [cylindre('la_a', (x, y, z), .10, .10, .06, fe, 18, .015) for z in (1.1, 2.6, 3.2)]
        tuyau('la_c', [(x - .30, y, 3.05), (x - .16, y, 3.12), (x, y, 3.05), (x + .16, y, 3.12), (x + .30, y, 3.05)], .022, fe, 8)
        cylindre('la_l0', (x, y, 3.26), .13, .15, .05, fe, 6); cylindre('la_t', (x, y, 3.80), .33, .06, .22, fe, 6, .01); boule('la_h', (x, y, 4.06), .055, fe, seg=10)
        for i in range(6): a = i * math.pi / 3; tuyau('la_m', [(x + .14 * math.cos(a), y + .14 * math.sin(a), 3.30), (x + .26 * math.cos(a), y + .26 * math.sin(a), 3.81)], .012, fe, 5)
        m = bpy.data.materials.new('lampe'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, .86, .5, 1); b.inputs['Emission Color'].default_value = (1, .62, .22, 1); self.e = b.inputs['Emission Strength']; b.inputs['Roughness'].default_value = .3
        self.verre = cylindre('la_v', (x, y, 3.30), .125, .235, .50, m, 6); self.fort = 3.0 if nuit else 1.6; self.watt = 420 if nuit else 0
        self.lum = FAC._lampe('la_lum', self.watt, .25, (1, .70, .36), (x, y, 3.45), genre='POINT') if nuit else None; self.pied = (x, y, 0); self.poser(allume)
        if histoire: self.verre.name = 'lampe_histoire'

    def poser(self, k, f=None):
        self.e.default_value = self.fort * k if k else .03
        if self.lum: self.lum.data.energy = self.watt * float(k)
        if f is not None:
            self.e.keyframe_insert('default_value', frame=f)
            if self.lum: self.lum.data.keyframe_insert('energy', frame=f)

    def etat(self, cles, fps=24, gresille=.55):
        """cles = [(t, allumée ?)] : avant de s'éteindre elle grésille, en se rallumant elle hésite un instant."""
        F = lambda t: int(round(t * fps)) + 1; self.poser(cles[0][1], F(0))
        for t, on in cles[1:]:
            for i, k in enumerate((.15, 1, .3, .9, .1, .7)): self.poser(k, F(t - gresille + gresille * i / 6))
            self.poser(1 if on else 0, F(t))
        for ad in [self.verre.data.materials[0].node_tree.animation_data] + ([self.lum.data.animation_data] if self.lum else []):
            for layer in ad.action.layers:
                for fc in layer.strips[0].channelbags[0].fcurves: [setattr(p, 'interpolation', 'CONSTANT') for p in fc.keyframe_points]


def fontaine(x, y, r=1.75):
    """Bassin rond en pierre, vasque, quatre jets : on peut monter sur la margelle (z = 0,56)."""
    pi, cl = MP.matiere('pierre', '#e8cda0', .6), MP.matiere('crepi', '#f7e6c4', .5); n = 18
    cylindre('fo_m', (x, y, 0), r + .16, r + .16, .14, cl, 48, .03)
    for i in range(n):   # margelle : pierres taillées en rond
        a, b = 2 * math.pi * i / n + .008, 2 * math.pi * (i + 1) / n - .008; V = [((q) * math.cos(t) + x, (q) * math.sin(t) + y, z) for z in (.10, .46) for q in (r - .16, r + .04) for t in np.linspace(a, b, 4)]; F = []
        for z in range(1): F += [(j + 4, j + 5, j + 13, j + 12) for j in range(3)] + [(j + 1, j, j + 8, j + 9) for j in range(3)]
        me = bpy.data.meshes.new('fo_p'); me.from_pydata(V, [], F); me.materials.append(pi); NT.lier(bpy.data.objects.new('fo_p', me))
        V = [((q) * math.cos(t) + x, (q) * math.sin(t) + y, z) for z in (.46, .56) for q in (r - .26, r + .12) for t in np.linspace(a, b, 4)]; F = [(j + 4, j + 5, j + 13, j + 12) for j in range(3)] + [(j + 1, j, j + 8, j + 9) for j in range(3)] + [(j + 8, j + 12, j + 13, j + 9) for j in range(3)] + [(0, 4, 12, 8), (3, 11, 15, 7)]; me = bpy.data.meshes.new('fo_h'); me.from_pydata(V, [], F); me.materials.append(cl); NT.lier(bpy.data.objects.new('fo_h', me))
    eau = uni('#4fb8e8', .06, 0, .12); cylindre('fo_e', (x, y, .10), r - .15, r - .15, .32, eau, 48); cylindre('fo_co', (x, y, .1), .34, .20, 1.25, cl, 20, .02); cylindre('fo_v1', (x, y, 1.30), .22, .82, .24, pi, 36, .03); cylindre('fo_v2', (x, y, 1.50), .74, .74, .055, eau, 36); cylindre('fo_c2', (x, y, 1.5), .13, .10, .55, cl, 16, .01); cylindre('fo_v3', (x, y, 2.02), .10, .36, .14, pi, 28, .02); boule('fo_b', (x, y, 2.28), .15, cl, seg=18)
    je = uni('#c8f0ff', .08, 0, .45)
    for i in range(8):
        a = i * math.pi / 4 + .2; R = 1.18 if i % 2 else 1.05; tuyau('fo_j', [(x + (.70 + (R - .70) * u) * math.cos(a), y + (.70 + (R - .70) * u) * math.sin(a), 1.56 + .16 * u - 1.32 * u * u) for u in np.linspace(0, 1, 9)], .020, je, 6); boule('fo_ec', (x + R * math.cos(a), y + R * math.sin(a), .43), .09, uni('#eafaff', .2, 0, .4), (1, 1, .28), 10)
    [tuyau('fo_j2', [(x + (.30 + .22 * u) * math.cos(a), y + (.30 + .22 * u) * math.sin(a), 2.14 + .08 * u - .66 * u * u) for u in np.linspace(0, 1, 7)], .014, je, 6) for a in np.arange(0, 6.2, math.pi / 3)]


ETALS = {'fruits': ('#e8503a', 'FRUITS'), 'legumes': ('#4a9a4a', 'LÉGUMES'), 'fromage': ('#ffb82e', 'FROMAGES'), 'miel': ('#e88a2a', 'MIEL'), 'fleurs': ('#c06ac8', 'FLEURS')}


def etal(x, y, genre, cap=0, nuit=False):
    """Un stand de marché : store rayé, cageots pleins, ardoise des prix. Le marchand se tient derrière, le client devant."""
    av = noms(); c, titre = ETALS[genre]; bo = MP.matiere('planches', '#d89a5a', .4); fo = uni('#8a5a3a', .8); g = np.random.default_rng(len(genre) * 7); L, pr = 1.35, .55
    [cylindre('et_p', (s * L, d, 0), .032, .032, 2.45 if d < 0 else 2.75, bo, 10) for s in (-1, 1) for d in (-pr - .15, pr)]
    boite('et_t', (-L, -pr, .74), (L, pr * .55, .80), bo, .01); n = 9; W = 2 * L / n; [quad('et_j', [(-L + i * W, -pr - .01, .78), (-L + (i + 1) * W, -pr - .01, .78), (-L + (i + 1) * W, -pr - .03, .06), (-L + i * W, -pr - .03, .06)], uni(c if i % 2 == 0 else '#fffaf0', .85)) for i in range(n)]
    for i in range(n):
        a = -L - .12 + i * (2 * L + .24) / n; w = (2 * L + .24) / n; m = uni(c if i % 2 == 0 else '#fffaf0', .85); P = [(a + e * w, pr + .10 - (2 * pr + .55) * t, 2.80 - .42 * t - .05 * math.sin(math.pi * t)) for t in (0, .5, 1) for e in (0, 1)]; me = bpy.data.meshes.new('et_s'); me.from_pydata(P, [], [(0, 1, 3, 2), (2, 3, 5, 4)]); me.materials.append(m); NT.lier(bpy.data.objects.new('et_s', me)); q = P[4]; quad('et_f', [(a, q[1], q[2]), (a + w, q[1], q[2]), (a + w, q[1], q[2] - .13)] + [(a + w / 2 + w / 2 * math.cos(b), q[1], q[2] - .13 - w / 2 * math.sin(b)) for b in np.linspace(0, math.pi, 7)[1:-1]] + [(a, q[1], q[2] - .13)], m)
    for k in range(4):   # quatre cageots inclinés vers le client
        x0 = -L + .08 + k * .655; x1 = x0 + .60; z = .82; [boite('et_c', a, b, bo, .006) for a, b in (((x0, -pr + .03, z), (x1, -pr + .06, z + .13)), ((x0, .12, z + .02), (x1, .15, z + .24)), ((x0, -pr + .05, z), (x0 + .025, .14, z + .17)), ((x1 - .025, -pr + .05, z), (x1, .14, z + .17)))]; boite('et_cf', (x0 + .02, -pr + .05, z - .01), (x1 - .02, .13, z + .06), fo, 0)
        for j in range(3):
            for i in range(4):
                p = (x0 + .10 + .133 * i + g.uniform(-.012, .012), -pr + .15 + .165 * j, z + .13 + .045 * j + g.uniform(-.01, .02)); r = .072
                if genre == 'fruits':
                    if k == 0 and i < 3: boule('et_me', (x0 + .13 + .17 * i, p[1], p[2] + .03), .088, uni('#b8cf62', .6), seg=16); cylindre('et_mq', (x0 + .13 + .17 * i, p[1], p[2] + .10), .012, .010, .05, uni('#7a5a34', .8), 6)
                    elif k: boule('et_f', p, r, uni(('', '#ff8a1e', '#e02a34', '#ffd23a')[k], .35), seg=14)
                elif genre == 'legumes':
                    if k == 0: boule('et_t', p, r, uni('#e8303a', .25), (1, 1, .85), 14)
                    elif k == 1 and (i + j) % 2 == 0: DM.chou('et_ch', (p[0], p[1], p[2] - .03), .11, graine=i + j)
                    elif k == 2: cylindre('et_ca', (p[0], p[1] - .06, p[2]), .034, .008, .20, uni('#ff8a2a', .6), 10, 0, (0, 1, .3))
                    elif k == 3 and i < 3 and j < 2: DM.citrouille('et_ci', (x0 + .13 + .17 * i, p[1], p[2] - .06), .095, i)
                elif genre == 'fromage':
                    if i < 2: cylindre('et_fr', (x0 + .16 + .28 * i, p[1], p[2] - .05), .10, .10, .08, uni(('#ffe08a', '#ffc24a', '#fff2c8', '#f0a050')[k], .6), 22, .012)
                elif genre == 'miel': cylindre('et_mi', (p[0], p[1], p[2] - .06), .05, .05, .12, uni(('#f0a020', '#c8701a', '#ffc84a', '#8a4a1a')[k], .12), 14, .008); cylindre('et_mc', (p[0], p[1], p[2] + .06), .054, .054, .03, uni('#fff6e2', .5), 14)
                else: boule('et_fl', (p[0], p[1], p[2] + .10), .075, uni(('#ff5a8a', '#ffd23a', '#ffffff', '#a86ae0')[(k + i) % 4], .6), seg=10); boule('et_fe', (p[0], p[1], p[2]), .07, uni('#3f9a3c', .8), seg=8)
    p = affiche(f'et_{genre}', [(titre, 120, 80)], 620, 160, '#2f3a34', '#fff6e2', '#d89a5a'); boite('et_ac', (-.46, -pr - .06, .28), (.46, -pr - .035, .54), bo, .01); image(f'et_a{genre}', p, .88, .227, (0, -pr - .066, .41), (R90, 0, 0), emit=.3)
    for k in range(4): a = -L + .38 + .655 * k; q = affiche(f'px{genre}{k}', [(('2 €', '3 €', '1 €', '4 €')[(k + len(genre)) % 4], 150, 100)], 260, 190, '#fff36a', '#e8203a'); image(f'et_x{k}', q, .17, .124, (a, -pr - .005, 1.02), (R90, 0, 0), emit=.3)
    boite('et_ca2', (L + .12, -.35, 0), (L + .62, .05, .26), bo, .01); [boule('et_ex', (L + .22 + .14 * i, -.25 + .16 * j, .30), .075, uni(('#ff8a1e', '#e02a34')[(i + j) % 2], .35), seg=12) for i in range(3) for j in range(2)]
    if nuit: FAC._lampe('et_l', 16, .3, (1, .78, .45), (0, -.1, 2.35), genre='POINT'); boule('et_am', (0, -.1, 2.35), .05, uni('#ffe0a0', .3, 0, 6), seg=10)
    return groupe('etal_' + genre, av, (x, y, 0), cap)


def banc(x, y, cap=0):
    av = noms(); bo = MP.matiere('planches', '#4a8a5a', .4, (0, 90, 0)); fe = uni('#2f4a5a', .35, .4); [boite('bc', (-.9, .15 * i, .45), (.9, .12 + .15 * i, .49), bo, .012) for i in range(3)]; [boite('bd', (-.9, .46 + .03 * i, .62 + .16 * i), (.9, .49 + .03 * i, .74 + .16 * i), bo, .012) for i in range(2)]; [boite('bp', (s * .72 - .03, 0, 0), (s * .72 + .03, .5, .45), fe, .01) for s in (-1, 1)]; return groupe('banc', av, (x, y, 0), cap)


def _arret(x, y):
    fe = uni('#4a5068', .4, .4); cylindre('ar_p', (x, y, 0), .04, .04, 2.6, fe, 12); p = affiche('bus', [('BUS', 150, 120), ('VALBRUME', 92, 260)], 520, 360, '#2f62c4', '#ffffff', '#ffffff'); boite('ar_c', (x - .37, y - .05, 2.02), (x + .37, y + .05, 2.55), fe, .02); [image(f'ar_i{s}', p, .70, .485, (x, y + s * .056, 2.285), (R90, 0, 0 if s < 0 else math.pi), emit=.25) for s in (-1, 1)]


def _feuilles_mortes(n=520, graine=5):
    """Feuilles d'automne au sol, en petits tas près des bords et éparses au milieu."""
    g = np.random.default_rng(graine); V, F, C, Nn = [], [], [], []; P = [NT.lin(c) for c in AUTOMNE]
    for i in range(n):
        x, y = (g.uniform(-13, 13), g.choice((-1, 1)) * g.uniform(6.6, 8.2)) if i % 3 else (g.uniform(-12, 12), g.uniform(-6, 6)); r = g.uniform(.05, .10); a = g.uniform(0, 6.3); c = P[g.integers(0, 5)] * g.uniform(.8, 1.15); q = len(V); up = g.uniform(.008, .05)
        for k, (u, v) in enumerate(((-1, 0), (-.2, .55), (1, 0), (-.2, -.55))): V.append((x + r * (u * math.cos(a) - v * math.sin(a)), y + r * (u * math.sin(a) + v * math.cos(a)), .012 + (up if k % 2 else 0))); C.append(c); Nn.append((0, 0, 1))
        F.append([q, q + 1, q + 2, q + 3])
    NT.lier(bpy.data.objects.new('feuilles_sol', NT.maille('feuilles_sol', np.array(V), np.array(F), np.array(C), np.array(Nn, float), NT.matiere_sommets(.8, .1, 'feuilles_sol'))))


def _guirlandes(nuit):
    """Fils d'ampoules au-dessus de la place : de la couleur en haut du cadre le jour, des points chauds la nuit. Assez hauts pour le camion."""
    fil = uni('#3a3f58', .6); C = ('#ff5a4a', '#ffc62e', '#4fb4ff', '#7ed957', '#ff9a3a')
    for k, (a, b) in enumerate((((-5.6, YF, 6.3), (-2.6, -YF, 6.4)), ((4.2, YF, 6.2), (6.0, -YF, 6.3)), ((-13.4, YF, 5.7), (-13.2, -YF, 5.9)), ((14.0, 2.0, 5.4), (4.1, -YF, 6.0)))):
        n = 26; P = [tuple(a[i] + (b[i] - a[i]) * u - (1.1 * 4 * u * (1 - u) if i == 2 else 0) for i in range(3)) for u in np.linspace(0, 1, n + 1)]; tuyau('gu_f', P, .012, fil, 6)
        for i in range(1, n): cylindre('gu_c', (P[i][0], P[i][1], P[i][2] - .09), .022, .022, .08, fil, 8); boule('gu_a', (P[i][0], P[i][1], P[i][2] - .15), .075, uni('#ffc05a' if nuit else C[(i + k) % 5], .25, 0, 2.6 if nuit else .25), (1, 1, 1.15), 10)


def _demi_tour(avant, y):
    """Tout ce qui a été construit depuis « avant » fait face à +Y : façade posée en y."""
    r = NT.lier(bpy.data.objects.new('en_face', None)); r.location = (0, y + YF, 0); r.rotation_euler.z = math.pi
    for o in list(bpy.data.objects):
        if o.name not in avant and o is not r and o.parent is None: o.parent = r
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.parent is r]: w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w
    bpy.data.objects.remove(r)


def _rue_ouest(nuit):
    """La grande rue par où arrivent le bus et le camion : route, trottoirs, maisons de chaque côté, collines au bout."""
    boite('ru_s', (-62, -3.2, -.12), (-13.9, 3.2, -.005), uni('#8f8a9c', .9), 0); [boite('ru_t', (-62, a, -.02), (-13.9, b, .12), MP.matiere('dalles', '#ecd8b4', .7), .02) for a, b in ((3.2, 5.0), (-5.0, -3.2))]; [boite('ru_l', (x, -.07, -.01), (x + 1.5, .07, .004), uni('#fff6e2', .8), 0) for x in np.arange(-60, -15, 3.2)]
    g = np.random.default_rng(12); M = ('#ffe0a0', '#f4b896', '#f0c0a8', '#ffe6b8', '#e8cda0')
    for s in (-1, 1):
        for i in range(8):
            x1 = -14.2 - 5.2 * i; x0 = x1 - 5.0; h = g.uniform(5.2, 6.8); av = noms(); c = M[(i + (s > 0) * 2) % 5]; bois = ('#b8482e', '#2f62c4', '#4a8a4a', '#8a4a9a')[(i + (s > 0)) % 4]
            boite('ru_m', (x0, YF, 0), (x1, YF + 3, h), MP.matiere('crepi', c, .9, varie=.08), 0); toit(f'ru_to{i}{s}', x0 - .05, x1 + .05, YF - .35, h, YF + 2.6, h + 1.7, i + 3, TUILES[(i + (s > 0)) % 3]) if i < 5 else quad('ru_to', [(x0, YF - .35, h), (x1, YF - .35, h), (x1, YF + 2.6, h + 1.7), (x0, YF + 2.6, h + 1.7)], uni(TUILES[(i + (s > 0)) % 3][0], .9)); comble('ru_co', x0, x1, YF - .35, h, YF + 2.6, h + 1.7, MP.matiere('crepi', c, .9, varie=.08), TUILES[(i + (s > 0)) % 3][0])
            for a in (x0 + .9, x1 - 1.7):
                for z in (1.0, 3.6):
                    if i < 4: fenetre(a, a + .8, z, z + 1.05, YF, bois, i % 2 == 0 and z > 2, nuit and (i + int(z)) % 2 == 0, i * 3 + abs(int(a)))
                    else: boite('ru_f', (a, YF - .03, z), (a + .8, YF, z + 1.05), uni('#ffd58a' if nuit and (i + int(z)) % 2 else '#8fc4e8', .3, 0, .6 if nuit and (i + int(z)) % 2 else .1), 0); boite('ru_v', (a - .3, YF - .05, z), (a - .02, YF - .01, z + 1.05), uni(bois, .7), .01); boite('ru_v', (a + .82, YF - .05, z), (a + 1.1, YF - .01, z + 1.05), uni(bois, .7), .01)
            boite('ru_p', ((x0 + x1) / 2 - .45, YF - .04, 0), ((x0 + x1) / 2 + .45, YF, 2.15), MP.matiere('planches', bois, .5), .012)
            if s < 0:
                for o in [o for o in bpy.data.objects if o.name not in av and o.parent is None]: o.matrix_world = Matrix.Translation((-x0 - x1, 0, 0)) @ o.matrix_world   # le demi-tour retourne aussi x : on compense avant
                _demi_tour(av, -5.0)
            else:
                for o in [o for o in bpy.data.objects if o.name not in av]: o.location.y += 5.0 - YF


def _bords(nuit):
    """Les quatre coins de la place : un vieux mur, du lierre, un arbre qui dépasse ; et l'horizon, des collines boisées."""
    m, c = MP.matiere('moellons', '#e0c098', .7), MP.matiere('crepi', '#f3dcae', .6)
    for x0, y0, x1, y1 in ((-14.4, 7.2, -13.5, 9.4), (-14.4, -9.4, -13.5, -7.2), (12.5, 8.6, 14.6, 9.2), (12.7, -9.2, 14.6, -8.6)): boite('bo_m', (x0, y0, 0), (x1, y1, 3.1), m, .03); boite('bo_c', (x0 - .06, y0 - .06, 3.1), (x1 + .06, y1 + .06, 3.24), c, .03)
    for i, (x, y, h) in enumerate(((-15.6, 10.2, 6.6), (-15.4, -10.4, 6.8), (14.8, 11.4, 7.4), (14.6, -11.2, 7.0))): NT.arbre(f'bo_a{i}', (x, y, 0), h, 'automne' if i % 2 else 'ete', i + 3)
    for i, (x, y) in enumerate(((-13.3, 7.9), (13.3, 8.3), (13.4, -8.2), (-13.3, -8.0))): NT.buisson(f'bo_b{i}', (x, y, .1), .62, 'ete', i + 2, ('#ff8a5a', '#ffd23a', '#e8504a'), .2)
    o = NT.collines(y=(66, 120), large=150, haut=15, graine=4, pal=('#2a2440', '#3e3048') if nuit else ('#a8702a', '#e0a040'))[0]
    q = NT.lier(bpy.data.objects.new('collines_o', o.data)); q.rotation_euler.z = R90   # à l'ouest, au bout de la rue


def _est(nuit):
    """Côté est : trois maisons basses et l'église au-dessus des toits ; la place est fermée, la caméra peut regarder partout."""
    av = noms()
    for i, (x0, w, h, c, bois) in enumerate(((-9.0, 5.6, 5.6, '#f0c0a8', '#4a8a4a'), (-3.4, 6.4, 6.6, 'pierre', '#b8482e'), (3.0, 6.0, 5.4, '#ffe0a0', '#2f62c4'))):
        x1 = x0 + w; boite('es_m', (x0, YF, 0), (x1, YF + 3, h), MP.matiere('pierre', '#e8cda0', .75) if c == 'pierre' else MP.matiere('crepi', c, .9, varie=.08), 0); toit(f'es_t{i}', x0 - .05, x1 + .05, YF - .4, h, YF + 2.6, h + 1.8, 50 + i, TUILES[i]); comble('es_co', x0, x1, YF - .4, h, YF + 2.6, h + 1.8, MP.matiere('pierre', '#e8cda0', .75) if c == 'pierre' else MP.matiere('crepi', c, .9, varie=.08), TUILES[i][0]); boite('es_p', ((x0 + x1) / 2 - .46, YF - .05, 0), ((x0 + x1) / 2 + .46, YF, 2.2), MP.matiere('planches', bois, .5), .012); boite('es_s', ((x0 + x1) / 2 - .6, YF - .4, 0), ((x0 + x1) / 2 + .6, YF, .14), MP.matiere('crepi', '#f3dcae', .6), .02)
        for a in (x0 + .85, x1 - 1.65):
            for z in (1.0, 3.55): fenetre(a, a + .8, z, z + 1.1, YF, bois, (i + int(z)) % 2 == 0 and not nuit, nuit and (i + int(z)) % 2 == 1, i * 5 + int(z))
    cl = MP.matiere('pierre', '#f0d8ac', 1.2); boite('eg_t', (-2.2, YF + 6, 0), (2.2, YF + 10, 13.5), cl, .05); t = cylindre('eg_f', (0, YF + 8, 13.5), 3.2, .05, 7.5, uni('#5f6a8a', .7), 4); t.data.transform(Matrix.Translation((0, YF + 8, 0)) @ Matrix.Rotation(math.radians(45), 4, 'Z') @ Matrix.Translation((0, -YF - 8, 0))); [boite('eg_o', (s * .95 - .42, YF + 5.94, 10.2), (s * .95 + .42, YF + 6.02, 12.4), uni('#4a5068', .6), .02) for s in (-1, 1)]
    r = NT.lier(bpy.data.objects.new('est', None)); r.location = (14.2 - YF, 0, 0); r.location = (5.2, 0, 0); r.rotation_euler.z = -R90
    for o in list(bpy.data.objects):
        if o.name not in av and o is not r and o.parent is None: o.parent = r
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.parent is r]: w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w
    bpy.data.objects.remove(r)


LAMPE = (2.3, .6, 0); FONTAINE = (-3.6, 1.4, 0)
MARCHE = (('fruits', 6.6, 2.6, 0), ('legumes', 9.9, 1.2, -38), ('fromage', -8.6, 5.4, 12), ('miel', -10.6, -5.2, 172), ('fleurs', 6.8, -5.2, 188))


def place(sc, heure='jour', heures=((0, '8:00'),), fps=24, marche=True, rue=True):
    """La place entière. heure règle les fenêtres et les lampes ; la lumière se pose avec lumiere(sc, heure). marche=False : les étals sont rangés."""
    nuit = heure != 'jour'; av0 = noms(); pave = MP.matiere('moellons', '#d9b98e', .62); dal = MP.matiere('dalles', '#e8c898', .8)
    boite('sol', (-13.9, -YF, -.12), (14.2, YF, 0), pave, 0); boite('sol_l', (-70, -60, -.40), (60, 60, -.13), uni('#a8a060', .95), 0); [boite('tr', (-13.9, a, -.02), (14.2, b, .10), dal, .02) for a, b in ((YF - 1.9, YF), (-YF, -YF + 1.9))]; [boite('tb', (-13.9, a, -.02), (14.2, b, .115), MP.matiere('crepi', '#fff0d0', .5), .015) for a, b in ((YF - 2.02, YF - 1.88), (-YF + 1.88, -YF + 2.02))]
    for r0, r1, c in ((2.05, 2.55, '#d89a78'), (3.9, 4.25, '#d89a78')):   # deux anneaux de briques autour de la fontaine
        n = 72; V = [(FONTAINE[0] + q * math.cos(2 * math.pi * i / n), FONTAINE[1] + q * math.sin(2 * math.pi * i / n), .006) for q in (r0, r1) for i in range(n)]; me = bpy.data.meshes.new('ann'); me.from_pydata(V, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); me.materials.append(MP.matiere('dalles', c, .4)); NT.lier(bpy.data.objects.new('ann', me))
    av = noms(); [_facade(k + 6, s, nuit) for k, s in enumerate(SUD)]; _demi_tour(av, -YF)
    [_facade(k, s, nuit) for k, s in enumerate(NORD)]; _mairie(sc, nuit, heures, fps); _est(nuit)
    if rue: _rue_ouest(nuit)
    _bords(nuit)
    fontaine(*FONTAINE[:2]); _arret(-11.6, 3.9); banc(-6.9, -2.6, 90); banc(.6, -6.2, 180); banc(11.6, -2.4, -90); _feuilles_mortes(); _guirlandes(nuit)
    for i, (x, y, h) in enumerate(((-7.4, 3.4, 5.0), (11.4, 5.0, 5.2), (-6.6, -5.6, 4.8), (10.9, -5.4, 5.0), (3.4, -5.9, 4.6))): NT.arbre(f'pl{i}', (x, y, 0), h, 'automne', i + 2); cylindre(f'pl{i}_g', (x, y, -.01), .62, .62, .05, uni('#4a5068', .5, .4), 24, .01)
    for i, x in enumerate((-12.9, -5.9, 4.5, 12.4)): DM.pot(f'po{i}', (x, YF - .62, .10), .24, .34, (('#ff5a3a', '#ffb02e', '#e8402e'), ('#c86ae0', '#ffffff', '#a04ac0'))[i % 2], i + 1)
    for i, x in enumerate((-9.6, -.2, 8.2)): DM.pot(f'pp{i}', (x, -YF + .62, .10), .24, .34, (('#ffd23a', '#ff8a2a', '#f0a020'), ('#ff5a8a', '#ffffff', '#e8407a'))[i % 2], i + 9)
    bj = uni('#ffc62e', .4); boite('bl', (5.0, YF - .62, .10), (5.5, YF - .22, 1.30), bj, .05); boite('bl_f', (5.08, YF - .64, 1.02), (5.42, YF - .60, 1.08), uni('#22409a', .5), .004); image('bl_l', affiche('boite', [('LETTRES', 90, 70)], 420, 140, '#ffc62e', '#22409a'), .40, .133, (5.25, YF - .625, .82), (R90, 0, 0), emit=.2)   # la boîte jaune devant la poste
    souder(av0, garder=('pl4',)); av1 = noms(); L = [Lampe(x, y, nuit, nuit) for x, y in ((-10.2, -1.9), (9.2, -1.6), (-1.4, -4.9))]; hist = Lampe(*LAMPE[:2], nuit, nuit, histoire=True); souder(av1, garder=('la_v', 'lampe_histoire'))
    E = {g: etal(x, y, g, c, nuit) for g, x, y, c in MARCHE} if marche else {}
    loc = lambda g, dx, dy: tuple(Matrix.Rotation(math.radians(next(m[3] for m in MARCHE if m[0] == g)), 2) @ Vector((dx, dy)) + Vector(next(m[1:3] for m in MARCHE if m[0] == g))) + (0,)
    return {'lampe': hist, 'fontaine': FONTAINE, 'margelle': (FONTAINE[0] + .2, FONTAINE[1] - 1.68, .56), 'etals': E, **({f'derriere_{g}': loc(g, 0, .72) for g in E}), **({f'devant_{g}': loc(g, 0, -1.25) for g in E}), 'bus': (-10.4, 2.2, 0), 'porte_mairie': (-.7, YF - 1.0, .51), 'porte_boulangerie': (-10.1, YF - .75, .10), 'porte_coiffeur': (-8.3, YF - .75, .10), 'porte_poste': (7.3, YF - .75, .10)}


def lumiere(sc, heure='jour'):
    """Jour : soleil bas d'octobre, chaud, ombres longues. Soir : ciel orangé. Nuit : bleu, tout vient des fenêtres et des lampes."""
    if heure == 'jour': NT.ciel(sc, 'jour', force=.95); NT.soleil(sc, -38, 40, 4.4, '#ffe0a8', .8); return
    if heure == 'soir': NT.ciel(sc, 'soir', force=1.25); NT.soleil(sc, -64, 18, 3.0, '#ffa060', 1.6); return
    NT.ciel(sc, 'nuit', force=2.7); NT.soleil(sc, 30, 48, .55, '#8fb0ff', 1.5)


if __name__ == '__main__':   # contrôle : python decor_village.py jour|soir|nuit sortie [pct] [vues]
    import sys, time
    h, out = sys.argv[1:3]; pct = int(sys.argv[3]) if len(sys.argv) > 3 else 40; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; t = time.time(); place(sc, h); lumiere(sc, h); print('décor', round(time.time() - t, 1), 's', len(bpy.data.objects), 'objets', flush=True)
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1920, 1080; r.resolution_percentage = pct; c = sc.cycles; c.samples = 6; c.use_denoising = True; c.denoising_quality = 'FAST'; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    V = {'nord': ((0, -7.2, 1.7), (-.5, 9, 2.9), 24), 'sud': ((.5, 6.8, 1.7), (0, -9, 2.8), 24), 'ouest': ((8, -1.5, 1.8), (-14, .8, 2.0), 26), 'est': ((-9.5, -.5, 1.8), (14, .5, 2.6), 24), 'haut': ((9, -13, 13), (-1, 1.5, 0), 26), 'lampe': ((.4, -4.2, 1.5), (3.2, 4, 1.6), 30), 'etal': ((5.6, -1.2, 1.5), (6.8, 3.2, 1.35), 34), 'boul': ((-9.4, 3.2, 1.5), (-11.4, 9, 2.2), 26)}
    for n in (sys.argv[4].split(',') if len(sys.argv) > 4 else V):
        p, v, l = V[n]; k = bpy.data.cameras.new(n); k.lens = l; k.sensor_width = 36; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/{h}_{n}.jpg'; t = time.time(); bpy.ops.render.render(write_still=True); print(n, round(time.time() - t, 1), 's', flush=True)
