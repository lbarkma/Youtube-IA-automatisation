"""Petits objets 3D de la longue « peur à toute la ville » : enveloppes, billets, balai, sacoche, poussette, ballon, guêpe, volet…

Chaque fonction rend un repère (vide) que l'on pose et que l'on anime ; montrer(ob, f, a, b) ne le garde que pendant [a, b] (instants de mise_en_scene).
"""
import math, os

import bpy
import numpy as np
from PIL import Image, ImageDraw
from mathutils import Vector

import decor_village as DV
import decor_ville_robots as V
import effets_toi as FX
import matieres_peintes as MP
from decor_hall_gare import _font
from decor_maison_campagne import boite, cylindre, tuyau, uni
from decor_salon_noel import boule
from decor_village import groupe, noms

R90 = math.pi / 2; IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'images'); TMP = DV.TMP


# ---------------------------------------------------------------- animer, montrer
def montrer(ob, f, *plages):
    """plages = (a, b) en instants de Film (n° de réplique, 'n:mot'…) ou en secondes (float)."""
    P = [(f.t(a) - f.av, f.t(b) - f.av) for a, b in plages]; [V._voir(o, f.fps, P) for o in [ob] + list(ob.children_recursive)]; return ob


def bouger(ob, f, cles, mode='BEZIER', quoi='location'):
    """cles = [(instant, valeur)…] sur location, rotation_euler (degrés) ou scale."""
    for t, v in cles:
        setattr(ob, quoi, tuple(math.radians(a) for a in v) if quoi == 'rotation_euler' else v if not isinstance(v, (int, float)) else (v,) * 3); ob.keyframe_insert(quoi, frame=int(round(f.t(t) * f.fps)) + 1)
    FX._lineaire(ob, mode); return ob


def saute(ob, f, cles, g=9.8, tour=(0, 0, 0)):
    """Objet lancé ou qui rebondit : cles = [(instant, (x, y, z))…], une parabole entre deux clés, tour = degrés par seconde."""
    K = [(f.t(t), Vector(p)) for t, p in cles]; r0 = tuple(ob.rotation_euler)
    for (a, p), (b, q) in zip(K, K[1:]):
        n = max(1, round((b - a) * f.fps))
        for i in range(n + 1):
            u = i / n * (b - a); k = i / n; ob.location = p + (q - p) * k + Vector((0, 0, g / 2 * u * (b - a - u))); ob.keyframe_insert('location', frame=int(round((a + u) * f.fps)) + 1)
            if any(tour): ob.rotation_euler = tuple(r0[j] + math.radians(tour[j]) * (a + u - K[0][0]) for j in range(3)); ob.keyframe_insert('rotation_euler', frame=int(round((a + u) * f.fps)) + 1)
    FX._lineaire(ob); return ob


# ---------------------------------------------------------------- images posées dans le décor
def decalque(nom, png, w, h, pos, rot=(0, 0, 0), emit=.25):
    """Image à fond transparent sur un rectangle (à plat face au ciel si rot = 0)."""
    me = bpy.data.meshes.new(nom); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    m = bpy.data.materials.get('dec_' + os.path.basename(png))
    if not m:
        m = bpy.data.materials.new('dec_' + os.path.basename(png)); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(png)
        nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha']); b.inputs['Emission Strength'].default_value = emit; b.inputs['Roughness'].default_value = .7
    me.materials.append(m); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o.location = pos; o.rotation_euler = tuple(math.radians(a) for a in rot); return o


def rogner(png):
    """Le dessin sans ses marges vides → (fichier, largeur / hauteur)."""
    im = Image.open(png); b = im.getchannel('A').getbbox(); p = f'{TMP}/r_{os.path.basename(png)}'; os.makedirs(TMP, exist_ok=True)
    if not os.path.exists(p): im.crop(b).save(p)
    return p, (b[2] - b[0]) / (b[3] - b[1])


def dessin(nom, pos, large, rot=(0, 0, 0), image='pour_lui', emit=.25):
    """Un objet de la main des persos (images/…), posé dans le décor : même dessin des deux côtés de la coupe."""
    p, r = rogner(f'{IMG}/{image}.png'); return decalque(nom, p, large, large / r, pos, rot, emit)


def tas_enveloppes(n, pos, r=.18, graine=1, large=.24, farine=0):
    """n enveloppes « Pour Lui » en vrac, à plat, les unes sur les autres."""
    g = np.random.default_rng(graine); av = noms()
    for i in range(n): dessin('tas', (g.normal(0, r * .6), g.normal(0, r * .45), .004 + .007 * i), large, (g.uniform(-5, 5), g.uniform(-5, 5), g.uniform(-38, 38)), 'pour_lui_farine' if i < farine else 'pour_lui')
    return groupe('tas_enveloppes', av, pos)


def _billet():
    p = f'{TMP}/billet50.png'; os.makedirs(TMP, exist_ok=True)
    if not os.path.exists(p):
        im = Image.new('RGBA', (560, 300), '#f2a65a'); d = ImageDraw.Draw(im); d.rectangle([0, 0, 559, 299], outline='#2b2470', width=12); d.rectangle([24, 24, 535, 275], outline='#fff2dc', width=6); d.ellipse([200, 60, 380, 240], fill='#ffd8a0', outline='#c86a2a', width=8)
        d.text((290, 150), '50', font=_font(110), fill='#8a3a1a', anchor='mm'); d.text((92, 66), '50', font=_font(56), fill='#8a3a1a', anchor='mm'); d.text((470, 236), '€', font=_font(72), fill='#8a3a1a', anchor='mm'); im.save(p)
    return p


def billet(nom, pos, rot=(0, 0, 0), large=.17): return decalque(nom, _billet(), large, large * 300 / 560, pos, rot, .3)


def tas_billets(n, pos, larg=.42, prof=.22, graine=3):
    g = np.random.default_rng(graine); av = noms(); [billet('tb', (g.uniform(-larg, larg), g.uniform(-prof, prof), .003 + .003 * i), (g.uniform(-3, 3), g.uniform(-3, 3), g.uniform(-60, 60))) for i in range(n)]; return groupe('tas_billets', av, pos)


def enveloppe_abonne(pos, large=.34, cap=0):
    """L'enveloppe du village qui a peur de tout : « Abonnez-vous à la chaîne, sinon il va venir vérifier », le bouton dessiné au stylo."""
    p = f'{TMP}/abonne.png'; os.makedirs(TMP, exist_ok=True); im = Image.new('RGBA', (1400, 900), '#d9a866'); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, 1399, 899], 30, outline='#2b2470', width=26); enc = '#22308a'; r = np.random.default_rng(4)
    for i, (t, s) in enumerate((('Abonnez-vous à la chaîne,', 104), ('sinon il va venir', 104), ('vérifier.', 104))):
        x = 90; f = _font(s)
        for c in t: d.text((x, 90 + 140 * i + r.uniform(-7, 7)), c, font=f, fill=enc); x += d.textlength(c, font=f)
    P = lambda x, y: (x + r.uniform(-6, 6), y + r.uniform(-6, 6)); B = [P(360, 580), P(700, 566), P(1050, 582), P(1062, 700), P(1048, 806), P(690, 816), P(352, 800), P(346, 690), P(360, 580)]; d.polygon(B, fill='#e8404a'); d.line(B, fill='#8a1a24', width=16, joint='curve'); d.text((704, 692), "S'ABONNER", font=_font(112), fill='#ffffff', anchor='mm'); im.save(p)
    return decalque('env_abonne', p, large, large * 9 / 14, pos, (0, 0, cap), .3)


# ---------------------------------------------------------------- objets du facteur et de la rue
def sacoche(pos=(0, 0, 0), cap=0, pleine=0):
    """La sacoche jaune (la même que celle dessinée sur le héros), rabat, boucle ; pleine = n enveloppes qui dépassent. Origine au fond."""
    av = noms(); j, j2, br = uni('#ffc62e', .5), uni('#f0a81e', .5), uni('#7a4a2a', .6); boite('sa', (-.24, -.09, 0), (.24, .09, .32), j, .05); g = np.random.default_rng(6)
    for i in range(pleine): dessin('sa_e', (g.uniform(-.15, .15), g.uniform(-.05, .05), .30 + g.uniform(.03, .10)), .24, (90 + g.uniform(-14, 14), g.uniform(-32, 32), g.uniform(-10, 10)))
    if not pleine: boite('sa_r', (-.25, -.115, .13), (.25, .06, .335), j2, .04)
    else: boite('sa_r', (-.25, .07, .10), (.25, .115, .335), j2, .03)
    boite('sa_b', (-.035, -.128, .10), (.035, -.108, .19), uni('#c8d0e0', .3, .7), .01); dessin('sa_l', (0, -.119, .235), .15, (90, 0, 0), 'lettre')
    tuyau('sa_s', [(-.24, 0, .28), (-.20, 0, .55), (0, 0, .70), (.20, 0, .55), (.24, 0, .28)], .018, br, 10); return groupe('sacoche', av, pos, cap)


def balai(a, b):
    """Balai tenu à l'horizontale : le bout du manche en a, la brosse en b."""
    av = noms(); A, B = Vector(a), Vector(b); L = (B - A).length; cylindre('ba_m', (0, 0, 0), .018, .018, L - .1, MP.matiere('planches', '#d8a05a', .5), 14, .004, (1, 0, 0)); boite('ba_t', (L - .13, -.17, -.035), (L - .05, .17, .035), uni('#e8505a', .4), .015); r = np.random.default_rng(2); p = uni('#ffd86a', .8)
    [boite('ba_p', (L - .05, y - .009, z - .012), (L + .14 + r.uniform(-.015, .015), y + .009, z + .012), p, .003) for y in np.linspace(-.155, .155, 15) for z in (-.018, .018)]
    g = groupe('balai', av, tuple(A)); g.rotation_euler = (B - A).to_track_quat('X', 'Z').to_euler(); return g


def poussette(pos=(0, 0, 0), cap=0):
    """Landau rouge, un bébé tout sourire dedans ; il roule vers +X."""
    av = noms(); ro, no, bl, me = uni('#e8404a', .5), uni('#2b2b40', .5), uni('#fff6e8', .8), uni('#c8d0e0', .25, .7)
    for x in (-.28, .28):
        for y in (-.20, .20): cylindre('la_r', (x, y - .02 * (1 if y > 0 else -1), .15), .15, .15, .035, no, 26, .008, (0, 1, 0)); cylindre('la_j', (x, y + .02, .15), .07, .07, .04, me, 18, .004, (0, 1, 0))
    [tuyau('la_c', [(-.28, y, .16), (.10, y, .52), (.28, y, .16), (-.10, y, .52)], .016, me, 8) for y in (-.18, .18)]
    boite('la_n', (-.40, -.22, .50), (.42, .22, .80), ro, .10, seg=5); boite('la_m', (-.34, -.18, .76), (.36, .18, .83), bl, .04); cap_ = boule('la_k', (-.24, 0, .82), .30, ro, (.78, .82, 1.0), 26); boule('la_b', (.08, 0, .90), .13, uni('#ffffff', .6), seg=22); e = uni('#2b2470', .4)
    [boule('la_y', (.19, s * .045, .93), .016, e, (.5, 1, 1.5), 10) for s in (-1, 1)]; tuyau('la_o', [(.197, -.035, .875), (.206, 0, .862), (.197, .035, .875)], .006, e, 6); boule('la_h', (.10, 0, 1.03), .03, uni('#ffd23a', .6), seg=10)
    tuyau('la_g', [(-.36, -.18, .70), (-.62, -.18, 1.02), (-.62, .18, 1.02), (-.36, .18, .70)], .018, no, 10); return groupe('poussette', av, pos, cap)


def ballon(pos, r=.15):
    av = noms(); boule('ba_b', (0, 0, 0), r, uni('#ffffff', .4), seg=30); n = uni('#2b2b40', .4); g = (1 + 5 ** .5) / 2
    for v in [(0, a, b * g) for a in (-1, 1) for b in (-1, 1)] + [(a, b * g, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * g, 0, a) for a in (-1, 1) for b in (-1, 1)]: d = Vector(v).normalized(); cylindre('ba_n', tuple(d * r * .90), r * .36, r * .33, r * .125, n, 5, .004, tuple(d))
    return groupe('ballon', av, pos)


def orange(pos, r=.075):
    av = noms(); boule('or', (0, 0, 0), r, uni('#ff8a1e', .55), seg=22); cylindre('or_q', (0, 0, r * .92), .012, .009, .02, uni('#4a7a2a', .7), 8); return groupe('orange', av, pos)


def guepe(pos, ech=1.0):
    """Guêpe ronde et rayée ; les ailes battent toutes seules (voir ailes)."""
    av = noms(); j, n = uni('#ffc62e', .4), uni('#2b2240', .4); [boule('gu', (-.030 + .020 * i, 0, 0), .026 - .004 * abs(i - 1), (j, n)[i % 2], (.62, 1, 1), 16) for i in range(4)]; boule('gu_t', (.052, 0, .004), .021, j, seg=16); [boule('gu_y', (.066, s * .010, .010), .008, n, seg=10) for s in (-1, 1)]; cylindre('gu_d', (-.044, 0, 0), .006, .0006, .02, n, 8, 0, (-1, 0, -.2))
    ai = uni('#e4f6ff', .1, 0, .5); W = []
    for s in (-1, 1): w = boule('gu_a', (.012, s * .040, .034), .034, ai, (.55, 1.1, .10), 14); W.append(w)
    g = groupe('guepe', av, pos); g.scale = (ech,) * 3; g['ailes'] = [w.name for w in W]; return g


def ailes(g, f, a, b):
    """Battement des ailes entre deux instants."""
    A, B = (int(round(f.t(q) * f.fps)) + 1 for q in (a, b))
    for i, n in enumerate(g['ailes']):
        w = bpy.data.objects[n]
        for k in range(A, B + 1): w.rotation_euler.x = math.radians((34 if k % 2 else -20) * (1 if i else -1)); w.keyframe_insert('rotation_euler', frame=k)


def volet(f, regard, ouvre=16):
    """Gros plan d'un volet entrouvert dans la nuit de la maison : deux yeux ronds dans le noir. regard = [(instant, -1 à 1)…]."""
    mu = MP.matiere('crepi', '#ffd8a0', .8); vb = MP.matiere('planches', '#3f8a7a', .5); no = uni('#0c0a1c', 1); bo = MP.matiere('crepi', '#fff0d0', .5); boite('vo_m', (-3, 0, -2), (-.62, .3, 3), mu, 0); boite('vo_m2', (.62, 0, -2), (3, .3, 3), mu, 0); boite('vo_m3', (-.62, 0, -2), (.62, .3, -.02), mu, 0); boite('vo_m4', (-.62, 0, 1.62), (.62, .3, 3), mu, 0); boite('vo_n', (-.7, .9, -.2), (.7, .95, 1.8), no, 0); [boite('vo_c', a, b, no, 0) for a, b in (((-.7, .3, -.2), (-.62, .95, 1.8)), ((.62, .3, -.2), (.7, .95, 1.8)), ((-.7, .3, 1.62), (.7, .95, 1.8)), ((-.7, .3, -.2), (.7, .95, -.02)))]
    boite('vo_a', (-.78, -.10, -.14), (.78, .06, -.02), bo, .02); boite('vo_l', (-.74, -.05, 1.62), (.74, .06, 1.76), bo, .02)
    for s in (-1, 1):
        av = noms(); boite('vo_v', (0, -.05, 0), (.60, 0, 1.60), vb, .012); [boite('vo_t', (.05, -.075, z), (.55, -.045, z + .10), uni('#2f6a5e', .6), .01) for z in (.22, 1.28)]; [boite('vo_f', (.09 + .11 * i, -.056, .45), (.15 + .11 * i, -.044, 1.15), uni('#2f6a5e', .7), .004) for i in range(4)]; g = groupe('volet', av, (s * .62, 0, 0)); g.scale.x = -s; g.rotation_euler.z = math.radians(ouvre) * s
    bl, pu = uni('#ffffff', .3, 0, .9), uni('#16102c', .3)
    for s in (-1, 1):
        boule('vo_o', (s * .055 - .005, .46, .84), .062, bl, (.78, .5, 1.1), 24); p = boule('vo_p', (s * .055 - .005, .428, .84), .024, pu, (1, .5, 1.15), 16); x0 = p.location.x
        for t, v in regard: p.location.x = x0 + .020 * v; p.keyframe_insert('location', frame=int(round(f.t(t) * f.fps)) + 1)
        FX._lineaire(p)
