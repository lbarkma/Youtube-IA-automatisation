"""Matières PEINTES façon TOI (21/12) : pierres, planches, dalles, damier, gravier, terre, herbe.

Relevé TOI « grand-mère » (1 197 images) : ce qui sépare le plus son image de la nôtre, ce ne sont pas les persos, ce sont
les SURFACES. Chez lui, aucun mur n'est un aplat : chaque pierre a sa teinte, son arrondi, son arête claire en haut et son
joint sombre ; chaque planche a ses veines, ses nœuds et sa fente. Chez nous, tout était une boîte de couleur unie.

Les textures sont calculées ici (numpy + Pillow), donc sans droits, identiques sur chaque machine et raccordables à l'infini.
Chacune donne une image couleur (lumière déjà un peu peinte dedans) et une image de relief (bosselage qui réagit au soleil).

    import matieres_peintes as MP
    mur = MP.matiere('pierre')                                  # murs de maison
    bois = MP.matiere('planches', teinte='#7a4a28')              # recolorée : garde veines et nœuds
    sol = MP.matiere('dalles', echelle=1.4, rot=90)              # échelle = mètres couverts ×, rot = degrés
Noms : pierre, moellons, planches, dalles, damier, gravier, terre, herbe, crepi.
Projection en boîte sur les coordonnées de l'OBJET : pas d'UV à faire, et la matière suit l'objet s'il bouge.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

CACHE = os.environ.get('MATIERES', '/tmp/matieres_peintes')
N = 1024
METRES = {'pierre': 2.4, 'moellons': 1.8, 'planches': 1.2, 'dalles': 3.2, 'damier': 1.6, 'gravier': 1.6, 'terre': 1.8,
          'herbe': 2.6, 'crepi': 2.4}
_M = {}


def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def bruit(graine, beta=1.6, fmin=0, etire=(1, 1), n=N):
    """Bruit raccordable 0-1 (spectre en 1/f^beta) ; etire=(ey, ex) > 1 allonge les taches dans cette direction."""
    r = np.random.default_rng(graine)
    fy = np.fft.fftfreq(n)[:, None] * n * etire[0]; fx = np.fft.rfftfreq(n)[None] * n * etire[1]
    f = np.sqrt(fy ** 2 + fx ** 2); f[0, 0] = 1
    a = f ** -beta; a[f < fmin] = 0; a[0, 0] = 0
    x = np.fft.irfft2(np.fft.rfft2(r.standard_normal((n, n))) * a, (n, n))
    lo, hi = np.percentile(x, [1, 99]); return np.clip((x - lo) / (hi - lo), 0, 1).astype(np.float32)


def doux(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def _prend(a, dy, dx):
    """a échantillonnée avec un décalage local (déformation raccordable)."""
    y, x = np.mgrid[0:N, 0:N]
    return a[(y + np.round(dy).astype(int)) % N, (x + np.round(dx).astype(int)) % N]


def _peindre(col, h, force=1.0, large=3):
    """Lumière peinte : arêtes du haut éclaircies et chaudes, arêtes du bas assombries (le soleil de TOI vient d'en haut)."""
    g = np.roll(h, large, 0) - np.roll(h, -large, 0) + 0.5 * (np.roll(h, large, 1) - np.roll(h, -large, 1))
    k = np.clip(-g * force, -1, 1)[..., None]      # ligne 0 = haut de l'image : h plus grand dessous = arête du haut
    clair = 1 - (1 - col) * (1 - 0.55 * np.clip(k, 0, 1) * np.array([1.0, 0.92, 0.7], np.float32))
    return np.where(k > 0, clair, col * (1 + 0.45 * k))


def _sites_voronoi(n, graine, tasse=0.8):
    r = np.random.default_rng(graine); g = int(math.ceil(math.sqrt(n)))
    c = np.array([((i + 0.5 * (j % 2) + 0.5 + tasse * (r.random() - 0.5)) / g, (j + 0.5 + tasse * (r.random() - 0.5)) / g)
                  for j in range(g) for i in range(g)]) % 1.0
    return c * N


def voronoi(n, graine, tasse=0.8, deforme=6):
    """→ (distance au joint en px, numéro de cellule), raccordable."""
    S = _sites_voronoi(n, graine, tasse); y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    x = x + (bruit(graine + 1, 2.0) - 0.5) * 2 * deforme; y = y + (bruit(graine + 2, 2.0) - 0.5) * 2 * deforme
    f1 = np.full((N, N), 1e9, np.float32); f2 = f1.copy(); i1 = np.zeros((N, N), int); i2 = i1.copy()
    for k, (sx, sy) in enumerate(S):
        dx = (x - sx + N / 2) % N - N / 2; dy = (y - sy + N / 2) % N - N / 2; d = dx * dx + dy * dy
        m1 = d < f1; m2 = ~m1 & (d < f2)
        f2 = np.where(m1, f1, np.where(m2, d, f2)); i2 = np.where(m1, i1, np.where(m2, k, i2))
        f1 = np.where(m1, d, f1); i1 = np.where(m1, k, i1)
    e = S[i1] - S[i2]; e = (e + N / 2) % N - N / 2
    return (f2 - f1) / (2 * np.maximum(1, np.hypot(e[..., 0], e[..., 1]))), i1


def rangs(hauteurs, largeurs, graine, rayon=(16, 34), joint=3, deforme=7):
    """Pierres en rangs irréguliers (coins arrondis) → (distance au bord en px : > 0 dans la pierre, numéro)."""
    r = np.random.default_rng(graine); hs = []
    while sum(hs) < N - hauteurs[0]:
        hs.append(r.integers(*hauteurs))
    k = N / sum(hs); d = np.full((N, N), -99.0, np.float32); num = np.zeros((N, N), int); q = 0; y0 = 0.0
    for h in hs:
        h *= k; ws = []
        while sum(ws) < N - largeurs[0]:
            ws.append(r.integers(*largeurs))
        kx = N / sum(ws); x0 = r.random() * N
        ya, yb = int(round(y0)), int(round(y0 + h)); yy = np.arange(ya, yb)[:, None] + 0.5 - (y0 + h / 2)
        for w in ws:
            w *= kx; q += 1; ra = min(r.uniform(*rayon), h * 0.45)
            xs = np.arange(int(x0), int(x0 + w) + 1); xx = xs[None] + 0.5 - (x0 + w / 2)
            qx = np.abs(xx) - (w / 2 - joint - ra); qy = np.abs(yy + r.uniform(-1.5, 1.5)) - (h / 2 - joint - ra)
            s = ra - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - np.minimum(np.maximum(qx, qy), 0)
            ix = np.ix_(np.arange(ya, yb) % N, xs % N)
            m = s > d[ix]; d[ix] = np.where(m, s, d[ix]); num[ix] = np.where(m, q, num[ix]); x0 += w
        y0 += h
    dy = (bruit(graine + 5, 2.0) - 0.5) * 2 * deforme; dx = (bruit(graine + 6, 2.0) - 0.5) * 2 * deforme
    return _prend(d, dy, dx), _prend(num, dy, dx)


def _teintes(num, palette, graine, ecart=0.07):
    r = np.random.default_rng(graine); P = np.stack([rgb(c) for c in palette]); m = int(num.max()) + 1
    c = P[r.integers(0, len(P), m)] * (1 + ecart * r.standard_normal((m, 1))) + 0.005 * r.standard_normal((m, 3))
    return np.clip(c, 0, 1).astype(np.float32)[num]


def _pierres(d, num, palette, joint, graine, arrondi=16, bosse=0.28):
    g = bruit(graine + 9, 1.3); fin = bruit(graine + 10, 0.7, fmin=40)
    h = doux(0, arrondi, d) * (1 - bosse + bosse * g) + 0.05 * fin
    c = _teintes(num, palette, graine) * (0.86 + 0.20 * g + 0.08 * fin)[..., None]
    c = _peindre(c, h, 1.0)
    f = doux(-2, 4, d)[..., None]; j = rgb(joint) * (0.85 + 0.3 * fin)[..., None]
    return j * (1 - f) + c * f, h * doux(-2, 4, d)


def pierre():
    d, n = rangs((95, 150), (130, 300), 3)
    return _pierres(d, n, ['#e9c995', '#e2bd84', '#f1d6a6', '#d8ae78', '#ecc58a', '#dcb98c', '#f3dcb4'], '#8a6844', 3)


def moellons():
    d, n = voronoi(36, 21, 0.75, 10)
    return _pierres(d - 5, n, ['#d9b682', '#c79f6c', '#e6c793', '#b98f62', '#d2ab7c', '#e0c49c'], '#6e5138', 21, 20)


def dalles():
    d, n = voronoi(30, 41, 0.9, 5)
    return _pierres(d - 5, n, ['#c9b79c', '#b8a68e', '#d6c5a8', '#a99a86', '#cdb592', '#bfae9c'], '#6f7a4a', 41, 12, 0.2)


def planches(nb=5):
    w = N / nb; y, x = np.mgrid[0:N, 0:N].astype(np.float32); r = np.random.default_rng(61); num = (x // w).astype(int)
    long_ = bruit(62, 1.5, etire=(9, 1)); tache = bruit(63, 1.8)
    u = x + 0.0                                          # veines : lignes verticales qui contournent les nœuds
    noeuds = []
    for p in range(nb):
        for _ in range(2):
            noeuds.append(((p + r.uniform(0.3, 0.7)) * w, r.uniform(0, N), r.uniform(9, 15)))
    sombre = np.zeros((N, N), np.float32)
    for nx, ny, ra in noeuds:
        dx = x - nx; dy = (y - ny + N / 2) % N - N / 2; q = np.sqrt(dx ** 2 + (dy / 2.6) ** 2)
        same = (np.abs(dx) < w * 0.7)
        u = u + same * np.sign(dx) * ra * 1.7 * np.exp(-(q / (ra * 2.2)) ** 2) * -1
        q2 = np.sqrt(dx ** 2 + (dy / 1.35) ** 2)
        sombre = np.maximum(sombre, doux(ra, ra * 0.55, q2)); sombre = np.maximum(sombre, 0.55 * np.exp(-((q2 - ra * 1.35) / 2.2) ** 2))
    v = 0.5 + 0.5 * np.sin(u * 0.42 + long_ * 16 + num * 9.0); v = v ** 2.2
    base = _teintes(num, ['#a8683a', '#9c5f34', '#b57444', '#a2653a', '#ad6c3c'], 61, 0.06)
    c = base * (0.88 + 0.2 * long_ + 0.08 * tache)[..., None]; c = c * (1 - 0.24 * v)[..., None]; c = c * (1 - 0.62 * sombre)[..., None]
    bx = np.minimum(x % w, w - x % w); h = doux(1, 11, bx) * (0.9 - 0.10 * v - 0.2 * sombre)
    c = _peindre(c, h, 0.7, 2); f = doux(1, 5, bx)[..., None]
    return rgb('#3a2013') * (1 - f) + c * f, h


def damier():
    y, x = np.mgrid[0:N, 0:N]; t = N // 4; i, j = x // t, y // t; num = j * 4 + i
    a = _teintes(num, ['#f3dfc0', '#f7e6cb', '#eed6b2'], 71, 0.02); b = _teintes(num, ['#d2653a', '#c95a32', '#db7146'], 72, 0.03)
    g = bruit(73, 1.4)
    c = np.where(((i + j) % 2 == 0)[..., None], a, b) * (0.92 + 0.12 * g)[..., None]
    q = np.minimum(np.minimum(x % t, t - 1 - x % t), np.minimum(y % t, t - 1 - y % t)).astype(np.float32); h = doux(1, 9, q)
    c = _peindre(c, h, 0.6, 2); f = doux(1, 4, q)[..., None]
    return rgb('#b08a68') * (1 - f) + c * f, h


def gravier():
    d, n = voronoi(900, 81, 1.0, 2); e = bruit(82, 1.5)
    c, h = _pierres(d - 1.2, n, ['#a8896a', '#94765a', '#b89a78', '#836850', '#c9b090', '#9c8066'], '#5e4632', 81, 6, 0.3)
    r = np.random.default_rng(83); gros = r.random(int(n.max()) + 1)[n] > 0.9
    c = np.where(gros[..., None], np.clip(c * 1.32, 0, 1), c * (0.86 + 0.2 * e)[..., None])
    return c, h * np.where(gros, 1.0, 0.65)


def terre():
    a, b, f = bruit(91, 1.25, fmin=5), bruit(92, 1.7), bruit(93, 0.6, fmin=50)
    h = 0.75 * a + 0.25 * f
    c = rgb('#7a4a2c') * (1 - b[..., None]) + rgb('#96603a') * b[..., None]; c = c * (0.62 + 0.62 * a + 0.12 * f)[..., None]
    return _peindre(np.clip(c, 0, 1), h, 2.0, 2), h


def herbe():
    """Gazon peint : des milliers de petits brins clairs et sombres posés l'un sur l'autre (jamais un vert uni)."""
    r = np.random.default_rng(101); g = bruit(102, 1.7)
    base = rgb('#3f8a22') * (1 - g[..., None]) + rgb('#5aa82c') * g[..., None]
    im = Image.fromarray((base * 255).astype(np.uint8)); hi = Image.new('L', (N, N), 60); d, dh = ImageDraw.Draw(im), ImageDraw.Draw(hi)
    pal = ['#3a7f1e', '#4a9626', '#5cab2e', '#6fbd38', '#86cc48', '#a2da5a', '#347018']
    for k in range(15000):
        x, y = r.random(2) * N; L = r.uniform(9, 24); an = r.normal(0, 0.55) + (math.pi if r.random() < 0.15 else 0); w = r.uniform(2, 4)
        q = min(6, int(k / 15000 * 5 + r.random() * 2)); q = q if r.random() > 0.12 else 6
        dx, dy = math.sin(an) * L, -math.cos(an) * L; px, py = math.cos(an) * w, math.sin(an) * w
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -40 < x + ox < N + 40 and -40 < y + oy < N + 40:
                    P = [(x + ox - px, y + oy - py), (x + ox + px, y + oy + py), (x + ox + dx, y + oy + dy)]
                    d.polygon(P, fill=pal[q]); dh.polygon(P, fill=70 + q * 25 if q < 6 else 40)
    return np.asarray(im, np.float32) / 255 * (0.9 + 0.2 * g)[..., None], np.asarray(hi, np.float32) / 255


def crepi():
    a, f = bruit(111, 1.8), bruit(112, 0.8, fmin=30)
    c = (rgb('#f4e2bf') * (1 - a[..., None]) + rgb('#e9cf9f') * a[..., None]) * (0.95 + 0.08 * f)[..., None]
    return c, 0.4 * a + 0.6 * f


def texture(nom):
    """Chemins (couleur, relief), calculés une seule fois par machine."""
    os.makedirs(CACHE, exist_ok=True); a, b = os.path.join(CACHE, nom + '_col.png'), os.path.join(CACHE, nom + '_rel.png')
    if not (os.path.exists(a) and os.path.exists(b)):
        c, h = globals()[nom]()
        Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(a)
        Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).save(b)
    return a, b


def matiere(nom, teinte=None, echelle=1.0, rot=0.0, relief=1.0, rugueux=0.85, varie=0.16, sature=1.0, clarte=1.0):
    """Matière Blender. teinte = recolore en gardant les nuances (planches bleues, pierres grises…).
    varie = grandes taches claires/sombres à l'échelle du décor : la répétition de la texture ne se voit pas."""
    import bpy
    k = (nom, teinte, echelle, rot, relief, rugueux, varie, sature, clarte)
    if k in _M:
        try:
            _M[k].name; return _M[k]
        except ReferenceError:
            pass
    ca, re_ = texture(nom); m = bpy.data.materials.new('peint_' + nom); m.use_nodes = True; nt = m.node_tree; L = nt.links
    b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rugueux; b.inputs['Specular IOR Level'].default_value = 0.25
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); e = 1 / (METRES[nom] * echelle)
    mp.inputs['Scale'].default_value = (e, e, e); mp.inputs['Rotation'].default_value = tuple(math.radians(v) for v in (rot if isinstance(rot, (tuple, list)) else (0, 0, rot)))
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    def im(p, donnees):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True); t.projection = 'BOX'; t.projection_blend = 0.15
        if donnees:
            t.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs[0], t.inputs[0]); return t
    c = im(ca, False).outputs['Color']
    hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sature; hs.inputs['Value'].default_value = clarte
    if teinte:   # nuances de la texture (clarté / sa moyenne) × teinte voulue
        bw = nt.nodes.new('ShaderNodeRGBToBW'); L.new(c, bw.inputs[0])
        moy = float((np.asarray(Image.open(ca).convert('RGB').resize((64, 64)), np.float32) / 255).__pow__(2.2).dot([0.2126, 0.7152, 0.0722]).mean())
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'DIVIDE'; mu.inputs[1].default_value = moy; L.new(bw.outputs[0], mu.inputs[0])
        vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'; vm.inputs[0].default_value = tuple(rgb(teinte) ** 2.2)
        L.new(mu.outputs[0], vm.inputs['Scale']); c = vm.outputs[0]
    L.new(c, hs.inputs['Color'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.55; nz.inputs['Detail'].default_value = 2
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
    mr.inputs['To Min'].default_value = 1 - varie; mr.inputs['To Max'].default_value = 1 + varie; L.new(nz.outputs[0], mr.inputs[0])
    v2 = nt.nodes.new('ShaderNodeVectorMath'); v2.operation = 'SCALE'; L.new(hs.outputs[0], v2.inputs[0]); L.new(mr.outputs[0], v2.inputs['Scale'])
    L.new(v2.outputs[0], b.inputs['Base Color'])
    if relief:
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = min(1, 0.55 * relief); bp.inputs['Distance'].default_value = 0.03
        L.new(im(re_, True).outputs['Color'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    _M[k] = m
    return m


if __name__ == '__main__':   # planche de contrôle : python matieres_peintes.py planche.jpg
    import sys
    ns = list(METRES); S = Image.new('RGB', (3 * 512, 3 * 512))
    for i, n_ in enumerate(ns):
        S.paste(Image.open(texture(n_)[0]).resize((512, 512), Image.LANCZOS), (i % 3 * 512, i // 3 * 512))
    S.save(sys.argv[1], quality=90)
