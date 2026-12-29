"""Marché de village en plein soleil, façon TOI (29/12), pour les Shorts ET les longues.

    import decor_marche as MA
    P = MA.marche(sc)        # P['g'], P['c'], P['d'] : debout au premier plan ; P['foule'] : 8 places dans l'allée, de près à loin ; P['stand_g'], P['stand_d'] : devant un étal
    MA.lumiere(sc)

Allée de dalles vers +Y, trois étals de chaque côté (auvents rayés, cageots de fruits et légumes, ardoises de prix), façades de couleur, fanions, platanes. On filme vers +Y.
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import matieres_peintes as MP
import nature_toi as NT
from decor_fac import _lampe
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, chou, cylindre, fenetre, pot, toit, tuyau, uni
from decor_salon_noel import boule

TMP = '/tmp/decor_marche_ete'; ENCRE = '#2b2470'; R90 = math.pi / 2


def _ardoise(txt, nom):
    os.makedirs(TMP, exist_ok=True); p = f'{TMP}/{nom}.png'; im = Image.new('RGB', (360, 240), '#b8743a'); d = ImageDraw.Draw(im); d.rounded_rectangle([16, 16, 344, 224], 14, fill='#2c3a4a'); d.text((180, 122), txt, font=_font(112), fill='#fff6e0', anchor='mm'); im.save(p); return p


FRUITS = {'orange': ('#ff9a1e', .052, (1, 1, .96)), 'pomme': ('#e8283a', .048, (1, 1, .92)), 'verte': ('#8fd040', .048, (1, 1, .92)), 'citron': ('#ffe03a', .042, (1.3, 1, 1)), 'tomate': ('#ff4a2e', .05, (1.05, 1.05, .8)), 'aubergine': ('#6a2f9a', .042, (1.0, 1.9, 1.0)), 'peche': ('#ffa878', .05, (1, 1, .95)), 'prune': ('#8a4ad0', .04, (1, 1.2, 1))}


def cageot(x, y, z, sorte, prix=None, l=.50, p=.38, penche=16):
    """Cageot de bois penché vers l'allée, rempli de fruits rangés sur deux couches."""
    r = bpy.data.objects.new('cag', None); NT.lier(r); bo = uni('#e8bc7a', .8); O = []
    O += [boite('cag_f', (-l / 2, -p / 2, 0), (l / 2, p / 2, .015), bo, .004)] + [boite('cag_l', (-l / 2, s * p / 2 - .008, .02 + .055 * k), (l / 2, s * p / 2 + .008, .062 + .055 * k), bo, .005) for s in (-1, 1) for k in (0, 1)] + [boite('cag_c', (s * l / 2 - .008, -p / 2, .02 + .055 * k), (s * l / 2 + .008, p / 2, .062 + .055 * k), bo, .005) for s in (-1, 1) for k in (0, 1)]
    if sorte == 'chou': O += [chou('cag_v', (-l / 2 + .13 + .24 * i, -p / 2 + .11 + .18 * j, .10), .12, graine=i + 3 * j + 1) for i in range(2) for j in range(2)]
    elif sorte == 'carotte': O += [cylindre('cag_v', (-l / 2 + .05 + .055 * i, -p / 2 + .05, .10 + .02 * (i % 2)), .012, .028, .24, uni('#ff8a2a', .5), 12, .006, (0, 1, 0)) for i in range(8)] + [NT.buisson('cag_h', (-l / 2 + .10 + .15 * i, p / 2 - .04, .06), .10, graine=i + 2) for i in range(3)]
    else:
        c, q, e = FRUITS[sorte]; m = uni(c, .32); g = np.random.default_rng(len(sorte)); pas = 2.02 * q
        for k, n0 in ((0, 0), (1, 1)):
            for u in np.arange(-l / 2 + q + .02 + n0 * q, l / 2 - q, pas * e[0]):
                for v in np.arange(-p / 2 + q + .02 + n0 * q, p / 2 - q, pas * e[1]): O.append(boule('cag_v', (u + g.uniform(-.006, .006), v, .065 + .070 * k + g.uniform(-.006, .008)), q, m, e, 14))
    if prix: O += [image(f'prix_{prix}', _ardoise(prix, 'p' + ''.join(c for c in prix if c.isalnum())), .17, .113, (.10, -p / 2 - .022, .10), (R90 - .1, 0, .05), emit=.12)]
    for o in O:
        if o is not None and o.parent is None: o.parent = r
    r.location = (x, y, z); r.rotation_euler.x = math.radians(penche); return r


def etal(nom, pos, rot, coul, sortes, prix=('2 €', '3 €', '1 €', '4 €')):
    """Étal (comptoir vers -Y local) : quatre poteaux, auvent rayé bombé, deux rangs de cageots, caisses au pied."""
    a = set(bpy.data.objects); bo, bl = MP.matiere('planches', '#c8864a', .5, (0, 90, 0)), uni('#fff6e4', .7); co = uni(coul, .65); W, H = 1.12, 2.30
    boite('et_pl', (-W, -.02, .70), (W, .92, .76), bo, .012); boite('et_nap', (-W - .01, -.045, .16), (W + .01, -.02, .74), co, .01); [boite('et_nb', (-W + .28 * i, -.052, .16), (-W + .28 * i + .14, -.044, .74), bl, .002) for i in range(8)]
    [tuyau('et_po', [(s * W, y, 0), (s * W, y, h)], .028, uni('#fff6e4', .5), 10) for s in (-1, 1) for y, h in ((-.10, H - .10), (.95, H + .18))]
    n = 12; q = 2 * (W + .16) / n   # auvent : bandes bombées, festons devant
    for i in range(n):
        x0 = -W - .16 + q * i; m = co if i % 2 else bl; P = [(-.52 + 1.62 * u, H - .16 + .42 * math.sin(u * math.pi * .55)) for u in np.linspace(0, 1, 7)]; V = [(x, y, z) for y, z in P for x in (x0, x0 + q)]; F = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(6)]
        me = bpy.data.meshes.new('et_au'); me.from_pydata(V, [], F); me.materials.append(m); o = NT.lier(bpy.data.objects.new('et_au', me)); z = o.modifiers.new('e', 'SOLIDIFY'); z.thickness = .014; cylindre('et_fe', (x0 + q / 2, -.52, H - .17), q / 2, q / 2, .012, m, 20, 0, (0, -1, 0)); boite('et_fb', (x0, -.532, H - .18), (x0 + q, -.518, H - .14), m, 0)
    for i, s in enumerate(sortes[:4]): cageot(-W + .28 + .56 * i, .16, .80, s, prix[i % 4])
    for i, s in enumerate(sortes[4:8]): cageot(-W + .28 + .56 * i, .58, .96, s)
    [boite('et_ca', (x, -.36, 0), (x + .42, -.08, .20), uni('#e8bc7a', .8), .01) for x in (-1.0, .52)]; [boule('et_cv', (x + .07 + .09 * k, -.22 + .05 * (k % 2), .22), .055, uni(c, .4), seg=14) for x, c in ((-1.0, '#8fd040'), (.52, '#ff9a1e')) for k in range(4)]
    v = NT.lier(bpy.data.objects.new(nom, None)); v.location = pos; v.rotation_euler.z = rot
    for o in set(bpy.data.objects) - a:
        if o is not v and o.parent is None: o.parent = v
    return v


def _facade(x, y, l, h, coul, vol, tr, g):
    """Maison de village : crépi de couleur, vraies fenêtres à volets, toit de tuiles."""
    boite('fa', (x - l / 2, y, 0), (x + l / 2, y + 3, h), MP.matiere('crepi', coul, .8, varie=.10), .02); n = max(1, int(l / 1.5))
    for i in range(n):
        for z in np.arange(1.0 if g % 2 else 2.6, h - 1.2, 1.7): a = x - l / 2 + l * (i + .5) / n; fenetre(a - .36, a + .36, z, z + 1.05, y, volets=vol, jardiniere=z > 2, allumee=False, graine=g + i)
    boite('fa_c', (x - l / 2 - .06, y - .08, h - .10), (x + l / 2 + .06, y + .02, h + .02), uni('#fff3dc', .7), .02); toit('fa_t', x - l / 2 - .15, x + l / 2 + .15, y - .35, h - .05, y + 1.6, h + 1.15, g)


def marche(sc):
    boite('sol', (-12, -6, -.1), (12, 18, 0), MP.matiere('dalles', '#ecd2a8', 1.0), 0)
    for i, (x, y, r, c, s) in enumerate(((-2.02, 2.30, 58, '#e8303a', ('orange', 'citron', 'tomate', 'verte', 'peche', 'pomme', 'chou', 'aubergine')), (2.05, 2.55, -58, '#2f8fe0', ('tomate', 'carotte', 'aubergine', 'citron', 'chou', 'verte', 'orange', 'prune')), (-2.25, 5.2, 58, '#ffb21e', ('pomme', 'prune', 'peche', 'chou', 'orange', 'citron', 'carotte', 'verte')), (2.3, 5.5, -58, '#4ab05a', ('verte', 'orange', 'pomme', 'tomate', 'citron', 'peche', 'chou', 'prune')), (-2.5, 8.1, 58, '#8a5ad0', ('citron', 'tomate', 'chou', 'orange')), (2.55, 8.4, -58, '#ff6f9a', ('peche', 'carotte', 'verte', 'pomme')))): etal(f'etal{i}', (x, y, 0), math.radians(r), c, s)
    for i, (x, y, l, h, c, v) in enumerate(((-6.6, 4.6, 3.4, 4.6, '#ffc890', '#2f8fa8'), (6.7, 4.8, 3.4, 4.9, '#ffe0a0', '#c84a4a'), (-6.0, 9.5, 4.2, 5.6, '#f7a8a0', '#4a7ac8'), (6.1, 9.8, 4.2, 5.2, '#a8d8e8', '#e8803a'), (0, 14.5, 7.0, 5.0, '#ffd890', '#4aa06a'))): _facade(x, y, l, h, c, v, None, i + 1)
    boite('clo', (-1.0, 14.3, 5.0), (1.0, 16.3, 8.6), MP.matiere('crepi', '#fff0d0', .8), .03); cylindre('clo_h', (0, 14.28, 7.4), .62, .62, .05, uni('#fffaf0', .5), 40, .01, (0, -1, 0)); [tuyau('clo_a', [(0, 14.2, 7.4), (a, 14.2, 7.4 + b)], .03, uni(ENCRE), 6) for a, b in ((.0, .46), (-.24, .18))]; cylindre('clo_t', (0, 15.3, 8.6), 1.5, .02, 1.9, uni('#d8603a', .8), 4)
    for i, (x, y, h) in enumerate(((-3.9, 11.6, 5.2), (3.9, 11.9, 5.4), (-4.6, 3.0, 4.6), (4.8, 3.2, 4.8))): NT.arbre(f'pla{i}', (x, y, 0), h, 'ete', i)
    for k, y in enumerate((3.3, 6.2, 9.0)):   # fanions d'un étal à l'autre
        P = [(-3.0 + 6 * u, y, 3.75 - .45 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 40)]; tuyau('fil', P, .008, uni('#fff6e4', .6), 6)
        for i in range(1, 38, 3): x, _, z = P[i]; me = bpy.data.meshes.new('fan'); me.from_pydata([(x - .12, y, z), (x + .12, y, z), (x, y, z - .28)], [], [(0, 1, 2)]); me.materials.append(uni(('#e8303a', '#ffd23a', '#2f8fe0', '#4ab05a', '#ff8ac0')[(i // 3 + k) % 5], .7, 0, .12)); NT.lier(bpy.data.objects.new('fan', me))
    pot('po1', (-1.15, 3.95, 0), .20, .30, graine=2); pot('po2', (1.2, 4.2, 0), .20, .30, ('#ffd23a', '#ffe680', '#f5a820'), 4)
    return {'g': (-.46, 1.35, 0), 'c': (0, 1.35, 0), 'd': (.46, 1.35, 0), 'foule': [(-.62, 2.5, 0), (.70, 2.9, 0), (.08, 3.6, 0), (-.80, 4.3, 0), (.78, 4.8, 0), (-.05, 5.8, 0), (-.75, 6.9, 0), (.75, 7.4, 0)], 'stand_g': (-1.05, 1.75, 0), 'stand_d': (1.05, 1.95, 0)}


def lumiere(sc):
    NT.ciel(sc, 'jour'); s = NT.soleil(sc, -28, 48, 4.2); _lampe('mar_v', 90, 3.0, (1, .93, .82), (-.6, -2.2, 2.6), (64, 0, -10)); return s


if __name__ == '__main__':   # contrôle : python decor_marche.py sortie_dir pct
    import sys
    from plans_toi import controle
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = marche(sc); lumiere(sc); [cylindre('perso', P[k], .24, .17, 1.72, uni(c, .7), 24, .05) for k, c in (('g', '#2f9e4a'), ('d', '#a85aa0'))]; [cylindre('f', p, .2, .15, 1.65, uni('#c0c0d8', .7), 20, .05) for p in P['foule']]
    controle(sc, sys.argv[1], int(sys.argv[2]), [('large', (0, -2.4, 1.6), (0, 4, 1.9), 23), ('pres', (.1, -.6, 1.5), (0, 2.4, 1.6), 27), ('gauche', (.6, -.5, 1.5), (-1.6, 3, 1.45), 27)])
