"""Décors de la longue « VENDRE Tes DÉFAUTS » (29/12), dans le style des intérieurs de Valbrume (pièces à quatre murs).

    import decor_defauts as DD
    P = DD.boutique(sc) ; P = DD.palier(sc) ; DD.lumiere(sc, 'jour')
    b = DD.bocal('violet', pos, h=.30, bete=True, nom='RETARD')      # un bocal plein, fermé, avec sa petite créature
    v = DD.bocal_vide(pos, h=.42)                                     # un vrai bocal en verre, ouvert, pour les gros plans
    a = DD.armoire(pos)                                               # l'armoire coincée (objet vide : on la pousse, tout suit)
Repère : pièce centrée en (0, 0), sol à z = 0, mur du fond en y = +D (voir decor_village_interieurs).
Contrôle : python decor_defauts.py boutique|palier sortie [pct]
"""
import math
import os

import bpy
import numpy as np

import decor_village as DV
import decor_village_interieurs as VI
import matieres_peintes as MP
from decor_hall_gare import image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import boule
from decor_village import affiche, groupe, noms
from decor_village_interieurs import _coque, _fenetre, _l, _mur, _porte, _suspension, chaise, lumiere

R90 = math.pi / 2; ENCRE = '#2b2470'
COULEURS = {'violet': '#9a5ae0', 'vert': '#4fc05a', 'rouge': '#e8503a', 'bleu': '#4a9cf0', 'jaune': '#ffc62e', 'rose': '#ff7ab0', 'orange': '#ff8a3a', 'turquoise': '#38c0b0'}
_G = {}


def _verre():
    """Verre mince, clair, qui laisse voir dedans sans coûter de rebonds : transparent au centre, bord bleuté et brillant."""
    if 'v' in _G: return _G['v']
    m = bpy.data.materials.new('verre_mince'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); x = nt.nodes.new('ShaderNodeMixShader'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); g = nt.nodes.new('ShaderNodeBsdfGlossy'); f = nt.nodes.new('ShaderNodeLayerWeight'); r = nt.nodes.new('ShaderNodeMapRange')
    t.inputs[0].default_value = (.93, .98, 1, 1); g.inputs[0].default_value = (.80, .93, 1, 1); g.inputs[1].default_value = .12; f.inputs[0].default_value = .35; r.inputs[3].default_value = .05; r.inputs[4].default_value = .75
    nt.links.new(f.outputs['Facing'], r.inputs[0]); nt.links.new(r.outputs[0], x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(g.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); _G['v'] = m; return m


def _yeux(x, y, z, r, ecart=1.15, regard=(0, 0)):
    for s in (-1, 1): boule('oe', (x + s * r * ecart, y, z), r, uni('#ffffff', .25), (1, .55, 1.12), 14); boule('pu', (x + s * r * ecart + regard[0] * r, y - r * .48, z + regard[1] * r), r * .46, uni('#22183a', .3), (1, .5, 1.1), 10)


def bocal(coul='violet', pos=(0, 0, 0), h=.30, bete=True, nom=None, cap=0, graine=0):
    """Bocal plein et fermé : liquide coloré qui luit, couvercle doré, reflet, et deux yeux qui regardent dehors."""
    av = noms(); c = COULEURS.get(coul, coul); r = h * .33; cylindre('bo_v', (0, 0, 0), r, r, h * .80, uni(c, .12, 0, .32), 20, h * .05); cylindre('bo_c', (0, 0, h * .80), r * .82, r * .82, h * .08, uni('#ffe9b8', .4), 20, .003); cylindre('bo_k', (0, 0, h * .86), r * .96, r * .92, h * .13, uni('#e0a040', .28, .7), 20, .006)
    boite('bo_r', (-r * .72, -r * .80, h * .16), (-r * .56, -r * .70, h * .68), uni('#ffffff', .2, 0, .5), .006)
    if bete: _yeux(0, -r * .90, h * .56, h * .062, regard=((-.25, 0), (.25, 0), (0, .2), (0, -.25))[graine % 4])
    if nom: image('bo_e', affiche('bocal_' + nom, [(nom, 120, 105)], 640, 210, '#fff6e2', ENCRE, ENCRE), r * 1.72, r * .565, (0, -r * 1.02, h * .22), (R90, 0, 0), emit=.25)
    return groupe('bocal', av, pos, cap)


def bocal_vide(pos=(0, 0, 0), h=.42, cap=0, nom=None):
    """Grand bocal transparent et ouvert. Couvercle posé à côté."""
    av = noms(); r = h * .34; v = _verre(); cylindre('bv', (0, 0, 0), r, r, h * .86, v, 48, h * .04); cylindre('bv_f', (0, 0, .002), r * .95, r * .95, h * .035, uni('#a8d4e8', .12), 48, .004)
    n = 40; tuyau('bv_b', [(r * .97 * math.cos(2 * math.pi * i / n), r * .97 * math.sin(2 * math.pi * i / n), h * .87) for i in range(n + 1)], h * .022, uni('#bfe2f2', .10), 10); boite('bv_r', (-r * .685, -r * .78, h * .34), (-r * .645, -r * .74, h * .66), uni('#ffffff', .2, 0, .25), .004)
    cylindre('bv_k', (r * 2.1, -r * .3, 0), r * .98, r * .94, h * .11, uni('#e0a040', .28, .7), 32, .008)
    if nom: image('bv_e', affiche('bocal_' + nom, [(nom, 120, 105)], 640, 210, '#fff6e2', ENCRE, ENCRE), r * 1.5, r * .49, (0, -r * 1.02, h * .20), (R90, 0, 0), emit=.25)
    return groupe('bocal_vide', av, pos, cap)


def _copie(modele, pos, cap=0):
    """Même bocal, autre place : les maillages sont partagés, donc 150 bocaux ne coûtent presque rien."""
    r = bpy.data.objects.new('bocal', None); bpy.context.scene.collection.objects.link(r)
    for o in modele.children: c = o.copy(); c.parent = r; bpy.context.scene.collection.objects.link(c)
    r.location = pos; r.rotation_euler.z = math.radians(cap); return r


def _etagere(D, x0, x1, zs, bo, g, mod, trou=()):
    """Rayonnage du sol au plafond contre le mur nord, plein de bocaux de toutes les couleurs. trou = (x, z) à laisser libre."""
    boite('et_f', (x0, D - .04, .06), (x1, D - .01, zs[-1] + .02), uni('#5a2f4a', .85), 0); nb = max(1, round((x1 - x0) / 1.15)); [boite('et_m', (x - .03, D - .36, 0), (x + .03, D, zs[-1] + .04), bo, .01) for x in np.linspace(x0, x1, nb + 1)]
    for a, b in zip(zs[:-1], zs[1:]):
        boite('et_p', (x0 - .02, D - .38, a - .04), (x1 + .02, D, a), bo, .008); x = x0 + .16
        while x < x1 - .12:
            h = min(b - a - .07, g.uniform(.24, .36)); proche = min(abs(x - m) for m in np.linspace(x0, x1, nb + 1)) < .11
            if proche: x += .05; continue
            if not any(abs(x - tx) < .16 and a <= tz < b for tx, tz in trou): k = g.integers(0, len(mod)); q = _copie(mod[k], (x, D - .19 + g.uniform(-.03, .03), a)); q.scale = (h / .30,) * 3
            x += h * .66 + g.uniform(.03, .09)
    boite('et_c', (x0 - .05, D - .42, zs[-1] - .02), (x1 + .05, D, zs[-1] + .06), bo, .02)


def boutique(sc, trou=(), pendule=None, calendrier=False, porte=0, gratuit=True):
    """« J'achète vos défauts » : murs entiers de bocaux colorés, comptoir en bois, balance en cuivre, vitraux, échelle.
    pendule = 'HH:MM' : la grosse horloge au-dessus de la porte (P['horloge'].regler) ; calendrier = le dimanche entouré en rouge ; porte = degrés d'ouverture (P['porte_ob'] pivote)."""
    X, D, H = 3.1, 3.0, 3.2; bo = MP.matiere('planches', '#b8683a', .45, (0, 90, 0)); b2 = MP.matiere('planches', '#d8904a', .5); mu = MP.matiere('crepi', '#3f8f94', .8, varie=.07); cu = uni('#e8923a', .22, .85); g = np.random.default_rng(4)
    _coque(X, D, H, mu, MP.matiere('planches', '#d09a5c', .6), '#fff0d8', '#8a4a2a'); [boite('po', (-X, y - .08, H - .16), (X, y + .08, H + .02), bo, .015) for y in (-1.7, 0, 1.7)]
    mod = [bocal(c, (0, 0, -9), .30, graine=i) for i, c in enumerate(COULEURS)] + [bocal(c, (0, 0, -9), .30, bete=False) for c in ('violet', 'rose', 'jaune')]; zs = (.12, .58, 1.02, 1.46, 1.90, 2.34, 2.76)
    def nord():
        _etagere(D, -2.95, 2.95, zs, bo, g, mod, trou); image('ens', affiche('enseigne_b', [('J’ACHÈTE VOS DÉFAUTS', 150, 95)], 1800, 190, '#5a2f6a', '#ffd86a', '#ffd86a'), 2.9, .306, (0, D - .43, 2.96), (R90, 0, 0), emit=.35)
    _mur(0, nord); _mur(90, lambda: _etagere(D + .1, -2.4, 2.4, zs, bo, g, mod))
    def est():
        E = X; _etagere(E, .55, 2.4, zs, bo, g, mod)
        # rideau de l'arrière-boutique
        ri = uni('#a83a6a', .9); tuyau('ri_t', [(-2.3, E - .14, 2.35), (-.2, E - .14, 2.35)], .02, cu, 10); [cylindre('ri', (-2.2 + .115 * i, E - .13, .03), .072, .060, 2.31, ri, 12, .01) for i in range(18)]
        image('rg', affiche('regle', [('NI REPRIS', 100, 90), ('NI ÉCHANGÉ', 100, 210), ('(voir page 3)', 54, 310)], 640, 380, '#fff6e2', '#a83a6a', '#a83a6a'), .74, .44, (.18, E - .012, 1.75), (R90, .03, 0), emit=.2)
        if calendrier: image('cal', _calendrier(), .56, .60, (.18, E - .012, 1.16), (R90, -.02, 0), emit=.25)
    _mur(-90, est)
    T = {}
    def sud():
        T['porte_ob'] = _porte(D, -.55, .55, 2.25, '#7a3a6a', 'sol_jour', ouverte=porte)
        for a, b in ((-2.75, -1.05), (1.05, 2.75)):   # vitraux : des carreaux de couleur qui brillent
            nx, nz = 5, 5; L, Z = b - a, 1.55; boite('vi_c', (a - .09, D - .08, .76), (b + .09, D, .85), bo, .012); boite('vi_c', (a - .09, D - .08, 2.40), (b + .09, D, 2.49), bo, .012); [boite('vi_c', (x - .045, D - .08, .8), (x + .045, D, 2.45), bo, .012) for x in (a - .045, b + .045)]
            for i in range(nx):
                for j in range(nz): c = ('#ffd36a', '#ff9ac0', '#9adcf8', '#b8f0a0', '#d8b0ff', '#fff2c8')[(i * 2 + j * 3 + (i * j) % 3) % 6]; boite('vi', (a + L * i / nx + .012, D - .03, .85 + Z * j / nz + .012), (a + L * (i + 1) / nx - .012, D - .015, .85 + Z * (j + 1) / nz - .012), uni(c, .3, 0, .85), .004)
            boite('vi_n', (a, D - .014, .85), (b, D - .004, .85 + Z), uni('#3a2433', .8), 0)
        boule('cl', (.32, D - .13, 2.42), .055, uni('#ffd23a', .2, .8), seg=14)
    _mur(180, sud)
    # comptoir : la dame est derrière (nord), toi devant
    y0, y1 = .75, 1.38; boite('co', (-1.55, y0, 0), (1.55, y1, .92), b2, .02); [boite('co_p', (-1.47 + .60 * i, y0 - .022, .12), (-.95 + .60 * i, y0, .80), MP.matiere('planches', '#e8a860', .5), .016) for i in range(5)]; boite('co_h', (-1.65, y0 - .09, .92), (1.65, y1 + .05, .99), bo, .02); boite('co_b', (-1.55, y0 - .03, 0), (1.55, y0, .09), uni('#5a2f6a', .5), .008)
    x = -1.05; yb = 1.06; cylindre('ba_s', (x, yb, .99), .15, .12, .035, cu, 36, .008); cylindre('ba_m', (x, yb, 1.02), .016, .016, .46, cu, 14, .003); tuyau('ba_f', [(x - .27, yb, 1.44), (x, yb, 1.47), (x + .27, yb, 1.50)], .012, cu, 10); boule('ba_b', (x, yb, 1.51), .030, cu, seg=16)
    for s, z in ((-1, 1.44), (1, 1.50)): [tuyau('ba_c', [(x + s * .27, yb, z), (x + s * .27 + .10 * math.cos(a), yb + .10 * math.sin(a), z - .25)], .004, cu, 6) for a in (.5, 2.6, 4.7)]; cylindre('ba_p', (x + s * .27, yb, z - .275), .05, .125, .035, cu, 32, .005)
    boite('re', (.92, .98, .99), (1.36, 1.28, 1.16), cu, .03); boite('re_e', (.98, 1.10, 1.16), (1.30, 1.24, 1.34), cu, .02); [cylindre('re_t', (1.00 + .07 * i, 1.03 + .06 * j, 1.16), .020, .020, .02, uni('#fff6e2', .4), 14, .004) for i in range(5) for j in range(2)]; boite('re_v', (1.02, 1.095, 1.20), (1.26, 1.10, 1.30), uni('#fff6e2', .3, 0, .3), .004)
    boite('li', (.42, .96, .99), (.74, 1.20, 1.03), uni('#5a2f6a', .6), .008); boite('li_p', (.43, .97, 1.028), (.73, 1.19, 1.036), uni('#fff6e2', .9), .002); tuyau('li_s', [(.66, 1.02, 1.05), (.72, 1.16, 1.15)], .006, uni('#22409a', .4), 6)
    # échelle de bibliothèque contre les bocaux, tapis, sellette, lampes
    [tuyau('ec', [(x, 1.95, 0), (x, 2.55, 2.45)], .024, b2, 10) for x in (1.75, 2.20)]; [tuyau('ec_b', [(1.75, 1.95 + .6 * t, 2.45 * t), (2.20, 1.95 + .6 * t, 2.45 * t)], .017, b2, 8) for t in np.linspace(.10, .92, 8)]
    [cylindre('tap', (0, -.75, .001 + .003 * i), R, R, .005, uni(c, .95), 64) for i, (R, c) in enumerate(((1.30, '#5a2f6a'), (1.16, '#ffc62e'), (1.02, '#a83a6a')))]; pot('pl', (2.65, -2.5, 0), .24, .42, ('#58ae50', '#3f8f2c', '#8fd06a'), 5, '#ffc62e')
    if gratuit: bocal('#c8c8b8', (-2.35, -2.35, 0), .34, True, 'GRATUIT', 150, 3)
    for (x, y), c in (((-1.3, .5), '#ffc62e'), ((1.3, .5), '#ff7ab0'), ((0, -1.2), '#38c0b0')): _suspension(x, y, H, c, 2.42, 5)
    _l('b_h', 125, 2.6, (1, .93, .80), (0, .1, 3.05)); _l('b_n', 46, 2.4, (1, .90, .74), (0, 2.0, 3.0), (18, 0, 0)); _l('b_s', 74, 2.6, (1, .92, .84), (0, -2.6, 2.6), (54, 0, 0)); _l('b_v', 30, 1.6, (1, .78, .88), (-1.9, -2.7, 1.7), (88, 0, 0))
    if pendule: from decor_defauts_lieux import horloge; T['horloge'] = horloge((0, -D + .04, 2.76), .30, '#8a4a2a', (0, 1)); T['horloge'].mettre(pendule)
    return {**T, 'pendule': (0, -D + .1, 2.76), 'calendrier': (X - .02, -.18, 1.16), 'dame': (0, 1.78, 0), 'toi': (0, -.05, 0), 'comptoir': (0, 1.02, .99), 'bocal': (-.18, .98, .99), 'balance': (-1.05, 1.06, 1.25), 'porte': (0, -2.4, 0), 'client_g': (-1.5, -.9, 0), 'client_d': (1.5, -.8, 0), 'gratuit': (-2.35, -2.35, 0)}


def _calendrier():
    """La page du mois : le dernier dimanche entouré deux fois au feutre rouge."""
    from PIL import Image, ImageDraw
    from decor_hall_gare import _font
    p = os.path.join(DV.TMP, 'calendrier.png'); os.makedirs(DV.TMP, exist_ok=True); im = Image.new('RGB', (840, 900), '#fffdf2'); d = ImageDraw.Draw(im); d.rectangle([0, 0, 840, 190], fill='#e8503a'); d.text((420, 98), 'JUIN', font=_font(130), fill='#fffdf2', anchor='mm')
    for i, t in enumerate('LMMJVSD'): d.text((90 + 110 * i, 245), t, font=_font(58), fill='#e8503a' if i == 6 else '#8a84a0', anchor='mm')
    for n in range(1, 31): i = n + 1; x, y = 90 + 110 * (i % 7), 335 + 112 * (i // 7); d.text((x, y), str(n), font=_font(62), fill='#e8503a' if i % 7 == 6 else ENCRE, anchor='mm')
    x, y = 90 + 110 * 6, 335 + 112 * 3; [d.ellipse([x - 62 - k, y - 56 + k, x + 60 + k, y + 58 - k], outline='#d8102a', width=11) for k in (0, 9)]; im.save(p); return p


def armoire(pos=(0, 0, 0), cap=0):
    """La grosse armoire, COUCHÉE en travers : longueur en X (2,3 m), portes vers la caméra, corniche à droite, pieds à gauche. Origine = milieu du dessous."""
    av = noms(); b = MP.matiere('planches', '#8a3a24', .5, (0, 90, 0)); c = MP.matiere('planches', '#c06a34', .6, (0, 90, 0)); q = uni('#ffe2a8', .55); do = uni('#ffd23a', .22, .85); ro = uni('#e8503a', .5); ve = uni('#4a9a4a', .5)
    boite('ar', (-1.10, -.30, 0), (1.06, .30, .92), b, .03); boite('ar_t', (1.02, -.36, -.05), (1.12, .36, .97), b, .03); boite('ar_t2', (1.10, -.41, -.10), (1.20, .41, 1.02), c, .035); boite('ar_b', (-1.18, -.34, -.03), (-1.06, .34, .95), b, .03)
    for z0, z1 in ((.05, .445), (.475, .87)):
        boite('ar_p', (-1.02, -.335, z0), (.99, -.295, z1), c, .02); zm = (z0 + z1) / 2
        for x0, x1 in ((-.93, -.10), (.10, .90)):   # panneaux peints, une fleur au milieu
            boite('ar_q', (x0, -.350, z0 + .06), (x1, -.325, z1 - .06), q, .014); xm = (x0 + x1) / 2; [boule('ar_f', (xm + .058 * math.cos(a), -.352, zm + .058 * math.sin(a)), .036, ro, (1, .25, 1), 12) for a in np.linspace(0, 2 * math.pi, 6)[:-1]]; boule('ar_f', (xm, -.356, zm), .030, do, (1, .3, 1), 12); [boule('ar_f', (xm + s_ * .19, -.350, zm), .07, ve, (1, .15, .35), 12) for s_ in (-1, 1)]
    [boule('ar_n', (0, -.372, z), .032, do, seg=16) for z in (.395, .525)]; [boule('ar_g', (-1.24, y, z), .075, b, seg=16) for y in (-.24, .24) for z in (.09, .83)]
    image('ar_h', affiche('haut', [('HAUT', 130, 85), ('>>>', 130, 205)], 420, 280, '#fff6e2', '#c8503a', '#c8503a'), .27, .18, (-.985 + .17, -.358, .81), (R90, 0, 0), emit=.15)
    return groupe('armoire', av, pos, cap)


def _couloir(nom, mur, sol, porte, bazar):
    """Ce qu'on voit par une porte ouverte : l'entrée de l'appartement en perspective (murs, parquet, porte du fond) ; bazar = manteaux, cartons et chaussures en tas. Rend le chemin de l'image."""
    from PIL import Image, ImageDraw, ImageFilter
    p = os.path.join(DV.TMP, f'couloir_{nom}.png'); os.makedirs(DV.TMP, exist_ok=True); W, H = 530, 1250; im = Image.new('RGB', (W, H), mur); d = ImageDraw.Draw(im); f = lambda c, k: tuple(max(0, min(255, int(int(c[i:i + 2], 16) * k))) for i in (1, 3, 5))
    a, b, t, z = 150, 380, 300, 900; d.polygon([(0, 0), (W, 0), (b, t), (a, t)], fill=f('#fff2dc', .80)); d.polygon([(0, 0), (a, t), (a, z), (0, H)], fill=f(mur, .72)); d.polygon([(W, 0), (b, t), (b, z), (W, H)], fill=f(mur, .86)); d.rectangle([a, t, b, z], fill=f(mur, .95)); d.polygon([(0, H), (a, z), (b, z), (W, H)], fill=f(sol, .85))
    for i in range(1, 6): d.line([(W * i / 6, H), (a + (b - a) * i / 6, z)], fill=f(sol, .62), width=4)
    for q in ((0, 0, a, t), (W, 0, b, t), (0, H, a, z), (W, H, b, z), (a, t, b, t), (a, z, b, z), (a, t, a, z), (b, t, b, z)): d.line(q, fill=ENCRE, width=6)
    d.rectangle([215, 470, 330, z], fill=porte, outline=ENCRE, width=6); d.ellipse([306, 690, 320, 704], fill='#ffd23a', outline=ENCRE, width=3)
    if bazar:
        for x, y, c in ((40, 420, '#e8503a'), (74, 440, '#3f8ed0'), (104, 455, '#ffc62e')): d.polygon([(x, y), (x + 40, y + 24), (x + 36, y + 300), (x - 14, y + 330)], fill=c, outline=ENCRE, width=5)
        for x, y, w, h in ((395, 900, 125, 150), (410, 800, 95, 102), (372, 850, 60, 60)): d.rectangle([x, y, x + w, y + h], fill='#d9a062', outline=ENCRE, width=6); d.line([(x, y + h * .3), (x + w, y + h * .3)], fill='#b87c42', width=6)
        for x, y, c in ((150, 1110, '#e8503a'), (240, 1070, '#fff6e2'), (290, 1140, '#3f9a94')): d.ellipse([x, y, x + 86, y + 38], fill=c, outline=ENCRE, width=5)
    im.filter(ImageFilter.GaussianBlur(1.2)).save(p); return p


def _porte_palier(D, x0, coul, nom, num, ouverte=0, oeil=True, dedans=None):
    """Porte d'appartement à la taille des persos (2,3 m) : œilleton, numéro, sonnette, paillasson. Sur le mur nord ; rend l'objet qui pivote."""
    x1 = x0 + 1.06
    if dedans: image('po_dedans', dedans, 1.06, 2.50, ((x0 + x1) / 2, D - .008, 1.25), (R90, 0, 0), emit=.35)
    av = noms(); p = _porte(D, x0, x1, 2.50, coul, ouverte=ouverte, nom=nom); av2 = noms(); m = .53
    if oeil: cylindre('oeil', (m, -.050, 1.82), .046, .042, .022, uni('#ffd23a', .22, .85), 28, .004, (0, -1, 0)); boule('oeil_v', (m, -.074, 1.82), .025, uni('#22183a', .08), (1, .4, 1), 16)
    image('nu', affiche('num' + num, [(num, 150, 100)], 200, 200, '#fff6e2', ENCRE, ENCRE), .17, .17, (m, -.066, 2.08), (R90, 0, 0), emit=.2)
    for o in list(bpy.data.objects):
        if o.name not in av2 and o.parent is None: o.parent = p
    boite('son', (x1 + .20, D - .03, 1.26), (x1 + .30, D, 1.41), uni('#fff6e2', .4), .008); boule('son_b', (x1 + .25, D - .036, 1.345), .022, uni('#e8503a', .3), seg=12); return p


def palier(sc, ouverte_toi=0, ouverte_adrien=0, avec_armoire=True, vue='haut_jour', rayure=False, ouverte_voisine=0):
    """Le palier du troisième : ta porte à gauche (12), celle d'Adrien à droite (13), l'escalier au fond, l'armoire coincée en travers.
    vue = image de la fenêtre ('haut_nuit' le soir, avec decor_defauts_lieux.nuit) ; rayure = la longue trace de l'armoire traînée jusqu'à la porte 13."""
    X, D, H = 2.7, 2.5, 3.35; mu = MP.matiere('crepi', '#ffd9a0', .8, varie=.08); bo = MP.matiere('planches', '#b8683a', .45, (0, 90, 0)); ba = uni('#c8503a', .5); cr = uni('#fff6e2', .5); so = MP.matiere('damier', None, .8, varie=.05); ma = MP.matiere('planches', '#e0a05a', .5, (0, 90, 0)); fer = uni('#2f4a8a', .4, .3); ye, GA, MO = 1.20, -.78, .34
    # sol en deux morceaux (le trou de l'escalier qui descend), murs, plafond
    boite('sol', (-X, -D, -.12), (X, ye, 0), so, 0); boite('sol2', (GA, ye, -.12), (X, D, 0), so, 0); boite('plafond', (-X - .2, -D - .2, H), (X + .2, D + .2, H + .1), uni('#fff2dc', .9, 0, .12), 0)
    [boite('m', a, b, mu, 0) for a, b in (((-X, D, -2.2), (X, D + .2, H)), ((-X, -D - .2, 0), (X, -D, H)), ((X, -D, 0), (X + .2, D, H)), ((-X - .2, -D, -2.2), (-X, D, H)))]; boite('bas', (-X, ye - .02, -2.2), (GA, ye, -.12), mu, 0)
    bl = uni('#3f9a94', .5)
    def bas(X_, D_, a=None, b=None): a = -X_ if a is None else a; b = X_ if b is None else b; boite('so_b', (a, D_ - .02, 0), (b, D_, 1.04), bl, .004); boite('so_l', (a, D_ - .045, 1.04), (b, D_, 1.10), cr, .008); boite('so_p', (a, D_ - .035, 0), (b, D_, .13), cr, .008)
    _mur(0, lambda: bas(X, D, GA, X)); T = {}
    def ouest(): bas(D, X, -D, -.63); bas(D, X, .63, D); T['toi'] = _porte_palier(X, -.53, '#2f9a4a', 'porte_toi', '12', ouverte_toi, dedans=_couloir('toi', '#ffd27a', '#c8803f', '#e8875a', True)); boite('pai', (-.42, X - .62, .0), (.44, X - .12, .018), uni('#c8503a', .95), .006); 
    _mur(90, ouest)
    def est(): bas(D, X, -D, -.63); bas(D, X, .63, D); T['adrien'] = _porte_palier(X, -.53, '#3f6fd0', 'porte_adrien', '13', ouverte_adrien, dedans=_couloir('adrien', '#c4d8ea', '#b0a08c', '#f4f1ea', False)); boite('pai', (-.42, X - .62, .0), (.44, X - .12, .018), uni('#5a6a9a', .95), .006)
    _mur(-90, est)
    # escalier : il monte vers la droite et descend vers la gauche
    n, g_, h_ = 11, .27, .18
    for i in range(n):
        x = MO + g_ * i
        if x > X - .05: break
        boite('ma', (x, ye + .06, 0), (min(X, x + g_ + .03), D, h_ * (i + 1)), cr, .006); boite('ma_h', (x - .03, ye + .02, h_ * (i + 1)), (min(X, x + g_ + .02), D, h_ * (i + 1) + .035), ma, .010)
    for i in range(7): x = GA - g_ * i; boite('md', (max(-X, x - g_), ye, -h_ * (i + 1) - .5), (x, D, -h_ * (i + 1)), cr, .006); boite('md_h', (max(-X, x - g_ - .02), ye, -h_ * (i + 1)), (x + .03, D, -h_ * (i + 1) + .03), ma, .010)
    # rampes : montante, et garde-corps au-dessus du trou
    a_, b_ = MO - .05, GA - .06; boule('ra_p', (a_, ye, 1.02), .070, uni('#ffd23a', .25, .8), seg=20); cylindre('ra_c', (a_, ye, 0), .045, .038, .96, bo, 18, .008); tuyau('ra_h', [(a_, ye, .90), (MO + .20, ye, 1.03), (2.68, ye, 1.03 + (2.48 - MO) * h_ / g_)], .032, bo, 12); [cylindre('ra_b', (MO + .20 + g_ * i, ye, h_ * (i + 1)), .013, .013, .84, fer, 10) for i in range(8)]
    cylindre('ga_c', (b_, ye, 0), .045, .038, .90, bo, 18, .008); boule('ga_p', (b_, ye, .95), .062, uni('#ffd23a', .25, .8), seg=20); tuyau('ga_h', [(-X, ye, .83), (b_, ye, .83)], .032, bo, 12); [cylindre('ga_b', (x, ye, 0), .013, .013, .83, fer, 10) for x in np.arange(-X + .16, b_ - .06, .17)]
    _mur(0, lambda: _fenetre(D, -1.95, -.55, 1.75, 2.95, vue, '#fff6e2', None, 1.0, True, 1))
    image('et', affiche('etage', [('3', 260, 170)], 340, 340, '#c8503a', '#fff6e2', '#fff6e2'), .42, .42, (.12, D - .012, 2.62), (R90, 0, 0), emit=.25)
    pot('pl', (2.35, -2.1, 0), .22, .38, ('#58ae50', '#3f8f2c', '#8fd06a'), 5, '#ffc62e'); pot('pl2', (-2.40, .92, 0), .15, .26, ('#e8402e', '#ff7a50', '#ffc62e'), 8, '#3f8ed0')
    def sud():   # troisième porte (la voisine aux courses), tableau, porte-parapluies, avis
        bas(X, D, -X, -1.62); bas(X, D, -.36, X); T['voisine'] = _porte_palier(D, -1.52, '#f0a020', 'porte_voisine', '14'); boite('pai', (-1.42, D - .62, 0), (-.56, D - .12, .018), uni('#3f9a94', .95), .006)
        image('avis', affiche('avis', [('MERCI DE NE PAS', 60, 80), ('COURIR', 110, 190), ('DANS L’ESCALIER', 60, 300)], 560, 380, '#fff6e2', '#c8503a', '#c8503a'), .66, .45, (.55, D - .012, 1.92), (R90, -.03, 0), emit=.2)
        cylindre('pp', (1.35, D - .24, 0), .13, .16, .46, uni('#3f6fd0', .35), 28, .012); [(tuyau('pp_t', [(1.35 + dx, D - .24, .10), (1.35 + dx * 2.2, D - .22, .86)], .030, uni(c, .6), 10), tuyau('pp_m', [(1.35 + dx * 2.2, D - .22, .84), (1.35 + dx * 2.4, D - .22, .97), (1.35 + dx * 2.4 + .05, D - .22, 1.01), (1.35 + dx * 2.4 + .09, D - .22, .97)], .013, uni('#8a4a2a', .4), 8)) for dx, c in ((-.05, '#e8503a'), (.01, '#ffc62e'), (.06, '#7a3a9a'))]
        cylindre('ap', (1.45, D - .03, 2.3), .05, .05, .10, uni('#ffd23a', .25, .8), 20, .006, (0, -1, 0)); boule('ap_b', (1.45, D - .20, 2.33), .11, uni('#fff2c8', .4, 0, 2.2), seg=20)
    _mur(180, sud); T['armoire'] = None
    if avec_armoire: T['armoire'] = a = armoire((-.44, ye + .02, 1.055)); a.rotation_euler = (0, math.radians(-3.6), math.radians(-3))
    if rayure:
        q = uni('#5a3a30', .9); g = np.random.default_rng(8)
        for dy in (-.26, .22): tuyau('ry', [(x, y + dy + .012 * math.sin(9 * x), .004) for x, y in ((-.75, .92), (-.3, .80), (.4, .52), (1.1, .22), (1.8, .06), (2.62, .02))], .011, q, 6)
        [boite('ry_c', (x, y, .001), (x + g.uniform(.02, .05), y + .012, .012), uni('#c06a34', .8), .002) for x, y in zip(g.uniform(-.5, 2.3, 9), g.uniform(-.1, .7, 9))]
    _suspension(.6, -.9, H, '#ff8a3a', 2.80, 5); _l('p_h', 96, 2.4, (1, .92, .78), (0, -.2, 3.25)); _l('p_f', 46, 1.2, (.86, .94, 1), (-1.15, 2.3, 2.0), (-78, 0, 0)); _l('p_d', 66, 2.6, (1, .93, .84), (0, -2.3, 2.9), (56, 0, 0))
    return dict(T, porte12=(-2.05, 0, 0), porte13=(2.05, 0, 0), milieu=(0, -.35, 0), sous=(-.22, 1.2, 0), escalier=(-.22, 1.85, 0), haut=(1.5, 1.85, h_ * 6))


VUES_TEST = {'boutique': [((.7, -2.6, 1.65), (-.1, 2.6, 1.35), 24), ((.35, -.1, 1.45), (-.25, 1.6, 1.25), 34), ((-1.0, 2.3, 1.7), (.6, -2.8, 1.2), 22), ((-.1, .25, 1.35), (-.18, 1.0, 1.15), 32)],
             'palier': [((.5, -2.3, 1.6), (-.1, 2.2, 1.15), 22), ((1.6, -1.6, 1.55), (-2.4, .6, 1.2), 26), ((-1.7, -1.5, 1.55), (2.4, .3, 1.25), 26), ((-.2, .6, 1.5), (.3, -2.4, 1.4), 22)]}

if __name__ == '__main__':
    import sys
    from mathutils import Vector
    import nature_toi as NT
    q, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = {'boutique': boutique, 'palier': palier}[q](sc); lumiere(sc, 'jour')
    if q == 'boutique': bocal_vide(P['bocal'], .42); bocal('violet', (.25, .95, .99), .32, True, 'RETARD')
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1920, 1080; r.resolution_percentage = int(sys.argv[3]) if len(sys.argv) > 3 else 40; c = sc.cycles; c.samples = 6; c.use_denoising = True; c.denoising_quality = 'FAST'; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for i, (p, v, l) in enumerate(VUES_TEST[q]): k = bpy.data.cameras.new('c'); k.lens = l; o = NT.lier(bpy.data.objects.new('c', k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/{q}{i}.jpg'; bpy.ops.render.render(write_still=True)
