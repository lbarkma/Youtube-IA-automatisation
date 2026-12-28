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
    P = [(max(0.0, f.t(a) - f.av), f.t(b) - f.av) for a, b in plages]; [V._voir(o, f.fps, P) for o in [ob] + list(ob.children_recursive)]; return ob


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


def foncer(png, k):
    """Copie assombrie d'un dessin : ce qui est à plat sous une lampe reçoit bien plus de lumière qu'un perso debout."""
    p = f'{TMP}/f{int(k * 100)}_{os.path.basename(png)}'; os.makedirs(TMP, exist_ok=True)
    if not os.path.exists(p): r, g, b, a = Image.open(png).convert('RGBA').split(); Image.merge('RGBA', [c.point(lambda v: int(v * k)) for c in (r, g, b)] + [a]).save(p)
    return p


def dessin(nom, pos, large, rot=(0, 0, 0), image='pour_lui', emit=.25, fonce=None):
    """Un objet de la main des persos (images/…), posé dans le décor : même dessin des deux côtés de la coupe."""
    p, r = rogner(f'{IMG}/{image}.png'); return decalque(nom, foncer(p, fonce) if fonce else p, large, large / r, pos, rot, emit)


def tas_enveloppes(n, pos, r=.18, graine=1, large=.24, farine=0):
    """n enveloppes « Pour Lui » en vrac, à plat, les unes sur les autres."""
    g = np.random.default_rng(graine); av = noms()
    for i in range(n): dessin('tas', (g.normal(0, r * .6), g.normal(0, r * .45), .004 + .007 * i), large, (g.uniform(-5, 5), g.uniform(-5, 5), g.uniform(-38, 38)), 'pour_lui_farine' if i < farine else 'pour_lui', .10, .74)
    return groupe('tas_enveloppes', av, pos)


def _billet():
    p = f'{TMP}/billet50.png'; os.makedirs(TMP, exist_ok=True)
    if not os.path.exists(p):
        im = Image.new('RGBA', (560, 300), '#f2a65a'); d = ImageDraw.Draw(im); d.rectangle([0, 0, 559, 299], outline='#2b2470', width=12); d.rectangle([24, 24, 535, 275], outline='#fff2dc', width=6); d.ellipse([200, 60, 380, 240], fill='#ffd8a0', outline='#c86a2a', width=8)
        d.text((290, 150), '50', font=_font(110), fill='#8a3a1a', anchor='mm'); d.text((92, 66), '50', font=_font(56), fill='#8a3a1a', anchor='mm'); d.text((470, 236), '€', font=_font(72), fill='#8a3a1a', anchor='mm'); im.save(p)
    return p


def billet(nom, pos, rot=(0, 0, 0), large=.17): return decalque(nom, foncer(_billet(), .80), large, large * 300 / 560, pos, rot, .12)


def tas_billets(n, pos, larg=.42, prof=.22, graine=3):
    g = np.random.default_rng(graine); av = noms(); [billet('tb', (g.uniform(-larg, larg), g.uniform(-prof, prof), .003 + .003 * i), (g.uniform(-3, 3), g.uniform(-3, 3), g.uniform(-60, 60))) for i in range(n)]; return groupe('tas_billets', av, pos)


def enveloppe_abonne(pos, large=.34, cap=0):
    """L'enveloppe du village qui a peur de tout : « Abonnez-vous à la chaîne, sinon il va venir vérifier », le bouton dessiné au stylo."""
    p = f'{TMP}/abonne.png'; os.makedirs(TMP, exist_ok=True); im = Image.new('RGBA', (1400, 900), '#d9a866'); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, 1399, 899], 30, outline='#2b2470', width=26); enc = '#22308a'; r = np.random.default_rng(4)
    for i, (t, s) in enumerate((('Abonnez-vous à la chaîne,', 104), ('sinon il va venir', 104), ('vérifier.', 104))):
        x = 90; f = _font(s)
        for c in t: d.text((x, 90 + 140 * i + r.uniform(-7, 7)), c, font=f, fill=enc); x += d.textlength(c, font=f)
    P = lambda x, y: (x + r.uniform(-6, 6), y + r.uniform(-6, 6)); B = [P(360, 580), P(700, 566), P(1050, 582), P(1062, 700), P(1048, 806), P(690, 816), P(352, 800), P(346, 690), P(360, 580)]; d.polygon(B, fill='#e8404a'); d.line(B, fill='#8a1a24', width=16, joint='curve'); d.text((704, 692), "S'ABONNER", font=_font(112), fill='#ffffff', anchor='mm'); im.save(p)
    return decalque('env_abonne', foncer(p, .78), large, large * 9 / 14, pos, (0, 0, cap), .12)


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


def volet(f, regard, ouvre=42):
    """Gros plan d'un volet entrouvert dans la nuit de la maison : deux yeux ronds dans le noir. regard = [(instant, -1 à 1)…]."""
    mu = MP.matiere('crepi', '#ffd8a0', .8); vb = MP.matiere('planches', '#3f8a7a', .5); no = uni('#0c0a1c', 1); bo = MP.matiere('crepi', '#fff0d0', .5); boite('vo_m', (-3, 0, -2), (-.62, .3, 3), mu, 0); boite('vo_m2', (.62, 0, -2), (3, .3, 3), mu, 0); boite('vo_m3', (-.62, 0, -2), (.62, .3, -.02), mu, 0); boite('vo_m4', (-.62, 0, 1.62), (.62, .3, 3), mu, 0); boite('vo_n', (-.7, .9, -.2), (.7, .95, 1.8), no, 0); [boite('vo_c', a, b, no, 0) for a, b in (((-.7, .3, -.2), (-.62, .95, 1.8)), ((.62, .3, -.2), (.7, .95, 1.8)), ((-.7, .3, 1.62), (.7, .95, 1.8)), ((-.7, .3, -.2), (.7, .95, -.02)))]
    boite('vo_a', (-.78, -.10, -.14), (.78, .06, -.02), bo, .02); boite('vo_l', (-.74, -.05, 1.62), (.74, .06, 1.76), bo, .02)
    for s in (-1, 1):
        av = noms(); boite('vo_v', (0, -.05, 0), (.60, 0, 1.60), vb, .012); [boite('vo_t', (.05, -.075, z), (.55, -.045, z + .10), uni('#2f6a5e', .6), .01) for z in (.22, 1.28)]; [boite('vo_f', (.09 + .11 * i, -.056, .45), (.15 + .11 * i, -.044, 1.15), uni('#2f6a5e', .7), .004) for i in range(4)]; g = groupe('volet', av, (s * .62, 0, 0)); g.scale.x = -s; g.rotation_euler.z = math.radians(ouvre) * s
    bl, pu = uni('#ffffff', .3, 0, .9), uni('#16102c', .3)
    for s in (-1, 1):
        boule('vo_o', (s * .068, .20, .92), .072, bl, (.78, .5, 1.1), 24); p = boule('vo_p', (s * .068, .163, .92), .030, pu, (1, .5, 1.15), 16); x0 = p.location.x
        for t, v in regard: p.location.x = x0 + .024 * v; p.keyframe_insert('location', frame=int(round(f.t(t) * f.fps)) + 1)
        FX._lineaire(p)


# ---------------------------------------------------------------- chapitre 2 : la mère, le coiffeur, la boulangerie
def vue_ville():
    """Une autre ville au crépuscule, pour la fenêtre de la mère (jamais la place de Valbrume)."""
    p = f'{TMP}/vue_ville.png'; os.makedirs(TMP, exist_ok=True)
    if not os.path.exists(p):
        from PIL import ImageFilter
        W = 900; t = np.linspace(0, 1, W)[:, None, None]; a, b = np.array([70, 84, 190]), np.array([255, 178, 130]); im = Image.fromarray(np.uint8(np.repeat(a * (1 - t) + b * t, W, 1))); d = ImageDraw.Draw(im); r = np.random.default_rng(8)
        for k, (c, h0) in enumerate((('#8a78c8', 430), ('#5f58ac', 540), ('#3f3f88', 660))):
            x = -20
            while x < W:
                w = int(r.uniform(70, 130)); h = h0 + int(r.uniform(-70, 60)); d.rectangle([x, h, x + w, W], fill=c); [d.rectangle([x + 14 + 26 * i, h + 20 + 34 * j, x + 28 + 26 * i, h + 38 + 34 * j], fill='#ffe08a') for i in range((w - 20) // 26) for j in range(8) if r.random() < .45]; x += w + int(r.uniform(2, 14))
        im.filter(ImageFilter.GaussianBlur(2.2)).save(p)
    return p


def pile_linge(pos, n=6, graine=1):
    g = np.random.default_rng(graine); av = noms(); [boite('li', (-.17 + g.uniform(-.015, .015), -.12, .055 * i), (.17 + g.uniform(-.015, .015), .12, .055 * i + .052), uni(('#8fc8f0', '#ffd98a', '#f2a0b4', '#ffffff', '#9ad8b0', '#e8763a')[(i + graine) % 6], .9), .022) for i in range(n)]; return groupe('pile_linge', av, pos, g.uniform(-8, 8))


def cheveu(pos):
    av = noms(); tuyau('cv', [(-.030, 0, .012), (-.016, 0, -.004), (0, 0, .002), (.014, 0, .014), (.030, 0, .004)], .0022, uni('#3a2416', .6), 8); return groupe('cheveu', av, pos)


def rideau_fer(f, x, y, ferme, large=1.5, haut=2.45):
    """Rideau de fer d'une boutique : descend d'un coup entre les deux instants de « ferme », rebondit."""
    av = noms(); g1, g2 = uni('#b8c4d4', .4, .5), uni('#8a98ac', .4, .5); [boite('rf', (-large / 2, -.02, .10 * i), (large / 2, .02, .10 * i + .095), (g1, g2)[i % 2], .012) for i in range(int(haut * 10))]; boite('rf_b', (-large / 2 - .03, -.05, -.05), (large / 2 + .03, .05, .05), uni('#5a6478', .5), .02); g = groupe('rideau_fer', av, (x, y, haut))
    a, b = ferme; bouger(g, f, [(a, (x, y, haut + .02)), (b, (x, y, .06))], 'LINEAR'); T = f.t(b); [(setattr(g, 'location', (x, y, .06 + h)), g.keyframe_insert('location', frame=int(round((T + u) * f.fps)) + 1)) for u, h in ((.08, .07), (.17, 0), (.23, .025), (.29, 0))]; FX._lineaire(g); boite('rf_c', (x - large / 2 - .08, y - .10, haut - .03), (x + large / 2 + .08, y + .12, haut + .28), uni('#5a6478', .5), .03); return g


def croissant3d(pos, ech=1.0):
    """Croissant en volume : il tombe au ralenti, il reste par terre."""
    av = noms(); m, k = uni('#eda93f', .5), uni('#c8781e', .6)
    for i in range(9): u = (i - 4) / 4; a = u * 1.35; r = .058 * (1 - .62 * abs(u) ** 1.6); boule('cr', (.13 * math.sin(a), -.10 * (1 - math.cos(a)), 0), r, (m, k)[i % 2], (.72, 1, .92), 18)
    g = groupe('croissant3d', av, pos); g.scale = (ech,) * 3; return g


# ---------------------------------------------------------------- chapitre 3 : la mairie, la rue, la cuisine de Rose, la classe
def kraft(pos, cap=0):
    """La grosse enveloppe à vingt mille euros : épaisse, un billet qui dépasse."""
    av = noms(); boite('kr', (-.20, -.13, 0), (.20, .13, .075), uni('#c8965a', .8), .03); boite('kr_r', (-.19, -.02, .072), (.19, .125, .084), uni('#b07c42', .8), .01); cylindre('kr_c', (0, .0, .080), .022, .022, .010, uni('#e8404a', .5), 18, .003); [billet('kr_b', (-.06 + .05 * i, -.145, .035 + .012 * i), (0, 0, 84 + 9 * i), .15) for i in range(3)]; return groupe('kraft', av, pos, cap)


def fleches(pos, cap=0, textes=('PARTIR', 'PROFITER')):
    """Poteau à deux flèches : la question posée au spectateur."""
    av = noms(); bo = MP.matiere('planches', '#a8602e', .5); cylindre('fl_p', (0, 0, 0), .05, .045, 2.55, bo, 14, .008); boule('fl_b', (0, 0, 2.58), .075, uni('#ffd23a', .3, .4), seg=18)
    for i, (t, c, s, z) in enumerate(((textes[0], '#3f8ed0', -1, 2.18), (textes[1], '#e8503a', 1, 1.70))):
        p = f'{TMP}/fleche{i}.png'; os.makedirs(TMP, exist_ok=True); im = Image.new('RGBA', (1000, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im); Q = [(14, 24), (840, 24), (984, 150), (840, 276), (14, 276)]; Q = Q if s > 0 else [(1000 - x, y) for x, y in Q]; d.polygon(Q, fill=c); d.line(Q + Q[:2], fill='#2b2470', width=22, joint='curve'); d.text((500 - 40 * s, 152), t, font=_font(146), fill='#ffffff', stroke_width=5, stroke_fill='#2b2470', anchor='mm'); im.save(p)
        decalque('fl_t', p, 1.42, .426, (s * .46, -.07, z), (90, 0, 0), .35)
    return groupe('fleches', av, pos, cap)


def the_verse(pos, table=.752):
    """Le thé qui coule à côté de la tasse : un filet et la flaque qui s'étale (bouger la flaque avec quoi='scale')."""
    av = noms(); m = uni('#c8782a', .15, 0, .12); tuyau('th_f', [(0, 0, .30), (.012, 0, .16), (.014, 0, .004)], .010, m, 10); g = groupe('filet_the', av, pos); av = noms(); r = np.random.default_rng(5); n = 40; R = [.13 * (1 + .22 * math.sin(3 * a) + .13 * math.sin(5 * a + 1)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    me = bpy.data.meshes.new('flaque'); me.from_pydata([(R[i] * math.cos(2 * math.pi * i / n), R[i] * math.sin(2 * math.pi * i / n), 0) for i in range(n)], [], [tuple(range(n))]); me.materials.append(m); o = bpy.data.objects.new('flaque', me); bpy.context.scene.collection.objects.link(o); o.location = (0, 0, 0); f = groupe('flaque_the', av, (pos[0], pos[1], table + .004)); return g, f


def tasse3d(pos):
    av = noms(); c = uni('#fff6e2', .3); cylindre('ta_s', (0, 0, 0), .085, .095, .012, c, 30, .004); cylindre('ta_t', (0, 0, .012), .040, .062, .075, c, 30, .005); cylindre('ta_i', (0, 0, .084), .055, .055, .004, uni('#b8702e', .2), 26); tuyau('ta_a', [(.055, 0, .070), (.098, 0, .062), (.092, 0, .034), (.050, 0, .028)], .008, c, 8); cylindre('ta_l', (0, 0, .045), .0565, .0595, .012, uni('#e8709a', .4), 30); return groupe('tasse3d', av, pos)


def classe(f):
    """Un coin de classe d'il y a longtemps : tableau vert à moitié effacé, bureau, pomme. L'origine est au pied du tableau, on filme depuis -Y."""
    p = f'{TMP}/tableau_classe.png'; os.makedirs(TMP, exist_ok=True); im = Image.new('RGB', (1600, 800), '#2f7a5e'); d = ImageDraw.Draw(im); r = np.random.default_rng(2); [d.line([(r.uniform(0, 1600), y), (r.uniform(0, 1600), y + r.uniform(-20, 20))], fill='#36866a', width=26) for y in range(0, 800, 26)]
    d.text((120, 90), 'Lundi', font=_font(130), fill='#fff6e2'); d.line([(120, 250), (520, 250)], fill='#ffb0c0', width=9); d.text((120, 330), 'Le chien mange', font=_font(120), fill='#fff6e2'); d.text((120, 510), 'la sou', font=_font(120), fill='#d8e8dc'); [d.ellipse([560 + 60 * i, 500 + 18 * (i % 3), 860 + 60 * i, 660 + 18 * (i % 2)], fill='#4a9478') for i in range(9)]; im.save(p)
    mu = MP.matiere('crepi', '#ffe0a8', .8); bo = MP.matiere('planches', '#c8803f', .45, (0, 90, 0)); boite('cl_m', (-4, 0, 0), (4, .2, 3.4), mu, 0); boite('cl_s', (-4, -5, -.1), (4, .1, 0), MP.matiere('planches', '#d8a060', .8), 0); boite('cl_l', (-4, -.03, 0), (4, .02, .85), uni('#5aa8b8', .5), .004); boite('cl_c', (-1.72, -.06, 1.0), (1.72, .0, 2.72), bo, .03); from decor_hall_gare import image; image('cl_t', p, 3.2, 1.6, (0, -.066, 1.86), (R90, 0, 0), emit=.2); boite('cl_g', (-1.7, -.16, .96), (1.7, -.02, 1.0), bo, .01); [cylindre('cl_cr', (-.9 + .13 * i, -.10, 1.012), .012, .012, .07, uni(('#ffffff', '#ffb0c0', '#ffe08a')[i % 3], .8), 10, 0, (1, .2, 0)) for i in range(4)]
    boite('cl_b', (1.3, -1.7, .72), (2.7, -.9, .78), bo, .015); [boite('cl_bp', (x, y, 0), (x + .06, y + .06, .72), bo, .005) for x in (1.36, 2.58) for y in (-1.64, -1.02)]; boule('cl_p', (1.75, -1.35, .85), .07, uni('#e8303a', .3), (1, 1, .92), 20); tuyau('cl_q', [(1.75, -1.35, .90), (1.765, -1.35, .955)], .008, uni('#5a3a1e', .7), 6)
    L = [('A', '#e8503a'), ('B', '#3f8ed0'), ('C', '#ffc62e'), ('D', '#4aa85a'), ('E', '#b06aff')]; [image(f'cl_a{i}', DV.affiche(f'abc{i}', [(t, 190, 130)], 260, 260, '#fffaf0', c, c), .34, .34, (-1.36 + .68 * i, -.012, 3.0), (R90, 0, 0), emit=.15) for i, (t, c) in enumerate(L)]
    import decor_fac as FAC; FAC._lampe('cl_h', 120, 3.0, (1, .92, .78), (0, -1.6, 3.4)); FAC._lampe('cl_d', 90, 3.0, (1, .90, .78), (-1.5, -4.2, 2.8), (58, 0, -14)); return {}


# ---------------------------------------------------------------- chapitre 5 : le four qui part, la remorque la nuit
def diable(pos=(0, 0, 0), cap=0):
    """Le diable des déménageurs, sous le four."""
    av = noms(); fe = uni('#e8402e', .35, .4); no = uni('#2b2b40', .5); [tuyau('di_m', [(-.62, s * .30, .06), (-.70, s * .30, 1.55), (-.86, s * .30, 1.72)], .028, fe, 8) for s in (-1, 1)]; [boite('di_t', (-.72, -.30, z), (-.67, .30, z + .05), fe, .01) for z in (.35, .85, 1.35)]; boite('di_p', (-.66, -.36, .02), (.40, .36, .055), fe, .008); [cylindre('di_r', (-.70, s * .42, .15), .15, .15, .08, no, 24, .02, (0, s, 0)) for s in (-1, 1)]
    return groupe('diable', av, pos, cap)


def carton_ouvert(pos, cap=0, n=9, graine=2):
    """Carton rempli d'enveloppes « Pour Lui », les rabats ouverts."""
    av = noms(); g = np.random.default_rng(graine); m, m2 = uni('#c8925a', .8), uni('#a87444', .85); a, b, h = .34, .26, .36
    boite('ct_f', (-a, -b, 0), (a, b, .02), m2, 0); [boite('ct_c', p, q, m, .004) for p, q in (((-a, -b, 0), (a, -b + .02, h)), ((-a, b - .02, 0), (a, b, h)), ((-a, -b, 0), (-a + .02, b, h)), ((a - .02, -b, 0), (a, b, h)))]
    for s in (-1, 1): DV.quad('ct_r', [(-a, s * b, h), (a, s * b, h), (a, s * (b + .17), h - .10), (-a, s * (b + .17), h - .10)][::s], m)
    [dessin('ct_e', (g.uniform(-.16, .16), g.uniform(-.14, .14), h - .04 + g.uniform(0, .10)), .24, (90 + g.uniform(-16, 16), g.uniform(-20, 20), g.uniform(-14, 14)), fonce=.9) for _ in range(n)]; return groupe('carton', av, pos, cap)


def cour_mairie():
    """Derrière la mairie, la nuit : une cour pavée, l'entrée de service et sa lampe, des poubelles. Le mur est au nord (y = 4), on filme depuis le sud."""
    boite('cm_s', (-16, -14, -.1), (16, 4.2, 0), MP.matiere('dalles', '#9a92a8', echelle=1.2), 0); mu = MP.matiere('moellons', '#e8c890', .9); boite('cm_m', (-14, 4, 0), (14, 4.4, 5.4), mu, 0); boite('cm_c', (-14, 3.86, 5.2), (14, 4.4, 5.42), uni('#fbf3e6', .6), .02); boite('cm_b', (-14, 3.92, 0), (14, 4.02, .5), MP.matiere('pierre', '#b8a8a0', .8), 0)
    bl = MP.matiere('planches', '#2f5fb8', .5); boite('cm_p', (-1.75, 3.90, .10), (-.65, 4.0, 2.35), bl, .012); [boite('cm_pc', a, b, uni('#fbf3e6', .6), .01) for a, b in (((-1.90, 3.88, 0), (-1.75, 4.02, 2.50)), ((-.65, 3.88, 0), (-.50, 4.02, 2.50)), ((-1.90, 3.88, 2.35), (-.50, 4.02, 2.52)))]; boite('cm_ma', (-2.0, 3.45, 0), (-.40, 4.0, .10), MP.matiere('pierre', '#c8b8b0', .8), .01); boule('cm_po', (-.78, 3.86, 1.10), .045, uni('#ffd23a', .25, .8), seg=14)
    from decor_hall_gare import image; image('cm_e', DV.affiche('service', [('MAIRIE', 110, 80), ('ENTRÉE DE SERVICE', 58, 180)], 900, 250, '#22409a', '#ffffff', '#ffffff'), 1.6, .444, (-1.2, 3.84, 2.92), (R90, 0, 0), emit=.35)
    for x in (2.6, 5.4, -5.2): boite('cm_v', (x - .55, 3.93, 1.35), (x + .55, 4.01, 2.75), uni('#1c2450', .1, .3), 0); [boite('cm_vc', a, b, uni('#fbf3e6', .6), .008) for a, b in (((x - .62, 3.88, 1.28), (x + .62, 4.0, 1.38)), ((x - .62, 3.88, 2.72), (x + .62, 4.0, 2.82)), ((x - .62, 3.88, 1.3), (x - .52, 4.0, 2.8)), ((x + .52, 3.88, 1.3), (x + .62, 4.0, 2.8)), ((x - .03, 3.9, 1.3), (x + .03, 4.0, 2.8)))]; [boite('cm_vl', (x + s * .98 - .34, 3.88, 1.30), (x + s * .98 + .34, 3.94, 2.78), bl, .012) for s in (-1, 1)]
    for x, c in ((-4.0, '#2f9a5a'), (-3.2, '#ffc62e')): boite('cm_o', (x - .33, 3.10, .08), (x + .33, 3.75, 1.02), uni(c, .5), .05); boite('cm_ot', (x - .36, 3.05, 1.02), (x + .36, 3.80, 1.12), uni(c, .45), .04)
    tuyau('cm_l', [(.45, 3.95, 3.35), (.45, 3.45, 3.55), (.45, 3.25, 3.42)], .03, uni('#22304a', .4, .5), 8); cylindre('cm_la', (.45, 3.25, 3.16), .20, .07, .24, uni('#22304a', .4, .5), 24); boule('cm_lb', (.45, 3.25, 3.14), .09, uni('#ffe0a0', .3, 0, 9), seg=16)
    import decor_fac as FAC; FAC._lampe('cm_1', 330, .5, (1, .78, .46), (.45, 2.9, 3.5), (-14, 0, 0)); FAC._lampe('cm_2', 420, 5.0, (.55, .66, 1), (1, -7, 7.0), (46, 0, 0)); FAC._lampe('cm_3', 460, 3.0, (1, .82, .6), (-5.5, -2.5, 4.2), (38, 0, -50))
    return {'porte_s': (-1.2, 3.1, 0)}


# ---------------------------------------------------------------- chapitre 6 : le dimanche soir sur la place
def sac_ouvert(pos, cap=0, n=16):
    """Le grand sac de sport du maire, ouvert, plein d'enveloppes. Origine au fond."""
    av = noms(); b, b2, cl = uni('#3a56a8', .75), uni('#22356e', .85), uni('#f4f1ea', .6); g = np.random.default_rng(8)
    cylindre('ss_f', (0, 0, 0), .30, .33, .30, b, 40, .05); bpy.context.view_layer.update(); [setattr(o, 'scale', (1.35, .72, 1)) for o in bpy.data.objects if o.name.startswith('ss_f')]
    tuyau('ss_b', [(.445 * math.cos(a), .24 * math.sin(a), .31 + .025 * math.cos(2 * a)) for a in np.linspace(0, 2 * math.pi, 33)], .028, b2, 8); boite('ss_i', (-.36, -.17, .20), (.36, .17, .24), b2, .02)
    [tuyau('ss_a', [(x - .16, s * .235, .14), (x - .13, s * .30, .40), (x, s * .32, .47), (x + .13, s * .30, .40), (x + .16, s * .235, .14)], .018, cl, 8) for s in (-1, 1) for x in (0,)]
    [dessin('ss_e', (g.uniform(-.24, .24), g.uniform(-.08, .08), .33 + g.uniform(0, .08)), .26, (90 + g.uniform(-18, 18), g.uniform(-26, 26), g.uniform(-14, 14)), fonce=.88) for _ in range(n)]; return groupe('sac_ouvert', av, pos, cap)


def table_pliante(pos, cap=0):
    av = noms(); boite('tp_n', (-.62, -.36, .70), (.62, .36, .745), uni('#e6dcd6', .8), .012); boite('tp_t', (-.63, -.375, .36), (.63, -.362, .74), uni('#2f5fb8', .85), .003); [cylindre('tp_p', (x, y, 0), .022, .022, .70, uni('#c8d0e0', .3, .7), 10) for x in (-.55, .55) for y in (-.28, .28)]; return groupe('table_pliante', av, pos, cap)


def cageot(pos, cap=0, fruit='#ff8a2a', n=11, graine=1):
    """Cageot de marché en lattes, plein de fruits."""
    av = noms(); bo = MP.matiere('planches', '#d9a05a', .5); g = np.random.default_rng(graine); boite('cg_f', (-.30, -.20, 0), (.30, .20, .02), bo, .004)
    for z in (.05, .15): [boite('cg_l', p, q, bo, .006) for p, q in (((-.31, -.215, z), (.31, -.20, z + .07)), ((-.31, .20, z), (.31, .215, z + .07)), ((-.315, -.21, z), (-.30, .21, z + .07)), ((.30, -.21, z), (.315, .21, z + .07)))]
    [boule('cg_o', (g.uniform(-.22, .22), g.uniform(-.13, .13), .20 + g.uniform(0, .05)), .068, uni(fruit, .5), (1, 1, .94), 18) for _ in range(n)]; return groupe('cageot', av, pos, cap)


def neige(f, n, zone, t0, duree, haut=7.0, graine=4, large=.38, evite=(), sol=.02):
    """n enveloppes « Pour Lui » qui tombent en tournoyant sur zone = (x0, y0, x1, y1), entre t0 et t0 + durée, puis restent au sol. t0 = None : déjà tombées. evite = [(x, y, rayon)…]."""
    g = np.random.default_rng(graine); m = [dessin('nei', (0, 0, -9), large, emit=.5, fonce=.92), dessin('nei', (0, 0, -9), large, image='pour_lui_farine', emit=.5, fonce=.92)]; m[0].hide_render = m[1].hide_render = True; L = []
    for i in range(n):
        while True:
            x, y = g.uniform(zone[0], zone[2]), g.uniform(zone[1], zone[3])
            if all(math.hypot(x - a, y - b) > r for a, b, r in evite): break
        o = bpy.data.objects.new('neige', m[i % 9 == 0].data); bpy.context.scene.collection.objects.link(o); z = sol + .004 * (i % 7); lac = g.uniform(0, 6.28); fin = (g.uniform(-.09, .09), g.uniform(-.09, .09), lac); L.append(o)
        if t0 is None: o.location = (x, y, z); o.rotation_euler = fin; continue
        t = f.t(t0) + duree * g.random() ** 2; v = g.uniform(1.7, 2.6); d = haut * g.uniform(.75, 1.0) / v; ph, w, a = g.uniform(0, 6.28), g.uniform(2.4, 4.0), g.uniform(.25, .55); o.hide_render = True; o.keyframe_insert('hide_render', frame=1); i0 = int(round(t * f.fps)) + 1; o.hide_render = False; o.keyframe_insert('hide_render', frame=i0)
        for k in range(0, int(d * f.fps) + 3, 3):
            u = min(k / f.fps, d); r = 1 - u / d; b = min(1, r * 4); o.location = (x + a * b * math.sin(w * u + ph), y + a * .6 * b * math.cos(w * u + ph), z + v * (d - u)); o.rotation_euler = (fin[0] + b * .75 * math.cos(w * u + ph), fin[1] + b * .75 * math.sin(w * u * 1.3 + ph), lac + 1.6 * r * d); o.keyframe_insert('location', frame=i0 + k); o.keyframe_insert('rotation_euler', frame=i0 + k)
    return L


def conducteur_echarpe(c):
    """Derrière le pare-brise du camion c : une écharpe orange à pompons, et deux grands yeux inquiets."""
    av = noms(); q = uni('#ff8a2a', .8, 0, .7); y = -.52; tuyau('co_e', [(1.24, y - .26, 1.98), (1.27, y - .12, 1.90), (1.28, y, 1.88), (1.27, y + .12, 1.90), (1.24, y + .26, 1.98)], .062, q, 12); [tuyau('co_p', [(1.27, y + d, 1.90), (1.29, y + d * 1.3, 1.70)], .045, q, 10) for d in (-.07, .07)]; [boule('co_b', (1.31, y + d * 1.4, 1.64), .058, q, seg=16) for d in (-.07, .07)]
    for s in (-1, 1): boule('co_y', (1.17, y + s * .115, 2.24), .10, uni('#ffffff', .4, 0, 1.3), (.35, .8, 1), 22); boule('co_i', (1.215, y + s * .10 + .02, 2.22), .042, uni('#1c1638', .4), (.35, 1, 1), 16)
    g = groupe('conducteur', av); g.parent = c.o; return g


def verser(r, f, cles):
    """La remorque r décolle et se couche sur le flanc : cles = [(instant, x, y, hauteur du saut, roulis°, tangage°, cap°)…], posée sur l'arête qui touche le sol."""
    W, H, k = .98, 1.05, r.o.scale[0]; K = [(f.t(c[0]),) + tuple(c[1:]) for c in cles]; r.o.rotation_mode = 'XYZ'
    for a, b in zip(K, K[1:]):
        n = max(1, round((b[0] - a[0]) * f.fps))
        for i in range(n + 1):
            u = i / n; e = u * u * (3 - 2 * u); v = [p + (q - p) * e for p, q in zip(a[1:], b[1:])]; ro, ta, ca = (math.radians(q) for q in v[3:]); z = max(0.0, max(-(y * math.sin(ro) + h * math.cos(ro)) for y in (-W, W) for h in (0, H))) * k + 1.3 * k * abs(math.sin(ta))
            r.o.location = (v[0], v[1], z + v[2]); r.o.rotation_euler = (ro, ta, ca); fr = int(round((a[0] + i / f.fps) * f.fps)) + 1; r.o.keyframe_insert('location', frame=fr); r.o.keyframe_insert('rotation_euler', frame=fr)
    return r


def carre_propre(f, plage):
    """À la place du four : le mur et le carrelage sont restés neufs, tout le reste a vingt ans de farine et de fumée."""
    x, y0, y1, z1 = -3.375, -.78, .88, 2.16; av = noms(); quad = DV.quad
    quad('cp_h', [(x, y1, 1.02), (x, y0, 1.02), (x, y0, z1), (x, y1, z1)], uni('#fff4dc', .8, 0, .22)); quad('cp_b', [(x + .002, y1, .10), (x + .002, y0, .10), (x + .002, y0, 1.0), (x + .002, y1, 1.0)], uni('#4fc4a4', .7, 0, .16)); boite('cp_s', (-3.36, y0, .002), (-2.12, y1, .012), MP.matiere('damier', '#ffffff', .8, varie=.0, clarte=1.25), 0)
    tuyau('cp_t', [(x + .01, y0, .1), (x + .01, y0, z1), (x + .01, y1, z1), (x + .01, y1, .1)], .012, uni('#8a6a4a', .95), 6); tuyau('cp_t2', [(-3.36, y0, .012), (-2.12, y0, .012), (-2.12, y1, .012), (-3.36, y1, .012)], .010, uni('#8a6a4a', .95), 6); return montrer(groupe('carre_propre', av), f, plage)
