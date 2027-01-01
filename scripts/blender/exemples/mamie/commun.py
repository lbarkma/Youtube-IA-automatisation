"""Ce qui sert à tous les chapitres de « MAMIE » : les chiffres au-dessus des têtes, la cuisine, la maison dehors, le couloir (une seule façon de les poser)."""
import sys
from pathlib import Path
REPO = str(Path(__file__).resolve().parents[4]); KID, CHI, ASS = 330, 118, 125   # haut de la tête : enfant debout, chignon de Mamie (adulte = 95) ; de combien elle descend assise


def nombres(f, L):
    """Pose les chiffres rouges, orange, verts au-dessus des têtes : L = [(perso, clés, haut, options)]. Instants de mise_en_scene partout."""
    from chiffres_toi import Chiffres, ORANGE, ROUGE, VERT
    N = Chiffres(f.s.sc, f.s.C, REPO, dossier='/tmp/chiffres_mamie', couleur=lambda n: ROUGE if n < 10 else ORANGE if n < 1000 else VERT)
    T = lambda t: f.t(t) if isinstance(t, str) else t
    for q, c, h, k in L: N.poser(q, [(T(t), v) for t, v in c], haut=h, **{'fois': False, **{a: ([(f.t(x) - f.av, f.t(y) - f.av) for x, y in b] if a in ('plages', 'pulse', 'clignote') else b) for a, b in k.items()}})
    N.installer()


def defile(f, a, b, x, y):
    """Clés d'un nombre qui tourne de x à y entre deux instants."""
    from chiffres_toi import roule
    return roule(f.t(a), f.t(b), x, y)


def cuisine(s, f, epoque='adulte', heure='jour', **k):
    import decor_mamie as DM, decor_village_interieurs as VI
    p = DM.cuisine(s.sc, epoque, heure=heure, **k); VI.lumiere(s.sc, 'jour' if heure == 'jour' else 'soir'); return {**p, 'sert': (-.40, 1.50, 0), 'table_n': (.92, 1.42, 0), 'chaud': (1.55, 1.72, 0), 'tete_leo': (-.98, .62, 2.3), 'centre': (.2, -.9, 0), 'sud': (-.2, -1.9, 0), 'evier': (2.30, .55, 0)}


def lieu(s, f, nom, *a, heure='jour', **k):
    """Un lieu de decor_mamie_lieux, avec sa lumière."""
    import decor_mamie_lieux as ML, decor_village as DV, decor_village_interieurs as VI
    p = getattr(ML, nom)(s.sc, *a, **k)
    if nom in ('dehors', 'toit_gerard', 'roule', 'plage', 'parking'): DV.lumiere(s.sc, heure)
    else: VI.lumiere(s.sc, 'jour' if heure == 'jour' else 'soir')
    return p


def dans_voiture(R, haut=.17, enfant=()):
    """Pour voir les gens dans la voiture : pare-brise et lunette retirés, chacun un peu plus haut et devant son dossier. enfant = places des petits (rehausseur)."""
    import bpy
    for o in bpy.data.objects:
        if o.name.split('.')[0] == 'vh_v': o.hide_render = True
    return {**R, **{k: (R[k][0] + (.26 if k != 'arriere' else .10), R[k][1], R[k][2] + haut + (.32 if k in enfant else 0)) for k in ('siege', 'passager', 'arriere')}}


def gerard(s, f, pos, expr=((0, 'juge'),), ech=.40, plages=None, nom='gerard', **k):
    """Gérard le pigeon, posé comme une carte. expr = [(instant, 'juge|rond|dort|fier|triste|indigne')…] ; k = toque / vole [(a, b)…], gonfle / regard / haut [(t, v)…], instants de Film ; plages = quand on le voit."""
    if 2.8 < pos[1] < 3 and 1 < pos[2] < 1.4:   # à la fenêtre de la cuisine : le pot de géraniums du milieu lui laisse la place
        import bpy
        [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.split('.')[0] in ('ge1', 'ge1b', 'ge1p', 'ge1p_1')]
        for o in bpy.data.objects:   # la lumière de la fenêtre l'éblouissait
            if o.type == 'LIGHT' and o.name.split('.')[0] == 'cu_f': o.location.y = 2.3; o.data.energy *= .45
    import json
    T = lambda t: f.t(t) if isinstance(t, str) else t
    d = {'nom': nom, 'espece': 'pigeon', 'expr': [[T(t), e] for t, e in expr], **{q: v if isinstance(v, (str, dict)) else [[T(a), T(b)] for a, b in v] if q in ('toque', 'vole') else [[T(a), b] for a, b in v] for q, v in k.items()}}
    js = f'{s.tmp}/{nom}.json'; json.dump({'fps': 24, 'duree': f.D, 'marge': 250, 'animaux': [d]}, open(js, 'w')); s.animaux(js, {nom: pos}); o = s.co(nom); o.scale = (ech,) * 3
    if plages: s.visible(nom, [(f.t(a) - f.av, f.t(b) - f.av) for a, b in plages])
    return o


def defauts(nom):
    """Un module de la longue « DÉFAUTS » (lieux : l'appartement et le palier ; objets : écran de téléphone, mains…)."""
    import importlib.util
    q = importlib.util.spec_from_file_location('def_' + nom, str(Path(__file__).resolve().parents[1] / 'defauts' / f'{nom}.py')); m = importlib.util.module_from_spec(q); q.loader.exec_module(m); return m


def cuisine_eteinte():
    """Vue du dehors, la nuit : la fenêtre de la cuisine n'est plus éclairée (l'ampoule est « morte »)."""
    import bpy
    from decor_maison_campagne import uni
    for o in bpy.data.objects:
        n = o.name.split('.')[0]
        if n in ('ki_l', 'ki_l2'): o.data.energy, o.data.color = 2.5, (.50, .60, 1)
        elif n in ('ki_f', 'ki_c', 'su_a'): o.data.materials.clear(); o.data.materials.append(uni('#5a608c' if n != 'su_a' else '#b8b4c0', .9))


def lampe(s, f, pos, force, taille=.6, coul='#a8c0ff', plages=None):
    """Une petite source douce (lune, lampe torche, ampoule) ; plages = instants où elle est allumée."""
    import bpy
    L = bpy.data.lights.new('lampe_p', 'AREA'); L.energy, L.size = force, taille; L.color = tuple((int(coul[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)); o = bpy.data.objects.new('lampe_p', L); s.sc.collection.objects.link(o); o.location = pos; import mathutils; o.rotation_euler = (mathutils.Vector((0, .6, .9)) - mathutils.Vector(pos)).to_track_quat('-Z', 'Y').to_euler() if pos[2] < 2.0 else (0, 0, 0)
    if plages:
        import objets as O
        O.montrer(o, f, *plages)
    return o
