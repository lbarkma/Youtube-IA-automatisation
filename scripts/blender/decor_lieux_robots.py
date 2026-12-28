"""Les lieux du monde des robots, façon TOI (24/12), pour la longue « dernier humain » : garage, quai de gare, et nos décors habillés pour des robots.

    import decor_lieux_robots as LR
    P = LR.garage(sc, fps, duree)                                  # P['plateau'] (on y passe le contrôle), P['cric'], P['etabli'], P['attente'][i], P['tampon']
    P = LR.gare(sc, fps, duree, heures=((0, '8:12'),), arrive=(1, 4), part=None, nuit=False, ouvertes=(11, 13))
                                                                   # P['quai_g'], P['quai_d'], P['porte'] (le train), P['consigne'][12], P['banc']
    P = LR.boulangerie(sc) ; LR.cantine(sc) ; LR.amphi(sc)         # decor_boulangerie et decor_fac, sans neige, enseignes et objets de robots
    LR.lumiere(sc, 'interieur' | 'jour' | 'nuit')

Contrôle : python decor_lieux_robots.py garage|gare|boulangerie|cantine|amphi sortie [pct]
"""
import math
import os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_fac as FAC
import decor_ville_robots as V
import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, tuyau, uni
from decor_salon_noel import boule

ENCRE, R90 = V.ENCRE, math.pi / 2
VUE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exemples/dernier_humain/min1/vue_ville.jpg')


def _effacer(*debuts):
    for o in list(bpy.data.objects):
        if o.name.split('.')[0] in debuts: bpy.data.objects.remove(o)


def _groupe(nom, avant, pos=(0, 0, 0), rot=0.0):
    """Range tout ce qui vient d'être construit sous un même repère, pour le déplacer ou le tourner d'un bloc."""
    r = NT.lier(bpy.data.objects.new(nom, None)); [setattr(o, 'parent', r) for o in list(bpy.data.objects) if o.name not in avant and o is not r and o.parent is None]; r.location = pos; r.rotation_euler.z = rot; return r


def tete_robot(pos, coul, e=1.0, yeux='o'):
    """Tête de robot de rechange (sur une étagère, dans un carton) : l'écran, deux yeux, une antenne."""
    x, y, z = pos; boite('tr', (x - .16 * e, y - .12 * e, z), (x + .16 * e, y + .12 * e, z + .26 * e), uni(coul, .35), .045 * e, seg=4); boite('tr_e', (x - .125 * e, y - .13 * e, z + .06 * e), (x + .125 * e, y - .11 * e, z + .21 * e), uni('#fff6e4', .3, 0, .12), .02 * e); n = uni(ENCRE, .3)
    for s in (-1, 1):
        if yeux == 'o': boule('tr_o', (x + s * .055 * e, y - .132 * e, z + .145 * e), .024 * e, n, (1, .4, 1.2), 12)
        else: [tuyau('tr_x', [(x + s * .055 * e - .02 * e * k, y - .136 * e, z + .125 * e), (x + s * .055 * e + .02 * e * k, y - .136 * e, z + .165 * e)], .006 * e, n, 6) for k in ((-1, 1) if yeux == 'x' else (0,))]
        boule('tr_v', (x + s * .165 * e, y, z + .13 * e), .03 * e, uni('#ffc62e', .3, .5), (.6, 1, 1), 12)
    tuyau('tr_a', [(x, y, z + .26 * e), (x, y, z + .36 * e)], .008 * e, n, 6); boule('tr_b', (x, y, z + .38 * e), .026 * e, uni('#ff4a5a', .3, 0, .8), seg=12)


def _cle(x, y, z, l, m, a=0.0):
    """Clé plate accrochée au mur."""
    o = [boite('cle', (-.018, -.012, 0), (.018, .012, l), m, .006), cylindre('cle_t', (0, .012, l), .05, .05, .024, m, 6, .004, (0, -1, 0)), cylindre('cle_b', (0, .012, 0), .04, .04, .024, m, 16, .004, (0, -1, 0))]
    for q in o: q.rotation_euler.y += 0; q.location = (q.location.x + x, q.location.y + y, q.location.z + z)


def garage(sc, fps=24, duree=10):
    """Le garage de Monsieur Cric : plateau de contrôle rayé, panneau à trois voyants, têtes de rechange, outils, rideau de fer ouvert sur la rue au soleil."""
    X, Y, H = 4.8, 4.6, 3.7; cr, enc, ja, ro, fe = uni('#fff4de', .5), uni('#3a3478', .5), uni('#ffc62e', .35), uni('#f0503a', .4), uni('#aab4cc', .3, .6); haut, bas = MP.matiere('crepi', '#ffe2a6', .8, varie=.07), uni('#3fb0a6', .5); bo = MP.matiere('planches', '#d8904a', .45, (0, 90, 0))
    boite('sol', (-X, -4.4, -.1), (X, Y, 0), MP.matiere('dalles', '#9fb0cc', 1.0), 0); boite('plafond', (-X, -4.4, H), (X, Y, H + .1), uni('#ffeccc', .8), 0); [boite('poutre', (-X, y, H - .24), (X, y + .16, H), ro, .02) for y in (-2.6, .2, 3.0)]
    for y0, y1, n in ((Y, Y + .2, 'f'), (-4.6, -4.4, 'a')): boite('mur_' + n, (-X, y0, 0), (X, y1, H), haut, 0)
    boite('bas_f', (-X, Y - .03, 0), (X, Y, 1.05), bas, .004); boite('bas_l', (-X, Y - .05, 1.05), (X, Y, 1.12), cr, .01); boite('bas_a', (-X, -4.4, 0), (X, -4.37, 1.05), bas, .004); boite('bas_al', (-X, -4.4, 1.05), (X, -4.35, 1.12), cr, .01)
    # mur de droite plein ; mur de gauche : grand rideau de fer levé, la rue en plein soleil derrière
    boite('mur_d', (X, -4.4, 0), (X + .2, Y, H), haut, 0); boite('bas_d', (X - .03, -4.4, 0), (X, Y, 1.05), bas, .004); boite('bas_dl', (X - .05, -4.4, 1.05), (X, Y, 1.12), cr, .01)
    for a, b in (((-X - .2, -4.4, 0), (-X, -.9, H)), ((-X - .2, 3.0, 0), (-X, Y, H)), ((-X - .2, -.9, 2.9), (-X, 3.0, H))): boite('mur_g', a, b, haut, 0)
    [boite('rid', (-X - .06, -.9, 2.50 + .1 * i), (-X + .02, 3.0, 2.59 + .1 * i), uni('#8ab4ff', .4), .02) for i in range(5)]; [boite('rid_c', (-X - .1, y - .06, 0), (-X + .05, y + .06, 2.95), ja, .01) for y in (-.9, 3.0)]
    image('rue', VUE, 7.5, 7.5, (-X - 2.6, 1.0, 1.35), (R90, 0, R90), emit=.95); boite('rue_sol', (-X - 2.7, -3, -.12), (-X, 5, -.02), uni('#f0c896', .8), 0)
    # plateau de contrôle : disque rayé, deux colonnes à anneaux, panneau à trois voyants
    cx, cy = 0, 1.55; cylindre('pl', (cx, cy, 0), .98, .92, .13, enc, 48, .02); cylindre('pl_h', (cx, cy, .125), .86, .86, .02, uni('#8fa2cc', .4), 48, .004)
    for i in range(20): a = 2 * math.pi * i / 20; o = boite('pl_r', (-.075, -.02, 0), (.075, .02, .012), ja if i % 2 else cr, .003); o.location = (cx + .91 * math.cos(a), cy + .91 * math.sin(a), .122); o.rotation_euler.z = a + R90
    for s in (-1, 1):
        x = cx + s * 1.32; boite('co_b', (x - .24, cy - .24, 0), (x + .24, cy + .24, .16), enc, .03); cylindre('co', (x, cy, .16), .11, .11, 2.5, ro, 24, .01); [cylindre('co_a', (x, cy, z), .15, .15, .07, ja, 24, .015) for z in (.5, 1.3, 2.1)]; boule('co_g', (x, cy, 2.76), .13, uni('#ffb21e', .3, 0, 2.2), seg=18)
    boite('pa_c', (cx - 1.5, cy + .55, 2.62), (cx + 1.5, cy + .67, 3.34), enc, .04); [tuyau('pa_f', [(cx + s * 1.1, cy + .61, 3.3), (cx + s * 1.1, cy + .61, H)], .015, enc, 6) for s in (-1, 1)]
    image('pa', V._affiche('controle', [('CONTRÔLE TECHNIQUE', 150, 130)], 1500, 260, '#fff4de', '#e83a4a', '#ffc62e'), 2.2, .38, (cx - .28, cy + .54, 2.98), (R90, 0, 0), emit=.35); [boule('pa_v', (cx + 1.02 + .19 * i, cy + .53, 2.98), .075, uni(c, .2, 0, 1.4), (1, .6, 1), 16) for i, c in enumerate(('#ff4a5a', '#ffc62e', '#4ae07a'))]
    # mur du fond : panneau d'outils, étagère de têtes de rechange, bras accrochés, tarifs
    boite('ou', (-4.3, Y - .06, 1.35), (-2.3, Y - .01, 2.75), uni('#ffb35a', .7), .02); [boule('ou_t', (-4.2 + .2 * i, Y - .062, 1.45 + .2 * j), .012, enc, (1, .4, 1), 8) for i in range(10) for j in range(7)]
    for i in range(6): _cle(-4.08 + .19 * i, Y - .09, 2.08 - .03 * i, .30 + .03 * i, (fe, uni('#ff5a6e', .4), fe, uni('#4fb4ff', .4), fe, ja)[i])
    for i, c in enumerate(('#ff5a6e', '#4fb4ff', '#7ed957')): x = -2.82 + .2 * i; tuyau('tv', [(x, Y - .09, 1.9), (x, Y - .09, 2.18)], .012, fe, 8); cylindre('tv_m', (x, Y - .09, 2.18), .035, .028, .2, uni(c, .4), 14, .01)
    [(tuyau('ma', [(-4.0 + .55 * i, Y - .09, 1.45), (-4.0 + .55 * i, Y - .09, 1.76)], .02, bo, 8), boite('ma_t', (-4.1 + .55 * i, Y - .14, 1.72), (-3.88 + .55 * i, Y - .05, 1.83), fe, .015)) for i in range(2)]; engr = V._engrenage
    engr('eng1', (-2.75, Y - .10, 1.60), .17, uni('#ff7a4a', .4), 9, .05); engr('eng2', (3.75, Y - .12, 3.0), .42, uni('#5ac8e8', .4), 12, .10, fps, duree, .08); engr('eng3', (4.30, Y - .12, 2.62), .27, ja, 9, .10, fps, duree, -.12)
    for k, z in enumerate((1.42, 2.12)): boite('et', (1.55, Y - .36, z - .05), (3.35, Y, z), bo, .012); [boite('et_q', (x - .02, Y - .3, z - .2), (x + .02, Y, z - .05), enc, .006) for x in (1.75, 3.15)]
    for i, (c, y_) in enumerate((('#ff8a7a', 'o'), ('#5ac8e8', 'x'), ('#ffd23a', '-'), ('#c08af0', 'o'))): tete_robot((1.78 + .45 * i, Y - .19, 1.42), c, 1.15, y_)
    for i, (c, y_) in enumerate((('#7ed98a', '-'), ('#ff9ac0', 'o'), ('#ffb83a', 'x'))): tete_robot((1.85 + .45 * i, Y - .19, 2.12), c, 1.1, y_)
    [cylindre('bid', (3.12, Y - .19, 2.12), .10, .10, .32, uni('#e8503a', .3), 20, .015), cylindre('bid_b', (3.12, Y - .19, 2.44), .035, .03, .06, ja, 14, .004)]
    image('tar', V._affiche('tarifs', [('VIDANGE', 110, 90), ('RESSORTS', 110, 230), ('CÂLINS', 130, 380)], 620, 480, '#2b2f6a', '#ffe27a', '#ffc62e'), .92, .71, (-1.55, Y - .02, 2.02), (R90, .03, 0), emit=.25)
    # établi à droite, tampon et fiches ; bidons, pneus à ressorts, caisse à outils rouge
    boite('etb', (2.15, 1.2, .84), (3.85, 2.05, .92), bo, .02); [boite('etb_p', (x - .05, y - .05, 0), (x + .05, y + .05, .84), enc, .01) for x in (2.28, 3.72) for y in (1.32, 1.93)]; boite('etb_t', (2.25, 1.3, .30), (3.75, 1.95, .35), bo, .01); boite('fic', (2.55, 1.32, .92), (2.92, 1.62, .935), uni('#ffffff', .6), .003); boite('fic2', (2.60, 1.34, .935), (2.97, 1.64, .945), uni('#fff3c0', .6), .003)
    cylindre('tam', (3.15, 1.50, .92), .065, .055, .05, uni('#e8203a', .4), 20, .008); cylindre('tam_m', (3.15, 1.50, .97), .025, .032, .12, bo, 14, .01); boite('enc', (3.32, 1.38, .92), (3.55, 1.58, .95), uni('#2b2f6a', .4), .008); boite('enc_i', (3.34, 1.40, .945), (3.53, 1.56, .953), uni('#e8203a', .5), .003)
    boite('cais', (2.45, 1.45, .35), (3.05, 1.85, .62), uni('#f0403a', .35), .03); tuyau('cais_p', [(2.55, 1.65, .62), (2.55, 1.65, .72), (2.95, 1.65, .72), (2.95, 1.65, .62)], .015, fe, 8)
    for i, (x, y, c) in enumerate(((-3.9, 3.9, '#4fb4ff'), (-3.25, 4.05, '#ff7a4a'), (-3.55, 3.45, '#7ed957'))): cylindre('fut', (x, y, 0), .28, .28, .86, uni(c, .35), 32, .02); [cylindre('fut_a', (x, y, z), .295, .295, .035, uni(c, .35), 32, .01) for z in (.22, .58)]
    image('fut_e', V._affiche('huile', [('HUILE', 120, 80), ('VIERGE', 80, 180)], 400, 250, '#fff4de', ENCRE, '#ffc62e'), .36, .22, (-3.55, 3.158, .42), (R90, 0, 0), emit=.25)
    for k in range(3): z = .16 + .30 * k; tuyau('res', [(4.15 + .25 * math.cos(a), 3.6 + .25 * math.sin(a), z - .14 + .26 * a / 12.6) for a in np.arange(0, 12.6, .35)], .03, uni(('#8a94b8', '#ff7ab0', '#8a94b8')[k], .3, .5), 8)
    # mur de droite : pneus, tuyau d'air enroulé, cartons de pièces ; bras de rechange pendus au mur du fond
    [cylindre('pn', (4.35, -.3, .02 + .24 * i), .40, .40, .22, enc, 32, .06) for i in range(4)]; [cylindre('pn_i', (4.35, -.3, .24 + .24 * i), .20, .20, .012, ja, 24, 0) for i in (3,)]
    for i, (y, z, c) in enumerate(((1.9, 1.45, '#d8a05e'), (2.55, 1.45, '#c98a4a'), (3.2, 1.45, '#d8a05e'), (2.2, 1.93, '#c98a4a'), (2.9, 1.93, '#d8a05e'))): boite('cart', (X - .55, y - .28, z), (X - .06, y + .28, z + .46), uni(c, .85), .012); boite('cart_s', (X - .56, y - .05, z + .02), (X - .05, y + .05, z + .465), uni('#ffe2a0', .6), .003)
    boite('et_d', (X - .62, 1.5, 1.39), (X, 3.6, 1.45), bo, .012); image('cart_e', V._affiche('genoux', [('GENOUX', 120, 80)], 420, 160, '#fff4de', '#e8203a'), .40, .15, (X - .565, 2.55, 1.62), (R90, 0, -R90), emit=.25); image('cart_e2', V._affiche('sourires', [('SOURIRES', 110, 80)], 460, 160, '#fff4de', ENCRE), .42, .145, (X - .565, 2.2, 2.10), (R90, 0, -R90), emit=.25)
    for k in range(4): tuyau('air', [(X - .10 - .03 * k, .75 + (.34 - .02 * k) * math.cos(a), 1.95 + (.34 - .02 * k) * math.sin(a)) for a in np.linspace(0, 6.3, 30)], .022, uni('#ff5a6e', .4), 8)
    image('cal', V._affiche('mercredi', [('JUIN', 150, 100), ('MERCREDI', 110, 280), ('GRAISSAGE', 100, 420)], 700, 540, '#ffffff', '#e8203a', '#e8203a'), .9, .69, (X - .02, -1.7, 1.9), (R90, 0, -R90), emit=.25)
    for i, c in enumerate(('#ff8a7a', '#5ac8e8', '#ffd23a', '#7ed98a')):   # bras de rechange
        x = -.42 + .30 * i; tuyau('br_r', [(x, Y - .10, 2.28), (x, Y - .10, 1.95), (x + .05, Y - .10, 1.72)], .036, uni(c, .35), 12); boule('br_e', (x, Y - .10, 1.95), .055, fe, seg=14); boule('br_m', (x + .06, Y - .10, 1.64), .075, uni('#ffffff', .4), (1, .7, 1), 16); boule('br_o', (x, Y - .10, 2.30), .06, uni(c, .35), seg=14)
    boite('br_b', (-.62, Y - .10, 2.36), (.70, Y - .03, 2.42), bo, .01)
    # salle d'attente, en face : trois chaises, plante en plastique, affiche
    for i in range(3): x = -1.4 + .8 * i; c = uni(('#ff7a5a', '#5a8af0', '#7ed957')[i], .45); boite('ch', (x - .26, -4.0, .42), (x + .26, -3.55, .48), c, .02); boite('ch_d', (x - .26, -4.05, .5), (x + .26, -3.99, .98), c, .02); [tuyau('ch_p', [(x + a, y, 0), (x + a, y, .42)], .018, fe, 6) for a in (-.2, .2) for y in (-3.95, -3.6)]
    image('att', V._affiche('graisse', [('AS-TU BIEN', 130, 120), ('GRAISSÉ', 170, 270), ('TES GENOUX ?', 120, 420)], 900, 540, '#ff7ab0', '#ffffff', '#fff4de'), 1.7, 1.02, (-.6, -4.38, 1.95), (R90, 0, math.pi), emit=.25); boite('por', (2.2, -4.40, 0), (3.2, -4.34, 2.2), uni('#5a8af0', .5), .015); boule('por_b', (2.35, -4.30, 1.0), .045, ja, seg=12)
    [V.fleur_plastique((1.55 + .1 * i, -4.0, .45), .4, c) for i, c in enumerate(('#ff5a8a', '#ffd23a', '#5ad0ff'))]; cylindre('potf', (1.65, -4.0, 0), .22, .28, .46, ro, 24, .02)
    for x, y in ((-2.4, .6), (2.4, .6), (0, -2.0)): cylindre('lam', (x, y, H - .62), .30, .07, .26, uni('#3fb0a6', .4), 28, .01); tuyau('lam_f', [(x, y, H - .36), (x, y, H)], .01, enc, 6); boule('lam_a', (x, y, H - .60), .10, uni('#fff0c0', .3, 0, 5), seg=16)
    l = FAC._lampe; l('ga_haut', 120, 3.0, (1, .92, .76), (0, .8, 3.5)); l('ga_dev', 72, 3.0, (1, .95, .86), (-.6, -3.2, 2.9), (55, 0, -10)); l('ga_fond', 48, 2.2, (1, .86, .62), (.2, 3.3, 3.4)); l('ga_rue', 110, 2.6, (1, .90, .68), (-4.6, 1.05, 1.7), (0, -78, 0))
    V.tache_soleil((-7.6, -1.2, 5.4), (.9, 3.1, 0), 2600, 1.5, 1.6, 2.4)
    return {'plateau': (cx, cy, .145), 'cric': (1.18, .75, 0), 'etabli': (2.0, .95, 0), 'tampon': (3.15, 1.50, .92), 'attente': [(-1.4 + .8 * i, -3.45, 0) for i in range(3)], 'porte': (-3.9, 1.0, 0)}


# ------------------------------------------------------------------------------------------------ la gare
def _train(fps, arrive, part):
    """Le train de la capitale : loco rouge à deux gros phares, trois voitures crème et bleu. Il glisse le long du quai (axe x)."""
    av = {o.name for o in bpy.data.objects}; ro, bl, cr, enc, ja, fe = uni('#f0403a', .3), uni('#3f7af0', .35), uni('#fff4de', .35), uni('#3a3478', .4), uni('#ffc62e', .3, .3), uni('#8a94b8', .3, .6); y0, y1 = 3.55, 5.75; vit = uni('#ffe7a8', .15, 0, .75)
    def roues(a, b, n): [(cylindre('tr_r', (x, y0 + .12, -.42), .30, .30, .10, enc, 28, .015, (0, -1, 0)), cylindre('tr_rm', (x, y0 + .01, -.42), .13, .13, .04, ja, 18, .01, (0, -1, 0))) for x in np.linspace(a, b, n)]
    for k in range(3):   # voitures : la première s'arrête porte ouverte devant x = 0,4
        a = -2.6 + 6.6 * k; b = a + 6.2; boite('tr_c', (a, y0, -.18), (b, y1, 2.75), bl, .12, seg=4); boite('tr_c2', (a - .01, y0 - .02, 1.02), (b + .01, y1 + .02, 2.12), cr, .02); boite('tr_t', (a + .1, y0 + .15, 2.70), (b - .1, y1 - .15, 2.98), fe, .12, seg=4); boite('tr_l', (a, y0 - .035, .86), (b, y0 - .01, .94), ja, .008); roues(a + .9, b - .9, 4)
        for i in range(5):
            x = a + .62 + 1.24 * i
            if i == 2: boite('tr_po', (x - .48, y0 - .03, -.05), (x + .48, y0 + .02, 2.25), uni('#2b2f6a', .6), .01); boite('tr_pi', (x - .42, y0 - .04, .0), (x + .42, y0, 2.18), uni('#ffd890', .4, 0, .55), 0); [boite('tr_pc', (x + s * .48 - .04, y0 - .06, -.05), (x + s * .48 + .04, y0 + .02, 2.3), ja, .01) for s in (-1, 1)]; boite('tr_m', (x - .5, y0 - .30, -.12), (x + .5, y0, -.02), fe, .01)
            else: boite('tr_v', (x - .44, y0 - .035, 1.18), (x + .44, y0 - .015, 1.96), vit, .02); [boite('tr_vs', (x + q - .13, y0 - .042, 1.19), (x + q + .13, y0 - .034, 1.52), uni('#e8803a', .7), .003) for q in (-.2, .2)]; [boite('tr_vr', (x + q - .07, y0 - .042, 1.55), (x + q + .07, y0 - .034, 1.955), uni('#ff8a7a', .8), .003) for q in (-.37, .37)]; [boite('tr_vc', (x + p, y0 - .05, 1.14 + q), (x + p + u, y0 - .01, 1.14 + q + w), ro, .008) for p, q, u, w in ((-.50, 0, .06, .86), (.44, 0, .06, .86), (-.50, .82, 1.0, .06), (-.50, 0, 1.0, .06))]
        boite('tr_s', (a - .42, y0 + .6, .2), (a, y1 - .6, 2.4), enc, .02)
    a = -8.6; boite('tr_lc', (a + 2.4, y0, -.18), (-3.0, y1, 3.0), ro, .16, seg=4); boite('tr_lt', (a + 2.2, y0 - .12, 2.95), (-2.9, y1 + .12, 3.14), enc, .06); boite('tr_lv', (a + 2.9, y0 - .03, 1.5), (-3.5, y0 - .01, 2.45), vit, .03); cylindre('tr_ch', (a + .1, (y0 + y1) / 2, 1.05), .92, .92, 2.5, ro, 40, .06, (1, 0, 0)); [cylindre('tr_ca', (a + .35 + .8 * i, (y0 + y1) / 2, 1.05), .95, .95, .10, ja, 40, .02, (1, 0, 0)) for i in range(3)]
    ym = (y0 + y1) / 2; cylindre('tr_av', (a - .06, ym, 1.05), .80, .84, .18, enc, 40, .03, (1, 0, 0)); [(cylindre('tr_ph', (a - .20, ym + s * .36, 1.28), .20, .22, .18, ja, 28, .02, (1, 0, 0)), boule('tr_pa', (a - .22, ym + s * .36, 1.28), .16, uni('#fff6d0', .2, 0, 3.0), (.5, 1, 1), 20)) for s in (-1, 1)]; boite('tr_p', (a - .30, y0 + .1, -.30), (a + .2, y1 - .1, .16), ja, .04)
    cylindre('tr_cm', (a + .7, ym, 1.9), .20, .34, .95, enc, 28, .03); cylindre('tr_cl', (a + 1.7, ym, 1.95), .22, .12, .30, ja, 24, .03); roues(a + .55, a + 2.0, 2); roues(-5.4, -3.7, 2)
    r = _groupe('train', av); cles = []
    if arrive: cles += [(arrive[0], 34.0, 'E'), (arrive[1], 0.0, 'E')]
    if part: cles += [(part[0], 0.0, 'S'), (part[1], -46.0, 'S')]
    for t, x, _ in cles: r.location.x = x; r.keyframe_insert('location', frame=int(t * fps) + 1)
    if cles:
        for layer in r.animation_data.action.layers:
            for fc in layer.strips[0].channelbags[0].fcurves:
                for k, (_, _, m) in zip(fc.keyframe_points, cles): k.interpolation = 'QUAD'; k.easing = 'EASE_OUT' if m == 'E' else 'EASE_IN'
    return r


def _consignes(x0, y, ouvertes, contenu=True):
    """Mur de consignes 1 à 21 (trois rangs de sept) face à -Y ; 11, 12 et 13 sont à hauteur des yeux. Rend {numéro: centre de la porte}."""
    enc, ja, C = uni('#3a3478', .5), uni('#ffc62e', .3, .4), ('#5ac8e8', '#ff8a6a', '#ffd25a', '#8ad98a', '#c39af4', '#ff9ac0', '#6aa4ff'); L, Hh, z0 = .74, .74, .12; P = {}; W = 7 * L; f = .55
    boite('cs_f', (x0, y + f - .04, 0), (x0 + W, y + f, 2.5), enc, 0); boite('cs_b', (x0 - .06, y - .02, 0), (x0 + W + .06, y + f, z0), enc, .01); boite('cs_h', (x0 - .06, y - .02, z0 + 3 * Hh), (x0 + W + .06, y + f, z0 + 3 * Hh + .1), ja, .02)
    for n in range(1, 22):
        i, j = (n - 1) % 7, 2 - (n - 1) // 7; x, z = x0 + i * L, z0 + j * Hh; c = uni(C[(i + 2 * j) % 7], .4); [boite('cs_m', a, b, enc, .004) for a, b in (((x, y, z), (x + .03, y + f, z + Hh)), ((x + L - .03, y, z), (x + L, y + f, z + Hh)), ((x, y, z + Hh - .03), (x + L, y + f, z + Hh)), ((x, y, z), (x + L, y + f, z + .03)))]
        p = V._affiche(f'cons{n}', [(str(n), 190, 125)], 250, 250, '#fff6e4', ENCRE); ob = [boite('cs_p', (.03, -.05, .03), (L - .03, -.005, Hh - .03), c, .02), image(f'cs_n{n}', p, .26, .26, (L / 2, -.058, Hh * .62), (R90, 0, 0), emit=.25), cylindre('cs_s', (L - .13, -.05, Hh * .28), .035, .035, .03, ja, 16, .006, (0, -1, 0)), boite('cs_t', (L - .137, -.084, Hh * .28 - .018), (L - .123, -.078, Hh * .28 + .018), enc, 0)]
        e = NT.lier(bpy.data.objects.new(f'consigne{n}', None)); e.location = (x, y, z); e.rotation_euler.z = -math.radians(112) if n in ouvertes else 0; [setattr(o, 'parent', e) for o in ob]; P[n] = (x + L / 2, y, z + Hh / 2)
        if n in ouvertes: boite('cs_i', (x + .03, y + f - .06, z + .03), (x + L - .03, y + f - .045, z + Hh - .03), uni('#ffd9a0', .6, 0, .25), 0)
    return P


def gare(sc, fps=24, duree=10, heures=((0, '8:12'),), arrive=None, part=None, train=True, nuit=False, ouvertes=()):
    """Quai de la petite gare : le train derrière (+Y), le bâtiment, les guichets et les consignes devant (-Y, en face)."""
    enc, cr, ja, ro, fe = uni('#3a3478', .45), uni('#fff4de', .5), uni('#ffc62e', .35), uni('#f0503a', .4), uni('#3a6ad0', .35, .2); L = 16
    boite('qu', (-L, -4.4, -.8), (L, 3.2, 0), MP.matiere('dalles', '#ffdcae', .9), .02); boite('qu_b', (-L, 2.55, -.02), (L, 2.80, .012), ja, .003); [boite('qu_p', (x, 2.92, -.02), (x + .35, 3.18, .014), cr, .004) for x in np.arange(-L, L, .5)]
    boite('vo', (-60, 3.2, -.95), (60, 8.2, -.80), MP.matiere('gravier', None, 1.0), 0); [boite('vo_r', (-60, y - .04, -.72), (60, y + .04, -.62), uni('#8a94b8', .25, .8), .005) for y in (3.95, 5.35)]; [boite('vo_t', (x, 3.5, -.80), (x + .24, 5.8, -.72), uni('#a8663a', .8), .01) for x in np.arange(-24, 24, .75)]
    # derrière les voies : muret, buissons, la ville
    boite('mu', (-30, 7.6, -.8), (30, 7.9, .55), MP.matiere('moellons', '#ffd0a0', .8), .03); [NT.buisson(f'gb{i}', (x, 8.3, .1), .8 + .25 * (i % 3), 'ete', i + 1) for i, x in enumerate(np.arange(-15, 16, 2.3))]; boite('ga_sol', (-60, 7.9, -.3), (60, 60, -.05), uni('#e8c79a', .9), 0); [V._maison(k, fps, duree) for k in range(6)]; V._fond()
    for s in (-1, 1):   # aux deux bouts du quai : barrière blanche, arbres, la ville qui continue
        [boite('bar', (s * 15.7 - .04, y, 0), (s * 15.7 + .04, y + .12, 1.0), cr, .015) for y in np.arange(-4.2, 2.6, .26)]; boite('bar_h', (s * 15.7 - .05, -4.3, .62), (s * 15.7 + .05, 2.6, .72), cr, .01)
        for i, (x, y, h) in enumerate(((19, -3.2, 4.6), (18.4, .4, 4.0), (22, 2.0, 5.2), (24, -6.0, 5.4))): NT.arbre(f'garb{s}{i}', (s * x, y, -.1), h, 'ete', i + 3)
        for i, (x, y, h, c) in enumerate(((27, -4, 8, '#ffc8a8'), (29, .5, 10, '#c8b8f0'), (31, -9, 9, '#b8e8c8'), (28, 9, 9, '#ffe0a0'), (34, 5, 11, '#a8d8f0'))):
            boite('gb_t', (s * x - 1.8, y - 1.8, -.1), (s * x + 1.8, y + 1.8, h), uni(c, .8), .05); [boite('gb_tf', (s * (x - 1.82) - .02, y + a - .22, z), (s * (x - 1.82) + .02, y + a + .22, z + .7), uni('#fff2b8', .3, 0, .4), 0) for a in (-1, 0, 1) for z in np.arange(1.4, h - .9, 1.5)]
    # abri : colonnes, poutres, toit de verre rayé
    for x in np.arange(-13.5, 14, 4.5):
        cylindre('ab_c', (x, .9, 0), .10, .08, 3.9, fe, 20, .01); cylindre('ab_b', (x, .9, 0), .20, .13, .40, fe, 20, .02); boule('ab_o', (x, .9, 3.72), .15, ja, seg=16); boite('ab_p', (x - .06, -4.2, 4.02), (x + .06, 2.6, 4.18), fe, .01)
        for s in (-1, 1): tuyau('ab_v', [(x, .9 + s * (.08 + 1.1 * u), 3.0 + 1.02 * math.sin(u * R90)) for u in np.linspace(0, 1, 9)], .035, fe, 8)
        cylindre('ab_l', (x + 2.25, -.9, 3.28), .24, .07, .22, uni('#3fb0a6', .4), 24, .01); tuyau('ab_lf', [(x + 2.25, -.9, 3.5), (x + 2.25, -.9, 4.1)], .012, enc, 6); boule('ab_la', (x + 2.25, -.9, 3.30), .10, uni('#fff0c0', .3, 0, 7 if nuit else 3), seg=14)
        if nuit and abs(x + 2.25) < 8: FAC._lampe('ab_li', 85, .35, (1, .80, .48), (x + 2.25, -.9, 3.15), genre='POINT')
    boite('ab_g', (-L, 2.5, 3.98), (L, 2.72, 4.26), cr, .02); [boite('ab_d', (x, 2.60, 3.80), (x + .22, 2.66, 4.05), ro if i % 2 else cr, .03) for i, x in enumerate(np.arange(-L, L, .25))]
    for i, x in enumerate(np.arange(-L, L, 1.0)): boite('ab_t', (x, -4.4, 4.2), (x + 1.0, 2.55, 4.26), uni('#ffd9a0' if i % 2 else '#fff0d4', .6, 0, .05 if nuit else .30), 0)
    # pendule double face, panneau des départs suspendus
    V_ = '/tmp/decor_ville_robots'; os.makedirs(V_, exist_ok=True); cylindre('pe_b', (-1.9, .98, 3.05), .40, .40, .16, ja, 40, .02, (0, -1, 0)); tuyau('pe_f', [(-1.9, .9, 3.4), (-1.9, .9, 4.1)], .02, enc, 8)
    im = Image.new('RGB', (600, 600), '#fffdf2'); d = ImageDraw.Draw(im); [d.line([300 + r * math.sin(a), 300 - r * math.cos(a), 300 + 275 * math.sin(a), 300 - 275 * math.cos(a)], fill=ENCRE, width=20 if i % 3 == 0 else 10) for i in range(12) for a in [i * math.pi / 6] for r in [215 if i % 3 == 0 else 240]]; im.save(V_ + '/pendule.png'); aig = []
    for s in (-1, 1):
        y = .9 + s * .085; me = bpy.data.meshes.new('pe'); n = 40; me.from_pydata([(.34 * math.sin(2 * math.pi * i / n), 0, .34 * math.cos(2 * math.pi * i / n)) for i in range(n)], [], [tuple(reversed(range(n)))]); uv = me.uv_layers.new()
        for l in me.loops: q = me.vertices[l.vertex_index].co; uv.data[l.index].uv = (.5 + q.x / .68, .5 + q.z / .68)
        m = bpy.data.materials.new('pe'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(V_ + '/pendule.png'); b = m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.new(t.outputs[0], b.inputs[e]) for e in ('Base Color', 'Emission Color')]; b.inputs['Emission Strength'].default_value = .5; me.materials.append(m)
        e = NT.lier(bpy.data.objects.new('pe_e', None)); e.location = (-1.9, y, 3.05); e.rotation_euler.z = 0 if s < 0 else math.pi; NT.lier(bpy.data.objects.new('pe_c', me)).parent = e
        for l, w, c in ((.17, .018, ENCRE), (.26, .012, '#e8203a')): a = boite('pe_a', (-w, -.02, -.03), (w, -.012, l), uni(c, .4), .003); a.parent = e; aig.append(a)
    for k in range(0, 4, 2): V.regler(aig[k:k + 2], fps, heures)
    boite('dp', (1.0, .84, 2.75), (3.6, .98, 3.45), enc, .03); [tuyau('dp_f', [(x, .91, 3.4), (x, .91, 4.1)], .015, enc, 6) for x in (1.4, 3.2)]
    def dep(nom, l1, l2): return V._affiche(nom, [(l1, 120, 85), (l2, 96, 205)], 1250, 300, '#26345e', '#ffe27a')
    p = dep('depN', '23 H 50   N\'IMPORTE OÙ', 'dernier train') if nuit else dep('depJ', '8 H 12   LA CAPITALE', 'arrivée imprévue'); [image(f'dp_i{s}', p, 2.46, .59, (2.3, .91 + s * .078, 3.10), (R90, 0, 0 if s < 0 else math.pi), emit=.8) for s in (-1, 1)]
    # bancs, valises oubliées, distributeur d'huile
    bo = MP.matiere('planches', '#e0853a', .4, (0, 90, 0))
    for X in (-5.6, 5.4): [boite('bc', (X - .9, .55 + .15 * i, .46), (X + .9, .67 + .15 * i, .50), bo, .012) for i in range(3)]; [boite('bcd', (X - .9, 1.02 + .03 * i, .66 + .17 * i), (X + .9, 1.05 + .03 * i, .79 + .17 * i), bo, .012) for i in range(2)]; [boite('bcp', (X + s * .72 - .04, .55, 0), (X + s * .72 + .04, 1.02, .46), fe, .01) for s in (-1, 1)]
    for i, (x, y, c) in enumerate(((3.9, .75, '#ff7a5a'), (4.25, .9, '#5a8af0'))): boite('va', (x - .2, y - .1, .04), (x + .2, y + .1, .50 + .1 * i), uni(c, .5), .04); [boite('va_s', (x + e - .02, y - .11, .04), (x + e + .02, y + .11, .51 + .1 * i), ja, .01) for e in (-.1, .1)]; tuyau('va_p', [(x - .07, y, .5 + .1 * i), (x - .07, y, .57 + .1 * i), (x + .07, y, .57 + .1 * i), (x + .07, y, .5 + .1 * i)], .012, enc, 6)
    for x in (-8.6, 8.2): boite('jq', (x - .7, .6, 0), (x + .7, 1.1, .46), uni('#3fb8ae', .5), .04); [V.fleur_plastique((x - .55 + .18 * j, .78 + .14 * (j % 2), .46), .32, ('#ff5a8a', '#ffd23a', '#ffffff', '#ff7a4a', '#8a6af0', '#5ad0ff', '#ff5a8a')[j]) for j in range(7)]
    # en face : le bâtiment de la gare (construit en y = 11 puis retourné en y = -4,4)
    av = {o.name for o in bpy.data.objects}; y = V.YF; mu = MP.matiere('crepi', '#ff9a72', .8, varie=.06); boite('gb_m', (-L, y, 0), (L, y + .3, 6.4), mu, 0); boite('gb_s', (-L, y - .03, 0), (L, y, .9), uni('#3fa89e', .5), .004); boite('gb_c', (-L, y - .10, 3.0), (L, y, 3.2), cr, .02)
    P = _consignes(-2.6, y - .56, ouvertes); boite('csp', (-2.2, y - .10, 2.52), (2.2, y - .02, 3.02), enc, .02); image('cs_t', V._affiche('consignes', [('CONSIGNES', 170, 115)], 1300, 230, '#ffc62e', ENCRE, '#fff4de'), 1.9, .34, (0, y - .11, 2.76), (R90, 0, 0), emit=.35)
    for i, x in enumerate((-7.0, -5.2)):   # guichets
        boite('gu', (x - .75, y - .35, 0), (x + .75, y, 1.05), bo, .02); boite('gu_t', (x - .82, y - .42, 1.05), (x + .82, y, 1.12), cr, .015); boite('gu_v', (x - .62, y - .05, 1.12), (x + .62, y - .02, 2.1), uni('#ffe7a8', .2, 0, .8), 0); [boite('gu_c', a, b, ja, .01) for a, b in (((x - .7, y - .1, 1.12), (x - .62, y, 2.2)), ((x + .62, y - .1, 1.12), (x + .7, y, 2.2)), ((x - .7, y - .1, 2.1), (x + .7, y, 2.2)))]; tete_robot((x + .1, y - .24, 1.12), ('#7ed98a', '#c08af0')[i], .9, '-' if nuit else 'o')
    image('gu_e', V._affiche('guichets', [('GUICHETS', 170, 115)], 1300, 230, '#3f7af0', '#ffffff', '#ffc62e'), 2.2, .39, (-6.1, y - .03, 2.62), (R90, 0, 0), emit=.35)
    boite('so', (5.6, y - .06, 0), (7.6, y - .01, 2.7), uni('#ffe7a8', .3, 0, .9 if not nuit else .35), 0); [boite('so_c', a, b, fe, .02) for a, b in (((5.45, y - .12, 0), (5.6, y, 2.85)), ((7.6, y - .12, 0), (7.75, y, 2.85)), ((5.45, y - .12, 2.7), (7.75, y, 2.85)), ((6.57, y - .1, 0), (6.63, y, 2.7)))]; image('so_e', V._affiche('sortie', [('SORTIE', 170, 115)], 1000, 230, '#1fae54', '#ffffff', '#fff4de'), 1.5, .35, (6.6, y - .13, 3.0), (R90, 0, 0), emit=.4)
    boite('di', (3.6, y - .62, 0), (4.6, y, 2.1), ro, .05); boite('di_v', (3.72, y - .64, .75), (4.36, y - .61, 1.95), uni('#bff0ff', .15, 0, .7), .01); [cylindre('di_b', (3.83 + .13 * i, y - .66, .82 + .38 * j), .045, .045, .22, uni(('#ff5a6e', '#ffc62e', '#4fb4ff', '#7ed957')[(i + j) % 4], .3), 14, .008) for i in range(4) for j in range(3)]
    image('af1', V._affiche('visite', [('VISITEZ', 120, 120), ('LA CAPITALE', 120, 270), ('(il pleut)', 80, 400)], 760, 500, '#8a6af0', '#ffffff', '#ffc62e'), 1.3, .86, (-9.6, y - .02, 1.9), (R90, 0, 0), emit=.25); image('af2', V._affiche('retard', [('0 RETARD', 140, 130), ('DEPUIS', 90, 280), ('100 ANS', 140, 420)], 760, 540, '#fff4de', '#e8203a', '#ffc62e'), 1.3, .92, (9.4, y - .02, 1.9), (R90, 0, 0), emit=.25)
    V._retourner(av, -4.4); PC = {n: (-p[0], -4.4 + y - p[1], p[2]) for n, p in P.items()}
    if train: _train(fps, arrive, part)
    return {'quai_g': (-.45, 1.2, 0), 'quai_d': (.55, 1.2, 0), 'porte': (.50, 3.0, 0), 'consigne': PC, 'banc': (5.4, .5, 0), 'devant_consignes': (0, -2.9, 0)}


# ------------------------------------------------------------------------------------------------ nos décors, habillés pour des robots
def _prise(x, y, z, coul, rot=0.0):
    """Prise de courant murale avec son voyant et son câble qui pend."""
    av = {o.name for o in bpy.data.objects}; boite('pr', (-.11, -.05, -.14), (.11, 0, .14), uni(coul, .4), .02); cylindre('pr_c', (0, -.05, -.01), .065, .065, .015, uni('#fff6e4', .4), 24, .004, (0, -1, 0)); [boule('pr_t', (s * .022, -.068, -.01), .009, uni(ENCRE, .4), seg=8) for s in (-1, 1)]; boule('pr_v', (0, -.055, .095), .018, uni('#5aff8a', .2, 0, 2.5), seg=10); return _groupe('prise', av, (x, y, z), rot)


def serviette_poubelle(k, pos, t0, t1, plage, pris=None):
    """La serviette de Monsieur Boulon tombe en planant (t0 → t1), se pose sur le croissant et pend au bord de la poubelle."""
    from physique_toi import tissu_tombe
    px, py = pos[:2]; _effacer('pp_s')
    ob = tissu_tombe('pp_serviette', (px + .01, py + .10, .823), (.40, .31), (uni('#ff8fa8', .85), uni('#fff6ee', .85)), [o for o in bpy.data.objects if o.name.split('.')[0] == 'pp_c'], k.F(t0), k.F(t1), .9, (px, py, .262), retire=k.F(pris) if pris else None)
    k.voir([ob], plage); return ob


def boulangerie(sc):
    """La boulangerie de Monsieur Boulon : mêmes meubles que decor_boulangerie, des boulons au milieu des pains, la poubelle toute propre."""
    import decor_boulangerie as BO
    P = BO.boulangerie(sc); _effacer('titre', 'ardoise', 'neige_v', 'croissant', 'tb', 'tb_p', 'tasse', 'cr_t'); Y, y0 = 4.2, 2.35; ja, fe = uni('#ffc62e', .3, .5), uni('#b4bdd4', .25, .7)
    _effacer('rue_v'); image('rue_ville', VUE, 4.6, 4.6, (3.3, 1.55, 1.75), (R90, 0, -R90), emit=.95)
    image('titre_r', V._affiche('chezboulon', [('CHEZ BOULON', 190, 120)], 1500, 240, '#2f8f86', '#fff0c0', '#ffc62e'), 2.5, .40, (-.65, Y - .44, 3.02), (R90, 0, 0), emit=.3)
    image('ardoise_r', V._affiche('ard_r', [('BOULONS', 150, 130), ('BIEN CUITS', 130, 300), ('CROISSANTS', 140, 560), ('RATÉS', 170, 740)], 900, 900, '#26345e', '#ffe27a'), 1.02, 1.14, (2.29, Y - .075, 2.26), (R90, 0, 0), emit=.25)
    def boulon(x, y, z, r=.05, m=fe, couche=False): cylindre('bl_t', (x, y, z), r, r, r * .7, m, 6, .006); cylindre('bl_v', (x, y, z + r * .7), r * .5, r * .5, r * 1.3, m, 12, .004)
    for i in range(9): boulon(-2.55 + .13 * i, Y - .32, 1.30, .05, ja if i % 3 == 0 else fe)
    cylindre('plat_b', (.28, y0 + .30, 1.04), .24, .20, .03, uni('#fff6e4', .4), 36, .008); [boulon(.28 + .12 * math.cos(a), y0 + .30 + .10 * math.sin(a), 1.07, .055, ja if i % 2 else fe) for i, a in enumerate(np.arange(0, 6.2, 1.05))]; boulon(.28, y0 + .30, 1.09, .065, ja)
    # la poubelle « toute propre », à ta hauteur : le croissant, la serviette pliée
    px, py = 1.95, 2.35; cylindre('pp', (px, py, 0), .20, .25, .78, uni('#5ac8e8', .25), 32, .02); cylindre('pp_b', (px, py, .78), .275, .275, .04, ja, 32, .01); cylindre('pp_i', (px, py, .815), .235, .235, .006, uni('#fff6e4', .5), 32, 0); BO.croissant('pp_c', (px - .02, py - .04, .875), 1.9); boite('pp_s', (px - .21, py + .05, .82), (px + .19, py + .20, .835), uni('#ff8fa8', .8), .004);
    # grille-pain qui sourit sur le comptoir (il s'arrête aussi au « poum poum »)
    gx, gy = -1.35, y0 + .30; boite('gp', (gx - .17, gy - .10, 1.04), (gx + .17, gy + .10, 1.28), uni('#ff7a6a', .25), .05, seg=4); [boite('gp_f', (gx - .11, gy + s * .035 - .012, 1.275), (gx + .11, gy + s * .035 + .012, 1.285), uni(ENCRE, .6), 0) for s in (-1, 1)]; [boule('gp_o', (gx + s * .06, gy - .105, 1.19), .022, uni(ENCRE, .3), (1, .4, 1.2), 12) for s in (-1, 1)]; tuyau('gp_b', [(gx + .05 * math.cos(a), gy - .107, 1.13 + .03 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 9)], .006, uni(ENCRE, .4), 6)
    # le côté clients, vu du comptoir : mur du fond, affiches, table haute
    boite('mur_ar', (-3.4, -4.2, 0), (3.4, -4.0, 3.2), MP.matiere('crepi', '#ffc98a', .8, varie=.08), 0); boite('lam_ar', (-3.4, -4.0, 0), (3.4, -3.97, 1.1), uni('#2f8f86', .5), .004); image('aff_ar', V._affiche('pain', [('LE PAIN', 150, 130), ('ÇA NE SE', 110, 280), ('MANGE PAS', 150, 420)], 900, 560, '#ff7a5a', '#ffffff', '#ffe27a'), 1.6, 1.0, (-1.2, -3.98, 1.95), (R90, 0, math.pi), emit=.25); image('aff_ar2', V._affiche('regarde', [('ON REGARDE', 130, 130), ('ON DIT « MIAM »', 110, 300), ('ON JETTE', 130, 460)], 900, 580, '#8a6af0', '#ffffff', '#ffc62e'), 1.5, .97, (1.1, -3.98, 1.95), (R90, 0, math.pi), emit=.25)
    for x in (-2.55, 2.45): cylindre('th', (x, -3.2, 1.02), .42, .42, .045, uni('#c8803f', .4), 40, .012); cylindre('th_p', (x, -3.2, 0), .05, .05, 1.02, uni('#ffc62e', .3, .5), 18, .004); cylindre('th_b', (x, -3.2, 0), .26, .22, .04, uni(ENCRE, .5), 32, .01); cylindre('th_a', (x, -3.2, 1.065), .13, .11, .02, uni('#fff6e4', .4), 28, .006); [boulon(x + dx, -3.2 + dy, 1.085, .04, ja if dx > 0 else fe) for dx, dy in ((-.05, .02), (.05, -.02))]
    boite('eta_ar', (-.35, -3.98, 1.35), (.35, -3.74, 1.39), uni('#c8803f', .5), .008); tete_robot((-.12, -3.86, 1.39), '#7ed98a', .8)
    for i in range(16): boite('fr_ar', (-3.3 + .42 * i, -3.99, 2.86 + .05 * (i % 2)), (-3.02 + .42 * i, -3.97, 3.08), uni(('#e8203a', '#ffc21e', '#2f9a4a', '#3f8cff', '#fff6e4')[i % 5], .7), .004)
    return dict(P, poubelle=(px, py, .90), grille_pain=(gx, gy, 1.2))


def pile(x, y, z, r=.03, h=.10, coul='#ffc62e', couche=False, a=0.0):
    """Pile électrique : corps noir, bande de couleur, plot de métal. couche=True : allongée, tournée de a."""
    ax = (math.cos(a), math.sin(a), 0) if couche else None; q = (lambda d: (x + d * ax[0], y + d * ax[1], z + r)) if couche else (lambda d: (x, y, z + d))
    cylindre('pi', q(0), r, r, h * .62, uni('#2b3350', .35), 24, .004, ax); cylindre('pi_b', q(h * .62), r, r, h * .34, uni(coul, .3, .3), 24, .004, ax); cylindre('pi_p', q(h * .96), r * .4, r * .4, h * .08, uni('#d8dce8', .25, .8), 14, .002, ax)


def cantine(sc):
    """La cantine : on y mange des piles. Prises au mur avec leur câble, plateaux de piles, bidon d'huile, la ville derrière la baie."""
    P = FAC.cantine(sc, menu=('PILES', 'BIEN SALÉES')); fri = [o.location.copy() for o in bpy.data.objects if o.name.startswith('pl_n')]
    _effacer('ardoise', 'baie_v', 'b_ng', 'af0', 'af1', 'af2', 'carafe', 'carafe_h', *[f'pl_{c}{k}' for c in 'nvpf' for k in range(7)]); Y = min((o.matrix_world @ v.co).y for o in [bpy.data.objects['ard_c']] for v in o.data.vertices)
    def dessin(d, w, h):
        for i in range(4): x = 210 + 160 * i; d.rounded_rectangle([x - 38, 500, x + 38, 610], 14, fill=('#ffc62e', '#ff6fa0', '#5ac8e8', '#7ed98a')[i], outline='#ffffff', width=6); d.rectangle([x - 16, 480, x + 16, 500], fill='#ffffff')
    image('ardoise', V._affiche('menu_r', [('MENU DU JOUR', 100, 85), ('PILES', 210, 245), ('BIEN SALÉES', 118, 405)], 900, 640, '#26345e', '#ffffff', '#ffe27a', dessin), 1.54, 1.10, (-.9, Y - .012, 2.22), (R90, 0, 0), emit=.2)
    image('vue', VUE, 1.9, 1.75, (-2.85, Y + .012, 2.2), (R90, 0, 0), emit=.95)
    for i, (x, l, c, e) in enumerate(((.62, ('5 PILES', 'PAR JOUR'), '#ff9ac0', ENCRE), (1.5, ('MERCI DE', 'DÉBRANCHER'), '#8fe0c8', ENCRE), (2.45, ('SOUPE', "D'HUILE JEUDI"), '#ffe27a', ENCRE))): image(f'af_r{i}', V._affiche(f'cant_r{i}', [(l[0], 88, 160), (l[1], 88, 265)], 420, 420, c, e), .6, .6, (x, Y - .02, 2.25), (R90, 0, 0), emit=.15)
    # piles sur les plateaux, verre d'huile
    for k, (x, y) in enumerate(((-1.25, .62), (-.42, .60), (.92, .62), (1.75, .62), (-1.5, 3.05), (1.1, 3.05), (2.0, 3.05))):
        if k != 3: [pile(x - .05 + .075 * (j - 1), y - .01 + .02 * (j % 2), .79, .024, .085, ('#ffc62e', '#ff6fa0', '#5ac8e8')[(j + k) % 3]) for j in range(3)]
        cylindre('hu', (x + .13, y + .06, .78), .026, .033, .09, uni('#e8a02a', .1, 0, .15), 18, .003); boite('hu_s', (x + .07, y - .11, .78), (x + .16, y - .04, .785), uni('#ffffff', .8), .002)
    cylindre('bid', (.62, .72, .766), .065, .065, .17, uni('#2f9a8a', .3, .3), 28, .008); cylindre('bid_c', (.62, .72, .936), .06, .012, .08, uni('#ffc62e', .3, .4), 24, .004); image('bid_e', V._affiche('huile', [('HUILE', 150, 120)], 480, 240, '#fff6e4', ENCRE), .10, .05, (.62, .650, .85), (R90, 0, 0), emit=.2)
    # rangée de prises : le long de la table, un câble de couleur par convive
    for i, (x, c) in enumerate(((-1.6, '#ff7a6a'), (-.75, '#5ac8e8'), (.72, '#7ed98a'), (1.45, '#c08af0'))):
        cylindre('bo_p', (x, .90, .766), .04, .05, .16, uni('#fff6e4', .4), 20, .006); boite('bo_t', (x - .06, .85, .92), (x + .06, .95, 1.03), uni(c, .35), .018); [boule('bo_o', (x + s * .02, .846, .975), .009, uni(ENCRE, .4), seg=8) for s in (-1, 1)]; boule('bo_v', (x, .848, 1.008), .010, uni('#5aff8a', .2, 0, 2.5), seg=8)
    P['pile'] = (-.42, .60, .79); P['prises'] = [(-1.6, .85, .975), (-.75, .85, .975), (.72, .85, .975), (1.45, .85, .975)]; return P


def _tableau_humains():
    """Le cours : un humain dessiné à la craie par quelqu'un qui n'en a jamais vu."""
    p = FAC._tableau_noir('LES HUMAINS', ('Dorment 8 h, sont fatigués', 'Rient avec les dents'), ''); im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im); c, j = '#f6fff6', '#ffe27a'; d.rectangle([1170, 20, 1670, 600], fill='#1f6a58'); x, y = 1400, 210
    d.ellipse([x - 105, y - 125, x + 105, y + 95], outline=c, width=9); [d.line([x - 60 + 30 * i, y - 118, x - 80 + 40 * i, y - 168], fill=c, width=8) for i in range(5)]
    for s in (-1, 1): d.ellipse([x + s * 42 - 20, y - 48, x + s * 42 + 20, y - 4], outline=c, width=7); d.ellipse([x + s * 42 - 6, y - 32, x + s * 42 + 6, y - 18], fill=c); [d.ellipse([x + s * 46 - 7, y + 8 + 26 * k, x + s * 46 + 7, y + 24 + 26 * k], fill='#9fe0ff') for k in range(2)]
    d.rounded_rectangle([x - 48, y + 38, x + 48, y + 70], 10, outline=c, width=6); [d.line([x - 24 + 24 * i, y + 40, x - 24 + 24 * i, y + 68], fill=c, width=4) for i in range(3)]; d.polygon([(x - 9, y + 22), (x + 9, y + 22), (x, y)], outline=c)
    d.line([x, y + 95, x, y + 250], fill=c, width=10); d.line([x, y + 135, x - 95, y + 190], fill=c, width=9); d.line([x, y + 135, x + 95, y + 105], fill=c, width=9); [d.line([x, y + 250, x + s * 60, y + 345], fill=c, width=9) for s in (-1, 1)]
    for (tx, ty, t), (ax, ay) in (((1175, 350, 'FUITES'), (x - 60, y + 40)), ((1475, 340, 'EXPLOSE'), (x + 16, y + 14)), ((1490, 30, 'MOUSSE'), (x + 60, y - 140))): d.text((tx, ty), t, font=_font(44), fill=j); d.line([tx + (150 if ax > tx + 90 else -8), ty + 20, ax, ay], fill=j, width=6)
    q = f'{FAC.TMP}/tableau_humains.png'; im.save(q); return q


def amphi(sc, objets=True):
    """Le cours « Histoire des humains » : un humain à la craie, la brosse à dents et le mouchoir exposés comme au musée, affiches, robots de l'ancien temps."""
    P = FAC.amphi(sc, titre='LES HUMAINS', sous=('', ''), camembert=''); _effacer('tasse', 'pomme', 'livre0', 'livre1', 'livre2', 'tableau', 'affiche0', 'affiche1', 'aff_b0', 'aff_b1'); YF = 5.0
    image('tableau', _tableau_humains(), 4.2, 1.55, (0, YF - .112, 2.12), (R90, 0, 0), emit=.12)
    os.makedirs(V.TMP, exist_ok=True); im = Image.open(VUE).convert('RGB'); lw, lh = im.size; dw = int(lh * .46)   # par les hautes fenêtres : la ville, un morceau différent à chacune
    for i, o in enumerate([o for o in bpy.data.objects if o.name.split('.')[0] == 'fen_v']):
        q = [o.matrix_world @ v.co for v in o.data.vertices]; x, y, z = max(v.x for v in q), sum(v.y for v in q) / len(q), sum(v.z for v in q) / len(q); x0 = int((lw - dw) * (.12 + .38 * (i % 3))); im.crop((x0, 0, x0 + dw, lh)).save(f'{V.TMP}/vue_am{i}.jpg', quality=92); image(f'vue_am{i}', f'{V.TMP}/vue_am{i}.jpg', 1.18, 2.48, (x + .006, y, z), (R90, 0, R90), emit=1.0)
    for x, n, l, c in ((-3.45, 'pied', [('LE PIED', 90, 90), ('(il y en a 2)', 56, 520)], '#ff7a5a'), (-2.72, 'nez', [('LE NEZ', 90, 90), ('(danger)', 56, 520)], '#3f8cc8')):
        def dessin(d, w, h, n=n):
            if n == 'pied': d.rounded_rectangle([130, 280, 330, 420], 60, fill='#ffd9b0', outline=ENCRE, width=8); d.rounded_rectangle([130, 170, 215, 380], 40, fill='#ffd9b0', outline=ENCRE, width=8); d.rectangle([138, 290, 207, 372], fill='#ffd9b0'); [d.ellipse([300 + 0 * i, 270 + 32 * i, 340, 304 + 32 * i], fill='#ffd9b0', outline=ENCRE, width=6) for i in range(4)]
            else: d.polygon([(235, 160), (330, 400), (150, 400)], fill='#ffd9b0', outline=ENCRE); d.line([(235, 160), (330, 400), (150, 400), (235, 160)], fill=ENCRE, width=8); [d.ellipse([190 + 65 * i, 360, 218 + 65 * i, 386], fill=ENCRE) for i in range(2)]
        boite('afr_c', (x - .31, YF - .04, 1.66), (x + .31, YF - .012, 2.52), uni('#fff6e4', .5), .008); image('afr_' + n, V._affiche('hum_' + n, l, 460, 640, c, '#ffffff', None, dessin), .56, .78, (x, YF - .05, 2.09), (R90, 0, 0), emit=.15)
    if objets:
        z = 1.06; ja, ve = uni('#ffc62e', .3, .5), uni('#e8f8ff', .05, 0, .12)
        for x, n in ((-.80, 'BROSSE'), (.80, 'MOUCHOIR')): cylindre('so', (x, 3.80, z), .19, .17, .09, ja, 32, .01); boite('so_e', (x - .15, 3.555, z), (x + .15, 3.575, z + .085), uni('#fff6e4', .5), .004); image(f'so_{n}', V._affiche('et_' + n, [(n, 110, 75)], 520, 150, '#fff6e4', ENCRE), .28, .080, (x, 3.552, z + .044), (R90, 0, 0), emit=.25)
        b = [boite('brd', (-.80 - .012, 3.79, z + .09), (-.80 + .012, 3.81, z + .36), uni('#ff5a8a', .3), .008), boite('brd_t', (-.80 - .014, 3.788, z + .36), (-.80 + .014, 3.812, z + .46), uni('#ffffff', .4), .006), boite('brd_p', (-.80 - .05, 3.79, z + .37), (-.80 - .012, 3.81, z + .45), uni('#8fe0ff', .7), .004)]; P['brosse'] = b
        boite('mo', (.80 - .09, 3.72, z + .09), (.80 + .09, 3.88, z + .21), uni('#5ac8e8', .5), .012); [boule('mo_p', (.80 + dx, 3.80, z + .22 + dz), r, uni('#ffffff', .9), (1.0, .35, 1.3), 12) for dx, dz, r in ((-.025, 0, .045), (.03, .015, .042), (0, .045, .036))]
        boite('cah_r', (-.12, 3.66, z), (.20, 3.92, z + .03), uni('#8a5ad0', .6), .006); boite('cah_p', (-.105, 3.67, z + .028), (.19, 3.91, z + .034), uni('#fff6e4', .7), .003)
    return P


def _vue_nuit():
    """La vue de la ville, de nuit : même dessin, bleu nuit, fenêtres allumées et lune."""
    p = f'{V.TMP}/vue_nuit.jpg'; os.makedirs(V.TMP, exist_ok=True); im = Image.open(VUE).convert('RGB'); w, h = im.size; a = np.asarray(im, dtype=np.float32) / 255; g = a.mean(2, keepdims=True); a = (a * .45 + g * .55) * np.array([.24, .30, .62]) + np.array([.02, .03, .09]); im = Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')); d = ImageDraw.Draw(im); r = np.random.default_rng(3); e = w / 100
    d.ellipse([w * .74, h * .07, w * .86, h * .07 + w * .12], fill='#fff3c8'); [d.ellipse([x - e * .22, y - e * .22, x + e * .22, y + e * .22], fill='#dfe8ff') for x, y in zip(r.uniform(0, w, 26), r.uniform(0, h * .30, 26))]
    for _ in range(46): x, y = r.uniform(0, w), r.uniform(h * .46, h * .92); d.rounded_rectangle([x, y, x + e * 1.7, y + e * 2.3], e * .3, fill=('#ffd36a', '#ffb84a', '#ffe9a8')[int(r.integers(0, 3))])
    im.save(p, quality=92); return p


def detecteur_fumee(pos, fps, sonne):
    """Détecteur de fumée au plafond ; sonne = [(t0, t1), …] : voyant rouge et lumière qui clignotent."""
    x, y, z = pos; cylindre('df', (x, y, z - .07), .17, .20, .07, uni('#fff6e4', .4), 40, .015); [cylindre('df_f', (x, y, z - .075 - .001 * i), .125 - .03 * i, .125 - .03 * i, .008, uni('#c8ccdc' if i % 2 == 0 else '#fff6e4', .5), 36, 0) for i in range(3)]
    boule('df_v', (x + .10, y - .10, z - .085), .026, uni('#5aff8a', .3, 0, 2), seg=12); a = boule('df_r', (x, y - .02, z - .10), .075, uni('#ff2a3a', .2, 0, 7), (1, 1, .6), 20); l = FAC._lampe('df_l', 0, .4, (1, .10, .10), (x, y - .1, z - .25)); V._voir(a, fps, sonne); l.data.energy = 0; l.data.keyframe_insert('energy', frame=1)
    for t0, t1 in sonne:
        for i in range(int((t1 - t0) * 6)): l.data.energy = 90 if i % 2 == 0 else 8; l.data.keyframe_insert('energy', frame=int((t0 + i / 6) * fps) + 1)
        l.data.energy = 0; l.data.keyframe_insert('energy', frame=int(t1 * fps) + 1)
    return a


def appart_soir(sc, heure='20:00'):
    """L'appartement de Maman, le soir : lampes chaudes, ville allumée par la fenêtre. Sur la table, les trois objets du plan : petits pois, réveil, mouchoirs."""
    P = V.appart_robots(sc, vue=_vue_nuit(), heure=heure); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('tache')]; sc.world.node_tree.nodes['Background'].inputs[1].default_value = .16
    for n, e in (('ap_haut', 78), ('ap_devant', 62), ('ap_cuisine', 34), ('ap_porte', 24)): bpy.data.objects[n].data.energy = e
    _effacer('ar_pp', 'ar_pi', 'ar_ta', 'ar_pe', 'ar_c', 'ar_sc', 'ar_sc2'); z = .762
    ve = uni('#4fae5a', .5); o = boite('tb_pois', (-.17, -.055, 0), (.17, .055, .27), ve, .045, seg=4); o.location = (-.34, 1.18, z); boite('tb_pois_b', (-.51, 1.13, z + .262), (-.17, 1.23, z + .30), uni('#2f8a44', .5), .008); image('tb_pois_e', V._affiche('pois', [('PETITS POIS', 78, 80), ('- 18 °', 100, 190)], 500, 290, '#fff6e4', '#2f8a44', '#ffc62e'), .27, .157, (-.34, 1.122, z + .135), (R90, 0, 0), emit=.3)
    ro, cr = uni('#f0503a', .3, .2), uni('#fffdf2', .5, 0, .2); c = (.10, 1.16, z + .145); cylindre('tb_rev', (c[0], c[1] + .04, c[2]), .125, .125, .08, ro, 40, .02, (0, -1, 0)); cylindre('tb_rev_f', (c[0], c[1] - .042, c[2]), .102, .102, .008, cr, 40, 0, (0, -1, 0)); [boule('tb_rev_c', (c[0] + s * .085, c[1], c[2] + .125), .052, uni('#ffc62e', .25, .6), (1, .8, .8), 18) for s in (-1, 1)]; [boite('tb_rev_p', (c[0] + s * .07 - .015, c[1] - .02, z), (c[0] + s * .07 + .015, c[1] + .02, z + .045), ro, .006) for s in (-1, 1)]
    for a, l, e in ((2.1, .055, .009), (0, .080, .006)): h = boite('tb_rev_a', (-e, -.004, -.008), (e, .004, l), uni(ENCRE, .5), .002); h.location = (c[0], c[1] - .052, c[2]); h.rotation_euler = (0, a, 0)
    boite('tb_mou', (.36, 1.09, z), (.62, 1.23, z + .115), uni('#5ac8e8', .5), .012); [boule('tb_mou_p', (.49 + dx, 1.16, z + .13 + dz), r, uni('#ffffff', .9), (1, .4, 1.3), 12) for dx, dz, r in ((-.028, 0, .05), (.03, .012, .046), (0, .05, .038))]; P['objets'] = (.10, 1.16, z + .12); return P


def chambre(sc):
    """La chambre du héros, le soir : le lit sous la fenêtre, couette, veilleuse en forme de pile, affiches de robots."""
    import decor_chambre as CH
    P = CH.chambre(sc, 'soir', cabane_=False, porte_ouverte=False); CH.lumiere(sc, 'soir'); _effacer('vue', 'aff0', 'aff1'); Y = 3.1
    image('vue', _vue_nuit(), 1.20, 1.10, (2.02, Y - .015, 1.77), (R90, 0, 0), emit=.95)
    for i, (l, c, e, x, a) in enumerate(((['ROBOT', 'DU MOIS'], '#ff5a6e', '#ffffff', -1.36, -.06), (['BIP', 'BIP', 'BIP'], '#ffc62e', ENCRE, .86, .05))):
        def dessin(d, w, h, i=i):
            if i == 0: d.rounded_rectangle([110, 290, 310, 460], 30, fill='#5ac8e8', outline=ENCRE, width=9); d.rounded_rectangle([140, 325, 280, 425], 16, fill='#ffffff', outline=ENCRE, width=6); [d.ellipse([x_ - 13, 355, x_ + 13, 381], fill=ENCRE) for x_ in (180, 240)]; d.line([210, 290, 210, 250], fill=ENCRE, width=9); d.ellipse([196, 226, 224, 254], fill='#ffc62e', outline=ENCRE, width=6)
        image(f'aff_r{i}', V._affiche(f'ch_r{i}', [(t, 92, 90 + 105 * j) for j, t in enumerate(l)], 420, 560, c, e, None, dessin), .46, .61, (x, Y - .012, 1.62 + .08 * i), (R90, a, 0), emit=.12)
    co, r = uni('#4fb4ff', .9), np.random.default_rng(2); boite('couette', (1.50, .84, .52), (2.82, 2.28, .64), co, .055, seg=4); boite('couette_r', (1.495, 2.14, .60), (2.825, 2.32, .665), uni('#ffffff', .9), .03, seg=4); [boule('co_p', (1.62 + .27 * i, .834, .565), .035, uni('#ffd23a', .8), (1, .2, 1), 12) for i in range(5)]; [cylindre('co_p2', (x, y, .635), .045, .045, .008, uni(('#ffd23a', '#ffffff', '#ff8fa8')[k % 3], .9), 18, 0) for k, (x, y) in enumerate(zip(r.uniform(1.62, 2.72, 16), r.uniform(1.0, 2.05, 16)))]
    # veilleuse : une grosse pile qui sourit
    cylindre('ve', (.62, 2.70, 0), .16, .16, .50, uni('#7ed98a', .4, 0, 1.4), 36, .02); cylindre('ve_h', (.62, 2.70, .50), .07, .07, .07, uni('#ffc62e', .3, .4), 24, .01); [boule('ve_o', (.62 + s * .055, 2.545, .32), .018, uni(ENCRE, .4), seg=10) for s in (-1, 1)]; return P


def couveuse(pos, a=0.0):
    """La couveuse oubliée : berceau de verre sur roulettes, bébé emmailloté au bonnet rouge, clé n° 12 accrochée."""
    av = {o.name for o in bpy.data.objects}; bl, en, ve = uni('#eef2ff', .35), uni('#3a3478', .5), uni('#7cc4f4', .9); boite('cv_s', (-.46, -.27, .56), (.46, .27, .66), bl, .03); [(tuyau('cv_p', [(x, y, .10), (x, y, .56)], .022, en, 8), boule('cv_r', (x, y, .07), .07, en, seg=14)) for x in (-.38, .38) for y in (-.19, .19)]
    boite('cv_m', (-.40, -.22, .66), (.40, .22, .73), uni('#ffffff', .9), .03, seg=4); boule('cv_b', (.02, -.02, .80), .15, ve, (1.75, .85, .72), 24); boule('cv_t', (-.25, -.04, .84), .115, uni('#fff3ec', .6), seg=24); boule('cv_bo', (-.31, -.03, .87), .108, uni('#f0503a', .9), (1, 1.05, 1), 22); boule('cv_po', (-.43, -.03, .92), .038, uni('#ffffff', .9), seg=12); [boule('cv_y', (-.225 + .055 * s, -.150, .845), .011, uni(ENCRE, .4), (1.7, .5, .6), 10) for s in (-1, 1)]; [boule('cv_j', (-.225 + .075 * s, -.140, .815), .018, uni('#ff9a8a', .8), (1, .4, .7), 10) for s in (-1, 1)]
    boule('cv_col', (-.115, -.03, .812), .125, uni('#fff6e4', .9), (.55, 1.12, 1.0), 22); tuyau('cv_so', [(-.245 + .022 * u, -.158, .800 - .010 * (1 - u * u)) for u in np.linspace(-1, 1, 9)], .0045, uni(ENCRE, .4), 6)   # col de la couverture, petit sourire
    for i, (u, v) in enumerate([(-.18, .35), (.05, .75), (.30, .30), (.52, .78), (.72, .40), (.12, .05), (.45, 1.15), (-.05, 1.2)]):   # étoiles (pois blancs) cousues sur la couverture
        b_ = 1.35 * v; boule('cv_et', (.02 + .2625 * u, -.02 - .1275 * math.sqrt(1 - u * u) * math.cos(b_), .80 + .108 * math.sqrt(1 - u * u) * math.sin(b_)), .017, uni('#ffffff', .9), seg=10)
    tuyau('cv_a', [(-.42 + .84 * t, -.24, .68 + .50 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 24)], .012, uni('#8fd8ff', .2, 0, .6), 8); tuyau('cv_a', [(-.42 + .84 * t, .24, .68 + .50 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 24)], .012, uni('#8fd8ff', .2, 0, .6), 8)
    image('cv_n', V._affiche('cv12', [('12', 170, 125)], 250, 250, '#ffc62e', ENCRE), .15, .15, (.30, -.275, .61), (R90, 0, 0), emit=.3); FAC._lampe('cv_l', 9, .3, (1, .82, .5), (0, -.35, 1.35)); g = NT.lier(bpy.data.objects.new('couveuse', None)); g.location = pos; g.rotation_euler.z = a; obs = [o for o in bpy.data.objects if o.name not in av and o is not g]; [setattr(o, 'parent', g) for o in obs if o.parent is None]; return obs


# ------------------------------------------------------------------------------------------------ petits objets animables (chacun rend un repère à déplacer)
def passoire_3d(nom='passoire'):
    """La passoire du héros, debout sur sa tranche (l'axe vers la caméra) : tourner autour de Y = elle roule. Rayon 0,21, centre à l'origine."""
    av = {o.name for o in bpy.data.objects}; m, f = uni('#9aa7bf', .25, .55), uni('#4c5670', .6); cylindre('pa3', (0, .09, 0), .205, .10, .17, m, 44, .02, (0, -1, 0)); tuyau('pa3_b', [(.21 * math.cos(a), .09, .21 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 41)], .014, m, 10)
    for k in (-1, 1): tuyau('pa3_a', [(k * (.21 + .055 * math.sin(math.pi * u)), .09, -.06 + .12 * u) for u in np.linspace(0, 1, 11)], .012, m, 8)
    for r, n in ((.03, 5), (.07, 10)): [boule('pa3_t', (r * math.cos(a), -.082, r * math.sin(a)), .010, f, (1, .25, 1), 10) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    for y, r, n in ((-.045, .127, 14), (.0, .155, 16), (.045, .182, 18)): [boule('pa3_t', (r * math.cos(a), y, r * math.sin(a)), .012, f, (.9, .9, .9), 10) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    return _groupe(nom, av)


def reveil_3d(nom='reveil'):
    """Le gros réveil du héros (rond rouge, cadran blanc, deux cloches), cadran vers la caméra : tourner autour de Y = il roule. Rayon 0,115, centre à l'origine."""
    av = {o.name for o in bpy.data.objects}; r, b, n = uni('#ff4a4a', .3), uni('#fffdf4', .5), uni('#2d2350', .6); ja = uni('#ffc62e', .3, .5)
    cylindre('rv_c', (0, .045, 0), .115, .115, .09, r, 44, .012, (0, -1, 0)); cylindre('rv_f', (0, -.046, 0), .092, .092, .006, b, 44, .001, (0, -1, 0)); [boule('rv_h', (.074 * math.cos(a), -.053, .074 * math.sin(a)), .008, n, (1, .3, 1), 10) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    tuyau('rv_a', [(0, -.055, 0), (0, -.055, .058)], .006, n, 8); tuyau('rv_a', [(0, -.055, 0), (.036, -.055, -.022)], .007, n, 8); boule('rv_h', (0, -.055, 0), .012, n, (1, .4, 1), 12)
    for k in (-1, 1): boule('rv_b', (k * .068, .0, .118), .042, ja, (1, .9, .85), 20); tuyau('rv_p', [(k * .060, 0, -.09), (k * .092, 0, -.138)], .011, n, 8)
    tuyau('rv_n', [(-.05 + .10 * u, 0, .150 + .035 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 11)], .007, n, 8); return _groupe(nom, av)


def melon_3d(nom='melon'):
    """Le chapeau melon de l'inspecteur, posé sur l'origine."""
    av = {o.name for o in bpy.data.objects}; n = uni('#2b2f52', .55); cylindre('me_b', (0, 0, 0), .25, .25, .025, n, 44, .010); boule('me_d', (0, 0, .05), .165, n, (1, 1, .95), 32); cylindre('me_r', (0, 0, .025), .170, .168, .045, uni('#e8203a', .5), 44, .003); return _groupe(nom, av)


def gant_3d(nom='gant'):
    """Un gant noir de robot, à plat, doigts vers +X."""
    av = {o.name for o in bpy.data.objects}; n, d = uni('#4a5078', .6), uni('#363b5c', .6); boule('ga_p', (0, 0, .045), .085, n, (1.1, 1.0, .55), 24)   # paume, trois doigts ronds, pouce, manchette
    for i, y in enumerate((-.055, 0, .055)): o = boule('ga_d', (0, 0, 0), .030, n, (2.3, 1, .95), 20); o.location = (.115, y * 1.15, .045); o.rotation_euler.z = y * 4
    o = boule('ga_d', (0, 0, 0), .028, n, (1.9, 1, .95), 20); o.location = (.02, -.095, .045); o.rotation_euler.z = -.9
    cylindre('ga_m', (-.115, 0, .045), .066, .058, .075, d, 28, .016, (1, 0, 0)); return _groupe(nom, av)


def petits_pois(fps, t0, depart, vers, n=26, ecart=.09, graine=3):
    """Des petits pois gelés qui tombent et roulent : le premier part à t0, puis un toutes les « ecart » secondes. depart (x, y, z) = sous le carton ; vers = (dx, dy) moyen."""
    r = np.random.default_rng(graine); m = [uni(c, .35) for c in ('#5cc85a', '#7ad95a', '#48b060')]; res = []
    for i in range(n):
        t = t0 + (0 if i == 0 else .9 + .30 * min(i - 1, 1) + ecart * i); R = .034; o = boule('pp_r', (0, 0, 0), R, m[i % 3], seg=14); a = math.atan2(vers[1], vers[0]) + (0 if i == 0 else r.uniform(-.9, .9)); l = math.hypot(*vers) * (1 if i == 0 else r.uniform(.35, 1.25)); x, y, z = depart[:3]; zs = depart[3] if len(depart) > 3 else 0; o.scale = (0, 0, 0); f = lambda u: int(u * fps) + 1; o.keyframe_insert('scale', frame=f(t) - 1); o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=f(t))
        for u, d, h in ((0, 0, z), (.22, .05, zs + R), (.32, .10, zs + R + .07), (.42, .16, zs + R), (.9, .55, R), (1.5, .85, R), (2.4, 1.0, R)): o.location = (x + d * l * math.cos(a), y + d * l * math.sin(a), h); o.keyframe_insert('location', frame=f(t + u))
        for fc in [fc for la in o.animation_data.action.layers for fc in la.strips[0].channelbags[0].fcurves]: [setattr(k, 'interpolation', 'CONSTANT' if fc.data_path == 'scale' else 'LINEAR') for k in fc.keyframe_points]
        res.append(o)
    return res


def machine_3d(fps, pos, bascule):
    """La machine à compter posée sur une table : l'écran affiche 2, puis 3 à partir de « bascule »."""
    x, y, z = pos; ja, en = uni('#ffc62e', .35), uni('#2b2470', .5); boite('ma', (x - .19, y - .07, z), (x + .19, y + .07, z + .27), ja, .035, seg=4); boite('ma_e', (x - .145, y - .078, z + .045), (x + .075, y - .06, z + .225), en, .01); [boule('ma_b', (x + .135, y - .072, z + .07 + .065 * i), .021, uni(c, .3, 0, .6), (1, .5, 1), 14) for i, c in enumerate(('#ff5a6e', '#5ad0ff', '#7ed957'))]
    tuyau('ma_a', [(x - .12, y, z + .26), (x - .12, y, z + .36)], .008, en, 6); g = boule('ma_v', (x - .12, y, z + .38), .030, uni('#ff3a4a', .2, 0, 4), seg=16); [boite('ma_p', (x + k * .13 - .025, y - .06, z - .012), (x + k * .13 + .025, y + .06, z + .01), en, .004) for k in (-1, 1)]
    for n, p in (('2', [(0, bascule)]), ('3', [(bascule, 10 ** 4)])): V._voir(image(f'ma_n{n}', V._affiche('mach' + n, [(n, 250, 150)], 330, 270, '#1a1f45', '#ff5a5a'), .205, .168, (x - .035, y - .0795, z + .135), (R90, 0, 0), emit=1.2), fps, p)
    for i in range(8): g.scale = (1.5,) * 3 if i % 2 else (.8,) * 3; g.keyframe_insert('scale', frame=int((bascule - .1 + i * .16) * fps) + 1)
    return x, y, z + .14


def porte_ouverte():
    """La porte d'entrée de l'appartement, grande ouverte sur le palier éclairé."""
    import decor_appart as AP
    p0, p1, ph = AP.PORTE; Y = AP.Y; _effacer('porte', 'porte_p', 'porte_b', 'judas'); im = Image.new('RGB', (400, 1050), '#5a4a9a'); d = ImageDraw.Draw(im)
    for i in range(1050): c = i / 1050; d.line([0, i, 400, i], fill=(int(70 + 175 * c ** 1.4), int(62 + 110 * c ** 1.4), int(140 + 5 * c)))
    d.rectangle([0, 860, 400, 1050], fill='#b8703a'); [d.line([k, 860, 200 + (k - 200) * 1.7, 1050], fill='#94552a', width=4) for k in range(0, 401, 66)]; d.rectangle([0, 838, 400, 862], fill='#fff0d0'); d.ellipse([140, 120, 260, 240], fill='#fff2c0'); d.rectangle([195, 0, 205, 124], fill='#2b2470'); d.rounded_rectangle([40, 420, 130, 838], 8, fill='#e8503a', outline='#2b2470', width=6); d.ellipse([108, 630, 122, 644], fill='#ffc62e')
    im.save(f'{V.TMP}/palier.png'); image('palier', f'{V.TMP}/palier.png', p1 - p0 - .02, ph - .02, ((p0 + p1) / 2, Y - .016, ph / 2), (R90, 0, 0), emit=.9)
    v = uni('#5a9ae8', .5); av = {o.name for o in bpy.data.objects}; boite('pov', (0, -.03, 0), (p1 - p0, .03, ph), v, .01); [boite('pov_p', (.10, -.045, a), (p1 - p0 - .10, .045, b), uni('#4a8ad0', .5), .012) for a, b in ((.14, .92), (1.06, 1.96))]; [boule('pov_b', (p1 - p0 - .07, k * .06, 1.0), .035, uni('#ffc62e', .25, .7), seg=16) for k in (-1, 1)]; _groupe('porte_ouv', av, (p1, Y - .03, 0), math.radians(-94)); FAC._lampe('pal_l', 26, .6, (1, .78, .45), ((p0 + p1) / 2, Y - .5, 1.9)); return ((p0 + p1) / 2, Y - .38, 0)


def lumiere(sc, heure='interieur'):
    if heure == 'interieur': FAC.lumiere(sc)
    elif heure == 'nuit': NT.ciel(sc, 'nuit', force=2.2); vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = 0; FAC._lampe('nu_dev', 60, 6, (.62, .72, 1), (0, -2.0, 3.6), (30, 0, 0))
    else: NT.ciel(sc, 'jour', force=.85); NT.soleil(sc, -38, 40, 4.4, '#ffe0a8', .8); FAC._lampe('ga_app', 170, 6, (1, .94, .84), (0, -1.5, 3.7))


VUES = {
    'garage': (('large', (-1.6, -3.4, 1.7), (.5, 3, 1.5), 22), ('droite', (-1.0, -.6, 1.6), (2.8, 3.8, 1.4), 26), ('gauche', (2.2, -.8, 1.6), (-3.4, 3.2, 1.5), 24), ('face', (.4, 3.6, 1.6), (-.4, -4, 1.4), 24)),
    'gare': (('large', (-2.6, -3.0, 1.7), (1.4, 4.2, 1.6), 24), ('axe', (-7.0, -.6, 1.6), (3, 1.6, 1.6), 24), ('consignes', (.6, .4, 1.6), (0, -4, 1.4), 26), ('loco', (-11.5, .6, 1.4), (-6, 4.4, 1.2), 26), ('haut', (6.5, -3.6, 3.4), (-3, 3, .6), 22)),
    'boulangerie': (('large', (0, -2.6, 1.6), (0, 2.6, 1.4), 24), ('poubelle', (1.2, 1.2, 1.5), (1.95, 2.35, .8), 32), ('clients', (-.8, 3.6, 1.6), (0, -2, 1.3), 24)),
    'cantine': (('large', (0, -2.6, 1.7), (0, 3, 1.3), 24), ('biais', (-2.4, .4, 1.6), (1.6, 4, 1.2), 26)),
    'appart_soir': (('large', (2.6, -1.1, 2.2), (-.3, 2.0, 1.1), 26), ('objets', (.45, .42, 1.16), (.08, 1.16, .88), 32)), 'chambre': (('large', (-.9, -1.9, 1.7), (1.2, 2.2, 1.0), 24), ('lit', (1.2, -1.0, 1.35), (1.9, 1.2, .95), 28)),
    'amphi': (('large', (.5, -1.0, 2.4), (0, 4.6, 1.6), 26), ('prof', (.4, 2.3, 1.6), (.1, 4.6, 1.6), 28), ('salle', (.3, 4.3, 1.9), (0, -3, 1.5), 24)),
}

if __name__ == '__main__':
    import sys
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; q, out = sys.argv[1:3]; nuit = q == 'gare_nuit'; q = 'gare' if nuit else q
    if q == 'gare': gare(sc, nuit=nuit, ouvertes=(11, 13) if nuit else (), heures=((0, '23:50' if nuit else '8:12'),)); lumiere(sc, 'nuit' if nuit else 'jour')
    elif q in ('appart_soir', 'chambre'): globals()[q](sc)
    else: globals()[q](sc); lumiere(sc)
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1920, 1080; r.resolution_percentage = int(sys.argv[3]) if len(sys.argv) > 3 else 40; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for n, p, v, l in VUES[q]:
        k = bpy.data.cameras.new(n); k.lens = l; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/{sys.argv[1]}_{n}.jpg'; bpy.ops.render.render(write_still=True)
