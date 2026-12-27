# Hall de gare façon TOI (20/12, retour de Bryan sur le test des persos 2D) :
# « on est dans une gare mais on dirait qu'on est à ciel ouvert, les décors sont mal travaillés, pas assez de détails ;
#   chez TOI il y a à chaque fois énormément d'éléments ; nos couleurs sont plus sombres, les siennes plus vives ».
#
# Relevé sur des photos de vraies gares (Paris-Est, Bordeaux, Strasbourg) : grande verrière à treillis de fer, pignon vitré,
# arcades de pierre avec boutiques éclairées (café, presse, boulangerie, fleuriste, guichets), tableaux des départs suspendus,
# horloge, panneaux bleus suspendus (voies, sortie, métro), bornes, composteurs jaunes, distributeurs, bancs, plantes,
# poubelles à sac transparent, chariots, affiches, lampes. Le plafond n'est JAMAIS le ciel : la verrière se voit (verre dépoli
# lumineux + fers) mais laisse passer le soleil (taches de lumière au sol, comme chez TOI).
#
# Usage :
#   import decor_hall_gare as D
#   D.hall(sc, ph='etsi/anim3d/ph', tmp='/tmp/hall')     # construit tout autour de l'origine (piano libre service en (0, 0))
#   D.lumiere_toi(sc)                                      # image vive : vue Standard, soleil chaud, ciel, expo
# Repère : hall x ∈ [-9, 9], y ∈ [-16, 14] ; quais derrière les arches du fond (y > 14) ; entrée vitrée en y = -16.
import bpy, bmesh, math, os
from mathutils import Vector

X0, X1, Y0, Y1, H = -9.0, 9.0, -16.0, 14.0, 9.0
_M = {}
_G = {}


def _link(o, sc=None):
    (sc or bpy.context.scene).collection.objects.link(o)
    return o


def hexc(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c) + (a,)


def mat(nom, col, rough=0.6, metal=0.0, emit=None, emit_str=1.0, alpha=1.0):
    k = (nom, col if isinstance(col, str) else tuple(col), rough, metal, emit, emit_str, alpha)
    if k in _M:
        return _M[k]
    m = bpy.data.materials.new(nom); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col) if isinstance(col, str) else col
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = hexc(emit) if isinstance(emit, str) else emit
        b.inputs['Emission Strength'].default_value = emit_str
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    if VARIATION and not emit and alpha >= 1 and metal < 0.5:
        _varier(m, b)
    _M[k] = m
    return m


VARIATION = 0.09   # 21/12 Bryan « ses décors sont plus beaux » : un aplat parfait fait plastique/maquette ; TOI = surfaces
                   # peintes, légèrement nuancées. Nuance douce (±9 % de clarté, grandes taches) sur chaque matière unie.


def _varier(m, b):
    nt = m.node_tree; col = tuple(b.inputs['Base Color'].default_value)
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.9; nz.inputs['Detail'].default_value = 3.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = 0.3; mp.inputs['From Max'].default_value = 0.7
    mp.inputs['To Min'].default_value = 1 - VARIATION; mp.inputs['To Max'].default_value = 1 + VARIATION * 0.6
    nt.links.new(nz.outputs['Fac'], mp.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs['Factor'].default_value = 1.0; mx.inputs[6].default_value = col
    nt.links.new(mp.outputs['Result'], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])


def mat_tex(tex, ph, scale=1.0, tint=None, nom=None):
    """Texture Poly Haven (diff + rough) en coordonnées objet (pas besoin d'UV), teinte multipliée."""
    k = ('tex', tex, scale, tint, nom)
    if k in _M:
        return _M[k]
    d = os.path.join(ph, 'textures', tex)
    m = bpy.data.materials.new(nom or tex); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale,) * 3
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(d, 'diff.jpg')); t.projection = 'BOX'; t.projection_blend = 0.3
    nt.links.new(mp.outputs[0], t.inputs['Vector'])
    out = t.outputs['Color']
    if tint:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        mx.inputs[7].default_value = hexc(tint); nt.links.new(out, mx.inputs[6]); out = mx.outputs[2]
    nt.links.new(out, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.7
    _M[k] = m
    return m


def mat_carrelage(ph, c1='#f6e6c8', c2='#e0955a', taille=0.6, nom='carrelage'):
    """Sol à damier de grands carreaux (crème / terre cuite) avec le grain du marbre, comme les sols vifs de TOI."""
    if nom in _M:
        return _M[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); ck = nt.nodes.new('ShaderNodeTexChecker')
    ck.inputs['Color1'].default_value = hexc(c1); ck.inputs['Color2'].default_value = hexc(c2); ck.inputs['Scale'].default_value = 1.0 / taille
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.pi / 4)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], ck.inputs['Vector'])
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(ph, 'textures', 'marble_tiles', 'diff.jpg')); t.projection = 'BOX'
    mp2 = nt.nodes.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (0.45,) * 3
    nt.links.new(tc.outputs['Object'], mp2.inputs['Vector']); nt.links.new(mp2.outputs[0], t.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'SOFT_LIGHT'; mx.inputs['Factor'].default_value = 0.5
    nt.links.new(ck.outputs['Color'], mx.inputs[6]); nt.links.new(t.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.35
    _M[nom] = m
    return m


def mat_verriere(nom='verriere'):
    """Verre dépoli LUMINEUX pour la caméra, transparent pour le soleil (taches de lumière au sol)."""
    if nom in _M:
        return _M[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    lp = nt.nodes.new('ShaderNodeLightPath')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = hexc('#e9f1f6'); em.inputs['Strength'].default_value = 1.6
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    _M[nom] = m
    return m


def _obj(nom, fn, m):
    me = bpy.data.meshes.new(nom); bm = bmesh.new(); fn(bm); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nom, me); _link(o)
    if m:
        me.materials.append(m)
    return o


def box(nom, size, loc, m, rot=(0, 0, 0), bevel=0.0):
    def fn(bm):
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = _obj(nom, fn, m); o.location = loc; o.rotation_euler = rot
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 2
    return o


def cyl(nom, r, h, loc, m, rot=(0, 0, 0), n=24):
    def fn(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=h)
    o = _obj(nom, fn, m); o.location = loc; o.rotation_euler = rot
    return o


def sphere(nom, r, loc, m):
    def fn(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
    o = _obj(nom, fn, m); o.location = loc
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def image(nom, path, w, h, loc, rot, emit=0.0, rond=False):
    """Panneau plat portant une image (enseigne, affiche, tableau). rot=(pi/2, 0, a) : debout, face vers -Y tournée de a."""
    def fn(bm):
        cs = [(0.5 + 0.5 * math.cos(i * math.pi / 24), 0.5 + 0.5 * math.sin(i * math.pi / 24)) for i in range(48)] if rond else [(0, 0), (1, 0), (1, 1), (0, 1)]
        f = bm.faces.new([bm.verts.new(((u - 0.5) * w, (v - 0.5) * h, 0)) for u, v in cs]); uv = bm.loops.layers.uv.new()
        for l, c in zip(f.loops, cs):
            l[uv].uv = c
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path)
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if emit:
        nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    b.inputs['Roughness'].default_value = 0.5
    o = _obj(nom, fn, m); o.location = loc; o.rotation_euler = rot
    return o


def _font(sz):
    from PIL import ImageFont
    for f in [os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'fonts', 'Fredoka-Bold.ttf'),
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def panneau_img(tmp, nom, texte, w, h, fond, encre=(255, 255, 255), fleche=None, sous=None, picto=None):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (w, h), fond); d = ImageDraw.Draw(im)
    sz = int(h * (0.42 if sous else 0.56)); f = _font(sz)
    x = h * 0.25
    if picto:
        d.rounded_rectangle([h * 0.12, h * 0.12, h * 0.88, h * 0.88], radius=h * 0.12, fill=(255, 255, 255))
        fp = _font(int(h * 0.6)); tw = d.textlength(picto, font=fp)
        d.text((h * 0.5 - tw / 2, h * 0.14), picto, font=fp, fill=fond); x = h * 1.1
    if fleche is None:
        tw = d.textlength(texte, font=f); x = max(x, (w - tw) / 2)
    d.text((x, (h - sz) / 2 - (h * 0.12 if sous else 0) - sz * 0.1), texte, font=f, fill=encre)
    if sous:
        f2 = _font(int(h * 0.2)); d.text((x, h * 0.66), sous, font=f2, fill=encre)
    if fleche:
        cx, cy, r = w - h * 0.6, h / 2, h * 0.28
        pts = {'d': [(cx - r, cy - r * 0.4), (cx, cy - r * 0.4), (cx, cy - r), (cx + r, cy), (cx, cy + r), (cx, cy + r * 0.4), (cx - r, cy + r * 0.4)],
               'g': [(cx + r, cy - r * 0.4), (cx, cy - r * 0.4), (cx, cy - r), (cx - r, cy), (cx, cy + r), (cx, cy + r * 0.4), (cx + r, cy + r * 0.4)],
               'h': [(cx - r * 0.4, cy + r), (cx - r * 0.4, cy), (cx - r, cy), (cx, cy - r), (cx + r, cy), (cx + r * 0.4, cy), (cx + r * 0.4, cy + r)]}[fleche]
        d.polygon(pts, fill=encre)
    p = os.path.join(tmp, nom + '.png'); im.save(p)
    return p


def tableau_img(tmp, nom, lignes, titre='DÉPARTS', heure='17:00'):
    from PIL import Image, ImageDraw
    w, h = 1600, 700
    im = Image.new('RGB', (w, h), (14, 26, 70)); d = ImageDraw.Draw(im)
    fh, fr = _font(52), _font(46)
    d.rectangle([0, 0, w, 96], fill=(30, 60, 160)); d.text((30, 18), titre, font=fh, fill=(255, 255, 255))
    d.text((w - 220, 18), heure, font=fh, fill=(255, 214, 70))
    for i, (hh, dest, voie, st) in enumerate(lignes):
        y = 116 + i * 96
        d.rectangle([0, y - 8, w, y + 80], fill=(22, 36, 92) if i % 2 else (14, 26, 70))
        d.text((30, y), hh, font=fr, fill=(255, 214, 70)); d.text((220, y), dest, font=fr, fill=(255, 255, 255))
        d.rounded_rectangle([1060, y - 2, 1200, y + 66], radius=12, fill=(255, 214, 70)); d.text((1090, y), voie, font=fr, fill=(14, 26, 70))
        if st:
            d.text((1240, y + 4), st, font=_font(40), fill=(255, 96, 70) if 'RETARD' in st else (120, 236, 140))
    p = os.path.join(tmp, nom + '.png'); im.save(p)
    return p


def affiche_img(tmp, nom, titre, sous, fond, accent):
    """Affiche publicitaire dessinée (aplats vifs comme chez TOI)."""
    from PIL import Image, ImageDraw
    w, h = 600, 900
    im = Image.new('RGB', (w, h), fond); d = ImageDraw.Draw(im)
    d.ellipse([60, 120, 540, 600], fill=accent)
    d.polygon([(0, 700), (200, 470), (380, 640), (600, 430), (600, 900), (0, 900)], fill=tuple(int(c * 0.7) for c in fond))
    f = _font(84); tw = d.textlength(titre, font=f); d.text(((w - tw) / 2, 640), titre, font=f, fill=(255, 255, 255))
    f2 = _font(40); tw = d.textlength(sous, font=f2); d.text(((w - tw) / 2, 760), sous, font=f2, fill=(255, 255, 255))
    p = os.path.join(tmp, nom + '.png'); im.save(p)
    return p


def gltf(ph, mid, loc, rot_z=0.0, scale=1.0):
    """Modèle Poly Haven importé une fois, puis instancié (copie liée)."""
    if mid not in _G:
        f = os.path.join(ph, 'models', mid, mid + '.gltf')
        avant = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=f)
        nouveaux = [o for o in bpy.data.objects if o not in avant]
        col = bpy.data.collections.new('ph_' + mid); bpy.context.scene.collection.children.link(col)
        for o in nouveaux:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
        bpy.context.view_layer.layer_collection.children[col.name].exclude = True
        _G[mid] = col
    i = bpy.data.objects.new(mid + '_i', None); i.instance_type = 'COLLECTION'; i.instance_collection = _G[mid]
    i.location = loc; i.rotation_euler = (0, 0, rot_z); i.scale = (scale,) * 3
    return _link(i)


def _arche(nom, x, y, w, h, ep, m, axe='x'):
    """Arc plein cintre (bandeau de pierre) de largeur w, sommet à h, dans le plan xz (axe='x') ou yz."""
    def fn(bm):
        r = w / 2; prev = None
        for i in range(25):
            a = math.pi * i / 24
            pts = [(r * math.cos(a), h - r + r * math.sin(a)), ((r + 0.35) * math.cos(a), h - r + (r + 0.35) * math.sin(a))]
            vs = []
            for (u, z) in pts:
                for e in (-ep / 2, ep / 2):
                    vs.append(bm.verts.new((u, e, z) if axe == 'x' else (e, u, z)))
            if prev:
                for a_, b_ in ((0, 1), (1, 3), (3, 2), (2, 0)):
                    bm.faces.new([prev[a_], prev[b_], vs[b_], vs[a_]])
            prev = vs
    o = _obj(nom, fn, m); o.location = (x, y, 0)
    return o


def hall(sc, ph, tmp='/tmp/hall', piano=(0.0, 0.0), heure=(5, 0)):   # heure = ce que montre la grande horloge
    os.makedirs(tmp, exist_ok=True)
    pierre = mat_tex('painted_plaster_wall', ph, 0.5, '#ffd9a0', 'pierre')        # pierre chaude, saturée (TOI)
    pierre_f = mat('pierre_fonce', '#e0a05e', 0.8)
    sol = mat_carrelage(ph)
    fer = mat('fer', '#178a6c', 0.45, 0.3)
    fer_f = mat('fer_fonce', '#136e58', 0.5, 0.3)
    noir = mat('noir', '#1d1f2a', 0.4)
    blanc = mat('blanc', '#f4f1ea', 0.5)
    bleu = mat('bleu_sncf', '#1f4fb4', 0.45)
    jaune = mat('jaune', '#f4c12a', 0.45)
    rouge = mat('rouge', '#d8402f', 0.5)
    bois = mat_tex('fine_grained_wood', ph, 1.2, '#e8b884', 'bois')
    verre_vitrine = mat('vitrine', '#cfeaf2', 0.05, 0.0, alpha=0.18)   # on voit l'intérieur de la boutique
    verriere = mat_verriere()

    # ---------------------------------------------------------------- coque : sol, murs, arcades, verrière
    box('sol', (X1 - X0 + 0.2, Y1 - Y0 + 0.2, 0.2), (0, (Y0 + Y1) / 2, -0.1), sol)
    for k, y in enumerate([Y0 + 2 + 3 * i for i in range(10)]):           # bandes de dalles sombres (motif du sol)
        box(f'sol_bande_{k}', (X1 - X0, 0.18, 0.012), (0, y, 0.006), mat('sol_bande', '#a8583a', 0.5))
    box('sol_bord', (2.0, 2.0, 0.012), (piano[0], piano[1], 0.006), mat('sol_rosace', '#b8865a', 0.6), rot=(0, 0, math.pi / 4))
    for s in (-1, 1):
        x = X1 if s > 0 else X0
        box(f'mur_{s}', (0.5, Y1 - Y0, H), (x + s * 0.25, (Y0 + Y1) / 2, H / 2), pierre)
        box(f'entab_{s}', (0.9, Y1 - Y0, 0.7), (x - s * 0.15, (Y0 + Y1) / 2, H - 0.35), pierre_f)
        box(f'frise_{s}', (0.7, Y1 - Y0, 0.3), (x - s * 0.05, (Y0 + Y1) / 2, 4.6), pierre_f)
        for k, y in enumerate(range(int(Y0) + 2, int(Y1), 6)):                 # piliers entre les boutiques
            box(f'pil_{s}_{k}', (0.8, 0.8, H), (x - s * 0.35, y, H / 2), pierre, bevel=0.03)
            box(f'chap_{s}_{k}', (1.0, 1.0, 0.3), (x - s * 0.35, y, 4.3), pierre_f, bevel=0.03)
            box(f'base_{s}_{k}', (1.0, 1.0, 0.45), (x - s * 0.35, y, 0.22), pierre_f, bevel=0.03)
            for j in range(3):                                                  # fenêtres hautes (lumière)
                box(f'fen_{s}_{k}_{j}', (0.1, 1.1, 2.2), (x - s * 0.02, y + 3.0 + (j - 1) * 1.5, 6.4), mat('fen_haute', '#fff4dc', 0.2, emit='#fff1d0', emit_str=0.9))
    # verrière en berceau : verre dépoli lumineux + arcs + pannes (dense, comme une vraie gare)
    R = (X1 - X0) / 2
    def vout(bm):
        rows = []
        for i in range(41):
            a = math.pi * i / 40
            rows.append((bm.verts.new((R * math.cos(a), Y0, H + R * math.sin(a) * 0.55)), bm.verts.new((R * math.cos(a), Y1 + 26, H + R * math.sin(a) * 0.55))))
        for i in range(40):
            bm.faces.new([rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]])
    _obj('verriere', vout, verriere)
    for k, y in enumerate([Y0 + 0.4 + 2.0 * i for i in range(int((Y1 + 26 - Y0) / 2.0))]):
        def arc(bm, y=y):
            prev = None
            for i in range(41):
                a = math.pi * i / 40
                vs = [bm.verts.new(((R - dr) * math.cos(a), y + dy, H + (R - dr) * math.sin(a) * 0.55)) for dr, dy in ((0, -0.08), (0.28, -0.08), (0.28, 0.08), (0, 0.08))]
                if prev:
                    for j in range(4):
                        bm.faces.new([prev[j], prev[(j + 1) % 4], vs[(j + 1) % 4], vs[j]])
                prev = vs
        _obj(f'arc_{k}', arc, fer_f)
    for i in range(1, 24):
        a = math.pi * i / 24
        box(f'panne_{i}', (0.06, Y1 + 26 - Y0, 0.06), (R * math.cos(a) * 0.985, (Y0 + Y1 + 26) / 2, H + R * math.sin(a) * 0.55 * 0.985), fer_f)
    for k, y in enumerate([Y0 + 1.4 + 4.0 * i for i in range(8)]):            # tirants + poinçons (treillis)
        box(f'tirant_{k}', (X1 - X0, 0.08, 0.08), (0, y, H + 0.1), fer)
        for j in range(-3, 4):
            box(f'poincon_{k}_{j}', (0.05, 0.05, 1.6), (j * 2.2, y, H + 0.9), fer)

    # ---------------------------------------------------------------- fond (y = Y1) : 3 arches vers les quais + tableaux + horloge
    box('mur_fond_haut', (X1 - X0, 0.6, 3.2), (0, Y1, H - 1.6), pierre)
    for k, x in enumerate((-8.65, -3.0, 3.0, 8.65)):   # piédroits entre les arches (un seul objet par place : deux boîtes confondues rendent noir)
        box(f'jamb_{k}', (1.4 if abs(x) < 6 else 0.7, 0.6, 5.8), (x, Y1, 2.9), pierre, bevel=0.03)   # s'arrête sous le mur haut (faces confondues = noir)
    for k, x in enumerate((-6.0, 0.0, 6.0)):
        _arche(f'arche_{k}', x, Y1 - 0.2, 4.6, 6.4, 0.7, pierre_f)
        # imposte vitrée dans le demi-cercle (la baie n'est ouverte que sous 4,1 m) : jamais un trou vers le ciel
        box(f'tympan_{k}', (4.6, 0.3, 2.3), (x, Y1 + 0.15, 5.25), pierre)
        def lun(bm, r=2.3):
            c = bm.verts.new((0, 0, 0)); prev = None
            for i in range(25):
                a = math.pi * i / 24; v = bm.verts.new((r * math.cos(a), 0, r * math.sin(a)))
                if prev:
                    bm.faces.new([c, prev, v])
                prev = v
        lo_ = _obj(f'imposte_{k}', lun, mat('imposte', '#fff3da', 0.2, emit='#fff0d0', emit_str=0.9)); lo_.location = (x, Y1 - 0.05, 4.1)
        for i in range(1, 6):
            a = math.pi * i / 6
            box(f'imposte_fer_{k}_{i}', (0.07, 0.06, 2.3), (x + 1.15 * math.cos(a), Y1 - 0.1, 4.1 + 1.15 * math.sin(a)), fer_f, rot=(0, math.pi / 2 - a, 0))
        box(f'imposte_base_{k}', (4.6, 0.12, 0.12), (x, Y1 - 0.1, 4.1), fer_f)
        p = panneau_img(tmp, f'voie_{k}', f'VOIES {2 * k + 1}-{2 * k + 2}', 900, 220, (31, 79, 180), sous='Grandes lignes')
        image(f'pan_voie_{k}', p, 2.4, 0.58, (x, Y1 - 0.42, 5.2), (math.pi / 2, 0, 0), emit=0.8)
        for s in (-1, 1):                                                        # composteurs jaunes à l'entrée des quais
            cyl(f'compo_pied_{k}_{s}', 0.05, 1.0, (x + s * 1.6, Y1 - 1.0, 0.5), noir)
            box(f'compo_{k}_{s}', (0.32, 0.22, 0.42), (x + s * 1.6, Y1 - 1.0, 1.15), jaune, bevel=0.04)
            box(f'compo_fente_{k}_{s}', (0.2, 0.02, 0.04), (x + s * 1.6, Y1 - 1.115, 1.22), noir)
    lignes = [('17:04', 'MARSEILLE ST-CHARLES', '2', "À L'HEURE"), ('17:12', 'LYON PART-DIEU', '4', "À L'HEURE"),
              ('17:20', 'BORDEAUX ST-JEAN', '6', ''), ('17:31', 'LILLE EUROPE', '1', 'RETARD 10 MIN'),
              ('17:45', 'NANTES', '3', ''), ('17:58', 'STRASBOURG', '5', '')]
    for k, x in enumerate((-3.0, 3.0)):
        box(f'tab_cadre_{k}', (3.4, 0.25, 1.6), (x, Y1 - 0.5, 7.2), noir, bevel=0.04)
        image(f'tableau_{k}', tableau_img(tmp, f'tableau_{k}', lignes[k * 3:k * 3 + 3] + lignes[:3] if k else lignes), 3.2, 1.4, (x, Y1 - 0.64, 7.2), (math.pi / 2, 0, 0), emit=1.3)
    cyl('horloge_bord', 0.75, 0.22, (0, Y1 - 0.55, 7.05), fer, rot=(math.pi / 2, 0, 0), n=48)
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (512, 512), (252, 248, 238)); d = ImageDraw.Draw(im)
    for i in range(12):
        a = i * math.pi / 6
        d.line([256 + 200 * math.sin(a), 256 - 200 * math.cos(a), 256 + 236 * math.sin(a), 256 - 236 * math.cos(a)], fill=(30, 30, 40), width=16)
    am, ah = heure[1] * math.pi / 30, (heure[0] % 12 + heure[1] / 60) * math.pi / 6
    d.line([256, 256, 256 + 176 * math.sin(am), 256 - 176 * math.cos(am)], fill=(30, 30, 40), width=14); d.line([256, 256, 256 + 120 * math.sin(ah), 256 - 120 * math.cos(ah)], fill=(30, 30, 40), width=20)
    d.line([256, 256, 256 + 190 * math.sin(4.1), 256 - 190 * math.cos(4.1)], fill=(210, 40, 40), width=6); im.save(os.path.join(tmp, 'cadran.png'))
    image('cadran', os.path.join(tmp, 'cadran.png'), 1.3, 1.3, (0, Y1 - 0.67, 7.05), (math.pi / 2, 0, 0), emit=0.6, rond=True)   # sous l'enseigne : ne cache pas « GARE CENTRALE »
    p = panneau_img(tmp, 'gare_centrale', 'GARE CENTRALE', 2000, 240, (36, 90, 74), encre=(250, 226, 150))
    image('enseigne_gare', p, 7.0, 0.84, (0, Y1 - 0.34, 8.45), (math.pi / 2, 0, 0), emit=0.5)

    # quais derrière les arches : quais, voies, trains, halle des quais fermée (jamais le ciel)
    quai = mat_tex('concrete_tiles', ph, 0.5, '#e8e0d0', 'quai')
    for k, x in enumerate((-6.0, 0.0, 6.0)):
        box(f'quai_{k}', (2.6, 30, 0.9), (x, Y1 + 15, 0.45), quai)
        box(f'quai_ligne_{k}', (2.7, 30, 0.03), (x, Y1 + 15, 0.915), mat('ligne_jaune', '#f4d23a', 0.5))
        for j in range(4):
            box(f'quai_banc_{k}_{j}', (0.5, 1.6, 0.45), (x, Y1 + 4 + j * 6, 1.12), bois)
            cyl(f'quai_lamp_{k}_{j}', 0.05, 3.0, (x, Y1 + 7 + j * 6, 2.4), fer)
            sphere(f'quai_globe_{k}_{j}', 0.18, (x, Y1 + 7 + j * 6, 3.9), mat('globe', '#fff6e0', 0.3, emit='#ffe8c0', emit_str=3.0))
    box('ballast', (X1 - X0, 30, 0.2), (0, Y1 + 15, -0.1), mat('ballast', '#8c8070', 0.9))
    caisse = mat('train_caisse', '#f6f6f8', 0.25, 0.1); bande = mat('train_bande', '#1d4fc0', 0.3)
    vitre = mat('train_vitre', '#24384c', 0.05, 0.3); rouge_t = mat('train_rouge', '#d8342a', 0.35)
    for k, x in enumerate((-3.0, 3.0)):                                           # deux trains à quai, nez vers le hall
        y = Y1 + 3.5
        box(f'train_{k}', (2.9, 24, 3.3), (x, y + 13.5, 2.0), caisse, bevel=0.22)
        box(f'train_b_{k}', (2.95, 24, 0.35), (x, y + 13.5, 1.2), bande if k == 0 else rouge_t)
        box(f'train_w_{k}', (2.96, 22.5, 0.8), (x, y + 13.5, 2.55), vitre)
        box(f'nez_{k}', (2.9, 3.0, 2.9), (x, y + 0.5, 1.85), caisse, bevel=0.8)
        box(f'nez_vitre_{k}', (2.3, 0.06, 0.8), (x, y - 0.92, 2.6), vitre, rot=(-0.7, 0, 0))
        box(f'nez_bande_{k}', (2.95, 2.8, 0.32), (x, y + 0.6, 1.2), bande if k == 0 else rouge_t)
        for dx in (-0.85, 0.85):
            sphere(f'phare_{k}_{dx}', 0.12, (x + dx, y - 1.0, 1.5), mat('phare', '#ffffff', 0.2, emit='#fff4dc', emit_str=6))
    for s in (-1, 1):
        box(f'halle_mur_{s}', (0.5, 30, H), (s * (X1 + 0.25), Y1 + 15, H / 2), pierre)
    box('halle_fond', (X1 - X0, 0.5, H + 6), (0, Y1 + 30, (H + 6) / 2), mat('halle_fond', '#f2e6d0', 0.7, emit='#fff3dc', emit_str=0.6))

    # ---------------------------------------------------------------- entrée (y = Y0) : grand pignon vitré, portes, accueil
    box('mur_entree', (X1 - X0, 0.6, H), (0, Y0, H / 2), pierre)
    box('baie', (10.0, 0.1, 7.0), (0, Y0 + 0.32, 5.0), mat('baie', '#fff5e2', 0.2, emit='#fff2d8', emit_str=1.1))
    for i in range(-5, 6):
        box(f'meneau_{i}', (0.1, 0.12, 7.0), (i * 1.0, Y0 + 0.36, 5.0), fer_f)
    for j in range(6):
        box(f'traverse_{j}', (10.0, 0.12, 0.08), (0, Y0 + 0.36, 1.6 + j * 1.3), fer_f)
    _arche('arche_entree', 0, Y0 + 0.4, 10.4, 8.6, 0.5, pierre_f)
    for k, x in enumerate((-3.0, 0.0, 3.0)):
        box(f'porte_{k}', (2.2, 0.15, 2.6), (x, Y0 + 0.45, 1.3), mat('porte', '#3a6a8a', 0.1, 0.2, emit='#fff6e4', emit_str=0.5))
        box(f'porte_cadre_{k}', (2.4, 0.2, 0.15), (x, Y0 + 0.5, 2.65), fer)
    for k, (t, fl, pic, x) in enumerate([('SORTIE', 'h', None, -5.5), ('MÉTRO', 'g', 'M', 0.0), ('TAXIS', 'd', 'T', 5.5)]):
        p = panneau_img(tmp, f'sortie_{k}', t, 900, 220, (31, 79, 180), fleche=fl, picto=pic)
        image(f'pan_sortie_{k}', p, 2.0, 0.5, (x, Y0 + 3.0, 4.2), (math.pi / 2, 0, math.pi), emit=0.8)
        for s in (-0.7, 0.7):
            cyl(f'tige_sortie_{k}_{s}', 0.015, H - 4.4, (x + s, Y0 + 3.0, 4.45 + (H - 4.4) / 2), fer)

    # ---------------------------------------------------------------- boutiques sous les arcades (côtés)
    def boutique(nom, s, y, titre, coul, store, interieur):
        x = (X1 if s > 0 else X0) - s * 0.9
        box(f'{nom}_vitrine', (0.12, 4.4, 2.7), (x, y, 1.45), verre_vitrine)
        box(f'{nom}_cadre_h', (0.25, 4.6, 0.22), (x, y, 2.9), mat(nom + '_c', coul, 0.5))
        for dy in (-2.25, 0, 2.25):
            box(f'{nom}_mont_{dy}', (0.22, 0.14, 2.9), (x, y + dy, 1.45), mat(nom + '_c', coul, 0.5))
        p = panneau_img(tmp, nom, titre, 1400, 240, _rgb(coul))
        image(f'{nom}_enseigne', p, 4.2, 0.72, (x - s * 0.13, y, 3.45), (math.pi / 2, 0, -s * math.pi / 2), emit=0.7)
        # store rayé incliné
        for i in range(8):
            box(f'{nom}_store_{i}', (1.3, 0.55, 0.04), (x - s * 0.6, y - 1.92 + i * 0.55, 3.05), mat(f'store_{i % 2}_{store}', store if i % 2 == 0 else '#fbf4e6', 0.7), rot=(0, s * 0.42, 0))
        # intérieur éclairé : étagères pleines de couleurs
        for j in range(3):
            box(f'{nom}_etag_{j}', (0.5, 4.0, 0.06), (x + s * 0.5, y, 0.7 + j * 0.65), bois)
            for i in range(9):
                c = interieur[(i + j) % len(interieur)]
                box(f'{nom}_art_{j}_{i}', (0.3, 0.32, 0.4), (x + s * 0.45, y - 1.7 + i * 0.42, 0.95 + j * 0.65), mat(f'art_{c}', c, 0.5))
        box(f'{nom}_fond', (0.1, 4.4, 2.8), (x + s * 0.8, y, 1.4), mat(nom + '_f', '#f6e4c8', 0.6, emit='#ffe9c8', emit_str=0.15))
        L = bpy.data.lights.new(nom + '_l', 'AREA'); L.energy = 120; L.size = 3.5; L.color = (1.0, 0.85, 0.62)
        lo = bpy.data.objects.new(nom + '_l', L); lo.location = (x - s * 0.6, y, 2.7); lo.rotation_euler = (0, s * math.pi / 2, 0); _link(lo)

    boutique('cafe', -1, -11, 'CAFÉ DE LA GARE', '#8a3422', '#d8402f', ['#f6efe2', '#b5582e', '#e8a848', '#6a3a22'])
    boutique('presse', -1, -5, 'PRESSE · LIVRES', '#1e4a9a', '#2f78e0', ['#e8506a', '#f2c040', '#3aa0d0', '#f4f0e6', '#7a4ad0'])
    boutique('boulange', -1, 1, 'BOULANGERIE', '#9a6a1e', '#f0a830', ['#e8a848', '#f2d08a', '#c07830'])
    boutique('fleurs', -1, 7, 'FLEURISTE', '#1f7a44', '#3ab060', ['#e8506a', '#f2c040', '#a05ad0', '#4aa050', '#f6f0f0'])
    boutique('guichets', 1, -11, 'BILLETS · GUICHETS', '#173f9a', '#2a62d8', ['#f4f0e6', '#d8e0f0'])
    boutique('burger', 1, -5, 'SNACK · SANDWICHS', '#b8322a', '#f4c12a', ['#e8a848', '#d8402f', '#4aa050', '#f6efe2'])
    boutique('consigne', 1, 1, 'CONSIGNE · BAGAGES', '#3a4a5a', '#5a8ab0', ['#2f6fb0', '#c0453a', '#e8c03a'])
    boutique('pharma', 1, 7, 'PHARMACIE', '#1a8a5a', '#3ac080', ['#f4f0e6', '#3ac080', '#e8f4f0'])

    # ---------------------------------------------------------------- mobilier du hall (beaucoup d'éléments, comme chez TOI)
    # terrasse du café : tables rondes + chaises
    for k, (x, y) in enumerate([(-6.6, -12.6), (-5.2, -10.8), (-6.6, -9.2), (-5.2, -13.9)]):
        cyl(f'table_pied_{k}', 0.04, 0.72, (x, y, 0.36), fer); cyl(f'table_base_{k}', 0.22, 0.03, (x, y, 0.015), fer)
        cyl(f'table_{k}', 0.38, 0.04, (x, y, 0.74), mat('table_marbre', '#f4efe6', 0.3), n=32)
        for j, a in enumerate((0.3, 2.4, 4.4)):                                   # chaises bistrot rouges
            cx, cy = x + 0.62 * math.cos(a), y + 0.62 * math.sin(a); ch = mat('chaise', '#d8402f' if (k + j) % 2 else '#2f9a8a', 0.5)
            cyl(f'chaise_{k}_{j}', 0.2, 0.04, (cx, cy, 0.46), ch, n=20)
            for dd in ((0.13, 0.13), (-0.13, 0.13), (0.13, -0.13), (-0.13, -0.13)):
                cyl(f'chaise_p_{k}_{j}_{dd}', 0.015, 0.46, (cx + dd[0], cy + dd[1], 0.23), fer, n=8)
            box(f'chaise_dos_{k}_{j}', (0.36, 0.04, 0.34), (cx + 0.2 * math.cos(a), cy + 0.2 * math.sin(a), 0.68), ch, rot=(0, 0, a + math.pi / 2))
    # bancs dos à dos, plantes, poubelles, distributeurs, bornes, chariots
    for k, (x, y, r) in enumerate([(-3.8, -6.5, 0), (-3.8, -7.4, math.pi), (3.8, -7.0, 0), (3.8, -7.9, math.pi), (-4.5, 4.5, math.pi / 2), (4.6, 4.0, -math.pi / 2), (-2.6, 9.5, 0), (2.6, 9.5, 0)]):
        gltf(ph, 'painted_wooden_bench', (x, y, 0), rot_z=r)
    for k, (x, y) in enumerate([(-7.6, -2.0), (7.6, -2.0), (-7.6, 4.0), (7.6, 4.0), (-7.6, 10.0), (7.6, 10.0), (-2.6, -14.4), (2.6, -14.4), (-4.4, 12.5), (4.4, 12.5)]):
        gltf(ph, ['potted_plant_01', 'potted_plant_02', 'potted_plant_04', 'fern_02'][k % 4], (x, y, 0), scale=1.7)
    for k, (x, y) in enumerate([(-6.0, 2.6), (6.2, -1.2), (-1.5, -9.0), (5.0, 11.0)]):    # poubelles « Vigipirate » : cercle + sac transparent
        cyl(f'poub_pied_{k}', 0.035, 0.9, (x, y, 0.45), fer)
        cyl(f'poub_cercle_{k}', 0.22, 0.05, (x, y, 0.9), fer)
        cyl(f'poub_sac_{k}', 0.2, 0.55, (x, y, 0.62), mat('sac_vigi', '#dfe8ec', 0.2, alpha=0.55))
    for k, (x, y) in enumerate([(7.7, -8.0), (7.7, -8.9), (7.7, -9.8)]):                 # bornes billets
        box(f'borne_{k}', (0.55, 0.7, 1.7), (x, y, 0.85), bleu, bevel=0.05)
        box(f'borne_ecran_{k}', (0.04, 0.5, 0.4), (x - 0.29, y, 1.25), mat('ecran', '#8ad0f0', 0.2, emit='#a8e0ff', emit_str=1.5), rot=(0, 0.25, 0))
        box(f'borne_haut_{k}', (0.6, 0.75, 0.15), (x, y, 1.75), jaune, bevel=0.03)
    for k, (x, y, c) in enumerate([(-7.8, -0.6, '#d8402f'), (-7.8, 0.4, '#2f6fd0')]):     # distributeurs boissons / snacks
        box(f'distrib_{k}', (0.9, 0.9, 1.9), (x, y, 0.95), mat(f'distrib_{k}', c, 0.4), bevel=0.04)
        box(f'distrib_vitre_{k}', (0.05, 0.6, 1.1), (x + 0.46, y - 0.05, 1.15), mat('distrib_v', '#e8f4f8', 0.1, emit='#fff8ec', emit_str=0.9))
    p = panneau_img(tmp, 'info', 'i', 300, 300, (31, 79, 180))
    for k, (x, y) in enumerate([(3.2, 5.6), (-2.2, -10.4)]):                              # totems d'information
        box(f'totem_{k}', (0.6, 0.35, 2.4), (x, y, 1.2), bleu, bevel=0.04)
        image(f'totem_i_{k}', p, 0.45, 0.45, (x, y - 0.18, 2.05), (math.pi / 2, 0, 0), emit=0.8)
        image(f'totem_ecran_{k}', tableau_img(tmp, f'totem_tab_{k}', lignes[:4], titre='PROCHAINS'), 0.5, 0.8, (x, y - 0.18, 1.3), (math.pi / 2, 0, 0), emit=1.0)
    for k, (x, y, r) in enumerate([(6.0, 8.2, 0.3), (-6.4, 12.0, -0.2)]):                  # chariots à bagages
        box(f'chariot_{k}', (0.6, 1.0, 0.08), (x, y, 0.35), fer, rot=(0, 0, r))
        box(f'chariot_dos_{k}', (0.6, 0.06, 0.9), (x - 0.5 * math.sin(r), y + 0.5 * math.cos(r), 0.75), fer, rot=(0, 0, r))
        gltf(ph, 'vintage_suitcase', (x, y, 0.4), rot_z=r + 0.2, scale=1.1)
    for k, (x, y, r) in enumerate([(2.2, 3.2, 0.5), (-2.8, 6.6, 1.3), (6.8, -4.0, 2.0)]):
        gltf(ph, 'vintage_suitcase', (x, y, 0), rot_z=r, scale=1.15)
    # affiches sur les piliers, lampes suspendues, grands panneaux suspendus
    AFF = [('MER', '2 h de Paris', (26, 150, 200), (250, 210, 80)), ('NOËL', 'en train', (200, 48, 42), (250, 240, 220)),
           ('LYON', 'dès 19 €', (240, 160, 32), (255, 240, 200)), ('MONTAGNE', 'cet hiver', (42, 138, 74), (240, 250, 255)),
           ('CINÉ', 'mercredi', (110, 60, 190), (250, 200, 90)), ('MUSÉE', 'gratuit', (30, 90, 160), (250, 120, 90))]
    n = 0
    for s in (-1, 1):
        x = (X1 if s > 0 else X0) - s * 0.76
        for k, y in enumerate(range(int(Y0) + 2, int(Y1), 6)):
            a = AFF[n % len(AFF)]; n += 1
            image(f'affiche_{s}_{k}', affiche_img(tmp, f'aff_{s}_{k}', *a), 0.62, 0.93, (x, y, 2.3), (math.pi / 2, 0, -s * math.pi / 2), emit=0.35)
    for k, (x, y) in enumerate([(-4.5, -12), (4.5, -12), (-4.5, -6), (4.5, -6), (-4.5, 0), (4.5, 0), (-4.5, 6), (4.5, 6), (-4.5, 11), (4.5, 11)]):
        cyl(f'susp_{k}', 0.012, 3.6, (x, y, H - 1.8), fer)
        sphere(f'lampe_{k}', 0.28, (x, y, H - 3.7), mat('lampe', '#fff6e0', 0.3, emit='#ffe2b0', emit_str=4.0))
        L = bpy.data.lights.new(f'lampe_{k}', 'POINT'); L.energy = 350; L.color = (1.0, 0.82, 0.6); L.shadow_soft_size = 0.5
        lo = bpy.data.objects.new(f'lampe_l_{k}', L); lo.location = (x, y, H - 4.05); _link(lo)
    for k, (t, fl, y, x) in enumerate([('Voies 1 à 6', 'h', 8.5, -2.5), ('Sortie · Taxis', 'g', -3.0, 2.8), ('Métro · RER', 'g', 3.0, -3.2)]):
        p = panneau_img(tmp, f'susp_pan_{k}', t, 1100, 220, (31, 79, 180), fleche=fl)
        for face, rz in (('a', 0.0), ('b', math.pi)):
            image(f'susp_pan_{k}{face}', p, 2.4, 0.48, (x, y + (0.012 if face == 'b' else -0.012), 4.6), (math.pi / 2, 0, rz), emit=0.8)
        for dx in (-1.0, 1.0):
            cyl(f'susp_tige_{k}_{dx}', 0.012, H - 4.8, (x + dx, y, 4.85 + (H - 4.8) / 2), fer)
    # écran publicitaire géant au-dessus du café
    image('pub_geante', affiche_img(tmp, 'pub_geante', 'SOLDES', 'en gare', (230, 70, 120), (250, 220, 90)), 2.2, 3.3, (X0 + 0.55, -8.0, 6.4), (math.pi / 2, 0, -math.pi / 2), emit=0.8)
    image('pub_geante2', affiche_img(tmp, 'pub_geante2', 'VACANCES', 'au soleil', (30, 160, 210), (250, 220, 90)), 2.2, 3.3, (X1 - 0.55, -2.0, 6.4), (math.pi / 2, 0, math.pi / 2), emit=0.8)


def _rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lumiere_toi(sc, ph, soleil=4.0, expo=-0.1):
    """Image vive et claire comme TOI : vue Standard (pas d'AgX qui ternit), soleil chaud rasant par la verrière, ciel doux."""
    w = bpy.data.worlds.new('ciel'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(ph, 'hdri', 'kloofendal_43d_clear_puresky.hdr'))
    nt.links.new(env.outputs['Color'], nt.nodes['Background'].inputs['Color']); nt.nodes['Background'].inputs['Strength'].default_value = 0.8
    S = bpy.data.lights.new('soleil', 'SUN'); S.energy = soleil; S.angle = math.radians(2.0); S.color = (1.0, 0.9, 0.74)
    so = bpy.data.objects.new('soleil', S); so.rotation_euler = (math.radians(38), 0, math.radians(-32)); _link(so, sc)
    # lumière d'appoint douce (comme un ciel de verrière) pour déboucher les ombres : jamais de noir
    F = bpy.data.lights.new('appoint', 'AREA'); F.energy = 1200; F.size = 16; F.color = (0.95, 0.97, 1.0)
    fo = bpy.data.objects.new('appoint', F); fo.location = (0, -2, H + 2); _link(fo, sc)
    vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = expo
    try:
        vs.look = 'None'
    except TypeError:
        pass
