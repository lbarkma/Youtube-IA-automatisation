"""Trois décors pour les histoires de chien (24/12), Shorts ET longues :

    import decor_chien as DC
    P = DC.entree(sc, nom='BISCUIT')      # l'entrée de l'appartement : porte d'entrée au fond, panier et gamelle au nom du chien, manteaux, laisse
    P = DC.parc(sc)                       # le parc en fin d'après-midi : allée, bancs, étang, arbres, ville au loin
    P = DC.veto(sc)                       # le cabinet de la vétérinaire : table, balance, affiches, vitrine
    DC.lumiere(sc, 'entree'|'parc'|'veto')
Chaque fonction rend les places debout ('g', 'c', 'd') et celle du chien ('chien'). On filme vers +Y.
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_boulangerie import _panneau
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import _dehors, boule

TMP = '/tmp/decor_chien'; ENCRE = '#2b2470'; R90 = math.pi / 2


def _patte(d, x, y, k, c):
    d.ellipse([x - k, y - k * .7, x + k, y + k * .9], fill=c)
    for a in (-1.05, -.36, .36, 1.05): u, v = x + 1.45 * k * math.sin(a), y - .35 * k - 1.15 * k * math.cos(a); d.ellipse([u - .42 * k, v - .5 * k, u + .42 * k, v + .5 * k], fill=c)


def _affiche(nom, fond, dessin, titre=None, w=520, h=680, encre=ENCRE):
    os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (w, h), fond); d = ImageDraw.Draw(im); dessin(d, w, h)
    if titre: d.text((w / 2, h * .88), titre, font=_font(84 if len(titre) < 9 else 60), fill=encre, anchor='mm')
    p = f'{TMP}/{nom}.png'; im.save(p); return p


def _bonshommes(d, w, h):
    for x, c, k in ((w * .34, '#2f9e4a', 1.0), (w * .66, '#ffc21e', .70)):
        y = h * .92; e = dict(fill=ENCRE, width=9); b = y - 120 * k; d.line([x, b, x - 34 * k, y], **e); d.line([x, b, x + 34 * k, y], **e); d.rectangle([x - 38 * k, b - 110 * k, x + 38 * k, b], fill=c, outline=ENCRE, width=8)
        d.ellipse([x - 58 * k, b - 220 * k, x + 58 * k, b - 104 * k], fill='#ffffff', outline=ENCRE, width=8); [d.ellipse([x + q * 22 * k - 6, b - 176 * k, x + q * 22 * k + 6, b - 162 * k], fill=ENCRE) for q in (-1, 1)]; d.arc([x - 28 * k, b - 168 * k, x + 28 * k, b - 124 * k], 20, 160, fill='#e8203a', width=8)
    d.line([w * .40, h * .60, w * .62, h * .70], fill=ENCRE, width=9); d.ellipse([w * .06, h * .06, w * .20, h * .23], fill='#ffc62e', outline=ENCRE, width=6)


def _tete_chien(d, x, y, k, poil='#e39a4a', ore='#a85f28'):
    e = dict(outline=ENCRE, width=max(3, int(k * .08)))
    for s in (-1, 1): d.ellipse([x + s * k * .95 - k * .34, y - k * .75, x + s * k * .95 + k * .34, y + k * .55], fill=ore, **e)
    d.ellipse([x - k, y - k * .92, x + k, y + k * .92], fill=poil, **e); d.ellipse([x - k * .5, y + k * .05, x + k * .5, y + k * .62], fill='#fff0d8', **e); d.ellipse([x - k * .2, y, x + k * .2, y + k * .26], fill='#3a2450')
    for s in (-1, 1): d.ellipse([x + s * k * .4 - k * .12, y - k * .42, x + s * k * .4 + k * .12, y - k * .08], fill='#3a2468')


def entree(sc, nom='BISCUIT', ouverte=False):
    """nom=None : la même entrée sans rien pour le chien. ouverte=True : la porte est ouverte sur la rue enneigée, le soir."""
    X, Y, H = 2.3, 2.7, 2.8; os.makedirs(TMP, exist_ok=True); cr = uni('#fbf3e6', .55); bo = MP.matiere('planches', '#b8743a', .45, (0, 90, 0)); mur = MP.matiere('crepi', '#8fcfb4', .8, varie=.10); lam = MP.matiere('planches', '#fff0d4', .42, (0, 90, 0)); fo = uni('#3a2f7a', .5)
    boite('sol', (-X, -4, -.1), (X, Y, 0), MP.matiere('planches', '#d09a5c', .7), 0); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mur, 0); [boite('mur_c', (s * X - .1, -4, 0), (s * X + .1, Y, H), mur, 0) for s in (-1, 1)]; boite('plaf', (-X, -4, H), (X, Y, H + .1), uni('#ffeacc', .9), 0)
    boite('lambris', (-X, Y - .03, 0), (X, Y, .92), lam, .004); boite('cimaise', (-X, Y - .06, .92), (X, Y, .99), cr, .012); boite('corn', (-X, Y - .06, H - .12), (X, Y, H), cr, .015)
    # la porte d'entrée, au milieu : imposte vitrée (nuit dehors), judas, fente à courrier
    a, b = -.52, .52; [boite('porte_c', p, q, cr, .015) for p, q in (((a - .12, Y - .10, 0), (a, Y, 2.52)), ((b, Y - .10, 0), (b + .12, Y, 2.52)), ((a - .12, Y - .10, 2.42), (b + .12, Y, 2.54)))]
    boite('porte', (a, Y - .05, .02), (b, Y, 2.05), uni('#e8503a', .45), .012); [boite('porte_p', (x0, Y - .068, z0), (x1, Y - .045, z1), uni('#ff7a5a', .45), .014) for x0, x1 in ((a + .10, -.05), (.05, b - .10)) for z0, z1 in ((.18, .86), (1.14, 1.88))]
    boite('imposte', (a, Y - .02, 2.12), (b, Y - .01, 2.42), uni('#2f3f9a', .3, 0, .9), 0); [boite('imp_m', (x - .015, Y - .05, 2.10), (x + .015, Y, 2.44), cr, .004) for x in (-.18, .18)]; boite('imp_b', (a, Y - .06, 2.05), (b, Y, 2.12), cr, .01)
    or_ = uni('#ffc62e', .25, .7, .1); boule('poignee', (.41, Y - .12, 1.02), .045, or_); cylindre('poig_r', (.41, Y - .05, 1.02), .055, .055, .02, or_, 24, .003, (0, -1, 0)); cylindre('judas', (0, Y - .05, 1.52), .03, .03, .02, or_, 20, .003, (0, -1, 0)); boite('courrier', (-.16, Y - .085, .98), (.16, Y - .06, 1.06), or_, .008)
    # paillasson et tapis
    boite('tapis', (-.85, .35, 0), (.85, 1.75, .012), uni('#4f63d0', .95), .005); boite('tapis_i', (-.75, .45, .012), (.75, 1.65, .016), uni('#ffd98a', .95), .003); boite('tapis_j', (-.62, .58, .016), (.62, 1.52, .020), uni('#4f63d0', .95), .003)
    image('paill', _panneau(['BIENVENUE'], 'paillasson', '#b87a3a', '#3a2450', 1000, 460, 170), .95, .44, (0, Y - .34, .012), (0, 0, 0))
    # à gauche : porte-manteau, manteaux, bottes ; à droite : panier, gamelle, étagère, laisse accrochée
    boite('pat', (-1.98, Y - .06, 1.70), (-.86, Y - .03, 1.84), bo, .012)
    for x, c, l in ((-1.80, '#2f9e4a', .80), (-1.42, '#ffc62e', .95), (-1.04, '#3f7ac8', .70)):
        boule('pat_b', (x, Y - .12, 1.76), .035, or_); m = uni(c, .85); cylindre('mant', (x, Y - .13, 1.70 - l), .165, .115, l, m, 28, .05); boule('epaule', (x, Y - .13, 1.67), .5, m, (.27, .20, .16), 22); boule('col', (x, Y - .17, 1.72), .5, m, (.17, .16, .10), 18)
        for s in (-1, 1): tuyau('manche', [(x + s * .11, Y - .14, 1.66), (x + s * .165, Y - .15, 1.50), (x + s * .175, Y - .15, 1.68 - l * .74)], .045, m, 12); cylindre('poignet', (x + s * .175, Y - .15, 1.65 - l * .74), .05, .05, .04, cr, 16, .005)
        [boule('bouton', (x, Y - .275 - .012 * i, 1.52 - .16 * i), .016, or_, seg=10) for i in range(3)]
    boite('banc', (-2.0, Y - .42, .34), (-.84, Y - .06, .40), bo, .012); [boite('banc_p', (x, y, 0), (x + .06, y + .06, .34), bo, .006) for x in (-1.96, -.94) for y in (Y - .40, Y - .16)]
    for x, c in ((-1.78, '#e8203a'), (-1.36, '#4a4468')): [(boite('botte', (x + s * .08 - .055, Y - .34, 0), (x + s * .08 + .055, Y - .10, .10), uni(c, .4), .03), boite('botte_t', (x + s * .08 - .05, Y - .20, .06), (x + s * .08 + .05, Y - .10, .30), uni(c, .4), .03)) for s in (-1, 1)]
    if nom:
        cylindre('panier', (1.42, 1.95, 0), .44, .50, .17, uni('#8a5ad0', .9), 40, .05); cylindre('panier_i', (1.42, 1.95, .10), .37, .40, .08, uni('#ffe3b8', .95), 40, .03); boule('os', (1.30, 1.80, .22), .05, uni('#fff8ea', .6), (2.2, .8, .8)); [boule('os_b', (1.30 + s * .11, 1.80 + t * .035, .22), .045, uni('#fff8ea', .6)) for s in (-1, 1) for t in (-1, 1)]
        image('panier_n', _panneau([nom], 'panier', '#fff6e4', ENCRE, 900, 240, 170), .46, .123, (1.42, 1.425, .115), (math.radians(80), 0, 0), emit=.15); cylindre('gam', (.80, 2.18, 0), .16, .13, .08, uni('#e8203a', .35), 32, .01); cylindre('gam_i', (.80, 2.18, .07), .11, .115, .015, uni('#8a5230', .9), 32)
    boite('etag', (.86, Y - .22, 1.62), (2.02, Y - .02, 1.67), bo, .01); pot('plante', (1.86, Y - .13, 1.67), .08, .13, ('#58ae50', '#3f8f2c', '#8fd06a'), 3, '#fbf0dc')
    if nom: boite('croq', (.94, Y - .19, 1.67), (1.16, Y - .06, 1.98), uni('#ffb02e', .6), .01)
    if nom: image('croq_i', _affiche('croq', '#ffb02e', lambda d, w, h: _tete_chien(d, w / 2, h * .42, w * .27), 'CROQ'), .20, .27, (1.05, Y - .195, 1.82), (R90, 0, 0), emit=.12)
    boule('balle', (1.42, Y - .13, 1.74), .07, uni('#b8e03a', .8))
    if nom:
        image('photo', _affiche('photo', '#bfe6ff', lambda d, w, h: (d.rectangle([0, h * .7, w, h], fill='#7fce6a'), _tete_chien(d, w * .5, h * .52, w * .26)), None, 600, 480), .56, .45, (1.44, Y - .03, 2.12), (R90, 0, 0), emit=.12); boite('photo_c', (1.12, Y - .025, 1.86), (1.76, Y - .005, 2.38), bo, .012)
        boule('laisse_c', (.72, Y - .06, 1.62), .03, or_); tuyau('laisse', [(.72 + .10 * math.sin(6.283 * u), Y - .05, 1.62 - .42 * (1 - math.cos(6.283 * u)) / 2 - (.20 * u)) for u in np.linspace(0, 1, 30)], .012, uni('#e8203a', .6), 8)
    else:   # dessin d'enfant encadré : le grand frère et la petite sœur, main dans la main
        image('photo', _affiche('dessin_famille', '#fff8ea', _bonshommes, None, 600, 480), .56, .45, (1.44, Y - .03, 2.12), (R90, 0, 0), emit=.12); boite('photo_c', (1.12, Y - .025, 1.86), (1.76, Y - .005, 2.38), bo, .012)
    if ouverte:
        im = Image.open(_dehors(TMP + '/dehors.png')).convert('RGB').crop((330, 0, 945, 1200)); d = ImageDraw.Draw(im); d.polygon([(235, 1200), (270, 960), (345, 960), (430, 1200)], fill='#b9c2ee')   # l'allée du jardin dans la neige
        d.rectangle([470, 640, 484, 1010], fill='#3a3478'); d.ellipse([452, 590, 502, 650], fill='#ffe08a', outline=ENCRE, width=6); Image.blend(im, Image.new('RGB', im.size, '#5a5fc0'), .22).save(TMP + '/rue.png')
        image('dehors', TMP + '/rue.png', 1.04, 2.03, (0, Y - .068, 1.035), (R90, 0, 0), emit=.55)
        g = NT.lier(bpy.data.objects.new('gond', None)); g.location = (a, Y - .05, 0); bpy.context.view_layer.update()
        for o in [o for o in bpy.data.objects if o.name.split('.')[0] in ('porte', 'porte_p', 'poignee', 'poig_r', 'judas', 'courrier')]: o.parent = g; o.matrix_parent_inverse = g.matrix_world.inverted()
        g.rotation_euler.z = -math.radians(84); FAC._lampe('en_dehors', 9, 1.0, (.72, .82, 1), (0, Y - .5, 2.3), (40, 0, 0))
    # plafonnier
    cylindre('plaf_f', (0, 1.0, H - .30), .008, .008, .3, uni(ENCRE), 8); boule('plaf_a', (0, 1.0, H - .40), .15, uni('#fff0c0', .4, 0, 3), seg=24)
    FAC._lampe('en_haut', 78, 2.0, (1, .88, .68), (0, .8, H - .1)); FAC._lampe('en_dev', 88, 2.6, (1, .94, .86), (-.8, -2.6, 2.4), (58, 0, -12))
    return {'g': (-.55, 1.15, 0), 'c': (0, 1.25, 0), 'd': (.60, 1.15, 0), 'chien': (0, 1.45, .02), 'panier': (1.42, 1.72, .10), 'porte': (0, 2.35, 0)}


def parc(sc, duree=30):
    gaz = MP.matiere('herbe'); gr = MP.matiere('gravier', '#f4dcae', .34, relief=.5); os.makedirs(TMP, exist_ok=True)
    boite('sol', (-40, -12, -.4), (40, 40, 0), gaz, 0); al = lambda x, y: np.abs(x - .10 - .9 * np.sin((y - 1.0) * .16)) < 1.18   # l'allée serpente vers le fond
    ys = np.linspace(-6, 26, 70); V = []; [V.extend([(.10 + .9 * math.sin((y - 1) * .16) - 1.2 - .06 * math.sin(y * 5), y, .012), (.10 + .9 * math.sin((y - 1) * .16) + 1.2 + .06 * math.sin(y * 4), y, .012)]) for y in ys]
    me = bpy.data.meshes.new('allee'); me.from_pydata(V, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(ys) - 1)]); me.materials.append(gr); NT.lier(bpy.data.objects.new('allee', me))
    # étang au fond à gauche, avec son bord de pierres
    cylindre('etang', (-4.6, 10.5, .015), 2.6, 2.6, .01, uni('#4fb4e8', .08, .1, .12), 60); r = np.random.default_rng(3)
    for a in np.linspace(0, 6.283, 34)[:-1]: boule('bord', (-4.6 + 2.7 * math.cos(a), 10.5 + 2.7 * math.sin(a), .04), r.uniform(.16, .24), uni(('#cfc4b4', '#b8ac9c', '#ded4c4')[r.integers(0, 3)], .9), (1.2, .9, .6), 14)
    # bancs, lampadaires, corbeille
    bo = MP.matiere('planches', '#c8743a', .5); fe = uni('#2f4a6a', .4, .4)
    for x, y, rz in ((-2.1, 4.4, .25), (2.5, 7.4, -.3)):
        n = NT.lier(bpy.data.objects.new('banc', None)); q = [boite('banc_l', (-.75, -.20 + .14 * i, .42), (.75, -.09 + .14 * i, .46), bo, .01) for i in range(3)] + [boite('banc_d', (-.75, .22, .58 + .17 * i), (.75, .26, .70 + .17 * i), bo, .01) for i in range(2)] + [boite('banc_p', (s * .62 - .03, -.20, 0), (s * .62 + .03, .24, .42), fe, .01) for s in (-1, 1)] + [boite('banc_m', (s * .62 - .03, .20, .4), (s * .62 + .03, .25, .90), fe, .01) for s in (-1, 1)]
        for o in q: o.parent = n
        n.location = (x, y, 0); n.rotation_euler.z = rz
    for x, y in ((-1.75, 6.4), (2.1, 3.6), (-1.0, 13.5)): cylindre('lp', (x, y, 0), .09, .05, .35, fe, 18); cylindre('lp_t', (x, y, .3), .032, .032, 2.5, fe, 14); boule('lp_a', (x, y, 2.95), .17, uni('#fff0c0', .4, 0, 1.6), seg=20); cylindre('lp_c', (x, y, 3.08), .20, .04, .10, fe, 20)
    cylindre('corb', (2.75, 4.2, 0), .18, .22, .55, uni('#3f9a5a', .6), 24, .01)
    pan = image('panneau', _affiche('chiens', '#3f7ac8', lambda d, w, h: (_tete_chien(d, w / 2, h * .40, w * .26)), 'CHIENS OK', 520, 620, '#ffffff'), .62, .74, (-1.75, 3.05, 1.45), (R90, 0, 0), emit=.2); cylindre('pan_p', (-1.75, 3.08, 0), .03, .03, 1.2, fe, 12)
    # arbres, buissons fleuris, collines et ville
    for i, (x, y, h, s) in enumerate([(-3.6, 6.2, 4.8, 'ete'), (3.9, 5.6, 5.2, 'printemps'), (-6.8, 8.0, 5.6, 'printemps'), (6.6, 9.0, 5.8, 'ete'), (3.2, 12.5, 5.0, 'ete'), (-2.0, 17, 5.6, 'ete'), (8.5, 15, 6.4, 'printemps'), (-9.5, 14, 6.2, 'ete'), (4.8, 19, 6, 'ete')]): NT.arbre(f'ar{i}', (x, y, 0), h, s, i)
    for i, (x, y, q, f) in enumerate([(-2.9, 3.0, .5, ['#f58ab0', '#ffd0dc', '#e8608c']), (3.2, 2.6, .55, None), (-3.6, 4.7, .6, None), (3.4, 9.0, .7, ['#b9a0f0', '#d8c8ff', '#9478e0']), (-2.6, 8.2, .6, ['#ffd23a', '#fff0a0', '#ffb02e']), (5.2, 7.0, .7, None)]): NT.buisson(f'bu{i}', (x, y, 0), q, 'ete', i, f, .3)
    NT.collines((24, 62), 90, 6.5); c = ('#ffb38a', '#ffd9a0', '#a9c8f0', '#f2a0b0', '#c8b0ec')
    for i, x in enumerate(np.linspace(-15, 15, 14)): h = 3.6 + 2.6 * abs(math.sin(i * 2.3)); boite('ville', (x - .95, 30, 0), (x + .95, 32, h), uni(c[i % 5], .8), .03); [boite('vit', (x - .6 + .5 * k - .13, 29.97, z), (x - .6 + .5 * k + .13, 30.0, z + .42), uni('#fff3b0', .4, 0, .8), 0) for k in range(3) for z in np.arange(1.6, h - .5, .85)]
    herbe = lambda x, y: ~al(x, y) & (np.hypot(x + 4.6, y - 10.5) > 2.8); NT.gazon('gazon_a', herbe, (-6, -3.0, 6, 5.0), 52000, graine=1); NT.gazon('gazon_b', herbe, (-9, 5.0, 9, 16), 26000, h=(.08, .17), graine=2)
    q = np.stack([r.uniform(-6, 6, 420), r.uniform(-1.5, 12, 420), np.zeros(420)], 1); q = q[herbe(q[:, 0] * 1.0, q[:, 1])]; am = np.sin(q[:, 0] * 1.7) + np.sin(q[:, 1] * 2.3 + 1) > .1; NT.fleurs('fleurs', q[am][:170], graine=3)
    return {'g': (-.60, 1.35, 0), 'c': (0, 1.5, 0), 'd': (.62, 1.35, 0), 'chien': (.35, 1.20, 0), 'fond_g': (-1.0, 4.6, 0), 'fond_d': (1.45, 5.0, 0)}


def veto(sc):
    X, Y, H = 2.5, 3.0, 2.8; os.makedirs(TMP, exist_ok=True); cr = uni('#ffffff', .5); bo = MP.matiere('planches', '#e0a866', .5); mur = MP.matiere('crepi', '#a9dcf4', .8, varie=.08); tu = uni('#2fb0a0', .5); inox = uni('#d4dcec', .22, .55)
    boite('sol', (-X, -4, -.1), (X, Y, 0), MP.matiere('damier', '#d4ece4', sature=.8), 0); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mur, 0); [boite('mur_c', (s * X - .1, -4, 0), (s * X + .1, Y, H), mur, 0) for s in (-1, 1)]; boite('plaf', (-X, -4, H), (X, Y, H + .1), uni('#f6fbff', .9), 0)
    boite('bande', (-X, Y - .02, .95), (X, Y, 1.07), tu, .004); boite('plinthe', (-X, Y - .03, 0), (X, Y, .12), cr, .01)
    # table d'examen devant, balance dessus à droite
    boite('tab', (-.78, 1.62, .74), (.78, 2.22, .80), inox, .02); boite('tab_t', (-.72, 1.67, .80), (.72, 2.17, .82), tu, .01); cylindre('tab_p', (0, 1.92, .10), .10, .10, .64, inox, 24); boite('tab_b', (-.42, 1.68, 0), (.42, 2.16, .10), inox, .03)
    # meuble à tiroirs, évier, flacons, stéthoscope ; vitrine à croquettes
    boite('meuble', (-2.3, 2.45, 0), (-.95, 2.97, .90), bo, .015); boite('meuble_t', (-2.34, 2.42, .90), (-.91, 2.98, .95), cr, .012); [(boite('tir', (-2.24 + .44 * i, 2.43, .12 + .39 * j), (-1.86 + .44 * i, 2.45, .46 + .39 * j), cr, .012), boule('tir_b', (-2.05 + .44 * i, 2.42, .29 + .39 * j), .02, tu)) for i in range(3) for j in range(2)]
    for i, (x, c, h) in enumerate(((-2.16, '#ff8a5a', .17), (-2.00, '#ffd23a', .13), (-1.86, '#8a5ad0', .20), (-1.70, '#ff5a8a', .14))): cylindre('flac', (x, 2.74, .95), .05, .05, h, uni(c, .35), 22, .012); cylindre('flac_b', (x, 2.74, .95 + h), .035, .035, .04, cr, 18, .006)
    boite('gants', (-1.50, 2.66, .95), (-1.22, 2.84, 1.07), uni('#4fb4ff', .6), .01); boule('gant', (-1.36, 2.75, 1.09), .05, cr, (1.3, .8, .9))
    boite('vit', (1.05, 2.62, 0), (2.3, 2.97, 1.95), cr, .015); [boite('vit_e', (1.12, 2.58, z), (2.23, 2.64, z + .03), bo, .006) for z in (.42, .92, 1.42)]; boite('vit_f', (1.12, 2.61, .10), (2.23, 2.625, 1.88), uni('#e6f4ff', .6), 0); r = np.random.default_rng(5)
    for z in (.45, .95, 1.45):
        x = 1.18
        while x < 2.10: w, h = r.uniform(.12, .20), r.uniform(.22, .36); boite('sac', (x, 2.50, z), (x + w, 2.60, z + h), uni(('#ff5a6e', '#ffc62e', '#4fae52', '#3f8cff', '#ff8a3a')[r.integers(0, 5)], .6), .015); x += w + .03
    # affiches : la croix et la patte, le chien en forme, le chat ; horloge
    image('croix', _affiche('croix', '#2fb0a0', lambda d, w, h: (d.rounded_rectangle([w * .36, h * .10, w * .64, h * .90], 30, fill='#ffffff'), d.rounded_rectangle([w * .10, h * .36, w * .90, h * .64], 30, fill='#ffffff'), _patte(d, w / 2, h * .53, 58, '#e8503a')), None, 520, 520), .62, .62, (0, Y - .012, 2.12), (R90, 0, 0), emit=.18)
    image('forme', _affiche('forme', '#fff3cf', lambda d, w, h: _tete_chien(d, w / 2, h * .42, w * .27), 'EN FORME !'), .52, .68, (-1.02, Y - .012, 1.92), (R90, -.03, 0), emit=.12)
    image('pattes', _affiche('pattes', '#ffd0dc', lambda d, w, h: [_patte(d, w * x, h * y, 46, '#e8608c') for x, y in ((.3, .25), (.68, .40), (.32, .58), (.70, .74))], None), .42, .55, (-1.82, Y - .012, 1.86), (R90, .03, 0), emit=.12)
    cylindre('horl', (.72, Y - .03, 2.10), .17, .17, .03, cr, 40, .006, (0, -1, 0)); cylindre('horl_b', (.72, Y - .025, 2.10), .19, .19, .02, tu, 40, .004, (0, -1, 0)); [tuyau('aig', [(.72, Y - .07, 2.10), (.72 + l * math.sin(math.radians(g)), Y - .07, 2.10 + l * math.cos(math.radians(g)))], .009, uni(ENCRE), 8) for l, g in ((.08, 172), (.13, 330))]   # 17 h 55
    boite('neon', (-.7, .6, H - .05), (.7, .9, H - .01), uni('#ffffff', .5, 0, 1.4), .01)
    FAC._lampe('ve_haut', 62, 2.6, (.96, .98, 1), (0, 1.0, H - .1)); FAC._lampe('ve_dev', 58, 2.6, (1, .96, .90), (-.8, -2.6, 2.4), (58, 0, -12))
    return {'g': (-.62, 1.25, 0), 'c': (0, 1.3, 0), 'd': (.66, 1.30, 0), 'derriere': (.42, 2.42, 0), 'table': (-.05, 1.90, .82), 'chien': (-.05, 1.90, .82)}


def lumiere(sc, lieu='entree'):
    if lieu != 'parc': return FAC.lumiere(sc)
    NT.ciel(sc, 'jour', force=.95); NT.soleil(sc, -38, 34, 4.2, '#ffd9a0')


if __name__ == '__main__':   # contrôle : python decor_chien.py entree|parc|veto sortie_dir [pct]
    import sys
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; q, out = sys.argv[1:3]; {'entree': entree, 'porte': lambda sc: entree(sc, None, True), 'parc': parc, 'veto': veto}[q](sc); lumiere(sc, 'entree' if q == 'porte' else q)
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[3]) if len(sys.argv) > 3 else 50; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for n, p, v, l in (('large', (.1, -2.2, 1.5), (0, 2.4, 1.25), 23), ('bas', (.25, -.55, .75), (.15, 1.5, .62), 26)):
        k = bpy.data.cameras.new(n); k.lens = l; k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 24; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/{q}_{n}.jpg'; bpy.ops.render.render(write_still=True)
