"""Appartement de famille façon TOI (23/12) : cuisine ouverte + salle à manger + porte d'entrée, en hiver. Fait pour les longues (16:9).

    import decor_appart as AP
    P = AP.appart(sc, fete='19 ANS', soir=True)     # fete = banderole d'anniversaire (None : un jour normal)
    AP.lumiere(sc)
    # P['devant_g'], P['devant_d'] : devant la table ; P['table'][i] : derrière la table ; P['cuisine'], P['frigo'], P['porte'], P['bocal'] (poisson)

La pièce : x de -4 à 4, mur du fond en y = 3.4, on filme depuis y < 0 (pas de mur devant). De gauche à droite : frigo, plan de
travail, fenêtre, buffet avec le poisson rouge, porte d'entrée et portemanteau. Table au milieu (y de 0,95 à 1,75, plateau à 0,76).
"""
import math
import os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_fete import VIF, ballon
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import _dehors, boule

TMP = '/tmp/decor_appart'
R90 = math.pi / 2
X, Y, H = 4.0, 3.4, 2.75
FEN = (-.75, .95, 1.05, 2.25)      # fenêtre : x0, x1, z0, z1
PORTE = (2.75, 3.62, 2.10)         # porte d'entrée : x0, x1, hauteur
TABLE = (-1.25, 1.25, .95, 1.75, .76)


def _portrait(nom, persos, fond):
    """Photo de famille dessinée : persos = [(x, échelle, vêtement, cheveux, lunettes, moustache)]."""
    os.makedirs(TMP, exist_ok=True); p = f'{TMP}/{nom}.png'; im = Image.new('RGB', (480, 560), fond); d = ImageDraw.Draw(im); encre = '#2b2470'
    for x, s, habit, cheveux, lunettes, moustache in persos:
        y, h = 560, 390 * s
        d.rounded_rectangle([x - 78 * s, y - h * .5, x + 78 * s, y + 40], 34, fill=habit, outline=encre, width=9)
        d.ellipse([x - 90 * s, y - h, x + 90 * s, y - h * .43], fill='#ffffff', outline=encre, width=9)
        d.chord([x - 97 * s, y - h * 1.06, x + 97 * s, y - h * .5], 180, 360, fill=cheveux, outline=encre, width=9)
        for e in (-34 * s, 34 * s):
            d.ellipse([x + e - 9 * s, y - h * .72, x + e + 9 * s, y - h * .63], fill=encre)
            if lunettes: d.ellipse([x + e - 29 * s, y - h * .765, x + e + 29 * s, y - h * .605], outline='#8a4218', width=11)
        if lunettes: d.line([x - 8 * s, y - h * .69, x + 8 * s, y - h * .69], fill='#8a4218', width=11)
        if moustache: d.chord([x - 34 * s, y - h * .615, x + 34 * s, y - h * .50], 180, 360, fill=cheveux, outline=encre, width=5)
        d.arc([x - 26 * s, y - h * .59, x + 26 * s, y - h * .49], 20, 160, fill=encre, width=7)
    im.save(p); return p


def _cadre(nom, img, x, z, w):
    boite(nom, (x - w / 2 - .04, Y - .05, z - w * .583 - .04), (x + w / 2 + .04, Y - .002, z + w * .583 + .04), uni('#8a4e28', .5), .012)
    image(nom + '_i', img, w, w * 1.1667, (x, Y - .056, z), (R90, 0, 0), emit=.3)


def _murs():
    mur, lam = MP.matiere('crepi', '#ffd07a', .7, varie=.07), MP.matiere('planches', '#3f9a90', .45); creme = uni('#fff4de', .5); bois = MP.matiere('planches', '#a8602e', .6, (0, 90, 0))
    boite('sol', (-X - .1, -5, -.1), (X + .1, Y, 0), MP.matiere('planches', '#d08a4e', .9, (0, 0, 90)), 0)
    boite('sol_cuisine', (-X, 1.95, -.05), (-.95, Y, .006), MP.matiere('damier', None, .7), 0)
    boite('plafond', (-X, -2.5, H), (X, Y, H + .1), MP.matiere('crepi', '#fff0d4', .8), 0)
    [boite('poutre', (-X, y, H - .16), (X, y + .16, H + .01), bois, .02) for y in (-1.2, .55, 2.3)]
    x0, x1, z0, z1 = FEN; p0, p1, ph = PORTE
    for a, b in (((-X, 0), (x0, H)), ((x0, 0), (x1, z0)), ((x0, z1), (x1, H)), ((x1, 0), (p0, H)), ((p0, ph), (p1, H)), ((p1, 0), (X, H))):
        boite('mur_f', (a[0], Y, a[1]), (b[0], Y + .2, b[1]), mur, 0)
    for a, b in ((-.95, p0 - .09), (p1 + .09, X - .1)):
        boite('lambris', (a, Y - .035, 0), (b, Y + .01, .92), lam, .006); boite('cimaise', (a, Y - .06, .92), (b, Y + .01, .985), creme, .012)
    for s in (-1, 1):
        boite('mur_c', (s * X - .1, -5, 0), (s * X + .1, Y, H), mur, 0); boite('lambris_c', (s * (X - .1) - .025, -5, 0), (s * (X - .1) + .025, Y, .92), lam, .006); boite('cimaise_c', (s * (X - .1) - .045, -5, .92), (s * (X - .1) + .045, Y, .985), creme, .012)
    boite('corniche', (-X, Y - .07, H - .12), (X, Y + .01, H - .02), creme, .012)


def _jour(p):
    """Vue de jour : ciel bleu, soleil, nuages, collines vertes et maisons du village."""
    if os.path.exists(p): return p
    W = 1200; t = np.linspace(0, 1, W)[:, None, None]; a, b = (np.array(MP.rgb(c)) for c in ('#5fbcf6', '#d8f3ff')); im = Image.fromarray((np.broadcast_to(a + (b - a) * t, (W, W, 3)) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.ellipse([820, 130, 980, 290], fill='#ffe27a')
    for x, y, k in ((250, 250, 1.0), (620, 170, .7), (900, 420, .9), (420, 480, .6)): [d.ellipse([x + q * k - r * k, y - r * k * .8, x + q * k + r * k, y + r * k * .8], fill='#ffffff') for q, r in ((-80, 44), (-20, 66), (50, 56), (105, 38))]
    for y0, h, c in ((690, 60, '#9ad878'), (800, 50, '#74c05a'), (930, 40, '#54a848')): xs = np.arange(0, W + 20, 20); ys = y0 + h * np.sin(xs / (150 + y0 / 8) + y0); d.polygon([(0, W)] + list(zip(xs.tolist(), ys.tolist())) + [(W, W)], fill=c)
    for x, y, k, c in ((250, 850, 90, '#ffb27a'), (560, 800, 74, '#ffe0a0'), (860, 870, 96, '#ff9a8a')): d.rectangle([x, y - k, x + k * 1.5, y], fill=c, outline='#2b2470', width=4); d.polygon([(x - k * .2, y - k), (x + k * 1.7, y - k), (x + k * .75, y - k * 1.7)], fill='#e8503a', outline='#2b2470'); [d.rectangle([x + k * q, y - k * .7, x + k * (q + .32), y - k * .3], fill='#bfeaff', outline='#2b2470', width=3) for q in (.22, .92)]
    os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p); return p


def _fenetre(vue=None, soir=True):
    x0, x1, z0, z1 = FEN; bl = uni('#fff6e4', .5); m = (x0 + x1) / 2
    image('dehors', vue or (_dehors(f'{TMP}/dehors.png') if soir else _jour(f'{TMP}/jour.png')), 3.8, 3.8, (m, Y + 1.7, 1.8), (R90, 0, 0), emit=.8)
    for a, b in (((x0, z0), (x0 + .07, z1)), ((x1 - .07, z0), (x1, z1)), ((x0, z1 - .07), (x1, z1)), ((x0, z0), (x1, z0 + .07)), ((m - .035, z0), (m + .035, z1)), ((x0, 1.80), (x1, 1.84))):
        boite('fen', (a[0], Y - .02, a[1]), (b[0], Y + .07, b[1]), bl, .01)
    boite('appui', (x0 - .1, Y - .2, z0 - .06), (x1 + .1, Y + .02, z0), bl, .015); soir and [boule('neige_app', (x, Y + .13, z0 + .02), .12, uni('#ffffff', .9), (1.3, .6, .5), 14) for x in np.arange(x0 + .1, x1, .2)]
    cylindre('tringle', (x0 - .35, Y - .12, 2.40), .018, .018, x1 - x0 + .7, uni('#c8902e', .3, .7), 14, axe=(1, 0, 0)); tissu = uni('#ff7a5a', .8)
    for s, x in ((1, x0 - .28), (-1, x1 + .28)):
        for i in range(7): cylindre('rideau', (x + s * .068 * i, Y - .13 - .03 * (i % 2), .98), .046, .040, 1.42, tissu, 14)
    pot('basilic', (x0 + .28, Y - .09, z0), .07, .11, ('#58ae50', '#3f8f2c', '#8fd06a'), 2, '#ff9a4a'); pot('fleur', (x1 - .25, Y - .09, z0), .07, .11, ('#ff6fa0', '#ffffff', '#ff9ac0'), 4, '#3f7ac8')


def _cuisine():
    bas, faca, bo, creme, laiton = uni('#e8643a', .5), uni('#ff8a52', .45), MP.matiere('planches', '#c8803f', .4, (0, 90, 0)), uni('#fbf3e6', .5), uni('#ffd23a', .3, .5); x0, x1 = -3.02, -1.02; yb = Y - .62
    g = np.random.default_rng(3); teintes = [uni(c, .25) for c in ('#ffffff', '#eaf6f4', '#d2ecea')]
    [boite('faience', (x + .004, Y - .015, z + .004), (x + .146, Y + .005, z + .146), teintes[g.integers(0, 3)], .008) for x in np.arange(x0, x1 - .02, .15) for z in np.arange(.94, 1.52, .15)]
    boite('meuble', (x0, yb + .05, .08), (x1, Y, .88), bas, .015); boite('plan', (x0 - .02, yb, .88), (x1 + .04, Y, .94), bo, .015); boite('plinthe', (x0, yb + .1, 0), (x1, Y, .08), uni('#2b3a50', .7), 0)
    for i in range(4):
        x = x0 + .25 + .5 * i; boite('facade', (x - .23, yb + .03, .13), (x + .23, yb + .055, .83), faca, .012); boule('poignee', (x + .16, yb + .015, .70), .022, laiton, seg=12)
    boite('evier', (-2.0, yb + .12, .925), (-1.4, Y - .1, .952), uni('#c8d0dc', .25, .8), .01); tuyau('robinet', [(-1.7, Y - .08, .94), (-1.7, Y - .08, 1.26), (-1.7, Y - .14, 1.33), (-1.7, Y - .25, 1.31), (-1.7, Y - .26, 1.22)], .016, uni('#d8dce8', .15, .9))
    cylindre('casserole', (-2.55, Y - .32, .94), .16, .16, .14, uni('#3f7ac8', .35), 32, .01); cylindre('couvercle', (-2.55, Y - .32, 1.08), .165, .15, .02, uni('#5a94e0', .35), 32, .006); boule('bouton', (-2.55, Y - .32, 1.115), .025, laiton, seg=12)
    [cylindre('assiette', (-1.22 + .008 * math.sin(i * 2), Y - .3, .94 + i * .018), .09, .12, .016, uni(('#ffffff', '#ffd9a0', '#bfe4ff')[i % 3], .3), 28, .004) for i in range(6)]
    boite('etagere', (x0 + .1, Y - .24, 1.68), (x1 - .02, Y, 1.72), bo, .01)
    for i, (x, h, c) in enumerate(((-2.75, .20, '#ff5a6e'), (-2.57, .15, '#ffd23a'), (-2.40, .22, '#3f8cff'), (-1.55, .16, '#7ed957'), (-1.38, .20, '#8a5ad0'), (-1.20, .14, '#ff8a5a'))):
        cylindre(f'bocal{i}', (x, Y - .12, 1.72), .062, .062, h, uni(c, .35), 24, .012); cylindre(f'bocal_c{i}', (x, Y - .12, 1.72 + h), .052, .052, .025, creme, 24, .005)
    pot('plante_e', (-1.95, Y - .12, 1.72), .08, .12, ('#58ae50', '#3f8f2c', '#8fd06a'), 5, '#fbf0dc')
    # frigo rond des années 60, avec les dessins de Zoé
    fr = uni('#7fd0c8', .3); boite('frigo', (-3.88, Y - .72, .06), (-3.14, Y - .02, 1.86), fr, .07, seg=5); boite('frigo_j', (-3.87, Y - .728, 1.28), (-3.15, Y - .715, 1.30), uni('#2b7a74', .5), .002)
    for a, b in ((.80, 1.18), (1.36, 1.60)): tuyau('frigo_p', [(-3.22, Y - .73, a), (-3.22, Y - .79, a + .03), (-3.22, Y - .79, b - .03), (-3.22, Y - .73, b)], .014, uni('#e8ecf4', .2, .8))
    os.makedirs(TMP, exist_ok=True)
    for k, (x, z, fond) in enumerate(((-3.62, 1.05, '#fff6c8'), (-3.52, 1.58, '#dff2ff'))):
        im = Image.new('RGB', (300, 240), fond); d = ImageDraw.Draw(im)
        if k: d.ellipse([90, 60, 200, 170], fill='#e0a050', outline='#2b2470', width=8); [d.ellipse([a, 45, a + 46, 105], fill='#a8602e', outline='#2b2470', width=6) for a in (70, 175)]; [d.ellipse([a, 95, a + 12, 110], fill='#2b2470') for a in (122, 158)]; d.ellipse([136, 118, 156, 132], fill='#2b2470')   # Biscuit
        else: d.polygon([(60, 130), (150, 50), (240, 130)], fill='#ff5a6e'); d.rectangle([80, 130, 220, 210], fill='#ffd23a', outline='#2b2470', width=6); d.ellipse([230, 20, 280, 70], fill='#ffb21e')
        p = f'{TMP}/dessin{k}.png'; im.save(p); image(f'dessin{k}', p, .27, .216, (x, Y - .732, z), (R90, (-.06, .08)[k], 0), emit=.35); boule('aimant', (x, Y - .74, z + .09), .02, uni(('#e8203a', '#3f8cff')[k], .3), seg=10)


def _buffet(photos=True):
    """Buffet avec le bocal du poisson rouge ; photos de famille au-dessus (Papi porte les lunettes)."""
    x0, x1 = 1.45, 2.52; bo = MP.matiere('planches', '#b06a38', .45, (0, 90, 0)); laiton = uni('#ffd23a', .3, .5)
    boite('buffet', (x0, Y - .46, .06), (x1, Y - .02, .84), bo, .02); boite('buffet_h', (x0 - .03, Y - .49, .84), (x1 + .03, Y - .01, .885), MP.matiere('planches', '#c88048', .35, (0, 90, 0)), .012)
    for i in range(2): x = x0 + .28 + .52 * i; boite('buffet_p', (x - .23, Y - .475, .14), (x + .23, Y - .455, .77), MP.matiere('planches', '#c88048', .35), .014); boule('buffet_b', (x + (.17 if i == 0 else -.17), Y - .485, .50), .022, laiton, seg=12)
    c = (1.80, Y - .25, .885); r = .17   # bocal : eau, gravier, algue, poisson
    boule('bocal_v', (c[0], c[1], c[2] + r * .86), r, uni('#bfe8ff', .05, 0, .10), (1, 1, .92), 28).visible_shadow = False
    m = bpy.data.materials.get('verre_bocal') or bpy.data.materials.new('verre_bocal'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.55, .85, 1, 1); b.inputs['Alpha'].default_value = .28; b.inputs['Roughness'].default_value = .05
    bpy.data.objects['bocal_v'].data.materials[0] = m
    cylindre('gravier', (c[0], c[1], c[2] + .012), r * .62, r * .80, .035, uni('#ff9ac0', .8), 28, .006); tuyau('algue', [(c[0] + .08, c[1], c[2] + .04), (c[0] + .065, c[1], c[2] + .10), (c[0] + .09, c[1], c[2] + .16), (c[0] + .075, c[1], c[2] + .20)], .008, uni('#3fae5a', .6))
    p = NT.lier(bpy.data.objects.new('poisson', None)); p.location = (c[0] - .02, c[1] - .02, c[2] + .155); orange, encre = uni('#ff6a1e', .4, 0, .3), uni('#2b2470', .5)
    for o in (boule('poi_c', (0, 0, 0), .048, orange, (1.25, .6, .9), 18), boule('poi_q', (.075, 0, .005), .032, orange, (.8, .25, 1.2), 14), boule('poi_o', (-.034, -.024, .012), .011, uni('#ffffff', .3), seg=10), boule('poi_i', (-.038, -.032, .012), .006, encre, seg=8)): o.parent = p
    tuyau('bocal_b', [(c[0] + r * .62 * math.cos(a), c[1] + r * .62 * math.sin(a), c[2] + r * 1.60) for a in np.linspace(0, 2 * math.pi, 29)], .009, uni('#e4f6ff', .1))
    cylindre('lampe_p', (2.28, Y - .24, .885), .07, .03, .20, uni('#3f7ac8', .3), 24, .01); cylindre('lampe_a', (2.28, Y - .24, 1.07), .15, .09, .19, uni('#ffe2a0', .6, 0, 1.3), 24, .004)
    if not photos: return
    _cadre('papi', _portrait('papi', [(240, 1.0, '#4a6ab8', '#e2e2ea', True, True)], '#d6efff'), 1.72, 1.72, .36)
    _cadre('famille', _portrait('famille', [(130, .86, '#a85aa0', '#e2e2ea', False, False), (350, .92, '#f0803a', '#4a2c1a', False, False), (240, .62, '#ffc62e', '#4a2c1a', False, False)], '#ffe9c0'), 2.25, 1.80, .30)


def _porte():
    p0, p1, ph = PORTE; creme, laiton = uni('#fff4de', .5), uni('#ffd23a', .25, .6); v = MP.matiere('planches', '#2f6fb0', .5)
    for a, b in (((p0 - .09, 0), (p0, ph + .09)), ((p1, 0), (p1 + .09, ph + .09)), ((p0 - .09, ph), (p1 + .09, ph + .09))): boite('chambranle', (a[0], Y - .06, a[1]), (b[0], Y + .05, b[1]), creme, .012)
    boite('porte', (p0, Y - .012, 0), (p1, Y + .04, ph), v, .01); [boite('porte_p', (p0 + .10, Y - .03, a), (p1 - .10, Y - .008, b), uni('#4a8ad0', .5), .015) for a, b in ((.14, .92), (1.06, 1.96))]
    boule('porte_b', (p0 + .07, Y - .06, 1.0), .035, laiton, seg=16); cylindre('judas', ((p0 + p1) / 2, Y - .045, 1.52), .018, .018, .02, laiton, 14, 0, (0, 1, 0)); boite('paillasson', (p0 + .02, Y - .62, 0), (p1 - .02, Y - .1, .02), uni('#c8883a', .95), .008)
    # mur de droite : patères, manteaux, écharpe ; plus près de nous, une bibliothèque basse
    xm = X - .1; boite('patere', (xm - .04, 1.75, 1.74), (xm, 3.05, 1.84), MP.matiere('planches', '#8a4e28', .5, (90, 0, 0)), .008)
    for y, c, l in ((1.98, '#3f7ac8', .92), (2.40, '#ffc62e', .66), (2.80, '#e8503a', .98)):
        boule('pat_b', (xm - .08, y, 1.78), .025, laiton, seg=12); boule('mant_e', (xm - .11, y, 1.60), .15, uni(c, .85), (.62, 1.0, .75), 18)
        cylindre('mant_c', (xm - .11, y, 1.62 - l), .19, .125, l, uni(c, .85), 20, .02); [cylindre('mant_m', (xm - .13, y + k * .17, 1.62 - l * .75), .055, .065, l * .70, uni(c, .85), 14, .02) for k in (-1, 1)]; [boule('mant_b', (xm - .27, y, 1.42 - .16 * i), .018, uni('#fff4de', .5), seg=10) for i in range(3)]


def _chaise(x, y, r, col='#3f8cff'):
    c, s = math.cos(r), math.sin(r); Q = lambda a, b: (x + a * c - b * s, y + a * s + b * c); m, bo = uni(col, .5), uni('#8a4e28', .6)
    for n, a, b in (('ass', (-.2, -.2, .43), (.2, .2, .475)), ('dos', (-.2, .165, .62), (.2, .2, .92))): o = boite(n, a, b, m, .02); o.location = (x, y, 0); o.rotation_euler.z = r
    [tuyau('pied', [(*Q(a, b), 0), (*Q(a, b), .92 if b > 0 else .44)], .016, bo) for a in (-.17, .17) for b in (-.17, .18)]


def _table(fete):
    x0, x1, y0, y1, z = TABLE; bo = MP.matiere('planches', '#c07a42', .45, (0, 90, 0)); g = np.random.default_rng(6)
    boite('table', (x0, y0, z - .05), (x1, y1, z), bo, .02); [cylindre('table_p', (x, y, 0), .035, .04, z - .05, uni('#8a4e28', .6), 16, .004) for x in (x0 + .12, x1 - .12) for y in (y0 + .1, y1 - .1)]
    [_chaise(x, y, r, c) for x, y, r, c in ((-1.62, 1.35, R90, '#ffb21e'), (1.62, 1.35, -R90, '#3fae5a'))]
    boite('tapis', (-1.9, .25, 0), (1.9, 2.05, .012), uni('#c8485a', .95), .004); boite('tapis2', (-1.78, .37, .004), (1.78, 1.93, .016), uni('#ffd9a0', .95), .004)
    if not fete:
        cylindre('fruits', (0, 1.4, z), .10, .19, .09, uni('#3f7ac8', .35), 28, .01); [boule('fruit', (g.uniform(-.09, .09), 1.4 + g.uniform(-.09, .09), z + .12), .055, uni(c, .4), seg=16) for c in ('#ff8a1e', '#ff8a1e', '#e8203a', '#7ed957', '#ffd23a')]
        return
    boite('nappe', (x0 - .05, y0 - .05, z), (x1 + .05, y1 + .05, z + .008), uni('#ffffff', .8), .004); boite('chemin', (x0 - .055, 1.2, z + .002), (x1 + .055, 1.5, z + .012), uni('#4fb4ff', .7), .003)
    boite('nappe_b', (x0 - .05, y0 - .056, z - .13), (x1 + .05, y0 - .046, z + .004), uni('#ffffff', .8), .003); [cylindre('feston', (x, y0 - .056, z - .13), .083, .083, .010, uni(('#4fb4ff', '#ffffff')[i % 2], .8), 28, 0, (0, 1, 0)) for i, x in enumerate(np.arange(x0 + .035, x1 + .05, .169))]
    for i, x in enumerate((-.95, -.38, .38, .95)):
        for y in (1.08, 1.62):
            cylindre('ass_f', (x, y, z + .012), .09, .115, .014, uni(VIF[(i + (y > 1.3)) % 6], .4), 28, .004); cylindre('gob_f', (x + .17, y + .03, z + .012), .032, .042, .11, uni(VIF[(i + 3) % 6], .5), 16)
    cylindre('chips_b', (-.66, 1.36, z + .012), .09, .16, .08, uni('#ff5a6e', .4), 28, .01); [boule('chips', (-.66 + g.uniform(-.11, .11), 1.36 + g.uniform(-.11, .11), z + .11 + g.uniform(0, .04)), .042, uni('#ffc95a', .6), (1, .8, .4), 10) for _ in range(16)]
    cylindre('jus', (.62, 1.38, z + .012), .055, .045, .21, uni('#ffa52e', .15), 24, .01); cylindre('jus_c', (.62, 1.38, z + .222), .03, .03, .03, uni('#3fae5a', .4), 18, .004)


def _decorer(texte):
    """Banderole de lettres, fanions et ballons : l'anniversaire se lit dès la première image."""
    os.makedirs(TMP, exist_ok=True); lettres = [c for c in texte]; n = len(lettres); pas = .30; y = Y - .22; fil = uni('#2b2470', .6)
    P = lambda u: (-1.75 + 3.7 * u, y, 2.60 - .16 * 4 * u * (1 - u)); tuyau('fil_l', [P(u) for u in np.linspace(0, 1, 25)], .007, fil, 6)
    for i, c in enumerate(lettres):
        if c == ' ': continue
        x = .52 + (i - (n - 1) / 2) * pas; u = (x + 1.75) / 3.7; q = P(u); im = Image.new('RGBA', (300, 340), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([12, 12, 288, 328], 60, fill=VIF[i % 6], outline='#2b2470', width=14); d.text((150, 172), c, font=_font(230), fill='#ffffff', anchor='mm', stroke_width=10, stroke_fill='#2b2470'); p = f'{TMP}/lettre_{i}_{ord(c)}.png'; im.save(p)
        image(f'lettre{i}', p, .27, .306, (x, y - .012, q[2] - .15), (R90, .05 * (-1) ** i, 0), emit=.4)
    for k, y2 in enumerate((.35, 1.95)):
        Q = lambda u: (-X + .1 + (2 * X - .2) * u, y2, H - .2 - .30 * (1 - abs(((u * 2) % 1) * 2 - 1))); tuyau('fil_f', [Q(u) for u in np.linspace(0, 1, 41)], .007, fil, 6)
        for i in range(1, 26):
            q = Q(i / 26); me = bpy.data.meshes.new('fan'); me.from_pydata([(q[0] - .09, y2, q[2]), (q[0] + .09, y2, q[2]), (q[0], y2, q[2] - .20)], [], [(0, 1, 2)]); me.materials.append(uni(VIF[(i + k) % 6], .6, 0, .15)); NT.lier(bpy.data.objects.new('fan', me))
    for i, (x, y3, z) in enumerate(((-1.55, 2.75, 1.75), (-1.30, 2.85, 2.02), (-1.72, 2.9, 2.12), (1.22, 2.75, 1.70), (1.05, 2.9, 1.98), (1.40, 2.92, 2.08), (-3.4, .9, 2.0), (-3.15, 1.1, 2.3), (3.35, .9, 2.0), (3.12, 1.1, 2.3))): ballon(f'bal{i}', (x, y3, z), VIF[i % 6], .17, z - .8)


def appart(sc, fete=None, soir=True, vue=None, photos=True):
    """vue = image carrée vue par la fenêtre (None : village sous la neige, ou de jour au soleil si soir=False) ; photos=False : mur libre au-dessus du buffet."""
    _murs(); _fenetre(vue, soir); _cuisine(); _buffet(photos); _porte(); _table(fete)
    if fete: _decorer(fete)
    if not fete: tuyau('susp_f', [(0, 1.35, H), (0, 1.35, 2.18)], .008, uni('#2b2470', .5)); cylindre('susp', (0, 1.35, 1.98), .24, .06, .20, uni('#ffb21e', .35, 0, .25), 36, .01); boule('susp_a', (0, 1.35, 1.99), .07, uni('#fff0c0', .3, 0, 5), seg=16)
    L = FAC._lampe; L('ap_haut', 120, 3.4, (1, .90, .74), (0, 1.0, 2.55)); L('ap_devant', 170, 3.6, (1, .95, .87), (-.6, -2.6, 2.6), (54, 0, -8)); L('ap_cuisine', 34, 1.2, (1, .92, .78), (-2.2, 2.4, 2.5)); L('ap_porte', 26, 1.2, (1, .88, .72), (2.9, 2.2, 2.5)); L('ap_fenetre', 26, 1.2, (.66, .78, 1), (.1, Y - .2, 1.7), (-90, 0, 0))
    return {'devant_g': (-.62, .35, 0), 'devant_d': (.62, .30, 0), 'table': [(-.95, 2.12, 0), (-.32, 2.18, 0), (.35, 2.12, 0), (1.0, 2.18, 0)], 'cuisine': (-1.9, 2.35, 0), 'frigo': (-3.3, 2.2, 0), 'porte': (3.0, 2.55, 0), 'bocal': (1.80, Y - .25, 1.03)}


def lumiere(sc): FAC.lumiere(sc)


if __name__ == '__main__':   # contrôle : python decor_appart.py sortie_dir [pct] [fete|jour]
    import sys
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; appart(sc, '19 ANS' if (sys.argv + ['fete'])[3 if len(sys.argv) > 3 else -1] == 'fete' else None); lumiere(sc)
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1920, 1080; r.resolution_percentage = int(sys.argv[2]) if len(sys.argv) > 2 else 50; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for n, p, v, l in (('large', (0, -3.2, 1.6), (0, 1.6, 1.35), 24), ('cuisine', (-.6, -.3, 1.45), (-2.2, 3.0, 1.2), 26), ('entree', (.6, -.3, 1.45), (2.6, 3.0, 1.25), 26), ('table', (.3, -.6, 1.95), (0, 1.4, .8), 28)):
        k = bpy.data.cameras.new(n); k.lens = l; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{sys.argv[1]}/ap_{n}.jpg'; bpy.ops.render.render(write_still=True)
