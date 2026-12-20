"""Persos 2D façon TOI dans une scène Blender (20/12) : une CARTE dessinée par perso, posée dans le décor 3D.

Relevé TOI (« grand-mère », « revenir 60 secondes ») : ses persos sont des dessins plats posés dans la 3D, avec une ombre
douce au sol, toujours tournés vers la caméra ; quand un perso plonge, toute la carte bascule. Les images de chaque perso
viennent de scripts/blender/cartes_toi.js (dessin etsi/anim3d/lib/toi2d.js, animation pose à pose).

    from cartes_toi import Cartes
    C = Cartes(bpy.context.scene)
    hero = C.carte('hero', '/tmp/cartes/hero', (1.05, -0.95, 0))            # dossier de PNG 0001.png… (ou un seul PNG)
    gus = C.carte('gus', '/tmp/cartes/gus', (0, -0.6, 0), face_camera=False, yaw_deg=0)   # de dos face au piano
    C.installer()   # cartes tournées vers la caméra active à chaque image (rendu image par image ou animation)

Échelle : la carte fait 1000 px de haut (largeur = celle des PNG, perso au milieu), semelles à y = 975 px ;
PX = 0,00196 m/px → adulte ≈ 1,65 m.
Chaque carte porte obj["perso"] = 1 : scripts/blender/verifier_plans.py la reconnaît comme perso.
"""
import math
import os

import bpy
from mathutils import Vector

PX = 0.00196


def _plan(nom, w, h, z0, plan='XZ'):
    me = bpy.data.meshes.new(nom)
    if plan == 'XZ':
        v = [(-w / 2, 0, z0), (w / 2, 0, z0), (w / 2, 0, z0 + h), (-w / 2, 0, z0 + h)]   # face vers -Y
    else:
        v = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]
    me.from_pydata(v, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    return me


class Cartes:
    def __init__(self, sc, px=PX, emission=0.55):
        self.sc, self.px, self.emission = sc, px, emission
        self.cartes, self.fixes = [], set()
        self._ombre_png = None

    def carte(self, nom, images, pos, face_camera=True, yaw_deg=0.0, ombre=0.75):
        """images = dossier de PNG numérotés (suite animée) ou un PNG. pos = pieds du perso (x, y, z)."""
        seq = os.path.isdir(images)
        first = os.path.join(images, sorted(f for f in os.listdir(images) if f.endswith('.png'))[0]) if seq else images
        n = len([f for f in os.listdir(images) if f.endswith('.png')]) if seq else 0
        from PIL import Image
        with Image.open(first) as im0:
            wpx = 1000.0 * im0.width / im0.height        # largeur de la carte en px de dessin (marges de cartes_toi.js comprises)
        me = _plan('c_' + nom, wpx * self.px, 1000 * self.px, -25 * self.px)
        ob = bpy.data.objects.new('c_' + nom, me); self.sc.collection.objects.link(ob)
        ob.location = pos; ob.rotation_euler = (0, 0, math.radians(yaw_deg)); ob['perso'] = 1
        ob['boite'] = self._boite(images if seq else None, first)   # dessin réel (pas la carte vide) pour verifier_plans
        mat = bpy.data.materials.new('c_' + nom); mat.use_nodes = True; nt = mat.node_tree
        bs = nt.nodes['Principled BSDF']; tx = nt.nodes.new('ShaderNodeTexImage')
        img = bpy.data.images.load(first); tx.image = img; tx.interpolation = 'Cubic'
        if seq:
            img.source = 'SEQUENCE'; tx.image_user.frame_duration = n; tx.image_user.frame_start = 1
            tx.image_user.use_auto_refresh = True
        nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); nt.links.new(tx.outputs['Alpha'], bs.inputs['Alpha'])
        nt.links.new(tx.outputs['Color'], bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value = self.emission   # dessin franc, peu dépendant de la lumière (TOI)
        bs.inputs['Roughness'].default_value = 1.0
        if 'Specular IOR Level' in bs.inputs:
            bs.inputs['Specular IOR Level'].default_value = 0.0
        me.materials.append(mat)
        if ombre:
            self.ombre(ob, ombre)
        self.cartes.append(ob)
        if not face_camera:
            self.fixes.add(ob.name)
        return ob

    def _boite(self, dossier, first):
        """Rectangle du dessin (union de toutes les images, en mètres dans le plan de la carte : x0, z0, x1, z1)."""
        from PIL import Image
        fs = [os.path.join(dossier, f) for f in sorted(os.listdir(dossier)) if f.endswith('.png')][::4] if dossier else [first]
        b = None
        for f in fs:
            im = Image.open(f); bb = im.getchannel('A').getbbox()
            if bb:
                k = 1000.0 / im.height; bb = [v * k for v in bb]; wpx = im.width * k
                if bb[0] < 2 or bb[2] > wpx - 2 or bb[1] < 2:
                    print(f'ATTENTION carte {os.path.basename(f)} : dessin coupé par le bord de la carte')
                b = bb if b is None else [min(b[0], bb[0]), min(b[1], bb[1]), max(b[2], bb[2]), max(b[3], bb[3])]
        if b is None:
            return [-0.3, -0.05, 0.3, 1.9]
        X = lambda px: (px - wpx / 2) * self.px; Z = lambda py: (975 - py) * self.px
        return [X(b[0]), Z(b[3]), X(b[2]), Z(b[1])]

    def ombre(self, ob, w=0.75):
        """Tache d'ombre douce aux pieds (contact au sol), qui suit la carte."""
        if not self._ombre_png:
            from PIL import Image, ImageDraw, ImageFilter
            s = Image.new('RGBA', (256, 128), (0, 0, 0, 0)); ImageDraw.Draw(s).ellipse([28, 28, 228, 100], fill=(20, 10, 40, 150))
            self._ombre_png = os.path.join(bpy.app.tempdir or '/tmp', 'ombre_carte.png'); s.filter(ImageFilter.GaussianBlur(14)).save(self._ombre_png)
        me = _plan('o_' + ob.name, w, w / 2, 0, plan='XY')
        o = bpy.data.objects.new('o_' + ob.name, me); self.sc.collection.objects.link(o)
        o.parent = ob; o.location = (0, 0, 0.012); o.visible_shadow = False
        mat = bpy.data.materials.new('o_' + ob.name); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
        tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(self._ombre_png)
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); df = nt.nodes.new('ShaderNodeBsdfDiffuse')
        df.inputs['Color'].default_value = (0.04, 0.02, 0.06, 1)
        mx = nt.nodes.new('ShaderNodeMixShader'); out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(tx.outputs['Alpha'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(df.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
        me.materials.append(mat)
        return o

    def tourner(self, scene=None, *_):
        """Chaque carte (sauf les fixes) se tourne vers la caméra active, autour de l'axe vertical."""
        sc = scene or self.sc
        for m in sorted(sc.timeline_markers, key=lambda m: m.frame):   # caméra du plan en cours (marqueurs de coupe)
            if m.camera and m.frame <= sc.frame_current:
                sc.camera = m.camera
        cam = sc.camera
        if not cam:
            return
        cp = cam.matrix_world.translation
        # contrechamp : quand la droite de l'écran devient le -X du monde, on retourne les dessins (scale.x = -1) pour qu'un
        # geste ou une marche garde son sens dans le décor (il montre toujours le piano, il marche toujours vers la sortie)
        droite = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
        for ob in self.cartes:
            if ob.name in self.fixes:
                continue
            d = cp - ob.matrix_world.translation
            ob.rotation_euler.z = math.atan2(d.x, -d.y)   # la face (-Y) regarde la caméra : jamais le dos (image en miroir)
            if ob.get('miroir', 1):
                ob.scale.x = -abs(ob.scale.x) if droite.x < 0 else abs(ob.scale.x)

    def retirer_persos_3d(self):
        """Supprime les persos 3D de toi_lib (racine + tout ce qui en dépend, calques de visage compris).
        Un simple hide_render ne suffit pas : les calques yeux/bouches ont un hide_render animé qui les rallume."""
        racines = [o for o in bpy.data.objects if o.parent is None and o.type == 'EMPTY'
                   and any(c.name == o.name + '_corps' for c in o.children)]
        cles = [r.name for r in racines]
        morts = set()
        for r in racines:
            morts.add(r); morts.update(r.children_recursive)
        # calques de visage ou pièces rattachées ailleurs mais nommées d'après le perso (clé_yeux_*, clé_bouche_*, clé_fx_*)
        for o in bpy.data.objects:
            if not o.get('perso') and any(o.name.startswith(k + '_') for k in cles):
                morts.add(o)
        for o in morts:
            bpy.data.objects.remove(o, do_unlink=True)
        return len(morts)

    def installer(self):
        bpy.app.handlers.frame_change_post.append(self.tourner)
        self.tourner(self.sc)
