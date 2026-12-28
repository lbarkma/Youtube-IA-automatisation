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
