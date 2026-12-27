"""Miniature de la longue « dernier humain » : le portique sonne, toi en gros, la peinture qui coule, l'inspecteur choqué.

    PCT=50 /tmp/bv/bin/python miniature/1_image.py P /tmp/mini        # puis python3 miniature/2_texte.py
Mêmes persos, même décor et même moteur que la vidéo : la miniature montre ce qu'on verra (1re scène = le portique).
"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI), str(ICI.parent)]
import bpy
import temps
from temps import D, FPS
import cartes_toi
import decor_ville_robots as V
import roles as RO
from scene_main import Scene

TMP = '/tmp/dh_mini'; JS = TMP + '/p.json'; s = Scene(temps, TMP, format=(1920, 1080)); cartes_toi.INCLINE_MAX = 14.0
V.ville(s.sc, FPS, D, heures=((0, '18:00'),)); V.lumiere(s.sc); V.portique(s.sc, FPS, [(0, 'rouge')])
for o in bpy.data.objects:   # la banderole passerait derrière les étiquettes
    if o.name.startswith('band'): o.hide_render = True
choc = dict(geste=[[0, 'joues']], expr=[[0, 'shock']], jambes=[[0, 'droit']])
RO.figurants()
RO.ecrire(JS, [
    RO.hero(coule=[[-200, 9]], collier='12', geste=[[0, ['hausse', 'coeur']]], expr=[[0, 'shock']], jambes=[[0, 'droit']]),
    RO.inspecteur(geste=[[0, ['repos', 'pointe']]], expr=[[0, 'shock']], jambes=[[0, 'droit']]),
    RO.puce(**choc), RO.klaxon(**choc), RO.turbine(**choc), RO.boulon(**dict(choc, geste=[[0, 'mains_bouche']])), RO.ampoule(**choc),
], D, 3)
POS = {'hero': (-.50, 1.10, 0), 'inspecteur': (.62, 1.22, 0), 'puce': (1.35, 2.6, 0), 'klaxon': (.36, 2.9, 0), 'turbine': (.12, 4.0, 0), 'boulon': (1.75, 3.1, 0), 'ampoule': (-.20, 2.9, 0)}
s.cartes(JS, POS)
V.foule(s.C, RO.figurants(), [p for p in V.file_attente() if p[1] > 4.3], FPS, D, graine=5)
s.plan('mini', (.06, -.50, 1.22), (.06, -.50, 1.22), (.06, 1.15, 1.39), lens=30, focus=s.co('hero'))
s.C.installer()
s.rendre({'hero': (.6, -1.2, 1.4), 'inspecteur': 'hero', **{n: 'hero' for n in ('puce', 'klaxon', 'turbine', 'boulon', 'ampoule')}})
# 2e passe : toi et l'inspecteur seuls sur fond transparent, pour le liseré blanc (2_texte.py)
garde = {o for n in ('hero', 'inspecteur') for o in [s.co(n)] + list(s.co(n).children) if not o.name.startswith('o_')}
for o in list(s.sc.objects):   # retirés, pas cachés : les voyants du portique ont une visibilité animée
    if o.type not in ('CAMERA', 'LIGHT', 'EMPTY') and o not in garde: bpy.data.objects.remove(o)
bpy.app.handlers.frame_change_post.clear()
s.sc.render.film_transparent = True; s.sc.render.image_settings.file_format = 'PNG'; s.sc.render.image_settings.color_mode = 'RGBA'; s.sc.render.filepath = s.out + '/persos.png'
bpy.ops.render.render(write_still=True); print('MASQUE', sorted(o.name for o in garde))
