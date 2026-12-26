"""Chambre d'étudiant façon TOI (22/12), pour les Shorts ET les longues : lit, bureau, fenêtre, affiches, guirlande… et la cabane de draps.

    import decor_chambre as CH
    P = CH.chambre(sc, heure='soir', cabane=True)   # heure = 'soir' (neige et lampes) ou 'jour'
    CH.lumiere(sc, 'soir')      # P['cabane'] : dans l'entrée de la cabane ; P['g'], P['c'], P['d'] : debout devant ; P['porte'] : sur le pas de la porte ; P['lit'] : assis au bord du lit

Porte au fond à gauche, cabane au milieu, lit contre le mur de droite, fenêtre au-dessus. On filme vers +Y.
CH.cabane((x, y, z)) pose la cabane seule dans n'importe quel décor (salon, jardin…).
"""
import math
import os

import bpy
import numpy as np

import decor_fac as FAC
import matieres_peintes as MP
import nature_toi as NT
from decor_boulangerie import _panneau
from decor_hall_gare import image
from decor_maison_campagne import boite, cylindre, pot, tuyau, uni
from decor_salon_noel import _dehors, boule

TMP = '/tmp/decor_chambre'; ENCRE = '#2b2470'; R90 = math.pi / 2


def drap(nom, f, cols, nu=44, nv=60, bandes=9, ep=.012):
    """Tissu rayé : f(u, v) → (x, y, z) avec u, v de 0 à 1 ; les rayures suivent u."""
    U, V = np.linspace(0, 1, nu), np.linspace(0, 1, nv); P = [tuple(f(u, v)) for v in V for u in U]; F = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]
    me = bpy.data.meshes.new(nom); me.from_pydata(P, [], F); [me.materials.append(uni(c, .85)) for c in cols]
    for k, q in enumerate(me.polygons): q.use_smooth = True; q.material_index = int((k % (nu - 1)) / (nu - 1) * bandes) % len(cols)
    o = NT.lier(bpy.data.objects.new(nom, me)); s = o.modifiers.new('ep', 'SOLIDIFY'); s.thickness = ep; s.offset = 0; return o


def cabane(pos=(0, 1.5, 0), larg=1.15, haut=2.02, prof=1.35, pancarte=('INTERDIT', 'AUX ADULTES')):
    """Cabane de draps : tente en A tendue sur un balai, pinces à linge, guirlande chaude, coussins, pancarte. Ouverte vers -Y ; on peut y mettre un perso debout."""
    x0, y0, z0 = pos; bo = uni('#b8743a', .6); y1 = y0 + prof
    # le balai qui tient tout, posé sur deux dossiers de chaise
    tuyau('balai', [(x0, y0 - .16, z0 + haut + .015), (x0, y1 + .12, z0 + haut + .015)], .022, bo, 12)
    ventre = lambda s: haut * (1 - abs(s)) ** 1.0 - .20 * math.sin(math.pi * abs(s)) * .55   # le tissu creuse entre le balai et le sol
    def toit(cote):
        def f(u, v):   # u le long du balai, v du faîte au sol
            s = v * .985; y = y0 + (y1 - y0) * u + .05 * math.sin(v * 5 + u * 3) * v; pli = .035 * v * math.sin(u * 26 + 2.2 * cote) + .02 * v * math.sin(u * 11 + v * 4)
            return x0 + cote * (larg * s + pli), y, z0 + max(.012, ventre(s) - .05 * math.sin(math.pi * u) * (1 - v))
        return f
    drap('drap_g', toit(-1), ('#6fb7f2', '#ffffff')); drap('drap_d', toit(1), ('#ff8fa8', '#fff3dc'))
    def fond(u, v): s = 2 * u - 1; return x0 + larg * s * .98, y1 - .02 + .02 * math.sin(u * 40), z0 + max(.01, ventre(s) * v)
    drap('drap_f', fond, ('#ffe08a', '#fff6dc'), 60, 20, 12)
    # deux pans de l'entrée, relevés comme des rideaux
    for c in (-1, 1):
        def pan(u, v, c=c):   # v du haut vers le bas ; le bas est tiré vers l'extérieur
            s0 = .04 + .92 * v; s1 = s0 - (.03 + .30 * v * (1 - .55 * v)) ; s = s0 + (s1 - s0) * u; return x0 + c * larg * s, y0 - .03 - .05 * math.sin(u * 13) * v, z0 + max(.012, ventre(s0) - .02 * u)
        drap('pan', pan, ('#6fb7f2', '#ffffff') if c < 0 else ('#ff8fa8', '#fff3dc'), 26, 40, 3)
    for i, u in enumerate((.02, .3, .62, .96)): boite('pince', (x0 - .018, y0 + prof * u - .012, z0 + haut - .015), (x0 + .018, y0 + prof * u + .012, z0 + haut + .075), uni(('#ff5a6e', '#ffc62e', '#4fb4ff', '#7ed957')[i], .5), .004)
    # guirlande qui suit l'entrée, lampe de poche au plafond, coussins et peluche
    Q = [(x0 + s * larg, y0 - .075, z0 + max(.05, ventre(s)) + .02) for s in np.linspace(-.93, .93, 60)]; tuyau('cab_fil', Q, .006, uni(ENCRE, .6), 6); [boule('cab_a', (q[0], q[1] - .015, q[2]), .030, uni(('#ffd070', '#ff9ac0', '#8fe0ff', '#b8f08a')[i % 4], .3, 0, 4.5), seg=12) for i, q in enumerate(Q[1:-1:3])]
    for i, (dx, dy, r, c) in enumerate(((-.62, .35, .20, '#ffc62e'), (.60, .30, .21, '#8a6ad8'), (.38, .75, .19, '#ff7a5a'), (-.36, .85, .20, '#4fb4a8'))): boule(f'couss{i}', (x0 + dx, y0 + dy, z0 + r * .62), r, uni(c, .9), (1.15, .8, .72), 22)
    b = uni('#c98a50', .9); bx, by = x0 - .80, y0 - .28; [boule('ours', (bx + dx, by + dy, z0 + z), r, m, e, 18) for dx, dy, z, r, m, e in ((0, 0, .15, .13, b, (1, .9, 1.05)), (0, -.02, .35, .10, b, (1, .95, .95)), (-.08, 0, .43, .036, b, (1, .7, 1)), (.08, 0, .43, .036, b, (1, .7, 1)), (0, -.10, .33, .045, uni('#f4dcb8', .9), (1, .8, .8)), (0, -.142, .345, .014, uni('#2b2440', .3), (1, 1, 1)), (-.035, -.105, .385, .012, uni('#2b2440', .3), (1, 1, 1)), (.035, -.105, .385, .012, uni('#2b2440', .3), (1, 1, 1)), (-.13, -.06, .20, .05, b, (1, 1, 1.4)), (.13, -.06, .20, .05, b, (1, 1, 1.4)), (-.07, -.13, .05, .055, b, (1, 1.3, 1)), (.07, -.13, .05, .055, b, (1, 1.3, 1)))]
    if pancarte: tuyau('panc_f', [(x0 + larg * .60, y0 - .10, z0 + 1.02), (x0 + larg * .72, y0 - .12, z0 + .86), (x0 + larg * .84, y0 - .10, z0 + .84)], .005, uni(ENCRE, .6), 6); image('panc', _panneau(list(pancarte), 'cab_' + pancarte[0], '#c98a50', '#ffffff', 620, 300, 96), .50, .24, (x0 + larg * .70, y0 - .13, z0 + .70), (R90, -.08, 0), emit=.12)
    FAC._lampe('cab_l', 16, .5, (1, .80, .48), (x0, y0 + prof * .55, z0 + haut * .70))
    return (x0, y0 + .16, z0)


def chambre(sc, heure='soir', cabane_=True, porte_ouverte=True, mur='#86b9ea', raie='#9ccbf2', affiches=((('ROCK', 'BAND'), '#ff5a6e', '#ffffff'), (('SUPER', 'ÉTUDIANT'), '#ffc62e', ENCRE)), places=((-1.36, 1.62, -.06), (.86, 1.70, .05)), pancarte=('INTERDIT', 'AUX ADULTES')):
    """mur, raie (papier peint), affiches (mots, fond, encre), places des affiches (x, z, inclinaison) et pancarte de la cabane : pour une 2e chambre dans la même vidéo."""
    X, Y, H = 2.95, 3.1, 2.95; os.makedirs(TMP, exist_ok=True); soir = heure == 'soir'; cr = uni('#fbf3e6', .55); bo = MP.matiere('planches', '#c8803f', .45, (0, 90, 0)); mur = MP.matiere('crepi', mur, .8, varie=.10); r = np.random.default_rng(4)
    boite('sol', (-X, -4, -.1), (X, Y, 0), MP.matiere('planches', '#d09a5c', .7), 0); boite('mur_f', (-X, Y, 0), (X, Y + .2, H), mur, 0); [boite('mur_c', (s * X - .1, -4, 0), (s * X + .1, Y, H), mur, 0) for s in (-1, 1)]; boite('plaf', (-X, -4, H), (X, Y, H + .1), uni('#ffe6c8', .9, 0, .30 if soir else .45), 0)
    boite('plinthe', (-X, Y - .03, 0), (X, Y, .14), cr, .01); boite('corn', (-X, Y - .05, H - .10), (X, Y, H), cr, .015); [boite('raie', (x - .055, Y - .006, .14), (x + .055, Y - .001, H - .1), uni(raie, .8), 0) for x in np.arange(-X + .2, X, .42)]
    # porte
    px0, px1 = -2.62, -1.78; boite('porte_v', (px0, Y - .012, 0), (px1, Y + .01, 2.12), uni('#ffd9a0' if soir else '#fff0d0', .8, 0, .55), 0); [boite('porte_c', a, b, cr, .012) for a, b in (((px0 - .09, Y - .07, 0), (px0, Y, 2.21)), ((px1, Y - .07, 0), (px1 + .09, Y, 2.21)), ((px0 - .09, Y - .07, 2.12), (px1 + .09, Y, 2.21)))]
    o = boite('porte', (0, -.04, .01), (.82, 0, 2.10), uni('#ff8a5a', .5), .012); q = [boite('porte_p', (.10, -.052, z0), (.72, -.038, z1), uni('#ffa27a', .5), .012) for z0, z1 in ((.18, .95), (1.10, 1.95))] + [boule('poignee', (.74, -.075, 1.02), .035, uni('#ffd23a', .25, .8))]
    for k in q: k.parent = o
    o.location = (px0, Y - .03, 0); o.rotation_euler.z = -math.radians(72 if porte_ouverte else 1)
    # fenêtre au-dessus du lit, rideaux
    fx0, fx1, fz0, fz1 = 1.42, 2.62, 1.22, 2.32; image('vue', _dehors(f'{TMP}/dehors.png') if soir else FAC._post_it('', '#a9defa', 'ciel'), fx1 - fx0, fz1 - fz0, ((fx0 + fx1) / 2, Y - .015, (fz0 + fz1) / 2), (R90, 0, 0), emit=.95)
    [boite('fen', a, b, cr, .010) for a, b in (((fx0 - .07, Y - .07, fz0 - .07), (fx0, Y, fz1 + .07)), ((fx1, Y - .07, fz0 - .07), (fx1 + .07, Y, fz1 + .07)), ((fx0, Y - .07, fz1), (fx1, Y, fz1 + .07)), ((fx0 - .10, Y - .14, fz0 - .08), (fx1 + .10, Y, fz0)), (((fx0 + fx1) / 2 - .02, Y - .05, fz0), ((fx0 + fx1) / 2 + .02, Y, fz1)), ((fx0, Y - .05, 1.77), (fx1, Y, 1.81)))]
    tuyau('trin', [(fx0 - .3, Y - .12, fz1 + .16), (fx1 + .25, Y - .12, fz1 + .16)], .014, uni('#ffd23a', .3, .6)); ri = uni('#ffc62e', .8); [cylindre('rid', (x, Y - .12 - .02 * (i % 2), .98), .044, .036, fz1 + .16 - .98, ri, 12) for s in (0, 1) for i in range(5) for x in [(fx0 - .26 + .06 * i) if s == 0 else (fx1 - .03 + .06 * i)]]
    # lit sans draps (ils sont sur la cabane)
    boite('lit_c', (1.52, .85, .10), (2.80, 2.96, .34), bo, .03); boite('lit_t', (1.50, 2.90, .10), (2.82, 3.00, .98), bo, .03); boite('matelas', (1.56, .90, .34), (2.76, 2.88, .54), uni('#f4f0ff', .9), .06); [boite('mat_r', (1.553, .895, z), (2.767, 2.885, z + .014), uni('#a9b4ec', .8), .005) for z in (.39, .47)]
    boule('oreiller', (2.16, 2.60, .62), .30, uni('#ffffff', .9), (1.25, .62, .38), 26); boule('oreiller2', (2.45, 2.42, .63), .22, uni('#ff8fa8', .9), (1.1, .7, .45), 24)
    # tapis, table de nuit, étagère, affiches, fanions, guirlande
    [cylindre('tapis', (0.0, .55, .001 + .004 * i), R, R, .006, uni(c, .95), 64) for i, (R, c) in enumerate(((1.42, '#5a4ab8'), (1.24, '#ff8a5a'), (1.02, '#ffd98a'), (.74, '#4fb4a8')))]
    boite('tdn', (1.02, 2.62, 0), (1.42, 3.0, .50), uni('#ff8a5a', .5), .02); cylindre('lampe_p', (1.22, 2.82, .50), .07, .05, .03, cr, 24, .005); cylindre('lampe_t', (1.22, 2.82, .53), .014, .014, .16, cr, 12); cylindre('lampe_a', (1.22, 2.82, .67), .15, .09, .18, uni('#ffe08a', .6, 0, 2.6), 28); FAC._lampe('ch_nuit', 7, .2, (1, .78, .45), (1.22, 2.55, .85))
    boite('etag', (-1.45, Y - .24, 2.26), (1.05, Y, 2.30), bo, .01); x = -1.38
    while x < .30:
        e, h = r.uniform(.035, .065), r.uniform(.19, .30); boite('livre', (x, Y - .20, 2.30), (x + e, Y - .02, 2.30 + h), uni(('#e8503a', '#3f7ac8', '#2f9a4a', '#ffc21e', '#8a5ad0', '#ff8fa8')[r.integers(0, 6)], .7), .004); x += e + .006
    pot('plante_e', (.52, Y - .12, 2.30), .08, .13, ('#58ae50', '#3f8f2c', '#8fd06a'), 2, '#fbf0dc'); boule('globe', (.86, Y - .12, 2.44), .11, uni('#4fb4ff', .4)); cylindre('globe_p', (.86, Y - .12, 2.30), .07, .03, .04, bo, 20)
    for i, ((L, c, e), (x, z, a)) in enumerate(zip(affiches, places)):
        image(f'aff{i}', _panneau(list(L), 'aff_' + '_'.join(L), c, e, 420, 560, 108), .46, .61, (x, Y - .012, z), (R90, a, 0), emit=.12)
    fan = [(-X + .1, 1.0, H - .12), (0, .9, H - .52), (X - .1, 1.0, H - .12)]; Q = [tuple((1 - u) ** 2 * a + 2 * u * (1 - u) * (2 * b - (a + c) / 2) + u * u * c for a, b, c in zip(*fan)) for u in np.linspace(0, 1, 23)]; tuyau('fan_f', Q, .008, uni(ENCRE, .6), 6)
    for i, q in enumerate(Q[1:-1]): me = bpy.data.meshes.new('fan'); me.from_pydata([(q[0] - .10, q[1], q[2]), (q[0] + .10, q[1], q[2]), (q[0], q[1], q[2] - .22)], [], [(0, 1, 2)]); me.materials.append(uni(('#ff5a6e', '#ffc62e', '#4fb4ff', '#7ed957', '#b06aff')[i % 5], .6, 0, .25)); NT.lier(bpy.data.objects.new('fan', me))
    P = [(-X + .1 + (2 * X - .2) * u, Y - .10, H - .20 - .16 * abs(math.sin(u * math.pi * 4))) for u in np.linspace(0, 1, 80)]; tuyau('guir', P, .006, uni(ENCRE, .6)); [boule('guir_a', (p[0], p[1], p[2] - .035), .030, uni(('#ffe49a', '#ff9ac0', '#8fd0ff', '#b8f08a')[i % 4], .3, 0, 4), seg=12) for i, p in enumerate(P[1:-1:3])]
    T = ((1, .86, .66), (1, .92, .82)) if soir else ((1, .96, .88), (1, .97, .92)); FAC._lampe('ch_haut', 95 if soir else 130, 2.2, T[0], (0, .8, 2.85)); FAC._lampe('ch_dev', 85 if soir else 105, 2.8, T[1], (-.7, -2.4, 2.4), (58, 0, -12))
    c = cabane((0, 1.35, 0), pancarte=pancarte) if cabane_ else (0, 1.6, 0)
    return {'cabane': c, 'g': (-.62, .95, 0), 'c': (0, .9, 0), 'd': (.66, .95, 0), 'porte': (-1.95, 2.45, 0), 'lit': (1.72, 1.0, -.30)}


def lumiere(sc, heure='soir'): FAC.lumiere(sc, heure)


if __name__ == '__main__':   # contrôle : python decor_chambre.py sortie_dir [pct]
    import sys
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; out = sys.argv[1]; chambre(sc); lumiere(sc)
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 1280; r.resolution_percentage = int(sys.argv[2]) if len(sys.argv) > 2 else 50; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for n, p, v, l in (('large', (0, -2.6, 1.5), (0, 2, 1.35), 22), ('cabane', (.2, -.9, 1.35), (0, 2, 1.15), 24), ('porte', (-1.2, -.3, 1.45), (-1.9, 3, 1.3), 24), ('lit', (.6, -.8, 1.5), (1.9, 2.6, 1.1), 24)):
        k = bpy.data.cameras.new(n); k.lens = l; k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 24; o = NT.lier(bpy.data.objects.new(n, k)); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; r.filepath = f'{out}/{n}.jpg'; bpy.ops.render.render(write_still=True)
