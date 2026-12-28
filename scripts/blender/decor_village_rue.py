"""Extérieurs du village de Valbrume hors de la place, façon TOI (28/12) : la rue aux boîtes aux lettres, la nuit du feu, le parking, la route, la cabine du camion.

    import decor_village_rue as VR
    P = VR.rue(sc, meubles=False) ; VR.feu(sc, fps, duree) ; VR.parking(sc, 'jour' | 'soir') ; VR.route(sc) ; VR.cabine(sc, fps, duree) ; VR.entrees(sc)
rue : la rue monte vers +Y ; on commence en bas (y = -14, la mairie au loin derrière), la maison de madame Rose est tout en haut (y = 24).
Lumière : DV.lumiere(sc, 'jour' | 'soir' | 'nuit') pour les extérieurs, VI.lumiere(sc) pour entrees, VR.lumiere_cabine(sc) pour la cabine.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import decor_fac as FAC
import decor_maison_campagne as DM
import decor_vehicules as VE
import decor_village as DV
import decor_village_interieurs as VI
import matieres_peintes as MP
import nature_toi as NT
from decor_hall_gare import image
from decor_maison_campagne import boite, cylindre, toit, tuyau, uni
from decor_salon_noel import boule
from decor_village import affiche, comble, fenetre, groupe, noms, quad

R90 = math.pi / 2; ENCRE = '#2b2470'; _l = FAC._lampe
MURS = ('#ffe0a0', '#f4b896', 'pierre', '#f0c0a8', '#ffe6b8', '#cfe0c0', '#e8cda0', '#f7cdb0'); BOIS = ('#b8482e', '#2f62c4', '#4a8a4a', '#8a4a9a', '#3f8f86', '#c8792e')


def maison(k, x0, w, h, pos, cap, ouverte=0, porte=None, i_ombre=None):
    """Maison de village à deux niveaux construite face à -Y puis posée (pos) et tournée (cap). ouverte = angle de la porte. Rend (groupe, porte)."""
    av = noms(); c, bois = MURS[k % 8], porte or BOIS[k % 6]; m = MP.matiere('pierre', '#e8cda0', .75) if c == 'pierre' else MP.matiere('crepi', c, .9, varie=.08); x1 = x0 + w; cl = MP.matiere('crepi', '#f3dcae', .6)
    boite('ms_m', (x0, 0, 0), (x1, 5.7, h), m, 0); DM.blocs('ms_s', x0, x1, -.07, .02, 0, .36, MP.matiere('pierre', '#e8cda0', .75), (.45, .8), k + 1, .02); boite('ms_c', (x0, -.10, 2.72), (x1, .02, 2.86), cl, .02)
    toit(f'ms_t{k}', x0 - .08, x1 + .08, -.42, h - .02, 2.9, h + 1.8, 60 + k, DV.TUILES[k % 3]); comble('ms_co', x0, x1, -.42, h - .02, 2.9, h + 1.8, m, DV.TUILES[k % 3][0]); a = x0 + (1.0 if k % 2 else w - 1.0); boite('ms_ch', (a - .3, 1.7, h + .7), (a + .3, 2.25, h + 2.6), MP.matiere('moellons', '#d8a888', .5), .03); [cylindre('ms_mi', (a + s * .14, 1.98, h + 2.6), .09, .07, .25, uni('#c8623a', .8), 12) for s in (-1, 1)]
    p0 = x0 + (w - 1.75 if k % 2 else .75); [boite('ms_se', (p0 - .15 - .12 * j, -.38 - .22 * j, 0), (p0 + 1.15 + .12 * j, .02, .24 - .12 * j), cl, .025) for j in range(2)]
    av2 = noms(); po = VI._porte(0, p0, p0 + 1.0, 2.12, bois, ouverte=ouverte, cadre='#fff0d0'); pp = [o for o in bpy.data.objects if o.name not in av2 and o.parent is None]
    for o in pp: o.location.z += .24
    boite('ms_au', (p0 - .22, -.62, 2.58), (p0 + 1.22, .02, 2.66), MP.matiere('planches', bois, .5, (0, 90, 0)), .02); image(f'ms_n{k}', affiche(f'num{k}', [(str(2 * k + 3), 110, 78)], 200, 150, '#22409a', '#ffffff', '#ffffff'), .22, .165, (p0 + 1.32 if not k % 2 else p0 - .32, -.03, 1.95), (R90, 0, 0), emit=.2)
    L = [x for x in np.arange(x0 + .75, x1 - .8, 1.95)]
    for x in L:
        if abs(x + .4 - p0 - .5) > 1.05: fenetre(x, x + .85, 1.05, 2.15, 0, bois, True, False, k * 7 + int(x * 3) % 5)
        fenetre(x, x + .85, 3.45, 4.60, 0, bois, (k + int(x)) % 2 == 0, False, k * 5 + int(x * 5) % 7)
    g = groupe(f'maison{k}', av, pos, cap); return g, po


def boite_lettres(k, pos, cap=0):
    """Boîte aux lettres sur pied, chacune sa couleur, drapeau levé, numéro."""
    av = noms(); c = uni(('#e8503a', '#ffc62e', '#3f8ed0', '#4aa85a', '#b06aff', '#ff8a5a', '#3fb0a8')[k % 7], .4); bo = MP.matiere('planches', '#a8602e', .5); boite('bx_p', (-.045, -.045, 0), (.045, .045, 1.02), bo, .01); boite('bx', (-.15, -.24, 1.02), (.15, .20, 1.24), c, .03); t = cylindre('bx_t', (0, -.24, 1.24), .15, .15, .44, c, 28, .012, (0, 1, 0)); boite('bx_f', (-.10, -.252, 1.17), (.10, -.238, 1.20), uni(ENCRE, .5), .003); boite('bx_d', (.15, -.10, 1.20), (.17, -.07, 1.46), uni('#e8303a', .4), .004); boite('bx_d2', (.15, -.10, 1.38), (.17, .05, 1.47), uni('#e8303a', .4), .004); boite('bx_l', (-.07, -.20, 1.375), (.07, -.02, 1.43), uni('#ffffff', .8), .004) if k % 3 == 0 else None; return groupe(f'boite{k}', av, pos, cap)


def _barriere(x0, y0, x1, y1, h=.85, c='#fff6e8', pas=.17):
    a, b = Vector((x0, y0)), Vector((x1, y1)); L = (b - a).length; d = (b - a) / L; av = noms(); m = uni(c, .7); [boite('br', (u - .05, -.02, 0), (u + .05, .02, h), m, .012) for u in np.arange(.08, L, pas)]; [boite('br_t', (0, .015, z), (L, .05, z + .07), m, .008) for z in (h * .28, h * .70)]; return groupe('barriere', av, (x0, y0, 0), math.degrees(math.atan2(d.y, d.x)))


def rue(sc, meubles=False, portes=(0, 0), nuit=False):
    """La rue en montée. portes = ouverture (degrés) de la première maison à gauche et de celle de Rose. meubles=True : télé, canapé, vélo d'enfant sortis sur les trottoirs."""
    av0 = noms(); pave = MP.matiere('moellons', '#cbb49a', .6); dal = MP.matiere('dalles', '#ecd4ac', .75); bord = MP.matiere('crepi', '#fff0d0', .5); boite('ru', (-2.75, -20, -.12), (2.75, 25, 0), pave, 0); [boite('ru_t', (a, -20, -.02), (b, 25, .10), dal, .015) for a, b in ((-4.6, -2.75), (2.75, 4.6))]; [boite('ru_b', (a, -20, -.02), (b, 25, .115), bord, .012) for a, b in ((-2.85, -2.70), (2.70, 2.85))]; boite('ru_g', (-60, -20, -.3), (60, 70, -.13), MP.matiere('herbe', '#8fbf50', .5), 0)
    p1 = p2 = None
    for k, (y, w, h) in enumerate(((-17.4, 5.2, 5.7), (-11.8, 5.6, 6.4), (5.2, 5.4, 5.9), (11.0, 5.4, 6.6), (16.8, 5.4, 5.6))): g, p = maison(k, -w / 2, w, h, (-4.62, y + w / 2, .10), 90, portes[0] if k == 1 else 0); p1 = p if k == 1 else p1
    for k, (y, w, h) in enumerate(((-17.6, 5.4, 6.3), (-11.8, 5.4, 5.6), (-6.0, 5.2, 6.6), (12.4, 5.2, 5.8), (18.0, 5.0, 6.2))): maison(k + 5, -w / 2, w, h, (4.62, y + w / 2, .10), -90)
    # jardin de Brutus, entre deux maisons à gauche
    boite('jb', (-11.5, -6.0, -.02), (-4.6, 5.0, .10), MP.matiere('herbe', '#7cc048', .4), 0); _barriere(-4.68, -5.9, -4.68, -1.9); _barriere(-4.68, -.7, -4.68, 5.0); boite('jb_m', (-11.6, -6, 0), (-11.4, 5, 1.5), MP.matiere('moellons', '#e0c098', .7), .03); r = uni('#e8503a', .6); bo = MP.matiere('planches', '#d8985a', .5); boite('ni', (-8.9, .6, .10), (-7.5, 2.2, 1.15), bo, .02); cylindre('ni_p', (-7.49, 1.4, .62), .36, .36, .012, uni('#2b2030', .9), 32, 0, (1, 0, 0)); boite('ni_p2', (-7.51, 1.04, .12), (-7.478, 1.76, .62), uni('#2b2030', .9), 0); [quad('ni_t', P, r) for P in ([(-9.05, .45, 1.10), (-7.3, .45, 1.10), (-7.3, 1.4, 1.78), (-9.05, 1.4, 1.78)], [(-9.05, 2.35, 1.10), (-7.3, 2.35, 1.10), (-7.3, 1.4, 1.78), (-9.05, 1.4, 1.78)])]; quad('ni_f', [(-7.5, .6, 1.15), (-7.5, 2.2, 1.15), (-7.5, 1.4, 1.72)], bo); image('ni_n', affiche('brutus', [('BRUTUS', 110, 74)], 480, 150, '#fff6e2', '#c8402e', '#c8402e'), .62, .194, (-7.47, 1.4, 1.22), (R90, 0, R90), emit=.2); boite('gam', (-7.2, 2.5, .10), (-6.8, 2.9, .22), r, .03); image('gare', affiche('chien', [('CHIEN', 120, 90), ('MÉCHANT', 120, 215)], 560, 300, '#ffd23a', '#2b2030', '#2b2030'), .62, .332, (-4.60, 1.2, .62), (R90, 0, R90), emit=.2); NT.arbre('jb_a', (-9.6, -3.6, .1), 4.8, 'automne', 3); [NT.buisson(f'jb_b{i}', (-10.8, -4.5 + 2.4 * i, .1), .55, 'ete', i + 2, ('#ff8a5a', '#ffd23a', '#ffffff'), .25) for i in range(4)]
    # l'école à droite : cour, préau, but
    boite('ec_c', (4.6, -.6, -.02), (15.5, 12.2, .10), uni('#c8b8a8', .9), 0); mu = MP.matiere('moellons', '#e0c098', .7); [boite('ec_m', a, b, mu, .02) for a, b in (((4.6, -.6, 0), (4.85, 3.2, .75)), ((4.6, 8.0, 0), (4.85, 12.2, .75)), ((4.6, 12.0, 0), (15.5, 12.25, 1.6)), ((4.6, -.8, 0), (15.5, -.55, 1.6)))]; [boite('ec_p', (4.5, y - .22, 0), (4.95, y + .22, 1.95), MP.matiere('pierre', '#f0d8ac', .6), .03) for y in (3.4, 7.8)]; tuyau('ec_a', [(4.72, 3.4 + 4.4 * u, 1.95 + .75 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 19)], .05, uni('#2f62c4', .4), 10); image('ec_e', affiche('ecole', [('ÉCOLE', 170, 110)], 900, 220, '#2f62c4', '#ffffff', '#ffd23a'), 2.2, .54, (4.68, 5.6, 2.32), (R90, 0, -R90), emit=.3)
    boite('ec_b', (15.2, -.4, 0), (18.5, 12.0, 4.4), MP.matiere('crepi', '#ffe0a0', .9, varie=.08), 0); [(boite('ec_f', (15.14, y, 1.1), (15.21, y + 1.5, 2.8), uni('#a8dcf4', .2, 0, .3), .01), boite('ec_fc', (15.10, y - .08, 1.0), (15.22, y + 1.58, 1.1), bord, .01), boite('ec_fm', (15.12, y + .72, 1.1), (15.20, y + .78, 2.8), uni('#ffffff', .5), .004)) for y in (.6, 2.8, 7.4, 9.6)]; boite('ec_po', (15.12, 5.0, 0), (15.21, 6.4, 2.5), uni('#e8503a', .5), .01); quad('ec_to', [(14.8, -.6, 4.35), (14.8, 12.2, 4.35), (18.6, 12.2, 6.4), (18.6, -.6, 6.4)], uni('#c4684a', .85))
    bl = uni('#ffffff', .4); [cylindre('bu_p', (13.2, y, .1), .05, .05, 1.75, bl, 14) for y in (4.2, 7.0)]; tuyau('bu_t', [(13.2, 4.2, 1.85), (13.2, 7.0, 1.85)], .05, bl, 12); [tuyau('bu_f', [(13.2, 4.2 + .28 * i, 1.85), (14.1, 4.2 + .28 * i, .12)], .008, bl, 4) for i in range(11)]; [tuyau('bu_f', [(13.2 + .9 * j / 6, 4.2, 1.85 - 1.73 * j / 6), (13.2 + .9 * j / 6, 7.0, 1.85 - 1.73 * j / 6)], .008, bl, 4) for j in range(7)]; [boite('li', (a, b, .101), (c, d, .106), bl, 0) for a, b, c, d in ((13.12, 1.5, 13.2, 9.8), (10.4, 3.2, 13.2, 3.28), (10.4, 7.9, 13.2, 7.98), (10.4, 3.2, 10.48, 7.98))]; NT.arbre('ec_ar', (13.8, 10.6, .1), 5.2, 'automne', 6); [boule('ec_g', (15.1, .2 + .5 * i, 3.55 - .22 * abs(math.sin(i * math.pi / 6))), .10, uni(('#ff5a6e', '#ffc62e', '#4fb4ff', '#7ed957')[i % 4], .6), seg=12) for i in range(24)]; [boite('ec_d', (15.09, y0 + .12 + .45 * j, 1.5), (15.13, y0 + .45 + .45 * j, 1.95), uni(('#ffd23a', '#ff8ab0', '#8fd0ff')[j], .8), .004) for y0 in (.6, 2.8, 7.4, 9.6) for j in range(3)]; [boite('ec_bq', (14.4, y, .1), (14.8, y + 1.6, .52), MP.matiere('planches', '#d8985a', .5, (0, 90, 0)), .02) for y in (1.2, 8.4)]; boite('mar', (6.4, 9.0, .101), (7.2, 11.4, .106), uni('#ff8ab0', .8), 0)
    # boîtes aux lettres, pots, lampadaires
    for i, y in enumerate((-16, -13.2, -9.2, -6.6, 6.0, 8.6, 11.8, 14.6, 17.6, 20.4)): boite_lettres(i, (-3.05, y, .10), -90)
    for i, y in enumerate((-15.2, -11.0, -8.0, -4.6, -1.6, 13.2, 16.0, 19.0, 21.6)): boite_lettres(i + 3, (3.05, y, .10), 90)
    for i, (x, y) in enumerate(((-4.2, -14.6), (4.2, -9.6), (-4.2, 8.0), (4.2, 14.8), (-4.2, 13.6), (4.2, 20.2))): DM.pot(f'rp{i}', (x, y, .10), .24, .34, (('#ff5a3a', '#ffb02e', '#e8402e'), ('#c86ae0', '#ffffff', '#a04ac0'))[i % 2], i + 1)
    # la maison de Rose, en travers tout en haut ; murets, rosiers
    g, p2 = maison(2, -3.2, 6.4, 5.4, (0, 25.0, -.02), 0, portes[1], '#3f8ed0'); [NT.buisson(f'ro{i}', (x, 24.2, .1), .55, 'ete', i + 1, ('#e8407a', '#ff8ab0', '#ffffff'), .5) for i, x in enumerate((-2.9, -1.2, 2.6))]; [NT.arbre(f'rh{i}', (x, y, 0), h, s, i + 2) for i, (x, y, h, s) in enumerate(((-7.2, 27.5, 6.5, 'automne'), (7.4, 27.0, 6.8, 'ete'), (12.5, 22.5, 6.0, 'automne'), (-10.2, 23.0, 5.6, 'automne')))]
    # le bas de la rue : la place et la mairie en contrebas, puis les collines d'automne
    DV.souder(av0, garder=('boite', 'porte', 'maison')); av = noms(); DV._mairie(sc, nuit, ((0, '10:00'),), 24); groupe('mairie_loin', av, (-.7, -29.0, -3.6), 180); boite('bas', (-30, -70, -3.8), (30, -20, -3.6), pave, 0); boite('bas_m', (-6, -20.2, -3.7), (6, -20, .0), mu, 0)
    for s in (-1, 1): [maison(20 + i + (s > 0) * 3, -2.6, 5.2, 5.8 + .4 * i, (s * (9.0 + 6.0 * i), -38 + 0 * i, -3.6), 180) for i in range(2)]
    NT.collines(y=(60, 120), large=150, haut=17, graine=4, pal=('#a8702a', '#e0a040')); o = NT.collines(y=(75, 130), large=150, haut=14, graine=7, pal=('#a8702a', '#e0a040'))[0]; o.rotation_euler.z = math.pi
    if meubles:
        av = noms(); boite('ca', (-.95, -.42, .12), (.95, .42, .45), uni('#e8803a', .9), .08); boite('ca_d', (-.95, .22, .40), (.95, .46, .98), uni('#e8803a', .9), .09); [boite('ca_b', (s * .92 - .12, -.42, .35), (s * .92 + .12, .42, .68), uni('#c8662a', .9), .07) for s in (-1, 1)]; [boule('ca_c', (s * .45, .08, .58), .22, uni('#ffd98a', .9), (1, .5, .85), 18) for s in (-1, 1)]; groupe('canape', av, (-3.75, 6.9, .10), 82)
        for i, (x, y, c) in enumerate(((3.75, -3.2, -82), (-3.7, -8.4, 100))): av = noms(); boite('tv_m', (-.5, -.22, 0), (.5, .22, .42), MP.matiere('planches', '#a8602e', .5), .02); boite('tv', (-.52, -.05, .50), (.52, .03, 1.12), uni('#22202e', .3), .02); boite('tv_e', (-.48, -.055, .54), (.48, -.048, 1.08), uni('#4a6a9a', .1, 0, .15), 0); cylindre('tv_p', (0, 0, .42), .05, .05, .10, uni('#22202e', .3), 14); groupe(f'tele{i}', av, (x, y, .10), c)
        v = VE.velo((3.6, 9.4, .10), 70, 'velo_enfant', False); v.o.scale = (.62,) * 3
        for i, (x, y) in enumerate(((3.9, -7.0), (-3.9, 10.6), (3.9, 15.6))): av = noms(); cylindre('lp_b', (0, 0, 0), .16, .13, .04, uni('#ffd23a', .3, .6), 24, .006); cylindre('lp_t', (0, 0, .04), .016, .016, 1.35, uni('#ffd23a', .3, .6), 12); cylindre('lp_a', (0, 0, 1.30), .24, .13, .30, uni(('#ff8ab0', '#8fd0ff', '#ffe08a')[i], .8, 0, .3), 28); groupe(f'lampe_sol{i}', av, (x, y, .10))
        for i, (x, y) in enumerate(((-3.8, -11.2), (3.9, 11.6), (-3.8, 16.4), (3.8, -13.4))): [VI.colis((x, y, .10 + .34 * j), (.5 - .05 * j, .4, .34), 12 * (-1) ** j, '#e8503a', texte=False) for j in range(2)]
    return {'porte1': p1, 'seuil1': (-3.9, -8.0, .10), 'milieu': (0, -8, 0), 'brutus': (-6.6, -1.2, .10), 'portail_brutus': (-4.2, -1.3, .10), 'but': (13.2, 5.6, .10), 'cour': (8.2, 5.6, .10), 'porte_rose': p2, 'seuil_rose': (-1.95, 24.0, 0), 'haut': (0, 20, 0)}


def flammes(pos, n, h, fps, duree, large=.5, graine=1, lum=60):
    """Feu stylisé : gouttes émissives à trois tons qui s'étirent et penchent, et sa lueur qui vacille."""
    r = np.random.default_rng(graine); x, y, z = pos
    for i in range(n):
        q = i % 3; e = h * (1, .72, .42)[q] * r.uniform(.7, 1.15); o = NT.lier(bpy.data.objects.new('flamme', None)); b = boule('fl', (0, 0, 0), .5, uni(('#ff5a1a', '#ff9a1e', '#ffe27a')[q], .6, 0, (1.3, 1.6, 2.2)[q]), seg=16)
        for v in b.data.vertices: t = (v.co.z + .5); w = max(.02, (1 - t) ** .75 * (.55 + 1.5 * min(t, .35))); v.co.x *= w * 1.3; v.co.y *= w * 1.3; v.co.z = t
        b.parent = o; o.location = (x + r.uniform(-large, large), y - .04 * q, z); s = e * .55; ph = r.uniform(0, 6)
        for k in range(0, int(duree * fps) + 5, 4): o.scale = (s * r.uniform(.8, 1.2), s * .6, e * r.uniform(.72, 1.25)); o.rotation_euler = (0, .12 * math.sin(k * .3 + ph) + r.uniform(-.06, .06), 0); o.keyframe_insert('scale', frame=k + 1); o.keyframe_insert('rotation_euler', frame=k + 1)
    if lum:
        o = _l('feu_l', lum, .5, (1, .48, .16), (x, y - .5, z + h * .6), genre='POINT')
        for k in range(0, int(duree * fps) + 5, 3): o.data.energy = lum * r.uniform(.72, 1.2); o.data.keyframe_insert('energy', frame=k + 1)


def _bouffees(coul, dossier='/tmp/matieres_peintes'):
    """Quatre bouffées de fumée dessinées (nuage à festons, deux tons, bord fondu), dans la couleur demandée → matières. La transparence suit la couleur de l'objet (o.color[3])."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    os.makedirs(dossier, exist_ok=True); L = []; T = 512; h = coul.lstrip('#'); base = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
    for k in range(4):
        g = np.random.default_rng(40 + k); C = [(256, 262, 118)] + [(256 + 112 * math.cos(q) * g.uniform(.9, 1.12), 262 + 96 * math.sin(q) * g.uniform(.9, 1.1), g.uniform(62, 92)) for q in np.linspace(0, 2 * math.pi, 9)[:-1] + g.uniform(0, .6)]
        def nappe(dx, dy, e): i = Image.new('L', (T, T), 0); d = ImageDraw.Draw(i); [d.ellipse((x + dx - r * e, y + dy - r * e, x + dx + r * e, y + dy + r * e), fill=255) for x, y, r in C]; return i
        corps = nappe(0, 0, 1).filter(ImageFilter.GaussianBlur(7)); clair = ImageChops.multiply(nappe(-14, -30, .86).filter(ImageFilter.GaussianBlur(12)), corps); im = np.zeros((T, T, 4), np.uint8); c = np.asarray(clair, float)[..., None] / 255
        im[..., :3] = np.clip(base * .78 * (1 - c) + np.clip(base * 1.32 + 14, 0, 255) * c, 0, 255); im[..., 3] = (np.asarray(corps, float) * .90).astype(np.uint8); f = os.path.join(dossier, f'bouffee_{h}_{k}.png'); Image.fromarray(im).save(f)
        m = bpy.data.materials.new('bouffee'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); o = nt.nodes.new('ShaderNodeObjectInfo'); x = nt.nodes.new('ShaderNodeMath'); x.operation = 'MULTIPLY'
        nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .16; b.inputs['Roughness'].default_value = 1; nt.links.new(t.outputs['Alpha'], x.inputs[0]); nt.links.new(o.outputs['Alpha'], x.inputs[1]); nt.links.new(x.outputs[0], b.inputs['Alpha']); L.append(m)
    return L


def fumee(pos, fps, duree, n=16, monte=3.2, large=.4, derive=(0, -.6), taille=.38, coul='#6a6478', graine=2, t0=0.0, vie=3.2):
    """Bouffées dessinées, face à la caméra (sud), qui montent, grossissent et s'effacent ; tournent en boucle. (Des boules en volume se lisent comme des rochers.)"""
    r = np.random.default_rng(graine); m = _bouffees(coul)
    for i in range(n):
        me = bpy.data.meshes.new('fumee'); me.from_pydata([(-1.5, 0, -1.5), (1.5, 0, -1.5), (1.5, 0, 1.5), (-1.5, 0, 1.5)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[j], 'uv', q) for j, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m[i % 4]); o = bpy.data.objects.new('fumee', me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False
        ph = i / n * vie; dx = r.uniform(-large, large); s = taille * r.uniform(.75, 1.25); t = t0 - vie + ph; a0 = r.uniform(-.5, .5); w = r.uniform(-.5, .5); prof = .03 * (i % 6)
        while t < duree + .1:
            for u, e, al in ((0, .25, 0), (.14, .60, .95), (.6, 1.0, .85), (.85, 1.15, .4), (1, 1.25, 0)):
                f = int(round((t + u * vie) * fps)) + 1; o.location = (pos[0] + dx * (1 + u) + derive[0] * u, pos[1] + derive[1] * u - prof, pos[2] + monte * u); o.scale = (s * e * (1 + u),) * 3; o.rotation_euler = (0, a0 + w * u, 0); o.color = (1, 1, 1, al)
                for q in ('location', 'scale', 'rotation_euler', 'color'): o.keyframe_insert(q, frame=f)
            t += vie + 2 / fps


def feu(sc, fps=24, duree=30, porte_tombe=None):
    """Il y a vingt ans, derrière la salle du bal : lampions, herbe, porte bloquée, lueur orange. porte_tombe = instant où la porte s'abat vers la caméra."""
    X, Y, H = 7.0, 4.0, 4.4; mur = MP.matiere('planches', '#c8805a', .7, (0, 90, 0)); cl = MP.matiere('crepi', '#ffe8c0', .6); bo = MP.matiere('planches', '#3f6aa8', .5); boite('sol', (-30, -22, -.1), (30, 30, 0), MP.matiere('herbe', '#4f8a48', .5), 0); NT.gazon('gz', lambda x, y: ~((abs(x) < 1.1) & (y > 2.4)), (-7, -4.5, 7, 3.7), 9000, ('#2a5a28', '#4a8a3a', '#7ab850'), (.05, .12), 3)
    for a, b in ((-X, -.62), (.62, 2.0), (3.6, X)): boite('mu', (a, Y, 0), (b, Y + .25, H), mur, 0)
    boite('mu', (-.62, Y, 2.2), (.62, Y + .25, H), mur, 0); boite('mu', (2.0, Y, 0), (3.6, Y + .25, 1.1), mur, 0); boite('mu', (2.0, Y, 2.3), (3.6, Y + .25, H), mur, 0); [boite('mp', (x - .11, Y - .06, 0), (x + .11, Y + .1, H), cl, .02) for x in (-X, -3.6, X)]; [boite('mc', a, b, cl, .015) for a, b in (((-.78, Y - .06, 0), (-.62, Y + .1, 2.36)), ((.62, Y - .06, 0), (.78, Y + .1, 2.36)), ((-.78, Y - .06, 2.2), (.78, Y + .1, 2.36)), ((1.86, Y - .06, .98), (3.74, Y + .1, 1.12)), ((1.86, Y - .06, 2.28), (3.74, Y + .1, 2.42)), ((1.86, Y - .06, 1.0), (2.0, Y + .1, 2.4)), ((3.6, Y - .06, 1.0), (3.74, Y + .1, 2.4)), ((2.77, Y - .02, 1.1), (2.83, Y + .06, 2.3)))]
    toit('to', -X - .2, X + .2, Y - .55, H, Y + 3.2, H + 2.1, 5, DV.TUILES[1]); boite('fo', (-X, Y + 3.0, 0), (X, Y + 3.1, H), uni('#5a2a1a', .9, 0, .25), 0); boite('in_s', (-X, Y, -.02), (X, Y + 3.1, .01), uni('#8a5a34', .8), 0); image('sa', affiche('bal', [('SALLE DES FÊTES', 150, 100), ('GRAND BAL CE SOIR', 80, 210)], 1300, 280, '#fff0d0', '#a83a2a', '#a83a2a'), 3.0, .646, (-3.7 + 1.6, Y - .03, 3.35), (R90, 0, 0), emit=.35)
    boite('vi', (2.0, Y + .10, 1.1), (3.6, Y + .12, 2.3), uni('#ff9a3a', .4, 0, 1.1), 0); flammes((2.8, Y + .06, 1.10), 10, .85, fps, duree, .62, 4, 0); flammes((0, Y + 2.0, 0), 16, 1.9, fps, duree, 1.3, 6, 260); flammes((3.0, Y + 2.2, 0), 9, 2.2, fps, duree, .9, 7, 0); fumee((0, Y - .06, 2.05), fps, duree, 14, 3.4, .5, (.3, -.5), .30, graine=3); fumee((0, Y - .10, .05), fps, duree, 8, .7, .5, (.1, -.9), .16, graine=5); fumee((2.9, Y - .05, 2.3), fps, duree, 12, 3.6, .6, (.5, -.4), .34, graine=8); fumee((2, Y + 1.5, H + 1.6), fps, duree, 12, 5, 2.0, (2, 0), .9, graine=9)
    av = noms(); boite('pb', (-.62, -.07, 0), (.62, 0, 2.2), bo, .012); [boite('pp', (a, -.09, z0), (b, -.06, z1), MP.matiere('planches', '#5a88c8', .5), .014) for a, b in ((-.52, -.05), (.05, .52)) for z0, z1 in ((.16, .92), (1.08, 2.02))]; boule('pg', (.48, -.12, 1.02), .045, uni('#ffd23a', .25, .8), seg=16); boite('ps', (.42, -.10, .86), (.54, -.075, 1.14), uni('#c8a860', .3, .7), .006); p = groupe('porte_feu', av, (0, Y + .04, 0))
    if porte_tombe is not None:
        for t, a in ((porte_tombe - .12, 0), (porte_tombe, 4), (porte_tombe + .22, 40), (porte_tombe + .38, 88), (porte_tombe + .48, 82), (porte_tombe + .58, 89)): p.rotation_euler.x = math.radians(a); p.keyframe_insert('rotation_euler', frame=int(round(t * fps)) + 1)
    # table du bal, gâteau, lampions, arbres
    na = uni('#fff6ee', .9); boite('tb', (-5.6, 1.3, .74), (-3.4, 2.2, .78), na, .01); boite('tbn', (-5.62, 1.27, .48), (-3.38, 1.29, .77), uni('#e8503a', .9), .003); [cylindre('tp', (x, y, 0), .03, .03, .74, MP.matiere('planches', '#a8602e', .5), 12) for x in (-5.5, -3.5) for y in (1.4, 2.1)]; cylindre('ga', (-4.5, 1.7, .78), .26, .26, .16, uni('#fff0dc', .6), 36, .015); cylindre('ga2', (-4.5, 1.7, .94), .17, .17, .13, uni('#ff8ab0', .6), 36, .015); [boule('gc', (-4.5 + .13 * math.cos(a), 1.7 + .13 * math.sin(a), 1.085), .025, uni('#e8203a', .3), seg=10) for a in np.arange(0, 6, .8)]; [cylindre('ve', (-5.3 + .22 * i, 1.5 + .1 * (i % 2), .78), .035, .045, .12, uni(('#8fd0ff', '#ffd23a', '#ff8ab0')[i % 3], .15), 14) for i in range(3)]
    for (a, b) in (((-X, Y - .1, 3.9), (-6.5, -4, 4.4)), ((-6.5, -4, 4.4), (1.5, -3.2, 4.6)), ((1.5, -3.2, 4.6), (X, Y - .1, 3.9))):
        P = [tuple(np.array(a) * (1 - u) + np.array(b) * u - np.array((0, 0, .75 * math.sin(math.pi * u)))) for u in np.linspace(0, 1, 25)]; tuyau('gu', P, .010, uni(ENCRE, .6)); [boule('la', (q[0], q[1], q[2] - .13), .11, uni(('#ffe08a', '#ff9ab8', '#8fd0ff', '#b8f08a')[i % 4], .5, 0, 1.6), (1, 1, 1.15), 16) for i, q in enumerate(P[2:-1:3])]
    [NT.arbre(f'ar{i}', (x, y, 0), h, 'ete', i + 3) for i, (x, y, h) in enumerate(((-9.5, 3.5, 6.2), (9.6, 4.0, 6.6), (-10.5, -4, 5.8), (10.4, -3.5, 5.6), (-5.0, -11.5, 6.2), (4.5, -12, 6.6), (0, -14, 5.8)))]; [NT.buisson(f'bu{i}', (x, y, 0), .7, 'ete', i + 2) for i, (x, y) in enumerate(((-6.2, 3.4), (6.0, 3.3), (-8.4, -8), (8.2, -8), (-2, -11), (2.0, -10.5)))]
    _l('fe_l', 260, 3.0, (1, .80, .55), (-3, -2.5, 4.6), (22, 0, 0)); _l('fe_b', 260, 4.0, (.55, .62, 1), (2, -6, 5.5), (42, 0, 0)); return {'porte': p, 'devant': (0, 2.7, 0), 'gateau': (-4.5, .95, 0), 'herbe': (-1.6, .6, 0), 'vasseur': (1.9, 1.6, 0), 'fenetre': (2.8, Y, 1.7)}


def parking(sc, heure='jour', camion_porte=0, cap=0):
    """Aire de repos en Grèce : bitume, places peintes, le camion de papa, petite station, oliviers, la mer au fond."""
    boite('sol', (-60, -40, -.1), (60, 14, 0), uni('#8a8698', .92), 0); boite('te', (-60, 14, -.1), (60, 40, .02), MP.matiere('terre', '#e0b070', .5), 0); boite('mer', (-160, 40, -1.2), (160, 260, -.9), uni('#2f9ad0' if heure == 'jour' else '#6a5a9a', .12, .1), 0); bl = uni('#fff6e8', .8); [boite('li', (-9.9 + 4.4 * i, -5.5, .0), (-9.78 + 4.4 * i, 5.5, .006), bl, 0) for i in range(7)]; boite('tr', (-60, 7.0, 0), (60, 7.4, .16), bl, .02); boite('he', (-60, 7.4, 0), (60, 13.5, .12), MP.matiere('herbe', '#a8b050', .5), 0)
    c = VE.camion((2.4, 2.2, 0), cap, porte=camion_porte); cr = MP.matiere('crepi', '#fffaf0', .9, varie=.05); boite('st', (-15.5, 8.5, 0), (-6.5, 12.5, 3.3), cr, 0); boite('st_t', (-16, 6.6, 3.3), (-6, 12.8, 3.62), uni('#2f7ad0', .5), .04); image('st_e', affiche('grece', [('ΤΑΒΕΡΝΑ', 130, 85), ('ROUTIERS BIENVENUS', 70, 180)], 1100, 240, '#2f7ad0', '#ffffff', '#ffffff'), 4.6, 1.0, (-11, 6.56, 4.25), (R90, 0, 0), emit=.3); boite('st_c', (-13.4, 6.6, 3.65), (-8.6, 6.75, 4.85), uni('#ffffff', .5), .03); [boite('st_v', (x, 8.44, .9), (x + 1.7, 8.5, 2.5), uni('#a8dcf4' if heure == 'jour' else '#ffd58a', .1, 0, .3 if heure == 'jour' else .9), .01) for x in (-15, -12.6, -8.9)]; boite('st_p', (-10.5, 8.42, 0), (-9.4, 8.5, 2.3), uni('#2f7ad0', .5), .012); [cylindre('st_pi', (x, 6.9, 0), .12, .12, 3.3, uni('#ffffff', .5), 18) for x in (-15.6, -6.4)]
    [(cylindre('pl_p', (x, 7.9 + .4 * (i % 2), .1), .035, .03, .72, uni('#c8d0e0', .3, .6), 12), cylindre('pl_t', (x, 7.9 + .4 * (i % 2), .82), .42, .42, .03, uni('#ffffff', .4), 32, .006), cylindre('pl_o', (x, 7.9 + .4 * (i % 2), 2.2), 1.05, .05, .42, uni(('#ff8a5a', '#ffc62e')[i % 2], .8), 8), cylindre('pl_m', (x, 7.9 + .4 * (i % 2), .85), .02, .02, 1.6, uni('#ffffff', .4), 10)) for i, x in enumerate((-4.2, -1.4))]
    [NT.arbre(f'ol{i}', (x, y, 0), h, 'ete', i + 5) for i, (x, y, h) in enumerate(((-3.0, 12.2, 3.8), (4.2, 11.4, 4.2), (9.5, 10.6, 3.9), (14.5, 12, 4.4), (-19, 10.5, 4.6), (20, 11, 4.2)))]; [NT.buisson(f'la{i}', (x, 9.2, .1), .55, 'ete', i + 2, ('#b06aff', '#c89aff', '#8a5ad0'), .8) for i, x in enumerate((1.8, 6.6, 12.0, 17.0))]; q = NT.collines(y=(120, 190), large=170, haut=20, graine=9, pal=('#6a8ab0', '#8fb0d0') if heure == 'jour' else ('#5a4a7a', '#7a6090'))
    return {'camion': c, 'papa': (3.6, -.6, 0), 'marchepied': (2.35, .72, .52), 'seul': (6.2, .2, 0), 'cabine': (2.45, 1.55, 1.34)}


def route(sc, duree=8, fps=24, arrive=None):
    """La route la nuit, bordée d'arbres : le premier qui s'arrête, c'est un camion. arrive = (t0, t1) : les phares s'approchent puis freinent."""
    boite('ro', (-3.4, -60, -.1), (3.4, 120, 0), uni('#5a5870', .85), 0); boite('ro_h', (-80, -60, -.14), (80, 120, -.02), MP.matiere('herbe', '#4a7a48', .5), 0); bl = uni('#fff6e2', .8); [boite('ro_l', (-.07, y, 0), (.07, y + 1.6, .006), bl, 0) for y in np.arange(-50, 110, 3.6)]; [boite('ro_b', (s * 3.1 - .06, -60, 0), (s * 3.1 + .06, 120, .006), bl, 0) for s in (-1, 1)]; g = np.random.default_rng(4); [NT.arbre(f'ra{i}{s}', (s * (6.2 + g.uniform(0, 2.4)), -18 + 6.5 * i + g.uniform(-1, 1), 0), g.uniform(5.5, 7.5), 'ete', i % 5 + 2) for i in range(11) for s in (-1, 1)]; [NT.buisson(f'rb{i}', ((-1) ** i * 4.8, -10 + 3.4 * i, 0), .6, 'ete', i % 5 + 1) for i in range(12)]
    image('pa', affiche('valbrume', [('VALBRUME', 120, 80)], 760, 180, '#ffffff', '#22308a', '#e8303a'), 1.7, .40, (4.3, 3.0, 1.85), (R90, 0, 0), emit=.4); [cylindre('pa_p', (x, 3.05, 0), .035, .035, 2.0, uni('#a8b0c0', .4, .5), 12) for x in (3.7, 4.9)]
    c = VE.camion((1.55, 22, 0), -90, phares=True)
    if arrive:
        t0, t1 = arrive
        for t, y in ((t0, 46), (t0 + (t1 - t0) * .5, 22), (t1 - .35, 10.4), (t1, 9.6), (t1 + .18, 9.75), (t1 + .4, 9.7)): c.o.location.y = y; c.o.keyframe_insert('location', frame=int(round(t * fps)) + 1)
        VE.rouler(c, [(t0, 0), (t1, 36)], fps)
    _l('ro_r', 60, 3, (.6, .68, 1), (-3, -6, 5), (40, 0, 0)); return {'camion': c, 'papa': (.4, 0, 0)}


def cabine(sc, fps=24, duree=30, vitesse=14.0):
    """Dans le camion, la nuit : papa au volant face à -Y (vers le pare-brise), couchette et fanions derrière lui, la route qui défile devant et par les vitres."""
    H = 2.2; no, gr, bl = uni('#3a3c58', .6), uni('#5a5e80', .7), uni('#2f6fd0', .5); boite('cs', (-1.2, -1.0, -.1), (1.2, 1.9, 0), uni('#4a4458', .95), 0); boite('cf', (-1.2, 1.7, 0), (1.2, 1.9, H), uni('#a8683a', .9), 0); boite('ct', (-1.2, -.9, H), (1.2, 1.9, H + .1), uni('#8a6a58', .9), 0)
    [boite('cc', (s * 1.2 - .04, -1.0, 0), (s * 1.2 + .04, 1.9, .95), bl, .02) for s in (-1, 1)]; [boite('cc2', (s * 1.2 - .04, .75, .95), (s * 1.2 + .04, 1.9, H), uni('#a8683a', .9), .01) for s in (-1, 1)]; [boite('cm', (s * 1.2 - .05, -1.0, .9), (s * 1.2 + .05, -.86, H), no, .02) for s in (-1, 1)]; [boite('ch', (s * 1.2 - .05, -1.0, H - .12), (s * 1.2 + .05, .8, H), no, .02) for s in (-1, 1)]; boite('cpb', (-1.2, -1.0, H - .16), (1.2, -.86, H), no, .02)
    # couchette à rideau, fanions, photo, siège
    boite('co', (-1.15, 1.25, .75), (1.15, 1.75, .92), uni('#e8803a', .9), .04); boule('co_o', (-.75, 1.5, 1.02), .20, uni('#ffffff', .9), (1.3, .8, .6), 20); [cylindre('co_r', (x, 1.22, .95), .045, .04, 1.1, uni('#3f8f86', .85), 12) for x in (-1.10, -1.03, -.96, .96, 1.03, 1.10)]; tuyau('co_t', [(-1.15, 1.22, 2.06), (1.15, 1.22, 2.06)], .014, uni('#ffd23a', .3, .6)); [quad('fa', [(-.78 + .26 * i, 1.20, 2.04), (-.60 + .26 * i, 1.20, 2.04), (-.69 + .26 * i, 1.20, 1.84)], uni(('#ff5a6e', '#ffc62e', '#4fb4ff', '#7ed957')[i % 4], .7, 0, .1)) for i in range(7)]
    si = uni('#6a4a8a', .9); boite('si', (-.34, .28, .40), (.34, .92, .62), si, .07); boite('si_d', (-.36, .78, .55), (.36, 1.0, 1.42), si, .08); boite('si_t', (-.20, .82, 1.44), (.20, .98, 1.72), si, .07); boite('si2', (.62, .28, .40), (1.10, .92, .60), si, .06); boite('si2_d', (.62, .80, .52), (1.10, .98, 1.30), si, .07); VI.colis((.86, .55, .60), (.36, .30, .22), 8)
    # tableau de bord, volant (groupe tournant), téléphone sur son support
    boite('tb', (-1.18, -1.0, .55), (1.18, -.52, .98), no, .08); boite('tb2', (-1.18, -1.0, .95), (1.18, -.60, 1.04), gr, .04); boite('tb3', (-.42, -.545, .74), (.42, -.50, .98), uni('#1c1e30', .3), .02); [cylindre('cad', (x, -.50, .86), .09, .09, .01, uni('#fffaf0', .3, 0, .9), 28, .002, (0, 1, 0)) and tuyau('aig', [(x, -.485, .86), (x + .05, -.485, .91)], .006, uni('#e8303a', .4, 0, .6), 5) for x in (-.24, .24)]; [boite('bt', (.60 + .10 * i, -.525, .78), (.66 + .10 * i, -.505, .84), uni(('#ff5a4a', '#ffd23a', '#7ed957')[i % 3], .3, 0, 1.2), .008) for i in range(4)]
    av = noms(); P = [(.24 * math.cos(a), .24 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 45)]; tuyau('vo', P, .024, uni('#22202e', .4), 12); [tuyau('vo_b', [(0, 0, -.02), (.23 * math.cos(a), .23 * math.sin(a), 0)], .018, uni('#3a3c58', .4), 8) for a in (-.3, math.pi + .3, -R90)]; cylindre('vo_m', (0, 0, -.03), .07, .06, .05, uni('#e8803a', .4), 24, .01); vo = groupe('volant', av, (0, -.20, 1.00)); vo.rotation_euler = (math.radians(-52), 0, 0)
    for k in range(0, int(duree * fps), 5): vo.rotation_euler.z = .06 * math.sin(k * .09) + .03 * math.sin(k * .23); vo.keyframe_insert('rotation_euler', frame=k + 1)
    tuyau('vo_c', [(0, -.22, .98), (0, -.52, .80)], .035, no, 10); tuyau('te_p', [(.44, -.62, 1.02), (.44, -.56, 1.16)], .014, no, 6); boite('te', (.36, -.565, 1.12), (.53, -.545, 1.42), uni('#22202e', .3), .01); image('te_e', affiche('appel', [('MON', 74, 70), ('GRAND', 74, 145), ('02:14', 60, 260)], 220, 400, '#3fae5a', '#ffffff'), .145, .265, (.445, -.542, 1.27), (R90, 0, math.pi), emit=1.2); [boule('sa', (-.55, -.66 + .0 * i, 1.10 + .06 * i), .045 - .012 * i, uni('#ff8a2a', .8), seg=14) for i in range(2)]
    # la nuit dehors : route, bandes et arbres qui défilent
    L = 80; boite('ro', (-5, -120, -1.45), (5, 30, -1.40), uni('#4a4862', .9), 0); boite('ro_h', (-90, -140, -1.6), (90, 40, -1.46), uni('#2c4a3c', .95), 0); a1 = noms(); bl2 = uni('#fff6e2', .8, 0, .25); [boite('ba', (-1.75, y, -1.40), (-1.60, y + 1.8, -1.395), bl2, 0) for y in np.arange(-120, 40, 4.0)]; [boite('bb', (3.2, y, -1.40), (3.35, y + 1.8, -1.395), bl2, 0) for y in np.arange(-120, 40, 4.0)]; d = groupe('defile', a1); a2 = noms(); g = np.random.default_rng(3)
    for i in range(20):
        for s in (-1, 1): NT.arbre(f'ab{i}{s}', (s * (8.5 + g.uniform(0, 4)), -120 + 8 * i, -1.5), g.uniform(5, 8), 'ete', i % 4 + 2)
    for i in range(20): cylindre('bor', (5.4, -120 + 8 * i, -1.45), .06, .05, .9, uni('#ffffff', .4, 0, .4), 12); cylindre('bor2', (5.4, -120 + 8 * i, -.75), .062, .062, .10, uni('#ff5a3a', .4, 0, 1.2), 12)
    e = groupe('defile2', a2)
    for o, pas in ((d, 4.0), (e, 8.0)):   # défilement en boucle : on avance d'un pas, puis on recommence
        T = pas / vitesse; n = int(duree / T) + 2
        for i in range(n): o.location.y = 0; o.keyframe_insert('location', frame=i * T * fps + 1); o.location.y = pas; o.keyframe_insert('location', frame=(i + 1) * T * fps + .98)
        for la in o.animation_data.action.layers:
            for fc in la.strips[0].channelbags[0].fcurves: [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
    q = _l('ph', 2600, .5, (1, .90, .66), (0, -2.2, -.5), (-82, 0, 0)); q.data.spread = math.radians(80)
    _l('ca_h', 20, .9, (1, .80, .56), (0, .2, 2.12)); _l('ca_t', 11, .5, (.62, .82, 1), (0, -.62, 1.22), (105, 0, 0)); _l('ca_d', 8, 1.2, (1, .74, .5), (0, 1.1, 2.0), (0, 0, 0)); return {'papa': (0, .56, .60), 'volant': vo, 'bord': (.02, -.70, 1.045), 'tele': (.445, -.54, 1.27)}


def lumiere_cabine(sc): NT.ciel(sc, 'nuit', force=1.6); vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = 0


def entrees(sc, n=3):
    """Trois entrées de maison côte à côte, coupées comme une maison de poupée : dans chacune, le même cadre retourné. La caméra glisse de l'une à l'autre."""
    L = 3.0; H = 2.7; C = (('#ffd0a0', '#c8503a', '#3f8ed0'), ('#bfe0c8', '#2f7a5a', '#ffc62e'), ('#d8c8f4', '#6a4a9a', '#ff8a5a')); bo = MP.matiere('planches', '#b8743a', .5, (0, 90, 0)); X = []
    for i in range(n):
        x0 = (i - (n - 1) / 2) * (L + .24) - L / 2; x1 = x0 + L; m = (x0 + x1) / 2; a, b, c = C[i % 3]; X.append(m); boite('en_s', (x0, -2.2, -.1), (x1, 1.6, 0), MP.matiere(('damier', 'planches', 'dalles')[i % 3], None if i % 3 == 0 else '#d8a868', .6), 0); boite('en_m', (x0, 1.6, 0), (x1, 1.75, H), MP.matiere('crepi', a, .8, varie=.06), 0); [boite('en_r', (x, 1.585, .1), (x + .10, 1.6, H), uni(a, .9, 0, .12), 0) for x in np.arange(x0 + .1, x1, .4)]; boite('en_p', (x0, 1.56, 0), (x1, 1.6, .14), uni('#fff6e8', .5), .01); boite('en_l', (x0, 1.57, .92), (x1, 1.6, .98), uni('#fff6e8', .5), .008); boite('en_b', (x0, 1.578, .14), (x1, 1.6, .92), uni(b, .5), .004); boite('en_h', (x0, -2.2, H), (x1, 1.75, H + .1), uni('#fff2dc', .9, 0, .2), 0)
        VI.cadre(f'env{i}', (m, 1.6, 1.72), .52, .66, dos=True); boite('cn', (m - .62, 1.18, .74), (m + .62, 1.56, .79), bo, .012); [cylindre('cn_p', (m + s * .54, 1.38, 0), .03, .025, .74, bo, 12) for s in (-1, 1)]; pot(m - .38, 1.36, i); boite('cl', (m + .25, 1.30, .79), (m + .50, 1.44, .83), uni(c, .4), .02); av = noms(); VI._porte(0, -.42, .42, 2.05, b); groupe('po', av, (x1 - .02, .2, 0), -90); av = noms(); [boule('pa_c', (0, 0, .0), .001, bo) for _ in (0,)]; boite('pm', (x0 + .25, 1.52, 1.55), (x0 + .85, 1.58, 1.62), bo, .01); [tuyau('pm_c', [(x0 + .35 + .2 * k, 1.52, 1.58), (x0 + .35 + .2 * k, 1.44, 1.56), (x0 + .35 + .2 * k, 1.42, 1.62)], .012, uni('#ffd23a', .3, .6), 6) for k in range(3)]; cylindre('pm_m', (x0 + .55, 1.42, .72), .19, .09, .86, uni(c, .9), 18, .03); cylindre('ta', (m, .2, .001), .85, .85, .012, uni(b, .95), 48); cylindre('ta2', (m, .2, .006), .68, .68, .012, uni(a, .95), 48)
        _l(f'en{i}', 40, 1.2, (1, .90, .74), (m, -.4, H - .1)); _l(f'ed{i}', 24, 1.6, (1, .93, .82), (m, -2.6, 1.9), (68, 0, 0))
    m = MP.matiere('moellons', '#e8c898', .6); [boite('cl', (x - .12, -2.2, -.1), (x + .12, 1.75, H + .1), m, .01) for x in [X[0] - L / 2 - .12] + [x + L / 2 + .12 for x in X]]; return {'x': X}


def pot(x, y, i): DM.pot(f'ep{i}', (x, y, .79), .09, .14, (('#ff5a3a', '#ffb02e', '#e8402e'), ('#ffffff', '#ffd23a', '#fff0b0'), ('#c86ae0', '#ffffff', '#a04ac0'))[i % 3], i + 2, ('#3f8ed0', '#fff6e2', '#ffc62e')[i % 3])


if __name__ == '__main__':   # contrôle : python decor_village_rue.py rue|feu|parking|route|cabine|entrees sortie [pct] [option]
    import sys, time
    q, out = sys.argv[1:3]; op = sys.argv[4] if len(sys.argv) > 4 else ''; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; t0 = time.time()
    {'rue': lambda: rue(sc, op == 'meubles', (70, 70)), 'feu': lambda: feu(sc, 24, 6, 2.0), 'parking': lambda: parking(sc, op or 'jour', 75), 'route': lambda: route(sc, 6, 24, (0, 3)), 'cabine': lambda: cabine(sc, 24, 6), 'entrees': lambda: entrees(sc)}[q]()
    {'rue': lambda: DV.lumiere(sc, 'jour'), 'feu': lambda: DV.lumiere(sc, 'nuit'), 'parking': lambda: DV.lumiere(sc, op or 'jour'), 'route': lambda: DV.lumiere(sc, 'nuit'), 'cabine': lambda: lumiere_cabine(sc), 'entrees': lambda: VI.lumiere(sc)}[q](); print(q, round(time.time() - t0), 's', len(bpy.data.objects), flush=True)
    V = {'rue': [((.8, -15.5, 1.7), (-.4, 12, 2.2), 24), ((-.6, 19, 2.2), (.3, -30, -.5), 28), ((3.6, 2.4, 1.6), (12.5, 5.9, 1.0), 26), ((-1.0, -2.8, 1.5), (-8, .6, .7), 26), ((.8, 18.5, 1.6), (0, 25, 2.0), 26)], 'feu': [((-1.2, -3.6, 1.6), (.4, 4, 1.7), 26), ((3.4, 2.6, 1.6), (-3.5, 1.2, 1.3), 26)], 'parking': [((7.6, -6.2, 1.7), (-1, 4, 1.6), 26), ((4.6, -2.2, 1.6), (1.6, 2.4, 1.5), 30)], 'route': [((-1.8, -4.2, 1.4), (.6, 9, 1.5), 28)], 'cabine': [((.30, -.80, 1.42), (-.05, 1.2, 1.22), 20), ((.55, 1.15, 1.75), (-.05, -1.2, 1.1), 20)], 'entrees': [((0, -5.2, 1.5), (0, 1.6, 1.35), 24)]}[q]
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1920, 1080; r.resolution_percentage = int(sys.argv[3]) if len(sys.argv) > 3 else 40; c = sc.cycles; c.samples = 6; c.use_denoising = True; c.denoising_quality = 'FAST'; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'; sc.frame_set(80)
    for i, (p, v, l) in enumerate(V): k = bpy.data.cameras.new('c'); k.lens = l; k.clip_end = 400; o = NT.lier(bpy.data.objects.new('c', k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/{q}{op}{i}.jpg'; bpy.ops.render.render(write_still=True)
