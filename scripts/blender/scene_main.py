"""Squelette d'une scène de Short faite à la main (commun à tous les Shorts) : visibilité, cartes, plans, regards, rendu.

    from scene_main import Scene
    s = Scene(temps_module, tmp='/tmp/secrets')          # lit la caméra et la sortie dans sys.argv (3_scene.py CAM SORTIE)
    if s.dec == 'A': …décor…; s.cartes('/tmp/secrets/p_A.json', {'hero': (x, y, z), …}); s.plan('a0', p0, p1, vise, lens=34, focus=s.co('hero'))
    s.C.installer(); X = Chiffres(s.sc, s.C, s.repo, …); X.poser(…)
    s.rendre(VISE, X)                                     # VISE = {perso: cible ou [[t, cible], …]}

Variables : FR=1,2,… (images) ou PLAN=a1,d2:.9 (essais), PCT, ECH, SAUVE=scene.blend.
"""
import json, os, subprocess, sys
from pathlib import Path

import bpy

import cartes_toi
from cartes_toi import Cartes
from plans_toi import Plans


class Scene:
    def __init__(self, temps, tmp, flou=2.8):
        self.t = temps; self.tmp = tmp; self.dec, self.out = sys.argv[-2:]; self.repo = str(Path(__file__).resolve().parents[2]); os.makedirs(tmp, exist_ok=True); F, D0, D1 = temps.F, temps.DEB, temps.FIN
        if os.environ.get('PLAN'): self.fr = [F(D0[n] + float(k or .55) * (D1[n] - D0[n])) for n, _, k in (p.partition(':') for p in os.environ['PLAN'].split(','))]
        elif os.environ.get('FR'): self.fr = [int(x) for x in os.environ['FR'].split(',')]
        else: self.fr = [F(t + .55 * (D1[n] - t)) for t, s, n in temps.PLANS if s == self.dec and n[:2] != 'i_']
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = self.sc = bpy.context.scene; sc.render.fps = temps.FPS; sc.frame_start, sc.frame_end = 1, temps.N; sc.render.resolution_x, sc.render.resolution_y = 720, 1280
        self.C = Cartes(sc); self.P = Plans(sc, fps=temps.FPS, flou_toi=flou); self.co = self.C._ob; self.js = []

    def cartes(self, js, pos):
        """Dessine la 1re image de chaque perso (taille de la carte) et le pose : pos = {nom: pieds}."""
        cfg = json.load(open(js)); K = f'{self.tmp}/cartes_{self.dec}'; self.js.append(js)
        if not all(os.path.isdir(f"{K}/{p['nom']}") for p in cfg['persos']):
            json.dump(dict(cfg, duree=1 / self.t.FPS), open(js + '.1', 'w')); subprocess.run(['node', self.repo + '/scripts/blender/cartes_toi.js', js + '.1', K], check=True)
        for p in cfg['persos']: self.C.carte(p['nom'], f"{K}/{p['nom']}", pos[p['nom']])

    def visible(self, nom, plages):
        ob = self.co(nom); F = self.t.F
        for o in [ob] + list(ob.children):
            cles = {1: False}; cles.update({F(b): False for a, b in plages}); cles.update({F(a): True for a, b in plages})
            for f, v in sorted(cles.items()): o.hide_render = not v; o.keyframe_insert('hide_render', frame=f)

    def plan(self, n, *a, **k): return self.P.shot(self.t.DEB[n], self.t.FIN[n], *a, **k)

    def rendre(self, vise, chiffres=None, profil=.55, bounces=4):
        sc, r, N = self.sc, self.sc.render, self.t.N; seul = sorted(self.fr)
        if chiffres: chiffres.installer()
        for js in self.js: self.C.orienter(vise, js, N, pas=2, seules=seul)
        for js in self.js:   # jamais un profil pur : de 3/4 on voit les deux yeux, donc l'émotion
            cfg = json.load(open(js))
            for p in cfg['persos']:
                if 'orient' in p: p['orient'] = [[min(k, profil), d] for k, d in p['orient']]
            json.dump(cfg, open(js, 'w'))
        ps = [subprocess.Popen(['node', self.repo + '/scripts/blender/cartes_toi.js', js, f'{self.tmp}/cartes_{self.dec}'], env=dict(os.environ, IMAGES=','.join(map(str, seul)))) for js in self.js]
        assert all(p.wait() == 0 for p in ps); self.C.recharger()
        r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = int(os.environ.get('ECH', 8)); c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.max_bounces = bounces; c.diffuse_bounces = 2; c.transparent_max_bounces = 16
        r.use_persistent_data = False; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; r.resolution_percentage = int(os.environ.get('PCT', 100))
        if os.environ.get('SAUVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAUVE'])
        os.makedirs(self.out, exist_ok=True)
        for f in self.fr: sc.frame_set(f); r.filepath = f'{self.out}/f{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('IMG', f, flush=True)
