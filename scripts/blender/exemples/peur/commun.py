"""Ce que les chapitres de « peur à toute la ville » partagent : la foule de la place et ses dispositions, les habitants par lieu."""
import math, random

FOULE = [f'h{i:02d}' for i in range(36)]
OBSTACLES = [(-3.6, 1.4, 2.7), (6.6, 2.6, 1.7), (9.9, 1.2, 1.7), (-8.6, 5.4, 1.6), (-10.6, -5.2, 1.6), (6.8, -5.2, 1.6), (2.3, .6, .75), (-7.4, 3.4, .9), (11.4, 5.0, .9), (-6.6, -5.6, .9), (10.9, -5.4, .9), (-1.4, -4.9, .6), (-6.9, -2.6, 1.0), (-10.4, 2.2, 3.2), (-.7, 8.0, 1.3)]


def place(sc, *a, **k):
    """La place de tout le film : sans l'arbre du sud-est, qui faisait de l'ombre à l'endroit où l'on se gare et bouchait les vues."""
    import bpy, decor_village as DV
    p = DV.place(sc, *a, **k); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('pl4')]; return p


def libre(x, y, pris, ecart=.80): return abs(x) < 11.5 and -8 < y < 7.9 and all(math.hypot(x - a, y - b) > r for a, b, r in OBSTACLES) and all(math.hypot(x - a, y - b) > ecart for a, b in pris)


def arc(centre, n, r0=2.9, r1=7.5, a0=-118, a1=118, graine=3, ecart=.95):
    """n places en arc de cercle au nord de « centre » (la caméra vient du sud) : les plus proches d'abord."""
    g = random.Random(graine); P = []; essais = 0
    while len(P) < n and essais < 20000:
        essais += 1; a = math.radians(g.uniform(a0, a1)); r = r0 + (r1 - r0) * min(1, essais / 1500) * g.random() ** .8; x, y = centre[0] + r * math.sin(a), centre[1] + r * math.cos(a)
        if libre(x, y, P, ecart): P.append((x, y))
    return [(x, y, 0) for x, y in P]


def paquets(n, graine=5):
    """n places par petits groupes de deux ou trois devant les étals : le marché avant que tout s'arrête."""
    g = random.Random(graine); C = [(5.2, .9), (8.6, -.3), (-7.4, 5.9), (-5.6, -.9), (4.7, -4.2), (-8.6, -4.6), (.9, 3.6), (-.6, 5.6), (3.6, 4.4), (-.4, -2.4), (9.0, 4.2), (2.4, -2.2), (7.9, -3.6), (-2.6, -3.2), (4.6, 6.4), (-3.4, 5.6)]; P = []; i = 0
    while len(P) < n and i < 9000:
        c = C[(len(P) // 2) % len(C)] if i % 400 < 300 else g.choice(C); a = g.uniform(0, 6.283); x, y = c[0] + .62 * math.cos(a), c[1] + .62 * math.sin(a); i += 1
        if libre(x, y, P, .72): P.append((x, y))
    return [(x, y, 0) for x, y in P]


def chambre(s, f, humeurs, lampe=True):
    """La chambre au-dessus de la poste, le soir, avec le chat roux sur l'oreiller. humeurs = [[seconde, 'dort' | 'juge' | …]…]."""
    import json, decor_village_interieurs as VI
    p = VI.chambre(s.sc, 'soir', lampe); VI.lumiere(s.sc, 'soir'); js = f'{s.tmp}/chat.json'
    json.dump({'fps': 24, 'duree': f.D, 'marge': 250, 'animaux': [{'nom': 'chat', 'espece': 'chat', 'expr': humeurs, 'queue': [[0, .3]], 'regard': [[0, -1]], 'couleurs': {'poil': '#f2a04a', 'tache': '#c86a1e'}}]}, open(js, 'w'))
    s.animaux(js, {'chat': (2.02, 1.36, .70)}); s.co('chat').scale = (.62,) * 3; return {**p, 'chat_t': (2.02, 1.36, 1.0)}


def bascule(s, f, nom, plages, milieu=.8):
    """Un perso couché ou porté : plages = [(instant a, instant b, position du milieu du corps ou fonction(t), angle)…] ; hors des plages il est debout. À appeler dans « apres »."""
    ob = s.co(nom); ob['milieu'] = milieu; ob['roulis'] = 0.0; ob.keyframe_insert('["roulis"]', frame=1)
    for a, b, pos, angle in plages:
        i0, i1 = (int(round(f.t(q) * f.fps)) + 1 for q in (a, b)); avant = f.pieds(nom, f.t(a) - .1), f.pieds(nom, f.t(b) + .05)
        ob['roulis'] = 0.0; ob.keyframe_insert('["roulis"]', frame=i0 - 1); ob.location = avant[0]; ob.keyframe_insert('location', frame=i0 - 1)
        for i in range(i0, i1): ob['roulis'] = float(angle); ob.keyframe_insert('["roulis"]', frame=i); ob.location = pos((i - 1) / f.fps) if callable(pos) else pos; ob.keyframe_insert('location', frame=i)
        ob['roulis'] = 0.0; ob.keyframe_insert('["roulis"]', frame=i1); ob.location = avant[1]; ob.keyframe_insert('location', frame=i1)


def portes(f, ob, nom, plages, dz=1.0, dy=-.16, dx=0.0):
    """Un objet 3D porté à deux mains par un perso (poses gobelet|gobelet) : il suit ses pieds. plages = [(a, b)…]. À appeler dans « apres »."""
    for a, b in plages:
        for i in range(int(round(f.t(a) * f.fps)) + 1, int(round(f.t(b) * f.fps)) + 1): x, y, z = f.pieds(nom, (i - 1) / f.fps); ob.location = (x + dx, y + dy, z + dz); ob.keyframe_insert('location', frame=i)
