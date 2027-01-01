"""Les autres lieux de la longue « MAMIE » (31/12) : la maison de Mamie dehors, le couloir, le garage, la route, le cellier, sous la table, le psy, le centre de santé, l'hôpital, la plage, le bus.

    import decor_mamie_lieux as ML
    P = ML.dehors(sc, 'jour'|'soir'|'nuit', garage=0..90, cartons=0) ; DV.lumiere(sc, heure)      façade face à -Y : fenêtre de la cuisine à gauche (Mamie dedans), porte au milieu, garage à droite, portail en y = -5.2, rue, lampadaire
    P = ML.toit_gerard(sc) ; P = ML.couloir(sc, cartons=0|1|2, marche='ok'|'cassee', heure='jour'|'nuit') ; P = ML.garage(sc, bache=False) ; P = ML.roule(sc, fps, cles, heure)
    P = ML.cellier(sc) ; P = ML.sous_table(sc) ; P = ML.psy(sc) ; P = ML.sante(sc) ; P = ML.hopital(sc) ; P = ML.plage(sc) ; P = ML.bus_dedans(sc, fps, duree)
Chaque fonction rend ses places. Intérieurs : VI.lumiere(sc, 'jour'|'soir'). Contrôle : python decor_mamie_lieux.py NOM sortie [pct] [option] [n° de vues]
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

import decor_maison_campagne as DMC
import decor_mamie as DM
import decor_vehicules as VE
import decor_village as DV
import decor_village_interieurs as VI
import decor_village_rue as VR
import effets_toi as FX
import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import image
from decor_maison_campagne import boite, cylindre, pot, toit, tuyau, uni
from decor_salon_noel import boule
from decor_village import affiche, comble, groupe, noms, quad
from decor_village_interieurs import _coque, _fenetre, _l, _mur, _porte, _suspension, cadre, chaise, colis

R90 = math.pi / 2; ENCRE = '#2b2470'


def verte(pos, cap=0, phares=False, e=1.2, genre='verte'):
    """La petite voiture vert amande de Papi, à la taille des persos. siege / passager : hanches (posture assis)."""
    v = VE.voiture(pos, cap, genre, 'verte', phares); v.o.scale = (e,) * 3; c, s = math.cos(math.radians(cap)), math.sin(math.radians(cap)); q = lambda x, y, z: (pos[0] + (x * c - y * s) * e, pos[1] + (x * s + y * c) * e, pos[2] + z * e)
    return v, dict(siege=q(-.16, .40, .36), passager=q(-.16, -.40, .36), arriere=q(-1.0, .0, .42), toit_v=q(-.2, 0, 1.59), bord=q(.80, 0, 1.05), devant_v=q(2.6, 0, 0))


def cartons(L, textes=('CUISINE', 'PHOTOS', 'LIVRES', 'VAISSELLE', 'LINGE', 'FRAGILE')):
    """L = [(x, y, z, cap)…] : cartons de déménagement (.58 x .46 x .46), écrits au feutre."""
    R = []
    for i, (x, y, z, a) in enumerate(L):
        av = noms(); boite('kt', (-.29, -.23, 0), (.29, .23, .46), uni(('#d9a866', '#c8925a', '#e4bc80')[i % 3], .8), .012); boite('kt_r', (-.035, -.234, 0), (.035, .234, .464), uni('#fff0c8', .5), .002); T = textes[i % len(textes)]; p = affiche('kt_' + T, [(T, 92, 70)], 480, 140, ('#d9a866', '#c8925a', '#e4bc80')[i % 3], ENCRE)
        image('kt_t', p, .42, .1225, (0, -.2375, .25), (R90, 0, 0), emit=.05); image('kt_t2', p, .42, .1225, (0, .2375, .25), (R90, 0, math.pi), emit=.05); R.append(groupe('carton_k', av, (x, y, z), a))
    return R


def pile(x, y, n, cap=0, g=0): return [(x + .03 * ((i + g) % 3 - 1), y + .02 * ((i + g) % 2), .465 * i, cap + 5 * (-1) ** (i + g)) for i in range(n)]


def valise(pos, cap=0, coul='#2f7ad8', sangle='#ffd23a'):
    """Valise posée debout (.46 x .17 x .36), deux sangles et une poignée, aux couleurs de la valise dessinée dans la main."""
    av = noms(); boite('val', (-.23, -.085, .02), (.23, .085, .36), uni(coul, .45), .03); [boite('val_s', (x - .028, -.089, .017), (x + .028, .089, .364), uni(sangle, .5), .006) for x in (-.11, .11)]
    tuyau('val_p', [(-.07, 0, .355), (-.06, 0, .41), (.06, 0, .41), (.07, 0, .355)], .013, uni('#1c3f8a', .5), 8); return groupe('valise_k', av, pos, cap)


def nid(pos, e=1.0):
    """Le nid de Gérard : un gros paquet de brindilles, de laine et de plumes."""
    av = noms(); r = np.random.default_rng(4); m = [uni(c, .9) for c in ('#a8743a', '#8a5a2e', '#c8984a', '#6a4224')]
    for i in range(110): a = r.uniform(0, 6.28); R = r.uniform(.16, .30); z = r.uniform(0, .16); L = r.uniform(.10, .20); b = a + R90 + r.uniform(-.5, .5); x, y = R * math.cos(a), R * math.sin(a); tuyau('nid', [(x - L * math.cos(b), y - L * math.sin(b), z), (x, y, z + .03), (x + L * math.cos(b), y + L * math.sin(b), z + r.uniform(-.03, .03))], .010, m[i % 4], 5)
    cylindre('nid_f', (0, 0, .02), .22, .26, .08, m[1], 20); [boule('nid_l', (.2 * math.cos(a), .2 * math.sin(a), .15), .035, uni(c, .95), seg=10) for a, c in ((.4, '#c8566a'), (2.5, '#fff6e2'), (4.4, '#c8566a'))]; o = groupe('nid', av, pos); o.scale = (e,) * 3; return o


# ---------------------------------------------------------------- la maison de Mamie, dehors
def dehors(sc, heure='jour', garage=0, porte=0, voiture=False, cartons_=0, fen=0, casq=False, vert=True, gerard=False, voisins=False):
    """fen = ouverture (degrés) de la fenêtre de la cuisine. Rend fen_m (Mamie debout derrière la fenêtre), seuil, paillasson, allee, portail_d (dedans), portail_h (dehors), trottoir, milieu, lampadaire…"""
    nu = heure == 'nuit'; lu = heure != 'jour'; mu = MP.matiere('crepi', '#ffe6b4', .9, varie=.08); pi = MP.matiere('pierre', '#f0d0a0', .75); vo = '#3f9a94'; bl = uni('#fffaf0', .5); W0, W1, H, P = -4.0, 3.3, 5.3, 6.0; R = {}
    a0 = noms()
    boite('hr', (-60, -13.2, -.10), (60, -7.0, 0), MP.matiere('dalles', '#b8b0b8', .4), 0); [boite('ht', a, b, MP.matiere('dalles', '#ecd4ac', .75), .012) for a, b in (((-60, -7.0, -.05), (60, -5.5, .10)), ((-60, -14.8, -.05), (60, -13.2, .10)))]; boite('hh', (-60, -5.5, -.2), (60, 60, .02), MP.matiere('herbe', '#86c04a', .5), 0); boite('hh2', (-60, -60, -.2), (60, -14.8, .02), MP.matiere('herbe', '#8fbf50', .5), 0)
    NT.gazon('gz', lambda x, y: ~((abs(x - .95) < .62) | (y > -.1) | ((x > 4.0) & (x < 7.6))), (-7.5, -5.0, 9.5, -.1), 14000, ('#3f8a2c', '#6cbc3e', '#aad860'), (.05, .11), 3)
    [boite('al', (.40 + .02 * (i % 2), -5.1 + .62 * i, .0), (1.50 - .02 * (i % 3), -4.56 + .62 * i, .05), pi, .02) for i in range(7)]; boite('al_g', (4.2, -5.5, 0), (7.4, 0, .045), MP.matiere('moellons', '#d8c4a8', .6), .01)
    # façade : murs percés pour la fenêtre de la cuisine (x -2.9..-1.1, z 1.25..2.75) et la porte (x .4..1.5)
    fx0, fx1, fz0, fz1, dx0, dx1, dz = -2.95, -1.05, 1.20, 2.70, .42, 1.50, 2.62
    for a, b in (((W0, 0, 0), (fx0, .3, H)), ((fx0, 0, 0), (fx1, .3, fz0)), ((fx0, 0, fz1), (fx1, .3, H)), ((fx1, 0, 0), (dx0, .3, H)), ((dx0, 0, dz), (dx1, .3, H)), ((dx1, 0, 0), (W1, .3, H)), ((W0, .3, 0), (W0 + .3, P, H)), ((W1 - .3, .3, 0), (W1, P, H)), ((W0, P - .3, 0), (W1, P, H))): boite('hm', a, b, mu, 0)
    DMC.blocs('hs', W0, dx0 - .1, -.07, .02, 0, .42, pi, (.45, .8), 3, .02); DMC.blocs('hs', dx1 + .1, W1, -.07, .02, 0, .42, pi, (.45, .8), 5, .02); [DMC.blocs('hc', x - .16, x + .16, -.05, .04, .42, H, pi, (.3, .34), 7, .02) for x in (W0 + .16, W1 - .16)]
    toit('ht_', W0 - .25, W1 + .25, -.5, H - .04, 3.0, H + 2.4, 21, DV.TUILES[0]); comble('hco', W0, W1, -.5, H - .04, 3.0, H + 2.4, mu, '#a8503a'); br = MP.matiere('moellons', '#d88a68', .5); boite('hch', (-2.9, 1.6, H + .9), (-2.2, 2.3, H + 2.75), br, .03); boite('hch2', (-2.98, 1.52, H + 2.70), (-2.12, 2.38, H + 2.84), pi, .02); R['cheminee'] = (-2.55, 1.95, H + 2.84); nid(R['cheminee'], 1.25)
    # l'intérieur de la cuisine, aperçu par la fenêtre
    pa = uni('#ffe2b0', .9, 0, .5 if not nu else (.75 if lu else .5)); boite('ki_f', (fx0 - .7, 1.75, .2), (fx1 + .7, 1.8, 3.2), pa, 0); [boite('ki_c', (x, .3, .2), (x + .04, 1.8, 3.2), pa, 0) for x in (fx0 - .7, fx1 + .7)]; boite('ki_s', (fx0 - .7, .3, .28), (fx1 + .7, 1.8, .34), uni('#c8803f', .8), 0); boite('ki_p', (fx0 - .7, .3, 3.0), (fx1 + .7, 1.8, 3.05), uni('#fff2dc', .9), 0)
    if cartons_ < 9: [boite('ki_e', (-2.85, 1.55, z), (-1.15, 1.75, z + .04), uni('#c8803f', .7), .008) for z in (2.35,)]; [cylindre('ki_b', (-2.7 + .27 * i, 1.65, 2.39), .08, .08, .20, uni(('#e8503a', '#ffb21e', '#8a5ad0', '#5ac878')[i % 4], .4), 18, .008) for i in range(6)]; _suspension(-2.0, 1.0, 3.0, '#e87a8a', 2.72, 4 if lu else 1.5)
    if casq: DM.casquette((-1.25, .62, 1.24), 200, 1.0); boite('ki_t', (-1.7, .42, 1.15), (-1.02, 1.0, 1.23), uni('#fff6ee', .9), .02)
    if lu: _l('ki_l', 34, .8, (1, .82, .52), (-2.0, .62, 2.9), (0, 0, 0)); _l('ki_l2', 16, .7, (1, .84, .6), (-2.0, .40, 1.5), (120, 0, 0))
    else: _l('ki_l', 26, .8, (1, .95, .85), (-2.0, .62, 2.9), (0, 0, 0))
    for a, b in (((fx0 - .10, -.05, fz0 - .02), (fx0, .06, fz1 + .10)), ((fx1, -.05, fz0 - .02), (fx1 + .10, .06, fz1 + .10)), ((fx0 - .10, -.05, fz1), (fx1 + .10, .06, fz1 + .12)), ((fx0 - .18, -.22, fz0 - .10), (fx1 + .18, .30, fz0))): boite('hf', a, b, bl, .012)
    xm = (fx0 + fx1) / 2
    for s in (-1, 1):   # deux battants qui s'ouvrent vers l'extérieur
        av = noms(); w = (fx1 - fx0) / 2; [boite('hv', a, b, bl, .008) for a, b in (((0, -.03, 0), (.06, .02, fz1 - fz0)), ((w - .05, -.03, 0), (w, .02, fz1 - fz0)), ((0, -.03, 0), (w, .02, .06)), ((0, -.03, fz1 - fz0 - .06), (w, .02, fz1 - fz0)), ((0, -.025, .92), (w, .015, .955)))]; o = groupe('battant%d' % (s > 0), av, (fx0 if s < 0 else fx1, .02, fz0), (0 if s < 0 else 180) + (-fen if s < 0 else fen)); R['battant%d' % (s > 0)] = o
        if s > 0: o.location.y = .0
    vm = MP.matiere('planches', vo, .5)
    def volets(x0, x1, z0, z1): [boite('hvo', (x - .30, -.09, z0), (x + .30, -.04, z1), vm, .015) for x in (x0 - .46, x1 + .46)]; [boite('hvt', (x - .28, -.105, z), (x + .28, -.085, z + .09), uni('#2f7a76', .6), .006) for x in (x0 - .46, x1 + .46) for z in (z0 + .16, z1 - .26)]
    volets(fx0, fx1, fz0 - .02, fz1)
    for i, x in enumerate((-3.0, -.75, 1.6)):   # l'étage
        boite('hw', (x, -.03, 3.55), (x + 1.0, .02, 4.80), uni('#ffd58a' if lu and i == 1 else '#8fc4e8' if not lu else '#4a5a98', .15, 0, .9 if lu and i == 1 else .12), 0); [boite('hw_c', a, b, bl, .01) for a, b in (((x - .08, -.07, 3.47), (x + 1.08, .0, 3.55)), ((x - .08, -.07, 4.80), (x + 1.08, 0, 4.88)), ((x - .08, -.07, 3.5), (x, 0, 4.85)), ((x + 1.0, -.07, 3.5), (x + 1.08, 0, 4.85)), ((x + .47, -.06, 3.5), (x + .53, 0, 4.85)))]; [boite('hvo', (q - .24, -.09, 3.5), (q + .24, -.04, 4.85), vm, .015) for q in (x - .34, x + 1.34)]; pot(f'hj{i}', (x + .3, -.17, 3.55), .09, .13, ('#e8402e', '#ff7a50', '#ffffff'), i + 1); pot(f'hk{i}', (x + .7, -.17, 3.55), .09, .13, ('#ff8ab0', '#e8407a', '#ffffff'), i + 4); boite('hja', (x + .08, -.30, 3.47), (x + .92, -.05, 3.55), pi, .01)
    # porte : marches, paillasson, sonnette, lampe
    [boite('hp_m', (dx0 - .30 - .15 * (1 - j), -.95 + .42 * j, 0), (dx1 + .30 + .15 * (1 - j), .05, .17 * (j + 1)), pi, .025) for j in range(2)]; hi = uni('#f0c890' if not nu else '#c89a68', .9, 0, .35); [boite('hp_i', a, b, hi, 0) for a, b in (((dx0 - .55, 1.9, 0), (dx1 + .55, 1.95, dz + .1)), ((dx0 - .57, .31, 0), (dx0 - .52, 1.95, dz + .1)), ((dx1 + .52, .31, 0), (dx1 + .57, 1.95, dz + .1)), ((dx0 - .55, .31, dz + .08), (dx1 + .55, 1.95, dz + .12)), ((dx0 - .55, .31, .30), (dx1 + .55, 1.95, .343)))]; av = noms(); L = dx1 - dx0; rg = MP.matiere('planches', '#c8483a', .5); boite('hd', (0, -.05, .0), (L, .02, dz - .36), rg, .012); [boite('hd_p', (a, -.07, z0), (b, -.045, z1), MP.matiere('planches', '#c8483a', .5, clarte=1.18), .014) for a, b in ((.12, L / 2 - .05), (L / 2 + .05, L - .12)) for z0, z1 in ((.18, .92), (1.08, 1.98))]; boule('hd_b', (L - .10, -.10, 1.05), .04, uni('#ffd23a', .25, .8), seg=14); image('hd_n', affiche('num21', [('21', 130, 82)], 220, 160, '#22409a', '#ffffff', '#ffffff'), .22, .16, (L / 2, -.055, 2.10), (R90, 0, 0), emit=.2); R['porte'] = groupe('porte_h', av, (dx0, .10, .345), -porte)
    for a, b in (((dx0 - .12, -.06, .3), (dx0, .12, dz + .12)), ((dx1, -.06, .3), (dx1 + .12, .12, dz + .12)), ((dx0 - .12, -.06, dz), (dx1 + .12, .12, dz + .14))): boite('hd_c', a, b, bl, .012)
    boite('hau', (dx0 - .45, -.95, dz + .42), (dx1 + .45, .0, dz + .50), MP.matiere('planches', '#a8602e', .5, (0, 90, 0)), .02); toit('hau_t', dx0 - .5, dx1 + .5, -1.05, dz + .48, 0, dz + .95, 9, DV.TUILES[0]); boule('hla', (dx1 + .34, -.16, 2.3), .10, uni('#fff0c0', .3, 0, 5 if lu else .6), seg=16); tuyau('hla_b', [(dx1 + .34, 0, 2.45), (dx1 + .34, -.16, 2.42)], .015, uni('#2f4a5a', .4), 6); lu and _l('hla_l', 30, .2, (1, .78, .45), (dx1 + .30, -.50, 2.3), genre='POINT')
    boite('pai', (dx0 + .06, -.84, .345), (dx1 - .06, -.24, .37), uni('#b8743a', .95), .01); image('pai_t', affiche('paillasson', [('ENTRE', 120, 82)], 460, 170, '#b8743a', '#fff0d0'), .66, .244, ((dx0 + dx1) / 2, -.54, .3735), (0, 0, 0), emit=.05); boite('son', (dx1 + .20, -.035, 1.42), (dx1 + .32, .0, 1.62), uni('#fff6e2', .4), .015); boule('son_b', (dx1 + .26, -.045, 1.50), .032, uni('#ffd23a', .25, .8), seg=14); R['sonnette'] = (dx1 + .26, -.05, 1.50)
    # rosier grimpant, massifs, banc
    NT.grimpant('hro', [(1.95, -.05, .2, .16), (2.05, -.08, 1.6, .22), (1.95, -.08, 2.9, .24), (1.2, -.10, 3.32, .2), (.2, -.10, 3.30, .18), (-.45, -.10, 3.05, .12)], .17, 2600, .055, ('#ff8ab0', '#ffd0dc', '#e8487e'), .3, 3); [NT.buisson(f'hb{i}', (x, -.55, 0), r, 'ete', i + 1, f, .5) for i, (x, r, f) in enumerate(((-3.7, .5, ('#ff8a5a', '#ffd23a', '#ffffff')), (-.35, .42, ('#c86ae0', '#ffffff', '#ff8ab0')), (2.75, .5, ('#ffd23a', '#ff8a5a', '#ffffff'))))]; [NT.fleurs(f'hfl{s}', [(x + .1 * (-1) ** i, -4.9 + .25 * i, .05) for i, x in enumerate([s] * 15)], graine=int(s * 10)) for s in (.18, 1.72)]
    b0 = noms(); [boite('bn', (-.7, -.22 + .15 * i, .44), (.7, -.10 + .15 * i, .48), MP.matiere('planches', '#d8985a', .5, (0, 90, 0)), .012) for i in range(3)]; [boite('bn_d', (-.7, .20, .62 + .16 * i), (.7, .24, .74 + .16 * i), MP.matiere('planches', '#d8985a', .5, (0, 90, 0)), .012) for i in range(2)]; [tuyau('bn_p', [(x, -.2, 0), (x, -.18, .44), (x, .22, .46), (x, .28, .96)], .02, uni('#2f4a5a', .4), 6) for x in (-.6, .6)]; groupe('banc', b0, (-2.0, -.75, 0), 0); R['banc'] = (-2.0, -.75, .50)
    # garage accolé : la petite voiture dedans
    G0, G1 = 4.1, 7.5; [boite('gm', a, b, mu, 0) for a, b in (((W1, 0, 0), (G0, .3, 3.2)), ((G1, 0, 0), (G1 + .4, .3, 3.2)), ((G0, 0, 2.6), (G1, .3, 3.2)), ((G1 + .1, .3, 0), (G1 + .4, 5.6, 3.2)), ((W1, 5.4, 0), (G1 + .4, 5.6, 3.2)))]; boite('gm_s', (W1, .3, -.02), (G1 + .1, 5.4, .02), uni('#a89a98', .9), 0); toit('gt', W1 - .05, G1 + .55, -.35, 3.16, 2.8, 4.5, 15, DV.TUILES[0]); comble('gco', W1, G1 + .4, -.35, 3.16, 2.8, 4.5, mu, '#a8503a')
    if garage < 60: [boite('gp', (G0, .05, .02 + .43 * i), (G1, .12, .43 * (i + 1)), vm, .02) for i in range(6)]; boite('gp_p', (5.6, -.0, 1.0), (6.0, .05, 1.06), uni('#ffd23a', .3, .6), .01)
    else: boite('gp', (G0, .3, 2.55), (G1, 2.6, 2.62), vm, .02); _l('g_l', 60, 1.2, (1, .9, .7), (5.8, 1.6, 2.4))
    if voiture: R['voiture'], q = verte((5.8, 3.0, .02), -90); R.update(q)
    # muret, portail, boîte aux lettres, lampadaire, clôtures
    for a, b in ((-9.5, .28), (1.62, 4.1), (7.5, 11)): boite('mr', (a, -5.35, 0), (b, -5.12, .62), MP.matiere('moellons', '#e8c8a0', .7), .03); boite('mr_c', (a - .02, -5.40, .60), (b + .02, -5.07, .70), pi, .02); VR._barriere(a + .05, -5.22, b - .05, -5.22, 1.25)
    [boite('pp', (x - .16, -5.42, 0), (x + .16, -5.08, 1.50), pi, .03) for x in (.22, 1.68)]; [boule('pp_b', (x, -5.25, 1.60), .15, pi, seg=20) for x in (.22, 1.68)]; [boule('gui', (x, -.3, 0), .01, pi) for x in ()]
    av = noms(); w = 1.10; mv = uni('#fff6e8', .6); [boite('po', (.03 + .155 * i, -.02, .10), (.11 + .155 * i, .02, .98 + .14 * math.sin(math.pi * (i + .5) / 7)), mv, .012) for i in range(7)]; [boite('po_t', (0, .015, z), (w, .055, z + .07), mv, .008) for z in (.28, .78)]; R['portail'] = groupe('portail', av, (.40, -5.25, 0), 62)
    VR.boite_lettres(1, (2.25, -5.62, .10), 0); DV.Lampe(3.4, -5.85, allume=lu, nuit=lu); [NT.arbre(f'ha{i}', (x, y, 0), h, 'ete', i + 2) for i, (x, y, h) in enumerate(((-6.6, -1.6, 5.2), (-9.5, 3.5, 6.4), (10.6, -1.5, 5.6), (12.5, 4.0, 6.6)))]; DV.souder(a0, garder=('porte', 'portail', 'battant', 'verte', 'roue', 'ki_', 'la_', 'casquette', 'nid')) if False else None
    # les voisins, en face et de chaque côté
    for k, x in ((3, -13.5), (1, 15.0)): VR.maison(k, -2.7, 5.4, 5.6, (x, .6, 0), 0)
    for i, x in enumerate((-15.5, -9.2, -2.9, 3.4, 9.7, 16.0)): VR.maison(i + 10, -2.7, 5.4, (5.6, 6.3, 5.3)[i % 3], (x, -14.9, .1), 180)
    if lu:   # quelques fenêtres allumées en face (voisins=True : elles s'allument pendant la scène, voir R['fenetres'])
        R['fenetres'] = [boite('vf', (x - .42, -14.86, z), (x + .42, -14.70, z + 1.0), uni('#ffd58a', .3, 0, 1.6), 0) for x, z in ((-10.4, 3.55), (-3.9, 3.55), (-1.6, 1.15), (4.7, 3.55), (2.3, 1.15), (8.8, 3.55))]
    NT.collines(y=(45, 110), large=130, haut=13, graine=4, pal=('#3f8f2c', '#7cc044')); o = NT.collines(y=(45, 110), large=130, haut=12, graine=7, pal=('#3f8f2c', '#7cc044'))[0]; o.rotation_euler.z = math.pi
    if cartons_: cartons([(-3.4 + .7 * i, -1.6 - .1 * (i % 2), .0, 8 * (-1) ** i) for i in range(cartons_ if cartons_ < 9 else 0)])
    R.update(fen_m=(-2.46, .62, .34), fen_l=(-1.45, .60, .34), rebord=(-1.25, -.10, 1.20), dessous=(-2.0, -.62, 0), seuil=(.96, -.45, .37), dedans=(.96, .75, .345), seuil_g=(.40, -1.25, 0), bas=(.96, -1.55, .05), allee=(.96, -3.0, .05), portail_d=(.96, -4.55, .05), portail_g=(.30, -4.5, .02), portail_h=(.96, -6.0, .10), trottoir=(-1.4, -6.2, .10), trottoir_d=(3.0, -6.3, .10), rue=(.6, -8.6, 0), rue_g=(-5.0, -8.8, 0), scooter=(-.8, -7.9, 0), jardin=(-3.4, -2.6, .02), herbe=(-1.2, -2.4, .02), garage=(5.8, -1.6, .045), fen=(-2.0, 0, 1.95), porte_v=(.96, 0, 1.6), coin=(-9.0, -6.2, .10), voisin=(-5.2, -6.2, .10))
    return R


def scooter(pos=(0, 0, 0), cap=0, nom='scooter'):
    """Le scooter orange de Karim : l'avant regarde +X, selle à .82."""
    av = noms(); o, n, g, c = uni('#ff8a2a', .3, .1), uni('#2b2b40', .6), uni('#c8d0e0', .22, .7), uni('#fff6e2', .4); [VE.roue(x, 0, .27, .16) for x in (-.62, .66)]; VE.coque('sc_a', [(-.95, .52), (-.25, .40), (-.10, .74), (-.92, .84)], .40, o, .08); VE.coque('sc_p', [(-.28, .30), (.42, .30), (.42, .38), (-.28, .40)], .42, n, .03); VE.coque('sc_t', [(.36, .30), (.50, .34), (.42, 1.02), (.30, 1.02)], .44, o, .05); boite('sc_s', (-.90, -.17, .83), (-.12, .17, .93), n, .05); tuyau('sc_f', [(.66, 0, .27), (.50, 0, .62), (.36, 0, 1.08)], .035, g, 10); tuyau('sc_g', [(.28, -.34, 1.14), (.35, 0, 1.08), (.28, .34, 1.14)], .02, g, 8); [tuyau('sc_h', [(.29, s * .22, 1.12), (.27, s * .36, 1.145)], .028, n, 8) for s in (-1, 1)]; boule('sc_l', (.50, 0, .92), .10, uni('#fff6d0', .2, 0, 1.4), (.6, 1, 1), 18); boite('sc_gb', (.44, -.10, .50), (.92, .10, .56), o, .04); boite('sc_cf', (-1.20, -.20, .90), (-.86, .20, 1.24), c, .05); boule('sc_r', (-.96, 0, .66), .06, uni('#ff3a3a', .3, 0, .8), (.5, 1.4, .8), 12); o = groupe(nom, av, pos, cap); o.scale = (1.12,) * 3; return o


def toit_gerard(sc, heure='jour'):
    """Tout en haut de la cheminée : le nid, le ciel, le village en dessous."""
    toit('tg', -5, 5, -3.2, -1.7, .6, .9, 21, DV.TUILES[0]); br = MP.matiere('moellons', '#d88a68', .5); boite('tg_c', (-.42, -.42, -1.6), (.42, .42, 1.05), br, .03); boite('tg_d', (-.52, -.52, 1.0), (.52, .52, 1.16), MP.matiere('pierre', '#f0d0a0', .75), .02); nid((0, 0, 1.16), 1.5); boite('tg_h', (-90, -60, -7), (90, 120, -6.8), MP.matiere('herbe', '#86c04a', .5), 0)
    for i, (x, y) in enumerate(((-11, 13), (-4.5, 17), (3.5, 14), (10.5, 18), (17, 14), (-17, 19))): VR.maison(i, -2.7, 5.4, 5.6, (x, y, -6.9), 0)
    [NT.arbre(f'tg{i}', (x, y, -6.9), h, 'ete', i + 2) for i, (x, y, h) in enumerate(((-7.6, 10, 6.4), (7.2, 11, 6.2), (0.2, 12, 5.6), (14, 10, 6.6)))]; NT.collines(y=(45, 110), large=130, haut=13, graine=4, pal=('#3f8f2c', '#7cc044')); return {'nid': (0, 0, 1.36), 'pied': (0, -.6, 0)}


# ---------------------------------------------------------------- dans la maison
def couloir(sc, cartons_=0, heure='jour', haut_allume=False, nu=False, marche='ok'):
    """Le couloir : porte d'entrée au nord (y 3), escalier contre le mur est qui monte vers le nord, porte des toilettes à l'ouest, porte de la cuisine au sud-ouest, porte-manteau. marche='cassee' : la 3e marche est fendue."""
    X, D, H = 1.9, 3.2, 3.3; mu = uni('#ffd8b0', .9); bo = MP.matiere('planches', '#c8803f', .45, (0, 90, 0)); cr = uni('#fff0dc', .5); R = {}
    _coque(X, D, H, mu, MP.matiere('planches', '#d09a5c', .65), '#fff2dc'); ra = uni('#ffc894', .9); [_mur(c, lambda: [boite('cr', (x, d - .012, 1.02), (x + .10, d + .01, H - .1), ra, 0) for x in np.arange(-w + .1, w, .32)] + [boite('cs', (-w, d - .02, .13), (w, d, .98), uni('#6fb89a', .5), .004), boite('cs_l', (-w, d - .045, .98), (w, d, 1.04), cr, .008)]) for c, w, d in ((0, X, D), (90, D, X), (-90, D, X), (180, X, D))]
    def nord(): R['porte'] = _porte(D, -1.05, .05, 2.30, '#c8483a'); boite('im', (-1.05, D - .03, 2.44), (.05, D - .01, 2.80), uni('#cfe6ff' if heure == 'jour' else '#3a4a88', .1, 0, .8 if heure == 'jour' else .3), .01); cylindre('pm_h', (-1.45, D - .10, 0), .12, .15, .55, uni('#3f8ed0', .5), 24, .01); [tuyau('pm_p', [(-1.45 + .03 * s, D - .10, .3), (-1.45 + .07 * s, D - .12, 1.02), (-1.45 + .11 * s, D - .12, 1.05)], .018, uni(c, .6), 8) for s, c in ((-1, '#e8503a'), (1, '#3a3f58'))]
    _mur(0, nord)
    # escalier : 13 marches le long du mur est, du sud vers le nord
    n = 13; h, p = .235, .30; y0 = -1.55; R['marches'] = []
    for i in range(n):
        y = y0 + p * i; z = h * (i + 1)
        if z > H + .3: break
        boite('es_c', (.80, y + .02, 0), (X, y + p, z - .04), cr, 0); av = noms()
        if i == 2 and marche == 'cassee': a = boite('es_m', (.74, y - .03, z - .045), (1.28, y + p, z), bo, .01, ((0, 1, 0), 9)); boite('es_m', (1.30, y - .03, z - .045), (X, y + p, z), bo, .01, ((0, 1, 0), -8)); boite('es_t', (.82, y - .005, z - .20), (X, y + .03, z - .05), uni('#2b1c2a', .9), 0)
        else: boite('es_m', (.74, y - .03, z - .045), (X, y + p, z), bo, .012); boite('es_ta', (1.06, y - .036, z), (X - .28, y + p, z + .012), uni('#c8566a', .95), .004)
        R['marches'].append((1.30, y + p / 2, z)); tuyau('es_b', [(.80, y + .12, z), (.80, y + .12, z + .92)], .020, cr, 8)
    tuyau('es_r', [(.80, y0 - .12, h + .92), (.80, y0 + p * 11 + .12, h * 12 + .92)], .035, bo, 10); cylindre('es_po', (.80, y0 - .12, 0), .06, .06, 1.28, bo, 16, .01); boule('es_pb', (.80, y0 - .12, 1.36), .095, bo, seg=20)
    def ouest(): R['wc'] = _porte(X, .55, 1.45, 2.15, '#8fd0c0'); image('wc_p', affiche('petitcoin', [('PETIT COIN', 74, 60)], 420, 120, '#fff6e2', '#c8566a', '#c8566a'), .42, .12, (1.0, X - .075, 1.72), (R90, 0, 0), emit=.2); R['cuis'] = _porte(X, -2.55, -1.55, 2.15, '#e8a05a'); [cadre(f'cf{i}', (x, X, z), L, H_, DM.photo(f'cf{i}', q, f, int(1500 * L), int(1500 * H_)), bois=b, emit=.2) for i, (x, z, L, H_, q, f, b) in enumerate(((-1.05, 1.85, .34, .42, (('mamie_j', .5, 1.0),), '#ffd0a8', '#a8602e'), (-.45, 1.66, .40, .32, (('papi', .34, 1.0), ('leo3', .70, .75)), '#bfe6ff', '#e0a040'), (.12, 1.95, .30, .38, (('leo_b', .5, .95),), '#d8f0c0', '#c8803f'), (2.1, 1.8, .40, .46, (('papa', .33, 1.0), ('maman', .68, .92)), '#c8f0d0', '#c8803f')))] if not nu else [boite('cv', (x - .22, X - .006, 1.45), (x + .22, X, 2.0), uni('#ffeacb', .9), 0) for x in (-1.05, -.45, .12, 2.1)]
    _mur(90, ouest)
    boite('ta', (-1.0, -2.6, .001), (.35, 2.3, .012), uni('#5a4ab8', .95), .004); boite('ta2', (-.86, -2.46, .012), (.21, 2.16, .016), uni('#e87a8a', .95), .003); boite('mb', (-1.86, .15, .0), (-1.45, .50, .78), bo, .02) if False else None
    if cartons_: L = pile(-1.52, 2.25, 3, 90) + pile(-1.50, .22, 4, 88, 1) + pile(-1.50, -.40, 3, 92, 2) + pile(-.2, -2.85, 4, 0, 1); L += (pile(-1.50, -1.02, 5, 90) + pile(-.95, 2.7, 4, 2) + pile(.45, -2.85, 5, 3) + pile(-.95, 2.15, 2, 80) + pile(-.86, -2.85, 5, 5)) if cartons_ > 1 else []; cartons(L)
    if heure == 'jour': _suspension(-.35, .2, H, '#e87a8a', 2.75, 3); _l('co_h', 70, 2.0, (1, .92, .76), (-.3, .2, 3.1)); _l('co_d', 52, 2.0, (1, .92, .80), (-.3, -2.9, 2.5), (58, 0, 0)); _l('co_n', 26, 1.2, (.85, .94, 1), (-.4, 2.8, 2.6), (-70, 0, 0))
    else: _suspension(-.35, .2, H, '#e87a8a', 2.75, .05); _l('co_h', 20, 2.0, (.52, .62, 1), (-.3, .2, 3.1)); _l('co_d', 26, 2.2, (.52, .62, 1), (-.3, -2.9, 2.5), (58, 0, 0)); haut_allume and _l('co_e', 60, .5, (1, .78, .42), (1.35, 1.7, 3.15), (0, 0, 0), genre='POINT')
    R.update(entree=(-.5, 2.35, 0), milieu=(-.35, .2, 0), devant_wc=(-1.05, 1.0, 0), assis_wc=(-1.1, 1.0, .02), pied=(1.30, -2.0, 0), manteau=(-1.42, -.45, 0), sud=(-.4, -2.0, 0), cuisine=(-1.45, -2.05, 0)); return R


def garage(sc, bache=False, soir=False):
    """Le garage de Papi : la petite voiture verte au milieu (elle regarde +X), établi, outils dessinés au mur, pneus."""
    X, D, H = 4.2, 3.1, 3.3; bo = MP.matiere('planches', '#c8803f', .5, (0, 90, 0)); _coque(X, D, H, MP.matiere('crepi', '#f0c89a', .8, varie=.08), MP.matiere('dalles', '#c0b0a8', .5), '#e8c8a0', moulure=False); R = {}; g = np.random.default_rng(3); fe = uni('#8a94a8', .35, .5)
    [boite('ga_p', (-X, y - .09, H - .2), (X, y + .09, H), MP.matiere('planches', '#a8602e', .5, (0, 90, 0)), .015) for y in (-1.8, 0, 1.8)]
    def nord():
        boite('et', (-3.6, D - .72, .90), (-.4, D - .02, .99), bo, .02); [boite('et_p', (x, D - .68, 0), (x + .12, D - .10, .90), bo, .01) for x in (-3.5, -.62)]; boite('pn', (-3.5, D - .03, 1.25), (-.5, D, 2.55), MP.matiere('planches', '#e8b070', .5, (0, 90, 0)), .01)
        for i, x in enumerate(np.arange(-3.25, -.7, .36)): q = i % 4; tuyau('ou', [(x, D - .06, 1.45), (x, D - .06, 2.05)], .022, uni(('#e8503a', '#ffc62e', '#3f8ed0', '#4aa85a')[q], .5), 8); (cylindre('ou_t', (x - .11, D - .06, 2.10), .05, .05, .22, fe, 12, .006, (1, 0, 0)) if q == 0 else boule('ou_t', (x, D - .06, 2.12), .07, fe, (1, .4, 1), 14) if q == 1 else boite('ou_t', (x - .10, D - .08, 1.98), (x + .10, D - .04, 2.35), fe, .01) if q == 2 else cylindre('ou_t', (x, D - .06, 2.05), .03, .012, .28, fe, 10))
        [cylindre('bi', (-3.3 + .23 * i, D - .35, .99), .08, .08, .19, uni(('#e8503a', '#3f8ed0', '#ffc62e', '#8a5ad0')[i % 4], .4), 18, .01) for i in range(6)]; boite('ca_o', (-1.6, D - .55, .99), (-.95, D - .22, 1.24), uni('#e8402e', .35), .03); _fenetre(D, .6, 2.6, 1.35, 2.5, 'haut_jour', '#fff0dc', None, 1.0 if not soir else .5, True, 1)
        image('ga_a', affiche('grandprix', [('GRAND PRIX', 86, 74), ('DU VILLAGE', 86, 520)], 620, 600, '#ffd23a', '#c8402e', '#c8402e', lambda d, w, h: (d.rounded_rectangle([110, 290, 510, 400], 40, fill='#8fcf8a', outline=ENCRE, width=10), d.pieslice([190, 180, 430, 400], 180, 360, fill='#8fcf8a', outline=ENCRE, width=10), [d.ellipse([x, 350, x + 90, 440], fill='#2b2b40', outline='#fff6e2', width=12) for x in (150, 380)])), .82, .79, (3.3, D - .012, 1.9), (R90, .03, 0), emit=.15)
    _mur(0, nord); _mur(180, lambda: [boite('gp', (-1.9, D - .08, .43 * i), (1.9, D - .02, .43 * (i + 1) - .01), MP.matiere('planches', '#3f9a94', .5), .02) for i in range(6)])
    def ouest(): [cylindre('pn_', (-2.3, D - .45, .22 * i), .42, .42, .20, uni('#2c2a3a', .85), 32, .05) for i in range(3)]; boite('eg', (-1.2, D - .4, 1.4), (1.6, D - .02, 1.45), bo, .01); [boite('eb', (-1.1 + .55 * i, D - .36, 1.45), (-.70 + .55 * i, D - .08, 1.72 + .08 * (i % 2)), uni(('#d9a866', '#3f8ed0', '#e8503a', '#8fd0c0', '#ffc62e')[i], .7), .02) for i in range(5)]; _porte(D, 1.5, 2.5, 2.15, '#e8a05a')
    _mur(90, ouest); VE_ = VE.velo((-3.2, -2.3, 0), 10, sacoches=False); v, q = verte((.3, 0, .0), 0); R.update(q, v=v)
    if bache:   # drap poussiéreux sur la voiture (R['bache'] : objet à retirer)
        n, k = 44, 26; V = []
        for i in range(n + 1):
            for j in range(k + 1):
                x, y = -2.95 + 6.0 * i / n, -1.45 + 2.9 * j / k; cx = x - .3; ca = 1.98 * max(0, 1 - max(0, abs(cx + .35) - .85) ** 2 * 1.6) if abs(cx + .35) < 1.45 else 0; z = max(1.27 if abs(cx) < 2.55 else .1, ca if abs(y) < .85 else 0); z *= 1 if abs(y) < 1.12 else .08; V.append((x, y, z + .02 + .025 * math.sin(x * 5) * math.cos(y * 4)))
        me = bpy.data.meshes.new('bache'); me.from_pydata(V, [], [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)]); me.materials.append(uni('#c8c0e0', .95)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); b = NT.lier(bpy.data.objects.new('bache', me)); m = b.modifiers.new('s', 'SMOOTH'); m.iterations = 4; R['bache'] = b
    c = (1, .80, .52) if soir else (1, .95, .84); _suspension(.3, 0, H, '#ffc62e', 2.65, 3 if soir else 1.6); _l('ga_h', 95, 2.4, c, (.3, 0, 3.1)); _l('ga_d', 85, 2.4, (1, .92, .8), (1.2, -2.9, 2.5), (58, 0, 0)); _l('ga_a', 60, 1.6, (1, .92, .8), (4.0, -.4, 2.0), (0, 80, 0)); _l('ga_f', 40, 1.2, (.9, .96, 1), (1.6, 2.9, 1.95), (88, 0, 0)); R.update(g=(-2.6, -1.8, 0), portiere=(.1, 1.75, 0), devant=(3.4, -.9, 0), etabli=(-1.8, 1.9, 0)); return R


def roule(sc, fps, cles, heure='jour', file=0, genre='verte'):
    """La petite voiture roule vers +X dans le village : elle reste à l'origine, c'est le village qui défile. cles = [(t, distance en m)…]. file = nombre de voitures derrière."""
    lu = heure != 'jour'; R = {}; boite('ro', (-120, -3.4, -.1), (120, 3.4, 0), MP.matiere('dalles', '#b8b0b8', .4), 0); [boite('rt', (-120, a, -.05), (120, b, .10), MP.matiere('dalles', '#ecd4ac', .75), .01) for a, b in ((-4.9, -3.4), (3.4, 4.9))]; boite('rh', (-160, -160, -.2), (160, 160, -.02), MP.matiere('herbe', '#86c04a', .5), 0); LG = 52.0; av = noms()
    for i in range(8): x = i * LG / 8; VR.maison(i, -2.6, 5.2, (5.6, 6.3, 5.3)[i % 3], (x, 6.2, .05), 0); VR.maison(i + 8, -2.6, 5.2, (5.9, 5.2, 6.2)[i % 3], (x + 3, -6.2, .05), 180)
    for i in range(6): x = i * LG / 6 + 2; NT.arbre(f'ra{i}', (x, 4.4, .1), 4.4 + .3 * (i % 3), 'ete', i % 4 + 2); NT.arbre(f'rb{i}', (x + 4, -4.4, .1), 4.2 + .3 * (i % 3), 'ete', i % 4 + 3); VR.boite_lettres(i, (x + 3.2, 3.8, .1), 0); DM_ = DMC.pot(f'rp{i}', (x - 1.5, 3.9, .1), .24, .34, ('#ff5a3a', '#ffb02e', '#e8402e'), i + 1)
    bl = uni('#fff6e2', .8); [boite('rl', (i * LG / 16, -.07, 0), (i * LG / 16 + 1.7, .07, .006), bl, 0) for i in range(16)]; g = groupe('bande', av); C = [g]
    for k in (-1, 1):
        r = NT.lier(bpy.data.objects.new('bande', None)); r.location.x = 0; C.append(r)
        def cop(o, p):
            n = o.copy(); bpy.context.scene.collection.objects.link(n); n.parent = p; n.matrix_parent_inverse = o.matrix_parent_inverse.copy(); [cop(c, n) for c in o.children]
        [cop(o, r) for o in g.children]
    T = [cles[0][0] + i / fps for i in range(int((cles[-1][0] - cles[0][0]) * fps) + 2)]
    for t in T:
        d = float(np.interp(t, [a for a, _ in cles], [b for _, b in cles])); f = int(round(t * fps)) + 1
        for o, k in zip(C, (0, -1, 1)): o.location.x = -((d + 20) % LG) + 14 + k * LG; o.keyframe_insert('location', frame=f)
    for o in C: FX._lineaire(o, 'CONSTANT'); [setattr(e, 'visible_shadow', False) for e in o.children_recursive]   # maisons et arbres ne mettent plus la voiture à l'ombre
    v, q = verte((0, -1.6, 0), 0, phares=lu, genre=genre); VE.rouler(v, cles, fps); R.update(q, v=v)
    for i in range(file): VE.voiture((-5.6 * (i + 1), -1.6 + .1 * (-1) ** i, 0), 0, ('ville', 'maire')[i % 2], f'file{i}', phares=lu).o.scale = (1.15,) * 3
    NT.collines(y=(45, 110), large=130, haut=13, graine=4, pal=('#3f8f2c', '#7cc044')); R['route'] = (30, -1.6, 1.4); return R


def cellier(sc):
    """Le cellier : une petite pièce froide, le grand congélateur ouvert et ses rangées de gâteaux emballés, étiquetés."""
    X, D, H = 1.7, 1.6, 2.7; _coque(X, D, H, uni('#a8b8e0', .9), MP.matiere('dalles', '#b0a8c0', .6), '#c8d0f0', moulure=False); bl = uni('#f4f8ff', .3); bo = MP.matiere('planches', '#b8804a', .5, (0, 90, 0)); R = {}
    y0, y1, z = .25, 1.35, .92; [boite('cg', a, b, bl, .03) for a, b in (((-1.35, y0, .06), (1.35, y0 + .08, z)), ((-1.35, y1 - .08, .06), (1.35, y1, z)), ((-1.35, y0, .06), (-1.27, y1, z)), ((1.27, y0, .06), (1.35, y1, z)), ((-1.35, y0, .06), (1.35, y1, .30)))]; boite('cg_l', (-1.33, y0 - .005, .72), (1.33, y0 + .01, .76), uni('#3f8ed0', .4), 0); boite('cg_i', (-1.27, y0 + .08, .30), (1.27, y1 - .08, .32), uni('#d0ecff', .4, 0, .5), 0); av = noms(); boite('cg_c', (-1.36, -.02, 0), (1.36, 1.10, .08), bl, .03); boite('cg_c2', (-1.25, .10, -.02), (1.25, 1.0, .0), uni('#b8d8f8', .5), 0); q = groupe('couvercle', av, (0, y1, z)); q.rotation_euler = (math.radians(180 - 75), 0, 0); [setattr(o, 'location', o.location) for o in q.children]
    mois = ('8 MARS', '15 MARS', '22 MARS', '29 MARS', '5 AVRIL', '12 AVRIL', '19 AVRIL', '26 AVRIL', '3 MAI', '10 MAI', '17 MAI', '24 MAI', '31 MAI', '7 JUIN'); r = np.random.default_rng(2); n = 0
    for k in range(2):
        for j in range(2):
            for i in range(7): x, y = -1.08 + .36 * i, .53 + .40 * j; gateau_emballe((x, y, .34 + .20 * k), mois[(i + 7 * j) % 14], r.uniform(-7, 7), detail=k == 1); n += 1
    [boite('eg', (-1.65, D - .28, 1.75), (1.65, D - .02, 1.80), bo, .01)]; [cylindre('co', (-1.5 + .30 * i, D - .15, 1.80), .09, .09, .24, uni(('#e8503a', '#ffb21e', '#7a3a6a', '#4aa85a')[i % 4], .3), 18, .01) and cylindre('co_c', (-1.5 + .30 * i, D - .15, 2.04), .095, .095, .03, uni('#fff6e2', .5), 18, .004) for i in range(11)]
    _l('ce_g', 13, 1.8, (.55, .80, 1), (0, .70, .72), (180, 0, 0)); _l('ce_h', 26, 1.6, (.62, .72, 1), (0, -.3, 2.6)); _l('ce_d', 24, 1.4, (.75, .82, 1), (0, -1.5, 2.1), (58, 0, 0)); R.update(leo=(-.28, -.22, 0), karim=(.62, -.38, 0), sol=(-.5, -.55, 0), cakes=(0, .7, .66), cake0=(0, .53, .66), couvercle=(0, 1.3, 1.6)); return R


def gateau_emballe(pos, txt, cap=0, detail=True, e=1.0, coul='#cfe4ff', petit='POUR LÉO'):
    """Un gâteau rond emballé dans du film, avec son étiquette."""
    av = noms(); cylindre('ge', (0, 0, 0), .165, .165, .13, uni('#b8743a', .5), 32, .02); cylindre('ge_f', (0, 0, -.004), .172, .172, .142, uni(coul, .12, 0, .05), 32, .025) if not detail else None
    if detail: cylindre('ge_g', (0, 0, .118), .167, .160, .022, uni('#eaf6ff', .25, 0, .12), 32, .008); tuyau('ge_r', [(-.166, 0, .02), (-.166, 0, .142), (.166, 0, .142), (.166, 0, .02)], .008, uni('#e8503a', .5), 5); image('ge_e', affiche('et_' + txt, [(txt, 86, 62), (petit, 56, 142)], 420, 200, '#fffdf4', ENCRE, '#e8503a'), .235, .112, (0, -.03, .152), (0, 0, 0), emit=.25)
    o = groupe('gateau_e', av, pos, cap); o.scale = (e,) * 3; return o


def sous_table(sc):
    """Sous la grande table du samedi : la nappe comme une cabane, des chaussures noires tout autour. La caméra est basse, au sud."""
    X, Y, Z = 1.55, .95, 1.36; bo = MP.matiere('planches', '#b8743a', .5, (0, 90, 0)); boite('sol', (-6, -6, -.1), (6, 6, 0), MP.matiere('damier', None, .7, varie=.05), 0); boite('st', (-X, -Y, Z), (X, Y, Z + .06), bo, .01); [cylindre('st_p', (a * (X - .15), b * (Y - .12), 0), .05, .065, Z, bo, 18, .008) for a in (-1, 1) for b in (-1, 1)]; g = np.random.default_rng(2)
    def pan(P0, P1, nx, ny, z1=.34):
        n, k = 60, 8; V = []
        for i in range(n + 1):
            for j in range(k + 1): u, v = i / n, j / k; o = .05 * math.sin(u * 40) * v + .05 * v; V.append((P0[0] + (P1[0] - P0[0]) * u + nx * o, P0[1] + (P1[1] - P0[1]) * u + ny * o, Z + .06 - (Z + .06 - z1 - .03 * math.sin(u * 23)) * v))
        me = bpy.data.meshes.new('nap'); me.from_pydata(V, [], [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)]); me.materials.append(uni('#fff2e4', .9, 0, .10)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); NT.lier(bpy.data.objects.new('nap', me))
    pan((-X, Y), (X, Y), 0, 1); pan((-X, -Y), (-X, Y), -1, 0); pan((X, -Y), (X, Y), 1, 0)
    for i, (x, y, a) in enumerate(((-1.25, 1.42, 8), (-.45, 1.50, -6), (.42, 1.44, 10), (1.2, 1.52, -8), (-2.0, .55, 95), (-2.05, -.35, 85), (2.0, .5, -95), (2.02, -.3, -84))): souliers((x, y, 0), a, ('#22202e', '#2e2838', '#1c1c2c')[i % 3], jupe=i % 3 == 1)
    boite('st_m', (-6, 3.4, 0), (6, 3.5, 3), uni('#ffe0b8', .9), 0); _l('st_h', 80, 3, (1, .88, .66), (0, 2.6, 2.6), (-40, 0, 0)); _l('st_g', 40, 2, (1, .86, .66), (-3.2, 0, 1.6), (0, -70, 0)); _l('st_d', 40, 2, (1, .86, .66), (3.2, 0, 1.6), (0, 70, 0)); _l('st_f', 24, 1.6, (1, .82, .64), (0, -2.4, .9), (84, 0, 0)); return {'leo': (-.30, .25, .06), 'mamie': (.50, .20, .06), 'plateau': (0, 0, Z), 'arrive': (1.05, .2, 0)}


def souliers(pos, cap=0, coul='#22202e', jupe=False, genre='noir', bas='#2a2a3a'):
    """Une paire de chaussures et le bas des jambes, pointes vers -Y. genre : noir, mocassin (glands), baskets (trou), pantoufles."""
    av = noms(); c = uni(coul, .3)
    for s in (-1, 1):
        x = s * .13; boule('so', (x, -.10, .065), .12, c, (.75, 1.45, .62), 24); boite('so_s', (x - .088, -.26, 0), (x + .088, .10, .035), uni('#ffffff' if genre in ('baskets', 'pantoufles') else '#120f1c', .6), .015); boule('so_t', (x, .04, .10), .095, c, (.85, .9, .8), 20)
        if genre == 'mocassin': [cylindre('so_g', (x + d, -.17, .125), .012, .020, .05, uni('#e0a040', .5), 10, 0, (d * 6, -1, .1)) for d in (-.022, .022)]; boite('so_b', (x - .07, -.13, .128), (x + .07, -.10, .145), uni('#8a4a24', .4), .006)
        if genre == 'baskets': [boite('so_l', (x - .045, -.15 + .045 * i, .125 + .008 * i), (x + .045, -.135 + .045 * i, .142 + .008 * i), uni('#ffffff', .7), .004) for i in range(3)]; s > 0 and (boule('so_tr', (x - .01, -.262, .07), .034, uni('#1c1024', .9), (1, .4, .8), 14), boule('so_or', (x - .01, -.270, .066), .022, uni('#ffd8c0', .7), (1, .6, .9), 12))
        if genre == 'pantoufles': boule('so_po', (x, -.20, .135), .04, uni('#ffffff', .95), seg=14); cylindre('so_r', (x, .02, .115), .078, .078, .03, uni('#fff0f0', .95), 22, .01)
        if jupe: cylindre('so_j', (x, .04, .10), .048, .056, 1.2, uni('#3a3448', .8), 18)
        else: cylindre('so_p', (x, .04, .13), .088, .10, 1.2, uni(bas, .9), 20)
    return groupe('souliers', av, pos, cap)


# ---------------------------------------------------------------- ailleurs
def psy(sc):
    """Le cabinet du psychologue : deux gros fauteuils, bibliothèque, plante, boîte à mouchoirs."""
    X, D, H = 2.9, 2.6, 2.95; bo = MP.matiere('planches', '#b8743a', .45, (0, 90, 0)); g = np.random.default_rng(5); _coque(X, D, H, MP.matiere('crepi', '#9ad0c0', .8, varie=.06), MP.matiere('planches', '#c8925a', .65), '#fff2dc')
    def nord():
        _fenetre(D, -.75, .95, 1.05, 2.40, 'haut_jour', '#fff6e8', '#ff9a5a', 1.0, True, 1); boite('bi', (1.35, D - .40, 0), (2.8, D, 2.35), bo, .02); [boite('bi_v', (1.42, D - .42, z), (2.73, D - .39, z + .42), uni('#6a3a28', .9), 0) for z in (.10, .62, 1.14, 1.66)]
        for z in (.12, .64, 1.16, 1.68):
            x = 1.46
            while x < 2.60: w = g.uniform(.05, .09); h = g.uniform(.27, .37); boite('li', (x, D - .47, z), (x + w - .006, D - .41, z + h), uni(('#e8503a', '#3f7ac8', '#2f9a4a', '#ffc21e', '#8a5ad0', '#fff0dc')[g.integers(6)], .6), .004); x += w
        image('di', affiche('diplome', [('DIPLÔME', 90, 90), ('de psychologue', 56, 190)], 520, 400, '#fffaf0', ENCRE, '#c8a040'), .62, .48, (-1.75, D - .014, 1.85), (R90, 0, 0), emit=.2)
    _mur(0, nord)
    for n, (x, y, a, c) in {'fl': (-1.05, .45, 62, '#e8803a'), 'fp': (1.05, .45, -62, '#5a6ac0')}.items():
        av = noms(); m = uni(c, .85); boite('fa', (-.52, -.45, .12), (.52, .42, .48), m, .10); boite('fa_d', (-.56, .22, .30), (.56, .52, 1.42), m, .13); [boite('fa_b', (s * .52 - .13, -.46, .16), (s * .52 + .13, .40, .74), m, .10) for s in (-1, 1)]; boite('fa_c', (-.40, -.40, .46), (.40, .24, .58), uni(c, .9), .07); [cylindre('fa_p', (sx * .42, sy * .34, 0), .03, .04, .13, bo, 12) for sx in (-1, 1) for sy in (-1, 1)]; groupe(n, av, (x, y, 0), a * -1 if False else (-a if x > 0 else -a) * -1 if False else (a if x < 0 else a))
    cylindre('tb', (0, .05, 0), .05, .05, .50, bo, 16); cylindre('tb_p', (0, .05, .50), .34, .34, .04, bo, 40, .012); boite('mo', (-.12, -.02, .54), (.12, .12, .64), uni('#ff8ab0', .7), .015); boule('mo_m', (0, .05, .66), .05, uni('#ffffff', .9), (1, .5, 1.1), 14); [cylindre('tap', (0, .3, .001 + .004 * i), R, R, .006, uni(c, .95), 64) for i, (R, c) in enumerate(((1.75, '#e8803a'), (1.55, '#fff0dc'), (1.35, '#e86a7a')))]; pot('pl', (-2.45, 1.9, 0), .24, .40, ('#58ae50', '#3f8f2c', '#8fd06a'), 4, '#ffc62e'); NT.buisson('pl2', (-2.45, 1.9, .55), .55, 'ete', 3)
    _mur(90, lambda: _porte(D + .3, -1.6, -.6, 2.15, '#e8a05a')); _mur(-90, lambda: [cadre(f'ps{i}', (-.7 + 1.1 * i, X, 1.75), .7, .55, affiche(f'ps{i}', [], 560, 440, c, dessin=lambda d, w, h, c2=c2: [d.ellipse([60 + 90 * k, 80 + 30 * (k % 3), 250 + 90 * k, 260 + 30 * (k % 3)], fill=c2[k % 3]) for k in range(3)]), bois='#c8803f') for i, (c, c2) in enumerate((('#fff0dc', ('#ff8a5a', '#ffc62e', '#3f8ed0')), ('#cfe6ff', ('#8a5ad0', '#ff8ab0', '#2f9a4a'))))])
    _l('ps_h', 92, 2.3, (1, .93, .80), (0, 0, 2.85)); _l('ps_d', 78, 2.4, (1, .94, .85), (0, -2.4, 2.4), (58, 0, 0)); _l('ps_f', 40, 1.4, (.88, .95, 1), (.1, 2.4, 1.75), (88, 0, 0)); return {'leo': (-1.02, .36, .58), 'psy': (1.02, .36, .58), 'milieu': (0, -.5, 0), 'mouchoirs': (0, .05, .64)}


def sante(sc):
    """Le centre de santé : salle d'attente (chaises au nord), panneau de lettres sur pied (le O est un trou), vélo d'exercice, comptoir, porte du psy à plaque dorée, couloir à l'est."""
    X, D, H = 4.6, 3.0, 3.0; cr = uni('#fff6ee', .5); tu = uni('#4fc0b0', .5); bo = MP.matiere('planches', '#d8985a', .45, (0, 90, 0)); ch = uni('#c8d0e0', .2, .7); R = {}; _coque(X, D, H, MP.matiere('crepi', '#d4f0ea', .8, varie=.05), MP.matiere('damier', '#d8ecf4', .8, varie=.05), '#ffffff'); [_mur(c, lambda w=w, d=d: [boite('sb', (-w, d - .015, .95), (w, d, 1.12), tu, .004)]) for c, w, d in ((0, X, D), (90, D, X), (-90, D, X))]
    def nord():
        _fenetre(D, -3.9, -2.3, 1.15, 2.40, 'haut_jour', '#ffffff', '#ffb86a', 1.0, True, 1); image('sa_t', affiche('sante', [('CENTRE DE SANTÉ', 110, 80)], 1000, 160, '#4fc0b0', '#ffffff', '#ffffff'), 2.1, .336, (-.4, D - .012, 2.55), (R90, 0, 0), emit=.3); image('sa_a', affiche('pomme', [('1 POMME', 96, 90), ('PAR JOUR', 80, 520)], 480, 600, '#fff0c0', '#c8402e', '#e8503a', lambda d, w, h: (d.ellipse([110, 180, 370, 440], fill='#e8303a', outline=ENCRE, width=12), d.line([(240, 190), (262, 130)], fill='#6a4224', width=18), d.ellipse([262, 130, 340, 176], fill='#4aa85a', outline=ENCRE, width=8))), .56, .70, (-1.55, D - .012, 1.72), (R90, .02, 0), emit=.15); image('sa_b', affiche('mains', [('LAVEZ-VOUS', 74, 80), ('LES MAINS', 80, 510)], 480, 600, '#cfe6ff', '#22409a', '#3f8ed0', lambda d, w, h: [d.ellipse([x - r, y - r, x + r, y + r], fill='#ffffff', outline=ENCRE, width=8) for x, y, r in ((160, 300, 70), (300, 260, 90), (260, 380, 60), (360, 380, 46))]), .56, .70, (.55, D - .012, 1.72), (R90, -.02, 0), emit=.15)
        [siege_salle((-2.85 + .82 * i, D - .52, 0), 0, ('#4fc0b0', '#ff9a5a', '#ffc62e')[i % 3]) for i in range(5)]; R['chaises'] = [(-2.85 + .82 * i, D - .58, .56) for i in range(5)]
        R['porte_psy'] = _porte(D, 2.0, 3.05, 2.2, '#8a5ad0'); image('sa_p', affiche('plaque', [('PSYCHOLOGUE', 96, 66), ('entrez sans frapper', 44, 146)], 760, 200, '#f0c050', '#5a3a10', '#8a6420'), .62, .163, (2.52, D - .085, 1.72), (R90, 0, 0), emit=.25); R['plaque'] = (2.52, D - .09, 1.72)
    _mur(0, nord)
    def est(): _porte(X, -.6, .6, 2.25, '#4fc0b0', 'sol_jour'); boite('cpt', (-2.9, X - .8, 0), (-1.5, X - .1, 1.05), cr, .03); boite('cpt_h', (-2.95, X - .85, 1.05), (-1.45, X - .05, 1.11), bo, .015); boite('cpt_e', (-2.5, X - .55, 1.11), (-1.95, X - .50, 1.50), uni('#22202e', .4), .02); pot('cpt_f', (-1.65, X - .4, 1.11), .08, .14, ('#ff8ab0', '#ffffff', '#ffd23a'), 3, '#8a5ad0')
    _mur(-90, est)
    # panneau de lettres (mobile), à l'ouest
    av = noms(); w, h = 1.25, 1.62; r = .088; bl = uni('#fffdf6', .6, 0, .12); ox, oz = .345, .30; [boite('pa', a, b, bl, 0) for a, b in (((-w / 2, -.02, 0), (ox - r, .02, h)), ((ox + r, -.02, 0), (w / 2, .02, h)), ((ox - r, -.02, 0), (ox + r, .02, oz - r)), ((ox - r, -.02, oz + r), (ox + r, .02, h)))]
    tuyau('pa_o', [((ox) + r * 1.02 * math.cos(a), -.028, oz + r * 1.02 * math.sin(a)) for a in np.linspace(0, 6.284, 33)], .022, uni('#22202e', .5), 8); [boite('pa_c', a, b, tu, .01) for a, b in (((-w / 2 - .04, -.03, -.04), (w / 2 + .04, .03, 0)), ((-w / 2 - .04, -.03, h), (w / 2 + .04, .03, h + .04)), ((-w / 2 - .04, -.03, 0), (-w / 2, .03, h)), ((w / 2, -.03, 0), (w / 2 + .04, .03, h)))]
    for t, z, s, x in (('E', 1.32, .34, 0), ('P  T', .98, .24, 0), ('L  A  N', .66, .19, 0), ('Z  U  D', .30, .165, -.17)): p = f'{DV.TMP}/opt_{t[0]}.png'; os.makedirs(DV.TMP, exist_ok=True); DV.affiche('opt_' + t[0], [(t, 230, 130)], 260 * max(1, len(t) - (len(t) > 3) * 2), 260, '#fffdf6', '#22202e'); q = 260 * max(1, len(t) - (len(t) > 3) * 2) / 260; image('pa_t', p, s * q, s, (x, -.0235, z), (R90, 0, 0), emit=.12)
    [tuyau('pa_p', [(s * .5, 0, 0), (s * .5, 0, -.62)], .022, ch, 8) for s in (-1, 1)]; [boite('pa_r', (s * .5 - .04, -.28, -.66), (s * .5 + .04, .28, -.61), ch, .01) for s in (-1, 1)]; R['panneau'] = groupe('panneau', av, (-3.3, -.6, .66), 90); R['trou'] = (-3.3, -.6 + ox, .66 + oz)
    # vélo d'exercice
    av = noms(); ro, no = uni('#ff8a5a', .3, .1), uni('#2b2b40', .6); boite('ve', (-.62, -.24, 0), (-.50, .24, .06), no, .02); boite('ve', (.50, -.24, 0), (.62, .24, .06), no, .02); tuyau('ve_b', [(-.56, 0, .05), (.56, 0, .05)], .035, ro, 10); cylindre('ve_r', (.30, -.06, .34), .27, .27, .12, uni('#c8d0e0', .3, .5), 36, .02, (0, 1, 0)); tuyau('ve_t', [(-.10, 0, .05), (-.24, 0, .86)], .035, ro, 10); boite('ve_s', (-.42, -.15, .85), (-.08, .15, .95), no, .05); tuyau('ve_g', [(.30, 0, .30), (.42, 0, 1.16)], .035, ro, 10); tuyau('ve_h', [(.30, -.26, 1.22), (.44, -.16, 1.20), (.44, .16, 1.20), (.30, .26, 1.22)], .022, no, 8); boite('ve_e', (.42, -.12, 1.22), (.46, .12, 1.40), no, .02); image('ve_n', affiche('veloe', [('20:00', 110, 76)], 360, 150, '#1c2a3a', '#7ef0a0'), .20, .083, (.415, 0, 1.32), (R90, 0, -R90), emit=1.0); cylindre('ve_p', (.05, -.10, .34), .09, .09, .20, no, 18, .005, (0, 1, 0)); R['velo'] = groupe('velo_e', av, (1.0, -.3, 0), 180); R['selle'] = (1.24, -.3, .96)
    _l('sa_h', 120, 3.0, (1, .98, .94), (-1.6, .2, 2.92)); _l('sa_h2', 110, 3.0, (1, .98, .94), (2.0, .2, 2.92)); _l('sa_d', 100, 3.0, (1, .96, .92), (0, -2.8, 2.5), (58, 0, 0)); _l('sa_f', 36, 1.4, (.88, .95, 1), (-3.1, 2.7, 1.8), (88, 0, 0))
    R.update(derriere=(-3.85, -.25, 0), mamie_lit=(-1.0, -.45, 0), maman_lit=(-2.75, -1.45, 0), couloir=(3.5, -1.0, 0), couloir2=(2.4, -1.0, 0), sortie=(4.0, .0, 0), milieu=(.0, 1.0, 0), oeil=(-1.7, -1.2, 0), chaise_o=(-1.7, -1.2, .5), carreau=(2.95, -1.35, 0)); return R


def siege_salle(pos, cap=0, coul='#4fc0b0'):
    av = noms(); m = uni(coul, .5); fe = uni('#c8d0e0', .25, .7); boite('sg', (-.30, -.30, .50), (.30, .26, .56), m, .025); boite('sg_d', (-.30, .24, .60), (.30, .30, 1.10), m, .025); [tuyau('sg_p', [(s * .25, -.24, 0), (s * .25, -.22, .50), (s * .25, .22, .52), (s * .25, .27, 1.0)], .018, fe, 8) for s in (-1, 1)]; [tuyau('sg_q', [(s * .25, .24, 0), (s * .25, .20, .5)], .018, fe, 8) for s in (-1, 1)]; return groupe('siege_s', av, pos, cap)


def hopital(sc):
    """La chambre d'hôpital : deux lits côte à côte, tête au nord ; Maman entre les deux ; grande fenêtre à l'est."""
    X, D, H = 3.0, 2.5, 3.0; bl = uni('#ffffff', .8); fe = uni('#c8d8e8', .25, .5); R = {}; _coque(X, D, H, MP.matiere('crepi', '#cfe8f8', .8, varie=.05), MP.matiere('damier', '#e4f0f4', .8, varie=.04), '#ffffff'); _mur(-90, lambda: _fenetre(X, -1.0, 1.0, 1.0, 2.5, 'haut_jour', '#ffffff', '#ffd98a', 1.15, True, 1))
    for n, x, c in (('g', -1.35, '#8fd0c8'), ('d', 1.05, '#ffc8a8')):
        boite('lh', (x - .60, .15, .42), (x + .60, 2.35, .55), fe, .02); boite('lh_m', (x - .56, .20, .55), (x + .56, 2.3, .70), bl, .05); boite('lh_t', (x - .62, 2.32, .20), (x + .62, 2.42, 1.42), uni('#d8985a', .5), .04); boite('lh_p', (x - .62, .08, .20), (x + .62, .16, .98), uni('#d8985a', .5), .04); boite('lh_o', (x - .46, 2.0, .72), (x + .46, 2.30, 1.42), bl, .10); [cylindre('lh_r', (x + a * .52, y, 0), .05, .05, .20, uni('#2b2b40', .6), 14) for a in (-1, 1) for y in (.3, 2.2)]; [tuyau('lh_b', [(x + a * .64, .6, .72), (x + a * .64, .6, .92), (x + a * .64, 1.3, .92), (x + a * .64, 1.3, .72)], .016, fe, 8) for a in (-1, 1)]
        nn, k = 24, 14; V = []
        for i in range(nn + 1):
            for j in range(k + 1): u, v = i / nn, j / k; b = min(1, 6 * v, 6 * (1 - v)); jam = .17 * math.exp(-((v - .32) / .13) ** 2) + .17 * math.exp(-((v - .68) / .13) ** 2); V.append((x - .64 + 1.28 * v, .14 + 1.52 * u, .52 + (.24 + jam * min(1, 3 * u + .2) * .8) * b + .012 * math.sin(u * 19 + v * 7)))
        me = bpy.data.meshes.new('drap_h'); me.from_pydata(V, [], [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(nn) for j in range(k)]); me.materials.append(uni(c, .9)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); NT.lier(bpy.data.objects.new('drap_h', me)); R['lit_' + n] = (x, 1.78, .72)
    boite('tn', (-.42, 1.75, 0), (.12, 2.3, .74), uni('#ffffff', .5), .03); boite('tn_t', (-.36, 1.73, .42), (.06, 1.76, .64), uni('#8fd0c8', .5), .012); cylindre('mt', (-.15, 1.95, .745), .055, .055, .02, uni('#ffd23a', .25, .7), 28, .004); cylindre('mt_v', (-.15, 1.95, .762), .044, .044, .006, uni('#fffaf0', .4), 28); [boite('mt_b', (-.15 - .022, 1.95 + a, .744), (-.15 + .022, 1.95 + a + .13, .752), uni('#c8566a', .6), .003) for a in (-.18, .05)]; R['montre'] = (-.15, 1.95, .77); cylindre('vv', (.02, 2.12, .74), .035, .045, .12, uni('#d8f0ff', .1), 20)
    siege_salle((-.15, .95, 0), 0, '#4fc0b0'); image('hp_a', affiche('repos', [('REPOS', 130, 90), ('OBLIGATOIRE', 84, 200)], 620, 290, '#fff6e2', '#2f8a80', '#4fc0b0'), .85, .40, (-.15, D - .012, 2.25), (R90, 0, 0), emit=.2); _mur(90, lambda: _porte(X, -1.4, -.3, 2.25, '#4fc0b0'))
    for x in (-2.35, 2.0): tuyau('pf', [(x, 2.2, 0), (x, 2.2, 2.05), (x + .18, 2.2, 2.1)], .016, fe, 8); boite('pf_s', (x + .10, 2.16, 1.62), (x + .28, 2.22, 1.98), uni('#d8f4ff', .15, 0, .1), .03)
    _l('ho_h', 105, 2.8, (1, .98, .95), (0, .2, 2.92)); _l('ho_d', 82, 2.6, (1, .96, .92), (0, -2.3, 2.5), (58, 0, 0)); _l('ho_f', 46, 1.4, (1, .92, .75), (2.8, 0, 1.8), (0, 85, 0)); R.update(maman=(-.15, .88, .56), fenetre=(2.35, -.5, 0), pompier=(-.15, -.75, 0), devant=(1.0, -.9, 0)); return R


def plage(sc):
    """Une petite plage grise de fin d'hiver : digue, mer, mouettes, la voiture verte garée face à la mer."""
    boite('sa', (-60, -30, -.2), (60, 5.5, 0), MP.matiere('terre', '#f0d8a0', .4), 0); boite('sm', (-60, 5.2, -.25), (60, 7.5, -.02), MP.matiere('terre', '#d8b888', .4), 0); boite('me', (-200, 7, -.3), (200, 300, -.06), uni('#5aa8c8', .15, .1), 0); r = np.random.default_rng(3)
    for k in range(9): y = 7.2 + 1.5 * k ** 1.35; P = [(x, y + .25 * math.sin(x * .9 + k * 2), -.03) for x in np.linspace(-26, 26, 90)]; tuyau('va', P, .05 + .015 * k, uni('#ffffff', .6), 6)
    for i in range(16): boule('ga', (r.uniform(-7, 7), r.uniform(1.5, 5), .0), r.uniform(.05, .13), uni(('#b8b0c8', '#d8c8b8', '#8a94a8')[i % 3], .7), (1.2, 1, .6), 14)
    for x in np.arange(-24, 25, 2.2): cylindre('pi', (x, -6.4, 0), .07, .07, 1.0, uni('#ffffff', .5), 12); tuyau('pi_c', [(x, -6.4, .85), (x + 1.1, -6.4, .70), (x + 2.2, -6.4, .85)], .02, uni('#e8dcc8', .8), 6)
    for i, x in enumerate((-9, -6.6, -4.2, 6.5, 8.9)): c = ('#e8503a', '#3f8ed0', '#ffc62e', '#4aa85a', '#ff8ab0')[i]; boite('cb', (x, -.5, 0), (x + 1.9, 1.3, 2.1), MP.matiere('planches', c, .5), .02); quad('cb_t', [(x - .15, -.7, 2.05), (x + .95, -.7, 2.9), (x + .95, 1.5, 2.9), (x - .15, 1.5, 2.05)], uni('#fff6e2', .7)); quad('cb_t', [(x + 2.05, -.7, 2.05), (x + 2.05, 1.5, 2.05), (x + .95, 1.5, 2.9), (x + .95, -.7, 2.9)], uni('#fff6e2', .7)); quad('cb_f', [(x, -.5, 2.1), (x + 1.9, -.5, 2.1), (x + .95, -.5, 2.85)], MP.matiere('planches', c, .5)); boite('cb_p', (x + .5, -.54, 0), (x + 1.4, -.49, 1.8), MP.matiere('planches', '#e8d0b0', .5), .01)
    v, q = verte((2.6, .4, 0), 65); b0 = noms(); [boite('bn', (-.95, -.22 + .15 * i, .46), (.95, -.10 + .15 * i, .50), MP.matiere('planches', '#d8985a', .5, (0, 90, 0)), .012) for i in range(3)]; [boite('bn_d', (-.95, -.30, .66 + .16 * i), (.95, -.26, .78 + .16 * i), MP.matiere('planches', '#d8985a', .5, (0, 90, 0)), .012) for i in range(2)]; [tuyau('bn_p', [(x, .2, 0), (x, .18, .46), (x, -.22, .48), (x, -.30, .98)], .02, uni('#2f4a5a', .4), 6) for x in (-.8, .8)]; groupe('banc', b0, (-1.2, 1.2, 0), 0); return {**q, 'v': v, 'leo': (-1.62, 1.22, .52), 'mamie': (-.80, 1.22, .52), 'eau': (-1.0, 4.4, 0), 'eau2': (.0, 4.5, 0)}


def parking(sc):
    """Devant le centre de santé : places peintes, deux voitures, la façade claire et son enseigne au nord."""
    boite('sol', (-60, -40, -.1), (60, 5.2, 0), MP.matiere('dalles', '#a8a4b4', .35), 0); boite('tr', (-60, 5.0, 0), (60, 9.0, .14), MP.matiere('dalles', '#ecd4ac', .75), .02); boite('he', (-60, 9, -.1), (60, 90, .02), MP.matiere('herbe', '#86c04a', .5), 0); [boite('li', (-9.0 + 3.0 * i, .2, 0), (-8.88 + 3.0 * i, 4.6, .006), uni('#fff6e8', .8), 0) for i in range(8)]
    boite('ce', (-7.5, 9.0, 0), (7.5, 14, 4.6), MP.matiere('crepi', '#e4f6f0', .9, varie=.05), 0); boite('ce_t', (-7.9, 8.6, 4.6), (7.9, 14.4, 4.95), uni('#4fc0b0', .5), .04); image('ce_e', affiche('sante2', [('CENTRE DE SANTÉ', 120, 90)], 1100, 180, '#4fc0b0', '#ffffff', '#ffffff'), 5.4, .884, (0, 8.95, 3.75), (R90, 0, 0), emit=.35); [boite('ce_v', (x, 8.94, 1.1), (x + 1.9, 9, 2.7), uni('#a8dcf4', .1, 0, .3), .01) for x in (-6.6, -4.0, 2.2, 4.7)]; boite('ce_p', (-1.1, 8.92, .14), (1.1, 9, 2.7), uni('#3f8a9a', .2, .2), .02); boite('ce_p2', (-.03, 8.9, .14), (.03, 8.95, 2.7), uni('#ffffff', .5), .005)
    VE.voiture((-4.4, 2.5, 0), 90, 'ville', 'a').o.scale = (1.15,) * 3; VE.voiture((4.7, 2.5, 0), 90, 'maire', 'b').o.scale = (1.15,) * 3; [NT.arbre(f'pa{i}', (x, 7.4, .1), h, 'ete', i + 3) for i, (x, h) in enumerate(((-9.5, 4.8), (9.6, 5.0), (-14, 5.4), (14.5, 5.2)))]; [NT.buisson(f'pb{i}', (x, 7.9, .1), .5, 'ete', i + 2, ('#ff8ab0', '#ffffff', '#ffd23a'), .5) for i, x in enumerate((-5.4, -3.0, 3.1, 5.6))]; NT.collines(y=(45, 110), large=130, haut=13, graine=4, pal=('#3f8f2c', '#7cc044')); return {'papa': (.62, .55, 0), 'maman': (-.62, .55, 0), 'leo': (0, .10, 0)}


def entree(sc):
    """L'entrée chez les parents de Léo : papier bleu, porte, petit meuble du téléphone."""
    X, D, H = 2.1, 1.9, 2.8; bo = MP.matiere('planches', '#c8803f', .5, (0, 90, 0)); _coque(X, D, H, uni('#a8c8e8', .9), MP.matiere('planches', '#d09a5c', .65), '#fff2dc'); _mur(0, lambda: [_porte(D, -1.7, -.7, 2.15, '#fff0dc')] + [boite('pt', (.5, D - .05, 1.55), (1.9, D, 1.65), bo, .01)] + [cylindre('pt_c', (.65 + .36 * i, D - .10, 1.60), .02, .02, .10, uni('#ffd23a', .3, .6), 10, 0, (0, -1, .3)) for i in range(4)] + [cylindre('pt_m', (1.01, D - .16, .75), .20, .09, .82, uni('#3f8ed0', .9), 20, .03), cylindre('pt_n', (1.73, D - .16, 1.05), .13, .06, .52, uni('#ff8a2a', .9), 20, .03)])
    boite('me', (-.45, D - .45, 0), (.25, D - .04, .80), bo, .02); boule('me_l', (-.25, D - .24, 1.06), .12, uni('#fff0c0', .4, 0, 1.2), seg=20); cylindre('me_p', (-.25, D - .24, .80), .06, .03, .18, uni('#8a5ad0', .5), 20); [cylindre('tap', (0, 0, .001 + .003 * i), R, R, .005, uni(c, .95), 60) for i, (R, c) in enumerate(((1.25, '#5a6ac0'), (1.05, '#fff0dc'), (.9, '#7a8ad8')))]
    _l('en_h', 58, 1.8, (.92, .92, 1), (0, 0, 2.7)); _l('en_d', 50, 2.0, (1, .92, .85), (0, -1.8, 2.2), (60, 0, 0)); return {'sol': (.05, .25, 0), 'porte': (-1.2, 1.4, 0)}


def bus_dedans(sc, fps, duree, arret=None):
    """Dans le bus : Léo assis contre la grande vitre (au nord), la maison de Mamie qui passe derrière (image vues/maison_mamie.jpg)."""
    X, D, H = 2.4, 1.1, 2.5; ve, cr = uni('#3fa87a', .4), uni('#fff6e2', .5); boite('sol', (-X, -2, -.1), (X, D, 0), uni('#5a5a78', .9), 0); boite('bp', (-X, -2, H), (X, D, H + .1), cr, 0); boite('b1', (-X, D, 0), (X, D + .08, 1.12), ve, 0); boite('b2', (-X, D, 2.18), (X, D + .08, H), cr, 0); [boite('b3', (x - .07, D - .03, 1.05), (x + .07, D + .08, 2.25), cr, .02) for x in (-2.0, -.05 + 1.45, 2.35)]; boite('b4', (-X, D - .05, 1.08), (X, D + .02, 1.16), uni('#2b2b40', .5), .02); tuyau('br', [(-X, .1, 2.2), (X, .1, 2.2)], .025, uni('#ffd23a', .3, .5), 10); [tuyau('bpo', [(x, .1, 2.2), (x, .1, 1.95)], .012, uni('#2b2b40', .5), 6) for x in (-1.4, -.6, .3, 1.2)]
    for x in (-1.5, -.45, .75): c = uni('#5a6ac0', .9); boite('bs', (x - .30, .15, .42), (x + .30, 1.0, .60), c, .06); boite('bs_d', (x - .42, .15, .50), (x - .26, 1.0, 1.42), c, .06)
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exemples', 'mamie', 'vues', 'maison_mamie.jpg'); o = image('bv', p, 9.6, 5.4, (0, D + 3.0, 1.9), (R90, 0, 0), emit=1.0); VI._vue(o)
    for f, x in ((1, 5.2), (int(duree * fps) + 2, -4.6)): o.location.x = x; o.keyframe_insert('location', frame=f)
    FX._lineaire(o); _l('bu_h', 60, 1.6, (1, .95, .86), (0, -.2, 2.4)); _l('bu_d', 60, 2.0, (1, .95, .88), (0, -1.9, 1.9), (68, 0, 0)); _l('bu_f', 40, 1.6, (.9, .96, 1), (0, 1.05, 1.8), (90, 0, 0)); return {'leo': (-.45, .52, .60), 'vitre': (.4, 1.1, 1.6), 'vue': o}


VUES = {'dehors': [((1.6, -11.5, 2.3), (.4, 0, 2.2), 24), ((-1.6, -4.0, 1.9), (-1.9, .3, 1.95), 30), ((.2, -.9, 1.9), (1.3, -8, 1.6), 24)], 'toit_gerard': [((1.6, -3.4, 2.2), (0, 0, 1.5), 28)], 'couloir': [((-.55, -2.0, 1.6), (.5, 2.0, 1.4), 20), ((.4, 2.7, 1.7), (-.6, -2.4, 1.1), 22)], 'garage': [((3.6, -2.6, 1.8), (-.2, .4, 1.0), 24), ((3.9, 0, 1.45), (0, 0, 1.2), 30)], 'roule': [((5.4, -4.6, 1.9), (0, -1.6, 1.1), 26), ((4.4, -1.6, 1.6), (0, -1.6, 1.3), 30)], 'cellier': [((-.6, -1.5, 1.9), (0, .8, .8), 24)], 'sous_table': [((0, -2.6, .62), (0, .6, .5), 28)], 'psy': [((.2, -2.4, 1.6), (0, 1.2, 1.1), 24)], 'sante': [((.4, -2.8, 1.7), (-.3, 2.4, 1.2), 22), ((1.0, -.5, 1.5), (-3.6, -.4, 1.2), 26)], 'hopital': [((.3, -2.3, 1.9), (-.1, 1.4, 1.0), 23)], 'plage': [((-2.6, -4.6, 1.9), (0, 4, 1.1), 26)], 'parking': [((.6, -3.6, 1.6), (0, 4, 1.9), 26)], 'entree': [((.3, -1.8, 1.4), (0, 1, 1.0), 24)], 'bus_dedans': [((.4, -1.8, 1.5), (-.3, 1.2, 1.4), 28)]}
if __name__ == '__main__':
    import sys, time
    from decor_defauts_lieux import _rendre
    q, out = sys.argv[1:3]; pct = int(sys.argv[3]) if len(sys.argv) > 3 else 35; h = sys.argv[4] if len(sys.argv) > 4 else 'jour'; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; t = time.time(); ext = q in ('dehors', 'toit_gerard', 'roule', 'plage', 'parking')
    A = dict(dehors=(h,), roule=(24, [(0, 0), (4, 20)], h), bus_dedans=(24, 1)).get(q, ()); K = dict(dehors=dict(garage=90, voiture=True, casq=True), couloir=dict(cartons_=int(h == 'cartons') * 2, heure='nuit' if h == 'nuit' else 'jour')).get(q, {}); globals()[q](sc, *A, **K); DV.lumiere(sc, h) if ext else VI.lumiere(sc, 'soir' if h == 'nuit' else 'jour'); print('décor', round(time.time() - t, 1), 's', len(bpy.data.objects), 'objets', flush=True); V = VUES[q]
    if len(sys.argv) > 5: V = [V[int(i)] for i in sys.argv[5].split(',')]
    sc.frame_set(12); _rendre(sc, V, out, f'{q}_{h}_', pct)
