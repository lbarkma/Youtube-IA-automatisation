# Décors de la longue « Dans cette ville, la gravité s'inverse chaque nuit à minuit » (21/12), façon TOI.
#
# Une ville où, de minuit à 6 h, tout tombe vers le ciel. La société s'est adaptée, et chaque adaptation se VOIT dans le
# décor (méthode §5, logique d'une loi de ville) : poignées numérotées sur toutes les façades (plaques émaillées bleues),
# géraniums attachés, plafonds matelassés, meubles sanglés, et LE FILET : un immense filet tendu 40 m au-dessus des toits,
# accroché à la tour de l'horloge, qui rattrape tout ce qui tombe vers le haut. Au-dessus de la boulangerie, un trou réparé
# au scotch.
#
#   import decor_rue_minuit as R
#   R.rue(sc, ph, tmp)            # rue + façades + Filet + tour de l'horloge (origine = poignée 47, côté gauche)
#   R.cuisine(sc, ph, tmp)        # cuisine de la famille, posée loin de la rue (CUISINE = origine)
#   R.ciel(sc, tmp, [(t, 'nuit'|'aube'), …], fps)   # ciel + lumières qui passent de la nuit à l'aube aux temps donnés
#
# Repère rue : chaussée le long de Y (x ∈ [-3, 3]), trottoirs jusqu'à x = ±4,5, façades en x = ±4,5 (face vers la rue).
# Poignée 47 : façade gauche (x = -4,5), y = 0, à 1,15 m. Madame Garnier : fenêtre du rez-de-chaussée en face (x = +4,5, y = -1,5).
# Boulangerie : façade droite, y = +9. Tour de l'horloge : bout de la rue (y = +42), cadran à 30 m. Filet : z = 52 m.
import bpy, bmesh, math, os, random
from mathutils import Vector
import decor_hall_gare as DG
import matieres_peintes as MP
import decor_maison_campagne as DMC
import nature_toi as NT
from decor_hall_gare import mat, mat_tex, box, cyl, sphere, image, gltf, _font

XF = 4.5            # façades
Z_FILET = 52.0
TOUR = (0.0, 42.0)
BOULANGERIE = (4.5, 9.0)
GARNIER = (4.5, -1.5)
CUISINE = (200.0, 0.0)
HOLE = (2.5, 9.0)   # trou du Filet (au-dessus de la boulangerie)

FACADES = ['#f3c96a', '#ee8f6a', '#9fd3b6', '#f6e3c0', '#e9a3b8', '#8ec3e8', '#f2b36b', '#c9b3e6']
VOLETS = ['#2f7f5f', '#3f5fb0', '#b0463a', '#2f8fa0', '#7a4ab0', '#d08a2a']


def _texte_img(tmp, nom, texte, w, h, fond, encre, bord=None, sz=0.62):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (w, h), fond); d = ImageDraw.Draw(im)
    if bord:
        d.rounded_rectangle([6, 6, w - 7, h - 7], radius=h // 6, outline=bord, width=max(4, h // 18))
    f = _font(int(h * sz)); tw = d.textlength(texte, font=f)
    d.text(((w - tw) / 2, h * (0.5 - sz * 0.62)), texte, font=f, fill=encre)
    p = os.path.join(tmp, nom + '.png'); im.save(p)
    return p


def _ligne(bm, a, b, r):
    """Corde (prisme carré) de a à b, rayon r, ajoutée au bmesh."""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    if L < 1e-6:
        return
    z = d.normalized(); x = z.orthogonal().normalized(); y = z.cross(x)
    vs = []
    for p in (a, b):
        for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            vs.append(bm.verts.new(p + x * r * sx + y * r * sy))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((vs[i], vs[j], vs[4 + j], vs[4 + i]))


def _maillage(nom, fn, m):
    me = bpy.data.meshes.new(nom); bm = bmesh.new(); fn(bm); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)
    if m:
        me.materials.append(m)
    return o


# ------------------------------------------------------------------------------------------------ poignée numérotée
def poignee(tmp, num, x, y, cote, z=1.15, nom=None):
    """Barre en U laiton (prise à pleine main) + plaque émaillée bleue avec son numéro au-dessus. cote = -1 façade gauche."""
    nom = nom or f'poignee_{num}'
    laiton = mat('laiton', '#e8b030', 0.3, 0.6)
    s = -cote   # la poignée sort vers la rue
    def fn(bm):
        for dy in (-0.16, 0.16):
            _ligne(bm, (0, dy, 0), (s * 0.11, dy, 0), 0.018)
        _ligne(bm, (s * 0.11, -0.17, 0), (s * 0.11, 0.17, 0), 0.022)
    o = _maillage(nom, fn, laiton); o.location = (x, y, z)
    for dy in (-0.16, 0.16):
        cyl(f'{nom}_pied{dy}', 0.04, 0.02, (x + s * 0.01, y + dy, z), laiton, rot=(0, math.pi / 2, 0), n=12)
    p = _texte_img(tmp, f'plaque_{num}', str(num), 256, 180, (31, 63, 160), (255, 255, 255), bord=(255, 255, 255))
    pl = image(f"{nom}_plaque", p, 0.3, 0.21, (x + s * 0.012, y, z + 0.33), (math.pi / 2, 0, s * math.pi / 2))   # 21/12 face à la rue (-s : chiffres en miroir)
    pl.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.0
    o['poignee'] = num
    return o


# ------------------------------------------------------------------------------------------------ une maison
def fenetre_rue(x, y, z, cote, volet, allumee, fleurs, graine, vitre_on, vitre_off, sangle, dl=0.475, dh=0.72):
    """Fenêtre façon TOI (decor_maison_campagne.fenetre : jambages en pierres, volets en planches, rideaux, jardinière de
    géraniums) posée sur une façade de la rue (cote -1 : façade gauche, regarde +X). Les géraniums sont SANGLÉS (loi de la
    ville). La vitre reprend les matières vitre_on/off de la rue (elles s'allument la nuit, ciel())."""
    avant = set(bpy.data.objects)
    DMC.fenetre(-dl, dl, z - dh, z + dh, 0.0, volets=volet, jardiniere=fleurs, allumee=allumee, graine=graine)
    if fleurs:
        for dx in (-0.28, 0.28):
            DMC.boite('sangle', (dx - 0.03, -0.36, z - 0.74), (dx + 0.03, -0.10, z - 0.52), sangle, 0.006)
    E = bpy.data.objects.new(f'fen_{x:.1f}_{y:.1f}_{z:.1f}', None); bpy.context.scene.collection.objects.link(E)
    E.location = (x - cote * 0.16, y, 0.0); E.rotation_euler.z = math.pi / 2 if cote < 0 else -math.pi / 2
    for o in set(bpy.data.objects) - avant:
        if o is E:
            continue
        o.parent = E
        if o.name.startswith('vitre') and o.type == 'MESH':
            o.data.materials[0] = vitre_on if allumee else vitre_off


_TOITS = {}
_VITRES_BASSES = []   # (côté, y) des fenêtres du rez-de-chaussée : pas de plaque ni de poignée sur une vitre
_PORTES = []          # (côté, y) des portes : pas de poignée en travers
TENUES = {(-1, 4.8), (-1, -8.4), (-1, 10.8), (-1, 0.0), (1, 8.4), (1, 3.6), (1, -6.0)}   # poignées où un perso s'accroche


def _toit(nom, x, y0, y1, cote, h, enduit):
    """Toit à deux pans en tuiles une par une (DMC.toit), pignons dans l'enduit de la maison. Les pans de même largeur
    partagent leur maillage."""
    def prisme(bm):
        yy = (y0 - 0.05, y1 + 0.05)
        L = [bm.verts.new((x + cote * 0.3, y, h + 0.2)) for y in yy]
        R_ = [bm.verts.new((x + cote * 6.0, y, h + 0.2)) for y in yy]
        T = [bm.verts.new((x + cote * 3.15, y, h + 3.1)) for y in yy]
        bm.faces.new((L[0], L[1], T[1], T[0])); bm.faces.new((R_[0], T[0], T[1], R_[1]))
        bm.faces.new((L[0], T[0], R_[0])); bm.faces.new((L[1], R_[1], T[1]))
    _maillage(f'{nom}_pignons', prisme, enduit)
    w = y1 - y0 + 0.24; k = round(w, 2)
    for i, (xe, sens) in enumerate(((x + cote * 0.1, cote), (x + cote * 6.2, -cote))):   # pan sur rue, pan arrière
        if k not in _TOITS:
            _TOITS[k] = DMC.toit(f'{nom}_pan', -w / 2, w / 2, 0.0, 0.0, 3.05, 3.1, graine=len(_TOITS) + 1); o = _TOITS[k]
        else:
            o = bpy.data.objects.new(f'{nom}_pan{i}', _TOITS[k].data); bpy.context.scene.collection.objects.link(o)
        o.location = (xe, (y0 + y1) / 2, h + 0.12); o.rotation_euler = (0, 0, math.pi / 2 if sens < 0 else -math.pi / 2)
    cyl(f'{nom}_faitage', 0.13, w, (x + cote * 3.15, (y0 + y1) / 2, h + 3.2), mat('faitage', '#b5583e', 0.8), rot=(math.pi / 2, 0, 0), n=12)


def maison(tmp, ph, nom, y0, y1, cote, h, coul, volet, rdc='porte', seed=0, ombre_rue=True, trou=None):
    """Façade pleine de détails (TOI) : soubassement, fenêtres éclairées à volets, balcons fleuris attachés, corniches,
    toit en tuiles, cheminée, gouttière, enseigne du rez-de-chaussée. cote = -1 (façade gauche) / +1 (droite)."""
    rnd = random.Random(seed)
    w = y1 - y0; yc = (y0 + y1) / 2; x = cote * XF
    # 21/12 §20 : jamais un aplat. 22/12 : une maison sur trois en pierre de taille chaude (comme la maison du jardin)
    pierre_ = rnd.random() < 0.33
    enduit = (MP.matiere('pierre', teinte=rnd.choice(['#ecd6ae', '#e2c49a', '#f0dcc0']), echelle=0.75) if pierre_ else
              MP.matiere('crepi', teinte=coul, echelle=0.8, varie=0.14))
    if trou is None:
        box(f'{nom}_mur', (0.5, w, h), (x + cote * 0.25, yc, h / 2), enduit)
    else:   # fenêtre ouverte sur une pièce : mur en 4 morceaux autour de l'ouverture (1,5 × 1,45 m)
        a, b = trou - 0.75, trou + 0.75
        box(f'{nom}_mur_g', (0.5, a - y0, h), (x + cote * 0.25, (y0 + a) / 2, h / 2), enduit)
        box(f'{nom}_mur_d', (0.5, y1 - b, h), (x + cote * 0.25, (b + y1) / 2, h / 2), enduit)
        box(f'{nom}_mur_b', (0.5, 1.5, 1.0), (x + cote * 0.25, trou, 0.5), enduit)
        box(f'{nom}_mur_h', (0.5, 1.5, h - 2.45), (x + cote * 0.25, trou, (h + 2.45) / 2), enduit)
    box(f'{nom}_socle', (0.56, w, 0.9), (x + cote * 0.22, yc, 0.45), MP.matiere('moellons', teinte='#c9b590', echelle=0.45))
    box(f'{nom}_corniche', (0.75, w + 0.1, 0.35), (x + cote * 0.12, yc, h + 0.1), mat('corniche', '#fbf3e4', 0.7), bevel=0.04)
    for z in [3.2 + 3.0 * k for k in range(int((h - 2) // 3))]:
        box(f'{nom}_bandeau_{z}', (0.6, w, 0.14), (x + cote * 0.2, yc, z), mat('bandeau', '#fbf3e4', 0.7))
    # corps de la maison derrière la façade (22/12 : vue d'en haut, une façade de 50 cm sous un toit de 6 m laissait voir le vide)
    fond_ = x + cote * 5.8
    def corps(k, xa, za):
        box(f'{nom}_corps{k}', (abs(fond_ - xa), w - 0.06, h + 0.3 - za), ((fond_ + xa) / 2, yc, (h + 0.3 + za) / 2), enduit)
    if trou is None:
        corps(0, x + cote * 0.45, 0.0)
    else:   # la pièce de Madame Garnier (3,2 m de profondeur, 3,3 m de haut) reste vide
        corps(0, x + cote * 0.45, 3.35); corps(1, x + cote * 3.2, 0.0)
    _toit(nom, x, y0, y1, cote, h, enduit)
    yq = y0 + w * rnd.uniform(0.2, 0.8); xq = x + cote * 2.0
    box(f'{nom}_chem', (0.7, 0.9, 2.0), (xq, yq, h + 2.6), MP.matiere('pierre', teinte='#d08a62', echelle=0.45))
    box(f'{nom}_chem_ch', (0.84, 1.04, 0.14), (xq, yq, h + 3.65), MP.matiere('dalles', teinte='#d8c8ae', echelle=0.4))
    for dy in (-0.22, 0.22):
        cyl(f'{nom}_mitron', 0.12, 0.34, (xq, yq + dy, h + 3.88), mat('mitron', '#c8623a', 0.8), n=14)
    cyl(f'{nom}_gout', 0.06, h, (x - cote * 0.04, y1 - 0.08, h / 2), mat('zinc', '#8a96a8', 0.4, 0.5), n=10)
    # fenêtres : étages
    vitre_on = mat('vitre_on', '#ffd890', 0.2, emit='#ffc870', emit_str=2.2)
    vitre_off = mat('vitre_off', '#3a4a78', 0.15)
    cadre = mat('cadre', '#fbf6ec', 0.6)
    vol = mat(f'volet_{volet}', volet, 0.7)
    n = max(1, int(w // 2.2)); pas = w / n
    for et in range(1, int((h - 1) // 3)):
        z = 1.6 + 3.0 * et
        for k in range(n):
            y = y0 + pas * (k + 0.5)
            on = rnd.random() < 0.72
            fenetre_rue(x, y, z, cote, volet, on, et == 1 and rnd.random() < 0.6, abs(seed * 31 + et * 7 + k), vitre_on, vitre_off,
                        mat('sangle', '#e8402a', 0.6))
    # rez-de-chaussée
    if rdc == 'porte':
        y = y0 + w * rnd.uniform(0.25, 0.4); _PORTES.append((cote, y))
        # porte en saillie de 2,5 cm sur le soubassement : face avant du socle = x - 0,06 → deux faces confondues = plaque NOIRE
        box(f'{nom}_porte', (0.1, 1.1, 2.2), (x - cote * 0.035, y, 1.1), MP.matiere('planches', teinte=volet, echelle=0.5))
        box(f'{nom}_imposte', (0.1, 1.1, 0.4), (x - cote * 0.035, y, 2.45), vitre_on)
        for dy in (-0.28, 0.0, 0.28):   # petits bois : une imposte vitrée, pas un pavé jaune
            box(f'{nom}_imp_bois', (0.03, 0.05, 0.4), (x - cote * 0.11, y + dy, 2.45), mat('cadre', '#fbf6ec', 0.6))
        sphere(f'{nom}_bouton', 0.04, (x - cote * 0.07, y + 0.38, 1.05), mat('laiton', '#e8b030', 0.3, 0.6))
        box(f'{nom}_marche', (0.45, 1.4, 0.22), (x - cote * 0.2, y, 0.11), MP.matiere('dalles', teinte='#d8c8ae', echelle=0.4))
        if rnd.random() < 0.7:   # pots fleuris de chaque côté de la porte (feuilles et fleurs une par une)
            for s_ in (-1, 1):
                DMC.pot(f'{nom}_pot{s_}', (x - cote * 0.32, y + s_ * 0.78, 0.16), r=0.17, graine=abs(seed) + s_ + 6,
                        fleurs=rnd.choice([('#e8402e', '#ff7a50', '#c82a2a'), ('#f6b0be', '#fbd8dc', '#e8788e'), ('#ffd23a', '#fff0a0', '#f5b020')]))
        if rnd.random() < 0.65:  # rosier grimpant à côté de la porte jusqu'au 1er étage
            yy = y - 0.95; rnd.random()   # côté opposé aux fenêtres du rez-de-chaussée
            NT.grimpant(f'{nom}_rosier', [(x, yy, 0.2, 0.18), (x, yy, 1.6, 0.3), (x, yy + 0.2, 3.0, 0.36), (x, yy + 0.6, 4.0, 0.28)],
                        n=1800, graine=abs(seed) + 3, normale=(-cote, 0, 0))
        # massifs au pied du mur (feuilles et fleurs une par une), jamais devant la porte ni les fenêtres basses
        for k, yy in enumerate([y0 + 0.6, y - 1.6, y1 - 0.6]):
            if rnd.random() < 0.6 and y0 + 0.4 < yy < y1 - 0.4 and abs(yy - y) > 1.2:
                NT.buisson(f'{nom}_massif{k}', (x - cote * 0.45, yy, 0.16), r=rnd.uniform(0.32, 0.45), graine=abs(seed) + k,
                           fleurs=rnd.choice([None, ['#f58ab0', '#ffd0dc', '#e8608c'], ['#b9a0f0', '#d8c8ff', '#9478e0'], ['#f0412c', '#ff6a3c', '#d42a30']]), part=0.3)
        prec = -1e9
        for k in range(2):
            yy = y + 1.65 + k * 2.0   # volets ouverts compris : 1,9 m par fenêtre
            if yy < y1 - 1.0:
                allumee = rnd.random() < 0.6
                for c, yp in TENUES:   # une poignée où un perso s'accroche reste sur le mur nu : la fenêtre se décale (la 47 était DERRIÈRE un volet)
                    if c == cote and abs(yy - yp) < 1.25 and yp + 1.25 < y1 - 0.95:
                        yy = yp + 1.25
                if yy - prec < 1.95:
                    continue
                prec = yy
                # même fenêtre que les étages (jambages, volets, rideaux) : jamais un aplat de couleur au rez-de-chaussée
                _VITRES_BASSES.append((cote, yy))
                fenetre_rue(x, yy, 1.75, cote, volet, allumee, False, abs(seed) * 13 + k, vitre_on, vitre_off,
                            mat('sangle', '#e8402a', 0.6), dl=0.4, dh=0.6)
    return enduit


def boutique(tmp, nom, y0, y1, cote, titre, coul, store, interieur):
    x = cote * XF; w = y1 - y0; yc = (y0 + y1) / 2
    box(f'{nom}_devanture', (0.3, w - 0.2, 3.1), (x + cote * 0.1, yc, 1.55), MP.matiere('planches', teinte=coul, echelle=0.5))
    # vitrine : fond chaud PEU émissif (2,5 = aplat blanc brûlé) + étagères garnies et petits bois devant (TOI : vitrines pleines)
    box(f'{nom}_vitrine', (0.1, w - 1.2, 1.8), (x - cote * 0.02, yc, 1.45), mat('vitrine_on', '#ffe6b0', 0.2, emit=interieur, emit_str=0.7))
    r_ = random.Random(nom); L = w - 1.3; bois = MP.matiere('planches', teinte='#8a5a3a', echelle=0.3)
    pal = ['#e8402a', '#f2c12e', '#3f8fd0', '#4ab07a', '#f07a3a', '#e8506a', '#fbf6ec', '#8a4ab0', '#c98a50']
    for zs in (0.72, 1.12):   # étagères basses seulement : le haut de la vitrine reste clair derrière les têtes (lisibilité)
        box(f'{nom}_etagere{zs}', (0.2, L, 0.04), (x - cote * 0.18, yc, zs), bois)
        yy = yc - L / 2 + 0.1
        while yy < yc + L / 2 - 0.1:
            hh = r_.uniform(0.12, 0.3); c = mat(f'produit_{r_.randrange(len(pal))}', r_.choice(pal), 0.45)
            if r_.random() < 0.5:
                cyl(f'{nom}_pr', r_.uniform(0.05, 0.08), hh, (x - cote * 0.18, yy, zs + 0.02 + hh / 2), c)
            else:
                box(f'{nom}_pr', (0.12, r_.uniform(0.1, 0.18), hh), (x - cote * 0.18, yy, zs + 0.02 + hh / 2), c)
            yy += r_.uniform(0.17, 0.26)
    for k in range(1, 4):
        box(f'{nom}_petitbois{k}', (0.05, 0.05, 1.8), (x - cote * 0.09, yc - L / 2 + k * L / 4, 1.45), bois)
    box(f'{nom}_traverse', (0.05, L, 0.05), (x - cote * 0.09, yc, 1.95), bois)
    p = _texte_img(tmp, f'ens_{nom}', titre, 1400, 200, DG._rgb(coul), (255, 250, 236), sz=0.6)
    image(f'{nom}_enseigne', p, w - 0.6, (w - 0.6) * 200 / 1400, (x - cote * 0.23, yc, 2.82), (math.pi / 2, 0, -cote * math.pi / 2), emit=0.6)
    # store à rayures
    for k in range(int(w / 0.5)):
        box(f'{nom}_store{k}', (1.0, 0.5, 0.06), (x - cote * 0.55, y0 + 0.25 + k * 0.5, 3.35), mat(f'store{k % 2}', store if k % 2 else '#fbf6ec', 0.7),
            rot=(0, cote * -0.35, 0))


def rue(sc, ph, tmp):
    os.makedirs(tmp, exist_ok=True)
    rnd = random.Random(47)
    # chaussée pavée + trottoirs + caniveaux + passages piétons
    box('chaussee', (6.0, 140, 0.2), (0, 10, -0.1), MP.matiere('pierre', teinte='#a99fb4', echelle=0.35))
    for s in (-1, 1):
        box(f'trottoir_{s}', (1.5, 140, 0.16), (s * 3.75, 10, 0.08), MP.matiere('dalles', teinte='#e6cfae', echelle=0.4))
        box(f'bordure_{s}', (0.16, 140, 0.18), (s * 3.02, 10, 0.09), mat('bordure', '#d8d0c8', 0.8))
    for k in range(7):
        box(f'pieton_{k}', (5.6, 0.45, 0.012), (0, -14 + k * 0.8, 0.006), mat('peinture', '#f6f2ea', 0.6)) if False else None
    for k in range(8):
        box(f'pieton_{k}', (0.45, 3.0, 0.012), (-2.6 + k * 0.75, -14, 0.006), mat('peinture', '#f6f2ea', 0.6))
    # façades des deux côtés, de y = -40 à y = +38 ; maisons de hauteurs et couleurs différentes
    y = -40.0; i = 0
    while y < 38:
        for cote in (-1, 1):
            pass
        y += 1
    for cote in (-1, 1):
        y = -40.0; i = 0 if cote < 0 else 3
        while y < 37:
            w = rnd.choice([5.0, 5.5, 6.0, 6.5])
            y1 = min(y + w, 38.0)
            h = rnd.choice([9.4, 9.4, 12.4, 12.4, 15.4])
            if cote > 0 and y <= BOULANGERIE[1] < y1:
                maison(tmp, ph, f'm{cote}_{i}', y, y1, cote, h, FACADES[i % 8], VOLETS[i % 6], rdc=None, seed=i * 7 + cote)
                boutique(tmp, 'boulangerie', y + 0.3, y1 - 0.3, cote, 'BOULANGERIE', '#b0463a', '#e8402a', '#ffcf80')
            elif y <= GARNIER[1] < y1 and cote > 0:
                maison(tmp, ph, f'm{cote}_{i}', y, y1, cote, h, FACADES[i % 8], VOLETS[i % 6], rdc=None, seed=i * 7 + cote, trou=GARNIER[1])
            elif rnd.random() < 0.25 and not (y - 1 <= 0 < y1 + 1 and cote < 0):
                maison(tmp, ph, f'm{cote}_{i}', y, y1, cote, h, FACADES[i % 8], VOLETS[i % 6], rdc=None, seed=i * 7 + cote)
                t, c, s_ = rnd.choice([('CAFÉ', '#2f7f5f', '#2f9a6a'), ('FLEURS', '#d05a8a', '#f07aa0'), ('PRESSE', '#3f5fb0', '#5f8fe0'),
                                       ('PHARMACIE', '#2f8f6a', '#4ad08a'), ('QUINCAILLERIE', '#7a4ab0', '#a07ad0')])
                boutique(tmp, f'bout_{cote}_{i}', y + 0.3, y1 - 0.3, cote, t, c, s_, '#ffe0a0')
            else:
                maison(tmp, ph, f'm{cote}_{i}', y, y1, cote, h, FACADES[i % 8], VOLETS[i % 6], seed=i * 7 + cote)
            y = y1; i += 1
    # poignées numérotées tous les 1,2 m sur les deux façades (gauche : numéros impairs, droite : pairs, comme les rues)
    n0 = {-1: 47 - 2 * 33, 1: 46 - 2 * 33}
    for cote in (-1, 1):
        for k in range(66):
            yy = -39.6 + k * 1.2
            num = n0[cote] + 2 * k
            if cote > 0 and abs(yy - GARNIER[1]) < 1.62:   # 22/12 fenêtre ouverte et volets de Madame Garnier : une plaque flottait dans le vide
                if yy < GARNIER[1] + 1.4:
                    continue
                yy += 0.5
            if (cote, round(yy, 2)) not in TENUES and any(c == cote and abs(yy - v) < 0.6 for c, v in _VITRES_BASSES + _PORTES):
                continue
            if num > 0 and abs(yy - BOULANGERIE[1]) > 0.1:
                poignee(tmp, num, cote * (XF - 0.04), yy, cote)
    # mobilier : lampadaires (chauds), bancs ATTACHÉS, poubelles sanglées, bouche d'incendie, plantes, vélos cadenassés
    for k in range(9):
        yy = -36 + k * 9
        cote = -1 if k % 2 else 1
        gltf(ph, 'street_lamp_01', (cote * 3.3, yy, 0.16), rot_z=(math.pi / 2 if cote > 0 else -math.pi / 2), scale=1.0)
        L = bpy.data.lights.new(f'lampe_{k}', 'POINT'); L.energy = 260; L.color = (1.0, 0.78, 0.45); L.shadow_soft_size = 0.3
        lo = bpy.data.objects.new(f'lampe_{k}', L); lo.location = (cote * 2.7, yy, 4.6); sc.collection.objects.link(lo); lo['nuit'] = 260
        if k % 3 == 1:
            gltf(ph, 'painted_wooden_bench', (cote * 3.9, yy + 3, 0.16), rot_z=(-math.pi / 2 if cote < 0 else math.pi / 2))
            for dy in (-0.6, 0.6):
                box(f'chaine_banc_{k}{dy}', (0.6, 0.05, 0.05), (cote * 4.2, yy + 3 + dy, 0.3), mat('chaine', '#c8c8d0', 0.3, 0.8))
        if k % 3 == 2:
            gltf(ph, 'metal_trash_can', (cote * 3.6, yy - 2.5, 0.16))
            box(f'sangle_poub_{k}', (0.62, 0.62, 0.06), (cote * 3.6, yy - 2.5, 0.6), mat('sangle', '#e8402a', 0.6))
    gltf(ph, 'fire_hydrant', (-3.4, -5.5, 0.16))
    for k, yy in enumerate([-30, -19, -8, 4, 15, 26]):
        gltf(ph, 'potted_plant_02', ((-1) ** k * 3.6, yy, 0.16), scale=1.3)
    # câbles et guirlandes d'une façade à l'autre (la rue a l'air habitée, et on voit l'échelle du ciel)
    guir = mat('guirlande', '#fff2c0', 0.3, emit='#ffd27a', emit_str=4.0)
    for k, yy in enumerate([-24, -12, 3, 18]):
        def fn(bm, yy=yy):
            pts = [(-XF, yy, 7.0)] + [(-XF + 9 * j / 10, yy, 7.0 - 0.9 * math.sin(math.pi * j / 10)) for j in range(1, 10)] + [(XF, yy, 7.0)]
            for a, b in zip(pts, pts[1:]):
                _ligne(bm, a, b, 0.012)
        _maillage(f'cable_{k}', fn, mat('cable', '#2a2a36', 0.5))
        for j in range(1, 10):
            sphere(f'ampoule_{k}_{j}', 0.07, (-XF + 9 * j / 10, yy, 7.0 - 0.9 * math.sin(math.pi * j / 10) - 0.1), guir)
    # terrain derrière les maisons : herbe et arbres (vue du Filet, la rue flottait dans le ciel)
    box('terrain', (900, 900, 0.2), (0, 20, -0.32), MP.matiere('herbe'))
    ra = random.Random(5)
    for k in range(170):   # instances de 3 maillages
        s = -1 if k % 2 else 1; d_ = 14 + 100 * ra.random() ** 1.6
        NT.arbre(f'arbre_{k}', (s * d_, ra.uniform(-50, 150), -0.22), h=ra.uniform(4.5, 7.0), graine=k)
    tour(sc, tmp)
    filet(sc)
    garnier_piece(tmp, ph)


def _cadran_img(tmp):
    """Face d'horloge peinte façon TOI : crème chaud dégradé, couronne bleue à points dorés, chiffres ronds, minutes,
    ciel étoilé et petite ville tête en bas au centre (la règle de la ville se lit même sur l'horloge)."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    S = 1024; im = Image.new('RGB', (S, S), (255, 244, 214)); d = ImageDraw.Draw(im); c = S / 2
    for k in range(60, 0, -1):   # dégradé radial crème → abricot au bord
        r = c * k / 60; t = k / 60; col = tuple(int(a + (b - a) * t ** 2) for a, b in zip((255, 248, 226), (250, 214, 160)))
        d.ellipse([c - r, c - r, c + r, c + r], fill=col)
    d.ellipse([c - 500, c - 500, c + 500, c + 500], outline=(43, 36, 112), width=26)
    d.ellipse([c - 455, c - 455, c + 455, c + 455], outline=(63, 95, 176), width=34)
    for k in range(60):   # points dorés sur la couronne + minutes
        a = k * math.pi / 30; R = 455
        if k % 5:
            d.ellipse([c + R * math.sin(a) - 7, c - R * math.cos(a) - 7, c + R * math.sin(a) + 7, c - R * math.cos(a) + 7], fill=(242, 193, 46))
        r1, r2 = 405, 385 if k % 5 else 365
        d.line([c + r1 * math.sin(a), c - r1 * math.cos(a), c + r2 * math.sin(a), c - r2 * math.cos(a)], fill=(43, 36, 112), width=6 if k % 5 else 12)
    f = _font(92)
    for h in range(1, 13):
        a = h * math.pi / 6; R = 300; tx = str(h)
        w_ = d.textlength(tx, font=f); d.text((c + R * math.sin(a) - w_ / 2, c - R * math.cos(a) - 58), tx, font=f, fill=(43, 36, 112),
                                             stroke_width=4, stroke_fill=(255, 250, 236))
    base = im; im = Image.new('RGB', (S, S), (46, 52, 128)); d = ImageDraw.Draw(im)   # médaillon : ciel de nuit, dessiné à part puis découpé en rond
    rnd = random.Random(12)
    for _ in range(40):
        xx, yy = c + rnd.uniform(-150, 150), c + rnd.uniform(-150, 40)
        if (xx - c) ** 2 + (yy - c) ** 2 < 165 ** 2:
            r = rnd.choice([2, 3, 4]); d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 246, 210))
    cols = [(232, 80, 106), (242, 193, 46), (63, 143, 208), (74, 176, 122), (240, 122, 58)]
    for k, (dx, hh) in enumerate([(-120, 70), (-75, 95), (-25, 60), (25, 105), (75, 80), (118, 60)]):   # maisons pendues au haut du médaillon
        x0 = c + dx - 22; y0 = c - 200
        d.rectangle([x0, y0, x0 + 44, y0 + hh], fill=cols[k % 5], outline=(43, 36, 112), width=4)
        d.polygon([(x0 - 4, y0 + hh), (x0 + 48, y0 + hh), (x0 + 22, y0 + hh + 28)], fill=(200, 85, 58), outline=(43, 36, 112))
        d.rectangle([x0 + 14, y0 + 14, x0 + 30, y0 + 32], fill=(255, 216, 144))
    d.ellipse([c + 70, c + 40, c + 130, c + 100], fill=(255, 244, 214))   # lune
    d.ellipse([c + 88, c + 30, c + 148, c + 90], fill=(46, 52, 128))
    m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse([c - 185, c - 185, c + 185, c + 185], fill=255)
    base.paste(im, (0, 0), m); im = base; d = ImageDraw.Draw(im)
    d.ellipse([c - 190, c - 190, c + 190, c + 190], outline=(242, 193, 46), width=10)
    im = im.filter(ImageFilter.SMOOTH)
    p = os.path.join(tmp, 'cadran_peint.png'); im.save(p)
    return p


def tour(sc, tmp):
    """Tour de l'horloge au bout de la rue : cadran éclairé (aiguilles animables : objets 'aig_h', 'aig_m'), échelle jusqu'au Filet."""
    x, y = TOUR
    pierre = MP.matiere('pierre', teinte='#e8c79a', echelle=0.9)
    box('tour', (7, 7, 50), (x, y, 25), pierre, bevel=0.1)
    for z in (12, 24, 36, 49):
        box(f'tour_cor_{z}', (7.6, 7.6, 0.6), (x, y, z), mat('corniche', '#fbf3e4', 0.7))
    box('tour_toit', (8, 8, 1.2), (x, y, 50.6), mat('zinc_tour', '#3a7a8a', 0.4, 0.3))
    cyl('cadran', 2.4, 0.2, (x, y - 3.55, 30), mat('cadran', '#fff6dc', 0.4, emit='#fff0c8', emit_str=1.1), rot=(math.pi / 2, 0, 0), n=48)   # 21/12 3.0 = cadran brûlé (blanc) en gros plan
    cyl('cadran_bord', 2.6, 0.12, (x, y - 3.52, 30), mat('laiton', '#e8b030', 0.3, 0.6), rot=(math.pi / 2, 0, 0), n=48)
    # 22/12 : cadran PEINT (chiffres, couronnes, étoiles, ville à l'envers) plaqué sur la face : en gros plan, plus jamais un disque blanc vide
    p = _cadran_img(tmp)
    mc = bpy.data.materials.new('cadran_peint'); mc.use_nodes = True; nt = mc.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p)
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 0.55; b.inputs['Roughness'].default_value = 0.45
    def disque(bm, r=2.38, n=96):
        c = bm.verts.new((0, 0, 0)); vs = [bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
        uv = bm.loops.layers.uv.new()
        for k in range(n):
            f = bm.faces.new((c, vs[k], vs[(k + 1) % n]))
            for l in f.loops:
                l[uv].uv = (0.5 + l.vert.co.x / (2 * r), 0.5 + l.vert.co.y / (2 * r))
    o = DG._obj('cadran_face', disque, mc); o.location = (x, y - 3.657, 30); o.rotation_euler = (math.pi / 2, 0, 0)
    # 22/12 : plus de graduations en boîtes (elles doublaient les traits peints de cadran_face)
    for nom, L, ep in (('aig_h', 1.25, 0.16), ('aig_m', 1.95, 0.1), ('aig_s', 2.05, 0.04)):
        piv = bpy.data.objects.new(nom, None); piv.location = (x, y - 3.72 - (0.02 if nom == 'aig_s' else 0), 30); sc.collection.objects.link(piv)
        a = box(nom + '_geo', (ep, 0.04, L), (0, 0, L / 2 - 0.15), mat('aig_rouge' if nom == 'aig_s' else 'encre', '#d8302a' if nom == 'aig_s' else '#2b2470', 0.4))
        a.parent = piv
    sphere('cadran_centre', 0.18, (x, y - 3.76, 30), mat('laiton', '#e8b030', 0.3, 0.6))
    # échelle des Gardiens le long de la tour, jusqu'au Filet
    rouge = mat('echelle', '#d8402f', 0.5, 0.2)
    xe = x + 2.9   # 21/12 sur le côté : au milieu, elle passait devant le cadran (gros plans de l'horloge masqués)
    def ech(bm):
        for s in (-0.35, 0.35):
            _ligne(bm, (xe + s, y - 3.7, 0.5), (xe + s, y - 3.7, Z_FILET), 0.04)
        for k in range(int(Z_FILET / 0.35)):
            _ligne(bm, (xe - 0.35, y - 3.7, 0.5 + k * 0.35), (xe + 0.35, y - 3.7, 0.5 + k * 0.35), 0.025)
    _maillage('echelle', ech, rouge)
    p = _texte_img(tmp, 'gardiens', 'GARDIENS DU FILET', 1200, 160, (40, 50, 110), (255, 214, 70), sz=0.55)
    image('plaque_gardiens', p, 4.0, 0.53, (x, y - 3.56, 7.5), (math.pi / 2, 0, 0), emit=0.8)
    box('porte_tour', (1.6, 0.2, 3.0), (x, y - 3.5, 1.5), mat('porte_tour', '#3f5fb0', 0.5))


def _onde(x, y):
    """Le Filet n'est pas un plafond : il ondule (creux de 1,5 m entre les points d'accroche)."""
    return -1.5 * (math.sin(x * 0.11) ** 2 + math.sin(y * 0.09 + 1) ** 2) / 2


def filet(sc):
    """Le Filet : mailles de 3 m sur toute la ville, cordes claires qui se lisent sur le ciel ; trou réparé au scotch."""
    corde = mat('corde', '#f2dcae', 0.7, emit='#ffe2a0', emit_str=0.55)
    C = 4.0; N = 26
    hx, hy = HOLE
    def dans_trou(p, r=2.2):
        return (p[0] - hx) ** 2 + (p[1] - hy) ** 2 < r * r
    def fn(bm):
        for i in range(-N, N + 1):
            for j in range(-N, N):
                for a, b in (((i * C, j * C), (i * C, (j + 1) * C)), ((j * C, i * C), ((j + 1) * C, i * C))):
                    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 10)
                    if dans_trou(mid):
                        continue
                    sag = 0.0
                    za = Z_FILET + _onde(a[0], a[1] + 10); zb = Z_FILET + _onde(b[0], b[1] + 10)
                    _ligne(bm, (a[0], a[1] + 10, za), (b[0], b[1] + 10, zb), 0.08)
        # noeuds aux croisements (petits cubes)
        for i in range(-N, N + 1, 1):
            for j in range(-N, N + 1, 1):
                p = (i * C, j * C + 10)
                if not dans_trou(p, 2.6):
                    bmesh.ops.create_cube(bm, size=0.26, matrix=__import__('mathutils').Matrix.Translation((p[0], p[1], Z_FILET + _onde(*p))))
    _maillage('filet', fn, corde)
    # scotch argenté en travers du trou
    scotch = mat('scotch', '#c8ccd8', 0.25, 0.6)
    for k, a in enumerate([0.3, 1.2, 2.1, 2.8]):
        box(f'scotch_{k}', (4.6, 0.35, 0.04), (hx, hy, Z_FILET + _onde(hx, hy) - 0.05), scotch, rot=(0, 0, a))


def _capitons(nom, x0, x1, y0, y1, z, pas, couls, bouton):
    """Plafond capitonné : coussins carrés bombés jointifs (couleurs alternées) et un bouton à chaque croisement.
    (22/12 : des sphères écrasées espacées ressemblaient à des galets.)"""
    n, m = max(1, round((x1 - x0) / pas)), max(1, round((y1 - y0) / pas)); a, b = (x1 - x0) / n, (y1 - y0) / m; k = 9
    def coussin(bm):
        g = [[bm.verts.new(((u / (k - 1) - .5) * a, (v / (k - 1) - .5) * b, -0.17 * (max(0, math.sin(math.pi * u / (k - 1)) * math.sin(math.pi * v / (k - 1)))) ** 0.45)) for u in range(k)] for v in range(k)]
        for v in range(k - 1):
            for u in range(k - 1):
                f = bm.faces.new((g[v][u], g[v + 1][u], g[v + 1][u + 1], g[v][u + 1])); f.smooth = True
    mats = [mat(f'{nom}_{c}', c, 0.9) for c in couls]; me = []
    for c in mats:
        o = _maillage(nom, coussin, c); me.append(o.data); bpy.data.objects.remove(o)
    for i in range(n):
        for j in range(m):
            o = bpy.data.objects.new(f'{nom}_{i}{j}', me[(i + j) % len(me)]); bpy.context.scene.collection.objects.link(o)
            o.location = (x0 + (i + .5) * a, y0 + (j + .5) * b, z)
            if i and j:
                sphere(f'{nom}_bt_{i}{j}', 0.035, (x0 + i * a, y0 + j * b, z - 0.01), mat(f'bouton_{bouton}', bouton, 0.5))


def _tableau(tmp, k):
    """Petites toiles peintes : 0 collines, 1 bouquet, 2 la ville et son Filet, 3 aube sur les toits (vue par une fenêtre ou une porte)."""
    from PIL import Image, ImageDraw, ImageFilter
    W, H = (1200, 700) if k == 3 else (600, 420) if k != 1 else (420, 560)
    haut, bas = {0: ((120, 190, 235), (250, 232, 190)), 1: ((255, 236, 200), (250, 214, 170)), 2: ((44, 46, 120), (130, 90, 180)), 3: ((120, 170, 226), (255, 190, 140))}[k]
    im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    for yy in range(H):
        t = yy / H; d.line([(0, yy), (W, yy)], fill=tuple(int(a + (b - a) * t) for a, b in zip(haut, bas)))
    r = random.Random(k)
    if k == 0:
        d.ellipse([430, 40, 510, 120], fill=(255, 224, 120))
        for i, c in enumerate([(96, 160, 120), (120, 184, 90), (74, 140, 70)]):
            d.ellipse([-200 + i * 190, 220 + i * 40, 420 + i * 200, 720], fill=c)
        d.rectangle([250, 250, 310, 300], fill=(240, 214, 170)); d.polygon([(240, 252), (320, 252), (280, 214)], fill=(200, 84, 60))
    elif k == 1:
        d.polygon([(150, 360), (270, 360), (250, 520), (170, 520)], fill=(63, 120, 190))
        for _ in range(46):
            a = r.uniform(0, 6.28); q = 120 * r.random() ** .5; x_, y_ = 210 + q * math.cos(a), 240 + q * .9 * math.sin(a); s = r.uniform(16, 30)
            d.ellipse([x_ - s, y_ - s, x_ + s, y_ + s], fill=r.choice([(232, 64, 60), (250, 130, 80), (246, 170, 190), (90, 160, 80), (120, 184, 90)]))
    else:
        if k == 3:   # nuages roses
            for _ in range(9):
                x_, y_ = r.uniform(0, W), r.uniform(60, 280)
                for j in range(5):
                    s = r.uniform(24, 46); d.ellipse([x_ + j * 36 - s, y_ - s * .6, x_ + j * 36 + s, y_ + s * .6], fill=(255, 226, 206))
        x_ = -20
        while x_ < W:
            l = r.uniform(70, 130); h_ = r.uniform(.35, .62) * H; c = r.choice([(243, 201, 106), (238, 143, 106), (159, 211, 182), (233, 163, 184), (142, 195, 232)])
            if k == 2:
                c = tuple(int(v * .55 + q * .45) for v, q in zip(c, (60, 50, 130)))
            d.rectangle([x_, H - h_, x_ + l, H], fill=c); d.polygon([(x_ - 8, H - h_), (x_ + l + 8, H - h_), (x_ + l / 2, H - h_ - 46)], fill=(196, 92, 66) if k == 3 else (120, 60, 90))
            for yy in range(int(H - h_ + 24), H - 30, 62):
                for xx in range(int(x_ + 14), int(x_ + l - 24), 36):
                    d.rectangle([xx, yy, xx + 18, yy + 28], fill=(255, 224, 140) if r.random() < .6 else (90, 110, 160))
            x_ += l + 4
        if k == 2:
            for j in range(-6, 16):
                d.line([(j * 60, 0), (j * 60 + 200, 130)], fill=(255, 240, 200), width=3); d.line([(j * 60 + 200, 0), (j * 60, 130)], fill=(255, 240, 200), width=3)
    p = os.path.join(tmp, f'tableau_{k}.png'); im.filter(ImageFilter.SMOOTH_MORE).save(p); return p


def garnier_piece(tmp, ph):
    """Fenêtre du rez-de-chaussée de Madame Garnier (façade droite) + sa pièce derrière : plafond matelassé, pots de
    géraniums sanglés, lampe ; on y dort la nuit sur le plafond."""
    x, y = GARNIER
    # encadrement façon TOI (22/12) : linteau et jambages en pierres, appui, volets en planches, comme les autres fenêtres,
    # mais OUVERTE : ni vitre, ni croisillons, ni rideaux
    avant = set(bpy.data.objects)
    DMC.fenetre(-0.75, 0.75, 1.0, 2.45, 0.0, volets='#2f7f5f', jardiniere=False, allumee=True, graine=4)
    for o in set(bpy.data.objects) - avant:
        if o.name.split('.')[0] in ('vitre', 'cadre', 'rideau'):
            bpy.data.objects.remove(o)
    # jardinière basse (les fleurs ne cachent ni ses mains ni son visage), sanglée de rouge (loi de la ville)
    DMC.boite('jardiniere', (-0.72, -0.40, 0.70), (0.72, -0.14, 0.92), MP.matiere('planches', '#e0853a', .5, (0, 90, 0)), .015)
    rr = random.Random(4)
    NT.poser(NT.touffe('garnier_geranium', [(-0.62 + k * 0.155, 0, rr.uniform(-.02, .03), rr.uniform(.11, .15)) for k in range(9)], 1500, .045,
                       NT.SAISONS['ete'][0], ['#f0412c', '#ff6a3c', '#d42a30'], .5, 4), 'garnier_geranium', (0, -0.27, 0.96))
    for dx in (-0.45, 0.45):
        DMC.boite('sangle', (dx - 0.035, -0.415, 0.685), (dx + 0.035, -0.11, 0.935), mat('sangle', '#e8402a', 0.6), 0.006)
    E = bpy.data.objects.new('garnier_fenetre', None); bpy.context.scene.collection.objects.link(E)
    E.location = (x, y, 0.0); E.rotation_euler.z = -math.pi / 2
    for o in set(bpy.data.objects) - avant:
        if o is not E and o.parent is None:
            o.parent = E
    # pièce derrière : elle COMMENCE derrière le mur (x + 0,5). À x + 0, ses cloisons affleuraient la façade : deux faces confondues = bandes NOIRES
    papier = MP.matiere('crepi', teinte='#f29ab4', echelle=0.5, varie=0.1); xa, xb = x + 0.45, x + 3.0; xm, dx_ = (xa + xb) / 2, xb - xa
    box('garnier_fond', (0.2, 4.0, 3.2), (x + 3.0, y, 1.6), papier)
    for s in (-1, 1):
        box(f'garnier_mur_{s}', (dx_, 0.2, 3.2), (xm, y + s * 2.0, 1.6), papier)
    box('garnier_sol', (dx_, 4.0, 0.1), (xm, y, 0.0), MP.matiere('planches', teinte='#d89a5a', echelle=0.5))
    box('garnier_lambris', (0.06, 3.8, 1.0), (x + 2.88, y, 0.5), MP.matiere('planches', teinte='#fbe6d0', echelle=0.4))
    # cadres et étagère VISSÉS au mur du fond
    for k, (dy, z, l, hh) in enumerate([(-0.95, 1.75, 0.6, 0.45), (-0.2, 1.95, 0.42, 0.55), (0.55, 1.7, 0.7, 0.5)]):
        box(f'garnier_cadre_{k}', (0.05, l + 0.1, hh + 0.1), (x + 2.88, y + dy, z), MP.matiere('planches', teinte='#8a5230', echelle=0.3))
        image(f'garnier_toile_{k}', _tableau(tmp, k), l, hh, (x + 2.845, y + dy, z), (math.pi / 2, 0, -math.pi / 2), emit=0.25)
    # plafond matelassé : coussins capitonnés (on y dort la nuit)
    box('garnier_plafond', (dx_, 4.0, 0.15), (xm, y, 3.2), mat('plafond_mat', '#e88aa8', 0.9))
    _capitons('garnier_cous', xa + 0.2, xb - 0.1, y - 1.9, y + 1.9, 3.12, 0.62, ['#f0a0bc', '#e890b0'], '#ffd23a')
    # géraniums en pots ACCROCHÉS au plafond, tête en bas (pour la nuit) + lampe chaude
    for k in range(3):
        av = set(bpy.data.objects); DMC.pot(f'garnier_pot_{k}', (0, 0, 0), r=0.13, h=0.2, graine=60 + k)
        P = bpy.data.objects.new(f'garnier_pend_{k}', None); bpy.context.scene.collection.objects.link(P)
        P.location = (x + 1.0 + k * 0.7, y + 1.2, 3.04); P.rotation_euler = (math.pi, 0, 0)
        for o in set(bpy.data.objects) - av:
            if o is not P and o.parent is None:
                o.parent = P
    L = bpy.data.lights.new('garnier_lampe', 'POINT'); L.energy = 55; L.color = (1.0, 0.8, 0.55)
    lo = bpy.data.objects.new('garnier_lampe', L); lo.location = (x + 1.6, y, 2.3); bpy.context.scene.collection.objects.link(lo)
    gltf(ph, 'ArmChair_01', (x + 2.35, y + 1.25, 0.05), rot_z=math.pi / 2)


# ------------------------------------------------------------------------------------------------ cuisine de la famille
def _radio(x, y, z):
    """Vieux poste de radio dessiné (coque rouge, deux haut-parleurs, cadran éclairé, boutons, antenne), face à -X, sanglé."""
    coque = mat('radio_coque', '#d8402f', 0.4); creme = mat('radio_creme', '#fbecc8', 0.5); noir = mat('radio_noir', '#2b2a48', 0.6); lai = mat('laiton', '#e8b030', 0.3, 0.6)
    box('radio', (0.2, 0.66, 0.36), (x, y, z + 0.19), coque, bevel=0.04)
    box('radio_face', (0.02, 0.6, 0.3), (x - 0.1, y, z + 0.19), creme, bevel=0.008)
    for s in (-1, 1):
        for r, e, m in ((0.105, 0.012, lai), (0.09, 0.02, noir), (0.055, 0.026, mat('radio_cone', '#5a5880', 0.7)), (0.025, 0.034, lai)):
            cyl(f'radio_hp{s}{r}', r, e, (x - 0.11 - e / 2, y + s * 0.185, z + 0.155), m, rot=(0, math.pi / 2, 0), n=32)
    box('radio_cadran', (0.02, 0.5, 0.055), (x - 0.112, y, z + 0.295), mat('radio_cadran', '#ffe08a', 0.3, emit='#ffd060', emit_str=0.9))
    for k in range(13):
        box(f'radio_grad{k}', (0.004, 0.005, 0.03 if k % 3 == 0 else 0.018), (x - 0.124, y - 0.22 + k * 0.0367, z + 0.29), noir)
    box('radio_aig', (0.006, 0.009, 0.055), (x - 0.126, y + 0.07, z + 0.295), mat('radio_aig', '#e8203a', 0.4))
    for k in range(3):
        cyl(f'radio_bt{k}', 0.02, 0.03, (x - 0.125, y, z + 0.085 + k * 0.06), [lai, noir, coque][k], rot=(0, math.pi / 2, 0), n=18)
    def fil(bm):
        _ligne(bm, (x + 0.05, y - 0.27, z + 0.36), (x + 0.02, y - 0.5, z + 0.8), 0.006)
        for a, b in (((x, y - 0.24, z + 0.36), (x, y - 0.24, z + 0.45)), ((x, y + 0.24, z + 0.36), (x, y + 0.24, z + 0.45)), ((x, y - 0.25, z + 0.45), (x, y + 0.25, z + 0.45))):
            _ligne(bm, a, b, 0.013)
    _maillage('radio_poignee', fil, lai)
    for s in (-1, 1):
        box(f'radio_sangle{s}', (0.225, 0.035, 0.385), (x, y + s * 0.305, z + 0.188), mat('sangle_bleue', '#3f5fb0', 0.6))


def cuisine(sc, ph, tmp):
    """Cuisine vue de l'intérieur (x de -3 à 3, y de -3 à 3 autour de CUISINE) : la porte d'entrée en y = +3 (Papa entre),
    fenêtre à l'aube en x = -3, plafond matelassé, frigo et meubles SANGLÉS, poignées près de la porte, radio sur le plan
    de travail, table au milieu (assiettes vissées)."""
    ox, oy = CUISINE
    mur = MP.matiere('crepi', teinte='#f0b85c', echelle=0.6, varie=0.14)
    box('cui_sol', (6.2, 6.2, 0.1), (ox, oy, -0.05), MP.matiere('damier', echelle=0.75))
    for s in (-1, 1):
        box(f'cui_mur_x{s}', (0.2, 6.2, 2.8), (ox + s * 3.1, oy, 1.4), mur)
    box('cui_mur_y-', (6.2, 0.2, 2.8), (ox, oy - 3.1, 1.4), mur)
    # mur du fond (porte d'entrée) en deux morceaux autour de la porte
    box('cui_mur_y+a', (2.2, 0.2, 2.8), (ox - 2.0, oy + 3.1, 1.4), mur)
    box('cui_mur_y+b', (2.8, 0.2, 2.8), (ox + 1.7, oy + 3.1, 1.4), mur)
    box('cui_mur_y+c', (1.2, 0.2, 0.6), (ox - 0.3, oy + 3.1, 2.5), mur)
    porte = box('cui_porte', (1.0, 0.08, 2.15), (ox - 0.3, oy + 3.12, 1.08), MP.matiere('planches', teinte='#3f5fb0', echelle=0.5))
    porte['porte'] = 1
    # dehors : la rue peinte à l'aube (un panneau blanc émissif = porte brûlée), dalles du seuil, arbuste
    image('cui_dehors', _tableau(tmp, 3), 7.0, 4.08, (ox - 0.8, oy + 7.0, 1.6), (math.pi / 2, 0, 0), emit=0.55)
    box('cui_seuil', (7.0, 4.0, 0.1), (ox - 0.8, oy + 5.1, -0.07), MP.matiere('dalles', teinte='#e6cfae', echelle=0.4))
    NT.buisson('cui_buisson', (ox - 1.6, oy + 5.6, 0.0), r=0.5, graine=3, fleurs=['#f58ab0', '#ffd0dc', '#e8608c'], part=0.3)
    # lambris bas sur les murs + cimaise : jamais un grand mur nu
    lam = MP.matiere('planches', teinte='#7fb8c8', echelle=0.42); cim = MP.matiere('planches', teinte='#fbf0dc', echelle=0.3, rot=(0, 90, 0))
    for nm, c, t in (('g', (ox - 2.98, oy, 0.48), (0.05, 6.0, 0.96)), ('d', (ox + 2.98, oy, 0.48), (0.05, 6.0, 0.96)), ('ar', (ox, oy - 2.98, 0.48), (6.0, 0.05, 0.96)),
                     ('ava', (ox - 1.96, oy + 2.98, 0.48), (2.08, 0.05, 0.96)), ('avb', (ox + 1.66, oy + 2.98, 0.48), (2.68, 0.05, 0.96))):
        box(f'cui_lambris_{nm}', t, c, lam); box(f'cui_cimaise_{nm}', (t[0] + 0.05, t[1] + 0.05, 0.07), (c[0], c[1], 0.98), cim)
    # encadrement de la porte
    for dx in (-0.86, 0.26):
        box(f'cui_montant{dx}', (0.12, 0.3, 2.19), (ox + dx, oy + 3.07, 1.095), cim)
    box('cui_traverse', (1.36, 0.3, 0.14), (ox - 0.3, oy + 3.07, 2.26), cim)
    # mur de la porte : cadres vissés, fanions d'anniversaire
    for k, (dx, z, l, hh, t) in enumerate([(0.95, 1.95, 0.62, 0.44, 2), (1.7, 1.98, 0.4, 0.54, 1), (2.45, 1.95, 0.62, 0.44, 0)]):
        box(f'cui_tab_c{k}', (l + 0.1, 0.05, hh + 0.1), (ox + dx, oy + 2.98, z), MP.matiere('planches', teinte='#8a5230', echelle=0.3))
        image(f'cui_tab{k}', _tableau(tmp, t), l, hh, (ox + dx, oy + 2.945, z), (math.pi / 2, 0, 0), emit=0.2)
    pal = ['#e8402a', '#f2c12e', '#3f8fd0', '#4ab07a', '#e8506a']
    for (xa, ya, xb, yb, n) in ((0.35, 2.93, 2.95, 2.93, 11), (-2.93, 2.1, -2.93, -2.6, 18)):
        for k in range(n):
            u = (k + .5) / n; px_, py_ = ox + xa + (xb - xa) * u, oy + ya + (yb - ya) * u; pz = 2.52 - 0.16 * math.sin(math.pi * u)
            lx, ly = (0.1, 0) if ya == yb else (0, 0.1)
            _maillage(f'cui_fanion{k}', lambda bm, a=(px_, py_, pz, lx, ly): bm.faces.new([bm.verts.new((a[0] - a[3], a[1] - a[4], a[2])), bm.verts.new((a[0] + a[3], a[1] + a[4], a[2])), bm.verts.new((a[0], a[1], a[2] - 0.24))]),
                      mat(f'fanion{k % 5}', pal[k % 5], 0.8))
    # plinthes, frise carrelée derrière le plan de travail
    box('cui_joint', (0.04, 3.7, 0.76), (ox + 2.99, oy - 0.8, 1.32), mat('joint', '#fbf6ec', 0.8))
    for i in range(18):   # carreaux bleus et crème posés un par un (une texture de carrelage photo virait au gris sombre)
        for j in range(4):
            box(f'cui_carreau{i}{j}', (0.03, 0.19, 0.17), (ox + 2.96, oy - 2.55 + i * 0.205, 1.05 + j * 0.185), mat(f'carreau{(i + j) % 2}', ['#6fb6d8', '#f6ead0'][(i + j) % 2], 0.35), bevel=0.012)
    # plafond matelassé (la nuit, on tombe dessus) : capitons bleu pâle
    box('cui_plafond', (6.2, 6.2, 0.12), (ox, oy, 2.86), mat('plafond_cui', '#cfe0f6', 0.9))
    _capitons('cui_cap', ox - 3.0, ox + 3.0, oy - 3.0, oy + 3.0, 2.785, 0.75, ['#8fbce8', '#a4caf0'], '#ffd23a')
    # fenêtre à l'aube (mur x = -3)
    image('cui_fenetre', _tableau(tmp, 3), 2.06, 1.2, (ox - 2.985, oy - 0.6, 1.6), (math.pi / 2, 0, math.pi / 2), emit=0.45)   # la ville à l'aube (jamais un rectangle blanc)
    for s in (-1, 1):
        box(f'cui_fen_jamb{s}', (0.14, 0.1, 1.3), (ox - 2.97, oy - 0.6 + s * 0.84, 1.6), mat('cadre', '#fbf6ec', 0.6))
    for dz in (-0.62, 0.62):
        box(f'cui_fen_cadre{dz}', (0.14, 1.75, 0.1), (ox - 2.97, oy - 0.6, 1.6 + dz), mat('cadre', '#fbf6ec', 0.6))
    box('cui_fen_meneau', (0.12, 0.08, 1.2), (ox - 2.97, oy - 0.6, 1.6), mat('cadre', '#fbf6ec', 0.6))
    for s in (-1, 1):
        box(f'cui_rideau{s}', (0.1, 0.4, 1.5), (ox - 2.92, oy - 0.6 + s * 0.95, 1.65), mat('rideau', '#f07a5a', 0.9))
    A = bpy.data.lights.new('cui_aube', 'AREA'); A.energy = 260; A.size = 1.6; A.color = (1.0, 0.72, 0.5)
    ao = bpy.data.objects.new('cui_aube', A); ao.location = (ox - 3.4, oy - 0.6, 1.7); ao.rotation_euler = (0, -math.pi / 2, 0); sc.collection.objects.link(ao)
    # plan de travail + meubles (mur x = +3) ; tout est sanglé
    bois = MP.matiere('planches', teinte='#d89a5a', echelle=0.4, rot=(0, 0, 90))
    box('cui_plan', (0.7, 3.6, 0.9), (ox + 2.7, oy - 0.8, 0.45), MP.matiere('planches', teinte='#5aa08a', echelle=0.45))
    box('cui_plan_top', (0.76, 3.7, 0.06), (ox + 2.7, oy - 0.8, 0.92), bois)
    for k in range(4):
        box(f'cui_porte_b{k}', (0.02, 0.8, 0.7), (ox + 2.34, oy - 2.2 + k * 0.92, 0.45), MP.matiere('planches', teinte='#6ab89a', echelle=0.35))
        sphere(f'cui_bouton{k}', 0.03, (ox + 2.32, oy - 1.9 + k * 0.92, 0.7), mat('laiton', '#e8b030', 0.3, 0.6))
    box('cui_haut', (0.4, 3.0, 0.7), (ox + 2.85, oy - 0.8, 2.15), MP.matiere('planches', teinte='#5aa08a', echelle=0.45))
    for k in range(3):
        box(f'cui_sangle_h{k}', (0.42, 0.06, 0.72), (ox + 2.85, oy - 1.9 + k * 1.1, 2.15), mat('sangle', '#e8402a', 0.6))
    gltf(ph, 'electric_stove', (ox + 2.7, oy + 1.5, 0.0), rot_z=math.pi / 2)
    _radio(ox + 2.6, oy - 1.9, 0.95)
    gltf(ph, 'jug_01', (ox + 2.6, oy - 0.4, 0.95))
    gltf(ph, 'bananas', (ox + 2.6, oy - 1.0, 0.95))
    # frigo sanglé au mur (coin x = -3, y = +3)
    box('cui_frigo', (0.8, 0.75, 1.9), (ox - 2.55, oy + 2.55, 0.95), mat('frigo', '#7cc4d0', 0.35), bevel=0.05)
    for dz in (0.5, 1.4):
        box(f'cui_frigo_sangle{dz}', (0.84, 0.79, 0.08), (ox - 2.55, oy + 2.55, dz), mat('sangle', '#e8402a', 0.6))
    for k, c in enumerate(['#f2c12e', '#e8506a', '#4aa0e0']):
        box(f'cui_magnet{k}', (0.02, 0.12, 0.12), (ox - 2.14, oy + 2.4 + k * 0.15, 1.08 + 0.1 * (k % 2)), mat(f'magnet{k}', c, 0.5))
    # table au milieu (assiettes VISSÉES : petites vis), chaises
    bt = MP.matiere('planches', teinte='#c98a50', echelle=0.4, rot=(0, 0, 90))
    box('cui_table', (1.6, 0.95, 0.06), (ox, oy - 0.3, 0.76), bt, bevel=0.02)
    box('cui_nappe', (1.3, 0.75, 0.01), (ox, oy - 0.3, 0.795), mat('nappe', '#f2c12e', 0.8))
    for sx in (-0.7, 0.7):
        for sy in (-0.38, 0.38):
            box(f'cui_pied{sx}{sy}', (0.07, 0.07, 0.74), (ox + sx, oy - 0.3 + sy, 0.37), bt)
    for k, (dx, dy) in enumerate([(-0.45, -0.3), (0.45, -0.3), (0.0, 0.25)]):
        cyl(f'cui_assiette{k}', 0.13, 0.02, (ox + dx, oy - 0.3 + dy, 0.81), mat('assiette', '#fbf8f2', 0.3))
        sphere(f'cui_vis{k}', 0.015, (ox + dx, oy - 0.3 + dy, 0.825), mat('vis', '#9aa0b0', 0.3, 0.8))
    for k, (dx, dy) in enumerate([(-1.05, -0.3), (1.05, -0.3), (0.0, -1.15)]):
        cc = MP.matiere('planches', teinte=['#e8506a', '#3f8fd0', '#4ab07a'][k], echelle=0.3)
        box(f'cui_chaise{k}', (0.45, 0.45, 0.06), (ox + dx, oy + dy, 0.46), cc, bevel=0.02)
        for sx in (-0.19, 0.19):
            for sy in (-0.19, 0.19):
                box(f'cui_chp{k}{sx}{sy}', (0.04, 0.04, 0.45), (ox + dx + sx, oy + dy + sy, 0.22), cc)
        ex, ey = (0.21 * (1 if dx > 0 else -1), 0) if dx else (0, -0.21)
        box(f'cui_dos{k}', (0.05 if dx else 0.45, 0.45 if dx else 0.05, 0.5), (ox + dx + ex, oy + dy + ey, 0.74), cc)
    gltf(ph, 'wall_clock', (ox - 3.0, oy + 1.4, 2.1), rot_z=math.pi / 2)
    # poignées près de la porte (la poignée de la famille : 47, comme dehors)
    for k, num in enumerate(['A', 'B', 'C']):   # poignée faite pour une façade x, tournée d'un bloc (plaque comprise) vers la pièce
        av = set(bpy.data.objects); poignee(tmp, num, 0, 0, 1, z=1.25, nom=f'cui_poignee_{num}')
        P = bpy.data.objects.new(f'cui_poig_{num}', None); bpy.context.scene.collection.objects.link(P)
        P.location = (ox + 0.75 + k * 0.62, oy + 2.96, 0); P.rotation_euler.z = math.pi / 2
        for o in set(bpy.data.objects) - av:
            if o is not P and o.parent is None:
                o.parent = P
    # suspension chaude
    cyl('cui_suspension', 0.25, 0.2, (ox, oy - 0.3, 2.2), mat('abat_jour', '#f2c12e', 0.5, emit='#ffd890', emit_str=0.6))
    L = bpy.data.lights.new('cui_lampe', 'POINT'); L.energy = 70; L.color = (1.0, 0.85, 0.62)
    lo = bpy.data.objects.new('cui_lampe', L); lo.location = (ox, oy - 0.3, 2.0); sc.collection.objects.link(lo)
    F = bpy.data.lights.new('cui_appoint', 'AREA'); F.energy = 150; F.size = 5; F.color = (0.95, 0.95, 1.0)
    fo = bpy.data.objects.new('cui_appoint', F); fo.location = (ox, oy, 2.6); sc.collection.objects.link(fo)
    box('cui_etagere', (0.25, 1.6, 0.04), (ox - 2.9, oy - 2.2, 1.9), bois)
    for k, c in enumerate(['#e8506a', '#3f8fd0', '#f2c12e', '#4ab07a', '#f07a3a']):
        cyl(f'cui_bocal{k}', 0.07, 0.2, (ox - 2.88, oy - 2.85 + k * 0.3, 2.02), mat(f'bocal{k}', c, 0.3))
    box('cui_etagere_sangle', (0.28, 1.62, 0.05), (ox - 2.88, oy - 2.2, 2.05), mat('sangle', '#e8402a', 0.6))
    for k in range(4):
        cyl(f'cui_casserole{k}', 0.12 + k * 0.02, 0.1, (ox + 2.95, oy + 0.4 + k * 0.32, 1.55 - k * 0.04), mat('cuivre', '#d8783a', 0.3, 0.7), rot=(0, math.pi / 2, 0))
    gltf(ph, 'potted_plant_01', (ox - 2.6, oy - 2.6, 0.0))
    # plantes vivantes (feuilles une par une) : sur l'appui de la fenêtre et au coin du plan de travail
    box('cui_appui', (0.3, 1.8, 0.05), (ox - 2.88, oy - 0.6, 0.98), bois)
    for k, (dy, fl) in enumerate([(-1.15, ('#e8402e', '#ff7a50', '#c82a2a')), (-0.05, ('#f6b0be', '#fbd8dc', '#e8788e'))]):
        DMC.pot(f'cui_pot{k}', (ox - 2.86, oy - 0.6 + dy * 0.5, 1.0), r=0.11, h=0.16, graine=40 + k, fleurs=fl)
    DMC.pot('cui_basilic', (ox + 2.6, oy - 2.4, 0.95), r=0.1, h=0.14, graine=44, fleurs=('#7ac05a', '#5aa04a', '#9ad06a'))
    gltf(ph, 'fern_02', (ox + 2.6, oy + 2.6, 0.0))
    for k, c in enumerate(['#3f5fb0', '#d8402f']):
        box(f'cui_cadre{k}', (0.03, 0.5, 0.4), (ox - 3.0 + 0.0, oy + 1.9 + k * 0.0, 1.0 + k * 0.6), mat(f'cadre_photo{k}', c, 0.5)) if False else None
    # cadres, affiche « Gardiens du Filet », torchons
    p = _texte_img(tmp, 'calendrier', 'SAMEDI 8 ANS !', 600, 400, (255, 246, 220), (216, 64, 47), bord=(216, 64, 47), sz=0.18)
    image('cui_calendrier', p, 0.72, 0.48, (ox - 2.98, oy + 1.2, 1.5), (math.pi / 2, 0, math.pi / 2))   # face +x (vers la pièce)


# ------------------------------------------------------------------------------------------------ ciel nuit → aube
def _ciel_img(tmp, nom, haut, bas, etoiles):
    from PIL import Image, ImageDraw
    W, H_ = 2048, 1024
    im = Image.new('RGB', (W, H_)); px = im.load()
    for yy in range(H_):
        k = min(1.0, max(0.0, (yy - 0) / (H_ * 0.5)))
        c = tuple(int(haut[i] + (bas[i] - haut[i]) * k) for i in range(3))
        for xx in range(W):
            px[xx, yy] = c
    if etoiles:
        d = ImageDraw.Draw(im); rnd = random.Random(8)
        for _ in range(1400):
            xx, yy = rnd.random() * W, rnd.random() * H_ * 0.48; r = rnd.choice([0.8, 0.8, 1.2, 1.8, 2.4])
            d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 250, 230))
    p = os.path.join(tmp, nom + '.png'); im.save(p)
    return p


def ciel(sc, tmp, etapes, fps=24):
    """Ciel peint (dégradé + étoiles) + lune + lumières : 'nuit' (bleu profond vif, lampes allumées) ou 'aube' (rose orangé,
    soleil rasant, lampes éteintes). etapes = [(t, 'nuit' | 'aube'), …] : bascule franche à chaque t (coupe de scène)."""
    F = lambda t: int(round(t * fps)) + 1
    w = bpy.data.worlds.new('ciel_minuit'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']
    def env(p):
        t = nt.nodes.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(p); return t
    n = env(_ciel_img(tmp, 'ciel_nuit', (28, 34, 104), (92, 70, 168), True))
    a = env(_ciel_img(tmp, 'ciel_aube', (120, 170, 235), (255, 178, 140), False))
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    nt.links.new(n.outputs['Color'], mx.inputs[6]); nt.links.new(a.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], bg.inputs['Color'])
    lune = sphere('lune', 6.0, (-60, 160, 95), mat('lune', '#fff4d6', 0.5, emit='#fff4d6', emit_str=4.0))
    LU = bpy.data.lights.new('clair_de_lune', 'SUN'); LU.energy = 1.4; LU.color = (0.62, 0.7, 1.0); LU.angle = math.radians(3)
    lu = bpy.data.objects.new('clair_de_lune', LU); lu.rotation_euler = (math.radians(50), 0, math.radians(150)); sc.collection.objects.link(lu)
    SO = bpy.data.lights.new('soleil_aube', 'SUN'); SO.energy = 3.5; SO.color = (1.0, 0.78, 0.55); SO.angle = math.radians(2)
    so = bpy.data.objects.new('soleil_aube', SO); so.rotation_euler = (math.radians(72), 0, math.radians(-120)); sc.collection.objects.link(so)
    # appoint doux venu du ciel (jamais de noir : TOI) — plus fort la nuit pour garder des couleurs vives
    AP = bpy.data.lights.new('appoint_rue', 'AREA'); AP.energy = 5000; AP.size = 40; AP.color = (0.55, 0.62, 1.0)
    ap = bpy.data.objects.new('appoint_rue', AP); ap.location = (0, 0, 30); sc.collection.objects.link(ap)
    lampes = [o for o in sc.objects if o.get('nuit')]
    vitres = [m for m in bpy.data.materials if m.name.startswith('vitre_on')]
    for t, mode in etapes:
        f = F(t); nuit = mode == 'nuit'
        mx.inputs[0].default_value = 0.0 if nuit else 1.0; mx.inputs[0].keyframe_insert('default_value', frame=f)
        bg.inputs['Strength'].default_value = 0.55 if nuit else 1.0; bg.inputs['Strength'].keyframe_insert('default_value', frame=f)
        LU.energy = 1.4 if nuit else 0.0; LU.keyframe_insert('energy', frame=f)
        SO.energy = 0.0 if nuit else 3.5; SO.keyframe_insert('energy', frame=f)
        AP.energy = 5000 if nuit else 6000; AP.color = (0.55, 0.62, 1.0) if nuit else (1.0, 0.88, 0.8)
        AP.keyframe_insert('energy', frame=f); AP.keyframe_insert('color', frame=f)
        lune.hide_render = not nuit; lune.keyframe_insert('hide_render', frame=f)
        for o in lampes:
            o.data.energy = o['nuit'] if nuit else 0.0; o.data.keyframe_insert('energy', frame=f)
        for m in vitres:
            b = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; b.default_value = 2.2 if nuit else 0.25
            b.keyframe_insert('default_value', frame=f)
    for idb in [w, LU, SO, AP] + [o.data for o in lampes] + vitres + [lune]:
        ad = getattr(idb, 'animation_data', None) or (idb.node_tree.animation_data if hasattr(idb, 'node_tree') and idb.node_tree else None)
    _constant(w.node_tree); _constant(LU); _constant(SO); _constant(AP); _constant(lune)
    for o in lampes:
        _constant(o.data)
    for m in vitres:
        _constant(m.node_tree)
    vs = sc.view_settings; vs.view_transform = 'Standard'; vs.exposure = 0.0


def _constant(idb):
    """Clés en escalier (bascule nette à la coupe, pas de fondu)."""
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action:
        return
    act = ad.action
    fcs = act.fcurves if hasattr(act, 'fcurves') else [fc for l in act.layers for s in l.strips for bag in s.channelbags for fc in bag.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
