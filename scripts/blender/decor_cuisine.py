"""Cuisine de Papa, le soir (24/12), pour les Shorts ET les longues : la cuisine de « gravité à minuit » sans ses sangles, avec une grande
fenêtre au fond qui change de saison, une table mise pour deux et une chaise vide.

    import decor_cuisine as DK
    P = DK.cuisine(sc, PH, TMP, saisons=[(1, 'hiver'), (420, 'ete'), (445, 'automne'), (470, 'hiver')])   # (image, saison)
    DK.lumiere(sc)
P['papa'] : pieds du perso assis devant la table ; P['debout'] : debout au même endroit ; P['assiette'], P['assiette2'] : centres des assiettes
(la 2e est devant la chaise vide). La caméra regarde vers +Y, elle peut reculer jusqu'à y = -5 (le mur de devant est enlevé).
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_rue_minuit as DR
from decor_maison_campagne import boite, cylindre, uni
from decor_salon_noel import boule

R90 = math.pi / 2
INUTILE = ('cui_cap_', 'cui_plafond', 'sangle', 'poignee', 'cui_vis', 'calendrier', 'cui_dehors', 'cui_etagere', 'cui_casserole', 'cui_porte', 'cui_montant', 'cui_traverse', 'cui_seuil', 'cui_buisson',
           'cui_mur_y-', 'cui_lambris_ar', 'cui_cimaise_ar', 'cui_table', 'cui_nappe', 'cui_pied', 'cui_assiette', 'cui_chaise', 'cui_chp', 'cui_dos', 'cui_fanion', 'cui_suspension', 'cui_lampe', 'cui_mur_y+a', 'cui_lambris_av', 'cui_cimaise_av', 'cui_tab')


def _vue(p, saison):
    """Vue par la fenêtre : été, automne ou nuit d'hiver, reconnaissable d'un coup d'œil."""
    W, H = 900, 760; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); r = np.random.default_rng(3)
    ciel, loin, pres, feuille = {'ete': (('#4fb8ff', '#bfeaff'), '#7fce6a', '#4fb04a', ('#3fa044', '#57bd52')), 'automne': (('#ffb46a', '#ffe2b0'), '#e0a050', '#c8782a', ('#f08a24', '#e0541e')), 'hiver': (('#16205e', '#3a4aa8'), '#aebcf0', '#e6ecff', ('#e6ecff', '#ffffff'))}[saison]
    a, b = (np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) for c in ciel)
    for y in range(H): d.line([0, y, W, y], fill=tuple(int(v) for v in a + (b - a) * y / H))
    if saison == 'ete': d.ellipse([640, 60, 790, 210], fill='#ffe14a', outline='#2b2470', width=7)
    if saison == 'hiver': d.ellipse([650, 70, 770, 190], fill='#fff3c8', outline='#2b2470', width=7)
    d.ellipse([-300, 470, 620, 1100], fill=loin, outline='#2b2470', width=7); d.ellipse([350, 520, 1300, 1200], fill=pres, outline='#2b2470', width=7)
    if saison == 'hiver':   # le village d'en face, fenêtres allumées
        for x, y, w in ((120, 430, 110), (270, 455, 90)): d.polygon([(x - 14, y), (x + w / 2, y - 70), (x + w + 14, y)], fill='#ffffff', outline='#2b2470', width=6); d.rectangle([x, y, x + w, y + 80], fill='#8a5a6a', outline='#2b2470', width=6); d.rectangle([x + w / 2 - 16, y + 22, x + w / 2 + 16, y + 54], fill='#ffd45a')
    d.rectangle([568, 380, 610, 640], fill='#7a4a2a', outline='#2b2470', width=7)
    for x, y, k in ((590, 270, 130), (500, 345, 90), (680, 350, 95), (590, 380, 100)): d.ellipse([x - k, y - k * .85, x + k, y + k * .85], fill=feuille[0], outline='#2b2470', width=7)
    for x, y, k in ((570, 250, 95), (500, 335, 60), (670, 330, 62), (590, 370, 80)): d.ellipse([x - k, y - k * .8, x + k, y + k * .8], fill=feuille[1])
    if saison == 'automne':
        for _ in range(26): x, y = r.uniform(0, W), r.uniform(200, H); d.ellipse([x, y, x + 26, y + 15], fill=('#e0541e', '#f0a024')[int(x) % 2], outline='#2b2470', width=3)
    if saison == 'hiver':
        for _ in range(90): x, y, k = r.uniform(0, W), r.uniform(0, H), r.uniform(5, 12); d.ellipse([x, y, x + k, y + k], fill='#ffffff')
    im.save(p); return p


def _chaise(nom, x, y, dos, m):
    """dos = +1 : dossier vers le fond ; -1 : dossier vers nous."""
    boite(nom, (x - .23, y - .22, .43), (x + .23, y + .22, .48), m, .015)
    for sx in (-.19, .19):
        for sy in (-.18, .18): boite(nom + '_p', (x + sx - .022, y + sy - .022, 0), (x + sx + .022, y + sy + .022, .43 if sy * dos < 0 else .98), m, .008)
    for z in (.62, .80): boite(nom + '_d', (x - .2, y + dos * .18 - .018, z), (x + .2, y + dos * .18 + .018, z + .11), m, .012)


def cuisine(sc, ph, tmp, saisons=((1, 'hiver'),), carte='MON GRAND'):
    os.makedirs(tmp, exist_ok=True); DR.cuisine(sc, ph, tmp); ox, oy = DR.CUISINE
    for o in [o for o in bpy.data.objects if any(m in o.name for m in INUTILE)]: bpy.data.objects.remove(o, do_unlink=True)
    for o in [o for o in bpy.data.objects if o.parent is None]: o.location.x -= ox; o.location.y -= oy   # la cuisine revient à l'origine
    import matieres_peintes as MP
    mur = MP.matiere('crepi', teinte='#f0b85c', echelle=.6, varie=.14); lam = MP.matiere('planches', teinte='#7fb8c8', echelle=.42); cr = uni('#fbf0dc', .5); bo = MP.matiere('planches', '#b8743a', .5)
    # mur du fond : grande fenêtre (x de -1,15 à ,35), lambris dessous
    X0, X1, Z0, Z1 = -1.20, .40, 1.10, 2.30
    for a, b in (((-3.1, 3.0, 0), (X0, 3.2, 2.8)), ((X1, 3.0, 0), (3.1, 3.2, 2.8)), ((X0, 3.0, 0), (X1, 3.2, Z0)), ((X0, 3.0, Z1), (X1, 3.2, 2.8))): boite('mur_f', a, b, mur, 0)
    boite('lamb', (-2.1, 2.95, 0), (3.0, 3.0, .92), lam, .004); boite('cimaise', (-2.1, 2.92, .92), (3.0, 3.0, .99), cr, .01); boite('plaf', (-3.1, -3.0, 2.8), (3.1, 3.1, 2.92), uni('#fdebcf', .8), 0)
    F = lambda f: f
    for s in {s for _, s in saisons}:
        o = DR.image('vue_' + s, _vue(f'{tmp}/vue_{s}.png', s), 2.4, 2.0, ((X0 + X1) / 2, 3.55, (Z0 + Z1) / 2), (R90, 0, 0), emit=.95 if s != 'hiver' else .8)
        for i, (f, v) in enumerate(saisons): o.hide_render = v != s; o.keyframe_insert('hide_render', frame=F(f))
    for a, b in (((X0 - .09, 2.90, Z0 - .09), (X1 + .09, 3.0, Z0)), ((X0 - .09, 2.90, Z1), (X1 + .09, 3.0, Z1 + .09)), ((X0 - .09, 2.90, Z0), (X0, 3.0, Z1)), ((X1, 2.90, Z0), (X1 + .09, 3.0, Z1)), (((X0 + X1) / 2 - .03, 2.93, Z0), ((X0 + X1) / 2 + .03, 3.0, Z1)), ((X0, 2.93, 1.70), (X1, 3.0, 1.75))): boite('fen', a, b, cr, .012)
    boite('tablette', (X0 - .15, 2.78, Z0 - .13), (X1 + .15, 3.0, Z0 - .08), cr, .012); ri = uni('#e8503a', .8)
    for s, x in ((-1, X0 - .06), (1, X1 + .06)): [cylindre('rideau', (x + s * (-.02 + .06 * i), 2.86 - .025 * (i % 2), .98), .045, .045, 1.52, ri, 14) for i in range(5)]
    cylindre('tringle', (X0 - .42, 2.86, 2.50), .018, .018, X1 - X0 + .84, uni('#8a5230', .5), 14, 0, (1, 0, 0))
    for x, c in ((-.95, '#ff6a8a'), (.18, '#ffc62e')): cylindre('pot', (x, 2.86, Z0 - .08), .055, .075, .11, uni('#d8683a', .7), 20, .006); [boule('pot_f', (x + .05 * math.cos(a), 2.86 + .03 * math.sin(a), Z0 + .11 + .02 * (k % 2)), .045, uni(c if k % 2 else '#4fae52', .6), seg=12) for k, a in enumerate(np.linspace(0, 6, 7))]
    # au mur, à droite : la photo du fils et ses dessins d'enfant
    for k, (x, z, w, h) in enumerate(((.98, 1.86, .46, .56), (1.62, 1.98, .40, .40), (1.62, 1.44, .44, .34))):
        im = Image.new('RGB', (int(w * 700), int(h * 700)), ('#bfe6ff', '#fff3cf', '#ffe0ea')[k]); d = ImageDraw.Draw(im); W, H = im.size; c = W / 2
        if k == 0: d.rounded_rectangle([c - 92, H * .66, c + 92, H + 40], 40, fill='#2f9e4a', outline='#2b2470', width=7); d.ellipse([c - 82, H * .24, c + 82, H * .24 + 158], fill='#ffffff', outline='#2b2470', width=7); d.pieslice([c - 86, H * .22, c + 86, H * .22 + 150], 180, 360, fill='#3a2416', outline='#2b2470', width=7); [d.ellipse([c + s * 32 - 9, H * .46, c + s * 32 + 9, H * .46 + 20], fill='#2b2470') for s in (-1, 1)]; d.arc([c - 34, H * .47, c + 34, H * .59], 20, 160, fill='#2b2470', width=7)
        else:
            for i, (x_, col, g) in enumerate(((c - 62, '#c8643a', 1.0), (c + 52, '#2f9e4a', .72))): d.ellipse([x_ - 30 * g, H * .62 - 150 * g, x_ + 30 * g, H * .62 - 90 * g], outline='#2b2470', width=7, fill='#ffffff'); d.line([x_, H * .62 - 90 * g, x_, H * .62 + 10], fill=col, width=20); d.line([x_, H * .62 + 5, x_ - 24, H * .86], fill='#2b2470', width=8); d.line([x_, H * .62 + 5, x_ + 24, H * .86], fill='#2b2470', width=8)
            d.line([c - 62, H * .50, c + 52, H * .54], fill='#2b2470', width=8)
        im.save(f'{tmp}/cadre_p{k}.png'); boite('cadre', (x - w / 2 - .035, 2.95, z - h / 2 - .035), (x + w / 2 + .035, 2.99, z + h / 2 + .035), bo, .008); DR.image(f'cadre_i{k}', f'{tmp}/cadre_p{k}.png', w, h, (x, 2.94, z), (R90, 0, 0), emit=.25)
    # la table, mise pour deux ; la chaise vide est au bout, tournée vers nous
    tx, ty = .42, .55; boite('tab', (tx - .85, ty - .42, .73), (tx + .85, ty + .42, .78), bo, .015); boite('nappe', (tx - .87, ty - .44, .775), (tx + .87, ty + .44, .785), uni('#fff6e4', .8), .004)
    for i in range(12): boite('nappe_b', (tx - .87 + .145 * i, ty - .455, .64 - .03 * (i % 2)), (tx - .87 + .145 * (i + 1), ty - .44, .785), uni(('#e8503a', '#fff6e4')[i % 2], .8), .003)
    [cylindre('tab_p', (tx + sx, ty + sy, 0), .035, .045, .73, bo, 14, .004) for sx in (-.75, .75) for sy in (-.32, .32)]
    A1, A2 = (tx - .42, ty - .02, .786), (tx + .42, ty - .02, .786)
    for x, y, z in (A1, A2):
        cylindre('ass', (x, y, z), .11, .155, .022, uni('#ffffff', .25), 40, .005); cylindre('ass_b', (x, y, z + .018), .100, .100, .006, uni('#4fa8e8', .3), 40, .002); cylindre('ass_i', (x, y, z + .020), .085, .085, .006, uni('#ffffff', .3), 40, .002)
        for s, l in ((-1, .008), (1, .008)): boite('couv', (x + s * .20 - l, y - .09, z), (x + s * .20 + l, y + .09, z + .01), uni('#c8d2e8', .25, .6), .003)
        cylindre('verre_p', (x + .16, y + .22, z), .035, .03, .01, uni('#dff2ff', .1), 20); cylindre('verre', (x + .16, y + .22, z + .01), .032, .042, .12, uni('#bfe4ff', .08), 20, .003)
    # sur la 2e assiette : une petite carte pliée au nom de celui qu'on attend (option carte='MON GRAND')
    if carte:
        im = Image.new('RGB', (640, 330), '#fffdf4'); d = ImageDraw.Draw(im); d.rectangle([8, 8, 631, 321], outline='#e8503a', width=14)
        from PIL import ImageFont
        f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/fonts/Fredoka-Bold.ttf'), 104); d.text((320, 158), carte, font=f, fill='#2b2470', anchor='mm'); im.save(f'{tmp}/carte.png')
        x, y, z = A2; DR.image('carte', f'{tmp}/carte.png', .215, .111, (x, y - .005, z + .078), (math.radians(62), 0, 0), emit=.12); boite('carte_dos', (x - .107, y + .022, z + .026), (x + .107, y + .028, z + .122), uni('#e8e0cc', .8), .001)
    cylindre('boug', (tx, ty + .10, .786), .05, .06, .03, uni('#e8b030', .3, .5), 24, .004); cylindre('boug_c', (tx, ty + .10, .816), .022, .022, .15, uni('#fff6e4', .5), 18, .004); cylindre('flamme', (tx, ty + .10, .975), .016, .002, .055, uni('#ffb030', .4, 0, 7), 14)
    cylindre('soup', (tx, ty - .16, .786), .12, .15, .12, uni('#4fae8a', .35), 32, .01); cylindre('soup_c', (tx, ty - .16, .906), .155, .06, .05, uni('#4fae8a', .35), 32, .008); boule('soup_b', (tx, ty - .16, .975), .025, uni('#e8b030', .3), seg=14)
    _chaise('chaise_vide', tx + .42, ty + .72, 1, uni('#4a86d8', .5)); _chaise('chaise_papa', -.42, -.50, 1, uni('#e8503a', .5))
    # suspension au-dessus de la table
    cylindre('susp_f', (tx, ty, 2.30), .008, .008, .5, uni('#2b2450', .5), 8); cylindre('susp', (tx, ty, 2.10), .24, .06, .22, uni('#ff8a3a', .5), 32, .006); boule('susp_a', (tx, ty, 2.10), .07, uni('#fff0c0', .3, 0, 6), seg=16)
    return {'papa': (-.42, -.87, .02), 'debout': (-.42, -.87, 0), 'assiette': A1, 'assiette2': A2, 'table': (tx, ty, .79)}


def lumiere(sc, soir=1.0):
    from decor_fac import _lampe
    for n in ('cui_aube', 'cui_appoint'):
        if n in bpy.data.lights: bpy.data.lights[n].energy = 0
    w = bpy.data.worlds.new('cuisine'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (1, .86, .72, 1); b.inputs[1].default_value = .17
    vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = 0
    _lampe('dk_susp', 30 * soir, .3, (1, .74, .42), (.42, .45, 1.98), genre='POINT'); _lampe('dk_haut', 40, 3.2, (1, .84, .66), (0, .2, 2.72)); _lampe('dk_dev', 62, 2.4, (1, .92, .82), (-1.0, -3.4, 2.4), (62, 0, -16)); _lampe('dk_fen', 34, 1.2, (.72, .80, 1), (-.4, 2.7, 1.8), (-90, 0, 0))
