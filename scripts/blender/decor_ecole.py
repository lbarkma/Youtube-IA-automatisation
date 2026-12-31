"""Classe de maternelle façon TOI (31/12, longue « MAMIE ») : vraie pièce à quatre murs, tout à hauteur d'enfant.

    import decor_ecole as EC
    P = EC.maternelle(sc, dessins=2, enzo='etiquette' | 'vide', soir=False, mur=()) ; EC.lumiere(sc, 'jour' | 'soir')
Repères : mur du tableau au nord (y = +D), fenêtres à l'est, porte-manteaux à l'ouest, porte et dessins au sud. Tables rondes basses, petites chaises (siège à z = SIEGE).
Rend : 'maitresse' (devant le tableau), 'chaises' (18 places d'assis), 'leo' (sa place d'assis), 'leo_s' (debout à sa place), 'file' (18 places en file devant le tableau), 'patere_enzo', 'tableau',
'mur_d' (bout de mur bleu à droite du tableau, à hauteur d'enfant), 'pc_g' et 'pc_d' (les deux petites chaises des parents).
`nombre_craie(texte, L)` : image transparente d'un nombre dessiné à la craie par un enfant. `craie(nom, texte, x, z, h)` : le pose sur le mur du tableau.
Contrôle : python decor_ecole.py sortie [pct] [jour|soir] [n° de vues]
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter

import decor_village as DV
import decor_village_interieurs as VI
import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import boule
from decor_village import affiche, groupe, noms
from decor_village_interieurs import _coque, _l, _mur, _porte, _suspension, cadre

R90 = math.pi / 2; ENCRE = '#2b2470'; X, D, H = 4.6, 3.9, 3.05; SIEGE = .31; TAB = .50
VUES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exemples', 'mamie', 'vues')
VIFS = ('#e8503a', '#ffc62e', '#3f8ed0', '#5ac05a', '#8a5ad0', '#ff8ab0', '#ff9a3a', '#3fb8b0')
PRENOMS = ('LÉO', 'LINA', 'KARIM', 'ZOÉ', 'ENZO', 'MIA', 'TOM', 'NOUR', 'HUGO', 'ROSE', 'SAMI', 'JADE')


# ---------------------------------------------------------------- petites images peintes
def _cour(soir=False):
    """La cour vue par les fenêtres : ciel, collines, grand arbre, toboggan, barrière de couleurs. Peinte une fois, rangée avec la longue."""
    p = os.path.join(VUES, f"cour_{'soir' if soir else 'jour'}.jpg")
    if os.path.exists(p): return p
    os.makedirs(VUES, exist_ok=True); W, h = 1600, 1000; g = np.random.default_rng(4); y = np.linspace(0, 1, h)[:, None, None]
    a, b = (np.array(c, float) for c in (((70, 150, 235), (205, 238, 255)) if not soir else ((92, 70, 150), (255, 176, 110)))); im = Image.fromarray(np.broadcast_to((a + (b - a) * np.clip(y * 1.5, 0, 1)), (h, W, 3)).astype(np.uint8).copy())
    def flou(fn, r):
        c = Image.new('RGBA', (W, h), (0, 0, 0, 0)); fn(ImageDraw.Draw(c)); im.paste(c.filter(ImageFilter.GaussianBlur(r)), (0, 0), c.filter(ImageFilter.GaussianBlur(r)))
    n = '#ffffff' if not soir else '#ffd0b8'
    flou(lambda d: [d.ellipse([x + dx - r, yy + dy - r * .7, x + dx + r, yy + dy + r * .7], fill=n) for x, yy in ((260, 200), (980, 140), (1380, 260)) for dx, dy, r in ((-90, 20, 60), (-20, -10, 85), (70, 12, 70), (130, 30, 45))], 7)
    flou(lambda d: (d.ellipse([-300, 520, 900, 1100], fill='#5aa84a' if not soir else '#4a6a5a'), d.ellipse([600, 560, 2000, 1200], fill='#74be54' if not soir else '#5a7a5a')), 3)
    def arbre(d, x, y0, s):
        d.polygon([(x - 24 * s, y0), (x + 24 * s, y0), (x + 14 * s, y0 - 260 * s), (x - 14 * s, y0 - 260 * s)], fill='#8a5a3a')
        for c, k in (('#2f7a34', 1.0), ('#4aa03e', .86), ('#7cc84e', .60)): [d.ellipse([x + s * (150 * math.cos(q) * k - 90 * k) - (1 - k) * 60 * s, y0 - s * (330 + 90 * math.sin(q) * k + 80 * k) - (1 - k) * 50 * s, x + s * (150 * math.cos(q) * k + 90 * k) - (1 - k) * 60 * s, y0 - s * (330 + 90 * math.sin(q) * k - 80 * k) - (1 - k) * 50 * s], fill=c) for q in np.arange(0, 6.2, .7)]
    flou(lambda d: (arbre(d, 330, 800, 1.35), arbre(d, 1330, 760, 1.0)), 2)
    def jeu(d):
        d.line([(760, 830), (760, 520)], fill='#e8503a', width=22); d.line([(840, 830), (840, 520)], fill='#e8503a', width=22); [d.line([(760, q), (840, q)], fill='#ffc62e', width=14) for q in range(560, 830, 52)]; d.polygon([(745, 430), (855, 430), (800, 360)], fill='#ffc62e'); d.rectangle([752, 430, 848, 540], fill='#3f8ed0')
        d.line([(850, 540), (930, 600), (1030, 760), (1130, 800)], fill='#b4e0ff', width=46, joint='curve'); d.line([(850, 520), (930, 580), (1035, 742), (1135, 782)], fill='#5ab4f0', width=12, joint='curve')
    flou(jeu, 1.6); d = ImageDraw.Draw(im); [d.rounded_rectangle([x, 830 - 14 * (i % 2), x + 52, 1000], 20, fill=VIFS[i % 8]) for i, x in enumerate(range(-10, 1600, 74))]; d.rectangle([0, 900, 1600, 922], fill='#fff6e2'); im.save(p, quality=92); return p


def _dessin(i):
    """Un dessin d'enfant (soleil, maison, bonhomme, poisson, fleur, arc-en-ciel) au feutre, trait tremblé."""
    os.makedirs(DV.TMP, exist_ok=True); p = f'{DV.TMP}/enfant_{i}.png'; g = np.random.default_rng(i * 7 + 3); im = Image.new('RGB', (420, 320), ('#fffdf4', '#fff4d8', '#eaf6ff', '#ffeef4')[i % 4]); d = ImageDraw.Draw(im); q = lambda: g.uniform(-6, 6); L = lambda P, c, w=9: d.line([(x + q(), y + q()) for x, y in P], fill=c, width=w, joint='curve'); k = i % 6; c = VIFS[(i * 3) % 8]
    rond = lambda x, y, r, c, f=None: d.ellipse([x - r + q(), y - r + q(), x + r + q(), y + r + q()], outline=c, fill=f, width=9)
    if k == 0: rond(90, 80, 38, '#ffb21e', '#ffd84a'); [L([(90 + 50 * math.cos(a), 80 + 50 * math.sin(a)), (90 + 74 * math.cos(a), 80 + 74 * math.sin(a))], '#ffb21e') for a in np.arange(0, 6.2, .8)]; L([(190, 280), (190, 170), (260, 110), (330, 170), (330, 280), (190, 280)], '#e8503a'); L([(245, 280), (245, 220), (280, 220), (280, 280)], '#3f8ed0'); L([(10, 285), (410, 285)], '#5ac05a', 14)
    elif k == 1: [(rond(x, 90, 34, ENCRE, '#fff0e0'), L([(x, 126), (x, 210)], cc, 14), L([(x - 45, 150), (x, 160), (x + 45, 150)], cc), L([(x - 30, 282), (x, 210), (x + 30, 282)], cc), d.ellipse([x - 16, 80, x - 8, 90], fill=ENCRE), d.ellipse([x + 8, 80, x + 16, 90], fill=ENCRE), d.arc([x - 16, 84, x + 16, 110], 20, 160, fill='#e8503a', width=6)) for x, cc in ((120, c), (290, '#8a5ad0'))]
    elif k == 2: d.ellipse([110, 100, 300, 220], outline=c, fill='#ffd0a0', width=10); L([(300, 160), (360, 110), (360, 210), (300, 160)], c); d.ellipse([145, 135, 165, 155], fill=ENCRE); [L([(x, 300), (x + 30, 285), (x + 60, 300)], '#3f8ed0') for x in range(10, 400, 70)]; [rond(80, 90 - 34 * j, 9 + 3 * j, '#5ab4f0') for j in range(2)]
    elif k == 3: [(L([(x, 300), (x, 160)], '#5ac05a', 11), [d.ellipse([x + 34 * math.cos(a) - 18, 130 + 34 * math.sin(a) - 18, x + 34 * math.cos(a) + 18, 130 + 34 * math.sin(a) + 18], fill=cc) for a in np.arange(0, 6.2, 1.05)], d.ellipse([x - 18, 112, x + 18, 148], fill='#ffd84a')) for x, cc in ((110, c), (220, '#ff8ab0'), (330, '#8a5ad0'))]
    elif k == 4: [d.arc([40 + 22 * j, 60 + 22 * j, 380 - 22 * j, 440 - 22 * j], 180, 360, fill=cc, width=18) for j, cc in enumerate(('#e8503a', '#ff9a3a', '#ffd23a', '#5ac05a', '#3f8ed0', '#8a5ad0'))]
    else: d.ellipse([90, 120, 270, 230], outline=ENCRE, fill=c, width=9); rond(300, 110, 46, ENCRE, c); [L([(x, 225), (x, 285)], ENCRE, 12) for x in (120, 165, 205, 245)]; L([(92, 160), (50, 110)], ENCRE); d.ellipse([310, 95, 322, 107], fill=ENCRE); L([(275, 72), (285, 40), (305, 66)], ENCRE)
    im.save(p); return p


def nombre_craie(texte, coul='#ffffff', graine=1, ecart=1.0):
    """Un nombre écrit à la craie par un enfant de 3 ans : gros traits tremblés, tailles inégales. Rend (chemin, largeur / hauteur)."""
    os.makedirs(DV.TMP, exist_ok=True); p = f"{DV.TMP}/craie_{texte.replace(' ', '_')}_{coul[1:]}_{graine}.png"; g = np.random.default_rng(graine * 13 + len(texte)); u = 260; T = {'0': [[(.5, .06), (.18, .22), (.10, .55), (.28, .90), (.62, .92), (.88, .62), (.80, .22), (.5, .06)]], '1': [[(.28, .30), (.54, .08), (.52, .94)]], '2': [[(.14, .28), (.34, .07), (.74, .12), (.80, .38), (.42, .66), (.12, .92), (.88, .90)]],
        '3': [[(.16, .12), (.60, .06), (.82, .26), (.46, .46), (.84, .64), (.66, .90), (.14, .88)]], '4': [[(.60, .06), (.12, .64), (.90, .62)], [(.66, .36), (.62, .96)]], '5': [[(.84, .08), (.26, .10), (.20, .46), (.64, .42), (.86, .68), (.58, .94), (.14, .86)]], '6': [[(.72, .06), (.30, .30), (.12, .66), (.34, .94), (.74, .88), (.80, .60), (.46, .50), (.18, .66)]], '7': [[(.12, .12), (.88, .08), (.40, .94)]],
        '8': [[(.50, .48), (.18, .28), (.46, .06), (.80, .26), (.50, .48), (.14, .72), (.46, .94), (.86, .72), (.50, .48)]], '9': [[(.80, .34), (.50, .52), (.20, .34), (.44, .07), (.80, .20), (.78, .60), (.54, .94)]]}
    n = len(texte); W = int(u * .82 * n + 80); im = Image.new('L', (W, u + 110), 0); d = ImageDraw.Draw(im); x = 34
    for c in texte:
        if c == ' ': x += u * .30; continue
        s = g.uniform(.86, 1.12); dy = g.uniform(-18, 18)
        for tr in T[c]:
            P = np.array(tr) * [u * .66 * s, u * .92 * s] + [x, 42 + dy]; Q = []   # courbe lissée (Catmull-Rom)
            E = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
            for i in range(1, len(E) - 2):
                for t in np.linspace(0, 1, 14, endpoint=False): a, b, c0, e = E[i - 1:i + 3]; Q.append(.5 * (2 * b + (c0 - a) * t + (2 * a - 5 * b + 4 * c0 - e) * t * t + (3 * b - a - 3 * c0 + e) * t ** 3))
            Q.append(P[-1]); Q = [(q[0] + g.normal(0, 1.3), q[1] + g.normal(0, 1.3)) for q in Q]
            for q in Q: d.ellipse([q[0] - 15, q[1] - 15, q[0] + 15, q[1] + 15], fill=255)
            d.line([tuple(q) for q in Q], fill=255, width=30)
        x += u * .74 * s * ecart
    im = im.crop((0, 0, int(x + 30), u + 110)); A = np.asarray(im).astype(float) / 255; gr = np.asarray(Image.fromarray((g.random((im.height // 3 + 1, im.width // 3 + 1)) * 255).astype(np.uint8)).resize(im.size, Image.BILINEAR)) / 255; A *= np.clip(.72 + .9 * (gr - .28), .35, 1); r = np.zeros((im.height, im.width, 4), np.uint8); r[..., :3] = [int(coul[i:i + 2], 16) for i in (1, 3, 5)]; r[..., 3] = (A * 255).astype(np.uint8)
    Image.fromarray(r).save(p); return p, im.width / im.height


def craie(nom, texte, x, z, h=.36, coul='#ffffff', graine=1, y=None, tourne=0):
    """Un nombre à la craie sur le mur du tableau, centré en (x, z), de hauteur h. Rend l'objet."""
    p, r = nombre_craie(texte, coul, graine); return image(nom, p, h * r, h, (x, (D - .062) if y is None else y, z), (R90, math.radians(tourne), 0), emit=.35)


# ---------------------------------------------------------------- mobilier
def dessin_craie(nom, x, z, h=.62):
    """Le dessin de la maîtresse à la craie : une maison, une flèche, un camion de déménagement."""
    os.makedirs(DV.TMP, exist_ok=True); p = f'{DV.TMP}/craie_maison.png'; g = np.random.default_rng(4); W, Hh = 1500, 620; im = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def tr(P, c, w=15, ferme=False):
        P = P + P[:1] if ferme else P
        for (a, b), (e, f) in zip(P, P[1:]):
            n = max(2, int(math.hypot(e - a, f - b) / 9)); Q = [(a + (e - a) * k / n + g.normal(0, 1.6), b + (f - b) * k / n + g.normal(0, 1.6)) for k in range(n + 1)]; d.line(Q, fill=c, width=w, joint='curve'); [d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=c) for q in Q]
    rond = lambda x, y, r: [(x + r * math.cos(q), y + r * math.sin(q)) for q in np.linspace(0, 6.28, 22)]; B, J, R_, V, C = '#ffffff', '#ffd23a', '#ff8ab0', '#9be37a', '#8fd8ff'
    tr([(60, 260), (60, 560), (440, 560), (440, 260)], B, 15, True); tr([(20, 270), (250, 60), (480, 270)], R_, 20); tr([(200, 560), (200, 400), (300, 400), (300, 560)], J); tr([(95, 320), (165, 320), (165, 390), (95, 390)], C, 12, True); tr([(335, 320), (405, 320), (405, 390), (335, 390)], C, 12, True); tr(rond(278, 485, 8), J, 8); tr([(360, 150), (360, 80), (400, 80), (400, 185)], B, 12)
    tr([(560, 400), (760, 400)], J, 20); tr([(700, 340), (770, 400), (700, 460)], J, 20)
    tr([(850, 200), (850, 500), (1220, 500), (1220, 200)], V, 16, True); tr([(1220, 300), (1340, 300), (1430, 400), (1430, 500), (1220, 500)], B, 16); tr([(1255, 330), (1325, 330), (1380, 395), (1255, 395)], C, 12, True); [tr(rond(x, 520, 46), B, 17) for x in (950, 1330)]; tr(rond(1035, 330, 52), J, 12); tr([(1018, 320), (1018, 322)], J, 14); tr([(1052, 320), (1052, 322)], J, 14); tr([(1010, 348), (1035, 362), (1060, 348)], J, 10)
    im.save(p); return image(nom, p, h * W / Hh, h, (x, D - .0625, z), (R90, 0, 0), emit=.35)


def petite_chaise(nom, pos, cap=0, coul='#e8503a'):
    av = noms(); m = uni(coul, .45); b = MP.matiere('planches', '#e8b878', .5, (0, 90, 0)); [cylindre('pc_p', (x, y, 0), .014, .018, SIEGE - .03, b, 12, .003) for x in (-.125, .125) for y in (-.12, .12)]; boite('pc_a', (-.155, -.15, SIEGE - .035), (.155, .15, SIEGE), m, .018); [cylindre('pc_m', (x, .135, SIEGE - .02), .014, .014, .27, b, 12, .003) for x in (-.125, .125)]; boite('pc_d', (-.15, .122, SIEGE + .12), (.15, .150, SIEGE + .26), m, .016); return groupe(nom, av, pos, cap)


def table_ronde(pos, coul, r=.52, garni=0):
    x, y = pos; g = np.random.default_rng(garni + 5); cylindre('tr', (x, y, TAB - .035), r, r, .035, uni('#fff6e4', .4), 56, .008); cylindre('tr_b', (x, y, TAB - .042), r + .012, r + .012, .030, uni(coul, .45), 56, .008); [cylindre('tr_p', (x + .34 * math.cos(a), y + .34 * math.sin(a), 0), .024, .030, TAB - .04, uni(coul, .45), 14, .004) for a in (.8, 2.4, 3.9, 5.5)]
    cylindre('po', (x + .02, y + .03, TAB), .045, .055, .10, uni(VIFS[(garni + 3) % 8], .4), 24, .006); [tuyau('cr', [(x + .02 + .022 * math.cos(q), y + .03 + .022 * math.sin(q), TAB + .03), (x + .02 + .060 * math.cos(q), y + .03 + .060 * math.sin(q), TAB + .20)], .009, uni(VIFS[(garni + i) % 8], .5), 8) for i, q in enumerate(np.arange(.3, 6.2, .95))]
    for i in range(3): a = 1.1 + 2.1 * i + garni; o = image('fe', _dessin(garni * 3 + i), .24, .18, (x + .30 * math.cos(a), y + .30 * math.sin(a), TAB + .004 + .001 * i), (0, 0, a + 1.4 + g.uniform(-.3, .3)), emit=.05)
    [boite('cu', (x + a, y + b, TAB), (x + a + .055, y + b + .055, TAB + .055), uni(VIFS[(garni * 2 + i) % 8], .45), .008) for i, (a, b) in enumerate(((-.17, .16), (-.10, .20), (.20, -.16)))]


def _meuble_jouets(x0, x1, y1, z=.92, prof=.40):
    b = MP.matiere('planches', '#e8b878', .5, (0, 90, 0)); n = 4; g = np.random.default_rng(8); boite('mj_f', (x0, y1 - .03, .05), (x1, y1, z), uni('#fff0d8', .7), 0); [boite('mj_h', (x0, y1 - prof, q), (x1, y1, q + .035), b, .008) for q in (.05, z / 2, z)]
    for i in range(n + 1): u = x0 + (x1 - x0) * i / n; boite('mj_v', (u - .018, y1 - prof, .05), (u + .018, y1, z), b, .008)
    for i in range(n):
        for j in range(2):
            c = VIFS[(i * 3 + j * 5) % 8]; u0, u1 = x0 + (x1 - x0) * i / n + .05, x0 + (x1 - x0) * (i + 1) / n - .05; q = (.09, z / 2 + .04)[j]
            if (i + j) % 3: boite('mj_b', (u0, y1 - prof - .02, q), (u1, y1 - .06, q + .24), uni(c, .5), .03); [boule('mj_j', (u0 + .05 + (u1 - u0 - .1) * k / 4, y1 - prof * .55 + .05 * (k % 2), q + .26), .045, uni(VIFS[(i + j + k * 3) % 8], .45), seg=14) for k in range(5)]
            else: [boite('mj_l', (u0 + .045 * k, y1 - prof + .06, q), (u0 + .038 + .045 * k, y1 - .08, q + g.uniform(.20, .28)), uni(VIFS[(k + i) % 8], .6), .004) for k in range(int((u1 - u0) / .045))]


def ours(pos, e=1.0, cap=0, coul='#c8803f'):
    av = noms(); m, c = uni(coul, .95), uni('#f0d0a0', .95); boule('ou', (0, 0, .13), .12, m, (1, .85, 1.1), 22); boule('ou_v', (0, -.05, .13), .085, c, (1, .8, 1.1), 20); boule('ou_t', (0, -.01, .31), .098, m, seg=22); [boule('ou_o', (s * .075, .0, .39), .036, m, (1, .6, 1), 14) for s in (-1, 1)]; boule('ou_m', (0, -.085, .29), .042, c, (1.1, .8, .8), 16); boule('ou_n', (0, -.122, .305), .015, uni(ENCRE, .3), seg=10); [boule('ou_y', (s * .038, -.092, .335), .012, uni(ENCRE, .3), seg=10) for s in (-1, 1)]; [boule('ou_p', (s * .085, -.10, .045), .050, m, (1, 1.2, 1), 16) for s in (-1, 1)]; [boule('ou_b', (s * .125, -.045, .17), .042, m, (.8, .9, 1.4), 14) for s in (-1, 1)]; o = groupe('ours', av, pos, cap); o.scale = (e,) * 3; return o


# ---------------------------------------------------------------- la classe
TABLES = ((-1.95, .35), (.05, -.35), (2.05, .35), (-1.05, -2.0), (1.35, -2.05))
def _places():
    """18 places d'assis autour des cinq tables, plutôt du côté sud (les enfants regardent le tableau)."""
    P = []
    for i, (x, y) in enumerate(TABLES): P += [(x + .72 * math.cos(math.radians(a)), y + .72 * math.sin(math.radians(a)), a) for a in ((-160, -110, -65, -15) if i != 1 else (-165, -118, -14)) + ((168,) if i in (0, 3) else (12,) if i == 1 else ())]
    return P


def maternelle(sc, enzo='etiquette', soir=False, rentree=True):
    """enzo = 'etiquette' (manteau, sac et prénom), 'vide' (crochet nu, prénom), 'colle' (plus que deux traces de colle)."""
    os.makedirs(DV.TMP, exist_ok=True); cr = uni('#fff6e4', .5); bo = MP.matiere('planches', '#d8985a', .45, (0, 90, 0)); jaune, bleu = MP.matiere('crepi', '#ffd690', .8, varie=.05), MP.matiere('crepi', '#58b0ea', .8, varie=.06)
    _coque(X, D, H, [bleu, jaune, jaune, jaune], MP.matiere('planches', '#e8b878', .8), '#fff4e0'); R = {}
    def lambris(c, L): [boite('la', (-L + .24 * i + .012, X_ - .028, .13), (-L + .24 * i + .228, X_, .80), uni(c[i % len(c)], .6), .010) for i in range(int(2 * L / .24) + 1) if -L + .24 * i + .228 <= L + .02]; boite('la_h', (-L, X_ - .05, .80), (L, X_, .86), cr, .012)
    # ---- nord : le tableau, bas, le mur bleu libre à droite, l'alphabet
    def nord():
        x0, x1, z0, z1 = -2.75, .95, .72, 1.98; boite('tb_c', (x0 - .09, D - .05, z0 - .09), (x1 + .09, D, z1 + .09), bo, .02); boite('tb', (x0, D - .058, z0), (x1, D - .045, z1), MP.matiere('crepi', '#2f7a5c', .5, varie=.10), 0); boite('tb_r', (x0 - .05, D - .16, z0 - .10), (x1 + .05, D - .04, z0 - .06), bo, .01); [cylindre('tb_cr', (x0 + .3 + .16 * i, D - .10, z0 - .05), .013, .013, .08, uni(('#ffffff', '#ffd23a', '#ff8ab0', '#8fd8ff')[i % 4], .8), 10, .003, (1, .2, 0)) for i in range(6)]; boite('tb_e', (x1 - .55, D - .13, z0 - .06), (x1 - .37, D - .07, z0 - .01), uni('#e8503a', .8), .01)
        for i, c in enumerate('ABCDEFGHIJKLMNOPQ'): image('alp', affiche('alp_' + c, [(c, 190, 118)], 220, 230, VIFS[(i * 3) % 8], '#ffffff', '#ffffff'), .30, .314, (-4.2 + .36 * i, D - .012, 2.42 + .02 * (i % 2)), (R90, (.05, -.04, .02)[i % 3], 0), emit=.12)
        cylindre('hor', (3.95, D - .06, 1.98), .25, .25, .055, uni('#e8503a', .4), 44, .01, (0, -1, 0)); cylindre('hor_c', (3.95, D - .112, 1.98), .205, .205, .012, uni('#fffdf4', .5), 44, .002, (0, -1, 0)); h, m = ((8, 40) if not soir else (16, 45)); [tuyau('hor_a', [(3.95, D - .128, 1.98), (3.95 + l * math.sin(a), D - .128, 1.98 + l * math.cos(a))], e, uni(ENCRE, .4), 8) for a, l, e in ((2 * math.pi * (h + m / 60) / 12, .10, .012), (2 * math.pi * m / 60, .155, .009))]; [boule('hor_p', (3.95 + .175 * math.sin(q), D - .122, 1.98 + .175 * math.cos(q)), .009, uni(ENCRE, .4), seg=8) for q in np.arange(0, 6.2, math.pi / 6)]
        if rentree: image('ren', affiche('rentree', [('BIENVENUE EN PETITE SECTION', 74, 62)], 1240, 128, '#fff6e2', '#e8503a', '#ffc62e'), 2.05, .21, (-.9, D - .014, 2.16), (R90, 0, 0), emit=.15)
        R['tableau'] = (-.9, D - .06, 1.35); R['mur_d'] = (1.75, D - .03, 1.30)
    X_ = D; _mur(0, nord)
    # ---- est : trois grandes fenêtres sur la cour, radiateur, plantes
    X_ = X; v = _cour(soir); VI.VUES, garde = VUES, VI.VUES
    try:
        def est():
            for i, (a, b) in enumerate(((-3.3, -1.5), (-.9, .9), (1.5, 3.3))): VI._fenetre(X, a, b, .98, 2.45, os.path.basename(v)[:-4], '#fff6e4', ('#ff8a5a', '#ffc62e', '#ff8a5a')[i], .95 if not soir else .8, True, 1); boite('fj', (a - .1, X - .26, .90), (b + .1, X - .02, .95), cr, .01)
            lambris(('#ff9a6a', '#ffb07a'), D); [pot(f'pl{i}', (x, X - .15, .95), .07, .11, c, i + 2, VIFS[(i * 3 + 2) % 8]) for i, (x, c) in enumerate(((-2.9, ('#ffd23a', '#ffffff', '#ffb21e')), (-.4, ('#ff8ab0', '#ffffff', '#e8608a')), (.45, ('#e8503a', '#ffb070', '#c82a2a')), (2.7, ('#8a5ad0', '#d0b0ff', '#6a3ab0'))))]
        _mur(-90, est)
    finally: VI.VUES = garde
    # ---- ouest : les porte-manteaux aux prénoms, bancs, petits manteaux
    def ouest():
        lambris(('#5ac8b8', '#74d4c4'), D); boite('pm', (-3.45, X - .05, 1.02), (2.55, X, 1.16), bo, .012); boite('bc', (-3.45, X - .36, .27), (2.55, X - .02, .31), bo, .012); [boite('bc_p', (x, X - .33, 0), (x + .05, X - .05, .27), bo, .01) for x in (-3.4, -1.45, .5, 2.45)]
        for i, n in enumerate(PRENOMS):
            x = -3.2 + .5 * i; c = VIFS[(i * 3 + 1) % 8]; boule('pm_b', (x, X - .10, 1.08), .026, uni(c, .4), seg=14); tuyau('pm_t', [(x, X - .04, 1.08), (x, X - .10, 1.08)], .012, uni(c, .4), 8); vide = n == 'ENZO' and enzo != 'etiquette'
            if n == 'ENZO': R['patere_enzo'] = (-(X - .06), x, 1.27)   # mur ouest : (x du mur) devient y dans la pièce
            if n == 'ENZO' and enzo == 'colle': [image('colle', affiche('colle', [('', 10, 10)], 60, 40, '#e8c88a'), .05, .03, (x + s * .13, X - .012, 1.29), (R90, .1 * s, 0), emit=.05) for s in (-1, 1)]
            else: image('pr_' + n, affiche('pr_' + n, [(n, 92, 62)], 330, 130, '#fffdf2', c if n != 'ENZO' else '#3f8ed0', c if n != 'ENZO' else '#3f8ed0'), .40, .158, (x, X - .055, 1.29), (R90, (.03, -.03)[i % 2], 0), emit=.12)
            if vide: continue
            q = VIFS[(i * 5 + 3) % 8] if n not in ('ENZO', 'ZOÉ') else {'ENZO': '#3f8ed0', 'ZOÉ': '#ff9a3a'}[n]; cylindre('ma', (x, X - .13, .50), .125, .055, .53, uni(q, .9), 18, .03); [cylindre('ma_m', (x + s * .055, X - .14, .94), .040, .045, .34, uni(q, .9), 12, .015, (s * .32, 0, -1)) for s in (-1, 1)]; boule('ma_c', (x, X - .13, .99), .070, uni('#fff0dc' if i % 2 else VIFS[i % 8], .95), (1.1, .8, .55), 16); [boule('ma_bo', (x, X - .245 + .055 * k / 3 * 1.2, .62 + .10 * k), .013, uni('#fff6e2', .4), seg=8) for k in range(3)]
            if i % 3 != 1: boite('sc', (x - .11, X - .30, .31), (x + .11, X - .14, .52), uni(VIFS[(i * 7 + 5) % 8], .6), .045); boite('sc_p', (x - .08, X - .325, .33), (x + .08, X - .29, .43), uni(VIFS[(i * 7 + 2) % 8], .6), .02)
        [image(f'dw{i}', _dessin(i), .46, .35, (-3.1 + .62 * i, X - .012, 1.72 + .10 * (i % 2)), (R90, (.05, -.06, .02)[i % 3], 0), emit=.12) for i in range(9)]
    _mur(90, ouest)
    # ---- sud : la porte, le meuble à jouets, une guirlande de dessins
    X_ = D
    def sud():
        lambris(('#ffb03a', '#ffc45a'), X); R['porte'] = _porte(D - .05, -3.9, -2.95, 2.12, '#e8503a'); _meuble_jouets(-2.2, .6, D - .06); _meuble_jouets(1.0, 3.6, D - .06); ours((-1.6, D - .26, .955), 1.0, 8); ours((3.0, D - .26, .955), .8, -10, '#8a5ad0'); boule('gl', (-.2, D - .26, 1.12), .13, uni('#4fb4ff', .4), seg=26); cylindre('gl_p', (-.2, D - .26, .955), .09, .03, .05, bo, 20, .005)
        [boite('co', (1.3 + .13 * i, D - .30, .955 + .0), (1.41 + .13 * i, D - .19, 1.065), uni(VIFS[i], .45), .012) for i in range(5)]; [boite('co', (1.365 + .13 * i, D - .30, 1.065), (1.475 + .13 * i, D - .19, 1.175), uni(VIFS[i + 3], .45), .012) for i in range(4)]
        P = [(-2.6 + 6.6 * u, D - .03, 2.22 - .10 * abs(math.sin(4 * math.pi * u))) for u in np.linspace(0, 1, 49)]; tuyau('fil', P, .006, uni('#8a6a4a', .8)); [(image(f'ds{i}', _dessin(i + 9), .46, .35, (-2.25 + .82 * i, D - .035, 1.93), (R90, (.05, -.05)[i % 2], 0), emit=.12), boite('pi', (-2.27 + .82 * i, D - .05, 2.08), (-2.23 + .82 * i, D - .02, 2.16), bo, .003)) for i in range(8)]
    _mur(180, sud)
    # ---- le milieu : tables, chaises, tapis rond, guirlandes de papier, suspensions
    for i, t in enumerate(TABLES): table_ronde(t, VIFS[(i * 3) % 8], garni=i)
    P = _places(); [petite_chaise('pch', (x, y, 0), a + 90 + 180 - 180, VIFS[(i * 5 + 1) % 8]) for i, (x, y, a) in enumerate(P)]
    [cylindre('tp', (2.95, 2.45, .001 + .004 * i), r, r, .006, uni(c, .95), 72) for i, (r, c) in enumerate(((1.05, '#e8503a'), (.86, '#ffc62e'), (.66, '#5ac05a'), (.44, '#3f8ed0')))]
    boite('bu', (2.55, 3.05, 0), (3.95, 3.55, .74), bo, .02); boite('bu_t', (2.48, 2.98, .74), (4.02, 3.62, .79), cr, .015); [boite('bu_l', (2.75, 3.15 + .0 * i, .79 + .045 * i), (3.12, 3.45, .83 + .045 * i), uni(VIFS[(i * 3) % 8], .6), .006) for i in range(4)]; cylindre('bu_p', (3.72, 3.30, .79), .05, .06, .12, uni('#3f8ed0', .4), 20, .006); [tuyau('bu_c', [(3.72, 3.30, .83), (3.72 + .05 * math.cos(q), 3.30 + .05 * math.sin(q), .99)], .008, uni(VIFS[j % 8], .5), 6) for j, q in enumerate(np.arange(0, 6, 1.1))]; boule('bu_o', (3.42, 3.28, .845), .055, uni('#e8203a', .35), (1, 1, .92), 20); tuyau('bu_q', [(3.42, 3.28, .89), (3.435, 3.28, .925)], .006, uni('#6a4a2a', .7), 6)
    ours((3.5, 2.05, .02), 1.25, 20); [boite('cub', (2.35 + a, 2.15 + b, .02 + c), (2.50 + a, 2.30 + b, .17 + c), uni(VIFS[i], .45), .015) for i, (a, b, c) in enumerate(((0, 0, 0), (.17, .02, 0), (.08, .01, .15), (.55, -.35, 0)))]
    for y, dec in ((-1.7, 0), (1.5, 3)):
        G = [(-X + .1 + (2 * X - .2) * u, y, H - .12 - .20 * abs(math.sin(4 * math.pi * u))) for u in np.linspace(0, 1, 65)]; tuyau('gui', G, .006, uni('#fff6e2', .8)); [DV.quad('fan', [(q[0] - .10, y, q[2] - .005), (q[0] + .10, y, q[2] - .005), (q[0], y + .004, q[2] - .20)], uni(VIFS[(i + dec) % 8], .8)) for i, q in enumerate(G[1:-1:2])]
    [_suspension(x, y, H, VIFS[(3 * i + 2) % 8], 2.38, 1.6 if not soir else 4) for i, (x, y) in enumerate(((-2.3, .1), (2.3, .1)))]
    S = [(x, y, SIEGE) for x, y, a in P]; R.update(sieges=[p for i, p in enumerate(S) if i not in (5, 7, 8, 9, 16)], leo=S[7], karim=S[5], enzo=S[16], leo_t=(.55, 1.0, 0), maitresse=(-1.05, 2.95, 0), maitresse_d=(1.55, 2.75, 0), chaises=[(x, y, SIEGE) for x, y, a in P], file=[(1.2 - .10 * (i % 2) + .0 * i, 2.35 - .33 * i, 0) if i < 16 else (.6, -2.6 + .3 * i, 0) for i in range(18)], alphabet=(0, D, 2.4), porte_i=(3.4, -3.3, 0), bureau=(3.2, 2.7, 0)); return R


def lumiere(sc, heure='jour'):
    """Grand soleil du matin par les fenêtres, ou fin de journée dorée."""
    j = heure == 'jour'; w = bpy.data.worlds.new('ecole_' + heure); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (1, .95, .88, 1) if j else (.95, .72, .66, 1); b.inputs[1].default_value = .40 if j else .30; vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = 0
    if j: _l('ec_h', 112, 3.4, (1, .96, .88), (0, .4, 2.95)); _l('ec_n', 56, 2.4, (1, .95, .86), (-.8, 1.7, 2.8), (-28, 0, 0)); _l('ec_s', 60, 2.8, (1, .94, .84), (0, -2.4, 2.9)); _l('ec_f', 84, 2.4, (1, .93, .74), (4.2, 0, 2.0), (0, 82, 0))
    else: _l('ec_h', 74, 3.0, (1, .82, .58), (0, .4, 2.95)); _l('ec_n', 40, 2.2, (1, .84, .60), (-.4, 1.7, 2.8), (-28, 0, 0)); _l('ec_s', 42, 2.6, (1, .80, .60), (0, -2.4, 2.9)); _l('ec_f', 120, 2.2, (1, .60, .34), (4.2, 0, 1.7), (0, 84, 0))


VUES_TEST = [((.4, -3.4, 1.45), (-.2, 3.4, 1.15), 22), ((-3.6, 2.9, 1.7), (2.4, -2.6, .8), 21), ((2.9, 1.2, 1.35), (-4.4, -.6, 1.0), 24), ((-.9, -.2, 1.1), (-.6, 3.9, 1.35), 30), ((-2.7, -.9, 1.15), (-4.5, -1.2, 1.15), 34), ((-1.2, 2.0, 1.0), (1.2, -3.4, .8), 24)]
if __name__ == '__main__':
    import sys, time
    from decor_defauts_lieux import _rendre
    out = sys.argv[1]; pct = int(sys.argv[2]) if len(sys.argv) > 2 else 40; h = sys.argv[3] if len(sys.argv) > 3 else 'jour'; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; t = time.time()
    maternelle(sc, soir=h != 'jour'); [craie(f'n{i}', a, x, z, .34, graine=i) for i, (a, x, z) in enumerate((('160', -2.2, 1.7), ('152', -1.2, 1.62), ('167', -2.0, 1.15), ('1', -.6, 1.15)))]; craie('long', '14 600', .95, 1.62, .62, graine=9); lumiere(sc, h); print('décor', round(time.time() - t, 1), 's', len(bpy.data.objects), 'objets', flush=True); V = VUES_TEST
    if len(sys.argv) > 4: V = [V[int(i)] for i in sys.argv[4].split(',')]
    _rendre(sc, V, out, f'ecole_{h}_', pct)
