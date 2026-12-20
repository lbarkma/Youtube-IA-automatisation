"""Contrôle de LISIBILITÉ des plans d'une scène Blender, avant tout rendu (20/12, comparaison TOI « grand-mère » / « talent »).

Bryan : « nous on a tout le temps des gros zooms où on voit rien du tout, alors que lui on comprend toujours bien les plans,
on comprend toujours les situations, c'est toujours cohérent avec l'histoire ». Relevé plan par plan sur 2 min (TOI 61 plans,
talent 75 plans, même rythme de coupe) :
- TOI : ~4 plans sur 10 LARGES (perso en entier + objet + lieu), 1 sur 5 en gros plan de visage, le même angle revient
  (6 fois le plan large du puits en 50 s), l'action se fait AVEC le perso à l'image, caméra à hauteur du perso, pas de zoom ;
- nous : ~1 plan large sur 10, la moitié en têtes qui parlent devant un mur, un nouvel angle à chaque plan, objets seuls
  (la pièce qui brille, le couteau sans personne), contre-plongées, zooms et amorces floues qui cachent l'image.

Règles vérifiées (chaque plan = un marqueur de timeline avec sa caméra, comme Plans / gare_piano / short_note) :
  R1 chaque scène (et le tout début) commence par un plan LARGE où l'on voit le lieu et les persos en entier ;
  R2 au moins 30 % de plans larges / plein pied, au plus 35 % de gros plans de visage, jamais 4 gros plans de suite ;
  R3 un plan sans perso (insert d'objet) est collé à un plan où l'on voit QUI tient / fait l'objet ;
  R4 le sujet n'est pas coupé n'importe comment : en plan moyen la tête est entière (pas de haut de crâne coupé) ;
  R5 caméra à hauteur d'homme : inclinaison ≤ 25° (sauf plongée / vue du ciel voulues) ;
  R6 pas de zoom fort pendant un plan : la taille du sujet à l'écran change de moins de 25 % ;
  R7 amorce propre : un perso au premier plan (de dos, par-dessus l'épaule : TOI le fait souvent) ne couvre jamais la
     tête du sujet et pas plus de 45 % de l'image ;
  R8 on revient aux mêmes angles : dans une scène de 8 plans ou plus, au moins 1 plan sur 3 reprend un angle déjà vu ;
  R9 pas de saut : pendant un plan, aucun perso ni aucune de ses pièces (main, objet tenu) ne se déplace de plus de 0,5 m
     d'une image à l'autre (téléportation = bug d'animation ; TOI n'en a aucun).

Usage :
  from verifier_plans import verifier
  rapport = verifier(scene, persos=[hero_root, gus_root], scenes=[0.0, 31.3], fin=60.0)   # liste de défauts (vide = OK)
  python scripts/blender/verifier_plans.py scene.blend [--persos hero,gus] [--scenes 0,31.3] [--fin 60]
Persos trouvés tout seuls : racines toi_lib.char() (enfant « <nom>_corps ») et objets marqués obj["perso"] = 1 (cartes 2D).
"""
import math
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

LARGE_MAX = 0.62      # perso entier qui tient dans moins de 62 % de la hauteur d'image (pieds visibles) = plan large
GROS_MIN = 2.3        # le perso dépasse 2,3 fois la hauteur d'image = on ne voit que la tête / les épaules
PITCH_MAX = 25.0
ZOOM_MAX = 1.25
AMORCE_MAX = 0.45
SAUT_MAX = 0.5        # m par image
TETE = 0.28           # part haute de la boîte d'un perso = la tête (persos Ifstorm : grosse tête)


def _bbox_monde(root, dg):
    if root.get('boite'):   # carte 2D : le dessin, pas la carte entière (vide au-dessus de la tête)
        x0, z0, x1, z1 = root['boite']
        return [root.matrix_world @ Vector((x, 0, z)) for x in (x0, x1) for z in (z0, z1)]
    pts = []
    for o in [root] + list(root.children_recursive):
        if o.type not in {'MESH', 'CURVE', 'SURFACE', 'META', 'FONT'} or o.hide_render:
            continue
        ev = o.evaluated_get(dg)
        pts += [ev.matrix_world @ Vector(c) for c in ev.bound_box]
    return pts


def _ecran(sc, cam, pts):
    """Boîte du perso à l'écran (x0, y0, x1, y1 en fraction d'image, y vers le haut) + distance ; None s'il est derrière."""
    v = [world_to_camera_view(sc, cam, p) for p in pts]
    v = [p for p in v if p.z > 0.05]
    if not v:
        return None
    return (min(p.x for p in v), min(p.y for p in v), max(p.x for p in v), max(p.y for p in v), min(p.z for p in v))


def _visible(b):
    return b and b[2] > 0.02 and b[0] < 0.98 and b[3] > 0.02 and b[1] < 0.98


def _aire(b):
    return max(0.0, min(1, b[2]) - max(0, b[0])) * max(0.0, min(1, b[3]) - max(0, b[1]))


def _persos_auto():
    """Persos : racines toi_lib.char() (enfant « <nom>_corps ») qui ont un maillage rendu, et tout objet marqué
    obj["perso"] = 1 (cartes 2D de cartes_toi.py)."""
    out = []
    for o in bpy.data.objects:
        if o.parent is not None or o.name.startswith(('pt_', 'vise', 'cam')):
            continue
        toi = o.type == 'EMPTY' and any(c.name == o.name + '_corps' for c in o.children)
        if (toi or o.get('perso')) and any(c.type == 'MESH' and not c.hide_render for c in [o] + list(o.children_recursive)):
            out.append(o)
    return out


def _plans(sc, fin):
    ms = sorted([m for m in sc.timeline_markers if m.camera], key=lambda m: m.frame)
    fps = sc.render.fps / sc.render.fps_base
    end = int(round(fin * fps)) + 1 if fin else sc.frame_end
    return [(m.frame, (ms[i + 1].frame if i + 1 < len(ms) else end), m.camera) for i, m in enumerate(ms)], fps


def _mesure(sc, dg, cam, f, persos):
    sc.frame_set(f)
    out = []
    for r in persos:
        b = _ecran(sc, cam, _bbox_monde(r, dg))
        if _visible(b):
            out.append((r.name, b))
    return out


def sujet(vis):
    """Le sujet du plan : le plus grand perso dont le centre est dans l'image (pas un passant coupé au bord)."""
    c = [nb for nb in vis if 0.04 < (nb[1][0] + nb[1][2]) / 2 < 0.96] or vis
    return max(c, key=lambda nb: nb[1][3] - nb[1][1])


def _pitch(cam):
    d = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    return math.degrees(math.asin(max(-1, min(1, d.z))))


def classe(sc, dg, cam, f, persos, kind=None):
    """large | moyen | gros | objet | dessus — d'après le plus grand perso visible à l'écran."""
    if kind in ('plongee', 'aerien', 'raccord'):
        return 'dessus'
    vis = _mesure(sc, dg, cam, f, persos)
    if not vis:
        return 'objet'
    n, b = sujet(vis)
    h = b[3] - b[1]
    if kind == 'insert':
        return 'objet'
    if b[1] >= -0.08 and b[3] <= 1.02 and h <= LARGE_MAX:
        return 'large'
    if h >= GROS_MIN:
        return 'gros'
    return 'moyen'


def verifier(sc=None, persos=None, scenes=None, fin=None, kinds=None):
    """Renvoie la liste des défauts de lisibilité (texte en français, avec le temps du plan). Vide = plans lisibles."""
    sc = sc or bpy.context.scene
    persos = persos if persos is not None else _persos_auto()
    plans, fps = _plans(sc, fin)
    kinds = kinds or {}
    dg = bpy.context.evaluated_depsgraph_get()
    T = lambda f: (f - 1) / fps
    defauts, classes, angles = [], [], []
    for i, (f0, f1, cam) in enumerate(plans):
        kind = kinds.get(cam.name)
        fm = (f0 + f1) // 2
        c = classe(sc, dg, cam, fm, persos, kind)
        classes.append(c)
        t = f'{T(f0):.1f} s ({cam.name})'
        sc.frame_set(fm)
        if kind not in ('plongee', 'aerien', 'raccord') and abs(_pitch(cam)) > PITCH_MAX:
            defauts.append(f'R5 {t} : caméra penchée de {_pitch(cam):.0f}° (contre-plongée / plongée non voulue) → la mettre à hauteur du perso')
        vis = dict(_mesure(sc, dg, cam, fm, persos))
        if vis and c in ('moyen', 'gros'):
            n, b = sujet(list(vis.items()))
            h = b[3] - b[1]; tete_bas = b[3] - TETE * h
            if b[3] > 1.02 and tete_bas < 0.98 and c == 'moyen':
                defauts.append(f'R4 {t} : tête de {n} coupée en haut de l\'image → reculer ou viser plus haut')
            tete = (b[0], tete_bas, b[2], b[3])
            for n2, b2 in vis.items():
                if n2 == n or b2[4] >= b[4]:
                    continue
                inter = _aire((max(b2[0], tete[0]), max(b2[1], tete[1]), min(b2[2], tete[2]), min(b2[3], tete[3]))) if b2[0] < tete[2] and tete[0] < b2[2] and b2[1] < tete[3] and tete[1] < b2[3] else 0
                if inter > 0.5 * _aire(tete):
                    defauts.append(f'R7 {t} : {n2} au premier plan cache la tête de {n} → décaler la caméra ou {n2}')
                elif _aire(b2) > AMORCE_MAX:
                    defauts.append(f'R7 {t} : {n2} au premier plan couvre {_aire(b2) * 100:.0f} % de l\'image devant {n} → le sortir du cadre')
            a = dict(_mesure(sc, dg, cam, f0 + 1, persos)).get(n); z = dict(_mesure(sc, dg, cam, max(f0 + 1, f1 - 1), persos)).get(n)
            if a and z:
                k = (z[3] - z[1]) / max(1e-6, a[3] - a[1])
                if max(k, 1 / k) > ZOOM_MAX:
                    defauts.append(f'R6 {t} : zoom pendant le plan ({n} {"grossit" if k > 1 else "rapetisse"} ×{max(k, 1 / k):.2f}) → mouvement plus doux (≤ ×{ZOOM_MAX})')
        sc.frame_set(fm)
        angles.append((cam.matrix_world.translation.copy(), cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))))
    # R9 sauts (téléportation) pendant un plan : racine et chaque pièce de chaque perso
    for f0, f1, cam in plans:
        prev = None
        for f in range(f0, f1):
            sc.frame_set(f)
            cur = {o.name: o.matrix_world.translation.copy() for r in persos for o in [r] + list(r.children_recursive) if not o.hide_render}
            if prev:
                for k, v in cur.items():
                    if k in prev and (v - prev[k]).length > SAUT_MAX:
                        defauts.append(f'R9 {T(f):.2f} s : {k} saute de {(v - prev[k]).length:.2f} m en une image (pendant le plan {cam.name}) → bug d\'animation')
                        break
            prev = cur
    # R3 objet seul : un plan voisin montre un perso
    for i, c in enumerate(classes):
        if c == 'objet' and not any(0 <= j < len(classes) and classes[j] in ('large', 'moyen', 'gros') for j in (i - 1, i + 1)):
            defauts.append(f'R3 {T(plans[i][0]):.1f} s : objet seul, et ni le plan d\'avant ni celui d\'après ne montre qui le tient / le fait')
    # par scène : R1, R2, R8
    bornes = sorted(set([0.0] + list(scenes or [])))
    for k, s0 in enumerate(bornes):
        s1 = bornes[k + 1] if k + 1 < len(bornes) else 1e9
        idx = [i for i, (f0, _, _) in enumerate(plans) if s0 - 1e-3 <= T(f0) < s1 - 1e-3]
        if not idx:
            continue
        nom = f'scène {k + 1} ({s0:.1f} s)'
        if classes[idx[0]] not in ('large', 'dessus'):
            defauts.append(f'R1 {nom} : le 1er plan n\'est pas un plan large (on ne voit pas où on est ni qui est là)')
        cs = [classes[i] for i in idx]
        n = len(cs)
        if n >= 6:
            pl = sum(c in ('large', 'dessus') for c in cs) / n; pg = sum(c == 'gros' for c in cs) / n
            if pl < 0.30:
                defauts.append(f'R2 {nom} : {pl * 100:.0f} % de plans larges (TOI ~40 %, minimum 30 %)')
            if pg > 0.35:
                defauts.append(f'R2 {nom} : {pg * 100:.0f} % de gros plans de visage (TOI ~20 %, maximum 35 %)')
        run = 0
        for i in idx:
            run = run + 1 if classes[i] == 'gros' else 0
            if run == 4:
                defauts.append(f'R2 {T(plans[i][0]):.1f} s : 4 gros plans de visage de suite → remettre un plan large')
        if n >= 8:
            repris = 0
            for a, i in enumerate(idx):
                p, d = angles[i]
                if any((p - angles[j][0]).length < 0.6 and d.angle(angles[j][1]) < math.radians(12) for j in idx[:a]):
                    repris += 1
            if repris / n < 1 / 3:
                defauts.append(f'R8 {nom} : seulement {repris} plans sur {n} reprennent un angle déjà vu (TOI revient sans cesse au même plan large) → on se perd')
    return defauts


def bilan(sc=None, persos=None, fin=None, kinds=None):
    """Répartition des plans (pour comparer à TOI : ~40 % large, ~20 % gros plan)."""
    sc = sc or bpy.context.scene
    persos = persos if persos is not None else _persos_auto()
    plans, _ = _plans(sc, fin)
    dg = bpy.context.evaluated_depsgraph_get()
    cs = [classe(sc, dg, cam, (f0 + f1) // 2, persos, (kinds or {}).get(cam.name)) for f0, f1, cam in plans]
    return {c: cs.count(c) for c in ('large', 'moyen', 'gros', 'objet', 'dessus')}


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('blend')
    ap.add_argument('--persos', default='')
    ap.add_argument('--scenes', default='')
    ap.add_argument('--fin', type=float, default=None)
    A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    bpy.ops.wm.open_mainfile(filepath=A.blend)
    ps = [bpy.data.objects[n] for n in A.persos.split(',') if n] or None
    sc_ = [float(x) for x in A.scenes.split(',') if x]
    print('BILAN', bilan(persos=ps, fin=A.fin))
    d = verifier(persos=ps, scenes=sc_, fin=A.fin)
    print('\n'.join(d) if d else 'OK : plans lisibles')
    print(f'{len(d)} défaut(s)')
