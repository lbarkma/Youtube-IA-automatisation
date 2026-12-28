"""Squelette d'une scène de Short faite à la main (commun à tous les Shorts) : visibilité, cartes, plans, regards, rendu.

    from scene_main import contextlib, Scene
    s = Scene(temps_module, tmp='/tmp/secrets')          # lit la caméra et la sortie dans sys.argv (3_scene.py CAM SORTIE)
    if s.dec == 'A': …décor…; s.cartes('/tmp/secrets/p_A.json', {'hero': (x, y, z), …}); s.plan('a0', p0, p1, vise, lens=34, focus=s.co('hero'))
    s.C.installer(); X = Chiffres(s.sc, s.C, s.repo, …); X.poser(…)
    s.rendre(VISE, X)                                     # VISE = {perso: cible ou [[t, cible], …]}

Variables : FR=1,2,… (images) ou PLAN=a1,d2:.9 (essais), PCT, ECH, DEBRUIT=FAST, SAUVE=scene.blend.
ECH=5 DEBRUIT=FAST : presque 2 fois plus rapide (67 → 37 s en 1080p), écart invisible à l'œil (comparé le 27/12, écart moyen 1,8/255).
HAUT=hauteurs_A.json : ne rend rien, écrit la hauteur des sous-titres de chaque plan (à passer à final_short.assembler).
"""
import contextlib, json, os, subprocess, sys
from pathlib import Path

import bpy
from mathutils import Vector

import cartes_toi
from cartes_toi import Cartes
from plans_toi import Plans


@contextlib.contextmanager
def sans_decor(sc, vise):
    """Met de côté le décor immobile pendant la lecture de la frise (frame_set sur des milliers d'objets : 1 s par image au lieu de 0,02)."""
    cites = {v for c in vise.values() for v in ([c] if isinstance(c, str) else [k[1] for k in c if isinstance(k[1], str)] if isinstance(c, list) else [])}
    anime = lambda o: o is not None and (o.animation_data is not None or len(o.constraints) > 0 or anime(o.parent))
    fixes = [o for o in sc.objects if o.type in ('MESH', 'CURVE', 'EMPTY', 'LIGHT', 'META', 'FONT') and o.name not in cites and not o.name.startswith('c_') and not anime(o) and not any(anime(c) for c in o.children_recursive)]
    col = bpy.data.collections.new('decor_fixe'); sc.collection.children.link(col); avant = [(o, list(o.users_collection)) for o in fixes]
    for o, cs in avant:
        col.objects.link(o)
        for c in cs: c.objects.unlink(o)
    bpy.context.view_layer.layer_collection.children['decor_fixe'].exclude = True
    try: yield
    finally:
        for o, cs in avant:
            for c in cs: c.objects.link(o)
            col.objects.unlink(o)
        bpy.data.collections.remove(col); bpy.context.view_layer.update()


class Scene:
    def __init__(self, temps, tmp, flou=2.8, format=(720, 1280)):   # format=(1920, 1080) pour une longue
        self.t = temps; self.tmp = tmp; self.dec, self.out = sys.argv[-2:]; self.repo = str(Path(__file__).resolve().parents[2]); os.makedirs(tmp, exist_ok=True); F, D0, D1 = temps.F, temps.DEB, temps.FIN
        if os.environ.get('PLAN'): self.fr = [F(D0[n] + float(k or .55) * (D1[n] - D0[n])) for n, _, k in (p.partition(':') for p in os.environ['PLAN'].split(','))]
        elif os.environ.get('FR'): self.fr = [int(x) for x in os.environ['FR'].split(',')]
        else: self.fr = [F(t + .55 * (D1[n] - t)) for t, s, n in temps.PLANS if s == self.dec and n[:2] != 'i_']
        assert self.fr, f'décor {self.dec} : aucun plan à rendre (lettre absente de temps.py ?)'   # sinon toutes les cartes de la vidéo seraient dessinées
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = self.sc = bpy.context.scene; sc.render.fps = temps.FPS; sc.frame_start, sc.frame_end = 1, temps.N; sc.render.resolution_x, sc.render.resolution_y = format
        self.C = Cartes(sc); self.P = Plans(sc, fps=temps.FPS, flou_toi=flou); self.co = self.C._ob; self.js = []; self.jsa = None

    def cartes(self, js, pos):
        """Dessine la 1re image de chaque perso (taille de la carte) et le pose : pos = {nom: pieds}."""
        cfg = json.load(open(js)); K = f'{self.tmp}/cartes_{self.dec}'; self.js.append(js)
        if not all(os.path.isdir(f"{K}/{p['nom']}") for p in cfg['persos']):
            json.dump(dict(cfg, duree=1 / self.t.FPS), open(js + '.1', 'w')); subprocess.run(['node', self.repo + '/scripts/blender/cartes_toi.js', js + '.1', K], check=True)
        for p in cfg['persos']: self.C.carte(p['nom'], f"{K}/{p['nom']}", pos[p['nom']])

    def animaux(self, js, pos, ombre=.6):
        """Animaux dessinés par animaux_toi.js : posés comme des cartes ; pos = {nom: pattes} ; sens dans le json (« gauche » : [[t, True], …])."""
        cfg = json.load(open(js)); K = f'{self.tmp}/animaux_{self.dec}'; self.jsa = js
        if not all(os.path.isdir(f"{K}/{p['nom']}") for p in cfg['animaux']):
            json.dump(dict(cfg, duree=1 / self.t.FPS), open(js + '.1', 'w')); subprocess.run(['node', self.repo + '/scripts/blender/animaux_toi.js', js + '.1', K], check=True)
        for p in cfg['animaux']:
            ob = self.C.carte(p['nom'], f"{K}/{p['nom']}", pos[p['nom']], ombre=ombre); g = p.get('gauche') or [[0, False]]
            ob['sens'] = [-1 if [v for u, v in g if u <= i / self.t.FPS][-1] else 1 for i in range(self.t.N)]

    def placer(self, nom, cles):
        """Change de place d'un coup à la coupe : cles = [(t, (x, y, z)), …]."""
        ob = self.co(nom)
        for t, p in cles: ob.location = p; ob.keyframe_insert('location', frame=self.t.F(t))
        for fc in self.C._fcs(ob):
            if fc.data_path == 'location': [setattr(k, 'interpolation', 'CONSTANT') for k in fc.keyframe_points]

    def visible(self, nom, plages):
        ob = self.co(nom); F = self.t.F
        for o in [ob] + list(ob.children):
            cles = {1: False}; cles.update({F(b): False for a, b in plages}); cles.update({F(a): True for a, b in plages})
            for f, v in sorted(cles.items()): o.hide_render = not v; o.keyframe_insert('hide_render', frame=f)

    def cacher(self, objs, plages):
        """Cache des objets du décor (une enseigne derrière un chiffre, …) pendant ces plages."""
        F = self.t.F; cles = {1: False}; cles.update({F(b): False for a, b in plages}); cles.update({F(a): True for a, b in plages})
        for o in objs: [(setattr(o, 'hide_render', v), o.keyframe_insert('hide_render', frame=f)) for f, v in sorted(cles.items())]

    def plan(self, n, *a, **k): return self.P.shot(self.t.DEB[n], self.t.FIN[n], *a, **k)

    def hauteurs(self, chiffres, sortie):
        """Écrit {plan: y des sous-titres} : la bande de texte ne couvre jamais un visage, et le moins possible un chiffre (mesuré, pas deviné)."""
        from bpy_extras.object_utils import world_to_camera_view as vue
        sc, F, t = self.sc, self.t.F, self.t; px = self.C.px; res = {}
        ecran = lambda pts: (lambda v: None if min(q.z for q in v) < .05 else (min(q.x for q in v) * 1080, (1 - max(q.y for q in v)) * 1920, max(q.x for q in v) * 1080, (1 - min(q.y for q in v)) * 1920))([vue(sc, sc.camera, p) for p in pts])
        for t0, s, n in t.PLANS:
            if s != self.dec or n[:2] == 'i_': continue
            tetes, nombres = [], []
            for k in (.05, .35, .65, .95):
                sc.frame_set(F(t0 + k * (t.FIN[n] - t0))); bpy.context.view_layer.update()
                for ob in self.C.cartes:
                    if ob.hide_render: continue
                    b = ecran([ob.matrix_world @ Vector((x * px, 0, (975 - y) * px)) for x in (-140, 140) for y in ob.get('tete', (95, 345))])   # tete : haut et bas du visage dans le dessin (un chien : (500, 725))
                    if b and b[2] - b[0] > 90: tetes.append(b)
                for c in (chiffres.liste if chiffres else []):
                    for o in c['obs'].values():
                        if o.scale.x > .001: b = ecran([o.matrix_world @ v.co for v in o.data.vertices]); b and nombres.append(b)
            def cout(y):
                a = lambda b: max(0, min(b[2], 900) - max(b[0], 180)) * max(0, min(b[3], y + 72) - max(b[1], y - 72)) / (720 * 144)
                return 10 * max(map(a, tetes), default=0) + 6 * max(map(a, nombres), default=0) + abs(y - 1500) / 1500
            res[n] = min(range(420, 1621, 20), key=cout); print('SOUS-TITRE', n, res[n], round(cout(res[n]), 2), flush=True)
        json.dump(res, open(sortie, 'w'), indent=1)

    def rendre(self, vise, chiffres=None, profil=.55, bounces=4):
        sc, r, N = self.sc, self.sc.render, self.t.N; seul = sorted(self.fr)
        if self.C.tourner not in bpy.app.handlers.frame_change_post: self.C.installer()   # 27/12 oublié dans un exemple : les cartes restaient tournées comme au dernier plan (persos en lame de couteau)
        if chiffres: chiffres.installer()
        if os.environ.get('HAUT'): return self.hauteurs(chiffres, os.environ['HAUT'])
        with sans_decor(sc, vise):
            for js in self.js: self.C.orienter(vise, js, N, pas=2, seules=seul)
        for js in self.js:   # jamais un profil pur : de 3/4 on voit les deux yeux, donc l'émotion
            cfg = json.load(open(js))
            for p in cfg['persos']:
                if 'orient' in p: p['orient'] = [[min(k, profil), d] for k, d in p['orient']]
            json.dump(cfg, open(js, 'w'))
        ps = [subprocess.Popen(['node', self.repo + '/scripts/blender/cartes_toi.js', js, f'{self.tmp}/cartes_{self.dec}'], env=dict(os.environ, IMAGES=','.join(map(str, seul)))) for js in self.js]
        if self.jsa: ps.append(subprocess.Popen(['node', self.repo + '/scripts/blender/animaux_toi.js', self.jsa, f'{self.tmp}/animaux_{self.dec}'], env=dict(os.environ, IMAGES=','.join(map(str, seul)))))
        assert all(p.wait() == 0 for p in ps); self.C.recharger()
        r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = int(os.environ.get('ECH', 8)); c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.denoising_quality = os.environ.get('DEBRUIT', 'HIGH'); c.max_bounces = bounces; c.diffuse_bounces = 2; c.transparent_max_bounces = 48
        r.use_persistent_data = False; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; r.resolution_percentage = int(os.environ.get('PCT', 100))
        if os.environ.get('SAUVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAUVE'])
        os.makedirs(self.out, exist_ok=True)
        for f in self.fr: sc.frame_set(f); r.filepath = f'{self.out}/f{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('IMG', f, flush=True)
