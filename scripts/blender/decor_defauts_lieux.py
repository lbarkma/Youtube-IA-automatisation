"""Les autres lieux de « VENDRE Tes DÉFAUTS » (30/12) : le café de Bruno, la rue au camion à crêpes, le carrefour aux canards, chez toi, chez Adrien.

    import decor_defauts_lieux as DL
    P = DL.cafe(sc, barres=12, photo='mur', score=(14, 14), chaises=3)      # DD.lumiere(sc, 'jour')
    P = DL.rue(sc, 'jour') ; P = DL.carrefour(sc, 'soir')                    # DV.lumiere(sc, heure)
    P = DL.chez_toi(sc, crochets=2) ; P = DL.chez_adrien(sc, desordre=True)  # DD.lumiere(sc, 'jour' | 'soir')
    c = DL.camion_crepes(pos, cap) ; DL.nuit(.35) ; m, petits = DL.canards(pos)
Repères : pièces centrées en (0, 0), mur du fond en y = +D, porte de la rue au sud. Rue : façades nord en y = 9, façades sud en y = -1, le camion devant la boutique (x = 3).
Contrôle : python decor_defauts_lieux.py cafe|rue|carrefour|toi|adrien|camion sortie [pct] [jour|soir|nuit]
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw

import decor_defauts as DD
import decor_vehicules as VE
import decor_village as DV
import decor_village_interieurs as VI
import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import boule
from decor_village import affiche, groupe, noms, quad
from decor_village_interieurs import _coque, _fenetre, _l, _mur, _porte, _suspension, cadre, chaise

R90 = math.pi / 2; ENCRE = '#2b2470'


def nuit(k=.35, teinte=(.62, .72, 1.0), garder=()):
    """Le soir tombe dans une pièce : toutes les lampes posées baissent et bleuissent, les vues par les fenêtres s'éteignent. garder = débuts de noms des lampes qui restent chaudes."""
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and not any(o.name.startswith(g) for g in garder): o.data.energy *= k; o.data.color = tuple(c * t for c, t in zip(o.data.color, teinte))


# ---------------------------------------------------------------- le café de Bruno
def judas(cam, vise, d=.30):
    """Vu par l'œilleton : un disque noir percé d'un rond, juste devant la caméra (plan fixe ; fstop très grand). cam, vise = la caméra du plan."""
    import mathutils
    os.makedirs(DV.TMP, exist_ok=True); p = f'{DV.TMP}/judas.png'; n = 1200; Y, X_ = np.mgrid[0:n, 0:n]; r = np.hypot(X_ - n / 2, Y - n / 2) / (n / 2); a = np.clip((r - .235) / .035, 0, 1); v = np.clip((r - .15) / .10, 0, 1) * .45; im = np.zeros((n, n, 4), np.uint8); im[..., :3] = (14, 10, 24); im[..., 3] = (np.maximum(a, v) * 255).astype(np.uint8); Image.fromarray(im).save(p)
    c, w = mathutils.Vector(cam), mathutils.Vector(vise); u = (w - c).normalized(); o = image('judas', p, 1.6, 1.6, tuple(c + u * d), (0, 0, 0)); o.rotation_euler = (-u).to_track_quat('Z', 'Y').to_euler(); return o


def _ardoise(barres, titre='RETARDS'):
    """L'ardoise des retards : des barres à la craie, groupées par cinq. Rend le chemin."""
    os.makedirs(DV.TMP, exist_ok=True); p = f'{DV.TMP}/ardoise_{barres}.png'; im = Image.new('RGB', (900, 620), '#2c4a42'); d = ImageDraw.Draw(im); g = np.random.default_rng(3); c = '#fdfbe8'
    d.text((450, 92), titre, font=_font(104), fill='#ffd86a', anchor='mm'); d.line([(230, 158), (670, 150)], fill='#ffd86a', width=8)
    for i in range(barres):
        q, r = divmod(i, 5); x0 = 110 + 270 * (q % 3); y = 215 + 175 * (q // 3)
        if r < 4: x = x0 + 46 * r + g.uniform(-4, 4); d.line([(x, y + g.uniform(-6, 6)), (x + g.uniform(-8, 8), y + 135)], fill=c, width=13)
        else: d.line([(x0 - 26, y + 112), (x0 + 168, y + 22)], fill=c, width=13)
    im.save(p); return p


def photo_quiz():
    """La photo du quiz, sur le frigo d'Adrien : Malo, Jade et Adrien, le pot de moutarde au milieu."""
    os.makedirs(DV.TMP, exist_ok=True); p = f'{DV.TMP}/photo_quiz.png'; im = Image.new('RGB', (900, 760), '#fffdf2'); d = ImageDraw.Draw(im); d.rectangle([40, 40, 860, 620], fill='#ffcf8a'); d.rectangle([40, 470, 860, 620], fill='#a8602e')
    for x, peau, ch, ha, sou in ((210, '#ffd9c0', '#5a3420', '#f07a2a', 1), (690, '#ffd9c0', '#a8743a', '#f4f1ea', 1), (450, '#ffe2cc', '#2a1f34', '#8a5ac8', 1)):
        d.ellipse([x - 120, 400, x + 120, 700], fill=ha, outline=ENCRE, width=8); d.ellipse([x - 105, 150, x + 105, 390], fill=ch, outline=ENCRE, width=8); d.ellipse([x - 88, 190, x + 88, 385], fill=peau, outline=ENCRE, width=8); d.pieslice([x - 96, 160, x + 96, 330], 180, 360, fill=ch)
        [d.arc([x + s * 40 - 24, 262, x + s * 40 + 24, 306], 180, 360, fill=ENCRE, width=9) for s in (-1, 1)]; d.chord([x - 38, 296, x + 38, 366], 0, 180, fill='#a8323a', outline=ENCRE, width=6)
    d.rectangle([40, 540, 860, 620], fill='#a8602e'); d.rounded_rectangle([400, 430, 500, 575], 16, fill='#ffc62e', outline=ENCRE, width=8); d.rectangle([396, 420, 504, 452], fill='#e8503a', outline=ENCRE, width=8); d.text((450, 516), 'M', font=_font(58), fill=ENCRE, anchor='mm'); d.text((450, 690), 'QUIZ DU JEUDI', font=_font(74), fill='#e8503a', anchor='mm'); im.save(p); return p


def employe():
    """La photo d'employé du mois : ton visage, sourire parfait, étoile dorée."""
    os.makedirs(DV.TMP, exist_ok=True); p = f'{DV.TMP}/employe.png'; im = Image.new('RGB', (600, 760), '#8fd0f4'); d = ImageDraw.Draw(im); d.ellipse([90, 430, 510, 900], fill='#2f9a4a', outline=ENCRE, width=9); d.polygon([(230, 470), (370, 470), (400, 760), (200, 760)], fill='#fff6e2', outline=ENCRE)
    d.ellipse([140, 130, 460, 490], fill='#3a2416', outline=ENCRE, width=9); d.ellipse([170, 190, 430, 480], fill='#ffd9c0', outline=ENCRE, width=9); d.pieslice([150, 140, 450, 380], 180, 360, fill='#3a2416')
    [(d.ellipse([300 + s * 62 - 34, 290, 300 + s * 62 + 34, 366], fill='#ffffff', outline=ENCRE, width=7), d.ellipse([300 + s * 62 - 15, 308, 300 + s * 62 + 15, 350], fill=ENCRE)) for s in (-1, 1)]; d.chord([230, 360, 370, 452], 0, 180, fill='#ffffff', outline=ENCRE, width=8)
    d.rectangle([0, 620, 600, 760], fill='#e8503a'); d.text((300, 660), 'EMPLOYÉ', font=_font(62), fill='#ffffff', anchor='mm'); d.text((300, 722), 'DU MOIS', font=_font(54), fill='#ffe08a', anchor='mm')
    S = [(500 + (66 if i % 2 == 0 else 28) * math.sin(i * math.pi / 5), 90 - (66 if i % 2 == 0 else 28) * math.cos(i * math.pi / 5)) for i in range(10)]; d.polygon(S, fill='#ffd23a', outline=ENCRE); im.save(p); return p


def table_ronde(x, y, r=.46, h=.92, plateau='#c8503a', pied='#3a3f58'):
    av = noms(); cylindre('tr_p', (0, 0, h - .04), r, r, .04, MP.matiere('planches', plateau, .5), 40, .012); cylindre('tr_b', (0, 0, h - .055), r + .012, r + .012, .022, uni('#ffd23a', .3, .6), 40, .004); cylindre('tr_f', (0, 0, .04), .035, .035, h - .08, uni(pied, .4, .4), 14); cylindre('tr_s', (0, 0, 0), .25, .07, .05, uni(pied, .4, .4), 28, .01); return groupe('table', av, (x, y, 0))


def siege(nom, pos, cap=0, bois='#c8803f', assise='#e8503a', ech=1.24):
    """La chaise du village, à la taille des persos."""
    o = chaise(nom, pos, cap, bois, assise); o.scale = (ech,) * 3; return o


def cafe(sc, barres=12, photo=None, score=None, chaises=3, heure='jour'):
    """Le café de Bruno : comptoir à gauche au fond, la table du fond à droite sous sa petite lampe, vitrine sur la rue au sud.
    photo = None | 'mur' | 'dos' (l'employé du mois) ; score = (vous, eux) au tableau du quiz ; chaises = nombre de chaises à la table du fond."""
    X, D, H = 3.9, 3.4, 3.35; soir = heure != 'jour'; mu = MP.matiere('crepi', '#ffd6a0', .8, varie=.07); ve = uni('#2f7a5a', .5); v2 = uni('#3f9a72', .5); bo = MP.matiere('planches', '#a8542a', .45, (0, 90, 0)); b2 = MP.matiere('planches', '#d8904a', .5); la = uni('#ffd23a', .25, .75); cr = uni('#fff6e2', .5); g = np.random.default_rng(6); vu = 'rue_soir' if soir else 'rue_jour'
    _coque(X, D, H, mu, MP.matiere('damier', None, .8, varie=.05), '#fff0d8', '#6a3420'); [boite('po', (-X, y - .08, H - .16), (X, y + .08, H + .02), bo, .015) for y in (-1.6, .2, 2.0)]
    def lambris(D_, a, b): boite('lb', (a, D_ - .02, .13), (b, D_, 1.16), ve, .004); [boite('lp', (x, D_ - .032, .22), (x + .42, D_ - .014, 1.06), v2, .012) for x in np.arange(a + .06, b - .40, .50)]; boite('ll', (a, D_ - .055, 1.16), (b, D_, 1.23), bo, .010)
    R = {}
    def nord():
        lambris(D, .75, X)
        for z in (1.62, 2.10, 2.56):   # étagères à bouteilles derrière le comptoir
            boite('et', (-3.75, D - .28, z - .04), (-.95, D, z), bo, .008); x = -3.62
            while x < -1.05:
                c = ('#3a8a4a', '#8a3a2a', '#e8b04a', '#4a9cf0', '#fff6e2', '#e8503a', '#8a5ad0')[g.integers(0, 7)]; h = g.uniform(.20, .32)
                if g.random() < .72: cylindre('bt', (x, D - .14, z), .048, .048, h * .68, uni(c, .15), 16, .006); cylindre('bt2', (x, D - .14, z + h * .68), .040, .016, .05, uni(c, .15), 14); cylindre('bt3', (x, D - .14, z + h * .68 + .05), .016, .016, .05, la, 10)
                else: cylindre('ta', (x, D - .14, z), .034, .050, .085, cr, 18, .006)
                x += g.uniform(.12, .17)
        boite('et_f', (-3.78, D - .025, 1.16), (-.92, D - .006, 2.98), uni('#ff9a5a', .8), 0)
        boite('ar_c', (-.62, D - .06, 1.42), (.62, D - .01, 2.30), bo, .02); R['ardoise'] = image('ard', _ardoise(barres), 1.12, .772, (0, D - .066, 1.86), (R90, 0, 0), emit=.18); cylindre('craie', (.40, D - .09, 1.455), .012, .012, .09, cr, 8, 0, (1, 0, 0))
        boite('ho', (-.30, D - .10, 2.52), (.30, D - .01, 3.10), bo, .10)
    _mur(0, nord); R['horloge'] = horloge((0, D - .105, 2.81), .24)
    # comptoir : Bruno derrière (nord), dessus en zinc, percolateur, caisse, pile d'assiettes
    y0, y1 = 1.55, 2.12; boite('co', (-3.7, y0, 0), (.15, y1, 1.02), bo, .02); [boite('co_p', (-3.62 + .63 * i, y0 - .022, .14), (-3.08 + .63 * i, y0, .90), v2, .016) for i in range(6)]; boite('co_h', (-3.78, y0 - .10, 1.02), (.25, y1 + .05, 1.09), uni('#d8e0ea', .22, .55), .02); tuyau('co_b', [(-3.7, y0 - .10, .20), (.15, y0 - .10, .20)], .022, la, 10)
    boite('pe', (-3.35, y0 + .12, 1.09), (-2.55, y1 - .04, 1.52), uni('#e8503a', .3), .04); boite('pe_h', (-3.40, y0 + .08, 1.52), (-2.50, y1, 1.58), uni('#d8e0ea', .2, .7), .012); [(cylindre('pe_g', (x, y0 + .08, 1.30), .045, .045, .06, uni('#d8e0ea', .2, .7), 16, .004), tuyau('pe_m', [(x, y0 + .06, 1.31), (x, y0 - .06, 1.28)], .014, uni('#22202e', .4), 8), cylindre('pe_t', (x, y0 + .06, 1.09), .032, .046, .07, cr, 16, .005)) for x in (-3.12, -2.78)]; [cylindre('pe_s', (-3.25 + .12 * i, y0 + .28, 1.58), .034, .050, .08, cr, 16, .005) for i in range(6)]
    boite('ca', (-.42, y0 + .14, 1.09), (.02, y1 - .06, 1.26), uni('#3f8ed0', .4), .03); boite('ca2', (-.37, y0 + .30, 1.26), (-.03, y1 - .08, 1.46), uni('#3f8ed0', .4), .02); boite('ca3', (-.32, y0 + .292, 1.31), (-.08, y0 + .30, 1.42), uni('#d8f4c8', .3, 0, .5), .003); [cylindre('ca_t', (-.37 + .07 * i, y0 + .19 + .06 * j, 1.26), .020, .020, .018, cr, 12, .003) for i in range(5) for j in range(2)]
    cylindre('cl', (-1.35, y0 + .28, 1.09), .20, .20, .02, uni('#ffffff', .3), 32, .005); [boule('cr', (-1.35 + .10 * math.cos(a), y0 + .28 + .10 * math.sin(a), 1.145), .058, uni('#e0953a', .6), (1.35, .75, .7), 12) for a in (0, 1.6, 3.2, 4.8)]; boule('cr', (-1.35, y0 + .28, 1.20), .058, uni('#e8a048', .6), (1.35, .75, .7), 12)
    [cylindre('tb_s', (x, y0 - .42, .66), .19, .19, .06, uni('#e8503a', .5), 28, .02) and cylindre('tb_p', (x, y0 - .42, 0), .03, .03, .66, uni('#3a3f58', .4, .4), 12) and cylindre('tb_b', (x, y0 - .42, 0), .18, .06, .04, uni('#3a3f58', .4, .4), 24, .006) for x in (-3.0, -2.1)]
    # est : la table du fond, banquette, petite lampe, affiches
    def est():
        lambris(X, -D, D); image('af', affiche('quiz_a', [('QUIZ', 210, 170), ('TOUS LES JEUDIS', 74, 330), ('19 H', 150, 470)], 620, 600, '#8a5ac8', '#ffe08a', '#fff6e2'), .80, .774, (-2.55, X - .012, 2.02), (R90, .03, 0), emit=.2)
        cadre('ta1', (.55, X, 2.02), .72, .52, affiche('tab1', [], 520, 380, '#8fd0f4', dessin=lambda d, w, h: (d.rectangle([0, 230, w, h], fill='#7cc048'), d.ellipse([360, 40, 440, 120], fill='#ffe08a'), d.polygon([(120, 230), (200, 120), (280, 230)], fill='#e8503a'), d.rectangle([140, 230, 260, 310], fill='#fff0d0'))), bois='#6a3420', emit=.15)
        cadre('ta2', (-.55, X, 2.10), .42, .54, affiche('tab2', [('CRÊPE', 70, 60)], 340, 440, '#ffc62e', ENCRE, dessin=lambda d, w, h: (d.ellipse([50, 140, 290, 380], fill='#f0b860', outline=ENCRE, width=8), d.ellipse([140, 230, 200, 290], fill='#fff6b0'))), bois='#6a3420', emit=.15)
    _mur(-90, est)
    TX, TY = 2.35, 1.55; table_ronde(TX, TY, .56, .96, '#a8542a'); [cylindre('nap', (TX, TY, .961 + .0006 * i), r, r, .001, uni(c, .9), 40) for i, (r, c) in enumerate(((.42, '#e8503a'), (.38, '#fff6e2')))]
    lampe_table((TX + .34, TY + .30, .96)); PL = ((-.98, .05, -90), (.02, .98, 0), (.98, -.05, 90), (-.05, -.98, 180)); R['chaises'] = [siege(f'ch{i}', (TX + dx, TY + dy, 0), cap, '#a8542a', ('#e8503a', '#3f9a72', '#ffc62e', '#3f8ed0')[i]) for i, (dx, dy, cap) in enumerate(PL[:chaises])]
    # les autres tables
    T = ((-2.3, -1.15), (.35, -1.75))
    for k, (x, y) in enumerate(T):
        table_ronde(x, y, .50, .96, '#d8904a'); [siege(f'cs{k}{i}', (x + dx, y + dy, 0), cap, '#a8542a', '#e8503a') for i, (dx, dy, cap) in enumerate(((-.90, .1, -90), (.90, -.1, 90)))]; cylindre('vs', (x, y + .10, .96), .032, .045, .12, uni('#3f8ed0', .2), 16, .006); [boule('fl', (x + .04 * math.cos(a), y + .10 + .04 * math.sin(a), 1.15 + .02 * math.sin(2 * a)), .032, uni(('#ff7ab0', '#ffd23a')[k], .6), seg=10) for a in (0, 1.3, 2.6, 3.9, 5.2)]
    def ouest():
        lambris(X, -D, D); boite('sb', (-1.5, X - .05, 1.55), (.55, X - .01, 2.75), bo, .02); t = 'QUIZ' if score else 'MENU'
        L = [(t, 130, 90), ('NOUS      EUX', 74, 215), (f'{score[0]}   -   {score[1]}', 210, 385)] if score else [(t, 130, 90), ('CAFÉ  2 €', 84, 220), ('CROQUE  6 €', 84, 330), ('TARTE  4 €', 84, 440)]
        R['score'] = image('sco', affiche('score' + (f'{score[0]}{score[1]}' if score else 'm'), L, 960, 540, '#2c4a42', '#fdfbe8', '#ffd86a'), 1.94, 1.09, (-.475, X - .056, 2.15), (R90, 0, 0), emit=.25)
        for i, (x, z) in enumerate(((1.3, 1.75), (1.3, 2.35), (2.55, 1.85))): cadre(f'pt{i}', (x, X, z), .40, .40, affiche(f'pt{i}', [], 300, 300, ('#ffc8a0', '#c8e8ff', '#ffe0a0')[i], dessin=lambda d, w, h: (d.ellipse([60, 80, 240, 260], fill=('#c8803f', '#ffffff', '#8a5a34')[i], outline=ENCRE, width=8), d.ellipse([100, 120, 200, 220], fill='#6a3420'))), bois='#6a3420', emit=.15)
    _mur(90, ouest)
    if photo: R['photo'] = cadre('employe', (1.62, D, 2.18), .56, .71, employe(), dos=photo == 'dos', bois='#e0a040', emit=.3)
    def sud():
        _porte(D, -.60, .60, 2.52, '#c8503a', vu); [_fenetre(D, a, b, 1.05, 2.62, vu, '#c8503a', None, .9 if soir else 1.0, True, 1) for a, b in ((1.05, 3.45), (-3.45, -1.05))]; boite('lam', (-X, D - .02, .13), (-.72, D, .95), ve, .004); boite('lam', (.72, D - .02, .13), (X, D, .95), ve, .004); boule('clo', (.36, D - .15, 2.72), .055, la, seg=14)
    _mur(180, sud)
    boite('pai', (-.62, -D + .10, 0), (.62, -D + .80, .018), uni('#c8503a', .95), .006); pot('pl', (3.45, -2.95, 0), .26, .46, ('#58ae50', '#3f8f2c', '#8fd06a'), 5, '#ffc62e'); pm = 3.55; tuyau('pm', [(-pm, -2.9, 0), (-pm, -2.9, 2.1)], .03, bo, 12); [tuyau('pm_b', [(-pm, -2.9, 1.85), (-pm + .2 * math.cos(a), -2.9 + .2 * math.sin(a), 1.98)], .016, bo, 8) for a in np.arange(.4, 6.4, 1.57)]; cylindre('pm_v', (-pm + .05, -2.84, .95), .22, .12, .95, uni('#3f8ed0', .9), 18, .03)
    [_suspension(x, y, H, c, 2.62, 6 if soir else 4) for x, y, c in ((-2.3, .55, '#e8503a'), (-.2, -.1, '#ffc62e'), (-1.2, -1.9, '#3f9a72'))]
    e = (1, .86, .64) if soir else (1, .95, .84); k = .86 if soir else 1; _l('cf_h', 150 * k, 2.6, e, (-.4, -.1, 3.25)); _l('cf_n', 62 * k, 2.2, e, (-1.8, 2.5, 3.1), (14, 0, 0)); _l('cf_s', 88 * k, 2.6, e, (0, -2.7, 2.9), (54, 0, 0)); _l('cf_t', 40, 1.2, (1, .84, .58), (TX, TY - .2, 2.7)); _l('cf_f', 14 if soir else 40, 2.0, (.6, .7, 1) if soir else (.88, .95, 1), (2.0, -3.1, 1.9), (88, 0, 0))
    return {**R, 'bruno': (-.75, 2.62, 0), 'comptoir': (-.75, 1.80, 1.09), 'devant': (-.75, .62, 0), 'porte': (0, -2.75, 0), 'milieu': (-.2, -.2, 0), 'table': (TX, TY, .97), 'table_k': (*T[0], .97), 'table_3': (*T[1], .97), 'a_ardoise': (.05, 2.82, 0), 'a_photo': (1.62, 2.55, 0), 's_o': (TX - .92, TY + .05, 0), 's_n': (TX + .02, TY + .92, 0), 's_e': (TX + .92, TY - .05, 0), 's_s': (TX - .05, TY - .92, 0), 'k_o': (T[0][0] - .85, T[0][1] + .1, 0), 'k_e': (T[0][0] + .85, T[0][1] - .1, 0), 't3_o': (T[1][0] - .85, T[1][1] + .1, 0), 't3_e': (T[1][0] + .85, T[1][1] - .1, 0), 'ard': (0, D - .07, 1.86), 'hor': (0, D - .1, 2.81), 'pho': (1.62, D, 2.18), 'sco': (-X + .06, -.475, 2.15)}


def lampe_table(pos, coul='#ffb84a'):
    """Petite lampe de table allumée."""
    x, y, z = pos; do = uni('#ffd23a', .3, .6); cylindre('lt_s', (x, y, z), .055, .045, .02, do, 20, .004); cylindre('lt_p', (x, y, z + .02), .010, .010, .15, do, 10); cylindre('lt_a', (x, y, z + .15), .105, .062, .12, uni(coul, .6, 0, 1.8), 24); _l('lt_l', 2.2, .12, (1, .80, .48), (x, y - .05, z + .30))


def horloge(pos, r=.24, cadre_='#8a3a24', normale=(0, -1)):
    """Pendule ronde ; rend un objet à .regler([(t, 'HH:MM'), …], f) : les aiguilles sautent ou glissent. normale = vers où elle regarde."""
    av = noms(); cylindre('hg_c', (0, 0, 0), r * 1.16, r * 1.16, .04, uni(cadre_, .4), 48, .010, (0, -1, 0)); cylindre('hg_f', (0, -.036, 0), r, r, .012, uni('#fffaf0', .4, 0, .15), 48, .003, (0, -1, 0)); [boite('hg_m', (r * .80 * math.sin(a) - .012, -.056, r * .80 * math.cos(a) - .012), (r * .80 * math.sin(a) + .012, -.046, r * .80 * math.cos(a) + .012), uni(ENCRE, .5), .002) for a in np.arange(0, 6.2, math.pi / 6)]
    def aig(nom, L, e, y, c): a = noms(); boite(nom, (-e, y - .006, -L * .16), (e, y, L), uni(c, .4), .003); return groupe(nom, a)
    hh = aig('hg_h', r * .50, r * .050, -.058, ENCRE); mm = aig('hg_n', r * .74, r * .036, -.068, '#e8303a'); cylindre('hg_o', (0, -.066, 0), r * .07, r * .07, .012, uni(ENCRE, .4), 16, .002, (0, -1, 0)); g = groupe('horloge', av, pos, math.degrees(math.atan2(normale[0], -normale[1]))); return Horloge(g, hh, mm)


class Horloge:
    def __init__(s, o, h, m): s.o, s.h, s.m = o, h, m; s.mettre('9:00')
    def mettre(s, t, img=None):
        h, m = map(int, t.split(':')); a = h * 60 + m; s.h.rotation_euler.y = 2 * math.pi * a / 720; s.m.rotation_euler.y = 2 * math.pi * a / 60
        if img is not None: [q.keyframe_insert('rotation_euler', frame=img) for q in (s.h, s.m)]
    def regler(s, cles, f, saut=False):
        for t, v in cles: s.mettre(v, int(round(f.t(t) * f.fps)) + 1)


# ---------------------------------------------------------------- la rue, le camion, le carrefour
def _crepe(d, x, y, r):
    d.ellipse([x - r, y - r, x + r, y + r], fill='#f4c060', outline='#8a4a1a', width=max(6, r // 14)); d.ellipse([x - r * .82, y - r * .82, x + r * .82, y + r * .82], fill='#ffd98a'); g = np.random.default_rng(2)
    for _ in range(16): a, q = g.uniform(0, 6.3), g.uniform(.1, .72) * r; s = g.uniform(.03, .08) * r; d.ellipse([x + q * math.cos(a) - s, y + q * math.sin(a) - s, x + q * math.cos(a) + s, y + q * math.sin(a) + s], fill='#e0953a')
    d.rounded_rectangle([x - r * .20, y - r * .24, x + r * .20, y + r * .10], int(r * .06), fill='#fff6b0', outline='#e8b04a', width=max(4, r // 20))


def camion_crepes(pos=(0, 0, 0), cap=0, pancarte='8 000 €', ouvert=True, nom='camion_crepes'):
    """Le vieux camion jaune à crêpes : tôle ondulée, rouille, comptoir côté -Y avec auvent rayé, crêpe géante sur le toit, l'avant vers +X. On peut se tenir dedans (plancher à z = .42).
    Rend l'objet vide (le camion entier) ; o['pancarte'] = nom du carton « À VENDRE »."""
    av = noms(); ja, jf, bl = uni('#ffc21e', .35), uni('#f0a80e', .4), uni('#fff6e2', .45); no, gr, ro = uni('#2b2b40', .5), uni('#c8d0e0', .25, .7), uni('#b8602a', .9); W = 1.05; X0, X1 = -2.35, 1.25; Z0, ZT = .42, 3.02
    boite('cc_pl', (X0, -W, .34), (2.0, W, Z0), no, .02); boite('cc_ar', (X0, -W, .30), (X0 + .06, W, ZT), ja, .03); boite('cc_n', (X0, W - .06, .30), (X1, W, ZT), ja, .03)   # fond : le côté trottoir est plein
    wx0, wx1, wz0, wz1 = -1.95, .55, 1.42, 2.62; [boite('cc_s', a, b, ja, .03) for a, b in (((X0, -W, .30), (X1, -W + .06, wz0)), ((X0, -W, wz1), (X1, -W + .06, ZT)), ((X0, -W, wz0 - .05), (wx0, -W + .06, wz1 + .05)), ((wx1, -W, wz0 - .05), (X1, -W + .06, wz1 + .05)))]
    [boite('cc_o', (x, -W - .018, .52), (x + .05, -W + .01, 1.30), jf, .012) for x in np.arange(X0 + .12, X1 - .1, .17)]; [boite('cc_o2', (x, W - .01, .52), (x + .05, W + .018, 2.90), jf, .012) for x in np.arange(X0 + .12, X1 - .1, .17)]; boite('cc_l', (X0 - .01, -W - .025, 1.30), (X1, -W + .01, 1.40), bl, .012)
    boite('cc_t', (X0 - .05, -W - .05, ZT), (X1 + .05, W + .05, ZT + .10), bl, .045)
    # cabine : nez rond, pare-brise, phares ronds
    VE.coque('cc_cab', [(1.18, .34), (2.18, .34), (2.26, .60), (2.22, 1.22), (2.02, 1.52), (1.62, 2.52), (1.18, 2.60)], 2 * W, ja, .10, .03); quad('cc_pb', [(2.06, -W + .16, 1.56), (2.06, W - .16, 1.56), (1.70, W - .20, 2.42), (1.70, -W + .20, 2.42)], uni('#a8dcf4', .08, 0, .25)); boite('cc_pm', (1.86, -.025, 1.54), (1.92, .025, 2.45), ja, .01); [quad('cc_pc', [(1.28, s * (W + .012), 1.58), (1.92, s * (W + .012), 1.58), (1.60, s * (W - .02), 2.36), (1.28, s * (W - .02), 2.36)], uni('#8fcaf0', .08, 0, .2)) for s in (-1, 1)]
    [(cylindre('cc_ph', (2.20, s * .72, .92), .17, .17, .08, gr, 28, .02, (1, 0, 0)), cylindre('cc_ph2', (2.27, s * .72, .92), .13, .13, .025, uni('#fff6d0', .2, 0, 1.2), 28, .01, (1, 0, 0)), boule('cc_cl', (2.24, s * .90, .62), .05, uni('#ff8a2a', .3, 0, .6), seg=12)) for s in (-1, 1)]; [boite('cc_ca', (2.225, -.44, .74 + .085 * i), (2.262, .44, .79 + .085 * i), gr, .008) for i in range(6)]; boite('cc_pch', (2.10, -W - .02, .30), (2.38, W + .02, .44), gr, .05); boite('cc_pca', (X0 - .12, -W, .30), (X0 + .02, W, .42), gr, .04)
    boite('cc_pq', (2.375, -.24, .30), (2.385, .24, .42), bl, .004); boule('cc_re', (1.75, -W - .16, 1.62), .10, ja, (.5, 1, 1.2), 14); tuyau('cc_re2', [(1.75, -W, 1.60), (1.75, -W - .14, 1.62)], .014, no, 6)
    [cylindre('cc_ga', (x, s * (W - .05), .36), .47, .47, .10, no, 32, .01, (0, s, 0)) for x in (1.45, -1.55) for s in (-1, 1)]; R = [VE.roue(x, s * (W - .04), .36, .20, '#fff6e2') for x in (1.45, -1.55) for s in (-1, 1)]
    g = np.random.default_rng(4)   # rouille : taches près des roues et des bas de caisse
    for x, z, r in ((-2.05, .42, .12), (-1.0, .40, .09), (.35, .40, .14), (1.02, .46, .08), (-2.22, 1.10, .06), (.95, 2.78, .07), (-1.9, 2.84, .08)): [boule('cc_ru', (x + g.uniform(-r, r), -W - .012, z + g.uniform(-r, r) * .6), r * g.uniform(.35, .7), ro, (1, .10, .7), 10) for _ in range(4)]
    # comptoir et auvent rayé, l'intérieur : deux crêpières, saladier, étagère de pots
    boite('cc_co', (wx0 - .05, -W - .30, wz0 - .06), (wx1 + .05, -W + .10, wz0), MP.matiere('planches', '#d8904a', .5, (0, 90, 0)), .015); [tuyau('cc_eq', [(x, -W - .24, wz0 - .06), (x, -W, wz0 - .28)], .014, gr, 6) for x in (wx0 + .1, wx1 - .1)]
    if ouvert:
        n = 10; L = (wx1 - wx0 + .2) / n
        for i in range(n): a = wx0 - .1 + i * L; c = uni('#e8503a' if i % 2 == 0 else '#fffaf0', .8); quad('cc_au', [(a, -W, wz1 + .10), (a + L, -W, wz1 + .10), (a + L, -W - .82, wz1 - .12), (a, -W - .82, wz1 - .12)], c); quad('cc_av', [(a, -W - .82, wz1 - .12), (a + L, -W - .82, wz1 - .12)] + [(a + L / 2 + L / 2 * math.cos(q), -W - .822, wz1 - .20 - L / 2 * math.sin(q)) for q in np.linspace(0, math.pi, 9)], c)
        [tuyau('cc_ab', [(x, -W, wz1 - .55), (x, -W - .78, wz1 - .13)], .013, gr, 6) for x in (wx0 - .06, wx1 + .06)]
    boite('cc_fi', (X0 + .06, W - .075, Z0), (X1, W - .06, ZT), uni('#ffe6b0', .8, 0, .10), 0); boite('cc_pi', (X1 - .04, -W + .06, Z0), (X1, W - .06, ZT), uni('#ffd98a', .8), 0); pl = MP.matiere('planches', '#d8904a', .5, (0, 90, 0)); boite('cc_e', (X0 + .10, W - .30, 1.95), (X1 - .06, W - .06, 1.99), pl, .006); boite('cc_e2', (X0 + .10, W - .55, 1.24), (X1 - .06, W - .06, 1.30), pl, .01); boite('cc_e3', (X0 + .10, W - .52, Z0), (X1 - .06, W - .07, 1.24), uni('#fff6e2', .5), .01)
    [(cylindre('cc_po', (x, W - .18, 1.99), .06, .06, .16, uni(c, .3), 16, .008), cylindre('cc_pk', (x, W - .18, 2.15), .062, .062, .03, uni('#e0a040', .3, .6), 16, .004)) for x, c in zip(np.arange(X0 + .25, X1 - .1, .20), ('#e8303a', '#6a3420', '#ffc62e', '#8a5ad0', '#e8803a', '#e8303a', '#6a3420', '#ffc62e', '#4fc05a', '#e8803a', '#e8303a', '#6a3420', '#ffc62e', '#8a5ad0', '#e8803a', '#e8303a', '#6a3420'))]
    [(cylindre('cc_cp', (x, W - .32, 1.30), .20, .20, .05, no, 32, .006), cylindre('cc_cr', (x, W - .32, 1.35), .17, .17, .008, uni('#f0b860', .7), 32, .003)) for x in (-1.6, -.95)]; cylindre('cc_sa', (-.25, W - .32, 1.30), .10, .19, .15, uni('#8fd0ff', .3), 28, .01); cylindre('cc_sp', (-.25, W - .32, 1.43), .165, .165, .01, uni('#fff0c0', .4), 28); tuyau('cc_lo', [(-.22, W - .34, 1.42), (-.02, W - .30, 1.72)], .012, pl, 6)
    # crêpe géante sur le toit, crêpe peinte sur le flanc
    ci = Image.new('RGBA', (900, 900), (0, 0, 0, 0)); _crepe(ImageDraw.Draw(ci), 450, 450, 425); os.makedirs(DV.TMP, exist_ok=True); ci.save(f'{DV.TMP}/crepe.png'); cy = -.35; cylindre('cc_gc', (-.75, cy + .06, ZT + .78), .74, .74, .12, uni('#d8883a', .7), 48, .04, (0, -1, 0)); image('cc_gi', f'{DV.TMP}/crepe.png', 1.46, 1.46, (-.75, cy - .068, ZT + .78), (R90, 0, 0), emit=.15); image('cc_gi2', f'{DV.TMP}/crepe.png', 1.46, 1.46, (-.75, cy + .068, ZT + .78), (R90, 0, math.pi), emit=.15); [tuyau('cc_gs', [(x, cy, ZT + .08), (x, cy, ZT + .35)], .03, gr, 8) for x in (-1.15, -.35)]
    image('cc_ti', affiche('crepes', [('CRÊPES', 170, 110)], 1000, 220, '#e8503a', '#fff6e2', '#fff6e2'), 1.55, .341, (.42, cy - .02, ZT + .34), (R90, 0, 0), emit=.2); boite('cc_tb', (-.38, cy, ZT + .15), (1.22, cy + .05, ZT + .53), uni('#e8503a', .5), .01); image('cc_ti2', affiche('crepes', [('CRÊPES', 170, 110)], 1000, 220, '#e8503a', '#fff6e2', '#fff6e2'), 1.55, .341, (.42, cy + .07, ZT + .34), (R90, 0, math.pi), emit=.2)
    im = Image.new('RGB', (1700, 420), '#ffc21e'); d = ImageDraw.Draw(im); [_crepe(d, x, 210, 150) for x in (210, 1490)]; d.text((850, 215), 'CRÊPES', font=_font(230), fill='#c8402e', anchor='mm'); im.save(f'{DV.TMP}/flanc.png'); image('cc_fl', f'{DV.TMP}/flanc.png', 2.9, .716, (-.55, W + .022, 1.75), (R90, 0, math.pi), emit=.12)
    _l('cc_li', 26, .8, (1, .86, .62), (-.7, -.1, 2.9)); o = groupe(nom, av, pos, cap); o['pancarte'] = ''
    if pancarte: q = a_vendre(pancarte); q.parent = o; q.location = (.92, -W - .05, 2.02); q.rotation_euler.y = math.radians(-4); o['pancarte'] = q.name
    return o


def a_vendre(prix='8 000 €'):
    """Le carton « À VENDRE » : objet à part, on peut le décrocher."""
    os.makedirs(DV.TMP, exist_ok=True); p = affiche('a_vendre', [('À VENDRE', 130, 120), (prix, 190, 320)], 760, 460, '#e4bc80', '#c8202e', '#a8703a'); av = noms(); boite('av_c', (-.33, -.012, -.20), (.33, 0, .20), uni('#c8925a', .9), 0); image('av_i', p, .655, .396, (0, -.020, 0), (R90, 0, 0), emit=.12); [boite('av_s', (s * .27 - .07, -.026, .15), (s * .27 + .07, -.021, .24), uni('#ffe28a', .5), .002) for s in (-1, 1)]; return groupe('a_vendre', av)


VILLE_N = ((-17.6, 4.4, 6.4, '#f0c0a8', '#4a8a4a', 'LIBRAIRIE', '#3fae7a', 1), (-13.2, 4.4, 5.8, '#ffe6b8', '#b8482e', 'BOULANGERIE', '#e8803a', 0), (-8.8, 4.4, 6.9, 'pierre', '#2f7ab0', 'FLEURISTE', '#4a9cf0', 2),
           (-4.4, 5.0, 6.2, '#ffcf9a', '#c8503a', 'CAFÉ CHEZ BRUNO', '#c8503a', 0), (.6, 4.4, 5.7, '#4fa8a4', '#7a3a6a', 'J’ACHÈTE VOS DÉFAUTS', None, 1), (5.0, 4.4, 6.8, '#f7cdb0', '#4a8a4a', 'COIFFEUR', '#e8709a', 0), (9.4, 4.4, 6.0, '#ffe0a0', '#2f62c4', 'POISSONNERIE', '#3f8ed0', 2), (13.8, 4.4, 6.6, 'pierre', '#8a4a9a', 'QUINCAILLERIE', '#c08af0', 1))
VILLE_S = ((-17.6, 4.6, 6.6, '#ffe0a0', '#b8482e', 'ÉPICERIE', '#e8503a', 0), (-13.0, 4.4, 5.9, 'pierre', '#2f62c4', 'JOUETS', '#ffc62e', 2), (-8.6, 4.4, 6.7, '#f4b896', '#3f8f86', 'CINÉMA', '#8a5ac8', 1), (-4.2, 4.2, 5.8, '#cfe0c0', '#4a8a4a', 'MERCERIE', '#7cc048', 0), (0, 4.4, 6.8, '#ffe6b8', '#b8482e', 'CHAUSSURES', '#e8803a', 2), (4.4, 4.6, 6.0, '#f0c0a8', '#2f4486', 'PHOTOS', '#4a9cf0', 0), (9.0, 4.4, 6.5, '#f7d0a0', '#8a4a9a', 'BIJOUX', '#e8709a', 1), (13.4, 4.4, 5.8, 'pierre', '#e0853a', 'JOURNAUX', '#ffc62e', 0))
_ALIAS = {'CAFÉ CHEZ BRUNO': 'CAFÉ DE LA PLACE'}


def _facades(L, k0, nuit_, y=None):
    _v = DV._vitrine; DV._vitrine = lambda t, *a: _v(_ALIAS.get(t, t), *a); av = noms()
    try: [DV._facade(k + k0, s, nuit_) for k, s in enumerate(L)]
    finally: DV._vitrine = _v
    if y is not None: DV._demi_tour(av, y)


def _fonds(nuit_, x=20.5):
    """Les deux bouts de la rue : des maisons en travers, des arbres au-dessus, des collines."""
    for s in (-1, 1):
        for i in range(3):
            a, b = -6 + 6.2 * i, .1 + 6.2 * i; c = ('#ffe0a0', '#f4b896', '#cfe0c0')[(i + (s > 0)) % 3]; m = MP.matiere('crepi', c, .9, varie=.08); h = 5.6 + .5 * i; x0, x1 = (s * x, s * (x + 4)) if s > 0 else (s * (x + 4), s * x); boite('fo_m', (x0, a, 0), (x1, b, h), m, 0); f = s * x; t = uni(DV.TUILES[(i + (s > 0)) % 3][0], .9); quad('fo_t', [(f - s * .4, a, h), (f - s * .4, b, h), (f + s * 2.4, b, h + 1.8), (f + s * 2.4, a, h + 1.8)], t); bois = ('#b8482e', '#2f62c4', '#4a8a4a')[(i + (s > 0)) % 3]
            for u in (.8, 2.7, 4.6):
                for z in (1.0, 3.5): e = nuit_ and (int(u * 3) + int(z)) % 2; boite('fo_f', (min(f - s * .04, f), a + u, z), (max(f - s * .04, f), a + u + .8, z + 1.2), uni('#ffd58a' if e else '#8fc4e8', .3, 0, .9 if e else .12), 0); [boite('fo_v', (min(f - s * .07, f), a + u + d, z), (max(f - s * .07, f), a + u + d + .28, z + 1.2), uni(bois, .7), .01) for d in (-.3, .82)]
        [NT.arbre(f'fa{s}{i}', (s * (x + 6 + i), y, 0), 7.4 + .5 * i, 'ete', i + 3) for i, y in enumerate((-3, 4.5, 11))]


def _mobilier(nuit_, L, B=()):
    P = [DV.Lampe(x, y, nuit_, nuit_) for x, y in L]; [DV.banc(x, y, c) for x, y, c in B]; return P


def rue(sc, heure='jour', camion=True, pancarte='8 000 €', ouvert=False, meubles=True):
    """La rue piétonne : café et boutique côte à côte au nord (y = 9), le camion jaune garé devant la boutique, les autres commerces en face (y = -1)."""
    n = heure == 'nuit'; av0 = noms(); pave = MP.matiere('moellons', '#e0c49a', .62); dal = MP.matiere('dalles', '#ecd2a4', .8); bo = MP.matiere('crepi', '#fff0d0', .5)
    boite('sol', (-20.6, -1, -.12), (20.6, 9, 0), pave, 0); boite('sol_l', (-80, -60, -.4), (80, 70, -.13), uni('#a8b070', .95), 0); [boite('tr', (-20.6, a, -.02), (20.6, b, .10), dal, .02) for a, b in ((7.0, 9), (-1, .7))]; [boite('tb', (-20.6, a, -.02), (20.6, b, .115), bo, .015) for a, b in ((6.88, 7.02), (.68, .82))]; [boite('ri', (-20.6, a, .0), (20.6, a + .34, .006), MP.matiere('dalles', '#d89a78', .4), 0) for a in (2.4, 5.0)]
    _facades(VILLE_N, 0, n); _facades(VILLE_S, 9, n, -1.0); _fonds(n)
    # la boutique : vitre de couleurs au-dessus de la vitrine, bocaux, pancarte sur la porte
    x0, w = .6, 4.4; dr = True; vx0, vx1 = x0 + .50, x0 + w - 1.62; C = ('#ffd36a', '#ff9ac0', '#9adcf8', '#b8f0a0', '#d8b0ff', '#ff8a5a'); m = 9
    [boite('bq_v', (vx0 + (vx1 - vx0) * i / m + .01, 8.80, 1.86), (vx0 + (vx1 - vx0) * (i + 1) / m - .01, 8.83, 2.20), uni(C[(i * 2) % 6], .2, 0, 1.1 if n else .5), .003) for i in range(m)]; [boite('bq_v2', (vx0 + (vx1 - vx0) * i / m + .01, 8.80, .64), (vx0 + (vx1 - vx0) * (i + 1) / m - .01, 8.83, .82), uni(C[(i * 2 + 3) % 6], .2, 0, 1.1 if n else .5), .003) for i in range(m)]
    [DD.bocal(('violet', 'vert', 'rouge', 'bleu', 'jaune', 'rose')[i], (vx0 + .22 + .36 * i, 8.72, .84), .34, True, graine=i) for i in range(6)]
    [boite('bq_s', (vx0 - .12, 8.40, 2.44), (vx1 + .12, 8.98, 2.50), uni('#7a3a6a', .5), .01)]; [cylindre('bq_f', (vx0 + (vx1 - vx0) * i / 12, 8.44, 2.32), .03, .008, .12, uni(C[i % 6], .4), 10) for i in range(13)]
    if meubles: L = ((-7.2, 6.4), (8.2, 6.4), (-2.4, 1.15), (10.8, 1.15), (-13.6, 1.15), (14.8, 6.4)); B = ((-8.2, 1.35, 180), (6.6, 1.35, 180), (-11.4, 6.3, 0))
    else: L, B = (), ()
    from decor_maison_campagne import pot as _pot
    [_pot(f'rp{i}', (x, y, .10), .24, .36, (('#ff5a3a', '#ffb02e', '#e8402e'), ('#c86ae0', '#ffffff', '#a04ac0'), ('#ff7ab0', '#ffffff', '#e8407a'))[i % 3], i + 1) for i, (x, y) in enumerate(((-4.15, 8.35), (.40, 8.40), (5.2, 8.35), (9.6, 8.35), (-8.9, 8.35), (-4.6, -.45), (4.2, -.45), (9.0, -.45)))]
    # terrasse du café
    for i, (x, y) in enumerate(((-3.6, 7.75), (-1.35, 7.75))):
        table_ronde(x, y, .38, .86, '#c8503a'); [siege(f'tc{i}{j}', (x + s * .72, y, .10), -90 * s, '#c8503a', '#fff6e2', 1.12) for j, s in enumerate((-1, 1))]
    [NT.arbre(f'ra{i}', (x, y, 0), h, 'ete', i + 2) for i, (x, y, h) in enumerate(((-10.2, 3.9, 5.4), (12.4, 3.7, 5.6), (-16.4, 4.2, 5.2), (17.2, 4.4, 5.4)))]; [cylindre(f'ra{i}_g', (x, y, -.01), .62, .62, .05, uni('#4a5068', .5, .4), 24, .01) for i, (x, y) in enumerate(((-10.2, 3.9), (12.4, 3.7), (-16.4, 4.2), (17.2, 4.4)))]
    q = noms(); p = affiche('je_paie', [('J’ACHÈTE', 120, 92), ('VOS DÉFAUTS', 120, 212), ('JE PAIE TOUT DE SUITE', 66, 330)], 800, 410, '#fff6e2', '#7a3a6a', '#7a3a6a'); boite('pa_c', (-.36, -.02, -.19), (.36, 0, .19), MP.matiere('planches', '#7a3a6a', .5), .01); image('pa_i', p, .70, .359, (0, -.024, 0), (R90, 0, 0), emit=.25); [tuyau('pa_f', [(s * .24, -.01, .18), (0, -.01, .40)], .006, uni(ENCRE, .6), 5) for s in (-1, 1)]; pan = groupe('pancarte_porte', q, (x0 + w - .90, 8.86, 1.60)); pan.location.z = 2.0
    [setattr(o, 'location', o.location + Vector((0, 0, -.40))) for o in pan.children]   # elle se balance autour de son clou
    DV._guirlandes_ = None; gui(n); DV.souder(av0, garder=('pancarte_porte', 'pa_'))
    LA = _mobilier(n, L, B); c = camion_crepes((2.75, 5.35, 0), 0, pancarte, ouvert) if camion else None
    for s in (0, 1): o = NT.collines(y=(45, 100), large=140, haut=13, graine=4 + s, pal=('#2a2440', '#3e3048') if n else ('#5a9a3a', '#9ac850'))[0]; o.rotation_euler.z = math.pi * s
    return {'camion': c, 'pancarte': pan, 'lampes': LA, 'guichet': (2.05, 3.55, 0), 'nez': (5.55, 5.1, 0), 'flanc': (2.0, 4.2, 1.7), 'devant_cafe': (-.9, 5.6, 0), 'porte_cafe': (-3.5, 8.2, .10), 'porte_b': (4.1, 8.1, .10), 'vitre': (2.0, 8.0, .10), 'milieu': (-1.6, 3.9, 0), 'dedans': (1.75, 5.25, .42), 'loin_o': (-14.5, 4.0, 0), 'loin_e': (15.5, 4.0, 0), 'marchepied': (5.0, 4.0, 0), 'panneau': (3.67, 4.22, 2.02)}


def lumiere(sc, heure='jour'):
    """Jour : soleil haut de midi, qui passe par-dessus les façades d'en face et éclaire le camion."""
    if heure != 'jour': return DV.lumiere(sc, heure)
    NT.ciel(sc, 'jour', force=1.0); NT.soleil(sc, -30, 62, 4.2, '#ffe8bc', .8)


def gui(n):
    """Fils d'ampoules en travers de la rue."""
    fil = uni('#3a3f58', .6); C = ('#ff5a4a', '#ffc62e', '#4fb4ff', '#7ed957', '#ff9a3a')
    for k, (xa, xb) in enumerate(((-6.2, -4.8), (-.2, .8), (6.4, 7.6), (-12.6, -11.6), (12.6, 13.4))):
        P = [(xa + (xb - xa) * u, 9 - 10 * u, 5.4 - 1.0 * 4 * u * (1 - u)) for u in np.linspace(0, 1, 21)]; tuyau('gu_f', P, .012, fil, 6); [boule('gu_a', (q[0], q[1], q[2] - .13), .08, uni('#ffc05a' if n else C[(i + k) % 5], .25, 0, 2.6 if n else .25), (1, 1, 1.15), 10) for i, q in enumerate(P[1:-1])]


CARREFOUR_N = ((-17.6, 4.4, 6.0, '#ffe6b8', '#2f62c4', 'PRESSE', '#4a9cf0', 0), (-13.2, 4.4, 6.6, '#f4b896', '#4a8a4a', 'LÉGUMES', '#7cc048', 1), (-8.8, 4.4, 5.8, 'pierre', '#8a4a9a', 'TISSUS', '#c08af0', 2), (-4.4, 4.4, 6.5, '#e8f4e0', '#2f9a4a', 'PHARMACIE', '#3fae5a', 0), (0, 4.4, 6.0, '#ffe0a0', '#b8482e', 'CHOCOLATS', '#8a5a34', 1), (4.4, 4.4, 6.8, '#f0c0a8', '#2f7ab0', 'BANQUE', '#3f8ed0', 2), (8.8, 4.4, 5.9, '#ffcf9a', '#b8482e', 'FROMAGES', '#ffc62e', 0), (13.2, 4.4, 6.5, 'pierre', '#4a8a4a', 'JARDIN', '#7cc048', 1))


def _repeindre(v, a, b):
    """Change la couleur de la carrosserie d'un véhicule (a → b)."""
    m0 = uni(a, .25, .1).name.split('.')[0]; n = uni(b, .25, .1)
    for o in bpy.data.objects:
        p = o
        while p.parent: p = p.parent
        if p == v.o and o.type == 'MESH':
            for i, m in enumerate(o.data.materials):
                if m and m.name == uni(a, .25, .1).name: o.data.materials[i] = n


def carrefour(sc, heure='soir', heure_pharma='19:52', files=True):
    """Le grand carrefour : route d'est en ouest, passage piéton au milieu (x = 0, de y = -1,6 à y = 5,2), file de voitures arrêtées des deux côtés, pharmacie à horloge verte en face."""
    n = heure == 'nuit'; av0 = noms(); dal = MP.matiere('dalles', '#ecd2a4', .8); bo = MP.matiere('crepi', '#fff0d0', .5); bl = uni('#fffaf0', .8)
    boite('sol_l', (-80, -60, -.4), (80, 70, -.13), uni('#a8b070', .95), 0); boite('ro', (-60, -1.6, -.12), (60, 5.2, 0), uni('#8a8698', .92), 0); [boite('tr', (-20.6, a, -.02), (20.6, b, .10), dal, .02) for a, b in ((5.3, 9), (-5, -1.7))]; [boite('tb', (-20.6, a, -.02), (20.6, b, .115), bo, .015) for a, b in ((5.18, 5.34), (-1.74, -1.58))]
    [boite('zb', (-1.5, y, 0), (1.5, y + .48, .008), bl, 0) for y in np.arange(-1.35, 5.0, .94)]; [boite('ax', (x, 1.72, 0), (x + 1.6, 1.86, .006), bl, 0) for x in np.arange(-19, 19, 3.2) if abs(x + .8) > 3]
    _facades(CARREFOUR_N, 18, n); _facades(VILLE_S, 27, n, -5.0)
    # croix verte et heure de la pharmacie
    cx = -1.6; cr = uni('#2fd06a', .3, 0, 2.2); [boite('ph_x', a, b, cr, .02) for a, b in (((cx - .12, 7.70, 3.35), (cx + .12, 7.82, 4.25)), ((cx - .45, 7.70, 3.68), (cx + .45, 7.82, 3.92)))]; tuyau('ph_p', [(cx, 7.82, 3.8), (cx, 9, 3.8)], .035, uni('#4a5068', .4, .5), 8)
    boite('ph_b', (cx - .62, 7.68, 2.72), (cx + .62, 7.80, 3.26), uni('#1c2a24', .4), .03); hp = image('ph_h', affiche('ph' + heure_pharma.replace(':', ''), [(heure_pharma, 250, 150)], 760, 300, '#12201a', '#4fff9a'), 1.14, .45, (cx, 7.672, 2.99), (R90, 0, 0), emit=1.6)
    # feu tricolore, poteaux
    for x, y, s in ((-2.1, -1.95, 1), (2.1, 5.55, -1)): cylindre('fe_p', (x, y, .10), .05, .045, 2.6, uni('#4a5068', .5, .4), 14); boite('fe_b', (x - .13, y - .11, 2.55), (x + .13, y + .11, 3.25), uni('#2b2b40', .5), .03); [cylindre('fe_l', (x, y - .115, z), .072, .072, .02, uni(c, .3, 0, e), 20, .003, (0, -1, 0)) for z, c, e in ((3.08, '#ff3a3a', 3.5), (2.90, '#6a5a20', 0), (2.72, '#205a30', 0))]
    [pot(f'cp{i}', (x, y, .10), .24, .36, (('#ff5a3a', '#ffb02e', '#e8402e'), ('#c86ae0', '#ffffff', '#a04ac0'))[i % 2], i + 1) for i, (x, y) in enumerate(((-4.3, 8.3), (.2, 8.3), (4.5, 8.3), (8.9, 8.3), (-8.7, 8.3), (3.9, -4.4), (-4.7, -4.4)))]
    for s in (-1, 1):
        for i in range(4): a = 4.9 + 4.6 * i   # au loin la route continue entre des arbres
        [NT.arbre(f'ca{s}{i}', (s * (22 + 3.4 * i), y, 0), 6.6, 'ete', i + 3) for i, y in enumerate((8.5, -5.5, 9.5, -6.0))]
    DV.souder(av0, garder=('ph_h',)); LA = _mobilier(n or heure == 'soir', ((-6.6, 5.75), (6.8, 5.75), (-7.4, -2.1), (7.2, -2.1))); V = []
    if files:
        P = [(-4.2, .1, 0, 'ville', '#e8503a'), (-9.0, .1, 0, 'ville', '#3f8ed0'), (-13.8, .1, 0, 'maire', None), (4.4, 3.5, 180, 'ville', '#ffc62e'), (9.2, 3.5, 180, 'ville', '#54a868'), (14.0, 3.5, 180, 'maire', None)]
        for i, (x, y, c, g, co) in enumerate(P):
            v = VE.voiture((x, y, 0), c, g, f'auto{i}', phares=30); v.o.scale = (1.18,) * 3; V.append(v)
            if co and co != '#e8503a': _repeindre(v, '#e8503a', co)
    for s in (0, 1): o = NT.collines(y=(45, 100), large=140, haut=13, graine=4 + s, pal=('#4a7a3a', '#8ab048'))[0]; o.rotation_euler.z = math.pi * s
    return {'voitures': V, 'lampes': LA, 'pharma': (cx, 7.67, 2.99), 'heure': hp, 'depart': (0, -2.6, .10), 'arrivee': (0, 6.4, .10), 'milieu': (0, 1.8, 0), 'gauche': (-3.0, -2.9, .10), 'droite': (3.0, -2.9, .10)}


def canard(ech=1.0, petit=False, nom='canard'):
    """Un canard en marche vers -Y… blanc à bec orange, foulard bleu ; petit=True : caneton jaune à grosse tête. Origine sous les pattes, la mère fait ~45 cm."""
    av = noms(); c = uni('#ffd84a' if petit else '#fffaf0', .75); c2 = uni('#ffe88a' if petit else '#f0e2c8', .8); o_ = uni('#ff8a1e', .5); n = uni('#22183a', .2); T = 1.25 if petit else 1.0
    boule('cn_c', (0, .02, .17), .125, c, (.88, 1.30, .86), 28); boule('cn_q', (0, .185, .225), .050, c, (.8, 1.3, .8), 16); [boule('cn_a', (s * .098, .035, .185), .082, c2, (.35, 1.25, .72), 18) for s in (-1, 1)]
    if not petit: cylindre('cn_n', (0, -.085, .19), .050, .038, .17, c, 20, .01); cylindre('cn_r', (0, -.085, .245), .056, .050, .028, uni('#3f8ed0', .6), 20, .008)
    z = .30 if petit else .395; y = -.075 if petit else -.090; boule('cn_t', (0, y, z), .072 * T, c, (1, 1, .98), 26); cylindre('cn_b', (0, y - .058 * T, z - .012), .034 * T, .024 * T, .062 * T, o_, 18, .010, (0, -1, -.10)); [(boule('cn_y', (s * .036 * T, y - .056 * T, z + .024 * T), .0165 * T, uni('#ffffff', .3), (1, .6, 1.1), 14), boule('cn_p', (s * .036 * T, y - .066 * T, z + .024 * T), .0095 * T, n, (1, .6, 1.1), 12)) for s in (-1, 1)]
    if petit: [boule('cn_h', (.008 * i, y + .01, z + .078 * T + .010 * i), .012, c, (.6, .6, 1.6), 8) for i in (-1, 0, 1)]
    [(tuyau('cn_j', [(s * .045, .02, .085), (s * .048, .0, .014)], .011, o_, 8), boite('cn_d', (s * .048 - .028, -.050, 0), (s * .048 + .028, .012, .012), o_, .005)) for s in (-1, 1)]; o = groupe(nom, av); o.scale = (ech,) * 3; return o


def canards(f=None, a=None, b=None, p0=(0, -1.0), p1=(0, 5.0), n=9, ecart=.54, ech=1.5):
    """La maman et n petits en file, de p0 vers p1 entre les instants a et b (dandinement). Sans film : posés en file sur le trajet."""
    d = Vector((p1[0] - p0[0], p1[1] - p0[1], 0)); L = d.length; d.normalize(); cap = math.atan2(d.y, d.x) + R90; Q = [canard(ech * 1.15)] + [canard(ech * .78, True, f'caneton{i}') for i in range(n)]
    for i, o in enumerate(Q):
        rec = 0 if i == 0 else .20 + ecart * i; o.rotation_euler.z = cap
        def pos(s, k=i): x = s - (0 if k == 0 else .20 + ecart * k); return Vector((p0[0], p0[1], .01)) + d * x + Vector((-d.y, d.x, 0)) * (.05 * math.sin(k * 2.1) if k else 0)
        if f is None: o.location = pos(L * .8); continue
        ta, tb = f.t(a), f.t(b); i0, i1 = int(ta * f.fps) + 1, int(tb * f.fps) + 2
        for fr in range(i0, i1 + 1, 2): u = (fr - i0) / max(1, i1 - i0); t = fr / f.fps; w = 2 * math.pi * (1.6 if i == 0 else 2.6) * t + i * 1.7; q = pos(L * u); q.z += .012 * ech * abs(math.sin(w)); o.location = q; o.rotation_euler = (0, .13 * math.sin(w), cap + .06 * math.sin(w)); o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_euler', frame=fr)
    return Q[0], Q[1:]


# ---------------------------------------------------------------- chez toi, chez Adrien
def crochets(D, x, z, coul='#2f9a4a', vides=(), ficelles=('#e8303a', '#e8303a')):
    """La planchette « CLÉS » et ses deux crochets, sur le mur nord ; rend [clé 1, clé 2] (objets vides à montrer ou cacher)."""
    boite('cr_p', (x - .34, D - .035, z - .11), (x + .34, D, z + .17), MP.matiere('planches', '#d8904a', .5, (0, 90, 0)), .015); image('cr_e', affiche('cles', [('CLÉS', 110, 70)], 420, 140, '#fff6e2', ENCRE, ENCRE), .34, .113, (x, D - .040, z + .085), (R90, 0, 0), emit=.2); K = []
    for i, s in enumerate((-1, 1)):
        a = x + s * .16; tuyau('cr_c', [(a, D - .035, z - .02), (a, D - .085, z - .03), (a, D - .095, z + .005)], .010, uni('#ffd23a', .25, .8), 8); av = noms(); K.append(cle3d((a, D - .075, z - .03), None if i == 0 else ficelles[i]))
    return K


def cle3d(pos, ficelle='#e8303a', ech=1.0, nom='cle3d'):
    """Une clé qui pend, avec sa ficelle (ou un anneau simple) et son étiquette. Origine = le point d'accroche."""
    av = noms(); do = uni('#ffd23a', .22, .85); y = -.01
    if ficelle: n = 14; tuyau('ck_f', [(.045 * math.sin(math.pi * i / n) * (1 if i else 0), y, -.16 * i / n) for i in range(n + 1)], .007, uni(ficelle, .8), 6); tuyau('ck_f', [(-.045 * math.sin(math.pi * i / n), y, -.16 * i / n) for i in range(n + 1)], .007, uni(ficelle, .8), 6)
    z = -.17 if ficelle else -.03; tuyau('ck_a', [(.045 * math.cos(q), y, z - .035 + .045 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 21)], .013, do, 8); boite('ck_t', (-.012, y - .010, z - .25), (.012, y + .010, z - .075), do, .004); [boite('ck_d', (.010, y - .008, z - b), (.050, y + .008, z - a), do, .003) for a, b in ((.175, .200), (.215, .245))]; o = groupe(nom, av, pos); o.scale = (ech,) * 3; return o


def _lit(x0, y0, L, W, bois, couettes, tete='y'):
    """Lit le long du mur : cadre, matelas, couette rayée, oreiller à la tête (+y)."""
    bo = MP.matiere('planches', bois, .45, (0, 90, 0)); x1, y1 = x0 + W, y0 + L; boite('li_c', (x0, y0, .14), (x1, y1, .42), bo, .03); boite('li_t', (x0 - .03, y1 - .03, .14), (x1 + .03, y1 + .07, 1.20), bo, .035); boite('li_p', (x0 - .03, y0 - .07, .14), (x1 + .03, y0, .74), bo, .03); boite('li_m', (x0 + .03, y0 + .03, .42), (x1 - .03, y1 - .05, .60), uni('#fbf6ff', .9), .05); g = np.random.default_rng(3); n, k = 26, 14; V = []
    for i in range(n + 1):
        for j in range(k + 1): u, v = i / n, j / k; V.append((x0 - .05 + (W + .10) * v, y0 + .02 + (L - .62) * u, .40 + .29 * min(1, 9 * v, 9 * (1 - v)) + .020 * math.sin(6 * u * math.pi) * math.sin(3 * v * math.pi) + .010 * g.random()))
    me = bpy.data.meshes.new('couette'); me.from_pydata(V, [], [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)]); [me.materials.append(uni(c, .9)) for c in couettes]; me.polygons.foreach_set('material_index', [(i // 4) % 2 for i in range(n) for j in range(k)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); NT.lier(bpy.data.objects.new('couette', me)); boule('ore', ((x0 + x1) / 2, y1 - .28, .70), .36, uni('#ffffff', .9), (1.15, .62, .36), 26)


def reveil(pos, coul='#e8503a', ech=1.0, heure='6:59', nom='reveil', cap=0):
    """Gros réveil à deux cloches. Rend (objet, horloge)."""
    av = noms(); c = uni(coul, .35); do = uni('#ffd23a', .25, .8); [tuyau('rv_p', [(s * .05, 0, .06), (s * .085, -.01, 0)], .012, do, 8) for s in (-1, 1)]; [boule('rv_c', (s * .065, 0, .225), .045, do, (1, .8, .75), 16) for s in (-1, 1)]; tuyau('rv_a', [(-.04, 0, .245), (0, 0, .285), (.04, 0, .245)], .009, do, 8); cylindre('rv_b', (0, .045, .125), .108, .108, .085, c, 36, .014, (0, -1, 0)); h = horloge((0, -.032, .125), .082, coul); o = groupe(nom, av, pos, cap); o.scale = (ech,) * 3; h.mettre(heure); return o, h


def chez_toi(sc, crochets_=2, cles=(True, True), chaises=2, bureau=True, crepes=False, porte=0, lit=True, heure='jour'):
    """Ton studio : la porte d'entrée à l'est (le palier derrière), le lit au fond à gauche, la table au milieu, le coin cuisine à l'ouest, des cartons d'habits.
    bureau = lampe et dossiers de couleur sur la table ; crepes = poêle, pâte, assiette de crêpes, une crêpe collée au plafond."""
    X, D, H = 3.3, 3.0, 3.1; soir = heure != 'jour'; mu = MP.matiere('crepi', '#8fb0f4', .8, varie=.07); bo = MP.matiere('planches', '#c8803f', .45, (0, 90, 0)); b2 = MP.matiere('planches', '#e0a05a', .5); cr = uni('#fbf3e6', .55); g = np.random.default_rng(7); R = {}
    _coque(X, D, H, mu, MP.matiere('planches', '#d09a5c', .65), '#ffe8cc'); [boite('pou', (-X, y - .08, H - .16), (X, y + .08, H + .02), MP.matiere('planches', '#a8602e', .5, (0, 90, 0)), .015) for y in (-1.6, 0, 1.6)]; vu = 'haut_nuit' if soir else 'haut_jour'
    def nord():
        _fenetre(D, -.55, 1.05, 1.10, 2.45, vu, '#fbf3e6', '#ffc62e', 1.1 if soir else 1.0, True, 1)
        image('af1', affiche('crepe_r', [('NOTRE CAMION', 92, 80), ('UN JOUR…', 84, 540)], 640, 620, '#ffc62e', '#c8402e', '#ffffff', lambda d, w, h: (d.rounded_rectangle([110, 230, 500, 430], 30, fill='#fff6e2', outline=ENCRE, width=10), d.rounded_rectangle([480, 290, 570, 430], 20, fill='#fff6e2', outline=ENCRE, width=10), d.rectangle([160, 260, 400, 340], fill='#8fcaf0', outline=ENCRE, width=8), [d.ellipse([x, 390, x + 90, 480], fill='#2b2b40', outline=ENCRE, width=8) for x in (150, 430)])), .92, .89, (1.95, D - .012, 1.95), (R90, .03, 0), emit=.15)
        if not lit: return
    _mur(0, nord)
    if lit: _lit(-3.10, .55, 2.25, 1.25, '#c8803f', ('#ff8a5a', '#ffd98a')); boite('tn', (-1.78, 2.30, 0), (-1.30, 2.80, .62), uni('#ff8a5a', .5), .02); boite('tn_t', (-1.73, 2.28, .30), (-1.35, 2.31, .52), uni('#ffa27a', .5), .012); boule('tn_b', (-1.54, 2.265, .41), .02, uni('#ffd23a', .3, .6), seg=10); R['reveil'], R['reveil_h'] = reveil((-1.54, 2.50, .62), '#e8503a', 1.15, '6:59', cap=-20)
    def est():   # la porte du palier et la planchette aux clés
        R['porte'] = _porte(D_ := X, -1.35, -.29, 2.50, '#2f9a4a', ouverte=porte, nom='porte_entree')
        if porte: image('po_vue', _palier_vu(), 1.06, 2.50, (-.82, X - .008, 1.25), (R90, 0, 0), emit=.35)
        if crochets_: R['cles'] = crochets(X, .42, 1.72)
        tuyau('pt', [(1.35, X - .06, 1.95), (2.5, X - .06, 1.95)], .02, bo, 8); [(tuyau('pt_c', [(1.5 + .3 * i, X - .06, 1.95), (1.5 + .3 * i, X - .16, 1.93), (1.5 + .3 * i, X - .17, 1.99)], .012, uni('#ffd23a', .3, .6), 8), cylindre('pt_v', (1.5 + .3 * i, X - .15, 1.06), .15, .07, .86, uni(c, .9), 16, .03)) for i, c in enumerate(('#2f7a4a', '#e8a03a', '#7a5ac8', '#e8503a'))]
    _mur(-90, est)
    def ouest():   # coin cuisine (côté sud du mur ouest)
        x0, x1 = -2.95 + .10, -.35; boite('ku', (-2.85, X - .66, 0), (-.40, X, .95), uni('#fff6e2', .5), .015); [boite('ku_p', (-2.78 + .60 * i, X - .68, .10), (-2.24 + .60 * i, X - .65, .86), uni('#3fb0a8', .5), .014) and boule('ku_b', (-2.32 + .60 * i, X - .70, .66), .022, uni('#ffd23a', .3, .6), seg=10) for i in range(4)]; boite('ku_h', (-2.88, X - .70, .95), (-.37, X, 1.01), bo, .012)
        boite('ku_c', (-2.86, X - .02, 1.01), (-.38, X - .004, 1.62), MP.matiere('damier', None, .3, varie=.03), 0); boite('pl_q', (-1.20, X - .56, 1.01), (-.55, X - .08, 1.035), uni('#22202e', .3), .01); [cylindre('pl_g', (-1.04 + .32 * i, X - .32, 1.035), .12, .12, .008, uni('#4a4458', .5), 24, .002) for i in range(2)]
        boite('ev', (-2.55, X - .54, .975), (-1.95, X - .14, 1.018), uni('#c8d8e8', .2, .5), .02); tuyau('ev_r', [(-2.25, X - .08, 1.01), (-2.25, X - .08, 1.32), (-2.25, X - .28, 1.36), (-2.25, X - .32, 1.26)], .018, uni('#c8d0e0', .15, .8), 10)
        boite('eh', (-2.85, X - .32, 1.95), (-.40, X, 2.0), bo, .01); [cylindre('as', (-2.68 + .26 * i, X - .15, 2.0), .10, .10, .012 + .01 * (i % 2), uni(('#ffffff', '#cfe6ff', '#ffe0e4')[i % 3], .3), 24, .004) if i % 2 else cylindre('po', (-2.68 + .26 * i, X - .15, 2.0), .075, .075, .20, uni(('#e8503a', '#ffb21e', '#8a5ad0')[i % 3], .3), 20, .008) for i in range(9)]
        frigo((.10, X - .02), None, '#ff8a5a')
    _mur(90, ouest)
    def sud():
        image('af2', affiche('bol', [('ON EST', 110, 130), ('SAMEDI', 150, 280), ('ÇA VA.', 120, 420)], 620, 540, '#e8503a', '#fff6e2', '#fff6e2'), .84, .73, (-1.9, D - .012, 1.95), (R90, -.03, 0), emit=.15); boite('et', (-.7, D - .30, 1.62), (1.3, D, 1.67), bo, .01); [boite('liv', (-.62 + .075 * i, D - .24, 1.67), (-.56 + .075 * i, D - .05, 1.67 + g.uniform(.22, .32)), uni(('#e8503a', '#3f7ac8', '#2f9a4a', '#ffc21e', '#8a5ad0')[i % 5], .7), .004) for i in range(12)]; pot('eg', (.85, D - .15, 1.67), .08, .13, ('#58ae50', '#3f8f2c', '#8fd06a'), 4, '#ffc62e')
        [VI.colis((1.9 + .55 * (i % 2), D - .42, .46 * (i // 2)), (.52, .46, .44), 5 * (-1) ** i, '#3f9a94', texte=False) for i in range(3)]; image('hab', affiche('habits', [('HABITS', 100, 60)], 380, 120, '#fff6e2', ENCRE), .32, .10, (1.9, D - .655, .22), (R90, 0, 0), emit=.15)
        cylindre('pb', (-3.0, D - .36, 0), .19, .23, .62, uni('#8a94a8', .4, .3), 28, .012); cylindre('pb_b', (-3.0, D - .36, .60), .24, .24, .03, uni('#5a6478', .4, .3), 28, .008)
    _mur(180, sud)
    # la table au milieu
    TX, TY = .55, .05; ta = MP.matiere('planches', '#e0a05a', .5, (0, 90, 0)); boite('tb', (TX - .82, TY - .50, .90), (TX + .82, TY + .50, .96), ta, .02); [cylindre('tb_p', (TX + a * .72, TY + b * .40, 0), .035, .045, .90, bo, 14, .005) for a in (-1, 1) for b in (-1, 1)]; [boite('tb_t', (TX - .74, TY + s * .42 - .015, .78), (TX + .74, TY + s * .42 + .015, .90), bo, .006) for s in (-1, 1)]
    PL = ((-1.10, .0, -90), (1.10, .0, 90), (0, .84, 0)); R['chaises'] = [siege(f'ch{i}', (TX + dx, TY + dy, 0), c, '#c8803f', ('#ffc62e', '#e8503a', '#3f9a72')[i]) for i, (dx, dy, c) in enumerate(PL[:chaises])]
    if bureau:
        lampe_table((TX + .62, TY + .30, .96), '#ffd86a'); [boite('dos', (TX - .74 + .02 * (i % 2), TY + .02, .96 + .045 * i), (TX - .34 + .02 * (i % 2), TY + .40, .998 + .045 * i), uni(c, .5), .008) for i, c in enumerate(('#e8503a', '#3f8ed0', '#ffc62e', '#3fae5a', '#8a5ad0'))]; cylindre('cra', (TX + .30, TY + .34, .96), .045, .05, .12, uni('#3f9a94', .4), 18, .005); [tuyau('cra_c', [(TX + .30, TY + .34, 1.02), (TX + .30 + .05 * math.cos(a), TY + .34 + .04 * math.sin(a), 1.19)], .008, uni(c, .5), 6) for a, c in ((0, '#e8503a'), (2, '#ffc62e'), (4, '#3f8ed0'))]
        R['dossier'] = dossier((TX + .05, TY - .12, .962), -6)
    if crepes:
        cylindre('pt_', (-3.3 + .32, -.72, 1.043), .15, .17, .045, uni('#22202e', .4), 28, .008); tuyau('pt_m', [(-2.98 + .16, -.72, 1.08), (-2.48, -.72, 1.12)], .018, uni('#22202e', .4), 8); cylindre('pt_c', (-2.98, -.72, 1.076), .135, .135, .008, uni('#f4c060', .7), 28, .002); cylindre('sal', (-2.95, -1.60, 1.01), .10, .19, .15, uni('#e8503a', .3), 28, .01); cylindre('sal_p', (-2.95, -1.60, 1.14), .165, .165, .01, uni('#fff0c0', .4), 28)
        pile_crepes((TX + .05, TY + .12, .962), 9); g2 = crepe3d((-1.55, -.55, H - .012), .27); g2.rotation_euler.x = math.pi; R['crepe_plafond'] = g2; [cylindre('as_t', (TX + dx, TY + dy, .962), .15, .15, .012, uni('#ffffff', .3), 28, .004) for dx, dy in ((-.56, -.05), (.56, .02), (-.05, -.32))]
    [cylindre('tap', (TX, TY, .001 + .003 * i), R_, R_, .005, uni(c, .95), 64) for i, (R_, c) in enumerate(((1.62, '#5a4ab8'), (1.46, '#ff8a5a'), (1.28, '#ffd98a')))]; pot('pl', (2.95, 2.65, 0), .22, .40, ('#58ae50', '#3f8f2c', '#8fd06a'), 5, '#e8503a')
    _suspension(TX, TY, H, '#ff8a5a', 2.45, 6 if soir else 4); e = (1, .85, .62) if soir else (1, .96, .88); k = .82 if soir else 1; _l('ct_h', 118 * k, 2.4, e, (.2, 0, 3.0)); _l('ct_n', 34 * k, 2.0, e, (-1.6, 1.9, 2.9)); _l('ct_f', 12 if soir else 58, 1.4, (.55, .66, 1) if soir else (.9, .96, 1), (.25, 2.8, 1.9), (88, 0, 0)); _l('ct_d', 66 * k, 2.4, e, (0, -2.6, 2.6), (56, 0, 0))
    return {**R, 'milieu': (.4, -1.2, 0), 'entree': (2.45, -.82, 0), 'table': (TX, TY, .97), 't_o': (TX - 1.05, TY, 0), 't_e': (TX + 1.05, TY, 0), 't_n': (TX, TY + .80, 0), 't_s': (TX, TY - .92, 0), 'lit': (-2.45, 1.45, .66), 'cote_lit': (-1.55, 1.0, 0), 'cuisine': (-2.05, -1.05, 0), 'crochets': (X - .08, .42 * -1, 1.72), 'crochet_dev': (2.55, -.42, 0), 'poubelle': (-X + .3, -2.6, 0), 'fenetre': (.25, 2.3, 0)}


def _palier_vu():
    """Le palier vu depuis un appartement, par la porte ouverte."""
    return DD._couloir('palier_v', '#ffd9a0', '#c8a070', '#3f6fd0', False)


def dossier(pos, cap=0, coul='#3f8ed0', titre='CRÊPES'):
    """Un dossier parfaitement relié, titre au milieu."""
    av = noms(); boite('do', (-.17, -.23, 0), (.17, .23, .028), uni(coul, .45), .006); boite('do_p', (-.16, -.222, .006), (.176, .222, .022), uni('#fffaf0', .8), .002); image('do_t', affiche('dos_' + titre[:4], [(titre, 110, 80), ('PLAN COMPLET', 48, 170)], 420, 230, '#fff6e2', ENCRE, ENCRE), .25, .137, (0, .06, .030), (0, 0, 0), emit=.2); [tuyau('do_s', [(-.172, y, -.002), (-.185, y, .014), (-.172, y, .032)], .006, uni('#c8d0e0', .3, .6), 6) for y in np.arange(-.19, .20, .055)]; return groupe('dossier', av, pos, cap)


def crepe3d(pos, r=.16, cap=0):
    av = noms(); g = np.random.default_rng(int(abs(pos[0] * 97 + r * 100)) % 50); cylindre('cp', (0, 0, 0), r, r, .008, uni('#e8a848', .7), 36, .003); cylindre('cp2', (0, 0, .008), r * .9, r * .9, .002, uni('#f8cc78', .8), 36); [cylindre('cp3', (r * .7 * math.sqrt(g.random()) * math.cos(a), r * .7 * math.sqrt(g.random()) * math.sin(a), .0095), r * .07, r * .07, .002, uni('#d8903a', .8), 10) for a in g.uniform(0, 6.3, 12)]; return groupe('crepe', av, pos, cap)


def pile_crepes(pos, n=8, r=.16):
    av = noms(); x, y, z = pos; cylindre('pc_a', (0, 0, 0), r * 1.35, r * 1.5, .018, uni('#8fd0ff', .3), 36, .006); g = np.random.default_rng(4); [setattr(crepe3d((g.uniform(-.008, .008), g.uniform(-.008, .008), .018 + .0105 * i), r * g.uniform(.96, 1.03), g.uniform(0, 360)), 'name', f'pc{i}') for i in range(n)]; return groupe('pile_crepes', av, pos)


def frigo(p, photo=None, coul='#8fd0c8', nom='frigo'):
    """Frigo rond des années 50 contre le mur nord ; p = (x, y du mur). photo = image tenue par deux aimants."""
    x, D = p; c = uni(coul, .3); gr = uni('#d8e0ea', .2, .7); boite(nom, (x - .40, D - .68, .06), (x + .40, D, 2.02), c, .09); boite('fr_l', (x - .395, D - .69, 1.40), (x + .395, D - .665, 1.42), uni(ENCRE, .5), .002); [tuyau('fr_p', [(x + .30, D - .69, a), (x + .30, D - .75, a + .03), (x + .30, D - .75, b - .03), (x + .30, D - .69, b)], .018, gr, 8) for a, b in ((.95, 1.32), (1.50, 1.75))]; boite('fr_m', (x - .22, D - .695, 1.80), (x + .02, D - .68, 1.86), gr, .006); [cylindre('fr_d', (x + s * .3, D - .3, 0), .03, .03, .07, uni('#2b2b40', .5), 12) for s in (-1, 1)]
    if photo: image('fr_i', photo, .44, .372, (x - .10, D - .697, 1.17), (R90, .05, 0), emit=.2); [boule('fr_a', (x - .10 + s * .17, D - .705, 1.33), .022, uni(q, .3), (1, .5, 1), 12) for s, q in ((-1, '#e8503a'), (1, '#ffc62e'))]


def chez_adrien(sc, desordre=False, photo=False, reveils=False, avec_armoire=True, heure='jour', porte=0, chaise_=True):
    """Le studio d'Adrien : presque vide. Une chaise, une assiette, un verre ; ton armoire debout au milieu ; la porte du palier (œilleton) à l'ouest ; le lit et le frigo au fond."""
    X, D, H = 3.3, 3.0, 3.1; soir = heure != 'jour'; mu = MP.matiere('crepi', '#c4dcea', .8, varie=.05); bo = MP.matiere('planches', '#b89a78', .45, (0, 90, 0)); g = np.random.default_rng(9); R = {}; vu = 'haut_nuit' if soir else 'haut_jour'
    _coque(X, D, H, mu, MP.matiere('planches', '#d8b888', .6), '#fbf6ee')
    def nord():
        _fenetre(D, -.30, 1.10, 1.10, 2.45, vu, '#fbf3e6', '#8fb0d8', 1.1 if soir else 1.0, True, 1); frigo((2.15, D), photo_quiz() if photo else None, '#a8d8e8')
    _mur(0, nord); _lit(-3.05, .50, 2.25, 1.15, '#b89a78', ('#8fb0d8', '#a8c4e4'))
    if reveils: R['reveils'] = [reveil((-1.70 + .30 * (i % 6), 2.62, .56), c, 1.0, '15:58', f'reveil{i}') for i, c in enumerate(('#e8503a', '#3f8ed0', '#ffc62e', '#3fae5a', '#8a5ad0', '#ff7ab0'))]; boite('rb', (-1.90, 2.42, .50), (-.02, 2.85, .56), bo, .012); [boite('rb_p', (x, 2.46, 0), (x + .05, 2.80, .50), bo, .006) for x in (-1.86, -.12)]
    def ouest():
        R['porte'] = DD._porte_palier(X, -.53, '#3f6fd0', 'porte_ad', '13', porte, dedans=_palier_vu() if porte else None); boite('ver', (.35, X - .085, 1.10), (.46, X - .055, 1.24), uni('#c8d0e0', .25, .8), .006); cylindre('trou', (.405, X - .086, 1.13), .012, .012, .006, uni('#22183a', .5), 10, 0, (0, -1, 0)); [tuyau('pm', [(1.1 + .25 * i, X - .02, 1.95), (1.1 + .25 * i, X - .10, 1.95), (1.1 + .25 * i, X - .12, 2.0)], .012, uni('#c8d0e0', .3, .6), 6) for i in range(3)]; cylindre('mt', (1.1, X - .12, .95), .19, .09, 1.0, uni('#5a6a8a', .9), 18, .03)
    _mur(90, ouest)
    TX, TY = 1.35, -.55; ta = MP.matiere('planches', '#d8c0a0', .5, (0, 90, 0)); boite('tb', (TX - .50, TY - .38, .90), (TX + .50, TY + .38, .95), ta, .015); [cylindre('tb_p', (TX + a * .42, TY + b * .30, 0), .028, .034, .90, bo, 12, .004) for a in (-1, 1) for b in (-1, 1)]
    cylindre('as', (TX - .06, TY, .95), .15, .15, .012, uni('#ffffff', .3), 32, .004); cylindre('as2', (TX - .06, TY, .962), .10, .10, .002, uni('#e4eef6', .3), 32); cylindre('ve', (TX + .22, TY + .12, .95), .034, .044, .13, uni('#a8d4e8', .12), 20, .004); [boite('cou', (TX - .06 + s * .21 - .008, TY - .10, .951), (TX - .06 + s * .21 + .008, TY + .10, .957), uni('#c8d0e0', .25, .8), .003) for s in (-1, 1)]
    if chaise_: R['chaise'] = siege('la_chaise', (TX - .78, TY, 0), -90, '#b89a78', '#8fb0d8')
    if avec_armoire: a = DD.armoire((0, 0, 0)); a.rotation_euler = (0, -R90, 0); a.location = (.0 - .25 + .46, 1.35, 1.25); R['armoire'] = a
    def est(): boite('et', (-1.8, X - .30, 1.55), (.2, X, 1.60), bo, .01); [boite('li', (-1.72 + .062 * i, X - .24, 1.60), (-1.67 + .062 * i, X - .05, 1.86), uni('#e8e0d0' if i % 3 else '#a8c4e4', .8), .003) for i in range(14)]; cadre('vide', (1.35, X, 1.95), .60, .46, affiche('mer', [], 600, 460, '#cfe6f4', dessin=lambda d, w, h: (d.rectangle([0, 270, w, h], fill='#8fb8d8'), d.line([(0, 270), (w, 270)], fill='#fbf6ee', width=6))), bois='#b89a78', emit=.12)
    _mur(-90, est)
    def sud(): boite('et', (-2.6, D - .42, .0), (-1.3, D, .80), uni('#e8e0d0', .6), .015); [boite('et_t', (-2.54, D - .435, .06 + .25 * i), (-1.36, D - .415, .28 + .25 * i), uni('#f4efe4', .6), .01) for i in range(3)]; [cylindre('chs', (-2.45 + .20 * i, D - .22, .80), .055, .055, .09, uni(('#fff6e2', '#a8c4e4')[i % 2], .9), 14, .02) for i in range(5)]
    _mur(180, sud)
    if desordre:   # tes défauts à l'œuvre : une moitié de la pièce est sens dessus dessous
        P = ((-1.9, -1.6), (-1.2, -2.2), (-2.5, -1.0), (-.7, -1.5), (-1.5, -.8), (.1, -2.3), (-2.6, -2.2), (2.7, -1.9), (.7, -1.7)); [(boule('ds', (x, y, .05), .22, uni(c, .95), (1.2, .8, .26), 14)) for (x, y), c in zip(P, ('#5a6a8a', '#fff6e2', '#a8c4e4', '#e8503a', '#fff6e2', '#8fb0d8', '#5a6a8a', '#fff6e2', '#ffc62e'))]
        [VI.colis((x, y, z), t, c, '#8fb0d8', texte=False) for x, y, z, t, c in ((-2.75, -.35, 0, (.5, .4, .3), 14), (-2.7, -.38, .3, (.36, .3, .24), -20), (2.6, .55, 0, (.46, .4, .32), 8))]; [boite('dl', (-1.0 + .5 * i, -1.0 - .3 * (i % 3), 0), (-.72 + .5 * i, -.80 - .3 * (i % 3), .03), uni(('#e8e0d0', '#a8c4e4', '#ffc62e')[i % 3], .8), .003) for i in range(4)]; boite('tir', (-2.0, -2.35, 0), (-1.2, -1.95, .20), uni('#f4efe4', .6), .01); boite('bpl', (TX + .10, TY - .30, .95), (TX + .36, TY - .12, .99), uni('#cfe6ff', .3), .01); boite('beu', (TX + .14, TY - .27, .99), (TX + .30, TY - .15, 1.04), uni('#ffe27a', .5), .012)
    else: boite('bpl', (TX + .16, TY - .30, .95), (TX + .40, TY - .14, .97), uni('#cfe6ff', .3), .008); boite('beu', (TX + .19, TY - .27, .97), (TX + .35, TY - .17, 1.03), uni('#ffe27a', .5), .012)
    _suspension(.6, -.6, H, '#a8c4e4', 2.60, 6 if soir else 4); e = (1, .88, .70) if soir else (.98, .98, .95); k = .80 if soir else 1; _l('ad_h', 112 * k, 2.4, e, (.2, -.3, 3.0)); _l('ad_f', 12 if soir else 58, 1.4, (.55, .66, 1) if soir else (.88, .95, 1), (.4, 2.8, 1.9), (88, 0, 0)); _l('ad_d', 62 * k, 2.4, e, (0, -2.6, 2.6), (56, 0, 0))
    return {**R, 'porte_p': (-2.55, .0, 0), 'oeil': (-X + .08, 0, 1.82), 'milieu': (-.6, -1.1, 0), 'chaise_p': (TX - .78, TY, .52 * 1.24), 'assis': (TX - .70, TY, 0), 'table': (TX, TY, .96), 't_s': (TX, TY - .85, 0), 't_e': (TX + .85, TY, 0), 'arm': (.2, 1.0, 1.4), 'arm_g': (-.75, .75, 0), 'lit': (-2.4, 1.2, .62), 'bord_lit': (-1.62, 1.35, 0), 'frigo': (2.15, D - .7, 1.2), 'a_frigo': (2.1, 1.55, 0)}


VUES_TEST = {'cafe': [((-.4, -2.9, 1.8), (.0, 3.2, 1.45), 22), ((-.8, -.6, 1.7), (2.6, 1.9, 1.3), 28), ((2.9, 2.4, 1.8), (-2.2, -2.2, 1.2), 22), ((1.7, .2, 1.7), (-3.9, -.5, 1.8), 26)], 'rue': [((-.4, .4, 1.75), (2.6, 8, 2.1), 24), ((6.8, 1.4, 1.8), (1.4, 6.2, 1.7), 26), ((3.4, 3.2, 1.7), (4.4, 8.9, 1.9), 26), ((-8, 3.4, 1.8), (6, 5, 2.0), 26), ((2.0, 7.2, 1.7), (-1.0, -1, 2.0), 24)],
             'carrefour': [((.6, -4.3, 1.8), (-.4, 7, 2.0), 24), ((-1.6, 5.9, 1.5), (3.2, -1, 1.1), 26), ((1.0, 4.6, 1.6), (-1.7, 7.8, 2.9), 34)], 'toi': [((-.2, -2.7, 1.8), (.3, 2.6, 1.3), 22), ((-1.7, 1.2, 1.7), (3.0, -.6, 1.4), 24), ((2.6, .8, 1.8), (-3.0, -.6, 1.2), 24), ((.2, 2.5, 1.7), (.4, -2.8, 1.3), 22)], 'adrien': [((-.4, -2.7, 1.8), (.5, 2.6, 1.3), 22), ((2.6, -1.9, 1.7), (-3, .4, 1.3), 24), ((-2.4, -1.4, 1.7), (2.4, 1.6, 1.2), 24)], 'camion': [((-1.2, -5.0, 1.8), (0, 0, 1.75), 28), ((4.2, -3.6, 1.7), (.3, 0, 1.7), 28), ((-.6, -2.0, 1.95), (-.6, 1, 1.9), 26)]}


def _rendre(sc, vues, out, nom, pct):
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1920, 1080; r.resolution_percentage = pct; c = sc.cycles; c.samples = 6; c.use_denoising = True; c.denoising_quality = 'FAST'; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for i, (p, v, l) in enumerate(vues): k = bpy.data.cameras.new('c'); k.lens = l; o = NT.lier(bpy.data.objects.new('c', k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/{nom}{i}.jpg'; bpy.ops.render.render(write_still=True); print(nom, i, flush=True)


if __name__ == '__main__':
    import sys, time
    q, out = sys.argv[1:3]; pct = int(sys.argv[3]) if len(sys.argv) > 3 else 40; h = sys.argv[4] if len(sys.argv) > 4 else 'jour'; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; t = time.time()
    if q == 'cafe': cafe(sc, 12, 'mur' if h == 'jour' else 'dos', None if h == 'jour' else (14, 14), 4, h); VI.lumiere(sc, h)
    elif q == 'rue': rue(sc, h, ouvert=h == 'jour'); lumiere(sc, h)
    elif q == 'carrefour': carrefour(sc, h); canards(); DV.lumiere(sc, h)
    elif q == 'toi': chez_toi(sc, heure=h, crepes=h == 'jour', bureau=h != 'jour', chaises=3); VI.lumiere(sc, h)
    elif q == 'adrien': chez_adrien(sc, h != 'jour', True, h != 'jour', heure=h); VI.lumiere(sc, h)
    elif q == 'camion': boite('s', (-20, -20, -.1), (20, 20, 0), uni('#d8c0a0', .9), 0); camion_crepes(); DV.lumiere(sc, 'jour')
    print('décor', round(time.time() - t, 1), 's', len(bpy.data.objects), 'objets', flush=True); V = VUES_TEST[q]
    if len(sys.argv) > 5: V = [V[int(i)] for i in sys.argv[5].split(',')]
    _rendre(sc, V, out, f'{q}_{h}_', pct)
