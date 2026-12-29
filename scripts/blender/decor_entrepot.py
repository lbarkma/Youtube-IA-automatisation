"""Un entrepôt de cartons à l'aube, et sa salle de pause, façon TOI (29/12), Shorts ET longues :

    import decor_entrepot as EN
    P = EN.entrepot(sc, '6:02')   # P['g'], P['c'], P['d'] : debout au premier plan ; P['loin'] : au bout de l'allée ; P['quai'] : devant la porte du quai ouverte ; P['pile'] : dessus de la palette de devant
    Q = EN.pause(sc)              # à x = 20 : Q['table'] : derrière la table ; Q['plateau'] (x, y, z) ; Q['sortie_g'], Q['sortie_d'] : près de la porte de dehors
    EN.lumiere(sc)
On filme vers +Y.
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import matieres_peintes as MP
import nature_toi as NT
from decor_banc import carton
from decor_boulangerie import _panneau
from decor_fac import _lampe, lumiere as _lum
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import boule

R90 = math.pi / 2; TMP = '/tmp/decor_entrepot'; X0 = 20.0; ENCRE = '#2b2470'


def _aube(p):
    """Ciel d'aube, ville au loin."""
    os.makedirs(TMP, exist_ok=True); W, H = 1000, 900; t = np.linspace(0, 1, H)[:, None, None]; a, b, c = (MP.rgb(x) for x in ('#6a7ae0', '#ff9ab0', '#ffd27a')); im = np.broadcast_to(np.where(t < .5, a + (b - a) * t * 2, b + (c - b) * (t * 2 - 1).clip(0, 1)), (H, W, 3)); im = Image.fromarray((im * 255).astype(np.uint8)); d = ImageDraw.Draw(im); r = np.random.default_rng(8)
    d.ellipse([560, 470, 800, 710], fill='#fff2b8'); [d.ellipse([x, y, x + l, y + l * .28], fill='#ffc8c8') for x, y, l in ((80, 190, 300), (190, 160, 200), (640, 260, 260))]
    x = -20
    while x < W: l, h = int(r.integers(60, 130)), int(r.integers(120, 300)); d.rectangle([x, H - h, x + l, H], fill='#7a5aa8'); [d.rectangle([x + 14 + 26 * i, H - h + 22 + 40 * k, x + 26 + 26 * i, H - h + 42 + 40 * k], fill='#ffe08a') for i in range(max(1, l // 28 - 1)) for k in range(h // 48) if r.random() < .5]; x += l + 6
    im.save(p); return p


def _rack(x, y0, y1, s, graine):
    """Rayonnage face à l'allée (s = -1 à gauche, +1 à droite), cartons sur quatre niveaux."""
    r = np.random.default_rng(graine); bl, orr = uni('#2f5fc0', .5), uni('#ff7a2a', .5); D = .95
    for y in np.arange(y0, y1 + .01, (y1 - y0) / 2): [boite('ra_m', (x + q - .035, y - .035, 0), (x + q + .035, y + .035, 4.3), bl, .008) for q in (0, s * D)]
    for k, z in enumerate((.12, 1.25, 2.35, 3.40)):
        [boite('ra_l', (x + q - .03, y0, z - .10), (x + q + .03, y1, z), orr, .008) for q in (0, s * D)]; boite('ra_p', (min(x, x + s * D), y0, z - .02), (max(x, x + s * D), y1, z), uni('#d8c0a0', .8), 0); y = y0 + .08
        while y < y1 - .35:
            l = r.uniform(.42, .68); h = r.uniform(.42, .82)
            if y + l > y1 - .04: break
            if r.random() < .93: carton(x + s * .42, y + l / 2, z, .70, l - .05, h, r.uniform(-.05, .05)); r.random() < .4 and h < .55 and carton(x + s * .40, y + l / 2, z + h, .5, l - .14, .28, r.uniform(-.12, .12))
            y += l


def _affiche(nom, L, fond, encre, w, h, pos, rot, taille=150): return image(nom, _panneau(L, nom, fond, encre, int(700 * w / h), 700, taille), w, h, pos, rot, emit=.15)


def entrepot(sc, heure='6:02'):
    os.makedirs(TMP, exist_ok=True); H = 5.2; Y = 9.5; mu = uni('#f2d8b8', .8); ja = uni('#ffc81e', .6); ac = uni('#c8d0e0', .35, .5)
    boite('sol', (-5, -4, -.1), (5, Y + .3, 0), MP.matiere('crepi', '#cbb8b0', .45, varie=.06), 0); [boite('li', (x - .05, -4, .0005), (x + .05, Y, .003), ja, 0) for x in (-1.22, 1.22)]; [boite('li2', (-.28, y, .0005), (.28, y + .10, .003), uni('#fff6e4', .6), 0) for y in np.arange(4.2, Y, .55)]
    [boite('mur', p, q, mu, 0) for p, q in (((-5, Y, 0), (-1.5, Y + .2, H)), ((1.5, Y, 0), (5, Y + .2, H)), ((-1.5, Y, 3.3), (1.5, Y + .2, H)))]; boite('plaf', (-5, -4, H), (5, Y, H + .1), uni('#e8cdb0', .9, 0, .05), 0); [boite('pou', (-5, y - .08, H - .32), (5, y + .08, H - .02), uni('#e8703a', .6), .01) for y in (0, 2.4, 4.8, 7.2)]
    # quai ouvert sur l'aube, camion rouge qui attend, chevrons
    image('aube', _aube(f'{TMP}/aube.png'), 7, 6.3, (0, Y + 5, 2.2), (R90, 0, 0), emit=1.0); boite('cour', (-6, Y + .2, -.4), (6, Y + 5, -.3), uni('#a89ac0', .9), 0); boite('rid', (-1.5, Y - .02, 2.75), (1.5, Y + .12, 3.35), ac, .04); [boite('rid_l', (-1.5, Y - .04, 2.80 + .11 * k), (1.5, Y - .02, 2.86 + .11 * k), uni('#e8eef8', .4), .006) for k in range(5)]
    [boite('qu', (s * 1.5 - .10, Y - .06, 0), (s * 1.5 + .10, Y + .2, 3.4), ja, .01) for s in (-1, 1)]; [boite('qu_n', (s * 1.5 - .105, Y - .07, z), (s * 1.5 + .105, Y - .05, z + .18), uni(ENCRE, .6), 0) for s in (-1, 1) for z in np.arange(.1, 3.2, .36)]
    boite('cam', (-1.05, Y + 1.0, .30), (.75, Y + 3.6, 2.55), uni('#f6f2ff', .5), .06); boite('cam_o', (-.95, Y + .985, .45), (.65, Y + 1.01, 2.45), uni('#6a5a9a', .8), .01); [carton(-.75 + .52 * i, Y + 1.25, .45 + .42 * k, .48, .45, .40) for i in range(3) for k in range(2)]; [cylindre('cam_r', (x, Y + 1.5, .02), .30, .30, .22, uni('#2b2f5a', .7), 28, .03, (1, 0, 0)) for x in (-1.0, .52)]
    for s in (-1, 1): [_rack(s * 1.55, y, y + 2.35, s, 3 + 7 * k + s) for k, y in enumerate((1.9, 4.45, 7.0))]
    for y in (1.0, 3.6, 6.2): tuyau('su', [(0, y, H), (0, y, 3.75)], .012, uni('#3a3478', .5), 8); cylindre('su_a', (0, y, 3.45), .36, .10, .30, uni('#2f9a8a', .4), 36, .01); boule('su_l', (0, y, 3.46), .15, uni('#fff0c0', .3, 0, 6), (1, 1, .6), 18); _lampe('su_e', 75, .5, (1, .87, .64), (0, y, 3.40))
    # horloge rouge suspendue, panneaux
    im = Image.new('RGB', (900, 380), '#1c1030'); d = ImageDraw.Draw(im); d.text((450, 186), heure, font=_font(300), fill='#ff2a3a', anchor='mm'); p = f'{TMP}/h_{heure.replace(":", "h")}.png'; im.save(p); [tuyau('ho_f', [(s * .4, 4.6, H), (s * .4, 4.6, 3.1)], .010, uni('#3a3478', .5), 6) for s in (-1, 1)]; boite('ho_b', (-.62, 4.56, 2.56), (.62, 4.70, 3.12), uni('#2b2f5a', .4), .03); image('ho_i', p, 1.12, .473, (0, 4.55, 2.84), (R90, 0, 0), emit=1.5)
    _affiche('expe', ['EXPÉDITION'], '#2f8fe0', '#ffffff', 2.2, .42, (0, Y - .06, 3.75), (R90, 0, 0), 420)
    # palettes de devant
    def palette(x, y, n, g):
        [boite('pa', (x - .55, y - .45 + .19 * i, .10), (x + .55, y - .31 + .19 * i, .13), uni('#d8a468', .8), .004) for i in range(5)]; [boite('pa_p', (x + a - .05, y - .45, 0), (x + a + .05, y + .45, .10), uni('#b8844a', .8), .004) for a in (-.5, 0, .5)]; r = np.random.default_rng(g); [carton(x - .27 + .54 * i, y + .02 * k, .13 + .37 * k, .50, .70, .36, r.uniform(-.04, .04)) for k in range(n) for i in range(2)]
    palette(-1.40, 1.25, 3, 1); palette(1.42, 1.10, 2, 2)
    _lampe('en_v', 110, 3.0, (1, .93, .84), (-.5, -2.4, 2.6), (66, 0, -8)); _lampe('en_q', 160, 2.6, (1, .70, .52), (0, Y - .3, 2.4), (-100, 0, 0))
    return {'g': (-.46, 1.60, 0), 'c': (0, 1.60, 0), 'd': (.46, 1.60, 0), 'loin': (.10, 6.2, 0), 'quai': (0, 8.6, 0), 'pile': (1.42, 1.10, .87)}


def pause(sc, x=X0):
    """La salle de pause : table, chaises, distributeur, micro-ondes, casiers, porte vitrée sur la cour au soleil de midi."""
    H, Y = 2.7, 3.4; mu, bo, cr = MP.matiere('crepi', '#8fc8a8', .8, varie=.08), MP.matiere('planches', '#d09050', .5, (0, 90, 0)), uni('#fff8ec', .5)
    boite('sol', (x - 2.4, -3, -.1), (x + 2.4, Y, 0), uni('#e8d8c0', .5), 0); [boite('sol_c', (x - 2.4 + .6 * i, -1.2 + .6 * j, 0), (x - 1.8 + .6 * i, -.6 + .6 * j, .003), uni('#d8bfa0', .5), 0) for i in range(8) for j in range(8) if (i + j) % 2]; [boite('mur', p, q, mu, 0) for p, q in (((x - 2.4, Y, 0), (x - .62, Y + .1, H)), ((x + .32, Y, 0), (x + 2.4, Y + .1, H)), ((x - .62, Y, 2.15), (x + .32, Y + .1, H)))]
    [boite('mur', (x + min(s * 2.4, s * 2.5), -3, 0), (x + max(s * 2.4, s * 2.5), Y, H), mu, 0) for s in (-1, 1)]; boite('plaf', (x - 2.4, -3, H), (x + 2.4, Y, H + .1), uni('#f4ecd8', .9, 0, .05), 0); boite('pli', (x - 2.4, Y - .02, 0), (x - .7, Y, .12), cr, .01); boite('pli', (x + .4, Y - .02, 0), (x + 2.4, Y, .12), cr, .01)
    # porte ouverte sur la cour ensoleillée
    im = Image.new('RGB', (600, 1200), '#6ac0ff'); d = ImageDraw.Draw(im); d.ellipse([60, 160, 340, 270], fill='#ffffff'); d.ellipse([180, 110, 420, 250], fill='#ffffff'); d.rectangle([0, 620, 600, 1200], fill='#8fd06a'); d.polygon([(200, 1200), (400, 1200), (330, 620), (270, 620)], fill='#ffe4b0'); [d.ellipse([a, 430, a + 230, 690], fill='#4fae4a') for a in (-90, 440)]; os.makedirs(TMP, exist_ok=True); im.save(f'{TMP}/cour.png'); image('co', f'{TMP}/cour.png', 2.6, 5.2, (x - .15, Y + 1.7, 1.0), (R90, 0, 0), emit=1.05); boite('co_s', (x - 2, Y, -.1), (x + 2, Y + 1.7, -.002), uni('#ffe4b0', .9), 0)
    [boite('pc', p, q, cr, .012) for p, q in (((x - .70, Y - .05, 0), (x - .62, Y + .12, 2.23)), ((x + .32, Y - .05, 0), (x + .40, Y + .12, 2.23)), ((x - .70, Y - .05, 2.15), (x + .40, Y + .12, 2.25)))]
    # distributeur rouge à droite, casiers à gauche
    boite('di', (x + .95, 2.72, 0), (x + 1.75, Y, 1.95), uni('#e8303a', .4), .03); boite('di_v', (x + 1.02, 2.70, .75), (x + 1.50, 2.73, 1.82), uni('#fff0d0', .3, 0, .7), .01); r = np.random.default_rng(5); C = ('#ff8a2a', '#2f8fe0', '#4ab05a', '#ffd23a', '#ff6f9a', '#8a5ad0'); [boite('di_p', (x + 1.05 + .11 * i, 2.68, .80 + .20 * k), (x + 1.13 + .11 * i, 2.70, .94 + .20 * k), uni(C[r.integers(0, 6)], .4), .006) for i in range(4) for k in range(5)]; boite('di_t', (x + 1.08, 2.69, .28), (x + 1.62, 2.73, .50), uni('#7a1424', .5), .01); [cylindre('di_b', (x + 1.62, 2.72, 1.2 + .1 * k), .025, .025, .015, cr, 14, 0, (0, -1, 0)) for k in range(4)]
    [boite('cas', (x - 2.35 + .42 * i, 3.0, 0), (x - 1.95 + .42 * i, Y, 1.9), uni(c, .5), .012) for i, c in enumerate(('#4a7ac8', '#5a8ad8', '#4a7ac8', '#5a8ad8'))]; [boite('cas_f', (x - 2.27 + .42 * i, 2.99, 1.60 + .06 * k), (x - 2.03 + .42 * i, 3.005, 1.625 + .06 * k), uni('#2f4f90', .5), 0) for i in range(4) for k in range(3)]
    cylindre('ho', (x + .9, Y - .03, 2.36), .20, .20, .03, cr, 40, .006, (0, -1, 0)); [tuyau('ho_a', [(x + .9, Y - .07, 2.36), (x + .9 + a, Y - .07, 2.36 + b)], .010, uni(ENCRE), 6) for a, b in ((0, .15), (.012, .10))]
    _affiche('rec', ['LAVEZ', 'VOTRE', 'TASSE'], '#ffd23a', ENCRE, .42, .56, (x + 2.05, Y - .01, 1.55), (R90, 0, 0), 190)
    # table et chaises vides
    z = .74; boite('ta', (x - .85, .80, z - .04), (x + .85, 1.55, z), uni('#fff4dc', .4), .02); [boite('ta_p', (x + a - .025, b - .025, 0), (x + a + .025, b + .025, z - .04), uni('#5a6a90', .4, .4), .004) for a in (-.75, .75) for b in (.88, 1.47)]
    for a, b, q in ((-.55, 2.10, 0), (.60, 2.15, 0), (-1.25, 1.2, 1)): [boite('ch', p, r_, uni('#ff8a3a', .5), .02) for p, r_ in (((x + a - .20, b - .20, .42), (x + a + .20, b + .20, .46)), ((x + a - .20, b + .17, .60), (x + a + .20, b + .20, .92)) if not q else ((x + a - .20, b - .20, .60), (x + a - .17, b + .20, .92)))]; [boite('ch_p', (x + a + u - .012, b + v - .012, 0), (x + a + u + .012, b + v + .012, .44), uni('#5a6a90', .4, .4), 0) for u in (-.17, .17) for v in (-.17, .17)]
    _lampe('pa_h', 40, 1.6, (1, .95, .86), (x, .9, H - .05)); _lampe('pa_v', 60, 2.4, (1, .95, .88), (x - .4, -2.2, 2.2), (66, 0, -8)); _lampe('pa_s', 70, 1.2, (1, .90, .70), (x - .15, Y + .5, 2.0), (-70, 0, 0))
    return {'table': (x, 1.95, 0), 'plateau': (x, 1.05, z), 'sortie_g': (x - .42, 2.75, 0), 'sortie_d': (x + .10, 2.95, 0)}


def pomme(pos, r=.045, coul='#e8182e'):
    """Une pomme rouge, sa queue et sa feuille."""
    x, y, z = pos; return [boule('pom', (x, y, z + r * .9), r, uni(coul, .22), (1.05, 1.05, .95), 32), tuyau('pom_q', [(x, y, z + r * 1.7), (x + .006, y, z + r * 2.3)], .004, uni('#6a3a1a', .7), 8), boule('pom_f', (x + .022, y, z + r * 2.15), .016, uni('#4ab05a', .5), (1.3, .7, .35), 14)]


def lumiere(sc): _lum(sc, 'jour'); sc.world.node_tree.nodes['Background'].inputs[1].default_value = .36


if __name__ == '__main__':   # contrôle : python decor_entrepot.py sortie_dir pct
    import sys
    from plans_toi import controle
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = entrepot(sc); Q = pause(sc); lumiere(sc); pomme(Q['plateau']); [cylindre('perso', q, .24, .17, 1.72, uni(c, .7), 24, .05) for q, c in ((P['g'], '#c0392b'), (P['d'], '#3f6fb8'), (Q['table'], '#3f6fb8'), (Q['sortie_d'], '#8fd040'))]
    controle(sc, sys.argv[1], int(sys.argv[2]), [('en1', (0, -1.4, 1.55), (0, 4, 1.9), 23), ('en2', (.1, -.3, 1.5), (0, 2.4, 1.5), 26), ('pa1', (X0, -1.2, 1.55), (X0, 2.4, 1.2), 24), ('pa2', (X0 + .1, .35, 1.15), (X0, 1.1, .78), 26)])
