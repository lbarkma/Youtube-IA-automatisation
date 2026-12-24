"""Ville des robots façon TOI (23/12) : grande place en plein jour, façades vives, bornes de recharge, portique à humains, bulle de verre.

    import decor_ville_robots as V
    P = V.ville(sc, fps, duree, heure='8:11')                     # P['rue_g'], P['rue_d'], P['bornes'][i], P['banc'], P['porte_boulon']
    G = V.portique(sc, fps, [(0, 'attente'), (4.2, 'vert'), (19.8, 'rouge')])   # G['devant'], G['dans'], G['inspecteur'], G['bulle']
    V.foule(C, dossier_de_dessins, V.file_attente())               # des dizaines de robots figés mais jamais immobiles (ils se dandinent)
    V.frigo_mot((40, 0, 0))                                        # le frigo abandonné et son mot « On revient vite ! » (loin du reste)
    V.fusee(sc, fps, t0, t1)                                       # la fusée des humains qui s'en va dans le ciel
    V.lumiere(sc)

Repère : la caméra regarde vers +Y. Façades en y = 11 ; place de y = -6 à 11 ; le portique est en (0, 2.2), la file attend derrière lui.
"""
import glob
import math
import os

import bpy
import numpy as np
from PIL import Image, ImageDraw

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import _font, image
from decor_maison_campagne import boite, cylindre, tuyau, uni
from decor_salon_noel import boule

TMP = '/tmp/decor_ville_robots'; ENCRE = '#2b2470'; R90 = math.pi / 2
YF, PY = 11.0, 2.2
MAISONS = (   # x0, largeur, hauteur, mur, bois, enseigne, store
    (-13.2, 4.4, 6.4, '#ff9a6e', '#3f8f86', 'PIÈCES DÉTACHÉES', '#3fae9a'), (-8.8, 4.2, 5.6, '#ffd45e', '#e8643a', 'CHEZ BOULON', '#ff7a4a'),
    (-4.6, 4.4, 7.2, '#6ecbe0', '#fff4de', 'HUILE & CAFÉ', '#ffc62e'), (-.2, 4.6, 6.0, '#ff9dbd', '#4a6ad0', 'COIFFEUR', '#5a8af0'),
    (4.4, 4.2, 6.8, '#9ade8c', '#e8503a', 'CORDONNIER', '#ff5a6e'), (8.6, 4.8, 5.8, '#c3a2f4', '#fff4de', 'ÉCOLE', '#8a5ad0'))


def _texte(d, c, t, sz, encre):
    """Texte centré en c. « IV » se touchent dans cette police (SUIVANT se lisait SUMANT) : là, on écarte les lettres."""
    if 'IV' not in t: d.text(c, t, font=_font(sz), fill=encre, anchor='mm'); return
    L = [d.textlength(k, font=_font(sz)) for k in t]; e = sz * .11; x = c[0] - (sum(L) + e * (len(t) - 1)) / 2
    for k, l in zip(t, L): d.text((x, c[1]), k, font=_font(sz), fill=encre, anchor='lm'); x += l + e


def _affiche(nom, lignes, w, h, fond, encre='#ffffff', bord=None, dessin=None):
    """Panneau peint : lignes = [(texte, taille, y)] centrées."""
    os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (w, h), fond); d = ImageDraw.Draw(im)
    if bord: d.rounded_rectangle([10, 10, w - 10, h - 10], 26, outline=bord, width=12)
    if dessin: dessin(d, w, h)
    for t, sz, y in lignes:
        while d.textlength(t, font=_font(sz)) > w - 60: sz -= 3
        _texte(d, (w / 2, y), t, sz, encre)
    p = f'{TMP}/{nom}.png'; im.save(p); return p


def _engrenage(nom, c, r, m, dents=10, ep=.12, fps=24, duree=0, tours=.06):
    """Roue dentée debout, face à nous ; tours = tours par seconde (0 = fixe)."""
    pts = []
    for i in range(dents * 4): a = 2 * math.pi * i / (dents * 4); k = r if i % 4 in (1, 2) else r * .80; pts.append((k * math.cos(a), k * math.sin(a)))
    n = len(pts); V = [(x, -ep / 2, z) for x, z in pts] + [(x, ep / 2, z) for x, z in pts]; F = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new(nom); me.from_pydata(V, [], F); me.materials.append(m); o = NT.lier(bpy.data.objects.new(nom, me)); o.location = c
    h = cylindre(nom + '_m', (0, -ep * .8, 0), r * .30, r * .30, ep * 1.6, uni('#fff4de', .4), 24, .01, (0, 1, 0)); h.parent = o
    if duree and tours:
        for f, a in ((1, 0), (duree * fps + 1, 2 * math.pi * tours * duree)): o.rotation_euler.y = a; o.keyframe_insert('rotation_euler', frame=f)
        for layer in o.animation_data.action.layers:
            for fc in layer.strips[0].channelbags[0].fcurves: [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
    return o


def _fenetre(x, z, y, bois, graine, l=.42, h=.62):
    cr = uni('#fff6e4', .5); g = np.random.default_rng(graine); vit = uni(('#8fd8f8', '#ffe08a', '#8fd8f8')[graine % 3], .15, 0, .28)
    boite('v_vitre', (x - l, y - .03, z - h), (x + l, y, z + h), vit, 0)
    for a, b in (((-l - .07, -h - .07), (-l, h + .07)), ((l, -h - .07), (l + .07, h + .07)), ((-l, h), (l, h + .07)), ((-l, -h - .07), (l, -h)), ((-.025, -h), (.025, h)), ((-l, .02), (l, .06))): boite('v_cadre', (x + a[0], y - .09, z + a[1]), (x + b[0], y + .01, z + b[1]), cr, .01)
    v = MP.matiere('planches', bois, .5)
    for s in (-1, 1): a = x + s * (l + .27); boite('v_volet', (a - .18, y - .07, z - h), (a + .18, y - .02, z + h), v, .012); [boule('v_rivet', (a + e * .13, y - .075, z + q * (h - .07)), .022, uni('#ffd23a', .3, .5), seg=8) for e in (-1, 1) for q in (-1, 1)]
    boite('v_bac', (x - l - .02, y - .27, z - h - .20), (x + l + .02, y - .03, z - h - .02), uni('#e8643a', .6), .02)
    for i in range(5): fleur_plastique((x - l + .1 + i * (2 * l - .2) / 4, y - .15, z - h - .04), .17 + .04 * g.random(), ('#ff5a8a', '#ffd23a', '#ffffff', '#ff7a4a', '#8a6af0')[(i + graine) % 5], petit=True)


def fleur_plastique(pos, h=.34, coul='#ff5a8a', petit=False):
    """Fleur en plastique : tige droite, pétales ronds brillants, tous pareils. Elle ne fanera jamais."""
    x, y, z = pos; ve = uni('#35b85a', .15); cylindre('fl_t', (x, y, z), .012 if not petit else .008, .012 if not petit else .008, h, ve, 8); m = uni(coul, .12, 0, .1); r = .032 if petit else .055
    [boule('fl_p', (x + r * 1.25 * math.cos(a), y - .01, z + h + r * 1.25 * math.sin(a)), r, m, (1, .5, 1), 10) for a in np.arange(0, 6.2, 2 * math.pi / 5)]; boule('fl_c', (x, y - .02, z + h), r * .8, uni('#ffd23a' if coul != '#ffd23a' else '#ff7a3a', .2), (1, .7, 1), 10)


EN_FACE = (   # l'autre côté de la place, vu quand la caméra se retourne
    (-13.2, 4.4, 5.8, '#7fd0c0', '#e8503a', 'RÉVEILS', '#ffc62e'), (-8.8, 4.2, 7.0, '#ffb0a0', '#4a6ad0', 'CINÉMA', '#c08af0'),
    (-4.6, 4.4, 5.8, '#ffe08a', '#3f8f86', 'FLEURS EN PLASTIQUE', '#ff7ab0'), (-.2, 4.6, 7.0, '#8ab4ff', '#fff4de', 'PILES FRAÎCHES', '#ff7a4a'),
    (4.4, 4.2, 5.6, '#ffa060', '#8a5ad0', 'LAVERIE', '#3fae9a'), (8.6, 4.8, 6.6, '#b8e08a', '#e8643a', 'GARAGE', '#5a8af0'))


def _maison(k, fps, duree, rue=None):
    x0, w, h, mur, bois, titre, store = (rue or MAISONS)[k]; x1 = x0 + w; m = (x0 + x1) / 2; y = YF; cr = uni('#fff4de', .5); mm = MP.matiere('crepi', mur, .8, varie=.06); laiton = uni('#ffd23a', .3, .5); encre = uni('#3a3478', .5)
    boite('m_mur', (x0, y, 0), (x1, y + 1.2, h), mm, 0); [boite('m_chaine', (x - .13, y - .05, 0), (x + .13, y + .02, h), cr, .012) for x in (x0 + .13, x1 - .13)]
    boite('m_corn', (x0 - .06, y - .22, h - .06), (x1 + .06, y + 1.2, h + .16), cr, .03); boite('m_band', (x0, y - .10, 2.92), (x1, y + .01, 3.10), cr, .02)
    [boule('m_boulon', (x, y - .06, z), .05, laiton, (1, .6, 1), 12) for x in (x0 + .13, x1 - .13) for z in np.arange(.5, h - .2, .85)]
    # rez-de-chaussée : vitrine, porte, store rayé, enseigne
    vx0, vx1, px0, px1 = (x0 + .42, x1 - 1.42, x1 - 1.24, x1 - .40) if k % 2 else (x0 + 1.42, x1 - .42, x0 + .40, x0 + 1.24); bo = MP.matiere('planches', bois, .5)
    boite('m_soub', (vx0 - .08, y - .08, 0), (vx1 + .08, y + .01, .55), bo, .015); boite('m_vit', (vx0, y - .035, .55), (vx1, y - .01, 2.25), uni('#ffe7a8', .15, 0, .55), 0); [boite('m_vm', (a, y - .10, .52), (b, y, 2.3), bo, .012) for a, b in ((vx0 - .08, vx0), (vx1, vx1 + .08), ((vx0 + vx1) / 2 - .03, (vx0 + vx1) / 2 + .03))]; boite('m_vh', (vx0 - .08, y - .10, 2.22), (vx1 + .08, y, 2.34), bo, .012)
    boite('m_porte', (px0, y - .05, 0), (px1, y, 2.25), bo, .012); boite('m_pv', (px0 + .14, y - .07, 1.05), (px1 - .14, y - .04, 2.05), uni('#ffe7a8', .15, 0, .5), .01); boule('m_pb', (px0 + .10, y - .10, 1.0), .04, laiton, seg=12)
    g = np.random.default_rng(k); etal = ('#ff5a6e', '#ffc62e', '#4fb4ff', '#7ed957', '#ffffff', '#c08af0')
    boite('m_fondv', (vx0 + .02, y - .040, .58), (vx1 - .02, y - .034, 2.2), uni(('#ffd0a0', '#ffe2a0', '#ffc8a0', '#ffd8e8', '#ffe0a8', '#e8dcff')[k], .6, 0, .35), 0); boite('m_etag', (vx0 + .03, y - .13, 1.38), (vx1 - .03, y - .03, 1.42), bo, .006)
    for i in range(6):
        x = vx0 + .20 + i * (vx1 - vx0 - .40) / 5; c = uni(etal[(i + k) % 6], .35)
        if titre == 'CHEZ BOULON': boule('m_brio', (x, y - .08, 1.50), .10, uni('#d8883a', .6), (1.1, .5, .75), 14); boule('m_brio2', (x, y - .08, 1.58), .05, uni('#e8a04a', .6), seg=10)
        else: cylindre('m_pot', (x, y - .08, 1.42), .065, .075, .20 + .07 * (i % 2), c, 16, .01); boule('m_potb', (x, y - .08, 1.66 + .07 * (i % 2)), .035, uni('#ffd23a', .3), seg=10)
    for i in range(7):   # marchandises dans la vitrine
        x = vx0 + .16 + i * (vx1 - vx0 - .32) / 6; z = .60 + (i % 2) * .02
        if titre == 'CHEZ BOULON': boule('m_pain', (x, y - .06, z + .12 + .30 * (i % 2)), .11, uni('#e8a04a', .6), (1.2, .4, .7), 14)
        elif titre == 'HUILE & CAFÉ': cylindre('m_bid', (x, y - .06, z), .07, .07, .30 + .1 * (i % 3), uni(etal[i % 6], .3), 16, .01)
        elif i % 2: _engrenage('m_eng', (x, y - .06, z + .5), .15, uni(etal[i % 6], .35, .2), 8, .05)
        else: cylindre('m_obj', (x, y - .06, z), .09, .05, .34, uni(etal[i % 6], .35), 16, .01)
    n = 9; L = (x1 - x0 - .3) / n
    for i in range(n):   # store : bandes qui penchent, bout arrondi
        c = uni(store if i % 2 == 0 else '#ffffff', .7); a = x0 + .15 + i * L; me = bpy.data.meshes.new('m_store'); me.from_pydata([(a, y - .02, 2.80), (a + L, y - .02, 2.80), (a + L, y - .85, 2.42), (a, y - .85, 2.42)], [], [(0, 1, 2, 3)]); me.materials.append(c); NT.lier(bpy.data.objects.new('m_store', me)); cylindre('m_fest', (a + L / 2, y - .86, 2.42), L / 2, L / 2, .015, c, 18, 0, (0, 1, 0))
    p = _affiche(f"ens{'f' if rue else ''}{k}", [(titre, 150, 118)], 1100, 230, '#2b2f6a' if k % 2 else '#fff4de', '#ffe27a' if k % 2 else ENCRE, '#ffc62e'); boite('m_ens_c', (m - 1.42, y - .16, 3.02), (m + 1.42, y - .06, 3.64), laiton, .02); image(f'm_ens{k}', p, 2.76, .57, (m, y - .17, 3.33), (R90, 0, 0), emit=.3)
    # étages
    for e in range(int((h - 3.7) / 1.75) + 1):
        for i, x in enumerate((m - w * .27, m + w * .27)): _fenetre(x, 4.62 + e * 1.75, y, bois, k * 5 + e * 2 + i) if 4.62 + e * 1.75 + .8 < h else None
    # toit : antennes, parabole, cheminée qui tourne, grande roue dentée
    fe = uni('#8a94b8', .3, .6)
    for i, x in enumerate((x0 + .7, x1 - .9)):
        H = 1.0 + .5 * g.random(); cylindre('t_ant', (x, y + .3, h + .1), .03, .02, H, fe, 10); [boite('t_br', (x - .28 + .05 * j, y + .28, h + .45 * H + j * .16), (x + .28 - .05 * j, y + .31, h + .45 * H + j * .16 + .025), fe, 0) for j in range(3)]; boule('t_b', (x, y + .3, h + .12 + H), .075, uni(('#ff4a5a', '#5ad0ff', '#ffd23a')[(i + k) % 3], .3, 0, 1.6), seg=12)
    if k % 2: _engrenage('t_roue', (m, y + .25, h + .42), .85, uni(store, .4, .1), 12, .16, fps, duree, .05 * (-1) ** (k // 2))
    elif k != 2: q = boule('t_par', (m, y + .2, h + .75), .42, uni('#f4f7ff', .3), (1, .35, 1), 24); q.rotation_euler = (-.5, 0, .4); cylindre('t_pp', (m, y + .3, h + .1), .05, .04, .5, fe, 12)


def _borne(x, y, i):
    """Borne de recharge : une prise, un voyant vert, un câble en tire-bouchon. Les robots dorment debout, branchés dessus."""
    c = uni(('#3fb8ae', '#ff7a5a', '#5a8af0', '#ffc62e', '#a07af0')[i % 5], .4); cr = uni('#fff6e4', .4); boite('b_c', (x - .20, y - .14, 0), (x + .20, y + .14, 1.35), c, .06, seg=4); boite('b_e', (x - .13, y - .16, .95), (x + .13, y - .13, 1.22), uni('#9ff5b8', .2, 0, 1.1), .02); boule('b_v', (x, y, 1.42), .07, uni('#5aff8a', .2, 0, 2.2), seg=12)
    p = [(x + .20, y - .05, .80)] + [(x + .27 + .035 * math.cos(a), y - .05 + .035 * math.sin(a), .80 - .028 * a / 1.2) for a in np.arange(0, 20, .5)]; tuyau('b_cab', p, .012, uni('#3a3478', .5), 6); boite('b_so', (x - .24, y - .18, 0), (x + .24, y + .18, .10), cr, .02)


def _lampadaire(x, y):
    fe = uni('#3a4a9a', .35, .3); cylindre('la_p', (x, y, 0), .075, .05, 3.5, fe, 16, .01); cylindre('la_b', (x, y, 0), .17, .09, .35, fe, 18, .02); cylindre('la_l', (x, y, 3.5), .13, .24, .36, uni('#fff0b0', .3, 0, .9), 8); cylindre('la_t', (x, y, 3.86), .29, .05, .20, fe, 8, .01); boule('la_a', (x, y, 4.12), .06, uni('#ff5a6e', .3, 0, 1.2), seg=10)


def _horloge(x, y, heure):
    """Tour de l'horloge : le cadran dit toujours l'heure de l'histoire. heure = '8:11' ou [(t, '8:11'), (t, '8:12')] (posée par ville())."""
    mu = MP.matiere('crepi', '#ffe2a8', .8, varie=.06); cr = uni('#fff6e4', .5); ro = uni('#e8503a', .45); boite('h_t', (x - 1.15, y, 0), (x + 1.15, y + 2.2, 10.6), mu, 0); boite('h_c', (x - 1.32, y - .14, 10.5), (x + 1.32, y + 2.3, 10.82), cr, .04); [boite('h_a', (x + s * 1.15 - .12, y - .05, 0), (x + s * 1.15 + .12, y + .02, 10.6), cr, .02) for s in (-1, 1)]
    cylindre('h_toit', (x, y + 1.05, 10.8), 1.75, .06, 2.2, ro, 4, 0).rotation_euler.z = 0; cylindre('h_cad_b', (x, y - .02, 9.25), 1.02, 1.02, .14, uni('#ffc62e', .3, .3), 48, .03, (0, -1, 0))
    os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (800, 800), '#fffdf2'); d = ImageDraw.Draw(im)
    for i in range(60): a = i * math.pi / 30; r = 330 if i % 5 else 306; d.line([400 + r * math.sin(a), 400 - r * math.cos(a), 400 + 352 * math.sin(a), 400 - 352 * math.cos(a)], fill=ENCRE, width=6 if i % 5 else 16)
    for i in range(1, 13): a = i * math.pi / 6; d.text((400 + 254 * math.sin(a), 400 - 254 * math.cos(a)), str(i), font=_font(88), fill=ENCRE, anchor='mm')
    im.save(f'{TMP}/cadran.png'); me = bpy.data.meshes.new('h_cad'); n = 48; me.from_pydata([(.90 * math.sin(2 * math.pi * i / n), 0, .90 * math.cos(2 * math.pi * i / n)) for i in range(n)], [], [tuple(reversed(range(n)))]); uv = me.uv_layers.new()
    for l in me.loops: v = me.vertices[l.vertex_index].co; uv.data[l.index].uv = (.5 + v.x / 1.86, .5 + v.z / 1.86)
    mt = bpy.data.materials.new('h_cad'); mt.use_nodes = True; t = mt.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TMP}/cadran.png'); b = mt.node_tree.nodes['Principled BSDF']; [mt.node_tree.links.new(t.outputs[0], b.inputs[e]) for e in ('Base Color', 'Emission Color')]; b.inputs['Emission Strength'].default_value = .4; me.materials.append(mt); NT.lier(bpy.data.objects.new('h_cad', me)).location = (x, y - .18, 9.25)
    res = []
    for nom, l, e, ec in (('h_ah', .46, .05, '#2b2470'), ('h_am', .70, .034, '#e8203a')): o = boite(nom, (-e, -.03, -.08), (e, 0, l), uni(ec, .4), .01); o.location = (x, y - .21 - (.03 if nom == 'h_am' else 0), 9.25); res.append(o)
    boule('h_ax', (x, y - .27, 9.25), .07, uni('#ffc62e', .3, .4), seg=14); return res


def regler(aiguilles, fps, heures):
    """heures = [(t, 'h:mm')] : la grande aiguille saute d'un cran à l'instant t."""
    for t, s in heures:
        h, m = map(int, s.split(':'))
        for o, a in zip(aiguilles, (2 * math.pi * ((h % 12) + m / 60) / 12, 2 * math.pi * m / 60)): o.rotation_euler.y = a; o.keyframe_insert('rotation_euler', frame=int(round(t * fps)) + 1)
    for o in aiguilles:
        for layer in o.animation_data.action.layers:
            for fc in layer.strips[0].channelbags[0].fcurves: [setattr(k, 'interpolation', 'CONSTANT') for k in fc.keyframe_points]


def _banderole():
    """« BON RETOUR LES HUMAINS » : accrochée depuis cent ans, un coin décroché, les robots la repeignent tous les ans."""
    p = _affiche('banderole', [('BON RETOUR LES HUMAINS !', 190, 150)], 2600, 300, '#ffffff', '#e83a5a', '#ffc62e'); n = 40; V, F = [], []; X0, X1, y, z = -5.4, 5.4, 9.2, 5.35
    for i in range(n + 1): u = i / n; x = X0 + (X1 - X0) * u; d = -.55 * 4 * u * (1 - u); V += [(x, y + .10 * math.sin(u * 19), z + d - .62), (x, y + .10 * math.sin(u * 19 + .3), z + d + .62)]
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]; me = bpy.data.meshes.new('banderole'); me.from_pydata(V, [], F); uv = me.uv_layers.new()
    for l in me.loops: uv.data[l.index].uv = ((l.vertex_index // 2) / n, l.vertex_index % 2)
    m = bpy.data.materials.new('banderole'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); b = m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.new(t.outputs[0], b.inputs[e]) for e in ('Base Color', 'Emission Color')]; b.inputs['Emission Strength'].default_value = .25; b.inputs['Roughness'].default_value = .9; me.materials.append(m); NT.lier(bpy.data.objects.new('banderole', me))
    for s, x in ((-1, X0), (1, X1)): tuyau('ban_f', [(x, y, z + .6), (x + s * 1.6, YF, z + 1.5)], .015, uni('#3a3478', .5), 6)


def _fond():
    """Tours lointaines, cuves et cheminées : la ville continue derrière les façades."""
    g = np.random.default_rng(8); C = ('#a8d8f0', '#ffc8a8', '#c8b8f0', '#b8e8c8', '#ffe0a0')
    for i, x in enumerate(np.arange(-19, 20, 2.7)):
        h = g.uniform(7.5, 12.5); l = g.uniform(.9, 1.4); y = 17 + 3 * (i % 2); m = uni(C[i % 5], .8)
        if i % 3 == 1: cylindre('fo_cuve', (x, y, 0), l, l, h * .85, m, 28, .05); boule('fo_dome', (x, y, h * .85), l, m, (1, 1, .6), 24); cylindre('fo_an', (x, y, h * .6), l + .03, l + .03, .25, uni('#ffffff', .7), 28)
        else: boite('fo_t', (x - l, y, 0), (x + l, y + 2, h), m, .04); [boite('fo_f', (x + a - .16, y - .03, z), (x + a + .16, y, z + .42), uni('#fff2b8', .3, 0, .5), 0) for a in (-.5, 0, .5) for z in np.arange(5.4, h - .5, .9)]; cylindre('fo_a', (x, y + .5, h), .05, .02, 1.3, uni('#8a94b8', .4), 8); boule('fo_l', (x, y + .5, h + 1.35), .12, uni('#ff5a6e', .3, 0, 1.5), seg=10)


def _retourner(avant, y):
    """Tout ce qui a été construit depuis « avant » fait face à la caméra qui regarde vers -Y : demi-tour, façade posée en y."""
    r = NT.lier(bpy.data.objects.new('en_face', None)); r.location = (0, y + YF, 0); r.rotation_euler.z = math.pi
    for o in list(bpy.data.objects):
        if o.name not in avant and o is not r and o.parent is None: o.parent = r


def _fanions():
    """Guirlandes de fanions au-dessus de la place : de la couleur en haut du cadre et de petites ombres pointues au sol."""
    fil = uni('#3a3478', .5); C = ('#ff5a6e', '#ffc62e', '#4fb4ff', '#7ed957', '#ffffff', '#c08af0')
    for k, (a, b) in enumerate((((-11.5, YF, 5.2), (3.0, -9.9, 5.2)), ((11.5, YF, 5.4), (-1.5, -9.9, 5.0)), ((-9, 1.5, 4.9), (10, 4.2, 5.0)))):
        n = 34; P = [tuple(a[i] + (b[i] - a[i]) * u - (1.0 * 4 * u * (1 - u) if i == 2 else 0) for i in range(3)) for u in np.linspace(0, 1, n + 1)]; tuyau('fan_f', P, .012, fil, 6)
        for i in range(1, n):
            p, q = P[i], P[i + 1]; e = [(q[j] - p[j]) for j in range(3)]; l = math.hypot(*e); e = [v / l * .17 for v in e]; me = bpy.data.meshes.new('fanion'); me.from_pydata([tuple(p[j] - e[j] for j in range(3)), tuple(p[j] + e[j] for j in range(3)), (p[0], p[1], p[2] - .44)], [], [(0, 1, 2)]); me.materials.append(uni(C[(i + k) % 6], .7)); NT.lier(bpy.data.objects.new('fanion', me))


def ville(sc, fps=24, duree=10, heures=((0, '8:11'),), en_face=True):
    """en_face=True : la place a ses deux côtés (façades aussi en y = -10), la caméra peut donc se retourner ; arbres et fanions font de vraies ombres."""
    if en_face:
        av = {o.name for o in bpy.data.objects}; boite('trottoir_f', (-17, 8.3, -.02), (17, YF + .1, .13), MP.matiere('dalles', '#ffe2ba', .8), .02); [_maison(k, fps, duree, EN_FACE) for k in range(len(EN_FACE))]
        for i, x in enumerate((-5.6, 5.0)): boite('j_b', (x - .75, 8.95, .12), (x + .75, 9.45, .60), uni(('#ff7a5a', '#5a8af0')[i], .5), .04); [fleur_plastique((x - .6 + .2 * j, 9.12 + .16 * (j % 2), .60), .34, ('#ff5a8a', '#ffd23a', '#ffffff', '#8a6af0')[(j + i) % 4]) for j in range(7)]
        [_lampadaire(x, 8.0) for x in (-7.2, 1.9, 7.8)]; _retourner(av, -10.0); _fanions()
        for i, (x, y, h) in enumerate(((-7.4, -1.6, 4.6), (7.6, .8, 4.8), (-9.6, 4.6, 4.2))): NT.arbre(f'arb{i}', (x, y, 0), h, 'ete', i + 1); cylindre('arb_b', (x, y, 0), .75, .70, .30, uni('#fff6e4', .6), 28, .03)
        boite('sol2', (-60, -60, -.14), (60, 60, -.04), uni('#e8c79a', .9), 0); g = np.random.default_rng(4); C = ('#a8d8f0', '#ffc8a8', '#c8b8f0', '#b8e8c8', '#ffe0a0')
        for i, (x, y) in enumerate([(s * (18.5 + 2 * (j % 2)), -15 + 3.1 * j) for s in (-1, 1) for j in range(10)] + [(-17 + 3.2 * j, -15.5 - 2 * (j % 2)) for j in range(11)]):   # la ville continue aussi sur les côtés et derrière
            h = g.uniform(6.5, 10.5); boite('fo_c', (x - 1.45, y - 1.45, 0), (x + 1.45, y + 1.45, h), uni(C[i % 5], .8), .05); [boite('fo_cf', (x + a - .2 if abs(x) < 17.5 else x - 1.48 * np.sign(x) - .02, y + 1.46 if abs(x) < 17.5 else y + a - .2, z), (x + a + .2 if abs(x) < 17.5 else x - 1.48 * np.sign(x) + .02, y + 1.49 if abs(x) < 17.5 else y + a + .2, z + .6), uni('#fff2b8', .3, 0, .4), 0) for a in (-.7, .1, .9) for z in np.arange(1.2, h - .8, 1.35)]
    da = MP.matiere('dalles', '#f0c896', 1.1); boite('sol', (-17, -9, -.1), (17, YF + .1, 0), da, 0); boite('trottoir', (-17, 8.3, -.02), (17, YF + .1, .13), MP.matiere('dalles', '#ffe2ba', .8), .02); boite('trot_b', (-17, 8.18, -.02), (17, 8.32, .15), uni('#fff6e4', .7), .02)
    [_maison(k, fps, duree) for k in range(len(MAISONS))]; _fond(); regler(_horloge(-2.9, 13.4, None), fps, heures); _banderole()
    B = [(-9.6 + 1.25 * i, 9.75) for i in range(5)]; [_borne(x, y, i) for i, (x, y) in enumerate(B)]; [_lampadaire(x, 8.0) for x in (-10.8, -3.2, 3.4, 10.4)]
    for i, x in enumerate((-1.7, 1.5, 6.3)):   # jardinières de fleurs en plastique, l'étiquette du prix encore dessus
        boite('j_b', (x - .75, 8.95, .12), (x + .75, 9.45, .60), uni(('#5a8af0', '#ff7a5a', '#3fb8ae')[i], .5), .04); boite('j_t', (x - .70, 9.0, .56), (x + .70, 9.4, .62), uni('#8a5a3a', .9), .01); [fleur_plastique((x - .6 + .2 * j, 9.12 + .16 * (j % 2), .60), .34, ('#ff5a8a', '#ffd23a', '#ffffff', '#ff7a4a', '#8a6af0', '#5ad0ff', '#ff5a8a')[(j + i) % 7]) for j in range(7)]
        image(f'j_p{i}', _affiche('prix', [('PLASTIQUE', 74, 70), ('3,99 €', 110, 170)], 440, 250, '#fff36a', '#e8203a'), .34, .19, (x + .46, 8.93, .36), (R90, .10, 0), emit=.3)
    bo = MP.matiere('planches', '#e0853a', .4, (0, 90, 0)); fe = uni('#3a4a9a', .35, .3); X = 9.3   # banc
    [boite('bc', (X - .9, 7.2 + .15 * i, .46), (X + .9, 7.32 + .15 * i, .50), bo, .012) for i in range(3)]; [boite('bcd', (X - .9, 7.66 + .03 * i, .66 + .17 * i), (X + .9, 7.69 + .03 * i, .79 + .17 * i), bo, .012) for i in range(2)]; [boite('bcp', (X + s * .72 - .04, 7.2, 0), (X + s * .72 + .04, 7.66, .46), fe, .01) for s in (-1, 1)]
    cylindre('poub', (3.9, 8.9, .12), .20, .26, .72, uni('#3fae5a', .5), 20, .02); cylindre('poub_c', (3.9, 8.9, .84), .30, .22, .10, uni('#2b7a44', .5), 20, .02)
    for x, y, r, c in ((-11.6, 7.4, .9, 3), (11.9, 7.7, 1.0, 5), (-10.6, 9.4, .34, 7), (12.6, 9.6, .8, 9)): NT.buisson(f'bu{c}', (x, y, .1), r, 'ete', c)
    return {'rue_g': (-.55, 6.4, 0), 'rue_d': (.55, 6.4, 0), 'bornes': [(x + .55, y - .35, .13) for x, y in B], 'banc': (X, 7.1, -.02), 'porte_boulon': (-5.4, 9.6, .13), 'jardiniere': (1.5, 8.55, 0)}


ETATS = {'attente': ('SUIVANT', '#3f7af0', '#ffffff'), 'vert': ('ROBOT', '#1fae54', '#ffffff'), 'rouge': ('HUMAIN !', '#e8162e', '#ffffff')}


def _voir(o, fps, plages, fin=10 ** 5):
    """Visible seulement pendant ces plages [(t0, t1)]."""
    F = lambda t: int(round(t * fps)) + 1; cles = {1: True}; cles.update({F(b): True for a, b in plages}); cles.update({F(a): False for a, b in plages})
    for f, v in sorted(cles.items()): o.hide_render = v; o.keyframe_insert('hide_render', frame=f)


def portique(sc, fps, etats, pos=(0, PY, 0)):
    """Grand portique : écran, bandes lumineuses et gyrophares qui changent de couleur. etats = [(t, 'attente' | 'vert' | 'rouge'), …]."""
    x, y, _ = pos; ja, enc, bl = uni('#ffc62e', .4), uni('#3a3478', .5), uni('#eef2ff', .35); PL = {e: [] for e in ETATS}
    for (t, e), (t1, _e) in zip(etats, list(etats[1:]) + [(9999, '')]): PL[e].append((t, t1))
    for s in (-1, 1):
        a = x + s * 1.18; boite('po_pil', (a - .24, y - .30, 0), (a + .24, y + .30, 2.75), bl, .06, seg=4); boite('po_base', (a - .34, y - .42, 0), (a + .34, y + .42, .26), enc, .04)
        for i in range(5): boite('po_raye', (a - .245, y - .306, .34 + i * .13), (a + .245, y - .296, .40 + i * .13), ja if i % 2 == 0 else enc, .002)
        [boite('po_raye', (a - .245, y + .296, .34 + i * .13), (a + .245, y + .306, .40 + i * .13), ja if i % 2 == 0 else enc, .002) for i in range(5)]; cylindre('po_oeil', (a, y + .30, 1.30), .13, .13, .05, enc, 24, .01, (0, 1, 0)); boule('po_len', (a, y + .34, 1.30), .085, uni('#5ad0ff', .1, 0, .8), (1, .5, 1), 18)   # le dos aussi est habillé (on le voit de la file)
        [boule('po_vis', (a + e * .17, y - .305, z), .025, uni('#8a94b8', .3, .6), (1, .6, 1), 8) for e in (-1, 1) for z in (1.15, 2.6)]; cylindre('po_oeil', (a, y - .30, 1.30), .13, .13, .05, enc, 24, .01, (0, -1, 0)); boule('po_len', (a, y - .34, 1.30), .085, uni('#5ad0ff', .1, 0, .8), (1, .5, 1), 18)
    boite('po_haut', (x - 1.52, y - .36, 2.70), (x + 1.52, y + .36, 3.52), bl, .08, seg=4); boite('po_cad', (x - 1.28, y - .40, 2.80), (x + 1.28, y - .34, 3.42), enc, .03); [_engrenage('po_eng', (x + s * 1.52, y - .10, 3.42), .30, ja, 9, .14, fps, 200, .12 * s) for s in (-1, 1)]
    boite('po_sol', (x - .95, y - .95, 0), (x + .95, y + .95, .035), enc, .01); boite('po_sol2', (x - .86, y - .86, .02), (x + .86, y + .86, .045), uni('#c8d0ea', .5), .01)
    for e, (txt, fond, encre) in ETATS.items():
        def picto(d, w, h, e=e):
            if e == 'vert': d.line([70, 150, 125, 205, 225, 85], fill='#ffffff', width=34, joint='curve')
            if e == 'rouge': d.polygon([(135, 40), (240, 220), (30, 220)], fill='#ffffff'); d.rectangle([124, 95, 146, 165], fill=fond); d.ellipse([122, 178, 148, 204], fill=fond)
        os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (1060, 250), fond); d = ImageDraw.Draw(im); picto(d, 1060, 250); sz = 176; larg = 1060 - (270 if e != 'attente' else 40) - 30
        while d.textlength(txt, font=_font(sz)) > larg: sz -= 4
        _texte(d, ((1060 + (250 if e != 'attente' else 0)) / 2, 122), txt, sz, encre); [d.line([0, k, 1060, k], fill=tuple(max(0, int(int(fond[i:i + 2], 16) * .9)) for i in (1, 3, 5)), width=1) for k in range(0, 250, 8)]; p = f'{TMP}/ecran_{e}.png'; im.save(p)
        obs = [image(f'po_ecr_{e}', p, 2.46, .58, (x, y - .405, 3.11), (R90, 0, 0), emit=1.0), image(f'po_ecd_{e}', p, 2.46, .58, (x, y + .375, 3.11), (R90, 0, math.pi), emit=1.0)]; lu = uni(fond, .3, 0, 2.6)
        for s in (-1, 1): obs += [boite('po_led', (x + s * .925 - .022, y - .24, .30), (x + s * .925 + .022, y + .24, 2.66), lu, .015), boite('po_led2', (x + s * 1.18 - .03, y - .325, 1.55), (x + s * 1.18 + .03, y - .30, 2.55), lu, .01), boule('po_gyro', (x + s * 1.05, y, 3.62), .15, lu, (1, 1, 1.1), 18)]
        cr = {'attente': (.35, .55, 1), 'vert': (.3, 1, .5), 'rouge': (1, .12, .12)}[e]; n = {'attente': 4, 'vert': 9, 'rouge': 34}[e]; obs += [FAC._lampe(f'po_l_{e}', n, .5, cr, (x, y - .1, 2.55), genre='AREA')]
        if e == 'rouge': obs += [FAC._lampe('po_l_r2', 130, 1.6, cr, (x - 1.2, y - 3.2, 3.6), (52, 0, -18))]
        for o in obs: _voir(o, fps, PL[e])
        if e == 'rouge' and PL[e]:   # l'alerte clignote
            for o in obs[-2:]:
                for a, b in PL[e]:
                    for k in range(int(min(b - a, 6) * 6)): o.data.energy = (n if o is obs[-2] else 130) * (1 if k % 2 == 0 else .35); o.data.keyframe_insert('energy', frame=int((a + k / 6) * fps) + 1)
    for s in (-1, 1):   # file : poteaux et cordes rouges derrière le portique
        q = [(x + s * 1.05, y + 1.2 + 1.5 * i, 0) for i in range(5)]
        for c in q: cylindre('co_p', c, .035, .035, .95, uni('#ffc62e', .25, .5), 14); cylindre('co_b', c, .17, .15, .05, enc, 20, .01); boule('co_h', (c[0], c[1], .98), .06, uni('#ffc62e', .25, .5), seg=12)
        for a, b in zip(q, q[1:]): tuyau('co_c', [(a[0], a[1] + (b[1] - a[1]) * u, .86 - .22 * 4 * u * (1 - u)) for u in np.linspace(0, 1, 13)], .028, uni('#e8203a', .6), 8)
    return {'devant': (x, y + 1.1, 0), 'dans': (x, y - .05, .045), 'inspecteur': (x + 1.95, y - .55, 0), 'bulle': (x - 3.0, y + .35, 0)}


def bulle(pos, r=1.12):
    """Bulle de verre pour humain : fauteuil, plante, gamelle à son nom, roue de hamster. Le danger se comprend sans le son."""
    x, y, _ = pos; ja, enc, bl = uni('#ffc62e', .4), uni('#3a3478', .5), uni('#eef2ff', .35); cylindre('bu_s', (x, y, 0), r * .98, r * .90, .34, enc, 48, .03); cylindre('bu_a', (x, y, .30), r * .93, r * .93, .10, ja, 48, .02); z = .40
    m = bpy.data.materials.new('verre_bulle'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); fr = N.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value = .32; t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.90, .97, 1, 1); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (.72, .93, 1, 1); e.inputs[1].default_value = .95; mx = N.new('ShaderNodeMixShader'); o = N.new('ShaderNodeOutputMaterial')
    ra = N.new('ShaderNodeMapRange'); ra.inputs['To Min'].default_value = .06; ra.inputs['To Max'].default_value = .80; L.new(fr.outputs['Facing'], ra.inputs[0]); L.new(ra.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    s = boule('bu_v', (x, y, z + r * .86), r, m, seg=48); s.visible_shadow = False
    for a, b in ((-.52, .62), (-.66, .30)): q = boule('bu_ref', (x + a * r, y - r * .72, z + r * (.86 + b)), .09 if b > .5 else .055, uni('#ffffff', .2, 0, 1.2), (1.5, .3, .8), 14); q.rotation_euler.y = .7; q.visible_shadow = False
    ro = uni('#e8503a', .7); boite('bu_f1', (x - .32, y - .12, z), (x + .26, y + .40, z + .30), ro, .07, seg=4); boite('bu_f2', (x - .32, y + .26, z + .1), (x + .26, y + .48, z + .82), ro, .08, seg=4); [boite('bu_f3', (x - .03 + k * .31 - .07, y - .14, z), (x - .03 + k * .31 + .07, y + .40, z + .46), ro, .06, seg=4) for k in (-1, 1)]
    cylindre('bu_g', (x + .52, y - .42, z), .19, .15, .10, uni('#5a8af0', .4), 28, .01); [boule('bu_c', (x + .52 + .08 * math.cos(a), y - .42 + .08 * math.sin(a), z + .11), .05, uni('#c8783a', .7), seg=10) for a in np.arange(0, 6, 1.1)]; image('bu_gn', _affiche('gamelle', [('HUMAIN', 90, 55)], 420, 110, '#ffffff', '#e8203a'), .25, .065, (x + .52, y - .612, z + .05), (R90, 0, 0), emit=.4)
    cylindre('bu_pt', (x - .60, y + .02, z), .08, .10, .15, uni('#ffc62e', .5), 18, .01); [fleur_plastique((x - .60 + .05 * k, y + .02, z + .12), .30 + .06 * abs(k), c) for k, c in ((-1, '#ff5a8a'), (0, '#ffffff'), (1, '#8a6af0'))]
    p = _affiche('humain', [('HUMAIN', 150, 98), ('NE PAS NOURRIR', 62, 200)], 760, 260, '#e8203a', '#ffffff', '#ffffff'); boite('bu_pc', (x - .74, y - r - .20, .02), (x + .74, y - r - .13, .56), bl, .02); image('bu_p', p, 1.40, .48, (x, y - r - .205, .29), (R90, 0, 0), emit=.4)
    return {'dedans': (x, y - .2, z)}


def file_attente(rangs=9, larg=9, graine=4):
    """Places des robots qui attendent derrière le portique : une foule serrée, l'allée centrale au bout de la corde."""
    g = np.random.default_rng(graine); R = []
    for j in range(rangs):
        y = PY + 2.5 + .72 * j; n = larg + j // 2
        for i in range(-n // 2, n // 2 + 1):
            x = (i + .5 * (j % 2)) * .86 + g.uniform(-.09, .09)
            if abs(x) < 5.6 and not (j < 2 and abs(x) < 1.5) and y < 8.2: R.append((x, y + g.uniform(-.10, .10), 0))
    return R


def foule(C, dossier, places, fps=24, duree=10, graine=2, plage=None):
    """Pose un dessin fixe par place (un seul PNG par robot figurant) ; chacun se dandine à son rythme."""
    pngs = sorted(glob.glob(dossier + '/*/0001.png')) or sorted(glob.glob(dossier + '/*.png')); assert pngs, dossier; g = np.random.default_rng(graine); av = None; res = []
    for i, p in enumerate(places):
        k = int(g.integers(0, len(pngs))); k = (k + 1) % len(pngs) if k == av else k; av = k; o = C.carte(f'foule{i}', pngs[k], p, ombre=.5); o.pop('perso', None); T = g.uniform(.7, 1.3); ph = g.uniform(0, T); f = 1 - int(ph * fps); j = 0
        while f < duree * fps + T * fps: o.location = (p[0] + .02 * (-1) ** j, p[1], p[2] + (.028 if j % 2 else 0)); o.keyframe_insert('location', frame=f); f += int(T * fps / 2); j += 1
        if plage: _voir(o, fps, [plage]); [_voir(c, fps, [plage]) for c in o.children]
        res.append(o)
    return res


def frigo_mot(pos):
    """Le frigo des humains, cent ans après : toile d'araignée, aimant fusée, le mot jauni. Posé loin du reste, avec son bout de mur."""
    x, y, _ = pos; boite('fm_m', (x - 3, y + .75, 0), (x + 3, y + .9, 3.2), MP.matiere('crepi', '#8fd0c4', .8), 0); boite('fm_s', (x - 3, y - 3, -.1), (x + 3, y + .9, 0), MP.matiere('damier', None, .7), 0); boite('fm_l', (x - 3, y + .70, 0), (x + 3, y + .76, .95), MP.matiere('planches', '#ff9a5a', .5), .01)
    boite('fm_f', (x - .62, y, .06), (x + .62, y + .72, 2.05), uni('#fff6e4', .3), .10, seg=5); boite('fm_j', (x - .61, y - .008, 1.42), (x + .61, y + .01, 1.45), uni('#b8a888', .5), .002); [tuyau('fm_p', [(x + .48, y - .01, a), (x + .48, y - .08, a + .04), (x + .48, y - .08, b - .04), (x + .48, y - .01, b)], .018, uni('#c8d0dc', .2, .8)) for a, b in ((.80, 1.30), (1.55, 1.85))]
    os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (760, 620), '#fff2a8'); d = ImageDraw.Draw(im); d.rectangle([0, 0, 760, 70], fill='#f4dc80')
    for t, s, yy in (('On revient vite !', 88, 200), ('Gardez la maison.', 70, 335)): d.text((380, yy), t, font=_font(s), fill='#3a4ab8', anchor='mm')
    d.text((380, 470), 'Les humains', font=_font(72), fill='#3a4ab8', anchor='mm'); d.line([180, 530, 580, 522], fill='#3a4ab8', width=7); d.polygon([(690, 620), (760, 540), (760, 620)], fill='#c8a850'); im.save(f'{TMP}/mot.png'); image('fm_mot', f'{TMP}/mot.png', .74, .60, (x - .12, y - .016, 1.02), (R90, .04, 0), emit=.35)
    z = 1.33; cylindre('fm_a1', (x - .12, y - .04, z - .05), .035, .035, .10, uni('#ff5a5a', .3), 14, .004); cylindre('fm_a2', (x - .12, y - .04, z + .05), .035, .004, .06, uni('#ffffff', .3), 14); [boite('fm_a3', (x - .12 + s * .045 - .012, y - .05, z - .07), (x - .12 + s * .045 + .012, y - .03, z - .01), uni('#5a8af0', .4), .004) for s in (-1, 1)]
    [tuyau('fm_t', [(x + .62, y - .01, 2.04), (x + .62 - r * math.cos(a), y - .012, 2.04 - r * math.sin(a))], .0025, uni('#ffffff', .8), 4) for a, r in ((.1, .36), (.5, .40), (.9, .42), (1.3, .36))]; [tuyau('fm_t2', [(x + .62 - r * math.cos(a), y - .012, 2.04 - r * math.sin(a) * (1 - .04 * math.sin(a * 6))) for a in np.linspace(.1, 1.3, 9)], .0022, uni('#ffffff', .8), 4) for r in (.12, .21, .30)]
    boule('fm_ar', (x + .40, y - .03, 1.86), .022, uni('#3a3478', .5), seg=10); FAC._lampe('fm_la', 34, 1.6, (1, .93, .8), (x - .8, y - 2.0, 2.6), (45, 0, -20)); return {'devant': (x - .95, y - .45, 0), 'devant_d': (x + 1.0, y - .40, 0)}


def fusee(sc, fps, t0, t1, p0=(2.0, 26, 9), p1=(5.5, 34, 30)):
    """La fusée des humains : elle monte, laisse une traînée ronde de nuages."""
    ro, bl = uni('#ff4a5a', .3), uni('#ffffff', .3); e = NT.lier(bpy.data.objects.new('fusee', None)); K = 2.1
    P = [cylindre('fu_c', (0, 0, 0), .5, .5, 1.9, bl, 28, .05), cylindre('fu_n', (0, 0, 1.9), .5, .05, .95, ro, 28), boule('fu_h', (0, -.46, 1.35), .20, uni('#5ad0ff', .1, 0, .5), (1, .4, 1), 18)] + [boite('fu_a', (s * .62 - .18, -.05, -.25), (s * .62 + .18, .05, .55), ro, .04) for s in (-1, 1)] + [cylindre('fu_f', (0, 0, -1.3), .02, .34, 1.3, uni('#ffb21e', .4, 0, 3.5), 18), cylindre('fu_f2', (0, 0, -.8), .02, .20, .8, uni('#fff6c8', .4, 0, 4), 18)]
    for o in P: o.parent = e; o.scale = (K,) * 3; _voir(o, fps, [(t0, t1)])
    for o in P: o.location = tuple(v * 1 for v in o.location)
    a, b = np.array(p0, float), np.array(p1, float); d = b - a; f0, f1 = t0 * fps + 1, t1 * fps + 1
    for f, p in ((f0, a), (f1, b)): e.location = tuple(p); e.keyframe_insert('location', frame=f)
    e.rotation_euler = (0, math.atan2(d[0], d[2]), 0); n = 26; g = np.random.default_rng(3); m = uni('#ffffff', .9, 0, .55)
    for i in range(n):
        u = -.9 + 1.75 * i / n; q = a + d * u - d / np.linalg.norm(d) * 3.2; f = max(1, f0 + max(0, u) * (f1 - f0)); r = g.uniform(.7, 1.15); o = boule('fu_n', tuple(q + g.normal(0, .22, 3)), r, m, seg=16); o.visible_shadow = False; _voir(o, fps, [((f - 1) / fps, t1)])
        for ff, s in ((f, .35), (f + 10, 1), (f1 + 1, 1.25)): o.scale = (s,) * 3; o.keyframe_insert('scale', frame=ff)
    return e


def lumiere(sc, matin=False):
    """24/12, comparé à TOI (plus de contraste, ombres franches) : moins de ciel, plus de soleil. La lampe douce ne fait que déboucher."""
    NT.ciel(sc, 'jour', force=.78); NT.soleil(sc, -38, 40, 4.6, '#ffe0a8', .8); FAC._lampe('vi_dev', 110, 6, (1, .95, .88), (0, -5.5, 5.5), (52, 0, 0))


def tache_soleil(pos, vise, energie=900, larg=.9, haut=1.1, recul=1.4, coul=(1, .80, .48)):
    """Soleil qui entre par une fenêtre hors champ : tache de lumière à quatre carreaux sur le mur et les meubles. La plaque découpée est invisible à la caméra."""
    from mathutils import Vector
    p, v = Vector(pos), Vector(vise); d = (v - p).normalized(); L = bpy.data.lights.new('tache', 'SPOT'); L.energy = energie; L.color = coul; L.shadow_soft_size = .012; L.spot_size = math.radians(75); L.spot_blend = 0
    q = d.to_track_quat('-Z', 'Y'); o = NT.lier(bpy.data.objects.new('tache', L)); o.location = p; o.rotation_quaternion = q; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
    g = NT.lier(bpy.data.objects.new('tache_plaque', None)); g.location = p + d * recul; g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = q; a, b, B, n = larg / 2, haut / 2, 3.2, uni('#222222', 1)
    for u, w in (((-B, -B), (-a, B)), ((a, -B), (B, B)), ((-a, b), (a, B)), ((-a, -B), (a, -b)), ((-.035, -b), (.035, b)), ((-a, -.03), (a, .03))):
        k = boite('tache_b', (u[0], u[1], -.01), (w[0], w[1], .01), n, 0); k.parent = g; k.visible_camera = k.visible_diffuse = k.visible_glossy = k.visible_transmission = False


def appart_robots(sc, vue=None, heure='7:00'):
    """L'appartement de Maman : celui de decor_appart, avec la ville par la fenêtre, la liste « avant de sortir » au mur et l'atelier de déguisement sur la table."""
    import decor_appart as AP
    P = AP.appart(sc, vue=vue, photos=False); AP.lumiere(sc)
    for n, e in (('ap_haut', 44), ('ap_devant', 40), ('ap_cuisine', 20), ('ap_porte', 16)): bpy.data.objects[n].data.energy = e   # 24/12 : pénombre chaude + taches de soleil (TOI), au lieu d'une lumière égale partout
    d = bpy.data.objects['dehors']
    for k in (-1, 1): c = d.copy(); c.location.x += k * 3.79; NT.lier(c)   # vue de biais : la ville continue de chaque côté de la fenêtre
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = .27; tache_soleil((-2.6, -4.4, 2.3), (1.55, 3.4, 1.15), 1700); tache_soleil((2.4, -4.6, 2.35), (-3.0, 3.4, .55), 900, 1.1, .8); z, yb, enc = .76, AP.Y, uni('#3a3478', .5)
    os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (900, 760), '#fff6dc'); d = ImageDraw.Draw(im); d.rounded_rectangle([12, 12, 888, 748], 30, outline='#e8503a', width=16); d.rectangle([12, 40, 888, 170], fill='#e8503a'); d.text((450, 104), 'AVANT DE SORTIR', font=_font(86), fill='#ffffff', anchor='mm')
    for i, t in enumerate(('PASSOIRE', 'PEINTURE', 'BIP')): y = 270 + 165 * i; d.rounded_rectangle([90, y - 50, 190, y + 50], 18, outline=ENCRE, width=12, fill='#ffffff'); d.line([110, y, 138, y + 28, 186, y - 44], fill='#1fae54', width=20, joint='curve'); d.text((240, y), t, font=_font(108), fill=ENCRE, anchor='lm')
    im.save(f'{TMP}/liste.png'); boite('ar_lc', (1.42, yb - .05, 1.36), (2.40, yb - .005, 2.19), uni('#8a4e28', .5), .015); image('ar_l', f'{TMP}/liste.png', .92, .777, (1.91, yb - .056, 1.775), (R90, 0, 0), emit=.35)
    c = (-1.30, yb - .03, 2.36); cylindre('ar_h', c, .19, .19, .05, uni('#e8503a', .4), 36, .012, (0, -1, 0)); cylindre('ar_hb', (c[0], c[1] - .045, c[2]), .16, .16, .012, uni('#fffdf2', .5, 0, .2), 36, .002, (0, -1, 0)); h, mi = map(int, heure.split(':'))
    for a, l, e in ((2 * math.pi * (h + mi / 60) / 12, .085, .012), (2 * math.pi * mi / 60, .13, .008)): boite('ar_a', (-e, -.004, -.01), (e, .004, l), enc, .002).__setattr__('rotation_euler', (0, a, 0)); o = bpy.context.scene.collection.objects[-1]; o.location = (c[0], c[1] - .068, c[2])
    # table : pot de peinture grise, taches, rouleau de scotch, chutes de carton, miroir ; marmite de soupe
    bpy.data.objects.remove(bpy.data.objects['fruits']); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('fruit')]
    cylindre('ar_pp', (.12, 1.18, z), .095, .095, .19, uni('#eef2ff', .3), 32, .008); cylindre('ar_pi', (.12, 1.18, z + .19), .083, .083, .004, uni('#aeb8cc', .25), 32, 0); [cylindre('ar_ta', (x, y, z), r, r, .004, uni('#aeb8cc', .3), 24, 0) for x, y, r in ((.29, 1.10, .055), (.36, 1.17, .025), (-.05, 1.07, .035))]; image('ar_pe', _affiche('peint', [('GRIS', 120, 70), ('ROBOT', 90, 165)], 400, 230, '#5a8af0'), .125, .072, (.12, 1.083, z + .10), (R90, 0, 0), emit=.3)
    ca = uni('#d8a05e', .85); [boite('ar_c', (-.20, -.13, 0), (.20, .13, .012), ca, .002).__setattr__('location', (x, y, z + dz)) for x, y, dz in ((-.62, 1.25, 0), (-.50, 1.16, .013))]; cylindre('ar_sc', (-.30, 1.12, z), .055, .055, .045, uni('#ffd23a', .4), 28, .004); cylindre('ar_sc2', (-.30, 1.12, z + .044), .032, .032, .004, enc, 24, 0)
    cylindre('ar_ma', (.82, 1.36, z), .17, .18, .20, uni('#e8503a', .3), 36, .02); cylindre('ar_so', (.82, 1.36, z + .19), .165, .165, .006, uni('#ff9a2e', .3, 0, .15), 36, 0); [boite('ar_man', (.82 + s * .18 - .03, 1.33, z + .13), (.82 + s * .18 + .03, 1.39, z + .16), enc, .01) for s in (-1, 1)]; [boule('ar_leg', (.82 + .08 * math.cos(a), 1.36 + .08 * math.sin(a), z + .195), .024, uni(q, .5), seg=10) for a, q in ((0, '#ff6a2e'), (2.1, '#7ed957'), (4.2, '#ff6a2e'))]
    # deux prises de recharge pour Maman et Puce, à côté du frigo
    for i, (y, co) in enumerate(((.9, '#ff8a7a'), (.3, '#ffd23a'))): boite('ar_b', (-3.88, y - .18, 0), (-3.62, y + .18, 1.2 - .3 * i), uni(co, .4), .05, seg=4); boule('ar_v', (-3.60, y, 1.0 - .3 * i), .05, uni('#5aff8a', .2, 0, 2), seg=12)
    return dict(P, soupe=(.82, 1.36, z + .22))


if __name__ == '__main__':   # contrôle : python decor_ville_robots.py sortie_dir [pct]
    import sys
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; ville(sc); G = portique(sc, 24, [(0, 'vert'), (1, 'rouge')]); bulle(G['bulle']); frigo_mot((60, 0, 0)); fusee(sc, 24, 0, 2); lumiere(sc)
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1920, 1080; r.resolution_percentage = int(sys.argv[2]) if len(sys.argv) > 2 else 50; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; c.transparent_max_bounces = 16; r.image_settings.file_format = 'JPEG'
    V_ = os.environ.get('VUES', '').split(',') if os.environ.get('VUES') else None
    for n, p, v, l, f in (('large', (0, -5.2, 1.7), (0, 4, 2.6), 24, 1), ('rouge', (.5, -2.6, 1.5), (0, 2.2, 1.9), 26, 30), ('bulle', (-2.2, -2.0, 1.5), (-3.0, 2.5, 1.2), 30, 1), ('rue', (.2, 2.5, 1.5), (-.2, 10, 1.9), 26, 1), ('bornes', (-6.4, 5.0, 1.5), (-7.2, 10, 1.4), 26, 1), ('horloge', (-1.5, 3.2, 1.4), (-2.9, 13, 6.6), 40, 1), ('frigo', (60.2, -2.3, 1.4), (60, 0, 1.25), 30, 1), ('fusee', (0, 1, 1.6), (3.5, 30, 14), 26, 24), ('retour', (-.6, 6.2, 1.6), (.6, 0, 1.7), 24, 1), ('biais', (-3.4, .2, 1.5), (3, 10, 2.0), 26, 1), ('biais2', (3.5, 5.5, 1.5), (-3, -8, 2.0), 26, 1), ('haut', (4.8, -3.6, 5.6), (-.8, 4.6, .6), 24, 1)):
        if V_ and n not in V_: continue
        k = bpy.data.cameras.new(n); k.lens = l; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; sc.frame_set(f); r.filepath = f'{sys.argv[1]}/v_{n}.jpg'; bpy.ops.render.render(write_still=True)
