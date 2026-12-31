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


def dans_voiture(R, haut=.16):
    """Pour voir les gens dans la voiture : pare-brise et lunette retirés, tout le monde assis un peu plus haut. À passer sur le retour de lieu('roule' ou 'garage')."""
    import bpy
    for o in bpy.data.objects:
        if o.name.split('.')[0] == 'vh_v': o.hide_render = True
    return {**R, **{k: (R[k][0], R[k][1], R[k][2] + haut * (1.6 if k == 'arriere' else 1)) for k in ('siege', 'passager', 'arriere')}}
