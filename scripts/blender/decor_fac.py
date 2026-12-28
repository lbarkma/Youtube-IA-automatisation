"""Décors de fac façon TOI (22/12), pour les Shorts ET les longues : amphi, cuisine de coloc, campus sous la neige le soir.

    import decor_fac as FAC
    P = FAC.amphi(sc, titre='LA TRICHE')      # P['prof'], P['rangs'][k] = [(x, y, z), …] pieds des étudiants (assis) au rang k
    P = FAC.coloc(sc)                         # P['frigo'] devant le frigo ouvert, P['gauche'] à côté
    P = FAC.cantine(sc)                       # P['g'], P['d'], P['gg'], P['dd'] : assis derrière les tables ; P['fond'] : rangée du fond
    P = FAC.campus(sc, fps, duree)            # P['g'], P['d'] : deux persos debout sous le lampadaire
    FAC.lumiere(sc, 'jour' | 'soir')

Chaque décor est à l'origine : un seul par scène. Amphi : le tableau est en +Y, les gradins montent vers -Y ; on filme le prof
depuis les rangs (vers +Y) et les étudiants depuis l'estrade (vers -Y : les cartes se retournent toutes seules).
"""
import math
import os

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import boule

TMP = '/tmp/decor_fac'; ENCRE = '#2b2470'; R90 = math.pi / 2


def _lampe(nom, e, s, col, lo, ro=(0, 0, 0), genre='AREA'):
    L = bpy.data.lights.new(nom, genre); L.energy = e; L.color = col; o = NT.lier(bpy.data.objects.new(nom, L)); o.location = lo; o.rotation_euler = [math.radians(v) for v in ro]; o.visible_camera = False
    if genre == 'AREA': L.size = s
    else: L.shadow_soft_size = s
    return o


def _tableau_noir(titre, sous, camembert='3 % = tout'):
    p = f'{TMP}/tableau.png'; os.makedirs(TMP, exist_ok=True); W, H = 1680, 620; r = np.random.default_rng(4); im = Image.new('RGB', (W, H), '#1f6a58'); d = ImageDraw.Draw(im)
    for _ in range(26):   # traces d'éponge
        x, y = r.integers(-100, W), r.integers(0, H); d.line([x, y, x + r.integers(200, 700), y + r.integers(-30, 30)], fill='#2a7864', width=int(r.integers(20, 70)))
    im = im.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(im); c = '#f6fff6'
    d.text((90, 60), 'CHAPITRE 7', font=_font(76), fill='#ffe27a'); d.text((90, 160), titre, font=_font(170), fill=c); d.line([92, 356, 92 + d.textlength(titre, font=_font(170)), 350], fill='#ff9a8a', width=12)
    for i, t in enumerate(sous): d.ellipse([100, 418 + 84 * i, 126, 444 + 84 * i], fill='#ffe27a'); d.text((156, 392 + 84 * i), t, font=_font(62), fill=c)
    d.ellipse([1290, 90, 1590, 390], outline=c, width=8); [d.line([1440, 240, 1440 + 150 * math.cos(a), 240 + 150 * math.sin(a)], fill=c, width=7) for a in (-1.57, .4, 2.3)]; d.text((1330, 420), camembert, font=_font(50), fill='#9fe0ff')
    im.save(p); return p


def amphi(sc, titre='LA TRICHE', sous=("Pourquoi c'est mal", 'Les conséquences'), rangs=5, camembert='3 % = tout'):
    """Amphi en bois clair : tableau, pupitre, gradins qui montent, hautes fenêtres à gauche, appliques."""
    bois, clair, mur = MP.matiere('planches', '#c8803f', .55, (0, 90, 0)), MP.matiere('planches', '#e8b070', .45, (0, 90, 0)), MP.matiere('crepi', '#f6dcae', .8, varie=.10); lam = MP.matiere('planches', '#2f7f8f', .5); sol = MP.matiere('planches', '#a8663a', .9)
    X, H, YF, YB = 4.2, 5.6, 5.0, -7.2; blanc = uni('#fff6e4', .5)
    boite('sol', (-X, YB, -.1), (X, YF, 0), sol, 0); boite('plafond', (-X, YB, H), (X, YF, H + .1), MP.matiere('crepi', '#fff0d4', .9), 0); boite('estrade', (-X, 2.9, 0), (X, YF, .16), bois, .02)
    # mur du tableau
    boite('mur_t', (-X, YF, 0), (X, YF + .2, H), mur, 0); boite('lam_t', (-X, YF - .05, .16), (X, YF, 1.05), lam, .006); boite('cim_t', (-X, YF - .08, 1.05), (X, YF, 1.13), clair, .012)
    boite('tab_cadre', (-2.2, YF - .10, 1.28), (2.2, YF - .02, 2.96), bois, .02); image('tableau', _tableau_noir(titre, sous, camembert), 4.2, 1.55, (0, YF - .112, 2.12), (R90, 0, 0), emit=.12); boite('tab_craie', (-2.1, YF - .22, 1.24), (2.1, YF - .08, 1.29), bois, .012)
    [boite(f'craie{i}', (-1.6 + .22 * i, YF - .18, 1.29), (-1.52 + .22 * i, YF - .16, 1.31), uni(c, .8), .004) for i, c in enumerate(('#ffffff', '#ffe27a', '#ff9a8a', '#9fe0ff'))]; boite('eponge', (1.2, YF - .19, 1.29), (1.4, YF - .11, 1.35), uni('#ffd23a', .9), .015)
    cylindre('horloge', (3.05, YF - .06, 2.6), .27, .27, .05, uni('#2b3a6a', .4), 40, .01, axe=(0, 1, 0)); cylindre('horloge_f', (3.05, YF - .075, 2.6), .235, .235, .02, uni('#fffaf0', .5), 40, 0, axe=(0, 1, 0)); [tuyau('aig', [(3.05, YF - .085, 2.6), (3.05 + dx, YF - .085, 2.6 + dz)], .010, uni(ENCRE, .5)) for dx, dz in ((.09, .10), (-.03, .18))]
    for i, (x, c) in enumerate(((-3.35, '#e8503a'), (-2.75, '#3f7ac8'))): boite(f'affiche{i}', (x - .22, YF - .03, 1.75), (x + .22, YF - .01, 2.4), uni(c, .7), .004); boite(f'aff_b{i}', (x - .15, YF - .04, 1.95), (x + .15, YF - .03, 2.25), uni('#fff0c8', .7), .003)
    # pupitre du prof
    boite('bureau', (-1.15, 3.55, .16), (1.15, 3.7, 1.0), bois, .02); boite('bureau_p', (-1.25, 3.48, 1.0), (1.25, 4.12, 1.06), clair, .015); [boite('bureau_m', (x - .42, 3.53, .3), (x + .42, 3.56, .9), clair, .012) for x in (-.55, .55)]
    for i, (dx, c) in enumerate(((0, '#e8503a'), (.02, '#3f7ac8'), (-.015, '#ffc21e'))): boite(f'livre{i}', (-1.0 + dx, 3.62, 1.06 + .055 * i), (-.66 + dx, 3.88, 1.112 + .055 * i), uni(c, .6), .008)
    cylindre('tasse', (.92, 3.72, 1.06), .045, .05, .11, uni('#ffffff', .4), 20, .005); boule('pomme', (-.83, 3.75, 1.27), .055, uni('#e8203a', .35)); pot('plante_a', (3.4, 4.3, .16), .2, .34, ('#58ae50', '#3f8f2c', '#8fd06a'), 5, '#fbf0dc')
    # gradins
    P = {'prof': (.15, 4.35, .10), 'rangs': []}
    for k in range(rangs):
        y, z = 1.35 - 1.35 * k, .38 * k; boite(f'grad{k}', (-X, y - 1.0, 0), (X, y + .36, z + .002), sol if k else sol, .01)
        for x0, x1 in ((-3.3, -.0), (.0, 3.3)):   # deux longs pupitres, allée sur les côtés
            boite(f'pup{k}', (x0 + .01, y + .02, z), (x1 - .01, y + .09, z + .78), bois, .012); boite(f'pup_p{k}', (x0 + .005, y - .34, z + .78), (x1 - .005, y + .13, z + .83), clair, .012)
            [boite(f'pup_m{k}', (x0 + .12 + j * 1.06, y + .085, z + .12), (x0 + 1.05 + j * 1.06, y + .105, z + .66), clair, .01) for j in range(3)]
            boite(f'banc{k}', (x0 + .05, y - .92, z + .42), (x1 - .05, y - .60, z + .47), clair, .012); boite(f'dos{k}', (x0 + .05, y - .97, z + .5), (x1 - .05, y - .92, z + .86), bois, .012)
        P['rangs'].append([(x, y - .55, z - .32) for x in (-2.7, -1.75, -.85, .1, 1.05, 2.0, 2.85)]); r = np.random.default_rng(k)
        for i, x in enumerate((-2.5, -1.45, -.6, .45, 1.4, 2.4)):   # cahiers et trousses
            c = ('#e8503a', '#3f7ac8', '#2f9a4a', '#ffc21e', '#8a5ad0')[(i + 2 * k) % 5]; o = boite(f'cahier{k}{i}', (-.12, -.09, 0), (.12, .09, .018), uni(c, .7), .004); o.location = (x + r.uniform(-.1, .1), y - .12, z + .832); o.rotation_euler.z = r.uniform(-.4, .4)
    # murs de côté : hautes fenêtres lumineuses à gauche, lambris ; appliques à droite ; mur du fond avec portes
    for s in (-1, 1):
        boite(f'mur_c{s}', (s * X - .1, YB, 0), (s * X + .1, YF, H), mur, 0); boite(f'lam_c{s}', (s * (X - .1) - .025, YB, 0), (s * (X - .1) + .025, YF, 1.6), lam, .006)
        for i, y in enumerate(np.arange(-5.2, 4.2, 2.3)):
            if s < 0:
                x = -X + .11; boite('fen_v', (x, y - .6, 2.0), (x + .02, y + .6, 4.5), uni('#cfe9ff', .3, 0, 1.5), 0); [boite('fen_m', (x, a, b), (x + .07, c, d), blanc, .01) for a, b, c, d in ((y - .68, 1.92, y - .58, 4.58), (y + .58, 1.92, y + .68, 4.58), (y - .68, 1.9, y + .68, 2.0), (y - .68, 4.5, y + .68, 4.6), (y - .035, 2.0, y + .035, 4.5), (y - .6, 3.2, y + .6, 3.27))]
            else: cylindre('appl', (X - .2, y, 2.6), .10, .16, .24, uni('#ffe2a0', .6, 0, 2.4), 20, .01); boite('appl_s', (X - .24, y - .03, 2.5), (X - .1, y + .03, 2.62), uni('#b8862a', .35, .7), .01)
    boite('mur_b', (-X, YB - .2, 0), (X, YB, H), mur, 0); zb = .38 * (rangs - 1); boite('lam_b', (-X, YB, 0), (X, YB + .05, zb + 1.5), lam, .006)
    for x in (-2.6, 2.6): boite('porte', (x - .55, YB + .02, zb), (x + .55, YB + .10, zb + 2.1), bois, .02); boite('sortie', (x - .3, YB + .05, zb + 2.25), (x + .3, YB + .1, zb + 2.5), uni('#2fae5a', .5, 0, 1.6), .01)
    boite('gr_haut', (-X, YB, 0), (X, 1.35 - 1.35 * (rangs - 1) - .9, zb), sol, 0)
    for i, y in enumerate((-4.2, -1.2, 1.8)): boite(f'neon{i}', (-2.2, y - .16, H - .5), (2.2, y + .16, H - .42), uni('#fff4d8', .5, 0, 3.0), .02); [tuyau('neon_f', [(x, y, H), (x, y, H - .42)], .008, uni(ENCRE, .5)) for x in (-1.8, 1.8)]
    _lampe('am_fen', 150, 4.0, (.86, .93, 1), (-3.9, -.5, 3.4), (0, -72, 0)); _lampe('am_haut', 95, 4.5, (1, .93, .8), (.6, -.6, 5.0)); _lampe('am_estrade', 62, 2.2, (1, .93, .8), (.4, 2.1, 4.2), (32, 0, 0)); _lampe('am_etud', 58, 2.6, (1, .92, .8), (0, 3.4, 3.4), (-52, 0, 0))
    return P


def yaourt(nom, pos, coul='#ff6fa0', vide=False, couche=False):
    """Pot de yaourt : pot blanc, bande de couleur, opercule (ou cuillère dedans quand il est vide)."""
    x, y, z = pos; ax = (1, .25, 0) if couche else None; q = (lambda h: (x + h, y + h * .25, z + .04)) if couche else (lambda h: (x, y, z + h))
    cylindre(nom, q(0), .034, .042, .085, uni('#ffffff', .4), 20, .004, axe=ax); cylindre(nom + '_b', q(.022), .0385, .0415, .04, uni(coul, .5), 20, 0, axe=ax)
    if not vide: cylindre(nom + '_o', q(.085), .046, .046, .005, uni('#d8dce8', .25, .8), 20, .001)
    elif not couche: tuyau(nom + '_c', [(x, y, z + .03), (x + .03, y - .01, z + .15)], .006, uni('#c8ccd8', .2, .9))


def _post_it(txt, coul, nom, taille=84):
    p = f'{TMP}/{nom}.png'; os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (420, 420), coul); d = ImageDraw.Draw(im); L = txt.split('|')
    for i, t in enumerate(L): d.text((210, 210 + (i - (len(L) - 1) / 2) * 105), t, font=_font(taille), fill=ENCRE, anchor='mm')
    im.save(p); return p


def coloc(sc):
    """Cuisine de coloc étudiante, le soir : frigo grand ouvert plein de yaourts, évier qui déborde, guirlande, post-it."""
    mur, bas = MP.matiere('crepi', '#f7c46a', .8, varie=.1), uni('#3fa8a0', .55); car = MP.matiere('damier', None, .35); bo = MP.matiere('planches', '#c8803f', .4, (0, 90, 0)); cl = uni('#fbf3e6', .5); Y, X, H = 2.3, 2.5, 2.7
    boite('sol', (-X, -3.5, -.1), (X, Y, 0), MP.matiere('damier', None, .9), 0); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mur, 0); boite('plafond', (-X, -2, H), (X, Y, H + .1), MP.matiere('crepi', '#fff0d4', .8), 0)
    for s in (-1, 1): boite(f'mur_c{s}', (s * X - .1, -3.5, 0), (s * X + .1, Y, H), mur, 0)
    # faïence : carreaux clairs un par un derrière le plan de travail
    r = np.random.default_rng(3); [boite('faience', (x + .004, Y - .015, z + .004), (x + .146, Y + .005, z + .146), uni(('#ffffff', '#eaf6f4', '#d8efec', '#ffffff')[r.integers(0, 4)], .25), .008) for x in np.arange(-2.4, .3, .15) for z in np.arange(.94, 1.52, .15)]
    # plan de travail, évier plein, étagère
    boite('meuble', (-2.4, 1.75, .08), (.28, Y, .88), bas, .015); boite('plan', (-2.42, 1.7, .88), (.3, Y, .94), bo, .015); boite('plinthe', (-2.4, 1.8, 0), (.28, Y, .08), uni('#2b3a50', .7), 0)
    for i, x in enumerate((-2.05, -1.38, -.71, -.04)): boite(f'pmeuble{i}', (x - .31, 1.73, .13), (x + .31, 1.755, .83), uni('#5cc4ba', .5), .012); boule(f'poig{i}', (x + .23, 1.715, .52), .022, uni('#ffd23a', .3, .5), seg=12)
    boite('evier', (-1.75, 1.82, .925), (-1.15, 2.18, .95), uni('#c8d0dc', .25, .8), .01); tuyau('robinet', [(-1.45, 2.22, .94), (-1.45, 2.22, 1.24), (-1.45, 2.16, 1.31), (-1.45, 2.06, 1.29), (-1.45, 2.05, 1.2)], .016, uni('#d8dce8', .15, .9))
    for i in range(9): cylindre(f'assiette{i}', (-1.62 + .02 * math.sin(i * 2.1), 1.98, .95 + i * .021), .09, .125, .018, uni(('#ffffff', '#ffd9a0', '#bfe4ff')[i % 3], .3), 28, .004)
    for i, (x, y, z, c) in enumerate(((-1.34, 1.95, .95, '#e8503a'), (-1.24, 2.05, .95, '#3f7ac8'), (-1.33, 1.96, 1.06, '#ffc21e'), (-1.05, 1.9, .94, '#ffffff'))): cylindre(f'tassev{i}', (x, y, z), .04, .046, .1, uni(c, .4), 20, .005)
    cylindre('casserole', (-.62, 1.98, .94), .15, .15, .13, uni('#d0453a', .35), 32, .01); boite('cass_m', (-.47, 1.96, 1.02), (-.2, 2.0, 1.045), uni('#2b2b3a', .5), .01); [cylindre('pate', (-.62 + .05 * math.cos(a), 1.98 + .05 * math.sin(a), .98), .006, .006, .26, uni('#ffdf8a', .7), 8, 0, axe=(.4 * math.cos(a), .4 * math.sin(a), 1)) for a in np.arange(0, 6.2, .7)]
    boite('etagere', (-2.2, Y - .22, 1.68), (-.1, Y, 1.72), bo, .01); [boite('eq', (x - .015, Y - .2, 1.55), (x + .015, Y, 1.68), uni('#8a4e28', .6), .006) for x in (-2.0, -.3)]
    for i, (x, h, c) in enumerate(((-2.05, .2, '#e8503a'), (-1.87, .15, '#ffd23a'), (-1.7, .22, '#3f8cff'), (-1.05, .16, '#ff8a5a'), (-.88, .2, '#8a5ad0'))): cylindre(f'bocal{i}', (x, Y - .11, 1.72), .06, .06, h, uni(c, .35), 24, .012); cylindre(f'bocal_c{i}', (x, Y - .11, 1.72 + h), .05, .05, .025, uni('#fbf0dc', .5), 24, .005)
    pot('plante_e', (-1.38, Y - .11, 1.72), .075, .12, ('#58ae50', '#3f8f2c', '#8fd06a'), 2, '#fbf0dc'); pot('plante_e2', (-.5, Y - .11, 1.72), .07, .11, ('#ff6fa0', '#ff9ac0', '#ffffff'), 4, '#3f7ac8')
    # frigo grand ouvert : coque creuse, clayettes, yaourts
    fx0, fx1, fy, fz = .55, 1.35, 1.55, 1.92; f = uni('#ff7a5a', .3); it = uni('#dff2ff', .4, 0, .08)
    for n, a, b in (('f_g', (fx0, fy, .06), (fx0 + .06, Y, fz)), ('f_d', (fx1 - .06, fy, .06), (fx1, Y, fz)), ('f_h', (fx0, fy, fz - .06), (fx1, Y, fz)), ('f_b', (fx0, fy, .06), (fx1, Y, .14))): boite(n, a, b, f, .03)
    boite('f_fond', (fx0 + .05, Y - .1, .13), (fx1 - .05, Y - .05, fz - .05), it, 0); [boite('f_int', (x, fy + .02, .13), (x + .012, Y - .06, fz - .05), it, 0) for x in (fx0 + .06, fx1 - .072)]
    vi = uni('#cfeaff', .1, 0, .15); Z = (.5, .84, 1.18, 1.5); [boite(f'clay{i}', (fx0 + .07, fy + .05, z - .012), (fx1 - .07, Y - .1, z), vi, .003) for i, z in enumerate(Z)]
    for j, z in enumerate((Z[1], Z[2])):   # les yaourts du héros… et les trous
        for i in range(6):
            if (i + j) % 3 != 1: yaourt(f'y{j}{i}', (fx0 + .14 + .104 * i, fy + .14, z), ('#ff6fa0', '#ffb21e', '#8a5ad0')[(i + j) % 3])
    boite('lait', (fx0 + .12, fy + .1, Z[0]), (fx0 + .21, fy + .19, Z[0] + .24), uni('#3f8cff', .5), .008); boite('fromage', (fx0 + .3, fy + .1, Z[0]), (fx0 + .52, fy + .24, Z[0] + .09), uni('#ffd23a', .5), .02); [boule('tomate', (fx0 + .58 + .05 * (i % 2), fy + .12 + .07 * (i // 2), Z[0] + .04), .042, uni('#e8203a', .3), seg=14) for i in range(4)]; boite('pizza', (fx0 + .12, fy + .08, Z[3]), (fx0 + .62, fy + .5, Z[3] + .05), uni('#e8c08a', .8), .006)
    [boule('salade', (fx0 + .2 + .2 * i, fy + .2, .24), .1, uni('#6abf4a', .8), (1, 1, .8), 14) for i in range(3)]
    o = boite('f_porte', (0, -.78, .06), (.07, 0, fz), f, .03); o.location = (fx1 + .01, fy, 0); o.rotation_euler.z = math.radians(16); q = boite('f_porte_i', (-.012, -.72, .12), (0, -.05, fz - .06), it, 0); q.parent = o; [setattr(boite(f'balc{i}', (-.1, -.7, z), (-.012, -.08, z + .09), vi, .006), 'parent', o) for i, z in enumerate((.4, .85, 1.3))]
    for i, (y, c) in enumerate(((-.6, '#e8503a'), (-.48, '#2f9a4a'), (-.34, '#ffd23a'), (-.2, '#ffffff'))): b = cylindre(f'bout{i}', (-.055, y, .42), .036, .036, .22, uni(c, .3), 18, .01); b.parent = o
    boite('f_dessus', (fx0 + .1, 1.75, fz), (fx1 - .15, 2.2, fz + .16), uni('#c89058', .8), .01); image('post', _post_it("PAS TOUCHE|À MES|YAOURTS", '#ffe27a', 'post1'), .2, .2, (.12, Y - .02, 1.38), (R90, .06, 0), emit=.3)
    # table devant avec les pots vides ; guirlande, affiche, fenêtre de nuit
    boite('table_p', (-1.5, .35, .72), (.35, .95, .76), bo, .015); [cylindre('table_j', (x, y, 0), .03, .035, .72, uni('#8a4e28', .6), 14, .004) for x in (-1.4, .25) for y in (.43, .87)]
    for i, (x, y, k) in enumerate(((-.35, .55, 0), (-.22, .62, 0), (-.1, .53, 0), (-.28, .72, 0), (.05, .66, 1), (-.52, .66, 1), (.16, .52, 0), (-.05, .78, 0))): yaourt(f'v{i}', (x, y, .762), ('#ff6fa0', '#ffb21e', '#8a5ad0')[i % 3], True, bool(k))
    image('affiche_c', _post_it('COLOC|DES|CHAMPIONS', '#ff9ac0', 'coloc'), .5, .5, (1.95, Y - .012, 1.75), (R90, -.03, 0), emit=.15)
    P = [(-2.4 + 4.8 * u, Y - .09, 2.42 - .13 * abs(math.sin(u * math.pi * 3))) for u in np.linspace(0, 1, 60)]; tuyau('guir_fil', P, .006, uni(ENCRE, .6)); [boule('guir_a', (p[0], p[1], p[2] - .035), .028, uni(('#ffd070', '#ff8a5a', '#8fd0ff', '#ff9ac0')[i % 4], .3, 0, 4), seg=12) for i, p in enumerate(P[1:-1:3])]
    _lampe('co_haut', 75, 1.6, (1, .86, .62), (-.3, .6, 2.6)); _lampe('co_dev', 62, 2.6, (1, .93, .84), (-.6, -2.0, 2.2), (58, 0, -10)); _lampe('co_frigo', 8, .35, (.8, .94, 1), ((fx0 + fx1) / 2, fy + .16, fz - .12)); _lampe('co_frigo2', 5, .5, (.8, .94, 1), ((fx0 + fx1) / 2, fy + .1, 1.1), (90, 0, 180))
    return {'frigo': (.42, 1.22, 0), 'gauche': (-.62, 1.3, 0)}

def cantine(sc, menu=('CHILI', 'TRÈS PIQUANT')):
    """Cantine de fac : deux tables face à nous, self vitré avec plats qui fument, ardoise du menu, baies vitrées sur la neige."""
    mur, lam = MP.matiere('crepi', '#ffe3a6', .8, varie=.08), uni('#2fa39a', .5); bo, ro = MP.matiere('planches', '#e0a060', .45, (0, 90, 0)), uni('#ff7a4a', .4); inox, bl, fo = uni('#cfd6e0', .22, .85), uni('#fff8ea', .4), uni('#2b3a6a', .4, .3); X, Y, H = 4.0, 5.6, 3.15
    boite('sol', (-X, -4.5, -.1), (X, Y, 0), MP.matiere('damier', None, .9, varie=.05), 0); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mur, 0); boite('lam_f', (-X, Y - .03, 0), (X, Y, 1.15), lam, .004); boite('lam_l', (-X, Y - .05, 1.15), (X, Y, 1.22), bl, .01); boite('plafond', (-X, -4.5, H), (X, Y, H + .1), MP.matiere('planches', '#fff0d0', .8, varie=.05), 0); [boite('poutre', (-X, y, H - .16), (X, y + .2, H + .01), bo, .015) for y in (.2, 2.2, 4.2)]
    for s in (-1, 1): boite('mur_c', (s * X - .1, -4.5, 0), (s * X + .1, Y, H), mur, 0); boite('lam_c', (s * (X - .1) - .02, -4.5, 0), (s * (X - .1) + .02, Y, 1.15), lam, .004)
    # self au fond à droite : comptoir, bacs de nourriture, vitre bombée, lampes chauffantes
    boite('self', (.1, 4.2, 0), (3.8, 5.0, .92), uni('#ff9a4a', .5), .02); [boite('self_p', (.2 + .6 * i, 4.17, .1), (.72 + .6 * i, 4.21, .82), uni('#ffb76a', .5), .015) for i in range(6)]; boite('self_h', (.05, 4.1, .92), (3.85, 5.05, .97), inox, .012); [tuyau('rail', [(.1, 3.98 - .09 * i, .84), (3.8, 3.98 - .09 * i, .84)], .014, inox) for i in range(3)]
    r = np.random.default_rng(5)
    for i, c in enumerate(('#d8401e', '#ffd23a', '#6abf4a', '#e8803a', '#fff0c8', '#c83a2a')):
        x = .22 + .6 * i; boite('bac', (x, 4.3, .965), (x + .52, 4.85, 1.0), inox, .01); [boule('plat', (x + r.uniform(.07, .45), r.uniform(4.37, 4.78), 1.0), r.uniform(.05, .085), uni(c, .6), (1, 1, .7), 12) for _ in range(12)]
    boite('vitre_t', (.1, 4.25, 1.52), (3.8, 4.75, 1.55), uni('#d8f0ff', .1, 0, .25), .01); [cylindre('mont', (x, 4.3, .97), .015, .015, .56, inox, 12) for x in (.15, 1.35, 2.55, 3.75)]
    for i in range(4): x = .55 + .95 * i; tuyau('lc_f', [(x, 4.55, H), (x, 4.55, 2.25)], .01, fo); cylindre('lc', (x, 4.55, 2.0), .17, .05, .26, uni('#e8503a', .4), 24, .008); boule('lc_a', (x, 4.55, 2.02), .06, uni('#ffd890', .3, 0, 6), seg=14)
    # ardoise du menu
    p = f'{TMP}/menu.png'; os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (900, 640), '#26345e'); d = ImageDraw.Draw(im); d.text((450, 80), 'MENU DU JOUR', font=_font(92), fill='#ffe27a', anchor='mm'); d.line([120, 145, 780, 145], fill='#ffffff', width=7); d.text((450, 270), menu[0], font=_font(190), fill='#ffffff', anchor='mm'); d.text((450, 420), menu[1], font=_font(104), fill='#ff8a6a', anchor='mm')
    for i in range(3): x = 300 + 150 * i; d.pieslice([x - 60, 480, x + 60, 640], 200, 340, fill='#e8203a'); d.polygon([(x - 57, 538), (x + 57, 538), (x + 10, 612)], fill='#e8203a'); d.line([x, 486, x + 14, 466], fill='#6abf4a', width=14)
    im.save(p); boite('ard_c', (-1.72, Y - .06, 1.62), (-.08, Y - .01, 2.82), bo, .02); image('ardoise', p, 1.54, 1.10, (-.9, Y - .07, 2.22), (R90, 0, 0), emit=.2)
    # baie vitrée à gauche au fond, neige dehors
    boite('baie_v', (-3.75, Y - .03, 1.35), (-1.95, Y - .015, 3.05), uni('#bfe0ff', .3, 0, 1.0), 0); [boite('baie_m', (a, Y - .09, b), (c, Y, e), bl, .012) for a, b, c, e in ((-3.82, 1.28, -3.72, 3.12), (-1.98, 1.28, -1.88, 3.12), (-3.82, 3.02, -1.88, 3.12), (-3.82, 1.28, -1.88, 1.38), (-2.88, 1.35, -2.82, 3.05), (-3.75, 2.4, -1.95, 2.46))]; [boule('b_ng', (-3.7 + .16 * i, Y - .03, 1.40), .09 + .03 * math.sin(i * 1.7), uni('#ffffff', .9), (1.3, .3, .8), 14) for i in range(12)]
    # suspensions rondes, fanions
    for i, (x, y) in enumerate(((-1.5, 1.9), (.1, 3.2), (1.6, 1.9), (-2.2, 3.6))): tuyau('su_f', [(x, y, H), (x, y, 2.6)], .009, fo); boule('su', (x, y, 2.45), .17, uni('#fff0c0', .4, 0, 1.7), seg=24)
    P = [(-3.9 + 7.8 * u, 3.4, 2.92 - .34 * abs(math.sin(u * math.pi * 3))) for u in np.linspace(0, 1, 70)]; tuyau('fan_f', P, .007, bl)
    for i, q in enumerate(P[1:-1:2]): me = bpy.data.meshes.new('fan'); me.from_pydata([(q[0] - .09, q[1], q[2]), (q[0] + .09, q[1], q[2]), (q[0], q[1], q[2] - .22)], [], [(0, 1, 2)]); me.materials.append(uni(('#e8203a', '#ffc21e', '#2f9a4a', '#3f8cff', '#fff6e4')[i % 5], .7, 0, .12)); NT.lier(bpy.data.objects.new('fan', me))
    for i, (x, t, k) in enumerate(((.62, '5 FRUITS|PAR JOUR', '#ff9ac0'), (1.5, 'MERCI DE|DÉBARRASSER', '#8fe0c8'), (2.45, 'SOIRÉE|JEUDI', '#ffe27a'))): boite('af_c', (x - .33, Y - .04, 1.92), (x + .33, Y - .01, 2.58), bl, .01); image(f'af{i}', _post_it(t, k, f'cant{i}') if len(t) < 16 else _post_it(t, k, f'cant{i}', 62), .6, .6, (x, Y - .05, 2.25), (R90, 0, 0), emit=.15)
    boite('jard', (-.75, 4.2, 0), (-.15, 4.6, .7), bo, .02); [NT.poser(NT.touffe(f'jard_p{i}', [(0, 0, 0, .2), (.08, .05, .22, .15), (-.06, 0, .3, .12)], 1500, .1, ['#1f7a3a', '#58ae50', '#a8e08a'], None, 0, i), f'jard_p{i}', (-.6 + .3 * i, 4.4, .85)) for i in range(2)]
    # tables : la nôtre (y .35 → .95), panneau plein devant (les jambes assises ne se voient pas), bancs ; une rangée derrière
    def table(x0, x1, y, k):
        boite(f'ta{k}', (x0, y, .72), (x1, y + .62, .765), bl, .018); boite(f'ta_c{k}', (x0 - .006, y - .006, .705), (x1 + .006, y + .626, .735), ro, .012); boite(f'ta_p{k}', (x0 + .08, y + .08, .06), (x1 - .08, y + .12, .71), uni('#3fb8ae', .5), .015); [boite(f'ta_b{k}', (x, y + .06, 0), (x + .07, y + .56, .71), fo, .012) for x in (x0 + .1, x1 - .17)]
    table(-1.95, .12, .35, 0); table(.38, 2.3, .35, 1); table(-2.6, -.3, 2.75, 2); table(.3, 2.6, 2.75, 3)
    def plateau(x, y, c, k, vide=False):
        z = .766; boite(f'pl{k}', (x - .2, y - .14, z), (x + .2, y + .14, z + .014), uni(c, .5), .008); cylindre(f'pl_a{k}', (x - .05, y, z + .014), .075, .105, .022, uni('#ffffff', .3), 28, .004)
        if not vide: [boule(f'pl_n{k}', (x - .05 + .045 * math.cos(a), y + .045 * math.sin(a), z + .045), .034, uni(('#d8401e', '#a82a1a', '#6abf4a')[j % 3], .5), (1, 1, .7), 12) for j, a in enumerate(np.arange(0, 6.2, .9))]
        cylindre(f'pl_v{k}', (x + .13, y + .06, z + .014), .026, .033, .09, uni('#bfe6ff', .08, 0, .2), 18, .003); boite(f'pl_p{k}', (x + .07, y - .11, z + .014), (x + .15, y - .05, z + .05), uni('#e0a050', .8), .015); tuyau(f'pl_f{k}', [(x - .185, y - .08, z + .02), (x - .185, y + .07, z + .02)], .006, inox)
    for k, (x, y, c) in enumerate(((-1.25, .62, '#ffc21e'), (-.42, .60, '#e8503a'), (.92, .62, '#3f8cff'), (1.75, .62, '#8a5ad0'), (-1.5, 3.05, '#3f8cff'), (1.1, 3.05, '#ffc21e'), (2.0, 3.05, '#e8503a'))): plateau(x, y, c, k, k == 3)
    cylindre('carafe', (.62, .72, .766), .05, .06, .16, uni('#9fdcff', .08, 0, .25), 24, .004); cylindre('carafe_h', (.62, .72, .926), .06, .035, .05, uni('#d8f2ff', .08, 0, .2), 24, .003)
    _lampe('cn_haut', 150, 3.4, (1, .92, .78), (0, 1.2, 3.4)); _lampe('cn_dev', 84, 2.8, (1, .94, .86), (-.8, -2.4, 2.5), (56, 0, -12)); _lampe('cn_self', 66, 2.2, (1, .84, .6), (1.8, 3.6, 3.1), (28, 0, 0)); _lampe('cn_baie', 40, 2.0, (.8, .9, 1), (-2.8, 5.0, 2.4), (-80, 0, 0))
    return {'g': (-.42, 1.18, -.26), 'd': (.92, 1.18, -.26), 'gg': (-1.27, 1.24, -.26), 'dd': (1.75, 1.28, -.26), 'fond': [(-1.5, 3.62, -.26), (1.1, 3.62, -.26), (2.0, 3.7, -.26)]}



def neige(sc, fps, duree, boite_, n=160, graine=2, r=(.010, .024), v=(.45, .8)):
    """Flocons qui tombent dans la boîte ((x0, y0, z0), (x1, y1, z1)) : chacun redescend en boucle."""
    g = np.random.default_rng(graine); m = uni('#ffffff', .9, 0, .9); (x0, y0, z0), (x1, y1, z1) = boite_
    for i in range(n):
        o = boule(f'flocon{i}', (0, 0, 0), g.uniform(*r), m, seg=8); x, y, h, vi, f0 = g.uniform(x0, x1), g.uniform(y0, y1), g.uniform(0, z1 - z0), g.uniform(*v), 1
        while f0 < duree * fps + 1:
            k = max(2, int(h / vi * fps)); o.location = (x, y, z0 + h); o.keyframe_insert('location', frame=f0); o.location = (x + .25 * math.sin(i), y, z0); o.keyframe_insert('location', frame=f0 + k - 1); f0 += k; h = z1 - z0
        for layer in o.animation_data.action.layers:
            for fc in layer.strips[0].channelbags[0].fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'


def _facade_fac(y):
    """Bâtiment de fac en pierre : porche à colonnes, rangées de fenêtres allumées, neige sur les corniches."""
    pi, cl, ng = MP.matiere('pierre', '#c89a78', .9), MP.matiere('pierre', '#f0dcc0', .8), uni('#ffffff', .9); al, et = uni('#ffc45a', .4, 0, 1.0), uni('#4a5aa8', .3)
    boite('fac_mur', (-9, y, 0), (9, y + 1, 7.2), pi, 0); boite('fac_corn', (-9.2, y - .3, 7.0), (9.2, y + 1, 7.35), cl, .04); boite('fac_neige', (-9.2, y - .34, 7.33), (9.2, y + 1, 7.55), ng, .09); boite('fac_band', (-9, y - .14, 3.55), (9, y, 3.8), cl, .03); boite('fac_bn', (-9, y - .16, 3.79), (9, y, 3.88), ng, .04)
    r = np.random.default_rng(6)
    for e, z in ((0, 1.1), (1, 4.4)):
        for x in np.arange(-8, 8.5, 1.6):
            if e == 0 and abs(x) < 1.7: continue
            boite('fa_c', (x - .55, y - .1, z - .12), (x + .55, y + .02, z + 1.95), cl, .02); boite('fa_v', (x - .42, y - .13, z), (x + .42, y - .09, z + 1.82), al if r.random() < .68 else et, 0); [boite('fa_m', (x + a, y - .17, z + b), (x + c, y - .12, z + d), uni('#fff6e4', .5), .008) for a, b, c, d in ((-.03, 0, .03, 1.82), (-.42, 1.05, .42, 1.11))]; boite('fa_a', (x - .62, y - .26, z - .2), (x + .62, y, z - .1), cl, .02); boite('fa_n', (x - .6, y - .25, z - .11), (x + .6, y - .02, z - .03), ng, .035)
    for x in (-1.7, -.75, .75, 1.7): cylindre('col', (x, y - .9, .3), .17, .15, 2.9, cl, 28, .02); boite('col_b', (x - .24, y - 1.14, .12), (x + .24, y - .66, .34), cl, .02); boite('col_h', (x - .24, y - 1.14, 3.15), (x + .24, y - .66, 3.32), cl, .02)
    boite('por_h', (-2.1, y - 1.25, 3.3), (2.1, y, 3.75), cl, .03); boite('por_n', (-2.12, y - 1.28, 3.74), (2.12, y, 3.9), ng, .07); [boite(f'marche{i}', (-2.3 - .2 * i, y - 1.4 - .3 * i, 0), (2.3 + .2 * i, y, .3 - .1 * i), cl, .02) for i in range(3)]
    boite('por_p', (-.6, y - .08, .3), (.6, y - .02, 2.75), MP.matiere('planches', '#8a4e28', .5), .02); boite('por_v', (-.45, y - .1, 1.5), (.45, y - .07, 2.6), al, .01)
    p = f'{TMP}/fac.png'; os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (1400, 160), '#f0dcc0'); d = ImageDraw.Draw(im); d.text((700, 80), 'UNIVERSITÉ', font=_font(130), fill='#8a4e28', anchor='mm'); im.save(p); image('fac_nom', p, 2.9, .33, (0, y - 1.265, 3.52), (R90, 0, 0), emit=.15)


def campus(sc, fps=24, duree=10, devant=-1.6):
    """Campus sous la neige au crépuscule : bâtiment de pierre allumé, sapins blancs, lampadaire, banc, guirlandes."""
    ng = uni('#eef3ff', .9); NT.relief('sol_neige', (-12, -5, 12, 9), 120, 90, lambda x, y: .05 * np.sin(x * 1.3) * np.cos(y * 1.1) + .16 * np.clip((np.abs(x) - 1.7) / 2, 0, 1) - .02, lambda x, y, *a: np.broadcast_to(NT.lin('#e4ecff'), (*np.shape(x), 3)))
    boite('allee', (-1.25, -5, -.1), (1.25, 7, .015), MP.matiere('dalles', '#c4c8e6', .8), 0); _facade_fac(7.0)
    for i, (x, y, h) in enumerate(((-3.0, 3.4, 3.6), (3.5, 4.0, 4.2), (-4.9, 4.9, 4.8), (5.6, 5.2, 4.6), (-2.4, 5.4, 2.6), (2.6, 5.6, 2.8))): NT.sapin(f'sap{i}', (x, y, 0), h, i, neige=True)
    fo = uni('#2b3a6a', .4, .3)
    for x, y in ((1.55, 2.1), (-1.75, 4.6)):
        cylindre('lp', (x, y, 0), .05, .04, 2.75, fo, 18, .005); cylindre('lp_b', (x, y, 0), .13, .07, .3, fo, 20, .01); cylindre('lp_l', (x, y, 2.75), .10, .17, .34, uni('#ffcf70', .4, 0, 2.2), 6, 0); cylindre('lp_t', (x, y, 3.09), .22, .03, .16, fo, 6, .005); boule('lp_n', (x, y, 3.2), .15, uni('#ffffff', .9), (1.2, 1.2, .5), 16)
        _lampe('lp_lum', 42 if x > 0 else 26, .12, (1, .74, .4), (x - .02, y - .3, 2.72), genre='POINT')
    P = [(-1.75 + 3.3 * u, 4.6 - 2.5 * u, 2.85 - .5 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 34)]; tuyau('gl', P, .008, fo); [boule('gl_a', (p[0], p[1], p[2] - .05), .036, uni(('#ffd070', '#ff8a5a', '#8fd0ff', '#ff9ac0')[i % 4], .3, 0, 5), seg=12) for i, p in enumerate(P[1:-1:2])]
    bo = MP.matiere('planches', '#b06a38', .4, (0, 90, 0)); [boite(f'bancn{i}', (-2.9, 1.9 + .14 * i, .44), (-1.5, 2.01 + .14 * i, .48), bo, .01) for i in range(3)]; [boite(f'bancd{i}', (-2.9, 2.36 + .03 * i, .62 + .15 * i), (-1.5, 2.39 + .03 * i, .73 + .15 * i), bo, .01) for i in range(2)]; [boite('banc_p', (x, 1.9, 0), (x + .06, 2.4, .9), fo, .01) for x in (-2.8, -1.66)]; [boule('banc_n', (x, 2.05, .5), .13, uni('#ffffff', .9), (1.4, 1.2, .42), 16) for x in (-2.75, -2.5, -2.22, -1.95, -1.7)]
    x, y = 2.5, 2.7; [boule('bonh', (x, y, z), r, uni('#ffffff', .9), seg=28) for z, r in ((.36, .38), (.92, .28), (1.34, .2))]; [boule('bonh_y', (x + dx, y - .19, 1.4), .025, uni(ENCRE, .4), seg=10) for dx in (-.07, .07)]; cylindre('bonh_n', (x, y - .18, 1.34), .03, .003, .18, uni('#ff8a2a', .6), 12, 0, axe=(.2, -1, 0)); cylindre('bonh_c', (x, y, 1.5), .22, .22, .03, uni('#2b3a6a', .6), 24, .005); cylindre('bonh_h', (x, y, 1.52), .14, .13, .2, uni('#2b3a6a', .6), 24, .01); tuyau('bonh_e', [(x + .2 * math.cos(a), y + .2 * math.sin(a), 1.15) for a in np.linspace(0, 6.4, 24)], .045, uni('#e8203a', .8))
    neige(sc, fps, duree, ((-4, devant, -.1), (4, 6.0, 5.2)), 230)
    _lampe('ca_dev', 85, 3.0, (1, .88, .74), (-1.0, -2.4, 3.0), (50, 0, -16)); _lampe('ca_fac', 110, 6, (1, .72, .45), (0, 3.6, 3.4), (-78, 0, 180))
    return {'g': (-.46, 1.35, 0), 'd': (.46, 1.35, 0)}


def lumiere(sc, heure='jour'):
    if heure == 'soir':
        NT.ciel(sc, 'nuit', force=2.6); vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = 0; return
    if heure == 'soir': NT.ciel(sc, 'nuit', force=1.0); w = sc.world
    w = bpy.data.worlds.new('fac_' + heure); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (1, .93, .84, 1); b.inputs[1].default_value = .42
    vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = 0


if __name__ == '__main__':   # contrôle : python decor_fac.py amphi|coloc|cantine|campus sortie_dir [pct]
    import sys
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; q, out = sys.argv[1:3]; {'amphi': amphi, 'coloc': coloc, 'campus': campus, 'cantine': cantine}[q](sc); lumiere(sc, 'soir' if q == 'campus' else 'jour')
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[3]) if len(sys.argv) > 3 else 50; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    V = {'amphi': (('prof', (.3, 1.0, 1.75), (.1, 5, 1.75), 24), ('salle', (.2, 4.3, 1.9), (0, -3, 1.35), 20)), 'cantine': (('large', (.2, -2.3, 1.6), (.2, 2, 1.25), 22), ('pres', (-.2, -.6, 1.4), (.2, 2.4, 1.25), 24)), 'coloc': (('large', (-.2, -2.0, 1.6), (-.1, 1.8, 1.15), 24), ('frigo', (.3, -.2, 1.5), (.75, 1.8, 1.2), 24)), 'campus': (('large', (0, -2.8, 1.5), (0, 3, 1.9), 24), ('pres', (-.3, -.6, 1.5), (.4, 2.4, 1.6), 24))}[q]
    for n, p, v, l in V:
        k = bpy.data.cameras.new(n); k.lens = l; k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 24; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/{q}_{n}.jpg'; bpy.ops.render.render(write_still=True)
