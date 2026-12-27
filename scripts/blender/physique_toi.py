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


def tissu_tombe(nom, centre, taille, mats, dessous, f0, f1, haut=0.9, bord=None, balance=0.07, graine=5, retire=None):
    """RÈGLE GÉNÉRALE : un TISSU (serviette, nappe, mouchoir, foulard) ne tombe jamais raide comme une planche.
    Il plane en se balançant, les coins en l'air et parcouru d'une vague, puis il épouse ce qu'il recouvre et se pose.

    centre=(x, y, z) du support, taille=(largeur, profondeur), mats=(tissu, liseré), dessous=objets à épouser
    (posés à leur place de repos), f0/f1 = images du lâcher et du contact, bord=(x, y, rayon) : au-delà, le tissu pend.
    retire = image où l'on prend ce qui était dessous : le tissu retombe à plat (il ne garde jamais une bosse vide)."""
    from mathutils.bvhtree import BVHTree
    nx, ny = 44, 34; (cx, cy, cz), (lx, ly) = centre, taille; al = random.Random(graine); ph = [al.uniform(0, 6.28) for _ in range(4)]
    arbres = [BVHTree.FromPolygons([o.matrix_basis @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]) for o in dessous if o.type == 'MESH']
    grille = [(-lx / 2 + lx * i / nx, -ly / 2 + ly * j / ny) for j in range(ny + 1) for i in range(nx + 1)]; larg = nx + 1

    def sol(x, y):
        z = cz
        for a in arbres:
            p = a.ray_cast(Vector((x, y, cz + 1)), Vector((0, 0, -1)))[0]
            if p is not None: z = max(z, p.z)
        return z
    brut = [sol(cx + x, cy + y) for x, y in grille]; h = list(brut)
    for _ in range(14):                                               # le tissu est tendu entre les bosses, jamais plaqué
        h = [max(brut[k], sum(h[m] for m in v) / len(v)) for k, v in
             ((k, [m for m in (k - 1 if k % larg else k, k + 1 if k % larg < nx else k, k - larg if k >= larg else k, k + larg if k + larg < len(h) else k)]) for k in range(len(h)))]
    pose, plat, vagues = [], [], ([], [])
    for k, (x, y) in enumerate(grille):
        u, v = 2 * x / lx, 2 * y / ly
        z = h[k] - cz + .005 + .0035 * math.sin(9 * u + 4 * v + ph[0]) + .003 * math.sin(7 * v - 5 * u + ph[1]) + .012 * max(0, abs(u * v) - .55)
        if bord:
            dep = math.hypot(cx + x - bord[0], cy + y - bord[1]) - bord[2]
            if dep > 0: z -= 1.7 * dep; q = 1 - .55 * dep / max(.001, math.hypot(cx + x - bord[0], cy + y - bord[1])); x, y = (cx + x - bord[0]) * q + bord[0] - cx, (cy + y - bord[1]) * q + bord[1] - cy
        pose.append((x, y, z)); plat.append((x, y, z - h[k] + cz))
        for s, l in zip((1, -1), vagues):                             # en vol : cuvette, coins en l'air, une vague qui passe
            l.append((u * lx / 2 * .86, v * ly / 2 * .88, .055 * (u * u + v * v) + s * .026 * math.sin(3.4 * u + 1.6 * v + ph[2]) + .012 * s * math.cos(4.2 * v + ph[3])))
    me = bpy.data.meshes.new(nom); me.from_pydata(pose, [], [(j * larg + i, j * larg + i + 1, (j + 1) * larg + i + 1, (j + 1) * larg + i) for j in range(ny) for i in range(nx)]); [me.materials.append(m) for m in mats]
    for p in me.polygons:
        j, i = divmod(p.index, nx); p.use_smooth = True; p.material_index = int(len(mats) > 1 and (i in (3, 4, nx - 5, nx - 4) or j in (3, 4, ny - 5, ny - 4)))
    ob = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(ob); ep = ob.modifiers.new('epais', 'SOLIDIFY'); ep.thickness, ep.offset = .004, 1
    ob.shape_key_add(name='pose'); cles = []
    for n, l in zip(('vague_a', 'vague_b'), vagues):
        c = ob.shape_key_add(name=n); [setattr(c.data[i], 'co', p) for i, p in enumerate(l)]; cles.append(c)
    if retire is not None:
        c = ob.shape_key_add(name='a_plat'); [setattr(c.data[i], 'co', p) for i, p in enumerate(plat)]
        for f, v in ((retire - 1, 0), (retire, .25), (retire + 2, .8), (retire + 4, 1.08), (retire + 7, 1)): c.value = v; c.keyframe_insert('value', frame=f)
    n = max(1, f1 - f0)
    for f in range(int(f0) - 1, int(f1) + 9):
        a = min(1, max(0, (f - f0) / n)); r = max(0, f - f1); vol = 1 if f < f1 - 1 else max(0, 1 - (f - f1 + 2) / 5); o = .5 + .5 * math.sin(f * .62)
        cles[0].value, cles[1].value = vol * o, vol * (1 - o); [c.keyframe_insert('value', frame=f) for c in cles]
        b = math.sin(a * 2.2 * math.pi) * (1 - a) ** .5
        ob.location = (cx + balance * b, cy + balance * .4 * math.sin(a * 4) * (1 - a), cz + haut * (1 - a) ** 1.15); ob.rotation_euler = (.10 * b, -.32 * b, .5 * (1 - a)); ob.keyframe_insert('location', frame=f); ob.keyframe_insert('rotation_euler', frame=f)
    return ob
