# Chapitre 7 (répliques 179 à 221) : les cinquante-deux gâteaux, l'aveu, les billets de train, le chapeau, la mer, la cuisine vide. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import roles as RO
from commun import ASS, CHI, KID, cuisine, defauts, gerard, lampe, lieu, nombres
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan
T = .752   # le dessus de la table


# ---------------------------------------------------------------- A : le cellier
def cellier(s, f):
    import objets as O, decor_mamie_lieux as ML
    p = lieu(s, f, 'cellier', heure='soir'); L = defauts('lieux')
    g = ML.gateau_emballe((0, .72, .745), 'SANS RAISINS', -4, True, 1.25, petit='pour mon cambrioleur'); O.montrer(g, f, ('186', '189'))
    m = L.ecran('dates', O.messages_dates(), .30, .517, (-.38, -.55, 1.42), (-.10, -1.35, 1.50), .5); O.montrer(m, f, ('183', '184')); fa = L.ecran('fact', O.facture_camion(), .50, .60, (.0, -.55, 1.45), (.0, -1.40, 1.50), .3); O.montrer(fa, f, ("188:C'est-0.1", '189'))
    k = ML.gateau_emballe((.02, -.52, 1.36), '8 MARS', 0, True, 1.0); k.rotation_euler = (1.35, 0, 0); O.montrer(k, f, ('183', '184'))
    return {**p, 'cg': (-.75, .60, .70), 'neuf': (0, .72, .92), 'l2': (-.42, .02, 0), 'k2': (.50, -.02, 0), 'dedans': (0, .8, .7)}


f.decor('A', cellier, cast={'hero': dict(noir=True), 'karim': dict(cire=True), 'hero_s': dict(noir=True, sol=1)})
P('A', 179, va((-.2, -1.45, 1.62), (-.15, -1.38, 1.62), (.05, .4, 1.44), 20), hero='repos|repos /stern +-|lampe_t @(-.55,-.25) >cam', karim='repos|chut /nervous @(.55,-.20) >hero')
P('A', '179:Et-0.1', pres('hero', 1.25, 6, v=.03, lens=33), karim=None, hero='repos|menton /suspicious +-|- @(-.35,-.05) >d')
P('A', 180, va((.05, 1.02, 1.62), (.05, 1.10, 1.60), (-.30, -.35, 1.58), 23), hero='bras_haut|repos /think @l2 >dedans')
P('A', '180:dedans-0.1', va((-.35, -.35, 1.72), (.25, -.25, 1.68), (-.15, .75, .55), 25), hero=None)
P('A', 181, va((.05, 1.00, 1.60), (.10, 1.02, 1.60), (.06, -.10, 1.54), 21), hero='repos|repos /shock @l2 >dedans', karim='repos|pointe /think @(.52,-.22) >dedans')
P('A', 182, va((-.95, .12, 1.32), (-.35, .12, 1.32), (-.95, .62, .60), 30, vise2=(-.35, .62, .60)), hero=None, karim=None)
P('A', '182:Le#1-0.1', va((.25, .12, 1.30), (.80, .12, 1.30), (.25, .62, .60), 32, vise2=(.80, .62, .60)))
P('A', '182:Que-0.1', va((.05, 1.02, 1.58), (.05, 1.06, 1.57), (-.38, .0, 1.52), 32), hero='repos|repos /sad @l2 >dedans')
P('A', 183, va((-.10, -1.42, 1.50), (-.10, -1.34, 1.49), (-.12, -.53, 1.42), 34), hero=None)
P('A', '183:Le#1-0.1', va((.06, -1.20, 1.44), (.06, -1.12, 1.44), (.06, -.53, 1.40), 37))
P('A', '183:Le#2-0.1', va((-.30, 1.02, 1.56), (-.32, .95, 1.56), (-.42, .02, 1.58), 31), hero='repos|coeur /shock @l2 >cam')
P('A', 184, va((.35, -1.42, 1.15), (.25, -1.30, 1.10), (-.35, -.25, .82), 27), hero_s='gobelet|gobelet /triste +gateau_froid|- ~assis @(-.40,-.18,.05) >d')
P('A', 185, va((.12, 1.05, 1.58), (.18, .98, 1.60), (.50, -.02, 1.60), 26), hero_s=None, karim='repos|repos /sad @k2 >cam')
P('A', 186, objet('neuf', .78, -6, 52, lens=34, av=.1), karim=None)
P('A', '186:Elle-0.1', objet('neuf', .56, 6, 58, lens=34, av=.06))
P('A', 187, va((.10, 1.05, 1.56), (.0, .98, 1.56), (-.36, .02, 1.52), 33), hero='repos|coeur /larme @l2 >cam')
P('A', 188, va((-.1, -1.45, 1.60), (-.1, -1.38, 1.60), (-.1, .2, 1.35), 24), hero='bras_haut|montre /suspicious +-|facture @(-.35,-.15) >d')
P('A', "188:C'est-0.1", va((.0, -1.42, 1.50), (.0, -1.32, 1.49), (.0, -.55, 1.45), 33), hero=None)


# ---------------------------------------------------------------- B : la cuisine, l'aube ; puis la table au milieu des cartons (jour)
def cuis(s, f):
    import objets as O, decor_mamie as DM
    p = cuisine(s, f, 'adulte', couvert=False, chaud=False, cercle=28, barres=20, cartons=2, nu=True, gateau=False)
    import bpy; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.split('.')[0] == 've']
    g = O.gateau((.0, .72, T), 1.0, raisins=False); O.montrer(g, f, ('189', '200')); a = [DM.assiette((x, .55, T), False) for x in (-.46, .46)]; [O.montrer(o, f, ('189', '200')) for o in a]
    h = O.decalque('fact2', O.facture_camion(), .24, .288, (.10, .30, T + .004), (0, 0, 12), .2); O.montrer(h, f, ('191', '198')); O.bouger(h, f, [('191', (-.30, .34, T + .004)), ('191+0.1', (-.30, .34, T + .004)), ('191+0.6', (.36, .36, T + .004))])
    b = O.saladier((.0, .45, T)); O.montrer(b, f, ('213', '215')); lampe(s, f, (-.1, -1.6, 2.4), 10, 1.5, '#ffd8b0')
    p['apres'] = lambda: nombres(f, [('mamie', [('190', '7'), ('213', '6')], CHI, dict(taille=.85)), ('mamie_a', [('190', '7')], CHI + ASS, dict(taille=.8))])
    return {**p, 'radio': (-2.7, -1.70, 1.1), 'bol': (0, .45, .85), 'feu': (.36, .36, T), 'cg': (-.55, -.55, 0), 'cd': (.55, -.50, 0), 'cal': (2.28, 1.56, 1.0), 'rond': (2.29, 1.74 - (66 + 78 * 6) * .36 / 600, 1.182 - (178 + 74 * 3) * .324 / 540)}


f.decor('B', cuis, cast={'hero_a': dict(noir=True), 'hero_n': dict(noir=True), 'mamie_a': dict(robe=True), 'mamie': dict(robe=True), 'mamie_t': dict(), 'hero': dict()})
P('B', 189, va((.0, -2.4, 1.65), (-.05, -2.1, 1.64), (-.15, .7, 1.32), 27), hero_a='repos|repos /tired ~assis @leo >cam')
P('B', '189:et-0.1', pres('hero_a', 1.40, 24, v=.02, lens=33), hero_a='repos|repos /sad ~assis @leo >(.5,.3,1.3)')
P('B', 190, pres('mamie', 1.50, -6, v=.12, lens=33), hero_a=None, mamie='mains_hanches /smile @(1.0,1.42) >(-.9,.6,1.3)')
P('B', 191, va((.15, -1.35, 1.62), (.12, -1.2, 1.62), (-.55, .5, 1.24), 30), mamie=None, hero_a='tend|repos /triste ~assis @leo >(.9,1.4,1.6)')
P('B', 192, duo('hero_a', 'mamie_a', 2.5, 0, v=.06, lens=29), hero_a='repos|repos /sad ~assis @leo >mamie_a', mamie_a='repos|repos /calm ~assis @mamie_s >feu')
P('B', 193, pres('mamie_a', 1.45, -8, v=.14, lens=33), hero_a=None, mamie_a='tend|repos /calm ~assis @mamie_s >feu')
P('B', '193:Le-0.1', va((.42, -.42, 1.35), (.38, -.30, 1.30), (.34, .36, .80), 32), mamie_a=None)
P('B', 194, pres('hero_a', 1.35, 16, v=.02, lens=34), hero_a='tend|tend /cry_open ~assis @leo >mamie_a')
P('B', 195, pres('mamie_a', 1.35, -12, v=.12, lens=34), hero_a=None, mamie_a='repos|repos /smile_closed ~assis @mamie_s >d')
P('B', 196, va((-1.35, -.95, 1.40), (-1.65, -1.15, 1.32), (-2.72, -1.72, 1.08), 33), mamie_a=None)
P('B', 197, pres('hero_a', 1.25, 12, v=.02, lens=35), hero_a='repos|repos /triste ~assis @leo >mamie_a')
P('B', 198, duo('hero_a', 'mamie_a', 2.35, 0, v=.08, lens=30), hero_a='repos|repos /sad ~assis @leo >mamie_a', mamie_a='gobelet|repos /calm +couteau|- ~assis @mamie_s >(0,.7,.85)')
P('B', '198:Après-0.1', pres('mamie_a', 1.35, -10, v=.12, lens=34), hero_a=None, mamie_a='repos|coeur /smile +-|- ~assis @mamie_s >hero_a')
P('B', '198:Je-0.1', pres('mamie_a', 1.20, -6, v=.10, lens=35), mamie_a='repos|repos /triste ~assis >(-.9,.6,1.3)')
P('B', 199, pres('hero_a', 1.40, 14, v=.02, lens=33), mamie_a=None, hero_a='gobelet|repos /sad +fourchette|- ~assis @leo >(.0,.5,.9)')
P('B', "199:C'est-0.1", pres('hero_a', 1.18, 10, v=.02, lens=35), hero_a='gobelet|repos /larme +fourchette|- ~assis >cam')


# ---------------------------------------------------------------- C : devant la maison, les billets
def rue(s, f):
    import objets as O
    p = lieu(s, f, 'dehors'); L = defauts('lieux'); C = (.62, -6.75, 1.62); W = (.62, -5.90, 1.46)
    b = L.ecran('billets', O.billets_train(20), .34, 1.99, (W[0], W[1], W[2] - .55), (W[0], C[1], W[2] - .55), .5); O.montrer(b, f, ('201:pour-0.2' if 0 else '201+0.05', '201:Ça-0.1')); O.bouger(b, f, [('201', (W[0], W[1], W[2] - .62)), ('201:Ça-0.1', (W[0], W[1], W[2] + .62))], 'LINEAR')
    for i, (t, x, y) in enumerate((('1 240 €', '201:Ça-0.1', '201:mis'), ('11 €', '201:mis', '201:Je'))): c = L.ecran(f'compte{i}', O.compte(t), .30, .50, W, C, .5); O.montrer(c, f, (x, y))
    p['apres'] = lambda: nombres(f, [('mamie', [('190', '7')], CHI, dict(taille=1.15, pulse=[('203-0.1', '204')], plages=[('203-0.3', '207')]))]); return {**p, 'pas_h': (.62, -.72, .30), 'pas_m': (1.22, -.62, .30), 'ciel': (.8, -2.5, 3.2)}


f.decor('C', rue, cast={'hero': dict(noir=True), 'mamie': dict(robe=True)})
P('C', 200, va((2.3, -8.3, 1.68), (2.1, -8.0, 1.68), (.96, -4.8, 1.40), 28), hero='repos|montre /nervous +-|tel @(.96,-2.4,.05)=>(.96,-5.5,.05) >cam')
P('C', '200:Et-0.1', pres('hero', 1.35, 6, v=.03, lens=34), hero='index_haut|montre /grin +-|tel @(.96,-6.0,.10) >cam')
P('C', 201, va((.62, -6.72, 1.55), (.62, -6.66, 1.55), (.62, -5.9, 1.46), 36), hero=None)
P('C', '201:Je-0.1', pres('hero', 1.35, 4, v=.03, lens=34), hero='pouce|montre /smile +-|tel @(.96,-6.0,.10) >cam')
P('C', 202, va((.7, -3.2, 1.72), (.75, -2.9, 1.74), (.92, -.6, 1.66), 31), hero='tend|montre /smile +-|tel @(.56,-.66,.30) >mamie', mamie='tend|tend /smile_closed @(1.22,-.70,.30) >hero')
P('C', '202:Et-0.1', va((.75, -2.45, 1.80), (.80, -2.25, 1.84), (.92, -.65, 1.80), 32), hero='tend|repos /grin +-|- @(.56,-.66,.30) >ciel', mamie='tend|coeur /smile_closed @(1.20,-.70,.30) >hero')
P('C', '203-0.1', va((.95, -2.3, 1.95), (.98, -2.1, 1.98), (1.10, -.65, 1.95), 36), hero='tend|repos /shock >mamie')
P('C', 204, pres('hero', 1.30, 2, v=.03, lens=34), mamie=None, hero='repos|repos /scared @(.56,-.66,.30) >(1.2,-.7,2.3)')
P('C', 205, pres('hero', 1.15, 4, v=.03, lens=35), hero='repos|repos /sad >cam')
P('C', '205:Donc-0.1', pres('hero', 1.0, -12, v=.02, lens=35), hero='repos|repos /scared >cam')
P('B', 206, va((1.45, 1.44, 1.04), (1.78, 1.44, 1.0), (2.30, 1.44, .985), 36), hero_a=None, mamie_a=None)


# ---------------------------------------------------------------- D : les dîners au milieu des cartons
def diner(s, f):
    import objets as O, decor_mamie as DM
    p = cuisine(s, f, 'adulte', heure='soir', couvert=False, chaud=False, cercle=28, barres=20, cartons=2, nu=True, gateau=False)
    a = [DM.assiette((x, y, T), True) for x, y in ((-.46, .55), (.46, .55))]; [O.montrer(o, f, ('209' if i == 0 else '207', '216+1.5')) for i, o in enumerate(a)]
    q = lambda n, L, **k: (n, L, k.pop('h'), dict(taille=.8, **k))
    p['apres'] = lambda: nombres(f, [('mamie', [('207', '6')], CHI, dict(taille=.85)), ('mamie_a', [('207', '6')], CHI + ASS, dict(taille=.8)), ('mamie_p', [('210', '6')], CHI + ASS + 6, dict(taille=.95, pulse=[('212', '213')])), ('mamie_c', [('215', '4'), ('215:Le#1', '3')] + ([('216', '5'), ('216:4', '4'), ('216:3', '3')]), CHI + ASS, dict(taille=.95, pulse=[('216', '216:4')]))])
    return {**p, 'chapeau_v': (.98, .62, 2.0), 'n1': (.0, 1.45, 0), 'n2': (-.05, 1.40, 0), 'chm': (0, 1.35, 0)}


f.decor('D', diner, cast={'mamie_p': dict(paille=True), 'mamie_c': dict(paille=True), 'karim': dict(), 'maman': dict(age=True)})
P('D', 207, va((.0, -2.4, 1.65), (.0, -2.1, 1.64), (.0, .7, 1.32), 27), hero_a='repos|repos /nervous ~assis @leo >mamie_a', mamie_a='gobelet|repos /calm +cuillere|- ~assis @mamie_s >(.46,.55,.8)')
P('D', 208, pres('hero_a', 1.35, 14, v=.02, lens=34), mamie_a=None, hero_a='repos|paume /nervous ~assis @leo >(.9,1.0,1.6)')
P('D', 209, va((.85, -1.35, 1.65), (.75, -1.2, 1.64), (-.35, .85, 1.42), 29), hero_a='repos|repos /shock ~assis @leo >mamie', mamie='tend|repos /stern @(-.15,1.42) >(-.46,.55,.8)')
P('D', 210, pres('hero_a', 1.30, 12, v=.02, lens=34), mamie=None, hero_a='repos|repos /sad ~assis @leo >d')
P('D', '210:Et-0.1', pres('mamie_p', 1.60, -8, v=.20, lens=32), hero_a=None, mamie_p='gobelet|repos /calm +cuillere|- ~assis @mamie_s >(.46,.55,.8)')
P('D', 211, pres('hero_a', 1.35, 14, v=.02, lens=34), mamie_p=None, hero_a='gobelet|repos /suspicious +cuillere|- ~assis @leo >chapeau_v')
P('D', 212, pres('mamie_p', 1.50, -10, v=.20, lens=33), hero_a=None, mamie_p='gobelet|repos /smile_closed +cuillere|- ~assis @mamie_s >cam')
P('B', 213, va((.1, -1.9, 1.62), (.05, -1.65, 1.62), (.0, .85, 1.42), 28), hero='tend|repos /grin +sel|- @(-.42,1.42) >bol', mamie_t='index_haut|repos /shock @(.45,1.42) >hero')
P('B', '213:et#1-0.1', pres('hero', 1.30, 6, v=.03, lens=33), hero='tend|repos /laugh +sel|- >bol')


def plage(s, f):
    p = lieu(s, f, 'plage'); p['apres'] = lambda: nombres(f, [('mamie_m', [('213', '5')], CHI + ASS + 6, dict(taille=.9))]); return p


f.decor('E', plage, cast={'mamie_m': dict(paille=True, manteau=True)})
P('E', '213:on-0.1', va((.6, -2.9, 1.75), (.3, -2.4, 1.72), (-1.2, 1.2, 1.40), 27), hero='gobelet|repos /smile +frites|- ~assis @leo >cam', mamie_m='gobelet|repos /smile +frites|- ~assis @mamie >hero')
P('E', 214, pres('mamie_m', 1.55, 4, v=.14, lens=32), hero=None, mamie_m='bras_haut|repos /smile +-|- ~assis @mamie >(5,-1,1.6)')
P('D', 215, va((.0, -2.45, 1.68), (.0, -2.25, 1.67), (.0, .8, 1.40), 26), mamie_p=None, hero_a='repos|repos /laugh ~assis @leo >karim', mamie_c='index_haut|repos /laugh ~assis @mamie_s >karim', karim='bras_haut|bras_haut /grin @n1 >mamie_c')
P('D', '215:Le#1-0.1', va((.25, -2.3, 1.68), (.15, -2.05, 1.67), (.0, .8, 1.42), 27), karim=None, hero_a='repos|repos /grin ~assis @leo >maman', mamie_c='repos|repos /laugh ~assis @mamie_s >maman', maman='coeur|repos /laugh @n2 >mamie_c')
P('D', '216-0.05', pres('mamie_c', 1.55, -8, v=.18, lens=32), hero_a=None, maman=None, mamie_c='clap_a|clap_b /laugh ~assis @mamie_s >cam')
P('D', "216:C'est-0.1", pres('hero_a', 1.35, 12, v=.02, lens=34), mamie_c=None, hero_a='repos|coeur /laugh ~assis @leo >(.9,.6,1.4)')


def nuit(s, f):
    p = cuisine(s, f, 'adulte', heure='nuit', ampoule=False, couvert=False, chaud=False, cartons=2, nu=True, gateau=False); lampe(s, f, (-.4, -1.4, 2.3), 24, 1.4); lampe(s, f, (.5, .1, .9), 5, .35, '#ffd890'); return {**p, 'q': (.10, -.95, 0), 'prise': (1.6, -1.0, .5), 'susp': (0, .5, 2.1)}


f.decor('F', nuit, cast={'hero': dict(noir=True)})
P('F', '216:et-0.1', va((-.9, -2.7, 1.35), (-.75, -2.5, 1.30), (.15, -.3, 1.10), 26), hero_a=None, hero='tend|gobelet /stern +tournevis|lampe_t ~accroupi @q >prise ; [216:ampoule] tend|gobelet /tired >susp')


# ---------------------------------------------------------------- G : le samedi, la cuisine vide
def vide(s, f):
    import objets as O
    p = cuisine(s, f, 'adulte', heure='jour', couvert=False, chaud=False, cartons=3, nu=True, gateau=False, vide=True); O.miettes((.42, 2.80, 1.185)); p['apres'] = lambda: nombres(f, [('mamie', [('217', '2')], CHI, dict(taille=.9))]); return {k: v for k, v in {**p, 'mi': (.42, 2.80, 1.20), 'pd': (-1.55, .55, 0), 'cond': (-2.55, .3, 1.7), 'fm': (.15, 2.10, 0), 'fv': (.1, 3.0, 1.75)}.items() if isinstance(v, tuple) or callable(v)}


f.decor('G', vide)
P('G', 217, va((2.3, -2.5, 1.72), (1.9, -2.45, 1.72), (-1.0, .9, 1.05), 22))
P('G', '217:quinze-0.1', va((-2.4, 2.3, 1.68), (-2.3, 2.1, 1.68), (.4, -2.4, .95), 23))
P('G', '217:et-0.1', va((-.7, -.5, 1.50), (-.95, -.35, 1.45), (-2.55, .35, 1.05), 29))
P('G', 218, objet('mi', .85, -14, 22, lens=36, av=.12))
P('G', 219, pres('mamie', 1.55, 40, v=.10, lens=32), mamie='oreille|repos /triste @pd >cond')
P('G', 220, va((.3, -.6, 1.62), (.25, -.2, 1.62), (.15, 2.4, 1.62), 28), mamie='repos|repos /triste @fm >dos')


def soir(s, f):
    p = lieu(s, f, 'dehors', heure='soir', fen=80); p['apres'] = lambda: nombres(f, [('mamie_f', [('221', '1')], CHI, dict(taille=1.15, pulse=[('221:Il', '222')]))]); return {**p, 'tete': (-2.46, .62, 2.25)}


f.decor('H', soir)
P('H', 221, pres('hero', 1.40, 170, v=.03, lens=33), hero='repos|repos /sad @portail_d >tete')
P('H', '221:Il-0.1', va((-1.0, -2.8, 1.85), (-1.3, -2.2, 1.92), (-2.35, .3, 2.05), 34), hero=None, mamie_f='repos|salut /smile @fen_m >cam')
f.jouer()
