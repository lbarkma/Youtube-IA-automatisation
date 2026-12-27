"""Salle de classe de lycée (27/12), Shorts ET longues :

    import decor_classe as CL
    P = CL.classe(sc)                  # le jour, pendant le cours : tableau, bureau du prof, tables d'élèves, trente photos de classe au mur
    P = CL.classe(sc, pot=True)        # le soir du pot de départ : nappe, trente gobelets, gâteau, banderole « BONNE RETRAITE »
    CL.papiers([('RETENUE', 'BOURSE'), …], (0, 2.0, .80))   # fiches de retenue, chacune agrafée à un vrai dossier
    CL.lumiere(sc, 'jour' | 'soir')

Le tableau est en +Y, la porte de la classe est au fond, en -Y : on filme le prof vers +Y et les élèves vers -Y.
P['prof'] : derrière son bureau ; P['devant'] : devant le bureau ; P['rangs'][k] : élèves assis (rang 0 = devant) ; P['porte'] : sur le pas de la porte ;
P['photos'] : centre du mur de photos ; P['table'] : milieu du plateau du bureau.
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_boulangerie import _panneau
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot as plante, tuyau, uni
from decor_salon_noel import boule

TMP = '/tmp/decor_classe'; ENCRE = '#2b2470'; R90 = math.pi / 2; X, Y, YB, H = 3.0, 3.6, -4.6, 3.1


def _sauver(im, p): q = f'{p}.{os.getpid()}.png'; im.save(q); os.replace(q, p)   # deux rendus lancés ensemble partagent ce dossier : jamais de fichier à moitié écrit


def _tableau(pot):
    p = f'{TMP}/tableau_{int(pot)}.png'; os.makedirs(TMP, exist_ok=True); W, Ht = 1560, 690; r = np.random.default_rng(6); im = Image.new('RGB', (W, Ht), '#1f6a58'); d = ImageDraw.Draw(im)
    for _ in range(24): x, y = r.integers(-100, W), r.integers(0, Ht); d.line([x, y, x + r.integers(200, 700), y + r.integers(-30, 30)], fill='#2a7864', width=int(r.integers(20, 70)))
    im = im.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(im); c = '#f6fff6'
    if not pot:   # le cours : une figure à gauche, une formule à droite (le prof est devant le milieu)
        d.polygon([(120, 520), (430, 520), (120, 200)], outline=c, width=9); d.rectangle([120, 484, 156, 520], outline=c, width=6); [d.text(q, t, font=_font(64), fill='#ffe27a') for q, t in (((60, 330), 'a'), ((250, 540), 'b'), ((300, 290), 'c'))]
        d.text((1130, 190), 'a² + b² = c²', font=_font(72), fill=c); d.line([1130, 290, 1490, 285], fill='#ff9a8a', width=10); d.text((1130, 340), 'Pour lundi :', font=_font(56), fill='#ffe27a'); d.text((1130, 420), 'ex. 4, 5 et 6', font=_font(54), fill=c)
    _sauver(im, p); return p


def _photo(i):
    """Photo de classe n° i sur 30 : trois rangs d'élèves, le même prof au milieu, dont les cheveux grisonnent d'année en année."""
    p = f'{TMP}/photo{i}.png'; r = np.random.default_rng(50 + i); W, Ht = 300, 220; im = Image.new('RGB', (W, Ht), ('#9fd4f4', '#bfe6c0', '#ffe0a8', '#e4c8f0')[i % 4]); d = ImageDraw.Draw(im); d.rectangle([0, 160, W, Ht], fill=('#7ab86a', '#c8a070', '#8aa8c8')[i % 3])
    def tete(x, y, s, peau, cheveu, haut): d.rounded_rectangle([x - s * 1.05, y + s * .7, x + s * 1.05, y + s * 3.4], int(s * .6), fill=haut, outline=ENCRE, width=2); d.ellipse([x - s, y - s, x + s, y + s], fill=peau, outline=ENCRE, width=2); d.pieslice([x - s, y - s, x + s, y + s], 180, 360, fill=cheveu, outline=ENCRE, width=2); [d.ellipse([x + e * s * .42 - 2, y + 1, x + e * s * .42 + 2, y + 6], fill=ENCRE) for e in (-1, 1)]
    for k, (y, n) in enumerate(((62, 8), (98, 7), (136, 8))):
        for j in range(n):
            x = W * (j + .5) / n + r.uniform(-3, 3)
            if k == 1 and j == 3: continue
            tete(x, y + r.uniform(-3, 3), 13, ('#ffd9b8', '#f0b890', '#a86a40', '#ffe4cc')[r.integers(4)], ('#3a2416', '#c8702a', '#f0c050', '#1f1a24')[r.integers(4)], ('#e8503a', '#3f7ac8', '#ffc21e', '#2f9a4a', '#8a5ad0', '#ffffff')[r.integers(6)])
    g = i / 29; ch = tuple(int(a + (b - a) * g) for a, b in zip((74, 44, 26), (186, 186, 198))); tete(W * .5, 90, 17, '#ffd9b8', ch, '#4a6ab8'); _sauver(im, p); return p


def _feuille(nom, titre, lignes, coul='#ece6d6', entoure=None, w=600, h=820):
    """Papier lisible en gros plan : titre en bandeau, lignes, et une ligne entourée en rouge à la main."""
    p = f'{TMP}/{nom}.png'; os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (w, h), coul); d = ImageDraw.Draw(im); t = 96
    while d.textlength(titre, font=_font(t)) > w - 70: t -= 4
    d.rectangle([0, 0, w, 170], fill='#3f7ac8' if titre != 'RETENUE' else '#e8203a'); d.text((w / 2, 85), titre, font=_font(t), fill='#ffffff', anchor='mm'); y = 250
    for i, l in enumerate(lignes):
        t = 62
        while d.textlength(l, font=_font(t)) > w - 90: t -= 3
        d.text((w / 2, y), l, font=_font(t), fill=ENCRE, anchor='mm')
        if entoure == i: b = d.textlength(l, font=_font(t)) / 2 + 26; [d.arc([w / 2 - b - q, y - 56 - q, w / 2 + b + q, y + 56 + q], 10 * q, 350 + 8 * q, fill='#e8102a', width=9) for q in (0, 7)]
        y += 128
    for q in range(int((h - y) // 46)): d.line([60, y + 46 * q, w - 60 - 90 * (q % 3), y + 46 * q], fill='#a8aec8', width=10)
    _sauver(im, p); return p


def papier(nom, titre, lignes, pos, rot=0.0, larg=.21, entoure=None, coul='#ece6d6'):
    """Une feuille posée à plat, tournée de rot. Renvoie l'objet image."""
    x, y, z = pos; o = image(nom, _feuille(nom, titre, lignes, coul, entoure), larg, larg * 820 / 600, (x, y, z), (0, 0, rot), emit=0); return o


def papiers(L, pos, larg=.20, pas=.235):
    """Retenues agrafées à un dossier : L = [(prénom, dossier), …]. On voit la retenue rouge, et le titre bleu du vrai dossier qui dépasse au-dessus."""
    x, y, z = pos
    for i, (qui, quoi) in enumerate(L):
        u = x + (i - (len(L) - 1) / 2) * pas; r = (-.05, .04, -.03, .06)[i % 4]; papier(f'dos_{i}', quoi, ['aide'], (u + .010, y + .085, z + .002 * i), r, larg); papier(f'ret_{i}', 'RETENUE', [qui], (u, y - .040, z + .012 + .002 * i), r - .03, larg * .96)
        a = boite('agrafe', (-.018, -.003, 0), (.018, .003, .004), uni('#8a90a8', .3, .6), .001); a.location = (u - .088, y + .078, z + .015 + .002 * i)


def gobelet(nom, pos, coul='#e8203a', k=1.0):
    x, y, z = pos; cylindre(nom, (x, y, z), .030 * k, .042 * k, .105 * k, uni(coul, .4), 22, .003); cylindre(nom + '_i', (x, y, z + .1055 * k), .037 * k, .037 * k, .0015, uni('#fff4ea', .6), 22); cylindre(nom + '_b', (x, y, z + .100 * k), .0425 * k, .0435 * k, .008 * k, uni('#ffffff', .4), 22, .002)


def _table_eleve(x, y, k, coul, chaise=True):
    bo, me = MP.matiere('planches', '#e8b070', .45, (0, 90, 0)), uni('#5a6a9a', .4, .5); boite('te', (x - .44, y - .26, .73), (x + .44, y + .26, .765), bo, .012); boite('te_p', (x - .42, y + .20, .20), (x + .42, y + .225, .73), uni(coul, .6), .01); [tuyau('te_j', [(x + a, y + b, 0), (x + a, y + b, .73)], .016, me, 10) for a in (-.40, .40) for b in (-.22, .22)]
    if not chaise: return   # élève assis : sa chaise passerait devant lui
    boite('te_dos', (x - .19, y - .66, .62), (x + .19, y - .63, .92), uni('#ff9a4a', .5), .02); boite('te_ass', (x - .20, y - .64, .42), (x + .20, y - .32, .45), uni('#ff9a4a', .5), .02); [tuyau('te_c', [(x + a, y - .62, 0), (x + a, y - .62, .9)], .012, me, 8) for a in (-.17, .17)]


def classe(sc, pot=False, sans=()):
    """sans = (1,) : enlève les tables du rang 1 (elles cacheraient les élèves du rang 2 quand on les filme de face)."""
    os.makedirs(TMP, exist_ok=True); mur, bas = MP.matiere('crepi', '#ffdf9a', .8, varie=.08), uni('#3fa8a0', .6); bo, cl = MP.matiere('planches', '#c8803f', .45, (0, 90, 0)), uni('#fff6e4', .5); soir = pot; r = np.random.default_rng(8)
    boite('sol', (-X, YB, -.1), (X, Y, 0), MP.matiere('planches', '#c98a52', .8), 0); boite('plaf', (-X, YB, H), (X, Y, H + .1), uni('#fff0d8', .9, 0, .14 if soir else .34), 0); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mur, 0); boite('mur_b', (-X, YB - .2, 0), (X, YB, H), mur, 0); [boite('mur_c', (s * X - .1, YB, 0), (s * X + .1, Y, H), mur, 0) for s in (-1, 1)]
    boite('lam_f', (-X, Y - .03, 0), (X, Y, 1.02), bas, .004); boite('cim_f', (-X, Y - .05, 1.02), (X, Y, 1.08), cl, .01); boite('lam_b', (-X, YB, 0), (X, YB + .03, 1.02), bas, .004); boite('cim_b', (-X, YB, 1.02), (X, YB + .05, 1.08), cl, .01); [boite('lam_c', (s * (X - .1) - .02, YB, 0), (s * (X - .1) + .02, Y, 1.02), bas, .004) for s in (-1, 1)]
    # tableau vert, craies, horloge
    boite('tab_c', (-1.42, Y - .09, 1.22), (1.02, Y - .02, 2.36), bo, .02); image('tableau', _tableau(pot), 2.32, 1.026, (-.2, Y - .102, 1.79), (R90, 0, 0), emit=.12); boite('tab_r', (-1.36, Y - .20, 1.19), (.96, Y - .07, 1.235), bo, .01); [boite('craie', (-1.1 + .16 * i, Y - .16, 1.235), (-1.03 + .16 * i, Y - .145, 1.25), uni(c, .8), .003) for i, c in enumerate(('#ffffff', '#ffe27a', '#ff9a8a'))]
    # trente photos de classe, une par an : 5 colonnes, 6 rangs
    PH = (1.93, Y - .03, 1.86); boite('ph_f', (1.16, Y - .035, 1.16), (2.70, Y - .005, 2.56), uni('#e8a868', .8), .012)
    for i in range(30): c, l = i % 5, i // 5; x, z = 1.93 + (c - 2) * .295, 2.43 - l * .228; boite('ph_c', (x - .132, Y - .055, z - .100), (x + .132, Y - .036, z + .100), cl, .006); image(f'ph{i}', _photo(i), .240, .176, (x, Y - .058, z), (R90, 0, 0), emit=.03)
    # fenêtre à gauche du tableau, plante, globe sur l'armoire basse
    fx0, fx1, fz0, fz1 = -2.72, -1.66, 1.20, 2.62; boite('fen_v', (fx0, Y - .03, fz0), (fx1, Y - .015, fz1), uni('#2f4a9a' if soir else '#bfe4ff', .3, 0, .5 if soir else 1.1), 0); [boite('fen_m', (a, Y - .09, b), (c, Y, e), cl, .012) for a, b, c, e in ((fx0 - .07, fz0 - .07, fx0 + .02, fz1 + .07), (fx1 - .02, fz0 - .07, fx1 + .07, fz1 + .07), (fx0 - .07, fz1 - .02, fx1 + .07, fz1 + .07), (fx0 - .07, fz0 - .07, fx1 + .07, fz0 + .02), ((fx0 + fx1) / 2 - .025, fz0, (fx0 + fx1) / 2 + .025, fz1))]
    if soir: cylindre('lune', (-2.42, Y - .045, 2.30), .11, .11, .01, uni('#fff3c0', .4, 0, 1.6), 30, 0, (0, -1, 0)); [boule('etoile', (a, Y - .04, b), .013, uni('#ffffff', .4, 0, 2.5), seg=8) for a, b in ((-2.60, 2.0), (-2.05, 2.45), (-1.85, 2.15), (-2.0, 1.85))]; [boite('im', (a, Y - .042, fz0), (b, Y - .032, z), uni(c, .8), 0) for a, b, z, c in ((-2.70, -2.36, 1.62, '#1f2f6a'), (-2.12, -1.70, 1.50, '#263a7a'))]; [boite('im_f', (a, Y - .046, b), (a + .06, Y - .043, b + .07), uni('#ffd66a', .4, 0, 2), 0) for a, b in ((-2.62, 1.45), (-2.50, 1.32), (-2.05, 1.32), (-1.88, 1.36))]
    else: [boule('nuage', (-2.35 + a, Y - .04, 2.15 + b), q, uni('#ffffff', .9, 0, .5), (1.2, .1, .8), 14) for a, b, q in ((0, 0, .12), (.13, .03, .10), (-.12, -.01, .08))]; [boule('arbre', (a, Y - .04, 1.26), q, uni(c, .9), (1, .1, 1), 16) for a, q, c in ((-2.55, .24, '#4aa050'), (-2.15, .20, '#6abf4a'), (-1.85, .22, '#4aa050'))]
    boite('arm', (-2.85, Y - .48, 0), (-1.62, Y - .04, .80), uni('#ff9a4a', .5), .015); [boite('arm_p', (-2.80 + .60 * i, Y - .50, .08), (-2.24 + .60 * i, Y - .475, .74), uni('#ffb76a', .5), .012) for i in range(2)]; plante('plante', (-2.62, Y - .26, .80), .11, .17, ('#58ae50', '#3f8f2c', '#8fd06a'), 5, '#fbf0dc')
    cylindre('gl_p', (-1.95, Y - .26, .80), .08, .06, .03, bo, 20, .005); tuyau('gl_a', [(-1.95 + .155 * math.cos(a), Y - .26, 1.02 + .155 * math.sin(a)) for a in np.linspace(-1.5, 1.2, 14)], .008, uni('#d8a030', .3, .7)); boule('globe', (-1.95, Y - .26, 1.02), .135, uni('#4fa4e8', .4)); [boule('gl_t', (-1.95 + a, Y - .26 - .085, 1.02 + b), q, uni('#6abf4a', .7), (1, .75, 1), 12) for a, b, q in ((-.03, .05, .055), (.05, -.03, .050), (-.05, -.05, .035))]
    # bureau du prof
    y0, y1 = 2.05, 2.62; boite('bur', (-1.0, y0 + .04, 0), (1.0, y0 + .08, .76), bo, .015); [boite('bur_c', (s * .98 - .03, y0 + .04, 0), (s * .98 + .03, y1, .76), bo, .015) for s in (-1, 1)]; boite('bur_p', (-1.06, y0, .76), (1.06, y1, .80), MP.matiere('planches', '#e8b070', .45, (0, 90, 0)), .015)
    if pot:   # nappe à festons, trente gobelets rouges bien alignés, gâteau intact, banderole
        na = uni('#f4e6d4', .85); boite('nappe', (-1.09, y0 - .025, .801), (1.09, y1 + .02, .812), na, .004); boite('nappe_f', (-1.09, y0 - .03, .56), (1.09, y0 - .015, .811), na, .004); [cylindre('feston', (-1.0 + .2 * i, y0 - .032, .56), .10, .10, .012, na, 24, 0, (0, 1, 0)) for i in range(11)]; [boule('pois', (-1.0 + .2 * i, y0 - .032, .70), .026, uni(('#ff6fa0', '#ffc21e', '#4fb4ff')[i % 3], .7), (1, .3, 1), 12) for i in range(11)]
        for i in range(30): gobelet(f'gob{i}', (-.95 + .115 * (i % 10), y0 + .09 + .125 * (i // 10), .8125))
        cylindre('gat_a', (.62, y0 + .27, .8125), .20, .20, .012, uni('#e8ecf6', .25, .6), 32, .003); cylindre('gat_1', (.62, y0 + .27, .8245), .165, .165, .10, uni('#fff0d8', .7), 32, .015); cylindre('gat_2', (.62, y0 + .27, .9245), .168, .160, .025, uni('#ff8fb8', .5), 32, .010); [boule('gat_c', (.62 + .13 * math.cos(a), y0 + .27 + .13 * math.sin(a), .957), .022, uni('#e8203a', .3), seg=12) for a in np.arange(0, 6.2, .9)]
        image('band', _panneau(['BONNE RETRAITE'], 'retraite', '#ff5a8a', '#ffffff', 1500, 230, 150), 1.72, .264, (0, Y - .13, 2.68), (R90, -.03, 0), emit=.18); [tuyau('band_f', [(s * .86, Y - .13, 2.68 + s * .026 + .08), (s * 1.10, Y - .10, 2.95)], .006, uni(ENCRE, .6)) for s in (-1, 1)]
        for i, (x, z, c) in enumerate(((1.12, 1.9, '#ffc21e'), (1.30, 2.12, '#4fb4ff'), (-1.36, 1.95, '#ff6fa0'), (-1.52, 2.16, '#7ed957'))): boule('bal', (x, 2.75, z), .15, uni(c, .25), (1, 1, 1.18), 24); tuyau('bal_f', [(x, 2.75, z - .18), (x + .02, 2.72, 1.4), (1.02 if x > 0 else -1.02, 2.6, .82)], .004, uni('#ffffff', .6), 6)
    else:
        for i, c in enumerate(('#e8503a', '#3f7ac8', '#ffc21e')): boite('liv', (-.90 + .012 * i, y0 + .16, .80 + .05 * i), (-.58 + .012 * i, y0 + .40, .846 + .05 * i), uni(c, .6), .008)
        boule('pomme', (-.74, y0 + .28, 1.00), .052, uni('#e8203a', .35)); tuyau('pom_q', [(-.74, y0 + .28, 1.04), (-.73, y0 + .28, 1.08)], .006, bo); cylindre('tasse', (.82, y0 + .26, .80), .04, .045, .10, uni('#ffffff', .4), 20, .005); boite('copies', (.30, y0 + .14, .80), (.54, y0 + .46, .85), uni('#fffdf4', .8), .004)
    # tables d'élèves (rang 0 = devant), allée au milieu
    R = []
    for k, y in enumerate((.10, -1.25, -2.60)):
        R.append([(x, y - .48, -.30) for x in (-2.05, -.95, .95, 2.05)]) 
        if k in sans: continue
        for i, x in enumerate((-2.05, -.95, .95, 2.05)):
            _table_eleve(x, y, k, ('#4fb4a8', '#5cc4ba')[(i + k) % 2], pot or k != 2)
            if not pot: o = boite('cah', (-.11, -.08, 0), (.11, .08, .016), uni(('#e8503a', '#3f7ac8', '#2f9a4a', '#ffc21e', '#8a5ad0')[(i + 2 * k) % 5], .7), .004); o.location = (x + r.uniform(-.12, .12), y + .06, .767); o.rotation_euler.z = r.uniform(-.4, .4)
    # mur du fond : porte vitrée, patères, carte
    dx = 0; boite('p_c', (dx - .56, YB, 0), (dx + .56, YB + .08, 2.22), cl, .015); boite('porte', (dx - .48, YB + .02, 0), (dx + .48, YB + .10, 2.14), uni('#e8703a', .5), .015); boite('p_v', (dx - .26, YB + .09, 1.30), (dx + .26, YB + .115, 1.95), uni('#ffe2a0' if soir else '#cfe9ff', .3, 0, .9), .01); boule('p_p', (dx + .38, YB + .14, 1.05), .035, uni('#d8a030', .3, .7))
    boite('pat', (-2.7, YB + .02, 1.62), (-.95, YB + .06, 1.70), bo, .01)
    for i, c in enumerate(('#e8503a', '#3f7ac8', '#ffc21e', '#8a5ad0')):
        x = -2.5 + .44 * i; boule('pat_b', (x, YB + .09, 1.66), .024, uni('#d8a030', .3, .7), seg=12)
        if not pot: m = uni(c, .85); boite('mant', (x - .15, YB + .09, 1.02), (x + .15, YB + .20, 1.58), m, .05); [tuyau('manche', [(x + e * .13, YB + .15, 1.52), (x + e * .20, YB + .16, 1.32), (x + e * .19, YB + .17, 1.12)], .045, m, 12) for e in (-1, 1)]; boite('zip', (x - .008, YB + .196, 1.04), (x + .008, YB + .206, 1.54), cl, .002); boule('capuche', (x, YB + .15, 1.58), .085, m, (1.2, .7, .8), 16)
    image('carte', _panneau(['ÉCOUTER,', "C'EST DÉJÀ", 'RÉUSSIR'], 'ecouter', '#4fb4ff', '#ffffff', 900, 700, 130), .98, .762, (1.75, YB + .05, 1.80), (R90, 0, math.pi), emit=.12)
    # plafonniers et lampes
    for y in (-2.6, -.4, 1.8): boite('neon', (-.9, y - .09, H - .10), (.9, y + .09, H - .03), uni('#fff4d8', .5, 0, 1.4 if soir else 2.6), .02)
    L = FAC._lampe; c = (1, .84, .60) if soir else (1, .95, .86); q = .66 if soir else .92
    L('cl_prof', 92 * q, 2.2, c, (0, 1.7, 2.95)); L('cl_dev', 105 * q, 3.0, (1, .92, .80), (-.6, -1.6, 2.7), (54, 0, -10)); L('cl_fond', 95 * q, 2.6, c, (0, -2.4, 2.95)); L('cl_ret', 70 * q, 2.4, (1, .92, .80), (.4, 1.2, 2.7), (-54, 0, 8)); L('cl_mur', 26 * q, 1.4, c, (1.5, 2.6, 2.95), (18, 0, 0))
    return {'prof': (0, 2.95, 0), 'devant': (-.45, 1.55, 0), 'rangs': R, 'porte': (0, YB + .55, 0), 'photos': PH, 'table': (0, (y0 + y1) / 2, .8125 if pot else .80)}


def lumiere(sc, heure='jour'): FAC.lumiere(sc)


if __name__ == '__main__':   # contrôle : python decor_classe.py sortie_dir pct jour|soir
    import sys
    from mathutils import Vector
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for q in (sys.argv[3:] == ['soir'],):
        bpy.ops.wm.read_factory_settings(use_empty=True); import decor_maison_campagne as M_; M_._U.clear(); sc = bpy.context.scene; P = classe(sc, q); V = [('large', (0, -1.3, 1.55), (0, 3, 1.45), 24), ('photos', (1.75, 1.75, 1.86), P['photos'], 28), ('fond', (0, 1.4, 1.5), (0, -3, 1.3), 24)]
        if q: papiers([('NADIR', 'STAGE'), ('CHLOÉ', 'CANTINE'), ('HUGO', 'BOURSE')], (0, 1.86, .84)); boite('plq', (-.5, 1.6, .80), (.5, 2.06, .835), uni('#e8b070'), .01); V += [('gob', (-.5, 1.25, 1.25), (-.35, 2.25, .84), 28), ('pap', (0, 1.45, 1.42), (0, 1.86, .84), 28)]
        lumiere(sc); r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[2]); c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
        for n, p, v, l in V:
            ca = bpy.data.objects.new(n, bpy.data.cameras.new(n)); sc.collection.objects.link(ca); ca.location = p; ca.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); ca.data.lens = l; ca.data.sensor_fit = 'HORIZONTAL'; ca.data.sensor_width = 24; sc.camera = ca; r.filepath = f'{out}/{int(q)}_{n}.jpg'; bpy.ops.render.render(write_still=True)
