# Short « Et si dire « JE T'AIME » te coûtait UN AN de vie ? » (9:16) : E = l'entrée de la maison, P = la pizzeria, G = le portail du lycée, C = ta chambre de petit, H = l'hôpital.
# L'idée se voit sans le son : Maman dit « je t'aime », une mèche de ses cheveux devient blanche et « - 1 an de vie » saute au-dessus de sa tête.
# Usage : FR=1,2,… python 3_scene.py E|P|G|C|H <sortie>   (essais : PLAN=a0,e2:.9 PCT=50)
import math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[1]), str(ICI)]
import temps
from temps import D, DEB as R, E, F, FIN, FPS, T, w
import cartes_toi
from chiffres_toi import ROUGE, VERT, Chiffres
from decor_hall_gare import image
from decor_maison_campagne import boite, cylindre, tuyau, uni
from scene_main import Scene
s = Scene(temps, '/tmp/jet'); S, co = s.plan, s.co; JS = f'/tmp/jet/p_{s.dec}.json'; F0 = 1.42; KP = .72; cartes_toi.INCLINE_MAX = 12.0; R90 = math.pi / 2
def pres(n, ob, p, dx, d0, d1, dz=0., z=None, lens=28, vx=0.):
    h = z or F0; S(n, (p[0] + dx, p[1] - d0, h + .02), (p[0] + dx * .85, p[1] - d1, h + .02), (p[0] + vx, p[1], h + dz), lens=lens, focus=co(ob))
def vu(nom, *pl): s.visible(nom, [(R[a], R[b] if b else D) for a, b in pl])   # visible seulement pendant ces plans
def montre(objs, *pl):
    """Objets du décor visibles seulement pendant ces plans."""
    b = [0] + [x for a, z in pl for x in (R[a], R[z] if z else D)] + [D]; s.cacher(objs, [(x, y) for x, y in zip(b[::2], b[1::2]) if y > x])
X = None
def chiffres(*L):
    """L = (perso, clés, mot, plages, taille[, pulse])."""
    global X
    X = Chiffres(s.sc, s.C, s.repo, dossier='/tmp/jet/ch', couleur=lambda n: VERT if n == 45 else ROUGE, avance=.3)
    for nom, cles, mot, pl, ta, *pu in L: X.poser(nom, cles, haut=70, fois=mot, plages=pl, taille=ta, pulse=pu[0] if pu else ())
AN = lambda t: [(t, '- 1')]

if s.dec == 'E':
    import decor_porte as PO
    import decor_quai as QU
    from decor_garage import voiture
    P = PO.couloir(s.sc, ()); PO.lumiere(s.sc); PO.ouvrir(P, FPS, [(0, 0), (R['g5'] - .06, 0), (R['g5'], 92), (R['h1'] - .06, 92), (R['h1'], 0), (R['i1'] - .06, 0), (R['i1'], 92)])
    # le taxi qui attend dehors, son enseigne allumée ; ta valise
    TX = voiture((.35, 6.3, -.12), '#ffc62e', 1.5); en = [boite('tx', (-.12, .55, 1.50), (.42, .95, 1.74), uni('#fff4c8', .3, 0, 2.2), .03), image('tx_t', __import__('decor_boulangerie')._panneau(['TAXI'], 'taxi', '#ffe88a', '#2a2440', 700, 300, 230), .50, .21, (.15, .54, 1.62), (R90, 0, 0), emit=1.0)]
    for o in en: o.parent = TX
    montre(list(TX.children), ('i1', None)); VA = QU.valise((.02, 2.05, 0), '#ff5a6e', .12); montre(list(VA.children), ('i1', None))
    from decor_banc import decalque
    from PIL import Image, ImageDraw, ImageFont   # sa bulle « JE T'AIME » : l'idée se lit sans le son
    im = Image.new('RGBA', (1000, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon([(150, 380), (330, 380), (90, 510)], fill='#ffffff', outline='#2b2470', width=16); d.rounded_rectangle([20, 20, 980, 410], 150, fill='#ffffff', outline='#2b2470', width=18); d.polygon([(168, 372), (312, 372), (190, 425)], fill='#ffffff'); d.text((500, 212), "JE T'AIME", font=ImageFont.truetype(s.repo + '/assets/fonts/Fredoka-Bold.ttf', 176), fill='#e8203a', anchor='mm')
    BU = decalque('bulle', im, .62, .322, (.24, 1.20, 2.10), (R90, 0, 0), emit=.5); montre([BU], ('a0', 'a1'))
    # les pages du carnet, tenues devant nous
    pg = [image(f'pg{i}', str(ICI / f'carnet_{i + 1}.png'), .50, .65, (0, 1.35, 1.44), (R90 - .06, .02, 0), emit=.16) for i in (0, 1)]; co_ = boite('pg_c', (-.275, 1.372, 1.09), (.275, 1.392, 1.79), uni('#ff7fa6', .6), .012, ('X', 0)); montre([pg[0]], ('g2', 'g3')); montre([pg[1]], ('h1', 'h2')); montre([co_], ('g2', 'g3'), ('h1', 'h2'))
    MA, HE = (-.40, 1.30, 0), (.36, 1.34, 0); HI = (.40, 1.65, 0); MJ = (-.40, 1.60, 0); PE, MP_, PA = (.42, 1.62, 0), (-.46, 1.72, 0), (.02, 3.30, 0); ML, HL = (-.33, 1.40, 0), (.35, 1.42, 0)
    s.cartes(JS, {'mb': MA, 'mm': MA, 'mv': MJ, 'hero': HE, 'petit': PE, 'papa': PA}); co('petit').scale = (KP,) * 3
    s.placer('mb', [(0, MA), (R['g5'], MP_)]); s.placer('hero', [(0, HE), (R['g1'], (.0, 1.45, 0)), (R['i1'], HI), (R['l1'], HL), (R['v2'], (.345, 1.27, 0)), (R['z'], HL)]); s.placer('mv', [(0, MJ), (R['l1'], ML)])
    vu('mb', ('a0', 'a1'), ('g5', 'h1')); vu('mm', ('a1', 'b1')); vu('mv', ('j1', None)); vu('petit', ('g5', 'h1')); vu('papa', ('g5', 'h1')); vu('hero', ('a0', 'a1'), ('a2', 'b1'), ('g1', 'g2'), ('h2', 'j2'), ('k1', None))
    S('a0', (.03, -.66, 1.56), (.02, -.54, 1.56), (.03, 1.5, 1.62), lens=27, fstop=8); pres('a1', 'mm', MA, .06, 1.42, 1.26, .20); pres('a2', 'hero', HE, -.06, 1.35, 1.25, .04); S('a3', (.03, -.62, 1.56), (.03, -.50, 1.56), (.03, 1.5, 1.60), lens=27, fstop=8)
    pres('g1', 'hero', (.0, 1.45, 0), .06, 1.70, 1.50, -.06); S('g2', (.02, .44, 1.46), (.01, .56, 1.45), (0, 1.35, 1.43), lens=26, fstop=11); S('g5', (.06, -.55, 1.38), (.05, -.35, 1.38), (.02, 2.6, 1.32), lens=25, fstop=11)
    S('h1', (.02, .46, 1.47), (.01, .60, 1.40), (0, 1.35, 1.38), lens=26, fstop=11); pres('h2', 'hero', (.0, 1.45, 0), -.06, 1.55, 1.30, -.02)
    S('i1', (-.18, -.75, 1.50), (-.14, -.55, 1.49), (.06, 3.0, 1.28), lens=24, fstop=11); pres('i2', 'hero', HI, .08, 1.65, 1.42, .0)
    S('j1', (.0, -.45, 1.54), (.0, -.32, 1.54), (.0, 1.8, 1.50), lens=26, fstop=8); pres('j2', 'mv', MJ, .08, 1.70, 1.55, .06)
    pres('k1', 'hero', HI, -.06, 1.62, 1.48, .04); pres('k2', 'hero', HI, .06, 1.42, 1.24, .04)
    S('l1', (.0, -.30, 1.56), (.0, -.14, 1.56), (.0, 1.6, 1.60), lens=27, fstop=8); pres('l2', 'mv', ML, .10, 1.48, 1.24, .20); pres('m1', 'hero', HL, .10, 1.40, 1.28, .04, vx=.10); S('m2', (.02, -.22, 1.55), (.02, -.06, 1.55), (.0, 1.6, 1.60), lens=27, fstop=8); pres('m3', 'mv', ML, -.10, 1.42, 1.28, .18, vx=-.10)
    S('v1', (.0, -.42, 1.55), (.0, -.28, 1.55), (.0, 1.6, 1.52), lens=26, fstop=8); S('v2', (.10, -.30, 1.55), (.10, -.18, 1.55), (.06, 1.6, 1.52), lens=26, fstop=8); S('z', (.0, -.24, 1.56), (.0, -.18, 1.56), (.0, 1.6, 1.56), lens=27, fstop=8)
    chiffres(('mb', AN(-1), 'an de vie', [(0, R['a1'])], 1.0), ('mm', AN(-1), 'an de vie', [(R['a1'], R['b1'])], 1.05, [(R['a1'], R['a1'] + .4)]), ('mb', [(R['g5'], '- 2')], 'ans de vie', [(R['g5'], R['h1'])], .95), ('mv', [(R['j1'], '75')], 'ans', [(R['j1'], D)], 1.0, [(R['l2'], R['m1']), (R['m3'], R['v1']), (R['z'], D)]))
    VISE = {'mb': [[0, 'hero'], [R['g5'], 'petit']], 'mm': [[0, (.3, -.4, 1.5)], [R['a3'], 'hero']], 'mv': [[0, 'hero']], 'hero': [[0, 'mb'], [R['a2'], (-.2, -.4, 1.6)], [R['g1'], (.2, .3, 1.0)], [R['h2'], (-.2, .2, 1.1)], [R['i1'], (-.2, .2, 1.4)], [R['j1'], 'mv'], [R['k1'], (-.4, .3, 1.42)], [R['l1'], 'mv'], [R['v2'], (-.6, .4, 1.42)], [R['z'], 'mv']], 'petit': [[0, 'papa']], 'papa': [[0, (.3, 12, 1.4)]]}

if s.dec == 'P':
    import decor_fastfood as FF
    P = FF.resto(s.sc); FF.lumiere(s.sc); s.cacher([P['frites']] + list(P['frites'].children) + [o for o in s.sc.objects if o.name.startswith('me')], [(0, D)]); HE, TH = (-.46, 1.24, -.26), (.44, 1.24, -.26); tx, ty, z = .14, .64, .768
    # la pizza de Théo : pâte, sauce, fromage qui coule, saucisson, basilic, vapeur
    cylindre('pz_p', (tx, ty, z), .30, .30, .010, uni('#c8905a', .7), 40, .003); cylindre('pz', (tx, ty, z + .010), .262, .262, .022, uni('#f0b45a', .7), 48, .010); cylindre('pz_s', (tx, ty, z + .030), .235, .232, .006, uni('#e8402a', .5), 44, .002); cylindre('pz_f', (tx, ty, z + .034), .222, .215, .008, uni('#ffd866', .35), 40, .004)
    tuyau('pz_b', [(tx + .25 * math.cos(a), ty + .25 * math.sin(a), z + .030) for a in [2 * math.pi * i / 40 for i in range(41)]], .024, uni('#e09a48', .7), 10)
    for i in range(9): a, r = i * 2.4, .06 + .13 * ((i * .618) % 1); cylindre('pz_r', (tx + r * math.cos(a), ty + r * math.sin(a), z + .041 + i * .0011), .036, .034, .006, uni('#d8303a', .4), 22, .002)
    for i in range(7): a, r = 1 + i * 1.9, .05 + .14 * ((i * .37) % 1); cylindre('pz_v', (tx + r * math.cos(a), ty + r * math.sin(a), z + .054 + i * .0008), .018, .008, .004, uni('#3fae4a', .5), 6, 0)
    s.cartes(JS, {'theo': TH, 'theo2': TH, 'hero': HE}); vu('theo', ('b1', 'b3')); vu('theo2', ('b3', 'c1')); vu('hero', ('b1', 'b2'), ('b4', 'c1'))
    S('b1', (.0, -1.00, 1.46), (.0, -.84, 1.45), (.0, 1.5, 1.26), lens=26, fstop=9); S('b2', (.34, -.30, 1.40), (.36, -.14, 1.37), (.42, 1.3, 1.10), lens=26, fstop=9); pres('b3', 'theo2', TH, .04, 1.36, 1.26, .22, z=1.18); S('b4', (.0, -.90, 1.46), (.0, -.78, 1.46), (.0, 1.5, 1.36), lens=26, fstop=9)
    chiffres(('theo2', AN(-1), 'an de vie', [(R['b3'], R['c1'])], .95, [(R['b3'], R['b3'] + .4)])); VISE = {'theo': [[0, (.22, .3, .7)]], 'theo2': [[0, (.3, -.6, 1.2)]], 'hero': [[0, 'theo']]}

if s.dec == 'G':
    import decor_portail as PL
    P = PL.portail(s.sc); PL.lumiere(s.sc); s.cacher(P['horloge'] + P['enseigne'], [(R['d3'], R['e1']), (R['f2'], R['f3'])]); HE, LE = (-.46, 1.35, 0), (.48, 1.38, 0); MV = (.30, 2.35, 0); MF = (.46, 1.45, 0); HF = (-.42, 1.35, 0)
    s.cartes(JS, {'hero': HE, 'lea': LE, 'mv': MV}); s.placer('hero', [(0, HE), (R['e2'], (-.30, 1.10, 0)), (R['f1'], HF)]); s.placer('lea', [(0, LE), (R['e1'], (.36, 1.30, 0))])
    n = F(R['g1']) - F(R['f3']); k = [(R['d1'] + i / FPS, (.10, 3.4 - .032 * i, 0)) for i in range(int((R['d2'] - R['d1']) * FPS))]; s.placer('mv', [(0, MV), *k, (R['d2'], (.0, 1.75, 0)), (R['e1'], (.42, 2.45, 0)), (R['f1'], MF), *[(R['f3'] + i / FPS, (.36 + .010 * i, 1.75 + .036 * i, 0)) for i in range(n)]])
    vu('hero', ('c1', 'c2'), ('c3', 'd1'), ('e1', 'f2'), ('f3', None)); vu('lea', ('c1', 'c3'), ('e1', 'e2')); vu('mv', ('d1', 'e1'), ('e2', 'e3'), ('f1', None))
    S('c1', (.0, -1.15, 1.54), (.0, -1.00, 1.54), (.0, 2, 1.50), lens=26, fstop=8); pres('c2', 'lea', LE, -.08, 1.62, 1.38, .04); pres('c3', 'hero', HE, .06, 1.55, 1.30, .04)
    S('d1', (.05, -.30, 1.58), (.05, -.10, 1.58), (.06, 3.4, 1.62), lens=26, fstop=11); pres('d2', 'mv', (.0, 1.75, 0), .08, 1.95, 1.75, -.04); pres('d3', 'mv', (.0, 1.75, 0), .05, 2.02, 1.90, .10); pres('d4', 'mv', (.0, 1.75, 0), .08, 1.92, 1.74, .10)
    S('e1', (.0, -.62, 1.52), (.0, -.48, 1.52), (.0, 2, 1.48), lens=26, fstop=8); S('e2', (.0, -.72, 1.54), (.02, -.56, 1.54), (.06, 2, 1.50), lens=26, fstop=11); pres('e3', 'hero', (-.30, 1.10, 0), .06, 1.42, 1.26, .04)
    S('f1', (.0, -.72, 1.54), (.0, -.58, 1.54), (.0, 2, 1.50), lens=26, fstop=8); pres('f2', 'mv', MF, -.36, 2.02, 1.88, .16, vx=-.40); S('f3', (-.02, -.62, 1.54), (.0, -.48, 1.54), (.06, 2, 1.50), lens=26, fstop=11)
    chiffres(('mv', [(R['d3'], '45'), (w(5, 'soixante-quinze') - .10, '75')], 'ans', [(R['d3'], R['e1']), (R['f2'], R['g1'])], 1.0, [(w(5, 'soixante-quinze'), R['e1'])]))
    VISE = {'hero': [[0, 'lea'], [R['c3'], (-.2, .1, 1.2)], [R['e2'], (-.2, -.4, 1.4)], [R['f1'], 'mv']], 'lea': [[0, 'hero'], [R['c2'], (.3, .2, 1.3)], [R['e1'], 'hero']], 'mv': [[0, (.0, -.6, 1.42)], [R['e2'], 'hero'], [R['f3'], (1.4, 9, 1.4)]]}

if s.dec == 'C':
    import decor_chambre as CH
    P = CH.chambre(s.sc, 'soir', cabane_=False, porte_ouverte=False, affiches=((('DINO', 'CLUB'), '#4fc06a', '#ffffff'), (('MOI', '6 ANS'), '#ffc62e', '#2b2470'))); CH.lumiere(s.sc, 'soir'); x, y, z = P['lit']; PE, MA = (x - .10, y, z + .34), (x - .92, y - .02, 0)
    from decor_fac import _lampe   # la nuit de l'orage : la chambre dans la pénombre, deux éclairs
    for o in s.sc.objects:
        if o.type == 'LIGHT': o.data.energy *= .38
    e = _lampe('eclair', 0, 1.2, (.72, .82, 1), (x - .5, y - 2.2, 2.4), (60, 0, 0)); L = s.sc.objects.get('eclair').data
    for t, v in ((0, 0), (R['g3'] + .10, 0), (R['g3'] + .14, 190), (R['g3'] + .24, 30), (R['g3'] + .30, 150), (R['g3'] + .55, 0)): L.energy = v; L.keyframe_insert('energy', frame=F(t))
    s.cartes(JS, {'mb': MA, 'petit': PE}); co('petit').scale = (KP,) * 3
    S('g3', (x - .46, y - 2.10, 1.46), (x - .46, y - 1.92, 1.46), (x - .46, y + .3, 1.44), lens=25, fstop=9); chiffres(('mb', AN(R['g3'] + .30), 'an de vie', [(R['g3'], R['g4'])], 1.15)); VISE = {'mb': [[0, 'petit']], 'petit': [[0, (x - .6, y - 1.5, 1.0)]]}

if s.dec == 'H':
    import decor_hopital as HO
    P = HO.chambre(s.sc, 'soir', horloge='23:10', bloc=False); HO.lumiere(s.sc, 'soir'); PE, MA = (.12, 2.30, .34), (-.72, 1.62, 0)
    s.cartes(JS, {'mb': MA, 'petit': PE}); co('petit').scale = (KP,) * 3
    S('g4', (-.26, -.42, 1.54), (-.26, -.24, 1.54), (-.28, 2.2, 1.46), lens=26, fstop=9); chiffres(('mb', AN(R['g4'] + .25), 'an de vie', [(R['g4'], R['g5'])], .95)); VISE = {'mb': [[0, 'petit']], 'petit': [[0, 'mb']]}

s.rendre(VISE, X)
