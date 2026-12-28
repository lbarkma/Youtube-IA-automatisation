"""Plans de caméra façon TOI pour les scènes Blender faites main (relevé de la longue « grand-mère », 20/12).

TOI coupe au même rythme que nous (~30 plans/min) mais avec beaucoup plus de SORTES de plans. Il nous manquait :
- insert()        : très gros plan d'une main ou d'un objet (1 plan sur 4 au début de sa vidéo : le doigt, la montre « 3,5 »),
                    flou très fort derrière, petit travelling avant ;
- plongee()       : vue de dessus (le tapis, la tasse de café), qui tourne doucement ;
- aerien()        : plan d'ensemble vu du ciel qui descend vers le lieu (le village de montagne) = on change de lieu ;
- raccord_forme() : passage d'un plan à l'autre par la forme (la tasse vue d'en haut devient le puits vu d'en haut) :
                    deux plongées, même taille du rond à l'écran à l'instant de la coupe, même rotation qui continue ;
- tremble=        : caméra « à la main » (léger tremblement) pour les moments de panique ou les vidéos filmées.

S'utilise dans un script de scène (comme short_note.py / gare_piano.py), sans dépendre de toi_lib :
    from plans_toi import Plans
    P = Plans(bpy.context.scene, fps=24)
    P.shot(0.0, 2.1, (1, -3, 1.6), (0.9, -2.7, 1.6), (0, 0, 1.3))       # plan classique (comme shot() de short_note)
    P.insert(2.1, 3.0, (0.2, 0.1, 0.95), cote=(0.3, -1, 0.4))           # la montre au poignet de mamie
    P.raccord_forme(12.0, tasse_xyz, 0.045, puits_xyz, 0.75)           # la tasse devient le puits
Chaque appel crée une caméra + un marqueur de timeline (coupe), dans l'ordre des temps.
"""
import math, os
import bpy
from mathutils import Vector


def _ease_all(o, mode="BEZIER"):
    ad = o.animation_data
    if not ad or not ad.action:
        return
    fcs = getattr(ad.action, "fcurves", None)
    if fcs is None:   # Blender 4.4+ : actions en couches
        fcs = [fc for layer in ad.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = mode; kp.easing = "EASE_IN_OUT"


class Plans:
    def __init__(self, sc, fps=24, sensor=36.0, flou_toi=2.8):
        """flou_toi : ouverture max (f/) d'un plan dont la mise au point est sur un perso (None = libre). 2,8 et pas 1,4 :
        21/12 Bryan trouvait l'image « un peu floue » à f/1,4 (décor trop fondu)."""
        self.sc, self.fps, self.sensor, self.flou_toi = sc, fps, sensor, flou_toi
        self.n = 0; self.cuts = []

    def F(self, t):
        return int(round(t * self.fps)) + 1

    # ------------------------------------------------------------------ base
    def _cam(self, lens, fstop, focus_obj=None, focus_dist=None):
        cd = bpy.data.cameras.new(f"pt_cam{self.n}"); cd.lens = lens; cd.sensor_width = self.sensor
        cam = bpy.data.objects.new(f"pt_cam{self.n}", cd); self.sc.collection.objects.link(cam)
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        if focus_obj is not None:
            cd.dof.focus_object = focus_obj
        elif focus_dist is not None:
            cd.dof.focus_distance = focus_dist
        return cam

    def _cut(self, t0, cam):
        assert not self.cuts or t0 >= self.cuts[-1] - 1e-6, f"plans dans le désordre : {t0} après {self.cuts[-1]}"
        m = self.sc.timeline_markers.new(f"pt{self.n}", frame=self.F(t0)); m.camera = cam
        self.cuts.append(t0); self.n += 1

    def _vfov(self, cam):
        r = self.sc.render; ar = r.resolution_x / max(1, r.resolution_y)
        hf = 2 * math.atan(self.sensor / 2 / cam.data.lens)
        return 2 * math.atan(math.tan(hf / 2) / ar) if ar >= 1 else hf

    def tremble(self, cam, amp=0.012, vitesse=6.0):
        """Caméra à la main : bruit sur la position (mètres) et un peu sur la rotation."""
        cam.keyframe_insert("location", frame=self.F(self.cuts[-1] if self.cuts else 0))
        ad = cam.animation_data; fcs = getattr(ad.action, "fcurves", None)
        if fcs is None:
            fcs = [fc for layer in ad.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
        for i, fc in enumerate(fc for fc in fcs if fc.data_path == "location"):
            mod = fc.modifiers.new("NOISE"); mod.scale = self.fps / vitesse; mod.strength = amp * 2; mod.phase = 13 * i + self.n

    def shot(self, t0, t1, p0, p1, look0, look1=None, lens=35, fstop=2.8, focus=None, tremble=0.0, lineaire=False):
        """Plan classique : la caméra va de p0 à p1 en visant look0 → look1 (mise au point sur la cible).
        lineaire=True : vitesse constante (caméra qui suit un objet lancé/qui tombe à vitesse constante ; avec
        l'accélération douce par défaut, l'objet sort du cadre au début et à la fin du plan)."""
        tgt = bpy.data.objects.new(f"pt_vise{self.n}", None); self.sc.collection.objects.link(tgt)
        if focus is not None and focus.get("perso") and self.flou_toi:
            fstop = min(fstop, self.flou_toi)   # 21/12 TOI : perso net, décor derrière flou (sinon le perso fait « collé »)
        cam = self._cam(lens, fstop, focus_obj=focus or tgt)
        for t, p, lk in ((t0, p0, look0), (t1, p1 or p0, look1 or look0)):
            cam.location = p; cam.keyframe_insert("location", frame=self.F(t))
            tgt.location = lk; tgt.keyframe_insert("location", frame=self.F(t))
        _ease_all(cam, "LINEAR" if lineaire else "BEZIER"); _ease_all(tgt, "LINEAR" if lineaire else "BEZIER")
        c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
        self._cut(t0, cam)
        if tremble:
            self.tremble(cam, tremble)
        return cam

    # ------------------------------------------------------------------ plans TOI
    def insert(self, t0, t1, cible, cote=(0.0, -1.0, 0.35), dist=0.32, lens=55, fstop=1.2, push=0.05, taille=None):
        """Très gros plan d'une main / d'un objet. cote = direction d'où on regarde (depuis la cible).
        taille (m) : si donnée, la distance est calculée pour que l'objet remplisse ~60 % de la hauteur de l'image."""
        v = Vector(cote).normalized(); c = Vector(cible)
        if taille:
            cam_tmp = type("C", (), {"data": type("D", (), {"lens": lens})()})()
            dist = taille / 0.6 / 2 / math.tan(self._vfov(cam_tmp) / 2)
        p0 = c + v * dist; p1 = c + v * (dist - push)
        return self.shot(t0, t1, tuple(p0), tuple(p1), tuple(c), lens=lens, fstop=fstop)

    def plongee(self, t0, t1, cible, haut=2.2, tour_deg=8.0, yaw_deg=0.0, lens=30, fstop=4.0, descente=0.15):
        """Vue de dessus qui tourne doucement (et descend un peu). Rotation directe : pas de TRACK_TO à la verticale."""
        cam = self._cam(lens, fstop, focus_dist=haut)
        cx, cy, cz = cible
        for t, k in ((t0, 0.0), (t1, 1.0)):
            cam.location = (cx, cy, cz + haut - descente * k)
            cam.rotation_euler = (0.0, 0.0, math.radians(yaw_deg + tour_deg * k))
            cam.keyframe_insert("location", frame=self.F(t)); cam.keyframe_insert("rotation_euler", frame=self.F(t))
        _ease_all(cam); self._cut(t0, cam)
        return cam

    def aerien(self, t0, t1, centre, rayon=25.0, haut=14.0, azimut_deg=200.0, arrivee=0.55, lens=28, fstop=11.0):
        """Plan d'ensemble vu du ciel : part loin et haut, glisse vers le lieu en descendant (changement de lieu)."""
        cx, cy, cz = centre; a = math.radians(azimut_deg)
        p0 = (cx + rayon * math.sin(a), cy - rayon * math.cos(a), cz + haut)
        p1 = (cx + rayon * arrivee * math.sin(a + 0.15), cy - rayon * arrivee * math.cos(a + 0.15), cz + haut * arrivee)
        return self.shot(t0, t1, p0, p1, (cx, cy, cz), (cx, cy, cz + 0.5), lens=lens, fstop=fstop)

    def raccord_forme(self, t_cut, a, ra, b, rb, avant=1.2, apres=1.4, part=0.42, tour_deg=14.0, lens=30):
        """Plongée sur le rond A (rayon ra) jusqu'à t_cut, puis plongée sur le rond B (rayon rb) : à la coupe, les deux
        ronds ont la même taille à l'écran (part = rayon / demi-hauteur d'image) et la rotation continue."""
        tmp = self._cam(lens, 8.0); vf = self._vfov(tmp); bpy.data.objects.remove(tmp)
        ha = ra / (part * math.tan(vf / 2)); hb = rb / (part * math.tan(vf / 2))
        w0 = tour_deg * avant / (avant + apres)   # même vitesse de rotation des deux côtés de la coupe
        camA = self._cam(lens, 2.0, focus_dist=ha)
        for t, h, yaw in ((t_cut - avant, ha * 1.25, 0.0), (t_cut, ha, w0)):
            camA.location = (a[0], a[1], a[2] + h); camA.rotation_euler = (0, 0, math.radians(yaw))
            camA.keyframe_insert("location", frame=self.F(t)); camA.keyframe_insert("rotation_euler", frame=self.F(t))
        camB = self._cam(lens, 5.6, focus_dist=hb)
        for t, h, yaw in ((t_cut, hb, w0), (t_cut + apres, hb * 1.6, tour_deg)):
            camB.location = (b[0], b[1], b[2] + h); camB.rotation_euler = (0, 0, math.radians(yaw))
            camB.keyframe_insert("location", frame=self.F(t)); camB.keyframe_insert("rotation_euler", frame=self.F(t))
        for c in (camA, camB):
            ad = c.animation_data; fcs = getattr(ad.action, "fcurves", None)
            if fcs is None:
                fcs = [fc for layer in ad.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
            for fc in fcs:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"   # vitesse constante à travers la coupe
        self._cut(t_cut - avant, camA); self._cut(t_cut, camB)
        return camA, camB


def controle(sc, out, pct, vues, format=(720, 1280)):
    """Rendu rapide d'un décor neuf : vues = [(nom, position, cible, focale), …] → out/nom.jpg (à regarder avant d'écrire les plans)."""
    from mathutils import Vector
    os.makedirs(out, exist_ok=True); r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = format; r.resolution_percentage = pct; c = sc.cycles; c.samples = 8; c.use_denoising = True; c.max_bounces = 4; c.diffuse_bounces = 2; r.image_settings.file_format = 'JPEG'
    for n, p, v, l, *f in vues:
        ca = bpy.data.objects.new(n, bpy.data.cameras.new(n)); sc.collection.objects.link(ca); ca.location = p; ca.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); ca.data.lens = l; ca.data.sensor_fit = 'HORIZONTAL'; ca.data.sensor_width = 24; ca.data.clip_start = .01; sc.camera = ca
        if f: sc.frame_set(f[0])
        r.filepath = f'{out}/{n}.jpg'; bpy.ops.render.render(write_still=True)
