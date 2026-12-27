"""Physique « dessin animé » des objets (21/12, Bryan : « quand la glace tombe sur la tête du mec elle est intacte,
alors qu'elle devrait s'aplatir, c'est logique »).

RÈGLE GÉNÉRALE : un objet MOU (glace, gâteau, boule de neige, tomate, slime, pâte…) qui tombe ou est lancé ne reste
jamais intact à l'impact. Il s'écrase (squash : aplati sur l'axe du choc, élargi sur les deux autres, avec un léger
rebond), il reste collé sur ce qu'il a touché, et il en part des éclaboussures qui coulent. Un objet DUR rebondit
ou se casse ; jamais un arrêt net sans réaction.

    from physique_toi import ecraser, eclaboussures
    haut = ecraser(boule, f_impact, rayon=0.07, axe=2, signe=+1)   # signe : sens LOCAL qui va vers la surface touchée
    for f, d in haut: ...                                          # décalage du dessus (ex. le cornet posé sur la boule)
    eclaboussures('glace_goutte', centre, 0.2, mat, f_impact)       # gouttes qui apparaissent et coulent
"""
import math
import random

import bpy
from mathutils import Vector

# (images après l'impact, facteur d'écrasement relatif, facteur d'étalement relatif) : écrase fort, rebondit, se pose
_COURBE = ((0, 0.75, 1.12), (2, 1.25, 0.94), (4, 0.92, 1.03), (7, 1.0, 1.0))


def ecraser(ob, f, rayon, axe=2, signe=1, ecrase=0.42, etale=1.6):
    """Écrase l'objet `ob` à l'image f le long de son axe LOCAL `axe` ; le côté `signe` (celui qui touche) ne bouge
    pas. Renvoie [(image, décalage local du côté opposé)] pour faire suivre ce qui est posé dessus."""
    L0 = Vector(ob.location); S0 = Vector(ob.scale)
    def cle(fr, sz, sl):
        s = [S0[i] * sl for i in range(3)]; s[axe] = S0[axe] * sz
        ob.scale = s; ob.keyframe_insert('scale', frame=fr)
        loc = Vector(L0); loc[axe] += signe * rayon * (1 - sz)   # le côté qui touche reste en place
        ob.location = loc; ob.keyframe_insert('location', frame=fr)
    cle(f - 1, 1.0, 1.0)
    haut = [(f - 1, 0.0)]
    for df, kz, kl in _COURBE:
        sz = min(1.0, ecrase * kz); cle(f + df, sz, 1 + (etale - 1) * kl)
        haut.append((f + df, 2 * signe * rayon * (1 - sz)))
    return haut


def suivre(ob, haut, axe=2):
    """Fait suivre à `ob` (posé sur l'objet écrasé) le décalage renvoyé par ecraser()."""
    L0 = Vector(ob.location)
    for fr, d in haut:
        loc = Vector(L0); loc[axe] += d; ob.location = loc; ob.keyframe_insert('location', frame=fr)


def eclaboussures(nom, centre, rayon, mat, f, n=7, taille=0.035, coulure=0.10, duree=48, graine=3):
    """Gouttes du même matériau qui JAILLISSENT à l'impact autour de `centre` (monde), sur un anneau de `rayon`,
    puis coulent de `coulure` m vers le bas pendant `duree` images. Invisibles avant l'impact."""
    import decor_hall_gare as DG
    rnd = random.Random(graine); obs = []
    for k in range(n):
        a = 2 * math.pi * (k + rnd.uniform(-0.3, 0.3)) / n
        r = rayon * rnd.uniform(0.8, 1.1)
        p = Vector(centre) + Vector((math.cos(a) * r, math.sin(a) * r, -rnd.uniform(0.0, 0.04)))
        g = DG.sphere(f'{nom}{k}', taille * rnd.uniform(0.7, 1.3), tuple(p), mat)
        sx = rnd.uniform(1.0, 1.4)
        for fr, s, dz in ((f - 1, 0.0, 0.0), (f, 0.0, 0.0), (f + 2, 1.2, 0.0), (f + 5, 1.0, 0.0),
                          (f + duree, 1.0, -coulure * rnd.uniform(0.6, 1.2))):
            g.scale = (s * sx, s * sx, s * 1.5 if fr > f + 5 else s); g.keyframe_insert('scale', frame=fr)
            g.location = p + Vector((0, 0, dz)); g.keyframe_insert('location', frame=fr)
        obs.append(g)
    return obs
