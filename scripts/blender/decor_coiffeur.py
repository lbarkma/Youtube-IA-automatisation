"""Le petit salon de coiffure de Maman (28/12), Shorts ET longues :

    import decor_coiffeur as CO
    P = CO.salon(sc, nom='CHEZ MAMAN', vendre=True)   # deux miroirs à ampoules, fauteuils, bacs ; panneau « À VENDRE » en vitrine
    CO.lumiere(sc)
On filme vers +Y. P['g'], P['c'], P['d'] : debout ; P['vendre'] : le panneau.
"""
import math, os

import bpy
import numpy as np

import decor_fac as FAC
import matieres_peintes as MP
from decor_boulangerie import _panneau
from decor_hall_gare import image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import _dehors, boule

R90 = math.pi / 2; X, Y, H = 2.2, 2.75, 2.75; TMP = '/tmp/decor_coiffeur'


def _fauteuil(x, y, c='#e8407a'):
    m, i = uni(c, .5), uni('#d8dcec', .2, .7); cylindre('fa_s', (x, y, 0), .26, .24, .04, i, 36, .008); cylindre('fa_t', (x, y, .04), .05, .05, .36, i, 20); boite('fa_a', (x - .28, y - .26, .40), (x + .28, y + .26, .54), m, .06, seg=4); boite('fa_d', (x - .26, y + .18, .52), (x + .26, y + .32, 1.12), m, .07, ('X', -7), seg=4); [boite('fa_b', (x + s * .31 - .035, y - .20, .66), (x + s * .31 + .035, y + .22, .72), m, .025) for s in (-1, 1)]; [tuyau('fa_m', [(x + s * .31, y + .1, .46), (x + s * .31, y + .1, .67)], .014, i, 8) for s in (-1, 1)]


def salon(sc, nom='CHEZ MAMAN', vendre=True, mur='#ff9ec4'):
    os.makedirs(TMP, exist_ok=True); cr, bo, i = uni('#fff8f2', .45), MP.matiere('planches', '#e0a060', .45, (0, 90, 0)), uni('#d8dcec', .2, .7); mu = MP.matiere('crepi', mur, .8, varie=.06)
    boite('sol', (-X, -4, -.1), (X, Y, 0), MP.matiere('damier', '#f6dce8', sature=.8), 0); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mu, 0); [boite('mur_c', (min(s * X, s * (X + .2)), -4, 0), (max(s * X, s * (X + .2)), Y, H), mu, 0) for s in (-1, 1)]; boite('plaf', (-X, -4, H), (X, Y, H + .1), uni('#fff4f4', .9, 0, .05), 0); boite('bande', (-X, Y - .02, 0), (X, Y, .80), uni('#58c4bc', .6), .004); boite('cim', (-X, Y - .04, .78), (X, Y, .84), cr, .01); boite('cor', (-X, Y - .05, H - .09), (X, Y, H), cr, .012)
    if not vendre: boite('en', (-.92, Y - .06, 2.30), (.92, Y - .01, 2.60), uni('#e8407a', .4), .03); image('en_t', _panneau([nom], 'coiff_' + nom, '#e8407a', '#ffffff', 1300, 210, 170), 1.72, .278, (0, Y - .066, 2.45), (R90, 0, 0), emit=.5)
    # deux postes : miroir rond à ampoules, tablette, flacons, fauteuil
    for x in (-.62, .62):
        cylindre('mi_c', (x, Y - .02, 1.62), .42, .42, .05, cr, 60, .012, (0, -1, 0)); cylindre('mi', (x, Y - .068, 1.62), .355, .355, .008, uni('#cfeaf8', .06, .35, .22), 60, 0, (0, -1, 0)); [boule('mi_a', (x + .390 * math.cos(q), Y - .085, 1.62 + .390 * math.sin(q)), .030, uni('#fff2c8', .3, 0, 5.0), seg=14) for q in np.linspace(0, 2 * math.pi, 15)[:-1]]
        [boite('mi_r', (x - .10 + .13 * k, Y - .080, 1.40), (x - .06 + .13 * k, Y - .076, 1.86), uni('#ffffff', .1, 0, .7), 0, ('Y', 28)) for k in range(2)]; boite('ta', (x - .44, Y - .34, .90), (x + .44, Y, .95), bo, .012)
        for k, (c, h) in enumerate((('#ffb84a', .17), ('#6fc4f0', .13), ('#e8407a', .20), ('#8fd87a', .12))): X0 = x - .34 + .13 * k; cylindre('fl', (X0, Y - .16, .95), .038, .038, h, uni(c, .25), 24, .010); cylindre('fl_b', (X0, Y - .16, .95 + h), .016, .014, .04, cr, 14, .003)
        cylindre('pe', (x + .28, Y - .18, .95), .05, .055, .11, uni('#4a4a7a', .4), 24, .006); [tuyau('pe_p', [(x + .28 + d, Y - .18, 1.02), (x + .28 + 2.2 * d, Y - .18, 1.17)], .010, uni(c, .5), 6) for d, c in ((-.02, '#ff8a5a'), (.0, '#2b2b3a'), (.022, '#ffd23a'))]; _fauteuil(x, 1.98)
    # vitrine à droite et son panneau, plante, sèche-cheveux casque à gauche
    v = None
    if vendre: [tuyau('ve_f', [(x, 1.62, 2.34), (x, 1.62, 2.75)], .008, i, 6) for x in (-.42, .42)]; boite('ve', (-.62, 1.60, 1.96), (.62, 1.63, 2.36), uni('#ffffff', .5), .015); v = image('ve_t', _panneau(['À VENDRE'], 'avendre', '#e8203a', '#ffffff', 1200, 370, 230), 1.18, .364, (0, 1.594, 2.16), (R90, 0, 0), emit=.3)
    cylindre('ca_p', (-1.62, 2.2, 0), .20, .18, .04, i, 32, .008); tuyau('ca_t', [(-1.62, 2.2, .02), (-1.62, 2.2, 1.45), (-1.55, 2.1, 1.60)], .020, i, 10); boule('ca', (-1.52, 2.0, 1.50), .24, uni('#58c4bc', .25, .1), (1, 1, .9), 28); pot('pl', (1.62, 2.40, 0), .14, .28, ('#3f9a5a', '#6fc46a', '#9ae07a'), 5, '#ffd23a')
    FAC._lampe('co_h', 36, 1.8, (1, .93, .88), (0, .9, H - .1)); FAC._lampe('co_d', 60, 2.8, (1, .94, .90), (-.7, -2.6, 2.3), (62, 0, -12)); [FAC._lampe('co_m', 9, .5, (1, .86, .66), (x, Y - .5, 1.6), (90, 0, 180)) for x in (-.62, .62)]
    return {'g': (-.50, 1.15, 0), 'c': (0, 1.15, 0), 'd': (.50, 1.15, 0), 'vendre': v}


def lumiere(sc): FAC.lumiere(sc, 'jour')


if __name__ == '__main__':   # contrôle : python decor_coiffeur.py sortie_dir pct
    import sys
    from plans_toi import controle
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = salon(sc); lumiere(sc); controle(sc, sys.argv[1], int(sys.argv[2]), [('co_large', (0, -1.7, 1.55), (0, 2.4, 1.45), 23), ('co_pres', (-.2, -.5, 1.55), (-.1, 2, 1.50), 26)])
