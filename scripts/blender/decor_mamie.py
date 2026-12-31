"""La cuisine de Mamie (31/12, longue « MAMIE ») : la cuisine de decor_village_interieurs, plus le vieux poêle éteint couvert de photos, le frigo au calendrier, les casseroles, le gâteau sous cloche.

    import decor_mamie as DM
    P = DM.cuisine(sc, epoque='adulte' | 'bebe', casquette=True, couvert=True, soir=False) ; VI.lumiere(sc, 'jour')
Repères : table ronde en (0, .55) ; Léo mange à l'ouest ('leo'), Mamie à l'est ('mamie_s') ; gazinière au nord-est ('gaz') ; poêle au milieu du mur ouest ('poele') ; fenêtre au nord ; porte au sud.
Même pièce à toutes les époques : ne rien déplacer, la fin de l'histoire s'en sert.
Contrôle : python decor_mamie.py sortie [pct] [adulte|bebe] [n° de vues]
"""
import math
import os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_village as DV
import decor_village_interieurs as VI
import matieres_peintes as MP
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import boule
from decor_village import affiche, groupe, noms
from decor_village_interieurs import VUES, _l, _mur, cadre, chaise

R90 = math.pi / 2; ENCRE = '#2b2470'; IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exemples', 'mamie', 'images'); X = D = 3.0
OTER = ('photo', 'ca_', 'cale', 'pm_c', 'pm_m', 'pm_e', 'th', 'pp', 'co', 'co_t', 'ra_h', 'fl', 'ra.0')


def photo(nom, qui, fond, L=420, H=520, haut=1.0):
    """Une photo de famille : de vrais persos (exemples/mamie/images/portrait_*.png) sur un fond peint."""
    os.makedirs(DV.TMP, exist_ok=True); p = f'{DV.TMP}/fam_{nom}.png'; im = Image.new('RGB', (L, H), fond); d = ImageDraw.Draw(im); d.ellipse([-L * .3, H * .62, L * 1.3, H * 1.6], fill='#8fcf6a'); d.ellipse([L * .72, -H * .08, L * 1.12, H * .24], fill='#fff0a0')
    for q, x, h in qui: a = Image.open(f'{IMG}/portrait_{q}.png'); h = int(H * h * haut); a = a.resize((int(a.width * h / a.height), h), Image.LANCZOS); im.paste(a, (int(L * x - a.width / 2), H - int(h * .80)), a)
    im.save(p); return p


def casquette(pos, cap=0, e=1.0):
    """La casquette plate de Papi, posée à plat."""
    av = noms(); m, f = MP.matiere('crepi', '#8a5a34', .25, varie=.12), uni('#6a4224', .8); boule('cq', (0, .02, .045), .135, m, (1.06, 1.12, .48), 32); cylindre('cq_b', (0, .01, .004), .132, .136, .035, f, 40, .008); boule('cq_t', (0, .02, .110), .016, f, (1, 1, .6), 12); [tuyau('cq_c', [(.128 * math.cos(a) * q, .02 + .135 * math.sin(a) * q, .045 + .066 * math.sqrt(max(0, 1 - q * q))) for q in np.linspace(0, .98, 9)], .0028, f, 5) for a in np.arange(.3, 6.2, math.pi / 3)]
    n = 16; V = [(.128 * math.sin(a) * r, -.105 * math.cos(a) * r - .02 - .035 * (r - 1), .016 - .022 * (r - 1) / .5) for r in (1.0, 1.55) for a in np.linspace(-1.15, 1.15, n)]; me = bpy.data.meshes.new('cq_v'); me.from_pydata(V, [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); me.materials.append(f); o = DV.NT.lier(bpy.data.objects.new('cq_v', me)); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .012
    o = groupe('casquette', av, pos, cap); o.scale = (e,) * 3; return o


def assiette(pos, plein=True, e=1.0):
    av = noms(); cylindre('as', (0, 0, 0), .105, .15, .018, uni('#ffffff', .3), 48, .006); cylindre('as_f', (0, 0, .012), .098, .10, .004, uni('#dfe8ff', .4), 48, .001)
    if plein: boule('as_v', (-.03, .02, .034), .046, uni('#c8622a', .5), (1.25, .9, .6), 20); [boule('as_p', (.045 + .026 * math.cos(q), .02 + .036 * math.sin(q), .030), .021, uni('#ffd25a', .5), (1.2, 1, .8), 12) for q in np.arange(0, 6, 1.1)]; [boule('as_h', (.01 + .017 * (i % 4), -.052 - .015 * (i // 4), .026), .010, uni('#58b04a', .5), seg=10) for i in range(9)]
    o = groupe('assiette', av, pos); o.scale = (e,) * 3; return o


def poele(pos=(-2.52, .35, 0), cap=90):
    """Le vieux poêle en fonte, éteint, qui sert d'étagère à photos : tuyau coudé vers le conduit, napperon, cadres, un cœur sur la porte."""
    av = noms(); fo, fc, cu = uni('#3a4466', .45, .25), uni('#4e5a84', .45, .25), uni('#d89a4a', .3, .7)
    boite('pl', (-.40, -.28, .16), (.40, .28, .84), fo, .05); boite('pl_h', (-.45, -.33, .84), (.45, .33, .90), fc, .02); boite('pl_b', (-.44, -.32, .12), (.44, .32, .18), fc, .02); [tuyau('pl_p', [(s * .34, y, .14), (s * .40, y * 1.1, .06), (s * .38, y * 1.15, 0)], .03, fc, 10) for s in (-1, 1) for y in (-.22, .22)]
    boite('pl_d', (-.26, -.315, .36), (.26, -.27, .76), fc, .03); boite('pl_v', (-.20, -.325, .44), (.20, -.31, .70), uni('#1c1a2e', .25), .02); [boite('pl_g', (x - .008, -.332, .44), (x + .008, -.322, .70), fc, .002) for x in (-.10, 0, .10)]; tuyau('pl_m', [(.225, -.33, .50), (.225, -.36, .56), (.225, -.33, .62)], .013, cu, 8); boite('pl_t', (-.24, -.315, .20), (.24, -.27, .31), fc, .02); boule('pl_o', (0, -.325, .255), .022, cu, seg=14)
    cylindre('pl_c', (0, .10, .90), .085, .085, .95, fo, 28, .006); boule('pl_co', (0, .10, 1.87), .088, fo, seg=24); cylindre('pl_c2', (0, .10, 1.87), .085, .085, .32, fo, 28, .006, (0, 1, 0)); cylindre('pl_r', (0, .40, 1.87), .15, .15, .04, fc, 36, .008, (0, 1, 0)); [cylindre('pl_a', (0, .10, z), .094, .094, .03, cu, 28, .005) for z in (.93, 1.42)]
    cylindre('pl_n', (0, -.02, .901), .40, .40, .004, uni('#fffaf0', .9), 40); [cylindre('pl_nf', (.40 * math.cos(a), -.02 + .29 * math.sin(a) * 1.0, .899), .035, .035, .005, uni('#fffaf0', .9), 14) for a in ()]
    F = (('mariage', (('papi', .34, 1.0), ('mamie_j', .68, .95)), '#ffd8c0', -.30, -.12, .22, .27, 8), ('bebe', (('leo_b', .5, 1.0),), '#bfe6ff', .02, -.20, .19, .24, -4), ('dimanche', (('mamie_j', .26, .9), ('leo3', .54, .72), ('papi', .80, .98)), '#ffe8a8', .32, -.10, .26, .22, -10), ('petit', (('leo3', .5, 1.0),), '#ffc8d8', -.17, .10, .20, .25, 6), ('parents', (('papa', .33, 1.0), ('maman', .68, .92)), '#c8f0d0', .22, .13, .22, .27, -5))
    for n, q, f, x, y, L, H, a in F: cadre('cp_' + n, (x, y, .912 + H / 2 + .045), L, H, photo(n, q, f, int(2000 * L), int(2000 * H)), bois=('#c8803f', '#a8502a', '#e0a040', '#8a5a3a', '#c8803f')[len(n) % 5], rot=a, emit=.18)
    pot('pl_f', (-.36, .16, .905), .05, .08, ('#ff8ab0', '#ffffff', '#e8608a'), 5, '#3fb8b0'); return groupe('poele', av, pos, cap)


def _frigo(cercle=None, barres=0):
    """Frigo rond des années 60, calendrier, aimants, dessin d'enfant."""
    v = uni('#7fd0c0', .3); boite('fr', (-2.02, D - .68, .06), (-1.24, D - .02, 1.78), v, .10); boite('fr_l', (-1.99, D - .69, 1.24), (-1.27, D - .675, 1.255), uni('#4a9a8c', .5), .003); [tuyau('fr_m', [(-1.93, D - .70, a), (-1.93, D - .75, a + .03), (-1.93, D - .75, b - .03), (-1.93, D - .70, b)], .016, uni('#e8eef8', .15, .8), 10) for a, b in ((.85, 1.18), (1.32, 1.55))]
    def cal(d, w, h):   # cercle = le dimanche entouré en rouge (n° de case) ; barres = nombre de cases barrées
        d.rounded_rectangle([14, 14, w - 14, 128], 18, fill='#e8503a')
        for i in range(31): x, y = 66 + 78 * (i % 7), 178 + 74 * (i // 7); (i % 7 == 6) and d.ellipse([x - 30, y - 30, x + 30, y + 30], fill='#ffe0a0'); d.text((x, y), str(i + 1), font=_font(40), fill=ENCRE if i % 7 != 6 else '#e8503a', anchor='mm'); i + 1 == cercle and [d.arc([x - 40 - k, y - 36 + k, x + 42 + k, y + 38 - k], 8 * k, 352 + 9 * k, fill='#ff1c2c', width=9) for k in (0, 4)]; i < barres and [d.line([(x - 24, y - 22), (x + 24, y + 22)], fill='#e8503a', width=6)]
    image('fr_c', affiche(f'calendrier{cercle}_{barres}', [('CALENDRIER', 74, 72)], 600, 540, '#fffdf4', '#ffffff', None, cal), .36, .324, (-1.56, D - .698, 1.02), (R90, .03, 0), emit=.15)
    im = Image.new('RGB', (420, 320), '#fffdf4'); d = ImageDraw.Draw(im); [(d.ellipse([x - r, 90 - r + a, x + r, 90 + r + a], outline=ENCRE, width=9, fill='#fff0e0'), d.line([(x, 90 + r + a), (x, 230)], fill=c, width=16), d.line([(x - 30, 292), (x, 230), (x + 30, 292)], fill=c, width=11, joint='curve'), d.line([(x - 44, 180), (x, 160), (x + 44, 180)], fill=c, width=10, joint='curve')) for x, r, a, c in ((130, 36, 0, '#c8566a'), (290, 28, 40, '#2f9a4a'))]; d.line([(174, 180), (246, 180)], fill='#c8566a', width=10); f = f'{DV.TMP}/dessin_mamie.png'; im.save(f)
    image('fr_d', f, .24, .183, (-1.50, D - .698, 1.44), (R90, -.05, 0), emit=.15); [boule('fr_a', (x, D - .70, z), .018, uni(c, .35), (1, .6, 1), 12) for x, z, c in ((-1.56, 1.17, '#ffc62e'), (-1.50, 1.53, '#e8503a'), (-1.34, .90, '#8a5ad0'))]
    boite('fr_p', (-1.95, D - .55, 1.78), (-1.32, D - .15, 1.93), uni('#d8a860', .9), .04); [boule('fr_o', (-1.84 + .10 * i, D - .35 + .06 * (i % 2), 1.94), .055, uni(('#e8503a', '#ffb21e', '#7ac04a')[i % 3], .4), seg=16) for i in range(5)]


def _heure(heure, ampoule=True, feu=False):
    """Soir : lampe chaude ; nuit : la lune par la fenêtre, plus l'ampoule de la table si elle marche ; feu = le poêle éclaire."""
    if heure != 'jour':
        nuit = heure == 'nuit' or not ampoule
        for o in bpy.data.objects:
            n = o.name.split('.')[0]
            if n == 'fe_vue':
                t = next(q for q in o.data.materials[0].node_tree.nodes if q.type == 'TEX_IMAGE'); t.image = bpy.data.images.load(os.path.join(VUES, 'haut_nuit.jpg'))
            elif n == 'su_a' and not ampoule: o.data.materials.clear(); o.data.materials.append(uni('#b8b4c0', .3))
            elif o.type != 'LIGHT': continue
            elif n == 'cu_h': o.data.energy, o.data.color = (62, (1, .74, .44)) if not nuit else (13, (.50, .60, 1))
            elif n == 'cu_d': o.data.energy, o.data.color = (40, (1, .78, .55)) if not nuit else (24, (.52, .62, 1))
            elif n == 'cu_f': o.data.energy, o.data.color = (8, (.55, .66, 1)) if not nuit else (30, (.55, .68, 1))
            elif n == 'cu_r' and not feu: o.data.energy = 0
    if feu:   # le poêle rallumé : la vitre rougeoie
        for o in bpy.data.objects:
            if o.name.startswith('pl_v'): o.data.materials.clear(); o.data.materials.append(uni('#ff7a1e', .4, 0, 3.2))
        _l('po_feu', 26, .5, (1, .48, .16), (-1.95, .35, .60), (0, -90, 0))


def cuisine(sc, epoque='adulte', casq=True, couvert=True, chaud=True, heure='jour', ampoule=True, haute=True, feu=False, cercle=None, barres=0, cartons=0, nu=False, gateau=True, vide=False):
    """haute=False : Léo sur une chaise à la place de la chaise haute (époque 'bebe') ; cercle : dimanche entouré ; cartons = 0 à 3 ; nu = plus de cadres aux murs ; vide = la cuisine vidée (dernier matin)."""
    P = VI.cuisine(sc, chaud=chaud); OT = set()
    for o in bpy.data.objects:   # ce qui était à madame Rose s'en va
        b = o.name.split('.')[0]
        if b in ('photo', 'pp0', 'pp1', 'pp2', 'cale', 'pm_c', 'pm_c2', 'pm_m', 'pm_e', 'co', 'co_t', 'ra_h', 'th', 'th_v', 'th_r', 'th_b', 'th_t', 'fl', 'flp', 'flf') or b.startswith('ca_') and b != 'ca_c' and b != 'ca_b': OT.add(o); OT.update(o.children_recursive)
    for o in OT: bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.data.vertices:
            v = [o.matrix_world @ q.co for q in o.data.vertices]; x0, x1 = min(q.x for q in v), max(q.x for q in v); y0, y1 = min(q.y for q in v), max(q.y for q in v); z0 = min(q.z for q in v)
            if x1 < -2.45 and x0 > -2.95 and -1.7 < y0 and y1 < -.4 and z0 > .85: bpy.data.objects.remove(o)
    bo = MP.matiere('planches', '#d8985a', .45, (0, 90, 0)); cr = uni('#fff0dc', .5); fe = uni('#c8d0e0', .2, .8); cv = uni('#d88a4a', .25, .8)
    poele()
    def ouest():   # buffet aux gâteaux, horloge, photos au mur, le clou de la casquette
        boite('bf', (-2.35, D - .46, 0), (-.75, D - .02, .92), bo, .02); [boite('bf_p', (-2.28 + .52 * i, D - .48, .12), (-1.82 + .52 * i, D - .45, .82), MP.matiere('planches', '#e8b070', .5), .012) and boule('bf_b', (-1.88 + .52 * i, D - .50, .50), .018, uni('#ffd23a', .3, .6), seg=10) for i in range(3)]
        cylindre('gt_s', (-1.15, D - .24, .92), .10, .07, .05, uni('#ffffff', .3), 28, .005); cylindre('gt_a', (-1.15, D - .24, .97), .185, .185, .014, uni('#ffffff', .3), 44, .004); gateau and (cylindre('gt', (-1.15, D - .24, .985), .135, .13, .085, uni('#b86a30', .7), 40, .014), cylindre('gt_h', (-1.15, D - .24, 1.062), .134, .126, .022, uni('#fff0d0', .6), 40, .008), [boule('gt_r', (-1.15 + .085 * math.cos(a), D - .24 + .085 * math.sin(a), 1.088), .014, uni('#6a3a5a', .5), seg=10) for a in np.arange(0, 6.2, .8)])
        boite('rd', (-1.95, D - .34, .92), (-1.50, D - .14, 1.20), uni('#e8503a', .45), .04); cylindre('rd_h', (-1.80, D - .345, 1.06), .085, .085, .012, uni('#ffe2a8', .6), 28, .002, (0, -1, 0)); boite('rd_c', (-1.66, D - .352, 1.08), (-1.54, D - .34, 1.14), uni('#fff6d8', .4, 0, .3), .006); [cylindre('rd_b', (x, D - .345, 1.00), .018, .016, .02, cr, 14, .003, (0, -1, 0)) for x in (-1.64, -1.56)]; tuyau('rd_a', [(-1.55, D - .20, 1.20), (-1.38, D - .20, 1.52)], .005, fe, 6)
        cylindre('ho', (-1.55, D - .05, 1.98), .23, .23, .05, uni('#3fb8b0', .4), 44, .010, (0, -1, 0)); cylindre('ho_c', (-1.55, D - .10, 1.98), .19, .19, .010, uni('#fffdf4', .5), 44, .002, (0, -1, 0)); [tuyau('ho_a', [(-1.55, D - .116, 1.98), (-1.55 + l * math.sin(a), D - .116, 1.98 + l * math.cos(a))], e, uni(ENCRE, .4), 8) for a, l, e in ((6.8, .09, .011), (.95, .14, .008))]; [boule('ho_p', (-1.55 + .16 * math.sin(q), D - .11, 1.98 + .16 * math.cos(q)), .008, uni(ENCRE, .4), seg=8) for q in np.arange(0, 6.2, math.pi / 6)]
        [boite('mu_v', (x - L / 2 - .02, D - .006, z - H / 2 - .02), (x + L / 2 + .02, D, z + H / 2 + .02), uni('#fff4dc', .9), 0) if nu else cadre(f'mu{i}', (x, D, z), L, H, photo(f'mu{i}', q, f, int(1500 * L), int(1500 * H)), bois=b, emit=.2) for i, (x, z, L, H, q, f, b) in enumerate(((1.35, 1.92, .34, .42, (('mamie_j', .5, 1.0),), '#ffd0a8', '#a8602e'), (1.90, 1.66, .40, .32, (('papi', .34, 1.0), ('leo3', .70, .75)), '#bfe6ff', '#e0a040'), (2.36, 1.98, .30, .38, (('leo_b', .5, .95),), '#d8f0c0', '#c8803f')))]
        tuyau('clou', [(.92, D - .01, 1.72), (.92, D - .07, 1.735)], .008, fe, 8); [boite('ch_e', (1.05 + .0 * i, D - .30, .0), (1.06, D - .29, .01), cr, 0) for i in ()]
    _mur(90, ouest)
    def est():
        _frigo(cercle, barres); x = .5; cylindre('gi', (x + .10, D - .66, .78), .20, .085, .74, uni('#c8566a', .95), 22, .03); [cylindre('gi_m', (x + .10 + s * .10, D - .67, 1.42), .042, .052, .50, uni('#c8566a', .95), 14, .015, (s * .26, 0, -1)) for s in (-1, 1)]; [boule('gi_b', (x + .10, D - .66 - .10 - .10 * (4 - k) / 4, .90 + .13 * k), .016, uni('#fff0dc', .4), seg=8) for k in range(4)]
        cylindre('pm_ch', (x - .13, D - .50, 1.70), .17, .17, .012, uni('#e8c070', .8), 30, .004, (-.6, -.3, .5)); boule('pm_ch2', (x - .14, D - .50, 1.72), .095, uni('#e8c070', .8), (1, 1, .8), 20)
        [tuyau('ail', [(1.45, D - .05, 2.15), (1.45 + .02, D - .08, 1.55)], .014, uni('#e0c890', .9), 8)] and [boule('ail_t', (1.45 + .055 * (-1) ** i, D - .10, 2.05 - .07 * i), .042, uni('#fbf2e4', .7), (1, 1, 1.1), 14) for i in range(8)]
        image('rec', affiche('recette', [('GÂTEAU', 96, 84), ('DU DIMANCHE', 62, 160), ('4 œufs', 54, 260), ('200 g de beurre', 50, 330), ('beaucoup d’amour', 46, 400)], 460, 470, '#fff6e2', '#c8566a', '#c8566a'), .36, .368, (2.15, D - .012, 1.78), (R90, -.03, 0), emit=.15)
    _mur(-90, est)
    def nord():   # casseroles de cuivre sous la hotte, cocotte, torchon
        tuyau('cs_b', [(1.10, D - .06, 1.78), (1.66, D - .06, 1.78)], .012, fe, 8); [(cylindre('cs', (1.18 + .19 * i, D - .10, 1.52), .085 - .012 * i, .085 - .012 * i, .05, cv, 28, .008, (0, -1, 0)), tuyau('cs_m', [(1.18 + .19 * i, D - .10, 1.58), (1.18 + .19 * i, D - .08, 1.77)], .010, cv, 8)) for i in range(3)]
        cylindre('co_p', (2.29, D - .18, .894), .11, .12, .13, uni('#3f8ed0', .35), 28, .012); cylindre('co_c', (2.29, D - .18, 1.024), .12, .10, .03, uni('#3f8ed0', .35), 28, .006); boule('co_b', (2.29, D - .18, 1.07), .02, uni('#2b2b3a', .5), seg=10); boite('tor', (1.98, D - .71, .34), (2.24, D - .69, .69), uni('#fff6e2', .95), .008); [boite('tor_r', (1.98, D - .714, z), (2.24, D - .688, z + .03), uni('#e8503a', .95), 0) for z in (.40, .47)]
    _mur(0, nord)
    if cartons:
        import decor_mamie_lieux as ML
        ML.cartons((ML.pile(-2.62, -1.05, 2, 90) + (ML.pile(-2.60, -1.75, 3, 88, 1) if cartons > 2 else [])) + (ML.pile(2.55, -1.35, 3, 92) + ML.pile(-1.95, -1.80, 2, 5, 1) if cartons > 1 else []) + (ML.pile(2.55, -2.05, 4, 88, 1) + ML.pile(-2.60, -2.45, 4, 90) + ML.pile(-1.9, -2.5, 4, 3) if cartons > 2 else []))
    if vide:   # tout ce qui part dans les cartons : il reste l'évier, la cuisinière, la table, les deux chaises et le vieux poêle
        S = {'bo', 'bo_c', 'as', 'eh', 'eh2', 'gi', 'gi_b', 'gi_m', 'rec', 'ail', 'ail_t', 'kt', 'kt_r', 'kt_t', 'kt_t2', 'tap', 'pn', 'pn_p', 'jar', 'tor', 'tor_r', 'ho_a', 'ho_c', 'ho_p', 'ca_i', 'ca_m', 'ca_b', 'ca_c', 'ca'}
        for o in list(bpy.data.objects):
            b = o.name.split('.')[0]; x = (o.matrix_world @ o.data.vertices[0].co).x if o.type == 'MESH' and o.data.vertices else 0
            if o.parent and o.parent.name.startswith('carton_k'): continue   # les cartons, eux, restent
            if b in S or b.split('_')[0] in ('bf', 'gt', 'rd', 'cs', 'co', 'fr', 'pm', 'po', 'cq', 'sl', 've') or (b == 'ho' and x < 0): bpy.data.objects.remove(o)
    _heure(heure, ampoule, feu); z = .752; R = dict(P); bas = epoque == 'bebe'
    if not vide:
        cylindre('pn', (.18, .92, z), .13, .15, .05, uni('#d8a860', .9), 28, .01); [boule('pn_p', (.12 + .10 * i, .92 + .03 * (i % 2), z + .07), .055, uni('#d88a3a', .7), (1.4, .8, .7), 18) for i in range(2)]; cylindre('ve_c', (.02, .28, z), .055, .07, .20, uni('#d8f0ff', .1), 28, .004); [cylindre('ve', (x, y, z), .032, .038, .10, uni('#c8ecff', .1), 20, .004) for x, y in ((-.30, .84), (.36, .24))]; [cylindre('sl', (.02 + .07 * i, 1.12, z), .022, .026, .07, uni(c, .4), 16, .006) for i, c in enumerate(('#ffffff', '#6a4a38'))]
    if not bas:
        if couvert: assiette((.42, .62, z), False)
        if casq: R['casquette_o'] = casquette((-.40, .30, z + .004), 200); R['casquette'] = (-.40, .30, z + .06)
        R.update(leo=(-.98, .62, .50), mamie_s=(.98, .62, .50), assiette=(-.44, .62, z), gaz=(1.95, 1.98, 0), devant=(.72, 1.20, 0), poele=(-2.5, .35, .9))
    else:   # vingt-deux ans plus tôt : toute la famille autour de la table, la chaise haute au sud
        for o in [q for n in ('ch_g', 'ch_d') if n in bpy.data.objects for q in list(bpy.data.objects[n].children) + [bpy.data.objects[n]]]: bpy.data.objects.remove(o)
        S = {'papi': (-1.02, .55, 44), 'mamie': (-.62, 1.32, 18), 'maman': (.62, 1.32, -18), 'papa': (1.04, .55, -44)}; [chaise('chf', (x + .07 * math.sin(math.radians(-a)), y + .07, 0), a, '#d8985a', '#e87a8a') for x, y, a in S.values()]; [assiette((x * .50, .55 + (y - .55) * .50, z), True, .85) for x, y, a in S.values()]
        if not haute: chaise('chf', (0, -.30, 0), 180, '#d8985a', '#8fd0f0'); R.update({k: (x, y, .50) for k, (x, y, a) in S.items()}, leo=(0, -.30, .52), poele=(-2.5, .35, .9)); return R
        b2 = MP.matiere('planches', '#f0c080', .4, (0, 90, 0)); hx, hy = 0, -.55; [tuyau('cht', [(hx + sx * .26, hy + sy * .26, 0), (hx + sx * .17, hy + sy * .16, .80)], .024, b2, 10) for sx in (-1, 1) for sy in (-1, 1)]; boite('cht_s', (hx - .20, hy - .19, .70), (hx + .20, hy + .19, .74), b2, .015); boite('cht_c', (hx - .18, hy - .17, .74), (hx + .18, hy + .17, .78), uni('#8fd0f0', .9), .02); boite('cht_d', (hx - .19, hy - .20, .74), (hx + .19, hy - .165, 1.20), b2, .02); boite('cht_t', (hx - .28, hy + .20, .93), (hx + .28, hy + .46, .96), uni('#fff6e4', .4), .015); cylindre('cht_b', (hx - .10, hy + .33, .96), .07, .085, .05, uni('#5ac8ff', .35), 28, .006); boule('cht_p', (hx - .10, hy + .33, 1.0), .068, uni('#ff9a2e', .6), (1, 1, .5), 20); [boule('cht_q', (hx + x, hy + y, .963), r, uni('#ff9a2e', .6), (1.2, 1, .25), 12) for x, y, r in ((.08, .28, .03), (.17, .40, .022), (.02, .42, .017), (-.22, .28, .02))]
        R.update({k: (x, y, .50) for k, (x, y, a) in S.items()}, bebe=(hx, hy, .79), poele=(-2.5, .35, .9))
    return R


VUES_TEST = {'adulte': [((-.2, -2.3, 1.6), (.5, 2.6, 1.15), 23), ((2.4, .1, 1.6), (-2.6, .5, 1.15), 25), ((-2.2, .9, 1.6), (2.8, .6, 1.1), 24), ((.0, -.6, 1.35), (-.5, .55, .8), 34), ((-.9, .35, 1.35), (-2.5, .35, 1.1), 30)], 'bebe': [((0, 2.5, 1.7), (0, -1.4, .9), 24), ((.1, -1.6, 1.5), (0, 1.6, 1.0), 23)]}
if __name__ == '__main__':
    import sys, time
    from decor_defauts_lieux import _rendre
    out = sys.argv[1]; pct = int(sys.argv[2]) if len(sys.argv) > 2 else 40; e = sys.argv[3] if len(sys.argv) > 3 else 'adulte'; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; t = time.time(); cuisine(sc, e); VI.lumiere(sc, 'jour'); print('décor', round(time.time() - t, 1), 's', len(bpy.data.objects), 'objets', flush=True); V = VUES_TEST[e]
    if len(sys.argv) > 4: V = [V[int(i)] for i in sys.argv[4].split(',')]
    _rendre(sc, V, out, f'mamie_{e}_', pct)
