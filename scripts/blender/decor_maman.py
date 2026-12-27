"""La cuisine de Maman et sa vitrine à rêves (27/12), Shorts ET longues :

    import decor_maman as DM
    P = DM.cuisine(sc, heure=(19, 40))         # vitrine bleue à sept niches, une par rêve, table et boîte à biscuits à droite, fenêtre à gauche
    DM.eteint(P, fps, i, t)                    # le rêve i s'éteint d'un coup : il devient gris, sa niche passe dans l'ombre
    DM.allume(P, fps, i, t)                    # il se rallume
    P['papier'] : l'affiche du concours, déchirée, dans la poubelle ; DM.guitare(pos, rot, k) : une guitare à poser ailleurs
    DM.prend(P, fps, i, t)                     # l'objet quitte sa niche, qui reste éclairée et vide ; DM.micro_pied(pos) : micro sur pied
    DM.lumiere(sc)
Rêves : 0 guitare, 1 mer, 2 voyage (globe et avion), 3 pâtisserie, 4 photo, 5 diplôme, 6 micro. On filme vers +Y.
P['c'], P['g'], P['d'] : debout devant la vitrine ; P['poubelle'] : pied de la poubelle.
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import _dehors, boule

TMP = '/tmp/decor_maman'; ENCRE = '#2b2470'; R90 = math.pi / 2; Y = 2.7


def _garde(im, nom):
    os.makedirs(TMP, exist_ok=True); p = f'{TMP}/{nom}.png'; q = f'{p}.{os.getpid()}.png'; im.save(q); os.replace(q, p); return p


def _gris(c):
    """Le même objet oublié : gris bleu, un peu de sa valeur d'origine."""
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5)); v = .3 * r + .59 * g + .11 * b; v = 88 + v * .26; return '#%02x%02x%02x' % (int(v * .94), int(v * .96), int(min(255, v * 1.10)))


def _pivote(L, pos, rot=(0, 0, 0), k=1.0, nom='groupe'):
    r = NT.lier(bpy.data.objects.new(nom, None))
    for o in L: o.parent = r
    r.location = pos; r.rotation_euler = rot; r.scale = (k, k, k); return r


def _guitare(u):
    """Guitare debout, face à nous, bas de caisse en (0, 0, 0), 1,02 m de haut."""
    b, c, n, o = u('#e8923a', .35), u('#ffcf7a', .4), u('#5a2f1c', .5), u('#fff3dc', .4); V = lambda x, z, r, m, y, e: cylindre('gui', (x, y, z), r, r, e, m, 48, .012, (0, -1, 0))
    L = [V(0, .20, .200, n, .05, .10), V(0, .43, .150, n, .05, .0985), V(0, .335, .152, n, .05, .0970), V(0, .335, .139, b, .048, .1010), V(0, .20, .188, b, .048, .104), V(0, .43, .138, b, .048, .1025), V(0, .355, .062, c, -.054, .006), V(0, .355, .050, n, -.056, .008)]
    L += [boite('gui_m', (-.026, -.075, .50), (.026, -.045, .90), n, .008), boite('gui_t', (-.048, -.078, .89), (.048, -.045, 1.02), b, .012), boite('gui_c', (-.075, -.078, .135), (.075, -.058, .165), n, .006)]
    L += [tuyau('gui_f', [(x, -.082, .15), (x * .8, -.084, .92)], .0022, o, 6) for x in (-.018, -.006, .006, .018)] + [boule('gui_k', (s * .062, -.06, z), .014, o, seg=10) for s in (-1, 1) for z in (.925, .985)]; return L


def guitare(pos, rot=(0, 0, 0), k=1.0): return _pivote(_guitare(uni), pos, rot, k, 'guitare')


def _mer(gris):
    im = Image.new('RGB', (420, 460), '#7fd4ff'); d = ImageDraw.Draw(im); d.ellipse([280, 40, 370, 130], fill='#ffe04a'); d.rectangle([0, 210, 420, 330], fill='#2f9fe8')
    for i in range(5): d.arc([i * 90 - 20, 225, i * 90 + 60, 265], 200, 340, fill='#ffffff', width=7)
    d.polygon([(0, 330), (420, 300), (420, 460), (0, 460)], fill='#ffdc94'); d.line([110, 420, 150, 170], fill='#8a5230', width=20)
    for a in (-160, -120, -60, -20, 20): d.line([150, 170, 150 + 105 * math.cos(math.radians(a)), 175 + 78 * math.sin(math.radians(a))], fill='#2f9a4a', width=24)
    d.polygon([(250, 270), (330, 270), (292, 170)], fill='#ff5a6e', outline=ENCRE); d.rectangle([0, 0, 419, 459], outline=ENCRE, width=8)
    if gris: a = np.asarray(im.convert('L'), float) * .30 + 84; im = Image.fromarray(np.stack([a * .94, a * .96, np.minimum(a * 1.1, 255)], -1).astype(np.uint8))
    return _garde(im, 'mer_g' if gris else 'mer')


def _objet(i, u, gris):
    """L'objet du rêve i, posé en (0, 0, 0), environ 0,42 m de large et de haut (la guitare : 1,02 m)."""
    V = lambda nom, c, r, e, m: cylindre(nom, c, r, r, e, m, 40, .006, (0, -1, 0))
    if i == 0: return _guitare(u)
    if i == 1: return [image('mer', _mer(gris), .38, .42, (0, -.01, .23), (R90, 0, 0), emit=.0 if gris else .25), boite('mer_c', (-.215, .0, 0), (.215, .03, .46), u('#fff3dc', .5), .01), boule('coq', (.17, -.10, .035), .045, u('#ff9ab8', .4), (1, .7, .7)), boule('coq', (-.16, -.09, .028), .034, u('#fff0c8', .4), (1, .8, .7))]
    if i == 2:
        L = [boule('glo', (-.03, 0, .22), .145, u('#3f9ae8', .35), seg=32), cylindre('glo_p', (-.03, 0, 0), .10, .05, .05, u('#c8902a', .4), 30, .008), cylindre('glo_t', (-.03, 0, .03), .012, .012, .06, u('#c8902a', .4), 10)]
        L += [boule('glo_c', (-.03 + .118 * x, -.118 * y, .22 + .118 * z), r, u('#5ccc5a', .5), (1, .5, .9), 18) for x, y, z, r in ((-.45, .82, .38, .055), (.50, .80, .15, .062), (-.12, .85, -.52, .050), (.18, .72, .72, .040))]
        return L + [boite('avi', (.02, -.17, .372), (.20, -.13, .408), u('#ffffff', .35), .016, seg=4), boite('avi_a', (.085, -.25, .384), (.135, -.05, .394), u('#ff5a6e', .4), .004), boite('avi_q', (.02, -.16, .40), (.05, -.14, .455), u('#ff5a6e', .4), .004)]
    if i == 3:
        L = [cylindre('gat_p', (0, 0, 0), .10, .05, .05, u('#ffffff', .3), 32, .006), cylindre('gat_a', (0, 0, .05), .20, .20, .018, u('#ffffff', .3), 40, .006), cylindre('gat_1', (0, 0, .066), .165, .165, .12, u('#ffb0c8', .5), 40, .02), cylindre('gat_2', (0, 0, .184), .115, .115, .10, u('#fff3dc', .5), 40, .018), boule('gat_c', (0, 0, .305), .032, u('#ff2f45', .25))]
        return L + [boule('gat_b', (.148 * math.cos(a), .148 * math.sin(a), .186), .022, u('#ffffff', .4), seg=12) for a in np.linspace(0, 2 * math.pi, 14)[:-1]]
    if i == 4: return [boite('pho', (-.18, -.05, .02), (.18, .07, .25), u('#4a4e6a', .5), .03, seg=4), boite('pho_h', (-.07, -.045, .24), (.07, .06, .30), u('#4a4e6a', .5), .02), boite('pho_b', (-.182, -.053, .18), (.182, .0, .215), u('#e8a83a', .4), .004), V('pho_o', (0, -.04, .13), .088, .09, u('#2b2e44', .4)), V('pho_v', (0, -.12, .13), .066, .016, u('#6ac8ff', .08)), V('pho_r', (-.02, -.13, .15), .016, .008, u('#ffffff', .2)), boule('pho_d', (.13, -.02, .262), .020, u('#ff3a4a', .3))]
    if i == 5: return [boite('liv', (-.19, -.10, z), (.19 - d, .10, z + .058), u(c, .6), .008) for z, c, d in ((0, '#3f7ac8', 0), (.06, '#ff8a3a', .04), (.12, '#4fae52', .02))] + [boite('toq', (-.17, -.17, .285), (.17, .17, .305), u('#3a3f78', .5), .004), cylindre('toq_b', (0, 0, .18), .10, .11, .11, u('#3a3f78', .5), 32), tuyau('toq_g', [(0, 0, .31), (.13, -.13, .312), (.15, -.18, .29), (.15, -.18, .20)], .007, u('#ffc62e', .4), 8), boule('toq_p', (.15, -.18, .19), .020, u('#ffc62e', .4))]
    return [cylindre('mic_p', (0, 0, 0), .11, .10, .025, u('#3a3f68', .4), 36, .006), cylindre('mic_t', (0, 0, .02), .014, .014, .22, u('#d8dcec', .3), 14), boite('mic_c', (-.075, -.055, .22), (.075, .055, .43), u('#d8dcec', .25), .052, seg=6)] + [boite('mic_l', (-.060, -.062, z), (.060, -.052, z + .012), u('#3a3f68', .4), .003) for z in (.27, .30, .33, .36, .39)] + [boite('mic_r', (-.079, -.058, .236), (.079, .058, .252), u('#ff5a6e', .4), .004)]


NICHES = ((-.76, 1.07, .46, 1.18), (-.24, 1.70, .50, .55), (.30, 1.70, .50, .55), (.82, 1.70, .46, .55), (-.24, 1.07, .50, .55), (.30, 1.07, .50, .55), (.82, 1.07, .46, .55))   # x, bas, largeur, hauteur


def _bascule(P, fps, i, t, vif):
    f = int(round(t * fps)) + 1; k = P['reves'][i]
    for L, v in ((k['vif'], vif), (k['gris'], not vif)):
        for o in L: o.hide_render = not v; o.keyframe_insert('hide_render', frame=f)


def eteint(P, fps, i, t): _bascule(P, fps, i, t, False)


def allume(P, fps, i, t): _bascule(P, fps, i, t, True)


def prend(P, fps, i, t):
    """L'objet quitte sa niche, qui reste éclairée et vide (il est maintenant dans les mains de quelqu'un)."""
    _bascule(P, fps, i, t, True)
    for o in P['reves'][i]['vif']:
        if not o.name.startswith(('fond_v', 'amp', 'objet')): o.hide_render = True; o.keyframe_insert('hide_render', frame=int(round(t * fps)) + 1)


def micro_pied(pos, h=1.18):
    """Micro sur son pied, pour la petite scène."""
    n, g = uni('#2b2e44', .4), uni('#d8dcec', .25, .4); x, y, z = pos
    return _pivote([cylindre('mp_b', (0, 0, 0), .16, .14, .03, n, 32, .006), cylindre('mp_t', (0, 0, .02), .012, .012, h, g, 12), cylindre('mp_c', (0, 0, h), .028, .040, .12, n, 20, .006), boule('mp_m', (0, 0, h + .15), .058, g, (1, 1, 1.1))], pos, nom='micro_pied')


def _affiche():
    """L'affiche du concours, déchirée en deux et recollée au ruban."""
    W, H = 720, 900; im = Image.new('RGBA', (W, H), '#ffd23a'); d = ImageDraw.Draw(im); d.rectangle([24, 24, W - 24, H - 24], outline='#ff3a7a', width=16)
    for y, t, s, c in ((150, 'CONCOURS', 118, '#2b2470'), (275, 'DE CHANT', 118, '#2b2470'), (650, 'CE SOIR', 104, '#ff3a7a'), (775, '20 H', 130, '#ff3a7a')): d.text((W / 2, y), t, font=_font(s), fill=c, anchor='mm')
    d.rounded_rectangle([300, 350, 420, 500], 58, fill='#d8dcec', outline='#2b2470', width=12); d.line([360, 500, 360, 575], fill='#2b2470', width=14); d.arc([255, 400, 465, 540], 20, 160, fill='#2b2470', width=12)
    r = np.random.default_rng(3); m = Image.new('L', (W, H), 255); q = ImageDraw.Draw(m); pts = [(x, 575 - x * .22 + r.uniform(-16, 16)) for x in range(0, W + 40, 36)]; q.line(pts, fill=0, width=15); im.putalpha(m); return _garde(im, 'affiche')


def _matin():
    """Vue de jour par la fenêtre : ciel bleu, soleil, collines vertes."""
    im = Image.new('RGB', (600, 690), '#9adcff'); d = ImageDraw.Draw(im); d.ellipse([400, 60, 520, 180], fill='#ffe36a')
    for x, y in ((90, 150), (300, 250)): [d.ellipse([x + a, y - b, x + a + 90, y - b + 60], fill='#ffffff') for a, b in ((0, 0), (45, 24), (90, 0))]
    d.ellipse([-260, 400, 420, 1000], fill='#8ed85e'); d.ellipse([180, 450, 900, 1050], fill='#5cbc4a'); d.rectangle([110, 390, 210, 470], fill='#fff3dc'); d.polygon([(95, 395), (225, 395), (160, 330)], fill='#ff6a4a'); return _garde(im, 'matin')


def cuisine(sc, heure=(19, 40), jour=False):
    X, H = 2.3, 2.95; os.makedirs(TMP, exist_ok=True); mur, bl = uni('#ffd9a8', .9), uni('#fff6e6', .5); bo = MP.matiere('planches', '#c07a40', .45, (0, 90, 0)); ble, fon = uni('#3a86b8', .45), uni('#2f6f9e', .55); or_ = uni('#ffd23a', .35, .3)
    boite('sol', (-X, -4, -.1), (X, Y, 0), MP.matiere('damier', None, .55), 0); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mur, 0); [boite('mur_c', (s * X - .1, -4, 0), (s * X + .1, Y, H), mur, 0) for s in (-1, 1)]; boite('plaf', (-X, -1.6, H), (X, Y, H + .1), bl, 0)
    boite('corn', (-X, Y - .07, H - .10), (X, Y, H), bl, .02); [boite('plinthe', (a, Y - .05, 0), (b, Y, .14), bl, .01) for a, b in ((-X, -1.08), (1.14, X))]
    [boite('raie', (x - .05, Y - .004, .14), (x + .05, Y, H - .1), uni('#ffe4bf', .9), 0) for x in np.arange(-X + .16, X, .34)]
    # la vitrine : bas à tiroirs, sept niches, corniche ; chaque niche a deux fonds (allumé, éteint)
    a, b, y0 = -1.06, 1.12, Y - .44; boite('vit_b', (a, y0 - .04, .06), (b, Y, .96), ble, .02); boite('vit_p', (a - .03, y0 - .08, .95), (b + .03, Y, 1.02), bo, .015)
    for x0 in (a + .05, a + .77, a + 1.49): boite('tir', (x0, y0 - .062, .62), (x0 + .66, y0 - .03, .90), fon, .015); boite('por', (x0, y0 - .062, .12), (x0 + .66, y0 - .03, .58), fon, .015); [boule('bou', (x0 + .33, y0 - .085, z), .026, or_) for z in (.76, .50)]
    boite('vit_f', (a, Y - .04, 1.02), (b, Y - .005, 2.36), ble, 0); [boite('mon', (x - .025, y0, 1.02), (x + .025, Y - .02, 2.34), ble, .008) for x in (a + .025, -.505, .03, .575, b - .025)]
    boite('eta', (-.505, y0, 1.62), (b, Y - .02, 1.67), ble, .008); boite('vit_h', (a - .05, y0 - .06, 2.32), (b + .05, Y, 2.44), bo, .02)
    R = []
    for i, (x, z, l, h) in enumerate(NICHES):
        av = set(bpy.data.objects); boite('fond_v', (x - l / 2 - .01, Y - .06, z - .05), (x + l / 2 + .01, Y - .038, z + h + .08), uni('#ffe9a8', .7, 0, .85), 0); _pivote(_objet(i, uni, False), (x, Y - .24, z - .04), k=1.0 if i else 1.12); boule('amp', (x, y0 + .05, z + h + .035), .022, uni('#fff6d0', .3, 0, 6), seg=12); v = [o for o in bpy.data.objects if o not in av]
        av = set(bpy.data.objects); boite('fond_g', (x - l / 2 - .01, Y - .06, z - .05), (x + l / 2 + .01, Y - .038, z + h + .08), uni('#2e4a68', .9), 0); _pivote(_objet(i, lambda c, r=.6, m=0, e=0: uni(_gris(c), .9), True), (x, Y - .24, z - .04), k=1.0 if i else 1.12)
        w = uni('#c8d0e0', .8); c = (x - l / 2, y0 + .03, z + h + .03); [tuyau('toile', [c, (c[0] + q * math.cos(g), c[1], c[2] - q * math.sin(g))], .0022, w, 5) for g, q in ((.12, .20), (.55, .22), (1.0, .22), (1.45, .20))]   # une toile d'araignée dans le coin
        for q in (.08, .14, .19): tuyau('toile', [(c[0] + q * math.cos(g), c[1], c[2] - q * math.sin(g)) for g in np.linspace(.12, 1.45, 6)], .0018, w, 5)
        R.append({'vif': v, 'gris': [o for o in bpy.data.objects if o not in av]}); [setattr(o, 'hide_render', True) for o in R[-1]['gris']]
    # horloge au-dessus, fenêtre à gauche, table et boîte à biscuits à droite, poubelle
    hx, hz = 1.62, 2.26; cylindre('hor_b', (hx, Y - .03, hz), .20, .20, .03, uni('#ff5a6e', .4), 48, .008, (0, -1, 0)); cylindre('hor', (hx, Y - .055, hz), .165, .165, .015, uni('#fffaf0', .5), 48, .003, (0, -1, 0)); hh, mi = heure
    [tuyau('hor_m', [(hx + q * math.sin(j * math.pi / 6), Y - .072, hz + q * math.cos(j * math.pi / 6)) for q in (.122, .148)], .006, uni(ENCRE), 6) for j in range(12)]
    [tuyau('aig', [(hx, Y - .082, hz), (hx + l * math.sin(math.radians(g)), Y - .082, hz + l * math.cos(math.radians(g)))], .010, uni(ENCRE), 8) for l, g in ((.078, (hh % 12 + mi / 60) * 30), (.120, mi * 6))]
    image('dehors', _matin() if jour else _dehors(TMP + f'/dehors{os.getpid()}.png', True), 1.0, 1.15, (-1.70, Y - .010, 1.72), (R90, 0, 0), emit=1.0); [boite('fen', p, q, bl, .012) for p, q in (((-2.24, Y - .07, 1.10), (-1.16, Y, 1.18)), ((-2.24, Y - .07, 2.26), (-1.16, Y, 2.34)), ((-2.24, Y - .07, 1.10), (-2.16, Y, 2.34)), ((-1.24, Y - .07, 1.10), (-1.16, Y, 2.34)), ((-1.72, Y - .05, 1.12), (-1.68, Y, 2.3)))]
    boite('reb', (-2.28, Y - .22, 1.06), (-1.14, Y, 1.11), bo, .012); pot('basilic', (-1.42, Y - .13, 1.11), .075, .11, ('#5ccc3a', '#7ed95a', '#3fa044'), 2)
    boite('tab', (1.24, 1.55, .72), (2.2, 2.45, .78), bo, .02); [cylindre('tab_p', (x, y, 0), .035, .03, .72, bo, 16) for x in (1.32, 2.12) for y in (1.64, 2.36)]; cylindre('boi', (1.55, 1.85, .78), .13, .13, .15, uni('#e8303a', .35, .2), 40, .01); cylindre('boi_c', (1.55, 1.85, .925), .137, .137, .03, uni('#ffd23a', .35, .2), 40, .008); cylindre('boi_r', (1.55, 1.85, .835), .1315, .1315, .04, uni('#fff3dc', .5), 40)
    po = (-1.38, 1.85, 0); cylindre('pou', po, .15, .19, .46, uni('#7ed0b8', .4), 40, .01); cylindre('pou_i', (po[0], po[1], .44), .165, .165, .022, uni('#2e4a48', .9), 40); r = np.random.default_rng(2)
    [boule('chif', (po[0] + r.uniform(-.09, .09), po[1] + r.uniform(.03, .11), .47), r.uniform(.05, .07), uni('#fffaf0', .9), (1, 1, .8), 8) for _ in range(6)]; aff = image('papier', _affiche(), .30, .375, (po[0] + .02, po[1] - .02, .67), (math.radians(70), .12, .10), emit=.25)
    FAC._lampe('ma_haut', 66, 2.2, (1, .88, .68), (0, .8, H - .1)); FAC._lampe('ma_dev', 84, 2.6, (1, .94, .84), (-.8, -2.6, 2.4), (58, 0, -12))
    return {'reves': R, 'c': (.0, 1.30, 0), 'g': (-.56, 1.05, 0), 'd': (.56, 1.05, 0), 'poubelle': po, 'papier': aff}


def lumiere(sc): FAC.lumiere(sc)


if __name__ == '__main__':   # contrôle : python decor_maman.py tout|six|zero sortie_dir [pct]
    import sys
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; q, out = sys.argv[1:3]; P = cuisine(sc); lumiere(sc)
    for i in {'tout': (), 'six': range(6), 'zero': range(7)}[q]: eteint(P, 24, i, 0)
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[3]) if len(sys.argv) > 3 else 50; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for n, p, v, l in (('large', (.05, -2.2, 1.5), (.05, 2.4, 1.45), 23), ('pres', (.03, .35, 1.75), (.03, 2.6, 1.70), 26), ('poubelle', (-1.36, .85, 1.25), (-1.36, 1.85, .60), 30)):
        k = bpy.data.cameras.new(n); k.lens = l; k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 24; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/{q}_{n}.jpg'; bpy.ops.render.render(write_still=True)
