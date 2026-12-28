"""La cuisine de Maman (28/12), faite pour le vertical (9:16), Shorts ET longues :

    import decor_cuisine_famille as CF
    P = CF.cuisine(sc, moment='jour', cartons=True)    # cartons de déménagement (droits) ; P['droits'], P['renverses'] à cacher / montrer
    P = CF.cuisine(sc, 'soir', mots=[...], photos=[...], heure=(23, 40))   # frigo couvert de mots, photos au mur, horloge
    CF.lumiere(sc, 'jour')
On filme vers +Y : plan de travail et fenêtre à gauche, frigo à droite, table devant (à cacher : P['table']). P['g'], P['c'], P['d'] : debout derrière la table ; P['frigo'] : devant le frigo.
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_banc as BA
import decor_fac as FAC
import matieres_peintes as MP
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import _dehors, boule

TMP = '/tmp/decor_cuisine_famille'; ENCRE = '#2b2470'; R90 = math.pi / 2; X, Y, H = 2.2, 2.7, 2.75


def _garde(im, nom):
    os.makedirs(TMP, exist_ok=True); p = f'{TMP}/{nom}.png'; q = f'{p}.{os.getpid()}.png'; im.save(q); os.replace(q, p); return p


def papier(nom, lignes, pos, larg=.20, coul='#fff3a0', encre=ENCRE, rot=(R90, 0, 0), fmt=(400, 400), tete=None):
    """Mot écrit au feutre : lignes = textes (grossis au maximum) ; tete = bandeau rouge en haut (« DERNIER AVIS »)."""
    w, h = fmt; im = Image.new('RGB', fmt, coul); d = ImageDraw.Draw(im); y0 = 0
    if tete: y0 = int(h * .30); d.rectangle([0, 0, w, y0], fill='#e8203a'); n = 200; n = next(k for k in range(200, 20, -4) if d.textlength(tete, font=_font(k)) < w * .9 and k < y0 * .8); d.text((w / 2, y0 / 2), tete, font=_font(n), fill='#ffffff', anchor='mm')
    pas = (h - y0) / max(1, len(lignes))
    for i, l in enumerate(lignes): n = next((k for k in range(220, 16, -4) if d.textlength(l, font=_font(k)) < w * .88 and k < pas * .82), 18); d.text((w / 2, y0 + pas * (i + .5)), l, font=_font(n), fill=encre, anchor='mm')
    return image(nom, _garde(im, f'{nom}_{abs(hash((tuple(lignes), coul, tete))) % 99999}'), larg, larg * h / w, pos, rot, emit=.12)


def _assiettes(x, y, z, n, c='#ffffff'): return [cylindre('ass', (x, y, z + .018 * i), .085, .125, .016, uni(c if i % 3 else '#8fc4ea', .25), 32, .004) for i in range(n)]


def table(y0=.95, y1=1.62, l=1.5, nappe='#ff8a7a'):
    bo = MP.matiere('planches', '#d8935a', .45, (0, 90, 0)); return [boite('tab', (-l / 2, y0, .70), (l / 2, y1, .755), bo, .02), boite('tab_n', (-l / 2 + .16, y0 - .006, .60), (l / 2 - .16, y1 + .006, .762), uni(nappe, .85), .012)] + [cylindre('tab_p', (s * (l / 2 - .1), y, 0), .035, .045, .70, uni('#a8683a', .6), 14) for s in (-1, 1) for y in (y0 + .09, y1 - .09)]


def cuisine(sc, moment='jour', cartons=False, mots=(), photos=(), heure=(10, 10), mur='#ffd98a', bas='#58b0a0', avec_table=True, vue=None):
    soir = moment != 'jour'; cr, bo, me, inox = uni('#fff6e6', .5), MP.matiere('planches', '#d8935a', .45, (0, 90, 0)), uni(bas, .5), uni('#d4dcec', .22, .5); ro = uni('#ff7a5a', .45)
    boite('sol', (-X, -4, -.1), (X, Y, 0), MP.matiere('damier', '#f2dcc0', sature=.8), 0); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), MP.matiere('crepi', mur, .8, varie=.08), 0); [boite('mur_c', (min(s * X, s * (X + .2)), -4, 0), (max(s * X, s * (X + .2)), Y, H), MP.matiere('crepi', mur, .8, varie=.08), 0) for s in (-1, 1)]; boite('plaf', (-X, -4, H), (X, Y, H + .1), uni('#fff2dc', .9, 0, .04), 0); boite('cor', (-X, Y - .05, H - .09), (X, Y, H), cr, .012)
    # crédence de carreaux, plan de travail, placards, évier
    boite('cred', (-X, Y - .015, .92), (.62, Y, 1.36), uni('#fffaf0', .3), .002); [boite('car', (a + .006, Y - .022, z + .006), (a + .104, Y - .012, z + .104), uni('#ffffff' if (i + j) % 3 else '#a8dcd0', .25), .003) for i, a in enumerate(np.arange(-X, .56, .11)) for j, z in enumerate((.92, 1.03, 1.14, 1.25))]
    boite('pl', (-X, Y - .60, .86), (.62, Y, .92), bo, .015); boite('pl_b', (-X, Y - .56, .08), (.60, Y, .86), me, .01); boite('pl_s', (-X, Y - .50, 0), (.60, Y, .08), uni('#3a3050', .7), 0)
    for i, a in enumerate(np.arange(-X + .02, .55, .55)): boite('po', (a + .02, Y - .585, .12), (a + .53, Y - .555, .64), me, .02); boite('po2', (a + .02, Y - .585, .67), (a + .53, Y - .555, .84), me, .015); tuyau('po_h', [(a + .20, Y - .60, .755), (a + .35, Y - .60, .755)], .010, inox, 8); boule('po_b', (a + (.46 if i % 2 else .09), Y - .60, .55), .018, inox, seg=10)
    boite('ev', (-1.42, Y - .50, .905), (-.84, Y - .12, .925), inox, .01); boite('ev_i', (-1.38, Y - .47, .915), (-.88, Y - .16, .927), uni('#8a94b0', .3, .4), 0); tuyau('rob', [(-1.13, Y - .10, .92), (-1.13, Y - .10, 1.16), (-1.13, Y - .15, 1.21), (-1.13, Y - .24, 1.20), (-1.13, Y - .27, 1.14)], .013, inox, 10)
    boite('pq', (-.42, Y - .52, .915), (.18, Y - .08, .93), uni('#2a2a3a', .2), .008); [cylindre('pq_f', (a, b, .93), .075, .075, .004, uni('#4a4a60', .3), 28) for a, b in ((-.27, Y - .40), (.03, Y - .40), (-.27, Y - .20), (.03, Y - .20))]; cylindre('cas', (-.27, Y - .22, .934), .09, .10, .12, uni('#e8303a', .3, .1), 32, .008); cylindre('cas_c', (-.27, Y - .22, 1.054), .102, .095, .012, uni('#e8303a', .3, .1), 32, .004); boule('cas_b', (-.27, Y - .22, 1.08), .018, uni('#2a2a3a', .4), seg=10)
    [cylindre('bo', (a, Y - .10, .92), .05, .05, h, uni(c, .5), 24, .008) for a, h, c in ((.32, .16, '#ffb84a'), (.44, .13, '#ff8a9a'), (.54, .10, '#8fc4ea'))]
    # fenêtre et rideaux, étagère
    a, b, z0, z1 = -1.62, -.66, 1.42, 2.36; image('vue', vue or (_dehors(f'{TMP}/dehors_{os.getpid()}.png') if soir and not os.makedirs(TMP, exist_ok=True) else FAC._post_it('', '#a9defa', 'ciel')), b - a, z1 - z0, ((a + b) / 2, Y - .012, (z0 + z1) / 2), (R90, 0, 0), emit=.95)
    [boite('fen', p, q, cr, .010) for p, q in (((a - .06, Y - .06, z0 - .06), (a, Y, z1 + .06)), ((b, Y - .06, z0 - .06), (b + .06, Y, z1 + .06)), ((a, Y - .06, z1), (b, Y, z1 + .06)), ((a - .10, Y - .13, z0 - .07), (b + .10, Y, z0)), (((a + b) / 2 - .018, Y - .045, z0), ((a + b) / 2 + .018, Y, z1)), ((a, Y - .045, 1.94), (b, Y, 1.975)))]
    tuyau('tri', [(a - .16, Y - .09, z1 + .10), (b + .16, Y - .09, z1 + .10)], .012, bo, 8); [cylindre('rid', (s_ + .055 * i, Y - .085 - .02 * (i % 2), z0 - .02), .040, .030, z1 - z0 + .10, ro if i % 2 else uni('#ff9a7a', .6), 12) for s_ in (a - .13, b - .10) for i in range(5)]; pot('her', (-.80, Y - .08, z0), .05, .09, ('#4fae5a', '#7fd06a', '#ff7a9a'), 4, '#ffb84a')
    boite('et', (-.42, Y - .22, 1.72), (.52, Y, 1.75), bo, .008); [cylindre('et_b', (-.36 + .15 * i, Y - .11, 1.75), .05, .052, .10, uni(c, .3), 24, .006) for i, c in enumerate(('#e8503a', '#3f8ad8', '#ffc62e', '#4fae7a'))]; _assiettes(.37, Y - .12, 1.75, 5)
    h_, m_ = heure; im = Image.new('RGB', (500, 500), '#fffdf2'); d = ImageDraw.Draw(im); [d.line([250 + r * math.sin(t), 250 - r * math.cos(t), 250 + 226 * math.sin(t), 250 - 226 * math.cos(t)], fill=ENCRE, width=18 if i % 3 == 0 else 9) for i in range(12) for t in [i * math.pi / 6] for r in [178 if i % 3 == 0 else 200]]; [d.line([250, 250, 250 + l * math.sin(t), 250 - l * math.cos(t)], fill=c, width=w) for t, l, w, c in (((h_ % 12 + m_ / 60) * math.pi / 6, 125, 26, ENCRE), (m_ * math.pi / 30, 185, 16, '#e8203a'))]; cylindre('ho', (.05, Y - .01, 2.24), .21, .21, .05, uni('#e8503a', .4), 40, .012, (0, -1, 0)); ho = image('ho_i', _garde(im, f'hor{h_}_{m_}'), .36, .36, (.05, Y - .064, 2.24), (R90, 0, 0), emit=.3, rond=True)
    # frigo rond à droite
    fx, fy = 1.20, Y - .66; fr = uni('#fff3e0', .25, .05); boite('fr', (fx - .42, fy, .06), (fx + .46, Y - .02, 1.92), fr, .07, seg=5); boite('fr_l', (fx - .425, fy - .004, 1.30), (fx + .465, fy + .02, 1.315), uni('#c8b8a8', .5), 0); [boite('fr_h', (fx - .38, fy - .05, z), (fx - .34, fy - .01, z + .26), inox, .015) for z in (1.38, .98)]
    N = []
    for i, (l, c) in enumerate(mots):
        col, lig = i % 3, i // 3; N.append(papier('mot', l, (fx - .16 + .230 * col + .012 * ((i * 7) % 3 - 1), fy - .008 - .001 * (i % 2), 1.72 - .245 * lig), .215, c, rot=(R90, .06 * ((i * 5) % 3 - 1), 0))); boule('aim', (fx - .16 + .230 * col, fy - .014, 1.826 - .245 * lig), .015, uni(('#e8203a', '#3f8ad8', '#ffc62e')[i % 3], .4), (1, .5, 1), 12)
    if not mots: papier('mot', ['COURSES', 'pain', 'lait'], (fx + .08, fy - .008, 1.62), .20, '#fff3a0'); image('des', _garde(_dessin(), 'dessin'), .26, .20, (fx + .10, fy - .008, 1.12), (R90, .04, 0), emit=.12)
    Q = [image(f'ph{i}', p, .34, .34, (.62 - .42 * i, Y - .02, 1.98), (R90, 0, 0), emit=.12) for i, p in enumerate(photos)]
    T = table() if avec_table else []
    dr, re = [], []
    if cartons:
        dr = [q for a in (BA.carton(-.46, 1.24, .76, .50, .40, .30, .06, 'ASSIETTES', True), BA.carton(-1.35, 1.75, 0, .62, .5, .50, .15), BA.carton(-1.32, 1.76, .50, .52, .42, .38, -.12), BA.carton(1.45, 1.35, 0, .62, .5, .54, -.2)) for q in a] + _assiettes(.02, 1.18, .762, 6)
        re = [q for a in (BA.carton(-.95, 1.55, .0, .50, .40, .30, .5, None, True, 1.3), BA.carton(-1.45, 1.85, 0, .62, .5, .50, .15), BA.carton(1.30, 1.30, .28, .52, .42, .38, -.4, None, False, -1.35), BA.carton(1.55, 1.75, 0, .62, .5, .54, -.2)) for q in a]
    avis = papier('avis', ['MAISON', '1ER FÉVRIER'], (.42, 1.10, .768), .30, '#fffdf2', rot=(0, 0, -.12), fmt=(520, 400), tete='DERNIER AVIS') if cartons else None
    # suspension et lumières
    tuyau('su', [(0, 1.3, H), (0, 1.3, 2.38)], .008, uni('#2b3a6a', .5), 6); cylindre('su_a', (0, 1.3, 2.20), .22, .06, .18, ro, 36, .008); boule('su_b', (0, 1.3, 2.21), .07, uni('#fff0c0', .3, 0, 6 if soir else 2.5), seg=16)
    k, w = (.80, (1, .82, .56)) if soir else (1.0, (1, .95, .86)); FAC._lampe('cf_h', 34 * k, 1.6, w, (0, 1.0, H - .12)); FAC._lampe('cf_d', 62 * k, 2.8, (1, .94, .85), (-.8, -2.6, 2.3), (62, 0, -13)); FAC._lampe('cf_f', 24, .9, (.62, .72, 1) if soir else (1, .92, .74), ((a + b) / 2, Y - .3, 1.95), (90, 0, 180))
    return {'g': (-.48, 1.80, 0), 'c': (0, 1.80, 0), 'd': (.48, 1.80, 0), 'frigo': (.66, 1.45, 0), 'dg': (-.48, 1.15, 0), 'dd': (.48, 1.15, 0), 'table': T, 'droits': dr, 'renverses': re, 'mots': N, 'photos': Q, 'horloge': ho, 'avis': avis}


def _dessin():
    im = Image.new('RGB', (520, 400), '#fffdf4'); d = ImageDraw.Draw(im); BA.dino(d, 170, 210, 130); [(d.ellipse([a - 36, 90, a + 36, 162], fill='#ffe0c0', outline=ENCRE, width=7), d.line([a, 162, a, 270], fill=c, width=26), d.line([a, 270, a - 26, 340], fill=ENCRE, width=9), d.line([a, 270, a + 26, 340], fill=ENCRE, width=9)) for a, c in ((340, '#2f9e4a'), (440, '#7a3fb8'))]; return im


def lumiere(sc, moment='jour'): FAC.lumiere(sc, 'jour')


if __name__ == '__main__':   # contrôle : python decor_cuisine_famille.py sortie_dir pct jour|soir
    import sys
    from plans_toi import controle
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; j = sys.argv[3] == 'jour'
    P = cuisine(sc, sys.argv[3], cartons=j, mots=() if j else [(l, c) for l, c in ((['C’EST', 'LÉO'], '#fff3a0'), (['TON', 'FILS'], '#ffb8d0'), (['NE CRIE', 'PAS'], '#b8e8ff'), (['IL VIT', 'ICI'], '#c8f0b0'), (['EMBRASSE', 'LE'], '#fff3a0'), (['IL A PEUR'], '#ffb8d0'))], heure=(10, 10) if j else (23, 50)); lumiere(sc)
    for o in P['renverses']: o.hide_render = True
    controle(sc, sys.argv[1], int(sys.argv[2]), [('a_large', (0, -1.7, 1.55), (0, 2.4, 1.35), 23), ('b_table', (.05, .10, 1.45), (.0, 1.5, .95), 24), ('c_frigo', (.75, .55, 1.55), (1.05, 2.4, 1.45), 26)][:3 if j else 3])
