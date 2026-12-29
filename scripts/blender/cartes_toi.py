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
from mathutils import Matrix, Vector

PX = 0.00196
# 21/12 Bryan : « on voit parfois que c'est juste un perso en 2D », « quand la caméra se baisse (contre-plongée) on voit
# bien que c'est du 2D ». Une carte vue de biais se tasse (dessin écrasé, tête plus petite que les pieds) : c'est ce qui
# trahit le carton. RÈGLE : une carte est toujours vue de face, à ±BIAIS_MAX près, quel que soit l'angle de la caméra.
INCLINE_MAX = 55.0   # cartes tournées vers la caméra : basculées (autour du point visé par la caméra) jusqu'à 55° pour faire face en plongée/contre-plongée
BIAIS_MAX = 25.0     # cartes fixes (accrochées, couchées, de dos voulu) : ramenées à 25° max de la caméra, autour de leur pivot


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
        n = max(int(f[:-4]) for f in os.listdir(images) if f.endswith('.png') and f[:-4].isdigit()) if seq else 0   # n° max (images partielles)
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
                self._face(ob, cp)
                continue
            base = Vector(ob['base']) if 'avance' in ob else ob.location.copy()   # location : sans le décalage de bascule
            d = cp - base
            ob.rotation_euler.z = math.atan2(d.x, -d.y)   # la face (-Y) regarde la caméra : jamais le dos (image en miroir)
            if 'avance' in ob:   # passe DEVANT un autre perso sans changer à l'écran : glissé vers la caméra le long du rayon
                av = ob['avance']; a = av[max(0, min(len(av) - 1, sc.frame_current - 1))]
                k = max(0.2, 1 - a / max(0.01, d.length))
                ob.location = cp + (base - cp) * k
                ob.scale = (math.copysign(k, ob.scale.x), 1, k)
            # contre-plongée / plongée : la carte bascule pour rester perpendiculaire au regard. Pieds dans le cadre : autour
            # des pieds (ils restent au sol). Pieds hors cadre (gros plan) : autour du point que la caméra VISE, pour que ce
            # qui est cadré ne descende pas et ne sorte pas du net. Passage continu (aucun saut quand les pieds sortent).
            b = ob.get('boite', [0, 0, 0, 1.7]); sz = abs(ob.scale.z)
            pos = ob.location.copy(); dp = cp - pos
            h = self._vise(cam, cp, pos, dp, b[1] * sz, b[3] * sz) * self._pieds_hors(sc, cam, pos)
            dz = cp.z - (pos.z + h); dh = math.hypot(dp.x, dp.y)
            th = math.radians(max(-INCLINE_MAX, min(INCLINE_MAX, -math.degrees(math.atan2(dz, max(0.05, dh))))))
            ob.rotation_euler.x = th; ob.rotation_euler.y = 0; ro = ob.get('roulis', 0)
            Rz = Matrix.Rotation(ob.rotation_euler.z, 3, 'Z'); R = Rz @ Matrix.Rotation(th, 3, 'X')
            ob.delta_location = Rz @ Vector((0, 0, h)) - R @ Vector((0, 0, h))
            if abs(ro) > .5:   # couché ou porté dans les bras : le dessin tourne dans le plan de l'image autour de son milieu, et location = ce milieu
                R = R @ Matrix.Rotation(math.radians(ro), 3, 'Y'); ob.rotation_euler = R.to_euler('XYZ'); ob.delta_location = -(R @ Vector((0, 0, ob.get('milieu', .8) * sz)))
                for ch in ob.children: ch.location.z = -50
            for ch in ob.children if abs(ro) <= .5 else ():   # l'ombre au sol reste à plat, sous les pieds d'origine
                if ch.name.startswith('o_'):
                    ch.rotation_euler.x = -th
                    S = Matrix.Diagonal(Vector(ob.scale))
                    ch.location = (R @ S).inverted() @ (Vector((0, 0, 0.012)) - ob.delta_location)
            if 'sens' in ob:   # orienté par orienter() : retourné quand ce qu'il regarde est à gauche de l'image
                sens = ob['sens']; i = max(0, min(len(sens) - 1, sc.frame_current - 1))
                ob.scale.x = abs(ob.scale.x) * (1 if sens[i] >= 0 else -1)
            elif ob.get('miroir', 1):
                ob.scale.x = -abs(ob.scale.x) if droite.x < 0 else abs(ob.scale.x)

    @staticmethod
    def _pieds_hors(sc, cam, pos):
        """0 = pieds dans le cadre, 1 = pieds sortis d'au moins 30 % de la hauteur d'image (ou derrière la caméra)."""
        from bpy_extras.object_utils import world_to_camera_view
        x, y, z = world_to_camera_view(sc, cam, pos)
        if z <= 0:
            return 1.0
        return max(0.0, min(1.0, max(0.0, -y, x - 1, -x) / 0.3))

    @staticmethod
    def _vise(cam, cp, base, d, bas, haut):
        """Hauteur (m, depuis les pieds) où l'axe de la caméra croise le plan vertical de la carte, bornée au dessin."""
        f = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
        nh = Vector((d.x, d.y, 0))
        if nh.length < 1e-6:
            return (bas + haut) / 2
        nh.normalize(); k = f.dot(nh)
        if k > -1e-3:   # la caméra ne regarde pas vers la carte
            return (bas + haut) / 2
        t = (base - cp).dot(nh) / k
        return max(bas, min(haut, cp.z + t * f.z - base.z))

    def pivot(self, nom, x, y, biais_max=None):
        """Point du dessin (px de cartes_toi.js) qui ne bouge pas quand une carte FIXE est ramenée face à la caméra :
        la main sur la poignée, le dos posé au plafond… biais_max (°) : 180 = jamais ramenée."""
        ob = self._ob(nom); ob['pivot'] = [(x - 300) * self.px, 0.0, (975 - y) * self.px]
        if biais_max is not None:
            ob['biais_max'] = biais_max

    def _face(self, ob, cp):
        """Carte fixe : rotation de départ gardée, sauf si la caméra la voit à plus de biais_max (dessin écrasé) : elle
        tourne alors du surplus, autour de son pivot (par défaut le milieu du dessin)."""
        if 'rot0' not in ob:
            ob['rot0'] = list(ob.rotation_euler)
        anim = ob.animation_data and ob.animation_data.action and any(
            getattr(fc, 'data_path', '') == 'location' for fc in self._fcs(ob))
        if not anim:
            if 'loc0' not in ob:
                ob['loc0'] = list(ob.location)
            L0 = Vector(ob['loc0'])
        else:
            L0 = Vector(ob.location)   # courbes déjà évaluées pour cette image (frame_change_post)
            if 'loc_cle' in ob and (Vector(ob['loc_cle']) - ob.location).length < 1e-5:
                L0 = Vector(ob['loc_dec'])   # même image rappelée : location déjà décalée par nous
        from mathutils import Euler
        R0 = Euler(ob['rot0']).to_matrix()
        S = Matrix.Diagonal(Vector(ob.scale))
        b = ob.get('boite', [0, 0, 0, 1.7])
        p = Vector(ob['pivot']) if 'pivot' in ob else Vector(((b[0] + b[2]) / 2, 0, (b[1] + b[3]) / 2))
        P = L0 + R0 @ (S @ p)
        n0 = R0 @ Vector((0, -1, 0)); v = (cp - P).normalized()
        a = math.degrees(n0.angle(v)); amax = ob.get('biais_max', BIAIS_MAX)
        R = R0
        if amax < a <= 100.0:   # au-delà de 100° la caméra est derrière : carte de dos voulue, on n'y touche pas
            ax = n0.cross(v)
            if ax.length > 1e-6:
                R = Matrix.Rotation(math.radians(a - amax), 3, ax.normalized()) @ R0
        ob.rotation_euler = R.to_euler('XYZ')
        loc = P - R @ (S @ p)
        if anim:
            ob['loc_dec'] = list(L0); ob['loc_cle'] = list(loc)
        ob.location = loc
        for ch in ob.children:   # l'ombre garde son orientation de départ
            if ch.name.startswith('o_'):
                ch.rotation_euler = (R.inverted() @ R0).to_euler('XYZ')

    @staticmethod
    def _fcs(ob):
        a = ob.animation_data.action
        return list(a.fcurves) if hasattr(a, 'fcurves') else [fc for l in a.layers for s in l.strips for bag in s.channelbags for fc in bag.fcurves]

    def orienter(self, cibles, persos_json, nb_images, tete=1.45, fps=24, pas=1, seules=None):
        """RÈGLE (20/12, Bryan : « impressionné mais il ne regarde même pas le piano ») : chaque perso regarde ce qui
        l'intéresse, dans CHAQUE plan. cibles = {nom: cible} ; cible = (x, y, z) fixe, nom d'un autre perso (« c_nom » ou
        « nom »), ou 'marche' (sens de la marche), ou une suite dans le temps [[t, cible], …] (21/12 : il marche, s'arrête,
        puis regarde le piano ; elle regarde son ami puis le piano). Pour chaque image : on passe la caméra du plan, on exprime la direction
        perso → cible dans le repère de la caméra et on en tire
          - sens : +1 cible à droite de l'image, -1 à gauche (la carte est retournée, le dessin est fait « vers la droite »),
          - k : 0 = la cible est vers la caméra (face), 1 = de côté (profil),
          - dos : la cible est presque dans l'axe derrière lui (plus de 150°) → on le voit de dos.
        Écrit "orient": [[k, dos], …] dans persos_json pour cartes_toi.js et obj['sens'] pour tourner().
        pas > 1 (longues scènes dans un grand décor, 21/12 : 1 876 images = 13 min) : la frise n'est évaluée qu'une image
        sur `pas`, plus les deux images de chaque coupe (jamais un regard de l'ancien plan après la coupe) ; les autres
        reprennent la dernière valeur calculée (≤ 0,1 s de retard sur un mouvement lent, invisible).
        seules = images à rendre sur cette machine : la frise n'est évaluée que là (et juste autour, pour le sens de marche).
        Renvoie la liste des persos orientés."""
        import json
        cfg = json.load(open(persos_json))
        par_nom = {o.name[2:]: o for o in self.cartes}
        sc, f0 = self.sc, self.sc.frame_current
        noms = [n for n in cibles if n in par_nom]
        # une seule passe sur la frise (frame_set coûte cher dans un grand décor) : caméra + position de chaque perso
        cams, pos = [], {o.name[2:]: [] for o in self.cartes}
        calc = set(range(1, nb_images + 1, max(1, pas))) | {nb_images}
        for m in sc.timeline_markers:
            calc |= {m.frame - 1, m.frame}
        if seules:
            calc = {g for f in seules for g in (f - pas, f, f + pas) if 1 <= g <= nb_images}
        # morceaux de plan : une même cible dans un même plan → un seul sens de regard (22/12 : cible presque derrière la caméra,
        # la carte se retournait en plein plan). Le sens est lu à la 1re image du morceau, la même pour toutes les machines.
        coupes = sorted({1} | {m.frame for m in sc.timeline_markers if 1 <= m.frame <= nb_images}); debut = {}
        for n in noms:
            c = cibles[n]; bords = set(coupes)
            if isinstance(c, list) and c and isinstance(c[0], (list, tuple)) and len(c[0]) == 2 and not isinstance(c[0][1], (int, float)):
                bords |= {min(nb_images, max(1, math.ceil(tt * fps - 1e-6) + 1)) for tt, _ in c}
            bords = sorted(bords); debut[n] = [max(b for b in bords if b <= f) for f in range(1, nb_images + 1)]
            calc |= {debut[n][f - 1] for f in (seules or range(1, nb_images + 1))}
        for f in range(1, nb_images + 1):
            if f in calc or not cams:
                sc.frame_set(f); self.tourner(sc)
                cams.append(sc.camera.matrix_world.to_3x3().normalized().transposed() if sc.camera else None)
                for o in self.cartes:
                    pos[o.name[2:]].append(o.matrix_world.translation.copy())
            else:
                cams.append(cams[-1])
                for o in self.cartes:
                    pos[o.name[2:]].append(pos[o.name[2:]][-1])
        res = {n: ([], []) for n in noms}
        for i in range(nb_images):
            R = cams[i]
            for n in noms:
                ori, sens = res[n]
                if R is None:
                    ori.append([0, 0]); sens.append(1); continue
                p = pos[n][i] + Vector((0, 0, tete)); c = cibles[n]
                if isinstance(c, list) and c and isinstance(c[0], (list, tuple)) and isinstance(c[0][0], (int, float)) and len(c[0]) == 2 and not isinstance(c[0][1], (int, float)):
                    c = [cc for tt, cc in c if tt <= i / fps][-1] if any(tt <= i / fps for tt, _ in c) else c[0][1]
                if c == 'marche':
                    q = p + (pos[n][min(i + max(1, pas), nb_images - 1)] - pos[n][max(0, i - max(1, pas))]) * 10
                elif isinstance(c, str):
                    c2 = c[2:] if c.startswith('c_') else c
                    q = (pos[c2][i] if c2 in pos else bpy.data.objects[c].matrix_world.translation) + Vector((0, 0, tete))
                else:
                    q = Vector(c)
                v = R @ (q - p)   # repère caméra : x droite, z vers le spectateur
                a = math.degrees(math.atan2(v.x, v.z))
                k0 = debut[n][i] - 1   # même morceau : on garde le sens du début, sauf vrai demi-tour (plus de 30° de l'autre côté)
                sens.append(sens[k0] if k0 < i and c != 'marche' and (abs(a) < 30 or abs(a) > 150) else 1 if v.x >= 0 else -1)
                ori.append([round(min(1.0, abs(a) / 90.0), 3), 1 if abs(a) > 150 else 0])
        sc.frame_set(f0)
        for P in cfg['persos']:
            if P['nom'] in res:
                P['orient'] = res[P['nom']][0]; P['sens'] = res[P['nom']][1]   # sens : pour garder lisible le texte des objets tenus
                par_nom[P['nom']]['sens'] = res[P['nom']][1]
        json.dump(cfg, open(persos_json, 'w'))
        return list(res)

    def avancer(self, nom, plages, metres=0.35, fps=24, rampe=3):
        """Pendant les plages [(t0, t1), …] (s), la carte passe `metres` plus près de la caméra le long du rayon : même
        taille et même place à l'écran, mais dessinée DEVANT les persos voisins (main posée sur l'épaule d'un perso plus
        proche de la caméra, objet tendu par-dessus quelqu'un). Seulement pour un perso immobile."""
        ob = self._ob(nom); n = self.sc.frame_end + 1
        ob['base'] = list(ob.location)
        av = [0.0] * n
        for t0, t1 in plages:
            for f in range(int(t0 * fps) + 1, int(t1 * fps) + 2):
                if 1 <= f <= n:
                    av[f - 1] = metres
        ob['avance'] = av

    def _ob(self, nom):
        for o in self.cartes:
            if o.name in (nom, 'c_' + nom):
                return o
        raise KeyError(nom)

    def point_carte(self, nom, x, y):
        """Point 3D d'un dessin : (x, y) en px du dessin de cartes_toi.js (600 × 1000, centre x = 300, semelles y = 975).
        Repères utiles (adulte de face) : épaules (300 ± 95, 400), mains au repos (300 ± 115, 640), tête (300, 240)."""
        ob = self._ob(nom)
        return ob.matrix_world @ Vector(((x - 300) * self.px, 0, (975 - y) * self.px))

    def atteindre(self, persos_json, gestes, nb_images, fps=24):
        """RÈGLE (21/12, TOI : les persos se TOUCHENT et se passent des objets) : une main va toucher un point précis du
        monde à l'écran, quelle que soit la caméra. gestes = [{qui, bras: 'g'|'d'|None, cible, t0, t1, montee}] où cible =
        (x, y, z) ou (autre_perso, x_px, y_px) (un point de son dessin : épaule, main, tête…) ou une fonction f(frame) → Vector.
        Pour chaque image : rayon caméra → cible, coupé par le plan de la carte → point du dessin en px → opts.reach de toi2d
        (la main y va, le coude se plie). bras None = le bras du côté de la cible dans le dessin. La main part à t0, touche de
        t0 + montee à t1, puis revient (montee = durée de l'aller et du retour, s). pose=True : main POSÉE sur quelqu'un
        (épaule, bras, dos) : le coude se lève et les doigts retombent sur lui, au lieu d'une paume dressée qui ressemble à un coucou. À appeler APRÈS orienter() (la carte peut être retournée). Écrit "atteint" dans persos_json."""
        import json
        cfg = json.load(open(persos_json)); sc, f0 = self.sc, self.sc.frame_current
        par = {P['nom']: P for P in cfg['persos']}
        res = {}
        # seulement les images où un geste est en cours (21/12 : frame_set coûte cher sur une longue scène)
        utiles = set()
        for g in gestes:
            a = max(1, int(g['t0'] * fps)); b = min(nb_images, int((g['t1'] + g.get('montee', 0.3)) * fps) + 3)
            utiles |= set(range(a, b + 1))
        for f in sorted(utiles):
            sc.frame_set(f); self.tourner(sc)
            cam = sc.camera
            if not cam:
                continue
            cp = cam.matrix_world.translation
            for g in gestes:
                if g['qui'] not in par:
                    continue
                t = (f - 1) / fps; m = g.get('montee', 0.25)
                w = max(0.0, min(1.0, (t - g['t0']) / m, (g['t1'] + m - t) / m))   # part à t0, y est de t0 + montee à t1, revient
                if w <= 0:
                    continue
                w = w * w * (3 - 2 * w)   # départ et arrivée en douceur
                c = g['cible']
                q = c(f) if callable(c) else (self.point_carte(c[0], c[1], c[2]) if isinstance(c[0], str) else Vector(c))
                ob = self._ob(g['qui']); M = ob.matrix_world; n = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
                o = M.translation; r = q - cp; den = r.dot(n)
                if abs(den) < 1e-6:
                    continue
                pt = cp + r * ((o - cp).dot(n) / den)
                loc = M.inverted() @ pt
                x, y = 300 + loc.x / self.px, 975 - loc.z / self.px
                i = {'g': 0, 'd': 1}.get(g.get('bras'), 1 if x >= 300 else 0)
                res.setdefault(g['qui'], {})[f] = [i, round(x, 1), round(y, 1), round(w, 3)] + ([1] if g.get('pose') else [])
        sc.frame_set(f0)
        for nom, d in res.items():
            par[nom]['atteint'] = [d.get(f) for f in range(1, nb_images + 1)]
        json.dump(cfg, open(persos_json, 'w'))
        return res

    def recharger(self):
        """Après avoir redessiné les PNG (cartes_toi.js) : relit les images et le rectangle du dessin de chaque carte."""
        for ob in self.cartes:
            mat = ob.data.materials[0]
            for nd in mat.node_tree.nodes:
                if nd.type == 'TEX_IMAGE' and nd.image:
                    nd.image.reload()
                    d = os.path.dirname(bpy.path.abspath(nd.image.filepath))
                    if nd.image.source == 'SEQUENCE':   # le nombre d'images a pu changer (1er passage avec une seule image)
                        nd.image_user.frame_duration = max(int(f[:-4]) for f in os.listdir(d) if f.endswith('.png') and f[:-4].isdigit())
                    ob['boite'] = self._boite(d, bpy.path.abspath(nd.image.filepath))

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
