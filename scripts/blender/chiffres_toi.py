"""Chiffre qui flotte au-dessus de la tête d'un perso (formule NOTE : « 3 000 », « 1 »…), pour les scènes en cartes.

    from chiffres_toi import Chiffres, roule
    N = Chiffres(sc, C, REPO)                                   # C = Cartes (déjà installées : C.installer() avant)
    N.poser('mamie', [(0, '1'), *roule(60.0, 60.8, 1, 10), (61.0, '500')], haut=95)
    N.installer()

- Toujours face à la caméra, jamais en miroir (il n'est pas parenté à la carte, qui se retourne), net avec le visage.
- Il « saute » à chaque changement, flotte un peu, et grossit avec la distance pour rester lisible dans un plan large.
- 1 = rouge, 2-99 = orange, au-delà = vert ; « fois » écrit dessous (le chiffre se comprend sans le son).
- fois = True (« fois »), False (chiffre seul) ou un mot (« mensonges ») ; Chiffres(couleur=f) : f(n) → ROUGE, ORANGE ou VERT.
- « jours », « euros »… perdent leur s tout seuls devant 0 et 1 (0 jour, 1 euro).
- fois = 'secret' : étiquette « SECRET » (texte libre, | = à la ligne) ; couleur(texte) → (clair, foncé) ; clignote = [(t0, t1)] : elle s'allume et s'éteint.
- Un pourcentage s'écrit « 98 % » (fois=False) ; roule(…, suffixe=' %') le fait défiler.
- fois = 'pensee' (nuage rouge), 'pensee_b' (nuage blanc) ou 'dit' (bulle de parole) : | = à la ligne, ~mot = le mot s'efface (29/12, « Mamie penser »).
- cles = [(t, texte), …] ; texte '' = caché. plages = [(t0, t1), …] : visible seulement là (sinon toujours).
"""
import math
import os

import bpy
from mathutils import Matrix, Vector

ROUGE, ORANGE, VERT = ('#ff2f45', '#8e0f2c'), ('#ffb21e', '#a8560a'), ('#4fdc6a', '#126b3a')


def roule(t0, t1, a, b, pas=0.07, suffixe=''):
    """Compteur qui défile de a à b (accélère puis ralentit)."""
    n = max(2, int((t1 - t0) / pas))
    out = []
    for i in range(1, n + 1):
        k = i / n; k = k * k * (3 - 2 * k)
        v = str(int(round(a + (b - a) * k))) + suffixe
        if not out or out[-1][1] != v:
            out.append((t0 + (t1 - t0) * i / n, v))
    return out


def _joli(txt):
    return f'{int(txt):,}'.replace(',', '\u202f') if txt.isdigit() and int(txt) >= 1000 else txt


def _contour(im, xy, t, F, col, sw):
    """Contour épais dont les tout petits trous (boucle du 8, du 9) sont bouchés : sinon un point sombre parasite au milieu du chiffre."""
    from PIL import Image, ImageDraw
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).text(xy, t, font=F, fill=255, anchor='mm', stroke_width=sw, stroke_fill=255)
    fond = m.point(lambda v: 255 if v > 127 else 0); ImageDraw.floodfill(fond, (0, 0), 128); trous = fond.point(lambda v: 255 if v == 0 else 0)
    while trous.getbbox():   # un trou à la fois : bouché s'il est petit
        x0, y0, x1, y1 = trous.getbbox(); ligne = trous.crop((x0, y0, x1, y0 + 1)); x = x0 + ligne.getbbox()[0]; un = trous.copy(); ImageDraw.floodfill(un, (x, y0), 100); un = un.point(lambda v: 255 if v == 100 else 0); b = un.getbbox()
        if min(b[2] - b[0], b[3] - b[1]) < 46: m.paste(255, (b[0] - 3, b[1] - 3, b[2] + 3, b[3] + 3))
        trous.paste(0, None, un)
    im.paste(Image.new('RGBA', im.size, col), (0, 0), m)


def dessiner(txt, police, dossier, fois=True, couleur=None):
    from PIL import Image, ImageDraw, ImageFont
    if txt in ('0', '1') and isinstance(fois, str) and fois.endswith('s'): fois = ' '.join(m.removesuffix('s') for m in fois.split())   # « 0 jour », « 1 euro », « 1 rêve abandonné »
    p = os.path.join(dossier, f"ch_{''.join(c if c.isalnum() else '_%d_' % ord(c) for c in txt)}{'f' if fois is True else ''.join(c for c in fois or '' if c.isalnum())}.png")   # un dossier par vidéo : les couleurs n'entrent pas dans le nom
    n = int(txt.rstrip(' %')) if txt.rstrip(' %').isdigit() else 1
    clair, fonce = couleur(n) if couleur else ROUGE if n <= 1 else ORANGE if n < 100 else VERT
    mot = 'fois' if fois is True else fois or ''
    F = ImageFont.truetype(police, 330); f = ImageFont.truetype(police, 120 if len(mot) < 6 else 104); t = _joli(txt).replace('\u202f', ' ')
    w = int(max(F.getlength(t), f.getlength(mot) if fois else 0)) + 130; h = 560 if fois else 430
    if not os.path.exists(p):
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for dy, col, sw in ((16, '#2b2470', 44), (0, '#2b2470', 40), (0, '#ffffff', 22)):
            _contour(im, (w / 2, 215 + dy), t, F, col, sw)
        d.text((w / 2, 223), t, font=F, fill=fonce, anchor='mm'); d.text((w / 2, 215), t, font=F, fill=clair, anchor='mm')
        if fois:
            _contour(im, (w / 2, 468), mot, f, '#2b2470', 20); d.text((w / 2, 468), mot, font=f, fill='#ffffff', anchor='mm')
        im.save(p)
    return p, w / h


def dessiner_secret(txt, police, dossier, couleur=None, bandeau='SECRET', encre='#2b2470'):
    """Étiquette « SECRET » (ou un autre mot, ex. « RÉSOLUTION ») : bandeau de couleur, puis le secret en une ou deux lignes (coupées par |).
    « Rappelle-moi|§quand t'es arrivé ! » : ce qui suit § prend sa place mais reste invisible (phrase qui s'écrit mot à mot sans que l'étiquette change de taille) ;
    avec ¤ au lieu de §, la suite est écrite en rose très pâle : les mots déjà dits sont en rouge, les autres attendent."""
    from PIL import Image, ImageDraw, ImageFont
    p = os.path.join(dossier, f"se_{''.join(c if c.isalnum() else '_%d_' % ord(c) for c in txt)}.png"); pale = '¤' in txt; txt = txt.replace('¤', '§'); L = txt.replace('§', '').split('|'); vu = len(txt.split('§')[0]) if '§' in txt else 9999
    F = lambda n: ImageFont.truetype(police, n); f = F(150); w = int(max([f.getlength(l) for l in L] + [520, F(84).getlength(bandeau) + 40])) + 130; h = 150 + 160 * len(L) + 70; clair, fonce = couleur(txt) if couleur else ROUGE
    if not os.path.exists(p):
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x1, y1 = w - 12, h - 60
        d.polygon([(w / 2 - 52, y1 - 20), (w / 2 + 52, y1 - 20), (w / 2, h - 2)], fill='#2b2470'); d.rounded_rectangle([12, 14, x1, y1 + 8], 54, fill='#2b2470'); d.rounded_rectangle([28, 28, x1 - 16, y1 - 12], 42, fill='#ffffff'); d.polygon([(w / 2 - 34, y1 - 13), (w / 2 + 34, y1 - 13), (w / 2, h - 26)], fill='#ffffff')
        d.rounded_rectangle([28, 28, x1 - 16, 130], 42, fill=clair, corners=(True, True, False, False)); d.text((w / 2, 80), bandeau, font=F(84), fill='#ffffff', anchor='mm', stroke_width=5, stroke_fill=fonce); n = 0
        for i, l in enumerate(L):
            g = l[:max(0, vu - n)]; n += len(l) + 1
            if pale: d.text((w / 2 - f.getlength(l) / 2, 208 + 152 * i), l, font=f, fill='#eec6cf', anchor='lm')
            if g: d.text((w / 2 - f.getlength(l) / 2, 208 + 152 * i), g, font=f, fill=encre, anchor='lm')
        im.save(p)
    return p, w / h


def dessiner_pensee(txt, police, dossier, genre='pensee'):
    """Bulle de PENSÉE (nuage + petits ronds qui descendent vers la tête). genre : 'pensee' rouge à texte blanc (celle qu'on suit), 'pensee_b' blanche à texte encre
    (la foule), 'dit' : bulle de PAROLE blanche à pointe. | = à la ligne ; ~ devant une ligne = mot qui s'efface (~~ presque parti)."""
    from PIL import Image, ImageDraw, ImageFont
    p = os.path.join(dossier, f"{genre}_{''.join(c if c.isalnum() else '_%d_' % ord(c) for c in txt)}.png"); L = [(l.lstrip('~'), len(l) - len(l.lstrip('~'))) for l in txt.split('|')]; f = ImageFont.truetype(police, 132)
    tw, th = max([f.getlength(l) for l, _ in L] + [190]), 146 * len(L); M = 92; w, h = int(tw + 2 * M + 60), int(th + 2 * M - 20 + 150); y1 = h - 150; fond, encre, pale = ('#e8203a', '#ffffff', ('#f58a98', '#ee5a6c')) if genre == 'pensee' else ('#ffffff', '#2b2470', ('#a8a4cc', '#dcdaee'))
    if not os.path.exists(p):
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = w / 2, y1 / 2
        if genre == 'dit': formes = lambda e: (d.rounded_rectangle([26 - e, 26 - e, w - 26 + e, y1 - 8 + e], 92, fill=C), d.polygon([(cx - 60 - e, y1 - 40), (cx + 44 + e, y1 - 40), (cx - 6, h - 40 + 1.9 * e)], fill=C))
        else:   # nuage : ronds réguliers posés sur le tour d'un rectangle arrondi
            R = 62; a, b = w / 2 - R - 20, y1 / 2 - R - 18; tour = 4 * (a + b); n = max(10, int(tour / 92)); P = []
            for i in range(n):
                q = tour * (i + .5) / n
                for dx, dy, l in ((1, 0, 2 * a), (0, 1, 2 * b), (-1, 0, 2 * a), (0, -1, 2 * b)):
                    if q <= l: P.append((cx + (-a + q if dx > 0 else a - q if dx < 0 else a * dy), cy + (-b + q if dy > 0 else b - q if dy < 0 else -b * dx))); break
                    q -= l
            formes = lambda e: ([d.ellipse([x - R - e, y - R - e, x + R + e, y + R + e], fill=C) for x, y in P], d.rounded_rectangle([cx - a - 20, cy - b - 20, cx + a + 20, cy + b + 20], 40, fill=C), [d.ellipse([cx + u - r - e, y1 + v - r - e, cx + u + r + e, y1 + v + r + e], fill=C) for u, v, r in ((-14, 48, 30), (10, 112, 17))])
        C = '#2b2470'; formes(13); C = fond; formes(0)
        for i, (l, k) in enumerate(L): d.text((cx, cy + 146 * (i - (len(L) - 1) / 2) - 4), l, font=f, fill=pale[k - 1] if k else encre, anchor='mm')
        im.save(p)
    return p, w / h, h / 560


class Chiffres:
    def __init__(self, sc, cartes, repo, dossier='/tmp/chiffres', fps=24, taille=0.46, avance=0.0, couleur=None, bandeau='SECRET', encre='#2b2470'):
        self.encre = encre; self.sc, self.C, self.fps, self.taille = sc, cartes, fps, taille
        self.avance = avance   # 0 à 0,8 : rapproche le chiffre de la caméra sans changer sa taille à l'image (toit, auvent ou poutre qui le couperait)
        self.police = os.path.join(repo, 'assets/fonts/Fredoka-Bold.ttf'); self.dossier = dossier; os.makedirs(dossier, exist_ok=True)
        self.liste = []; self.couleur = couleur; self.bandeau = bandeau   # mot en haut des étiquettes (fois='secret')

    def _plan(self, txt, fois):
        k = 1
        if fois in ('pensee', 'pensee_b', 'dit'): png, r, k = dessiner_pensee(txt, self.police, self.dossier, fois)
        else: png, r = dessiner_secret(txt, self.police, self.dossier, self.couleur, self.bandeau, self.encre) if fois == 'secret' else dessiner(txt, self.police, self.dossier, fois, self.couleur)
        me = bpy.data.meshes.new('ch_' + txt); me.from_pydata([(-r / 2, 0, 0), (r / 2, 0, 0), (r / 2, 1, 0), (-r / 2, 1, 0)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new()
        for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv.data[i].uv = c
        m = bpy.data.materials.new('ch_' + txt); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new
        tx = N('ShaderNodeTexImage'); tx.image = bpy.data.images.load(png, check_existing=True)
        em, tr, mx, out = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial')
        L = nt.links.new
        L(tx.outputs['Color'], em.inputs['Color']); L(tx.outputs['Alpha'], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs['Surface'])
        me.materials.append(m); o = bpy.data.objects.new('ch_' + txt, me); self.sc.collection.objects.link(o)
        o['k'] = k; o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
        return o

    def poser(self, nom, cles, haut=95, plages=None, taille=1.0, fois=True, pulse=(), clignote=(), tremble=()):
        """haut = y (px du dessin) du sommet de la tête ; pulse = [(t0, t1)] : le chiffre bat (danger) ; tremble = [(t0, t1)] : il tremblote (peur)."""
        ob = self.C._ob(nom); cles = sorted((t, str(v)) for t, v in cles)
        obs = {v: self._plan(v, fois) for v in {v for _, v in cles} if v}
        self.liste.append(dict(ob=ob, cles=cles, obs=obs, haut=haut, plages=plages, taille=taille, pulse=pulse, clignote=clignote, tremble=tremble, ph=len(self.liste) * 1.7))

    def maj(self, scene=None, *_):
        sc = scene or self.sc; t = (sc.frame_current - 1) / self.fps; cam = sc.camera
        if not cam:
            return
        M = cam.matrix_world; Rc = M.to_3x3().normalized(); cp = M.translation; haut_cam = Rc @ Vector((0, 1, 0))
        for c in self.liste:
            ob = c['ob']; passe = [(a, v) for a, v in c['cles'] if a <= t + 1e-4]
            v = passe[-1][1] if passe and not ob.hide_render else ''   # perso caché : son chiffre aussi
            if c['plages'] is not None and not any(a <= t < b for a, b in c['plages']):
                v = ''
            if any(a <= t < b and (t - a) % .44 > .28 for a, b in c['clignote']):
                v = ''
            for k, o in c['obs'].items():
                if k != v:
                    o.scale = (0, 0, 0)
            if not v:
                continue
            R = ob.rotation_euler.to_matrix(); px = self.C.px
            tete = ob.location + ob.delta_location + R @ (Vector((0, 0, (975 - c['haut']) * px * ob.scale.z)))
            d = (tete - cp).length; h = self.taille * c['taille'] * max(0.8, min(2.2, 0.72 + 0.13 * d))
            dt = t - passe[-1][0]; rang = len(passe)
            pop = 1.0 if dt > 0.22 else (1 + 0.4 * (1 - dt / 0.22) ** 2 if rang > 1 else 0.3 + 0.7 * min(1, dt / 0.12) + 0.25 * math.sin(math.pi * dt / 0.22))
            if any(a <= t < b for a, b in c['pulse']):
                pop *= 1 + 0.13 * max(0.0, math.sin(t * 2 * math.pi * 1.9)) ** 2
            if len(passe) > 1 and v.replace('~', '') == passe[-2][1].replace('~', ''): pop = 1.0   # le mot s'efface : la bulle ne saute pas
            h1 = h * pop * c['obs'][v]['k']
            base = tete + haut_cam * (0.02 * d ** 0.5 + 0.018 * math.sin(t * 2.4 + c['ph'])) + (cp - tete).normalized() * 0.06
            base = base.lerp(cp, self.avance); h1 *= 1 - self.avance
            o = c['obs'][v]; q = M.inverted() @ base; demi = -q.z * math.tan(cam.data.angle_x / 2) if cam.data.sensor_fit != 'AUTO' or sc.render.resolution_x >= sc.render.resolution_y else -q.z * math.tan(cam.data.angle / 2) * sc.render.resolution_x / sc.render.resolution_y
            r = max(v2.co.x for v2 in o.data.vertices) * 2
            if demi > 0 and abs(q.x) < demi:   # tête dans l'image : le chiffre reste ENTIER à l'écran (réduit s'il est trop large, décalé s'il touche le bord)
                h1 = min(h1, 2 * demi * .90 / r); lim = demi * .97 - h1 * r / 2; base = base + (Rc @ Vector((1, 0, 0))) * (max(-lim, min(lim, q.x)) - q.x)
                dv = demi * sc.render.resolution_y / sc.render.resolution_x   # entier aussi en hauteur : un peu réduit, puis descendu sur les cheveux ; tête coupée = pas de chiffre
                if q.y > dv: o.scale = (0, 0, 0); continue
                h1 = max(h1 * .8, min(h1, dv * .97 - q.y)); base = base + haut_cam * min(0, dv * .97 - h1 - q.y)
            elif demi > 0:   # tête hors du cadre : pas de bout de chiffre qui dépasse au bord de l'image
                o.scale = (0, 0, 0); continue
            tr = Matrix.Identity(4)
            if any(a <= t < b for a, b in c['tremble']): base = base + (Rc @ Vector((math.sin(t * 61), math.sin(t * 47 + 1), 0))) * h1 * .012; tr = Matrix.Rotation(.022 * math.sin(t * 53), 4, 'Z')
            o.matrix_world = Matrix.Translation(base) @ Rc.to_4x4() @ tr @ Matrix.Diagonal((h1, h1, h1, 1))

    def installer(self):
        bpy.app.handlers.frame_change_post.append(self.maj); self.maj(self.sc)
