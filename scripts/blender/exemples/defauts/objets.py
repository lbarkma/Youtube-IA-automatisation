"""Objets 3D de la longue « vendre tes défauts » : les défauts vivants dans leur bocal. Le reste (billets, animer, montrer) vient de exemples/peur/objets.py."""
import importlib.util, math, os

import numpy as np

_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'peur', 'objets.py'); _s = importlib.util.spec_from_file_location('objets_peur', _f); OP = importlib.util.module_from_spec(_s); _s.loader.exec_module(OP)
montrer, bouger, saute, decalque, dessin, tas_billets, billet = OP.montrer, OP.bouger, OP.saute, OP.decalque, OP.dessin, OP.tas_billets, OP.billet
from decor_maison_campagne import boite, cylindre, tuyau, uni
from decor_salon_noel import boule
from decor_village import groupe, noms


def retard(pos=(0, 0, 0), ech=1.0, cap=0):
    """Ton retard : une petite boule violette essoufflée, langue pendante, une goutte de sueur et deux petites pattes. Origine = sous les pattes, ~20 cm de haut."""
    av = noms(); v = uni('#9a5ae0', .55, 0, .10); f = uni('#7a3fc4', .6); bl = uni('#ffffff', .25, 0, .15); n = uni('#22183a', .3)
    boule('re_c', (0, 0, .105), .092, v, (1.08, .92, 1.0), 32); [boule('re_o', (s * .062, .0, .188), .026, v, (.8, .6, 1.5), 16) for s in (-1, 1)]; boule('re_v', (0, -.030, .085), .066, uni('#b98af0', .6, 0, .08), (1.0, .85, .85), 24)
    for s in (-1, 1):   # yeux fatigués : la paupière tombe
        boule('re_y', (s * .036, -.072, .135), .028, bl, (1, .6, 1.1), 20); boule('re_p', (s * .034, -.089, .130), .012, n, (1, .5, 1), 14); boule('re_l', (s * .036, -.074, .147), .029, v, (1.06, .68, .75), 18); boule('re_j', (s * .062, -.074, .094), .014, uni('#ff8fc0', .7), (1, .4, .7), 12)
        boule('re_f', (s * .046, -.030, .014), .026, f, (1.1, 1.5, .55), 14); tuyau('re_b', [(s * .084, -.018, .098), (s * .098, -.050, .072), (s * .084, -.078, .050)], .013, v, 10); boule('re_q', (s * .082, -.080, .046), .019, f, seg=14)
    boule('re_m', (0, -.091, .088), .022, uni('#5a1e3a', .6), (1.1, .4, .9), 18); boule('re_t', (.004, -.103, .066), .015, uni('#ff6f8f', .4), (.95, .5, 1.6), 16); boule('re_g', (.088, -.050, .160), .011, uni('#8fd8ff', .1, 0, .25), (1, 1, 1.5), 12)
    o = groupe('retard', av, pos, cap); o.scale = (ech,) * 3; return o


def souffle_court(o, f, a, b, ech=1.0, rythme=2.6, force=.07):
    """La petite bête halète entre a et b : elle se tasse et regonfle (rythme = respirations par seconde)."""
    for i in range(int(f.t(a) * f.fps) + 1, int(f.t(b) * f.fps) + 2): u = math.sin(2 * math.pi * rythme * i / f.fps); o.scale = (ech * (1 - force * .6 * u), ech * (1 - force * .6 * u), ech * (1 + force * u)); o.keyframe_insert('scale', frame=i)


def mot_proprio():
    """Le mot du propriétaire, plein cadre : gros feutre rouge, lignes qui montent, scotch. Rend le chemin de l'image."""
    from PIL import Image, ImageDraw, ImageFilter
    from decor_hall_gare import _font
    im = Image.new('RGBA', (1400, 1050), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon([(24, 40), (1372, 22), (1380, 1022), (18, 1032)], fill='#fffdf2', outline='#2b2470', width=12); [d.line([(60, y), (1340, y - 6)], fill='#d4e4f6', width=4) for y in range(150, 1000, 82)]; R = '#e01e2e'
    for t, s, y, a in (('2 000 € DE LOYER', 138, 200, 2), ('LUNDI MIDI', 210, 440, 3), ('OU JE CHANGE', 128, 690, 2), ('LA SERRURE !', 150, 860, 1)):
        c = Image.new('RGBA', (1400, 320), (0, 0, 0, 0)); ImageDraw.Draw(c).text((700, 160), t, font=_font(s), fill=R, anchor='mm', stroke_width=3, stroke_fill=R); c = c.rotate(a, resample=Image.BICUBIC); im.alpha_composite(c, (0, y - 160))
    d = ImageDraw.Draw(im); d.line([(330, 556), (1080, 530)], fill=R, width=20); d.line([(380, 584), (1030, 562)], fill=R, width=14); d.polygon([(560, 0), (850, 0), (844, 84), (566, 88)], fill=(255, 226, 130, 235))
    p = os.path.join(OP.TMP, 'mot_proprio.png'); os.makedirs(OP.TMP, exist_ok=True); im.save(p); return p


def rangees_billets(pos, rangees=2, par=7, large=.25, cap=0):
    """Des billets bien étalés en éventail sur un comptoir, comme on compte une grosse somme devant quelqu'un."""
    g = np.random.default_rng(5); av = noms()
    for j in range(rangees):
        for i in range(par): billet('rb', ((i - (par - 1) / 2) * large * .36, (j - (rangees - 1) / 2) * large * .60, .004 + .0035 * i + .001 * j), (0, -1.2, g.uniform(-4, 4) + (i - par / 2) * 1.5), large)
    return groupe('rangees', av, pos, cap)
