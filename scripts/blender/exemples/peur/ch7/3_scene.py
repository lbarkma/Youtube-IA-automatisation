# Chapitre 7 (scènes 28 à 31) : la guêpe, les enveloppes rendues, chez Rose, et le même premier plan qu'au début. Voir scripts/blender/mise_en_scene.py.
import json, math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent)]
import commun as CO
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan; f.groupe('foule', CO.FOULE); PHOTO = str(ICI.parent / 'images/photo_didier.png')
JOIE = ['pouce /smile', 'victoire /laugh', 'joues /content', 'mains_hanches /smile', 'coeur /content', 'deux_pouces /grin']
CIEL = ['visiere /shock', 'pointe /shock', 'mains_bouche /laugh', 'repos /shock']


# ---- 28 : la guêpe était encore dans le camion
PAPA = (-8.7, 4.9, 0)
ANNEAU = [(PAPA[0] + r * math.sin(a), PAPA[1] - r * math.cos(a), 0) for r, n, d in ((2.0, 7, .15), (3.0, 11, 0), (4.0, 14, .1)) for a in [math.radians(28 + 240 * (i + d) / n) for i in range(n)]]; ANNEAU = [q for q in ANNEAU if q[1] > 1.7 and q[1] < 7.6 and q[0] > -13.4 and math.hypot(q[0] + 7.4, q[1] - 3.4) > .7][:20]
ANNEAU += [(-6.6 + 1.05 * (i % 6), -3.2 - .85 * (i // 6), 0) for i in range(36 - len(ANNEAU))]


def soiree(s, f):
    import objets as O, effets_toi as FX
    p, v, r, c = CO.apres_coup(s, f, '19:10', 75); g = O.guepe((-8.7, -1.5, 2.2), 2.4); O.montrer(g, f, ('272:petite-0.2', 'E276+0.4')); O.ailes(g, f, '272', 'E276'); x, y, z = PAPA; pom = (x + .16, y - .20, 1.02)
    O.bouger(g, f, [('272:petite-0.2', (-8.75, -1.35, 2.3)), ('272:jaune', (-8.45, -2.1, 2.15)), ('272:noire', (-8.2, -1.9, 1.9)), ('272:sort', (-8.1, -.2, 1.7)), ('E272-0.1', pom), ('273', pom), ('273:LÀ', (x + .5, y - .5, 1.7)), ('274', (x + 1.2, y - .4, 2.6)), ('275', (-10.4, -.7, 5.2)), ('276', (-10.5, -.5, 5.6)), ('E276', (-10.9, -.5, 5.35))]); O.bouger(g, f, [('272', (0, 0, 0)), ('E276', (0, 0, 40))], quoi='rotation_euler')
    FX.trainee(s.sc, f.fps, f.t('273:SUIVI'), (x, y - .1, 0), (x - 3.2, y - 2.6, 0), .5, 1.5, 11, ('#ff8a2a', '#ffb02e', '#ffffff', '#ff8a2a')); [FX.poussiere(s.sc, f.fps, f.t('273:SUIVI') + .08 * i, (x - .3 * i, y - .25 * i, .15), 10, .15, .8, graine=i) for i in range(4)]
    q = O.boule('pp_seul', (0, 0, 0), .10, O.uni('#ff8a2a', .85, 0, .2), seg=20); O.montrer(q, f, ('273:SUIVI', '274')); O.saute(q, f, [('273:SUIVI', (x - .1, y - .5, 1.5)), ('273:SUIVI+0.5', (x - .4, y - .8, .10)), ('273:SUIVI+0.8', (x - .65, y - 1.0, .10)), ('273:SUIVI+1.0', (x - .8, y - 1.1, .10))])
    return {**p, 'pompon': pom, 'porte_c': (-8.6, -1.5, 2.1), 'toit': (-11.6, -.2, 3.88), 'toit_v': (-11.6, -.2, 5.0)}


f.decor('A', soiree, places={'papa': PAPA, 'anneau': ANNEAU, 'march': (-7.25, 4.75, 0), 'tom_j': (-8.15, 4.62, 0), 'rose_a': (-6.9, 5.7, 0), 'tom_v': (-6.1, 5.2, 0), 'gend': (-5.2, 5.75, 0)}, cast={'hero_c': dict(casquette=True)})
P('A', 271, va((-11.0, 1.75, 2.3), (-10.7, 2.1, 2.2), (-8.6, 5.3, 1.15), 24, fstop=8), papa='hausse /nervous @papa >cam', foule=[x + ' @anneau >papa' for x in JOIE], sandrine='coeur|repos /laugh @(-10.0,5.3) >papa')
P('A', '271:marchand', duo('papa', 'marchand', 1.8, -12, lens=32, v=-.10), marchand='gobelet|gobelet /grin +melon|melon @march >papa', papa='repos|coeur /shock @papa >marchand', foule=None, sandrine=None)
P('A', '271:Tom', va((-9.0, 2.6, 1.05), (-8.9, 2.85, 1.05), (-8.25, 4.85, 1.15), 30), tom='tend|repos /laugh @tom_j >papa', papa=None, marchand=None)
P('A', '271:goût', pres('papa', 1.3, 8, lens=35, v=-.08), papa='menton|repos /think @papa >cam', tom=None)
P('A', 272, va((-6.0, -4.2, 1.6), (-6.4, -3.8, 1.7), (-8.7, -1.0, 2.0), 30, fstop=8), papa=None)
P('A', '272:jaune-0.1', va((-7.1, -4.0, 2.1), (-7.0, -3.6, 2.1), (-8.35, -1.9, 2.05), 40, fstop=5), papa=None)
P('A', '272:sort+0.25', objet('pompon', 1.0, 6, 8, lens=40, av=.2), papa='repos /content @papa >cam')
P('A', 273, pres('papa', 1.35, 4, lens=35, v=-.06), papa='victoire /shock ~choc @papa >cam', secousse=[0, .5, 12])
P('A', '273:SUIVI', va((-8.3, 1.6, 1.5), (-8.3, 1.75, 1.5), (-9.5, 4.5, 1.1), 26), papa=None)
P('A', 274, pres('rose', 1.35, 4, lens=35), rose='visiere|repos /think @rose_a >gg ; [274:passe] visiere|repos /suspicious >dd ; [274:vois] hausse /neutral >cam')
P('A', 275, pres('tom', 1.35, 8, lens=34), tom='visiere|repos /think @tom_v >cam', rose=None)
P('A', '275:toit', va((-5.0, -4.6, 1.7), (-5.2, -4.4, 1.75), (-11.0, -.4, 4.3), 32, fstop=9), papa='victoire /scared @toit >g', tom=None)
P('A', '275:guêpe-0.3', pres('tom', 1.15, -6, lens=36), tom='index_haut|repos /content @tom_v >cam', papa=None)
P('A', 276, duo('rose', 'gendarme', 1.75, 0, lens=32, v=-.05), rose='mains_hanches /suspicious @rose_a >gendarme', gendarme='hausse /nervous @(-5.9,5.75) >rose', tom=None)
P('A', '276:peur', va((-11.0, -6.4, 3.0), (-11.3, -5.8, 3.4), (-11.6, -.2, 5.0), 30, fstop=9), papa='bras_haut|bras_haut /cry_open ~danse @toit >cam', rose=None, gendarme=None)


# ---- 29 : ce que le maire a avoué (souvenir), puis la dernière tournée
def bureau(s, f):
    import decor_village as DV, decor_village_interieurs as VI, objets as O
    p = VI.mairie(s.sc, True); VI.lumiere(s.sc, 'soir'); O.boite('pl_g', (-.62, .60, .816), (.62, .64, 1.04), O.uni('#2f4486', .5), .01); from decor_hall_gare import image
    image('pl_i', DV.affiche('gend_pl', [('GENDARMERIE', 110, 80)], 900, 170, '#2f4486', '#ffffff', '#ffffff'), 1.18, .20, (0, .594, .93), (O.R90, 0, 0), emit=.3); return p


def souvenir(s, f):
    import decor_village as DV, decor_village_rue as VR
    p = VR.feu(s.sc, f.fps, f.D, None); DV.lumiere(s.sc, 'nuit'); return p


def rue(s, f):
    import decor_village as DV, decor_village_rue as VR, decor_vehicules as VE, objets as O
    p = VR.rue(s.sc, portes=(78, 0)); DV.lumiere(s.sc, 'jour'); v = VE.velo((0, 0, 0), 90); v.o.scale = (1.22,) * 3; r = VE.remorque((0, 0, 0), 90, False, 'rem_velo'); r.o.scale = (.62,) * 3
    K = [('278-0.06', -17.5), ('278:nom-0.46', -11.0), ('278:nom', -10.0), ('279', -10.0), ('282-0.06', -14.0), ('283-0.06', -6.5)]; O.bouger(v.o, f, [(t, (.4, y, 0)) for t, y in K], 'LINEAR'); O.bouger(r.o, f, [(t, (.4, y - 2.28, 0)) for t, y in K], 'LINEAR'); O.montrer(r.o, f, ('278', '279')); av = O.noms(); g = O.np.random.default_rng(5)
    for i in range(46): n = ('env_rose', 'env_sandrine', 'env_gaston', 'pour_lui')[i % 4]; k = i / 46; O.dessin('ch', (g.uniform(-1.05, .9), g.uniform(-.55, .55), .72 + .42 * k), .52, (g.uniform(4, 26), g.uniform(-10, 10), 90 + g.uniform(-22, 22)), n, fonce=.95)
    c = O.groupe('charge', av); c.parent = r.o
    sa = O.sacoche((-2.95, -8.42, .10), 0, 0); sa.scale = (1.55,) * 3; O.montrer(sa, f, ('279', '280'))
    js = f'{s.tmp}/betes.json'; json.dump({'fps': 24, 'duree': f.D, 'marge': 250, 'animaux': [
        {'nom': 'brutus', 'pose': [[0, 'mort'], [f.t('280:lève') - .15, 'assis']], 'expr': [[0, 'juge'], [f.t('280:mord') - .05, 'mord']], 'queue': [[0, 0], [f.t('280:mord'), 3]], 'oeil': [[f.t('280:voit') - .1, 1]], 'regard': [[0, 1]], 'couleurs': {'poil': '#7a7f98', 'tache': '#4a4f68', 'clair': '#e8ecf8'}},
        {'nom': 'chat', 'espece': 'chat', 'expr': [[0, 'rond'], [f.t('279:chat') + .5, 'juge']], 'queue': [[0, .5]], 'regard': [[0, 0], [f.t('279:chat') + .3, 1]], 'couleurs': {'poil': '#f2a04a', 'tache': '#c86a1e'}}]}, open(js, 'w'))
    s.animaux(js, {'brutus': (-6.4, -1.2, .10), 'chat': (-2.95, -8.42, .56)}); T = lambda a, b: (f.t(a) - f.av, f.t(b) - f.av); b, ch = s.co('brutus'), s.co('chat'); b.scale = (1.9,) * 3; ch.scale = (.60,) * 3; s.visible('brutus', [T('280', '281'), T('282', '283')]); s.visible('chat', [T('279:chat', '280')]); [setattr(o, 'hide_render', True) for o in ch.children]; [o.animation_data_clear() for o in ch.children]
    O.bouger(ch, f, [('279:chat', (-2.95, -8.42, -.10)), ('279:chat+0.12', (-2.95, -8.42, -.10)), ('279:chat+0.4', (-2.95, -8.42, .50))])
    def apres():
        for t0, t1, fn in (('280', '280:mord-0.12', lambda t: (-6.4, -1.2, .10)), ('280:mord-0.12', '281', lambda t: (-5.02, -1.30, .02)), ('282-0.06', '283', lambda t: (.55, -14.0 + 7.5 * (t - f.t('282') + .06) / (f.t('283') - f.t('282')) - .98, .30 + .06 * abs(math.sin(t * 9))))):
            for i in range(int(f.t(t0) * 24) + 1, int(f.t(t1) * 24) + 1): b.location = fn((i - 1) / 24); b.keyframe_insert('location', frame=i)
    return {**p, 'apres': apres, 'chat_v': (-2.95, -8.42, .72), 'chien_v': (-6.3, -1.2, 1.25), 'mollet': (-4.75, -1.3, .55)}


def chez_maman(s, f):
    import decor_appart as AP, objets as O
    p = AP.appart(s.sc, None, False, O.vue_ville()); AP.lumiere(s.sc); O.pile_linge((-1.02, 1.30, .765), 7); O.pile_linge((.62, 1.36, .765), 4, 3); return {'table_m': p['table'][1], 'dev': (-.32, 2.12, 0)}


f.decor('B', bureau, cast={'vasseur': dict(echarpe=False)})
f.decor('C', souvenir, places={'v0': (4.6, 1.2, 0), 'v1': (.95, 1.7, 0), 'pres_s': (-1.05, 1.35, 0), 'poignee': (.48, 3.92, 1.02)}, cast={'papa_j': dict(jeune=True), 'vasseur_j': dict(jeune=True), 'sandrine_j': dict(jeune=True)})
f.decor('D', rue, places={'porte_h': (-4.35, -8.0, .10), 'toi_p': (-2.35, -8.0, .10), 'sel0': (.4, -17.65, 1.12), 'sel1': (.4, -11.15, 1.12), 'sel2': (.4, -14.15, 1.12), 'sel3': (.4, -6.65, 1.12), 'chien_toi': (-4.35, -1.35, .10), 'port_r': (-3.0, -9.0, .10)}, cast={'hero_c': dict(casquette=True, sacoche=False)})
f.decor('E', chez_maman)
P('B', 277, va((-1.9, -2.5, 1.8), (-1.6, -2.1, 1.75), (.25, 1.0, 1.2), 28), gendarme='gobelet|index_haut /stern +calepin| ~assis @maire >vasseur', vasseur='repos /triste @(.75,-.1) >gendarme')
P('C', '277:Il-0.1', va((2.2, -3.4, 1.6), (2.0, -3.0, 1.6), (3.4, 1.4, 1.35), 28), vasseur_j='gobelet|tend /sly +caisse_bal| @v0->(2.7,.6) >g')
P('C', '277:feu-0.3', va((1.6, -.2, 1.6), (1.8, .1, 1.6), (2.8, 4.0, 1.7), 30), vasseur_j=None)
P('C', '277:fermé-0.3', va((-.3, -.3, 1.55), (-.1, .1, 1.5), (.75, 3.4, 1.35), 28), vasseur_j='tend|repos /nervous @v1 >(.4,5,1.2)')
P('C', '277:Sandrine-0.5', pres('sandrine_j', 1.5, 10, lens=34), sandrine_j='mains_bouche /scared @(-.1,2.9) >cam', vasseur_j=None)
P('B', '277:rangeait', pres('vasseur', 1.35, 10, lens=35), vasseur='frotte /sad @(.75,-.1) >cam', gendarme=None)
P('C', '277:quand', va((-2.6, -2.2, 1.6), (-2.4, -1.9, 1.55), (-.9, 1.4, 1.35), 30), papa_j='supplie /pained @pres_s >sandrine_j', sandrine_j='coeur /tired @(-.15,1.55) >papa_j')
P('C', '277:coupable-0.6', pres('vasseur_j', 1.3, -8, lens=35), vasseur_j='pointe|repos /sly @(1.4,1.2) >g', papa_j=None, sandrine_j=None)
P('D', 278, va((2.4, -10.2, 1.9), (2.2, -8.6, 1.9), (.4, -14.6, 1.5), 28, vise2=(.4, -11.8, 1.5)), hero_c='gobelet|gobelet /smile ~assis @sel0->sel1 >cam')
P('D', '278:nom-0.4', va((1.7, -13.9, 2.1), (1.5, -13.5, 2.05), (.4, -12.3, .75), 34, fstop=8), hero_c=None)
P('D', '278:reconnu-0.5', duo('hero_c', 'h13', 2.2, 10, lens=32, v=.06), hero_c='repos|tend /smile +|env_gaston ~droit @toi_p >h13', h13='mains_bouche /shock @(-3.75,-8.05,.10) >hero_c')
P('D', 279, duo('hero_c', 'h22', 2.1, 8, lens=31, v=.06), hero_c='repos|salut /smile @toi_p >h22', h22='victoire /laugh @(-3.75,-8.05,.10) >hero_c', h13=None)
P('D', '279:entrer-0.3', pres('h22', 1.5, 14, lens=34, v=.06), h22='tend|repos /smile @(-3.72,-8.05,.10) >cam', hero_c=None)
P('D', '279:chat-0.1', objet('chat_v', 1.5, 16, 12, lens=40, av=.15), h22=None)
P('D', 280, va((-3.0, -4.4, 1.5), (-3.3, -4.1, 1.45), (-5.6, -1.2, .95), 28), hero_c='repos /nervous @chien_toi >(-6.3,-1.2,.5)', h22=None)
P('D', '280:réfléchit-0.4', objet('chien_v', 2.1, -4, 4, lens=38, av=.12), hero_c=None)
P('D', '280:mord-0.12', va((-3.9, -4.0, 1.05), (-4.1, -3.7, 1.0), (-4.75, -1.3, 1.15), 25), hero_c='victoire /shock ~choc @chien_toi >cam', secousse=[.05, .4, 10])
P('D', '280:Tu+0.35', pres('hero_c', 1.35, 8, lens=35, v=.06), hero_c='victoire /laugh ~droit >cam')
P('E', 281, pres('maman', 1.5, 6, lens=34, v=-.10), maman='appel|gobelet /neutral +phone|linge @dev >cam')
P('D', 282, va((4.0, -14.2, 1.5), (4.0, -6.8, 1.45), (.4, -14.2, 1.38), 28, vise2=(.4, -6.8, 1.38), fstop=8), hero_c='appel|gobelet /grin +phone| ~assis @sel2->sel3 >cam')
P('E', 283, pres('maman', 1.35, -8, lens=35, v=-.06), maman='appel|index_haut /smug +phone| @dev >cam ; [E283-0.35] repos|index_haut /content +-')


# ---- 30 : la dernière maison
T_, R_ = (.98, .72, .48), (-.98, .72, .48)


def cuisine(s, f):
    import decor_village_interieurs as VI, objets as O
    p = VI.cuisine(s.sc, True, PHOTO, False); VI.lumiere(s.sc, 'jour'); q = O.uni('#ff8a2a', .85, 0, .15); g = O.np.random.default_rng(3); av = O.noms(); [O.boule('pp', tuple(.055 * v for v in g.normal(0, .62, 3)), .042, q, seg=12) for _ in range(34)]; O.boule('pp0', (0, 0, 0), .075, q, seg=18); O.tuyau('pp_f', [(0, 0, .06), (-.02, 0, .16), (-.04, 0, .24)], .008, q, 6); O.groupe('pompon', av, (-2.86, .62, 1.98)); return {**p, 'photo_v': (-2.95, .38, 1.76)}


def boulangerie(s, f):
    import decor_village_interieurs as VI, objets as O
    p = VI.boulangerie(s.sc, True); VI.lumiere(s.sc, 'jour'); fo = p.pop('four'); d = O.diable((-2.73, .05, 0), 0)
    for o, z, b in ((fo, .05, (0, 0)), (d, 0, (-2.73, .05))): x0 = b[0]; O.bouger(o, f, [('287', (x0 + 1.6, b[1] - .5, z)), ('287:trois', (x0 + .55, b[1] - .15, z)), ('289', (x0 + .1, b[1], z))])
    return p


f.decor('F', cuisine, places={'t': T_, 'r': R_, 'porte_i': (0, -1.9, 0), 'rose_o': (-.35, -.9, 0), 'verse': (-.15, 1.62, 0)}, cast={'rose': dict(chaud=True), 'rose_b': dict(chaud=True, buee=True), 'hero_c': dict(casquette=True, sacoche=False)})
f.decor('G', boulangerie, places={'pousse': (.05, -.55, 0), 'pousse2': (-.92, -.58, 0), 'san': (.95, .55, 0), 'four_p': (-2.2, 0, 1.3)})
P('F', 284, va((1.8, -2.3, 1.7), (1.5, -2.1, 1.65), (-.2, .4, 1.3), 27), hero_c='salut|repos /smile @(.75,-.75) >rose_b', rose_b='joues /content @rose_o >hero_c')
P('F', '284:lunettes-0.2', pres('rose_b', 1.2, -8, lens=36), rose_b='repos /smile @rose_o >cam', hero_c=None)
P('F', '284:fait', va((-1.1, -.4, 1.4), (-.8, 0, 1.3), (.35, 2.6, 1.05), 30), rose_b=None)
P('F', 285, va((-.6, -.9, 1.7), (-.9, -.6, 1.7), (-2.95, .38, 1.76), 30), rose=None)
P('F', '285:pompon-0.5', objet('photo_v', .95, 82, 2, lens=38, av=.10))
P('F', 286, va((.4, -2.0, 1.55), (.3, -1.7, 1.5), (0, .75, 1.2), 29), rose='tend|gobelet /smile +|theiere ~assis @r >hero_c', hero_c='gobelet|repos /content +tasse| ~assis @t >rose')
P('F', '286:votre', pres('rose', 1.3, 18, lens=35), rose='menton|repos /smile +- >hero_c', hero_c=None)
P('F', 287, pres('hero_c', 1.35, -16, lens=35), hero_c='gobelet|repos /smile +tasse| ~assis @t >rose', rose=None)
P('G', '287:remet-0.2', va((1.9, -3.0, 1.7), (1.6, -2.8, 1.65), (-1.0, .1, 1.25), 27, fstop=8), papa='tend|tend /pained ~penche @pousse->pousse2 >g', sandrine='coeur|repos /laugh @san >papa')
P('G', '287:trois', pres('papa', 1.35, 20, lens=34, v=-.08), papa='supplie /nervous ~droit @pousse2 >four_p', sandrine=None)
P('F', 288, pres('rose', 1.2, 12, lens=36), rose='joues /content ~assis @r >cam', hero_c=None)
P('F', 289, pres('hero_c', 1.35, -10, lens=35), hero_c='gobelet|index_haut /neutral +tasse| ~assis @t >cam', rose=None)
P('G', '289:four-0.15', duo(['papa', 'four_p'], None, 2.0, 12, lens=30, v=-.05), papa='tend|coeur /sad @pousse2 >(-3.2,-.9,1.2)')


# ---- 31 : la place, exactement comme au début
TOI, DOS = (.2, -.6, 0), (1.86, .30, 0); ARC, PAQ = CO.arc(TOI, 36), CO.paquets(36)


def place(s, f):
    import decor_village as DV, objets as O, effets_toi as FX
    p = CO.place(s.sc, 'jour', ((0, '8:00'),), f.fps); DV.lumiere(s.sc, 'jour'); c = '291:cognes'; p['lampe'].etat([(0, 0), (f.t('293:mal') + .15, 1)], f.fps)
    FX.choc(s.sc, f.fps, f.t(c) + .05, (2.10, .40, 1.75), r=.20, vers=(-.4, -1, .1)); O.bouger(p['lampe'].verre, f, [(.01, (0, 0, 0)), (c + '+0.05', (0, 0, 0)), (c + '+0.12', (2.4, 0, 0)), (c + '+0.24', (-1.8, 0, 0)), (c + '+0.36', (1.0, 0, 0)), (c + '+0.5', (0, 0, 0))], quoi='rotation_euler')
    return {**p, 'verre': (2.3, .6, 3.5), 'lampe': (2.3, .6, 1.8)}


f.decor('H', place, places=dict(toi=TOI, dos=DOS, lampe=(2.3, .6, 1.8), arc=ARC, paquets=PAQ, bus=(-9.0, 1.0, 0), bus1=(-7.0, -.2, 0), derriere=(6.6, 3.34, 0)), cast={'hero': dict(sacoche=False)})
P('H', 290, va((-5.4, -3.6, 1.9), (-5.8, -3.1, 1.8), (-9.2, 1.2, 1.5), 27), hero='repos /smile @bus->bus1 >cam', foule=['pointe|repos /smile @paquets >voisin', 'mains_hanches /laugh @paquets >voisin', 'repos|index_haut /talk @paquets >voisin', 'bras_croises /content @paquets >voisin'])
P('H', '290:quarante-0.2', va((.2, -3.9, 2.3), (.2, -3.3, 2.1), (.2, 2.6, 1.3), 24, fstop=8), foule=['repos /neutral @arc >hero', 'repos /think @arc >hero'], hero='repos /nervous @toi >dos')
P('H', '290:Comme', pres('hero', 1.75, 12, lens=33), hero='repos /nervous @toi >d ; [290:lundi] repos /shock >cam')
P('H', 291, va((.35, -5.6, 1.35), (.25, -4.2, 1.55), (.2, 1.0, 1.45), 26), hero='coucou /nervous @toi >cam', foule=['repos /neutral @arc >hero', 'repos /think @arc >hero'])
P('H', '291:recules', va((-1.6, -3.4, 1.6), (-.8, -3.2, 1.6), (1.1, -.1, 1.35), 30), hero='paume /nervous @toi->dos >g')
P('H', '291:cognes', va((-.1, -2.5, 1.7), (.0, -2.3, 1.7), (2.05, .4, 1.6), 33), hero='victoire /shock ~choc @dos >cam', secousse=[.08, .35, 12])
P('H', 292, duo(['hero', 'lampe'], None, 1.75, -30, lens=34, v=.05), hero='repos|coeur /sad ~droit @dos >lampe')
P('H', 293, pres('marchand', 1.6, 6, lens=34), marchand='coucou /laugh @derriere >cam', hero=None)
P('H', '293:mal', objet('verre', 1.9, -12, -14, lens=38, av=.15), marchand=None)
P('H', '293:mal+0.45', va((.35, -5.6, 1.35), (.25, -4.2, 1.55), (.2, 1.0, 1.45), 26), hero='coucou /smile @toi >cam', foule=['coucou /smile @arc >cam', 'coucou /laugh @arc >cam', 'victoire /grin @arc >cam'])
f.jouer()
