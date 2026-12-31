"""Objets 3D de la longue « MAMIE » : les outils (montrer, bouger, saute, decalque) viennent de exemples/peur/objets.py."""
import importlib.util, os
_s = importlib.util.spec_from_file_location('objets_peur', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'peur', 'objets.py')); OP = importlib.util.module_from_spec(_s); _s.loader.exec_module(OP)
montrer, bouger, saute, decalque = OP.montrer, OP.bouger, OP.saute, OP.decalque


# ---------------------------------------------------------------- objets propres à MAMIE (images dessinées, petits 3D)
import math, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ICI = os.path.dirname(os.path.abspath(__file__)); TMP = '/tmp/objets_mamie'; os.makedirs(TMP, exist_ok=True); ENCRE = '#2b2470'
REPO = os.path.abspath(os.path.join(ICI, '..', '..', '..', '..'))
def _police(n):
    from decor_hall_gare import _font
    return _font(n)
def chiffre(txt):
    """L'image d'un nombre (mêmes chiffres que ceux au-dessus des têtes)."""
    from chiffres_toi import dessiner, ORANGE, ROUGE, VERT
    os.makedirs('/tmp/chiffres_mamie', exist_ok=True); F = REPO + '/assets/fonts/Fredoka-Bold.ttf'
    return dessiner(txt, F, '/tmp/chiffres_mamie', fois=False, couleur=lambda n: ROUGE if n < 10 else ORANGE if n < 1000 else VERT)


def cuillere_reflet(nb='3'):
    """Le creux de la cuillère : Mamie à l'envers, toute petite, et son chiffre rouge. Image plein cadre (fond transparent)."""
    W, H = 1500, 1100; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([690, 930, 810, 1240], 40, fill='#b8c2d8', outline=ENCRE, width=14); d.ellipse([170, 40, 1330, 1010], fill='#aab6d0', outline=ENCRE, width=16)
    f = Image.new('RGBA', (1080, 890), '#ffe2b8'); e = ImageDraw.Draw(f); e.rectangle([0, 560, 1080, 890], fill='#8fc4a4'); e.rectangle([700, 90, 960, 420], fill='#bfe6ff', outline='#ffffff', width=22); e.line([(830, 90), (830, 420)], fill='#ffffff', width=16); e.rectangle([60, 150, 420, 176], fill='#c8803f'); [e.rectangle([80 + 82 * i, 90, 130 + 82 * i, 150], fill=c) for i, c in enumerate(('#e8503a', '#ffb21e', '#8a5ad0', '#5ac878'))]
    m = Image.open(f'{ICI}/images/portrait_mamie.png').convert('RGBA'); h = 980; m = m.resize((round(m.width * h / m.height), h), Image.LANCZOS); f.alpha_composite(m.crop((0, 0, m.width, 890 - 260)), (540 - m.width // 2, 260)); c, r = chiffre(nb); c = Image.open(c).convert('RGBA'); c = c.resize((round(250 * r), 250), Image.LANCZOS); f.alpha_composite(c, (540 - c.width // 2, 20))
    f = f.transpose(Image.ROTATE_180); ma = Image.new('L', f.size, 0); ImageDraw.Draw(ma).ellipse([0, 0, 1079, 889], fill=255); im.paste(f, (210, 80), ma); v = Image.new('RGBA', im.size, (0, 0, 0, 0)); q = ImageDraw.Draw(v); q.ellipse([170, 40, 1330, 1010], outline=(255, 255, 255, 0)); q.arc([240, 110, 1260, 940], 200, 262, fill=(255, 255, 255, 170), width=34); q.arc([240, 110, 1260, 940], 20, 50, fill=(255, 255, 255, 120), width=22); im.alpha_composite(v); ImageDraw.Draw(im).ellipse([200, 70, 1300, 980], outline='#7a88a8', width=10)
    p = f'{TMP}/cuillere_{nb}.png'; im.save(p); return p


def bouton(abonne=False):
    """Le bouton S'ABONNER (rouge), puis ABONNÉ (gris, coché)."""
    im = Image.new('RGBA', (900, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([8, 22, 892, 252], 115, fill=ENCRE); d.rounded_rectangle([8, 8, 892, 238], 115, fill='#8a90a8' if abonne else '#ff2a3a', outline=ENCRE, width=14); d.text((450, 120), 'ABONNÉ' if abonne else "S'ABONNER", font=_police(122), fill='#ffffff', anchor='mm'); p = f'{TMP}/bouton_{int(abonne)}.png'; im.save(p); return p


def marche(ob, f, a, b, p0, p1, pas=.26, h=.045):
    """Des chaussures (ou n'importe quoi) qui marchent de p0 à p1 : petits bonds réguliers."""
    n = max(2, round((f.t(b) - f.t(a)) / pas)); ta, tb = f.t(a), f.t(b)
    return saute(ob, f, [(ta + (tb - ta) * i / n, tuple(p0[j] + (p1[j] - p0[j]) * i / n for j in range(3))) for i in range(n + 1)], g=h * 8 / pas ** 2)


def mousse(pos, n=40, r=.42, graine=3, bulles=0, f=None, quand=None):
    """Un tas de mousse sur l'évier ; bulles = combien s'envolent entre les deux instants de « quand »."""
    import numpy as np
    from decor_maison_campagne import uni
    from decor_salon_noel import boule
    from decor_village import groupe, noms
    g = np.random.default_rng(graine); av = noms(); bl = uni('#ffffff', .35); T = []
    for i in range(n): a, q = g.uniform(0, 6.28), r * g.uniform(0, 1) ** .6; boule('mou', (q * math.cos(a), q * .42 * math.sin(a), .02 + .10 * (1 - q / r) * g.uniform(.3, 1)), g.uniform(.03, .075), bl, seg=12)
    T.append(groupe('mousse', av, pos)); av = []
    for i in range(bulles):
        av = noms(); boule('bul', (0, 0, 0), g.uniform(.022, .05), uni('#e8f6ff', .05, 0, .25), seg=16); b = groupe(f'bul{i}', av, pos); x, y, d0, v = g.uniform(-.8, .8), g.uniform(-.40, .0), g.uniform(0, 1.2), g.uniform(.22, .42); a, z = f.t(quand[0]), f.t(quand[1]); k = 0
        bouger(b, f, [(a + .25 * j, (pos[0] + x + .07 * math.sin(j * .8 + i), pos[1] + y, pos[2] + .06 + (d0 + v * .25 * j) % 1.2)) for j in range(int((z - a) / .25) + 1)], mode='CONSTANT' if 0 else 'LINEAR'); T.append(b)
    return T


def gateau(pos, e=1.0, cap=0, raisins=True):
    """Le gâteau aux raisins de Mamie, sur son assiette."""
    from decor_maison_campagne import cylindre, uni
    from decor_salon_noel import boule
    from decor_village import groupe, noms
    av = noms(); cylindre('gx_a', (0, 0, 0), .20, .21, .016, uni('#ffffff', .3), 44, .004); cylindre('gx', (0, 0, .016), .145, .138, .10, uni('#b86a30', .7), 40, .016); cylindre('gx_h', (0, 0, .108), .138, .128, .024, uni('#fff0d0', .6), 40, .008); [boule('gx_r', (.088 * math.cos(a), .088 * math.sin(a), .135), .017, uni('#6a3a5a', .5), seg=10) for a in (0, .8, 1.6, 2.4, 3.2, 4.0, 4.8, 5.6) if raisins]; boule('gx_c', (0, 0, .142), .024, uni('#e8303a', .3), seg=14)
    o = groupe('gateau', av, pos, cap); o.scale = (e,) * 3; return o


def part_raisins(pos, n=5, cap=0):
    """Une assiette avec une part de gâteau et n raisins alignés sur le bord."""
    import bpy, nature_toi as NT
    from decor_maison_campagne import cylindre, uni
    from decor_salon_noel import boule
    from decor_village import groupe, noms
    av = noms(); cylindre('pr_a', (0, 0, 0), .17, .18, .014, uni('#ffffff', .3), 44, .004); cylindre('pr_b', (0, 0, .0145), .15, .15, .002, uni('#f0a0ae', .4), 44); cylindre('pr_c', (0, 0, .0155), .138, .138, .002, uni('#ffffff', .3), 44)
    A = [math.radians(a) for a in (60, 75, 90, 105, 120)]; r = .16; V = [(0, -.06, .02)] + [(r * math.cos(a), r * math.sin(a) - .06, .02) for a in A]; k = len(V); V += [(x, y, .11) for x, y, z in V]
    F = [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]; me = bpy.data.meshes.new('pr_g'); me.from_pydata(V, [], F); me.materials.append(uni('#c87a3a', .7)); g = NT.lier(bpy.data.objects.new('pr_g', me)); b = g.modifiers.new('b', 'BEVEL'); b.width = .01; b.segments = 3
    [boule('pr_r', (.128 * math.cos(math.radians(205 + 26 * i)), .128 * math.sin(math.radians(205 + 26 * i)), .030), .019, uni('#5a2a4a', .4), (1.15, 1, .85), 14) for i in range(n)]; return groupe('part', av, pos, cap)


def carottes(pos, n=120, r=.36, h=.34, graine=2):
    """Une montagne de carottes râpées dans un grand saladier."""
    import numpy as np
    from decor_maison_campagne import cylindre, tuyau, uni
    from decor_village import groupe, noms
    g = np.random.default_rng(graine); av = noms(); cylindre('cr_s', (0, 0, 0), r * .55, r * .98, .16, uni('#5ab0e8', .3), 44, .01); m = (uni('#ff8a2a', .6), uni('#ffa24a', .6), uni('#f27418', .6)); cylindre('cr_t', (0, 0, .14), r * .92, r * .12, h * .92, m[0], 36, .03)
    for i in range(n): u = g.uniform(0, 1) ** .7; a, z = g.uniform(0, 6.28), .15 + h * (1 - u); q = r * (.12 + .84 * u); b = g.uniform(0, 6.28); l = g.uniform(.04, .08); x, y = q * math.cos(a), q * math.sin(a); tuyau('cr', [(x - l * math.cos(b), y - l * math.sin(b), z), (x, y, z + .022), (x + l * math.cos(b), y + l * math.sin(b), z - .01)], .0085, m[i % 3], 5)
    return groupe('carottes', av, pos)


def visites():
    """Les trois appartements visités, sur le téléphone de Karim ; le dernier est un garage avec un lit."""
    W, H = 900, 1500; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([6, 6, W - 7, H - 7], 110, fill='#2b2b45', outline='#17122e', width=12); d.rounded_rectangle([44, 48, W - 45, H - 49], 76, fill='#fff6e2'); d.rounded_rectangle([340, 66, 560, 104], 19, fill='#2b2b45'); d.text((450, 180), 'COLOC À DEUX', font=_police(88), fill=ENCRE, anchor='mm')
    for i, (t, px, c) in enumerate((('Trois pièces, balcon', '2 400 €', '#8fd0f4'), ('Studio (sans fenêtre)', '1 600 €', '#ffd08a'), ('« Loft atypique »', '900 €', '#c8c0b8'))):
        y = 260 + 400 * i; d.rounded_rectangle([84, y, 816, y + 365], 36, fill='#ffffff', outline=ENCRE, width=9); d.rounded_rectangle([104, y + 20, 796, y + 235], 20, fill=c)
        if i == 0: d.rectangle([150, y + 60, 340, y + 190], fill='#ffffff', outline=ENCRE, width=8); d.line([(245, y + 60), (245, y + 190)], fill=ENCRE, width=7); d.rounded_rectangle([430, y + 130, 740, y + 215], 24, fill='#e8503a', outline=ENCRE, width=8); d.rounded_rectangle([450, y + 85, 720, y + 150], 24, fill='#e8503a', outline=ENCRE, width=8)
        if i == 1: d.rectangle([340, y + 110, 560, y + 235], fill='#8a5ad0', outline=ENCRE, width=8); d.rectangle([350, y + 95, 430, y + 135], fill='#ffffff', outline=ENCRE, width=7)
        if i == 2:
            for k in range(5): d.line([(104, y + 45 + 42 * k), (796, y + 45 + 42 * k)], fill='#a89a90', width=6)
            d.rounded_rectangle([130, y + 120, 440, y + 205], 26, fill='#e8503a', outline=ENCRE, width=8); d.pieslice([180, y + 60, 390, y + 190], 180, 360, fill='#a8dcf4', outline=ENCRE, width=8); [d.ellipse([x, y + 175, x + 62, y + 237], fill='#2b2b40', outline='#ffffff', width=8) for x in (165, 345)]; d.rounded_rectangle([510, y + 150, 770, y + 205], 14, fill='#5aa8e8', outline=ENCRE, width=8); d.rounded_rectangle([510, y + 125, 590, y + 165], 14, fill='#ffffff', outline=ENCRE, width=7)
        d.text((110, y + 298), t, font=_police(48), fill=ENCRE, anchor='lm'); d.text((790, y + 298), px, font=_police(58), fill='#e8303a', anchor='rm')
    p = f'{TMP}/visites.png'; im.save(p); return p


def oeil(ouvert=True):
    """L'œil de Léo collé au trou du O (panneau de lettres) ; ouvert=False : il cligne."""
    im = Image.new('RGBA', (400, 400), '#fdfbff'); d = ImageDraw.Draw(im)
    if ouvert: d.ellipse([110, 70, 290, 330], fill='#ffffff', outline=ENCRE, width=16); d.ellipse([150, 130, 262, 290], fill=ENCRE); d.ellipse([172, 152, 212, 196], fill='#ffffff'); d.arc([90, 30, 310, 200], 200, 340, fill=ENCRE, width=16)
    else: d.arc([90, 90, 310, 270], 20, 160, fill=ENCRE, width=20)
    p = f'{TMP}/oeil_{int(ouvert)}.png'; im.save(p); return p


CERCLES = [(.16, .80), (.24, .70), (.33, .83), (.42, .74), (.52, .82), (.60, .71), (.68, .84), (.78, .76), (.86, .83), (.19, .50), (.27, .60), (.35, .47), (.44, .57), (.51, .46), (.58, .60), (.66, .49), (.74, .58), (.83, .47), (.89, .60), (.15, .28), (.23, .20), (.31, .33), (.40, .22), (.46, .34), (.55, .20), (.89, .30), (.80, .18), (.12, .63), (.38, .65), (.70, .67), (.50, .29)]
def plan_maison(n=31, W=1600, H=1200, barres=False):
    """Le grand plan de la maison de Mamie dessiné par Léo, vu en coupe : n dangers entourés en rouge ; le petit poêle avec Gérard dessus n'est jamais entouré."""
    im = Image.new('RGB', (W, H), '#fffdf2'); d = ImageDraw.Draw(im); E, L = ENCRE, 9; d.rectangle([5, 5, W - 6, H - 6], outline=E, width=12); X = lambda x: x * W; Y = lambda y: (1 - y) * H; r = lambda a, b, c, e, **k: d.rectangle([X(a), Y(e), X(c), Y(b)], **k)
    d.polygon([(X(.05), Y(.90)), (X(.50), Y(1.0) + 26), (X(.95), Y(.90))], fill='#ffd0b0', outline=E, width=L); r(.08, .10, .92, .90, outline=E, width=14, fill='#f4f8ff'); [d.line([(X(.08), Y(y)), (X(.92), Y(y))], fill=E, width=L) for y in (.42, .66)]; [d.line([(X(x), Y(a)), (X(x), Y(b))], fill=E, width=L) for x, a, b in ((.36, .42, .66), (.64, .42, .66), (.48, .66, .90), (.58, .10, .42))]
    [d.rectangle([X(.38) + 40 * i, Y(.42) + 34 * i * .98, X(.38) + 40 * (i + 1), Y(.10)], outline=E, width=5, fill='#e8c08a') for i in range(8)]   # l'escalier
    r(.12, .10, .22, .20, outline=E, width=7, fill='#c8e0ff'); r(.80, .10, .90, .30, outline=E, width=7, fill='#d8f0c0'); r(.10, .42, .30, .50, outline=E, width=7, fill='#ffc8d8'); r(.44, .42, .56, .52, outline=E, width=7, fill='#c8e0ff'); r(.70, .42, .88, .49, outline=E, width=7, fill='#ffd98a'); r(.12, .66, .30, .73, outline=E, width=7, fill='#d8f0c0'); r(.56, .66, .66, .78, outline=E, width=7, fill='#ffc8d8'); r(.76, .66, .88, .74, outline=E, width=7, fill='#c8e0ff')
    for t, x, y in (('GRENIER', .27, .875), ('CHAMBRE', .20, .625), ('SALLE DE BAIN', .50, .625), ('MA CHAMBRE', .78, .625), ('CUISINE', .68, .385), ('CAVE', .18, .385)): d.text((X(x), Y(y)), t, font=_police(34), fill='#5a54a0', anchor='mm')
    x, y = X(.688), Y(.105); d.rounded_rectangle([x - 46, y - 92, x + 46, y + 4], 14, fill='#5a5670', outline=E, width=8); d.rounded_rectangle([x - 26, y - 62, x + 26, y - 22], 8, fill='#3a3648', outline=E, width=5); d.line([(x, y - 92), (x, Y(.415))], fill=E, width=16)
    gx, gy = x + 50, y - 112; d.ellipse([gx - 34, gy - 30, gx + 30, gy + 22], fill='#a8b4d0', outline=E, width=6); d.ellipse([gx + 10, gy - 62, gx + 48, gy - 24], fill='#8fa0c8', outline=E, width=6); d.polygon([(gx + 46, gy - 46), (gx + 68, gy - 38), (gx + 46, gy - 32)], fill='#ffb21e', outline=E); d.ellipse([gx + 26, gy - 50, gx + 36, gy - 40], fill=E)
    for i, (a, b) in enumerate(CERCLES[:n]): q = 50 + 9 * (i % 3); d.ellipse([X(a) - q, Y(b) - q * .84, X(a) + q, Y(b) + q * .84], outline='#e8202e', width=13)
    if barres: [d.line([(X(a) - 40 * sg, Y(b) - 34), (X(a) + 40 * sg, Y(b) + 34)], fill='#2aa84a', width=17) for a, b in CERCLES for sg in (-1, 1)]
    p = f'{TMP}/plan_{n}{int(barres)}.png'; im.save(p); return p


def photo_retournee():
    """Le dos d'une photo : « Léo » au feutre, l'écriture de Mamie."""
    im = Image.new('RGB', (1200, 840), '#fff4dc'); d = ImageDraw.Draw(im); d.rectangle([6, 6, 1193, 833], outline=ENCRE, width=14); [d.polygon([(a, b), (a + sx * 130, b), (a, b + sy * 130)], fill='#d8c8a0') for a, b, sx, sy in ((14, 14, 1, 1), (1186, 14, -1, 1), (14, 826, 1, -1), (1186, 826, -1, -1))]; t = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(t).text((600, 430), 'Léo', font=_police(330), fill='#2a48c0', anchor='mm'); t = t.rotate(5, resample=Image.BICUBIC); im.paste(t, (0, 0), t); p = f'{TMP}/photo_leo.png'; im.save(p); return p


def mot_mamie():
    """Le mot du cambrioleur, au gros feutre."""
    im = Image.new('RGB', (1200, 900), '#fff6d8'); d = ImageDraw.Draw(im); d.rectangle([7, 7, 1192, 892], outline=ENCRE, width=14); [d.line([(60, 190 + 130 * i), (1140, 190 + 130 * i)], fill='#c8d8f0', width=5) for i in range(5)]
    [d.text((600, 150 + 130 * i), t, font=_police(82), fill='#c8303a' if i == 0 else '#2a48c0', anchor='mm') for i, t in enumerate(('FERMEZ BIEN LA FENÊTRE', 'en partant,', "il y a des courants d'air.", '', ''))]; p = f'{TMP}/mot_mamie.png'; im.save(p); return p


def liste_longue():
    """La liste des réparations, très longue (image debout 1 × 4,2)."""
    im = Image.new('RGB', (600, 2520), '#fffdf2'); d = ImageDraw.Draw(im); d.rectangle([5, 5, 594, 2514], outline=ENCRE, width=10); L = ('LA GOUTTIÈRE', 'LE ROBINET', 'LA CAVE', 'LE VOLET', 'LA PRISE', 'LE TAPIS', 'LA CHAISE', 'LE GRENIER', 'LA SONNETTE', 'LE TIROIR', 'LA PORTE', 'LE CANARD', 'LE PORTAIL', 'LE LAVABO', "L'ÉTAGÈRE", 'LE RIDEAU')
    d.text((300, 100), 'À RÉPARER', font=_police(80), fill='#c8303a', anchor='mm')
    for i, t in enumerate(L): y = 250 + 140 * i; d.rectangle([48, y - 28, 104, y + 28], outline=ENCRE, width=8); d.text((130, y), t, font=_police(56), fill='#2a48c0', anchor='lm')
    p = f'{TMP}/liste_longue.png'; im.save(p); return p


def appel_plafond(coin=0):
    """L'appel vidéo de Mamie, téléphone à l'envers : le plafond, le lustre, un bout de chignon. coin : le cadre a bougé."""
    W, H = 720, 1280; im = Image.new('RGB', (W, H), '#fff2dc'); d = ImageDraw.Draw(im); [d.line([(0, y), (W, y - 90 + 60 * coin)], fill='#e8d4b4', width=10) for y in range(120, H, 230)]; x = 430 - 160 * coin; d.line([(x, 0), (x, 330)], fill=ENCRE, width=10); d.pieslice([x - 190, 180, x + 190, 560], 180, 360, fill='#ff9ab0', outline=ENCRE, width=12); d.ellipse([x - 48, 330, x + 48, 430], fill='#fff29a', outline=ENCRE, width=8)
    c = 250 + 210 * coin; d.ellipse([c - 210, H - 250, c + 210, H + 220], fill='#dcdce4', outline=ENCRE, width=14); d.ellipse([c - 82, H - 372, c + 82, H - 214], fill='#dcdce4', outline=ENCRE, width=14); [d.arc([c - 210 + 60 * i, H - 250, c + 210 - 60 * i, H + 220], 180, 360, fill='#a8a8b8', width=6) for i in (1, 2, 3)]
    d.rounded_rectangle([24, 30, 330, 118], 30, fill='#ffffff', outline=ENCRE, width=8); d.text((177, 74), 'MAMIE', font=_police(56), fill=ENCRE, anchor='mm'); d.ellipse([W // 2 - 62, H - 160, W // 2 + 62, H - 36], fill='#e8303a', outline=ENCRE, width=9)
    q = Image.new('RGBA', (W + 60, H + 60), (0, 0, 0, 0)); e = ImageDraw.Draw(q); e.rounded_rectangle([0, 0, W + 59, H + 59], 90, fill='#22202e'); ma = Image.new('L', (W, H), 0); ImageDraw.Draw(ma).rounded_rectangle([0, 0, W - 1, H - 1], 64, fill=255); q.paste(im, (30, 30), ma); p = f'{TMP}/plafond_{coin}.png'; q.save(p); return p


def _mat(c, r=.45, m=0, e=0):
    from decor_mamie_lieux import uni
    return uni(c, r, m, e)


def ampoule3d(pos, e=1.0, allumee=False, couchee=0):
    """Une ampoule posée (couchee : angle autour de z, à plat)."""
    import bpy; from decor_mamie_lieux import boule, cylindre, groupe, noms
    av = noms(); boule('am_v', (0, 0, .062), .045, _mat('#fff29a' if allumee else '#eef2fa', .15, 0, 2.5 if allumee else .12), seg=20); cylindre('am_c', (0, 0, 0), .020, .022, .040, _mat('#a8b0c4', .3, .7), 20, .003); g = groupe('ampoule', av, tuple(pos), couchee); g.scale = (e,) * 3
    return g


def tasses_thermos(pos):
    """Le café laissé aux cambrioleurs : une thermos rouge, deux tasses."""
    from decor_mamie_lieux import cylindre, groupe, noms, tuyau
    av = noms(); cylindre('th', (0, 0, 0), .058, .054, .27, _mat('#e8503a', .35), 30, .012); cylindre('th_c', (0, 0, .27), .046, .040, .07, _mat('#fff0dc', .4), 28, .012); tuyau('th_a', [(-.055, 0, .22), (-.115, 0, .19), (-.115, 0, .09), (-.055, 0, .06)], .011, _mat('#fff0dc', .4), 10)
    for x, y, c in ((.17, -.05, '#3f8ed0'), (.33, .02, '#ffc62e')): cylindre('ta', (x, y, 0), .040, .050, .085, _mat(c, .35), 28, .008); cylindre('ta_c', (x, y, .080), .043, .043, .006, _mat('#5a3420', .3), 28); tuyau('ta_a', [(x + .045, y, .066), (x + .082, y, .058), (x + .080, y, .032), (x + .042, y, .022)], .008, _mat(c, .35), 8)
    return groupe('thermos', av, tuple(pos), 0)


def cloche(pos, r=.20):
    """La cloche en verre sur le reste de gâteau."""
    import bpy; from decor_mamie_lieux import boule, groupe, noms
    av = noms(); o = boule('clo', (0, 0, .03), r, _mat('#d8f0ff', .05), (1, 1, 1.0), 28); m = bpy.data.materials.new('verre_cloche'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.85, .95, 1, 1); b.inputs['Alpha'].default_value = .22; b.inputs['Roughness'].default_value = .05; o = [q for q in bpy.data.objects if q.name not in av][0]; o.data.materials.clear(); o.data.materials.append(m); boule('clo_b', (0, 0, r + .05), .025, _mat('#ffd23a', .3, .4), seg=14)
    return groupe('cloche', av, tuple(pos), 0)


def assiette_raisins(pos, n=5):
    """Une assiette vide, cinq raisins bien alignés sur le bord : la signature de Léo."""
    from decor_mamie import assiette; from decor_mamie_lieux import boule, groupe, noms
    av = noms(); boule_ = [boule('ra', (.085 * math.cos(a) * 1.35, .085 * math.sin(a) * 1.35, .026), .015, _mat('#5a2a4a', .4), (1.25, 1, .8), 12) for a in [math.radians(-150 + 30 * i) for i in range(n)]]; g = groupe('raisins', av, tuple(pos), 0); a = assiette(tuple(pos), False); a.parent = g; a.matrix_parent_inverse = g.matrix_world.inverted() if False else __import__('mathutils').Matrix.Translation(-__import__('mathutils').Vector(pos)); return g


def miettes(pos, n=16, large=.30):
    """Les miettes de pain sur le rebord de la fenêtre."""
    import random; from decor_mamie_lieux import boule, groupe, noms
    r = random.Random(5); av = noms(); [boule('mi', (r.uniform(-large, large) / 2, r.uniform(-.05, .05), .006), r.uniform(.007, .015), _mat(('#d8a860', '#e8c890', '#b8803f')[i % 3], .8), (1.2, 1, .7), 8) for i in range(n)]; return groupe('miettes', av, tuple(pos), 0)


def saladier(pos, deborde=True):
    """Le saladier de pâte à gâteau ; deborde : la pâte coule sur la table."""
    from decor_mamie_lieux import boule, cylindre, groupe, noms
    av = noms(); pa = _mat('#ffe2a0', .5); cylindre('sa', (0, 0, 0), .11, .19, .16, _mat('#4fc0b0', .35), 36, .012); boule('sa_p', (0, 0, .155), .178, pa, (1, 1, .32), 28)
    if deborde: [boule('sa_c', (.185 * math.cos(a), .185 * math.sin(a), .10 - .03 * (i % 2)), .036, pa, (.8, .8, 2.0), 14) for i, a in enumerate((-2.2, -1.7, -1.2, -.5, .6))]; [boule('sa_f', (x, y, .008), q, pa, (1.3, 1, .16), 18) for x, y, q in ((-.10, -.25, .09), (.09, -.27, .07), (.20, -.13, .05))]
    return groupe('saladier', av, tuple(pos), 0)


def messages_dates():
    """Les messages de Léo, avec les dates écrites sur les gâteaux."""
    W, H = 720, 1240; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, W - 1, H - 1], 90, fill='#22202e'); d.rounded_rectangle([26, 26, W - 27, H - 27], 66, fill='#ffffff'); d.rounded_rectangle([26, 26, W - 27, 170], 66, fill='#c08ae8'); d.rectangle([26, 110, W - 27, 170], fill='#c08ae8'); d.text((W // 2, 104), 'Mamie', font=_police(74), fill='#ffffff', anchor='mm')
    for i, j in enumerate(('8 MARS', '15 MARS', '22 MARS')): y = 225 + 325 * i; d.text((W // 2, y), j, font=_police(64), fill='#e8303a', anchor='mm'); d.rounded_rectangle([110, y + 48, W - 62, y + 236], 44, fill='#3f8ed0'); [d.text((W - 96, y + 98 + 84 * k), t, font=_police(54), fill='#ffffff', anchor='rm') for k, t in enumerate(('Dimanche prochain,', 'promis'))]
    p = f'{TMP}/messages.png'; im.save(p); return p


def facture_camion():
    """La facture du déménagement."""
    im = Image.new('RGB', (1000, 1200), '#fffdf2'); d = ImageDraw.Draw(im); d.rectangle([6, 6, 993, 1193], outline=ENCRE, width=14); [d.line(q, fill='#d8d2c0', width=6) for q in ([(500, 10), (500, 1190)], [(10, 600), (990, 600)])]; d.text((500, 120), 'DÉMÉNAGEMENT', font=_police(112), fill='#e8503a', anchor='mm')
    d.rounded_rectangle([190, 250, 600, 520], 24, fill='#ffc62e', outline=ENCRE, width=14); d.rounded_rectangle([600, 340, 800, 520], 30, fill='#e8503a', outline=ENCRE, width=14); d.rectangle([650, 372, 760, 440], fill='#c8ecff', outline=ENCRE, width=10); [(d.ellipse([x, 470, x + 110, 580], fill='#3a3648', outline=ENCRE, width=10), d.ellipse([x + 36, 506, x + 74, 544], fill='#c8d0e0')) for x in (260, 630)]
    for y, t, s, c in ((710, 'Un camion', 84, ENCRE), (830, 'LUNDI', 130, '#e8202e'), (960, '8 heures', 100, '#e8202e'), (1100, 'Quinze cartons', 60, ENCRE)): d.text((500, y), t, font=_police(s), fill=c, anchor='mm')
    p = f'{TMP}/facture.png'; im.save(p); return p


def billets_train(n=12):
    """L'écran : les billets de train l'un sous l'autre (image longue à faire défiler)."""
    W, H = 720, 210 * n + 40; im = Image.new('RGB', (W, H), '#eef2ff'); d = ImageDraw.Draw(im)
    for i in range(n): y = 24 + 210 * i; d.rounded_rectangle([34, y, W - 34, y + 184], 30, fill='#ffffff', outline=ENCRE, width=8); d.rounded_rectangle([34, y, 190, y + 184], 30, fill=('#4fc0b0', '#ffc62e', '#ff8a5a')[i % 3], outline=ENCRE, width=8); d.text((112, y + 92), 'SAM', font=_police(58), fill=ENCRE, anchor='mm'); d.text((226, y + 62), 'CHEZ MAMIE', font=_police(62), fill=ENCRE, anchor='lm'); d.text((226, y + 132), f'week-end {i + 1}', font=_police(46), fill='#7a74b0', anchor='lm')
    p = f'{TMP}/billets_{n}.png'; im.save(p); return p


def compte(t='11 €'):
    """L'application de la banque : ce qu'il reste."""
    W, H = 720, 1200; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, W - 1, H - 1], 90, fill='#22202e'); d.rounded_rectangle([26, 26, W - 27, H - 27], 66, fill='#fff6e2'); d.text((W // 2, 260), 'MON COMPTE', font=_police(84), fill=ENCRE, anchor='mm'); d.text((W // 2, 560), t, font=_police(230 if len(t) < 6 else 160), fill='#e8202e' if t == '11 €' else '#2aa84a', anchor='mm'); [d.rounded_rectangle([90, 800 + 110 * i, W - 90, 870 + 110 * i], 24, fill='#f0dcc0') for i in range(3)]; p = f"{TMP}/compte_{t.replace(' ', '')}.png"; im.save(p); return p


def pendule(h, m):
    """La pendule de la cuisine à h heures m."""
    im = Image.new('RGBA', (900, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse([10, 10, 890, 890], fill='#3fb8b0', outline=ENCRE, width=20); d.ellipse([90, 90, 810, 810], fill='#fffdf4', outline=ENCRE, width=14)
    for i in range(12): a = math.radians(30 * i); q = 300; d.text((450 + q * math.sin(a), 450 - q * math.cos(a)), str(i or 12), font=_police(86), fill=ENCRE, anchor='mm')
    for a, L, w in ((math.radians(30 * (h % 12) + m / 2), 185, 38), (math.radians(6 * m), 275, 24)): d.line([(450, 450), (450 + L * math.sin(a), 450 - L * math.cos(a))], fill='#e8303a' if w < 30 else ENCRE, width=w)
    d.ellipse([418, 418, 482, 482], fill=ENCRE); p = f'{TMP}/pendule_{h}_{m}.png'; im.save(p); return p


def coupe_cheminee(k=0):
    """La maison en coupe : le poêle, le conduit, le nid qui bouche tout, l'air qui redescend dans la cuisine (k = 0, 1, 2 : les flèches avancent)."""
    W, H = 1600, 900; im = Image.new('RGB', (W, H), '#2c3470'); d = ImageDraw.Draw(im); E = ENCRE; [d.ellipse([x, y, x + 9, y + 9], fill='#fff6c0') for x, y in ((90, 80), (260, 160), (1350, 70), (1500, 190), (1180, 130), (420, 60))]; d.polygon([(120, 330), (800, 70), (1480, 330)], fill='#c8583a', outline=E); d.rectangle([200, 330, 1400, 860], fill='#ffe2b8', outline=E, width=16); d.rectangle([200, 790, 1400, 860], fill='#c8803f', outline=E, width=10)
    d.rectangle([980, 50, 1130, 610], fill='#a8604a', outline=E, width=14); d.rectangle([1018, 50, 1092, 640], fill='#4a4058')
    d.rounded_rectangle([930, 570, 1180, 800], 26, fill='#4a4660', outline=E, width=14); d.rounded_rectangle([985, 625, 1125, 735], 18, fill='#ff9a3a', outline=E, width=10); d.polygon([(1010, 730), (1035, 655), (1055, 700), (1075, 645), (1105, 730)], fill='#ffe45a')
    d.ellipse([948, 6, 1162, 120], fill='#b8843a', outline=E, width=12); [d.line([(955 + 26 * i, 100 - 20 * (i % 3)), (985 + 26 * i, 24 + 16 * (i % 2))], fill='#7a5020', width=9) for i in range(7)]
    gaz = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(gaz); [g.ellipse([x + 26 * k * s, y, x + r + 26 * k * s, y + r * .7], fill=(150, 110, 200, 105)) for x, y, r, s in ((640, 420, 300, -1), (360, 520, 320, -1), (760, 610, 240, -1), (250, 380, 260, -.5), (1190, 480, 200, .3), (500, 640, 260, -1))]; im.paste(gaz, (0, 0), gaz)
    def fl(x, y, a, c='#e8303a'):
        t = math.radians(a); u, v = (math.cos(t), -math.sin(t)), (math.sin(t), math.cos(t)); q = lambda l, w: (x + l * u[0] + w * v[0], y + l * u[1] + w * v[1]); d.polygon([q(-46, -13), q(8, -13), q(8, -34), q(54, 0), q(8, 34), q(8, 13), q(-46, 13)], fill=c, outline=E)
    s = 34 * k; fl(1055, 470 - s, 90, '#ffc62e'); fl(1055, 250 - s * .6, 90, '#ffc62e'); fl(1055, 165 + 0 * s, 270); fl(890 - s, 540, 180); fl(720 - s, 500, 180); fl(540 - s, 590, 200)
    for x, c in ((330, '#c8566a'), (560, '#2fa04a')): d.rounded_rectangle([x - 60, 640, x + 60, 800], 40, fill=c, outline=E, width=11); d.ellipse([x - 66, 520, x + 66, 652], fill='#ffffff', outline=E, width=11); [d.arc([x - 40 + 48 * i, 576, x - 8 + 48 * i, 600], 0, 180, fill=E, width=8) for i in (0, 1)]
    d.pieslice([264, 500, 396, 640], 180, 360, fill='#dcdce4', outline=E, width=9); d.pieslice([494, 500, 626, 640], 180, 360, fill='#5a3a24', outline=E, width=9); p = f'{TMP}/coupe_{k}.png'; im.save(p); return p


def couchee(f, nom='mamie_c', haut=1.30, pos=(0, 0, .3), angle=-90, emit=.12):
    """Mamie allongée ou portée dans les bras : son dessin debout, les yeux fermés, couché sur le côté. angle = rotation dans le plan de l'image."""
    q = f'{ICI}/images/{nom}_debout.png'; w, h = Image.open(q).size; o = decalque(nom + '_l', q, haut * w / h, haut, tuple(pos), (90, 0, 0), emit); o.rotation_euler = (math.pi / 2, math.radians(angle), 0); return o


def boite_gerard(pos, e=1.0):
    """La boîte de Gérard, sur le rebord de la fenêtre, avec son nom."""
    from decor_mamie_lieux import R90, boite, groupe, image, noms
    from decor_village import affiche
    av = noms(); bo = _mat('#d8985a', .7); [boite('bg', a, b, bo, .008) for a, b in (((-.21, -.10, 0), (.21, .10, .02)), ((-.21, -.10, 0), (.21, -.08, .15)), ((-.21, .08, 0), (.21, .10, .15)), ((-.21, -.10, 0), (-.19, .10, .15)), ((.19, -.10, 0), (.21, .10, .15)))]; image('bg_e', affiche('gerard_b', [('GÉRARD', 100, 74)], 420, 150, '#fffdf4', ENCRE, '#e8503a'), .32, .114, (0, -.104, .075), (R90, 0, 0), emit=.25); g = groupe('boite_g', av, tuple(pos), 0); g.scale = (e,) * 3; return g


def contrat(n=2):
    """Le contrat de location, n signatures."""
    im = Image.new('RGB', (1100, 900), '#fffdf2'); d = ImageDraw.Draw(im); d.rectangle([7, 7, 1092, 892], outline=ENCRE, width=14); d.text((550, 130), 'LOCATION DE LA MAISON', font=_police(84), fill=ENCRE, anchor='mm'); [d.line([(110, y), (990 - 160 * (i % 2), y)], fill='#c8c4d8', width=14) for i, y in enumerate((240, 300, 360, 420))]
    for i, (t, c) in enumerate((('Léo', '#2a48c0'), ('Karim', '#c8303a'), ('Mamie', '#8a5ad0'))): x = 210 + 340 * i; d.rounded_rectangle([x - 150, 540, x + 150, 780], 24, outline=ENCRE, width=8); i < n and d.text((x, 660), t, font=_police(104), fill=c, anchor='mm')
    p = f'{TMP}/contrat_{n}.png'; im.save(p); return p
