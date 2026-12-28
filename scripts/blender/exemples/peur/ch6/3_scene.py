# Chapitre 6 (scènes 23 à 27) : dimanche soir sur la place, le sac, la fuite, la pluie d'enveloppes, Papa. Voir scripts/blender/mise_en_scene.py.
import math, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent)]
import commun as CO
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan; KV = 1.32; f.groupe('foule', CO.FOULE[:34])

AUTO, REM = (2.8, 4.7, 0), (8.12, 4.7, 0)          # la voiture du maire, sa remorque attelée derrière elle (elle regarde vers l'ouest)
M, T, TABLE = (4.7, 1.6, 0), (3.05, 1.35, 0), (6.05, 1.75, 0)
NOMS = {'rose': (7.2, 1.0, 0), 'sandrine': (7.9, -.2, 0), 'tom': (7.1, -.6, 0), 'ines': (1.35, 2.15, 0), 'marchand': (.55, .85, 0), 'coiffeur': (-.55, 2.6, 0), 'gendarme': (8.6, .8, 0)}


def spirale(n=34, pas=.98):
    """La file d'attente : elle part du maire et s'enroule autour de la fontaine."""
    L, a, r = [(3.3, 1.5), (2.45, 1.75), (1.55, 1.75), (.70, 1.60)], math.radians(4), 4.15
    while len(L) < n:
        x, y = -3.6 + r * math.cos(a), 1.4 + r * math.sin(a); a -= pas / r; r = max(2.45, r - .030)
        if all(math.hypot(x - q, y - w) > d for q, w, d in ((2.3, .6, .7), (-7.4, 3.4, .8), (-6.9, -2.6, 1.0))): L.append((x, y))
    return [(x, y, 0) for x, y in L]


def flancs(n=34, graine=6):
    """La foule de chaque côté du maire et du héros, jamais devant la caméra (sud) ni devant la voiture (nord)."""
    import random
    g = random.Random(graine); L = []; pris = [(x, y) for x, y, _ in NOMS.values()]; k = 0
    while len(L) < n:
        k += 1; e = .86 if k < 9000 else .70; x, y = g.uniform(-5.6, 11.6), g.uniform(-3.8, 3.1)
        if (.2 < x < 7.0 and y < 2.9) or (x > -1.2 and x < 7.0 and y > 2.0) or math.hypot(x + 3.6, y - 1.4) < 2.15 or math.hypot(x - 9.2, y + 1.6) < .7 or math.hypot(x - 11.6, y + 2.4) < 1.1 or any(math.hypot(x - a, y - b) < e for a, b in pris + [q[:2] for q in L]): continue
        L.append((x, y, 0))
    return L


CENTRE = [(x * .30 + 1.6 + (.9 if x > 3.5 else -.9), y * .55 - 1.6, 0) for x, y, _ in flancs()]   # avant qu'elle s'écarte


def base(s, heure, h): return CO.place_vide(s, f, heure, h)


def attelage(s, p, phares=True):
    return CO.attelage()


def echappement(s, a, b):
    import effets_toi as FX
    FX.fumee(s.sc, f.fps, [(f.t(a), f.t(b))], (5.75, 3.95, .42), 6, .5, .10, '#d8d4e4', 2, .4)


def queue(s, f):
    import objets as O
    p = base(s, 'soir', '18:00'); attelage(s, p); O.table_pliante(TABLE); O.sac_ouvert((TABLE[0], TABLE[1], .745), 0, 14); echappement(s, '221', 'E223+0.4')
    for i, t in enumerate(('222:remplit-0.2', '222:grand', '222:sport-0.2')): e = O.dessin('chute', (0, 0, 0), .30, (70, 0, 20 * i - 20), fonce=.9); O.montrer(e, f, (t, '222:Derrière')); O.saute(e, f, [(t, (TABLE[0] - .1 + .1 * i, TABLE[1] - .05, 2.0)), (t + '+0.5' if '+' not in t and '-' not in t else f.t(t) - f.av + .5, (TABLE[0] - .1 + .1 * i, TABLE[1], 1.12))], tour=(120, 60, 0))
    return {**p, 'sac_v': (TABLE[0], TABLE[1], 1.12), 'remorque_v': (8.1, 4.7, 1.2)}


def nuit(s, f):
    import objets as O, effets_toi as FX
    p = base(s, 'nuit', '18:20'); attelage(s, p); O.table_pliante(TABLE); b = O.sac_ouvert((TABLE[0], TABLE[1], .745), 0, 16); O.montrer(b, f, ('224', '233')); echappement(s, '224', 'E240+0.4')
    [O.cageot((.55 + dx, 1.45 + dy, z), c, k, 11, i) for i, (dx, dy, z, c, k) in enumerate(((-.55, .05, 0, 6, '#ff8a2a'), (.10, .10, 0, -8, '#5ab04a'), (-.25, .08, .24, 12, '#e8402e')))]
    p['lampe'].etat([(0, 1), (f.t("227:s'éteint") + .35, 0)], f.fps, .95); c = '225:épaule'
    FX.choc(s.sc, f.fps, f.t(c) + .05, (2.10, .40, 1.75), r=.20, vers=(-.4, -1, .1)); O.bouger(p['lampe'].verre, f, [(0.0, (0, 0, 0)), (c + '+0.05', (0, 0, 0)), (c + '+0.12', (2.4, 0, 0)), (c + '+0.24', (-1.8, 0, 0)), (c + '+0.36', (1.0, 0, 0)), (c + '+0.5', (0, 0, 0))], quoi='rotation_euler')
    def apres(): CO.bascule(s, f, 'marchand', [('228:lampadaire+0.55', 'E228+0.4', (.35, 1.0, .52), 82)])
    return {**p, 'apres': apres, 'sac_v': (TABLE[0], TABLE[1], 1.12), 'remorque_v': (8.1, 4.7, 1.25), 'auto_v': (2.8, 4.0, 1.0), 'verre': (2.3, .6, 3.5), 'lampe_v': (2.3, .6, 1.9)}


f.decor('A', queue, places={'file': spirale(), 'maire': M, 'cote': (3.75, 1.5, 0), 's_file': (-.2, -2.0, 0), 't_file': (.75, -2.15, 0), 'auto_v': (3.2, 4.4, 1.1)})
f.decor('B', nuit, places={**NOMS, 'maire': M, 'toi': T, 'loin': (1.35, -6.4, 0), 'mi': (1.45, -2.3, 0), 'dos': (1.86, .30, 0), 'flancs': flancs(), 'centre': CENTRE, 'rose_p': (4.15, 1.15, 0), 'cageots': (.35, 1.45, .3)}, cast={'hero_c': dict(casquette=True)})

# ---- 23 : toute la ville fait la queue
P('A', 221, va((3.6, -8.0, 7.6), (2.8, -7.6, 7.0), (-.2, 1.6, .5), 22, fstop=11), foule=[x + ' @file >g' for x in ('tend|repos /sad +pour_lui|', 'repos|tend /scared +|pour_lui', 'coeur|repos /nervous +pour_lui|', 'repos|porte /tired +|pour_lui')], vasseur='paume|repos /smile @maire >g')
P('A', '221:toute', va((-1.9, -4.9, 1.5), (-1.0, -4.9, 1.5), (-1.4, -1.5, 1.4), 28))
P('A', '221:mille', duo('sandrine', 'tom', 1.7, 0, lens=33, v=-.10), sandrine='gobelet|gobelet /sad +liasse50| @s_file >d', tom='repos /scared @t_file >sandrine', foule=None)
P('A', 222, va((3.4, -2.6, 1.75), (3.8, -2.1, 1.7), (5.2, 1.7, 1.35), 30), vasseur='gobelet|tend /content @maire >d', sandrine=None, tom=None)
P('A', '222:remplit-0.2', objet('sac_v', 1.55, -14, 22, lens=36, av=.12))
P('A', '222:Derrière', va((8.0, -2.6, 2.4), (7.2, -2.7, 2.3), (5.2, 4.5, 1.0), 25, fstop=9), vasseur='gobelet|repos /content @maire >d')
P('A', '222:dernière', pres('vasseur', 1.45, 10, lens=34), vasseur='gobelet|index_haut /sly +pour_lui| @maire >cam')
P('A', 223, duo('rose', 'vasseur', 1.8, 0, lens=32, v=-.05), rose='tend|repos /sad @cote >vasseur', vasseur='tend|coeur /content +pour_lui| >rose')
P('A', '223:Je', pres('vasseur', 1.25, -8, lens=36), vasseur='gobelet|coeur /smug +pour_lui| >rose', rose=None)

# ---- 23 : tu arrives, et le lampadaire
PEUR = ['joues /shock', 'mains_bouche /scared', 'repos /scared', 'coeur /shock', 'supplie /scared']
P('B', 224, va((1.9, -3.4, .30), (1.9, -3.0, .34), (1.35, -6.2, .55), 32), hero='repos /neutral @loin->(1.4,-4.5) >cam')
P('B', '224:Tu', va((1.6, -1.0, 1.5), (1.6, -.2, 1.5), (1.42, -3.4, 1.35), 30), hero='repos /stern @(1.4,-4.5)->mi >cam')
P('B', '224:foule-0.3', va((1.5, -7.4, 4.6), (1.55, -6.6, 4.1), (2.6, 1.6, .8), 25, fstop=9), foule=[x + ' @centre=>flancs >hero' for x in PEUR], vasseur='repos /shock @maire >hero', hero='repos /stern @mi >dos')
P('B', 225, pres('hero', 1.5, -10, lens=34, av=.2), hero='repos /smug @mi >cam', foule=[x + ' @flancs >hero' for x in PEUR], vasseur=None)
P('B', '225:lampadaire', va((.5, -4.3, 1.5), (.7, -3.8, 1.5), (1.9, .1, 1.65), 29), hero='repos /stern @mi->dos >g')
P('B', '225:épaule-0.05', va((-.1, -2.5, 1.7), (.0, -2.3, 1.7), (2.05, .4, 1.6), 33), hero='victoire /shock ~choc @dos >cam', secousse=[.08, .35, 12], foule=None)
P('B', 226, pres('hero', 1.15, -8, lens=36, av=.15), hero='poing|poing /pained ~droit >lampe_v')
P('B', '226:premier', pres('ines', 1.4, 6, lens=35), ines='index_haut|repos /stern @ines >cam ; [226:secoue] paume /stern', foule=[x + ' @flancs >hero' for x in PEUR], hero=None)
P('B', 227, va((.7, -1.9, 1.35), (.9, -1.7, 1.3), (2.05, .5, 2.05), 30), hero='repos /stern @dos >verre', ines=None)
P('B', "227:L'ampoule", objet('verre', 1.9, -12, -14, lens=38, av=.15), hero=None)
P('B', "227:s'éteint", va((.4, -4.4, 1.5), (.5, -3.9, 1.5), (2.1, .6, 1.9), 28), hero='repos /stern @dos >cam')
P('B', 228, va((.5, -2.0, 1.45), (.45, -1.7, 1.4), (.45, 1.2, 1.15), 31), marchand='pointe /scared @marchand >lampe_v ; [228:lampadaire+0.4] victoire /dazed ~choc >cam', hero=None, secousse=[1.6, 1.8, 6])

# ---- 24 : « Cet argent, il est pour qui ? »
GUET = ['repos /nervous', 'bras_croises /think', 'coeur /scared', 'menton|repos /think', 'mains_bouche /nervous']
FL = lambda L, v='hero': [x + f' @flancs >{v}' for x in L]
P('B', 229, va((3.9, -3.5, 1.65), (3.9, -3.0, 1.6), (3.95, 1.6, 1.3), 28), hero='repos /stern @toi >sac_v', vasseur='repos|tend /shock @maire >hero', marchand=None, foule=FL(GUET))
P('B', '229:qui-0.35', pres('hero', 1.25, 14, lens=36), hero='index_haut|repos /stern >sac_v', vasseur=None)
P('B', 230, pres('vasseur', 1.4, -10, lens=34), vasseur='hausse /nervous @maire >hero', hero=None)
P('B', '230:père', pres('vasseur', 1.15, 6, lens=36), vasseur='paume /sly >cam')
P('B', 231, duo('hero', 'vasseur', 2.1, 0, lens=32, v=-.05), hero='repos /stern >vasseur ; [231:Donne] tend|repos /stern', vasseur='repos /nervous >hero')
P('B', 232, pres('vasseur', 1.2, 8, lens=36), vasseur='menton|repos /nervous >auto_v', hero=None)
P('B', '232:voiture-0.1', va((3.2, .4, 1.5), (3.2, .7, 1.5), (2.8, 4.7, .9), 28), vasseur=None)
P('B', '232:sac-0.1', objet('sac_v', 1.35, 0, 20, lens=38))
P('B', '232:Il', pres('vasseur', 1.05, -4, lens=37), vasseur='frotte /scared >hero')
P('B', '232:prévu', epaule('vasseur', 'hero', 1, lens=29, recul=1.1), hero='tend|repos /stern @toi >vasseur', vasseur='repos /nervous >hero')
P('B', 233, pres('vasseur', 1.45, 10, lens=34), vasseur='gobelet|gobelet /nervous +sac_sport| >hero', hero=None)
P('B', '233:poste', pres('vasseur', 1.2, -8, lens=36), vasseur='gobelet|index_haut /smug +sac_sport| >cam')
P('B', 234, pres('hero', 1.6, 0, lens=34), hero='gobelet|gobelet /neutral +casquette_facteur| >cam', vasseur=None)
P('B', '234:facteur+0.1', pres('hero_c', 1.2, 0, lens=36, av=.14), hero=None, hero_c='visiere|repos /stern @toi >cam')
P('B', 235, va((1.0, -6.0, 3.4), (1.4, -5.5, 3.2), (4.2, 1.6, .9), 25, fstop=9), hero_c='tend|repos /stern @toi >vasseur', vasseur='gobelet|gobelet /scared +sac_sport| >hero_c', foule=FL(GUET, 'vasseur'))
P('B', "235:S'il", duo('ines', 'coiffeur', 2.2, -6, lens=31), ines='bras_croises /suspicious >vasseur', coiffeur='menton|repos /think @coiffeur >vasseur', hero_c=None, vasseur=None, foule=None)
P('B', '235:comprendre', duo('rose', 'gendarme', 2.0, 8, lens=30, v=-.05), rose='mains_hanches /stern @rose >vasseur', gendarme='bras_croises /think @(8.3,1.25) >vasseur', ines=None, coiffeur=None)
P('B', '235:Alors', duo('hero_c', 'vasseur', 2.1, 0, lens=33, v=-.16), hero_c='tend|repos /stern >vasseur', vasseur='tend|repos /pained +sac_sport| >hero_c', rose=None, gendarme=None, foule=FL(GUET))
P('B', '235:donne', duo('hero_c', 'vasseur', 2.05, 6, lens=32, v=-.06), hero_c='tend|gobelet /content +|sac_sport', vasseur='repos /cry +-')
P('B', 236, pres('hero_c', 1.45, -12, lens=35), hero_c='gobelet|gobelet /neutral +|sac_sport >cam ; [236:tu] repos|gobelet /smile', vasseur=None)
P('B', '236:rends', duo('hero_c', 'rose', 1.65, 0, lens=33, v=-.10), hero_c='repos|tend /smile +|pour_lui >rose', rose='coeur|repos /shock @rose_p >hero_c')
P('B', 237, pres('hero_c', 1.25, -14, lens=36), hero_c='coeur|repos /smile >rose', rose=None)
P('B', '237:Rallumez', pres('rose', 1.2, 12, lens=36), rose='gobelet|gobelet /cry +pour_lui| >cam', hero_c=None)
P('B', 238, pres('hero_c', 1.35, 8, lens=35), hero_c='repos /neutral @toi >rose ; [238:maintenant] repos /stern >cam', rose=None)
P('B', '238:Les', va((2.4, -2.2, 1.6), (2.7, -1.8, 1.55), (4.0, 1.5, 1.35), 30), hero_c='repos|pointe /stern >vasseur', vasseur='repos /shock @maire >hero_c')
P('B', '238:Elles', epaule('vasseur', 'hero_c', 1, lens=30, recul=1.0), hero_c='hausse /stern')
P('B', 239, pres('vasseur', 1.35, -6, lens=35), vasseur='hausse /nervous >cam ; [239:À] supplie /scared', hero_c=None)
P('B', '239:Tous', pres('vasseur', 1.05, 8, lens=37, av=.15), vasseur='frotte /cry_open >cam')
P('B', 240, pres('hero_c', 1.4, 12, lens=35), hero_c='menton|repos /suspicious >cam', vasseur=None)
P('B', "240:dans", va((4.6, -.6, 1.6), (5.2, .2, 1.6), (8.1, 4.7, 1.2), 28), hero_c=None)


# ---- 25 : la fuite et la pluie d'enveloppes
V1, R1, CAM1, CAISSE, contenu = CO.V1, CO.R1, CO.CAM1, CO.CAISSE, CO.contenu     # où finissent la voiture, la remorque et le camion


def fuite(s, f):
    import bpy, decor_vehicules as VE, objets as O, effets_toi as FX
    p = base(s, 'nuit', '18:25'); p['lampe'].etat([(0, 0)], f.fps); v, r = attelage(s, p); c = VE.camion((-40, 0, 0), 0, phares=True); O.conducteur_echarpe(c); D, S = '241:démarre', '243:arrête'
    O.bouger(v.o, f, [(0.0, AUTO), (D, AUTO), ('E241', (.8, 4.7, 0)), ('242:énormes', (.4, 4.7, 0)), ('243', (.2, 4.7, 0)), (S, V1)]); k = lambda x: 2 * (AUTO[0] - x)
    VE.rouler(v, [(0, 0), (f.t(D), 0), (f.t('E241'), -3.4), (f.t('243') , -4.0), (f.t('243:freine'), -4.6), (f.t(S), -4.6)], f.fps)
    O.bouger(r.o, f, [(0.0, REM), (D, REM), ('E241', (6.12, 4.7, 0)), ('242:énormes', (5.72, 4.7, 0)), ('243', (5.52, 4.7, 0))]); O.verser(r, f, [('243', 5.52, 4.7, 0, 0, 0, 180), (S, 2.72, 4.7, 0, 0, 0, 180), ('243:elle', 2.2, 4.2, .7, -22, 26, 172), ('243:continue+0.35', 1.8, 3.0, 1.0, -58, 10, 160), ('244:renverse', R1[0], R1[1], 0, -92, 0, 168), ('244:renverse+0.15', R1[0], R1[1], .10, -88, 0, 168), ('244:renverse+0.3', R1[0], R1[1], 0, -92, 0, 168)])
    O.montrer(r.bache, f, (0.0, '243:continue')); O.bouger(c.o, f, [(0.0, (-46, 0, 0)), ('242', (-40, 0, 0)), ('242:trente', (-24, 0, 0)), ('243', (-17, 0, 0)), ('244', CAM1)], 'LINEAR'); VE.rouler(c, [(0, 0), (f.t('242'), 6), (f.t('243'), 29), (f.t('244'), 37)], f.fps)
    [FX.poussiere(s.sc, f.fps, f.t(t), q, 14, .22, .9, graine=i) for i, (t, q) in enumerate(((D, (3.9, 3.7, .2)), (D + '+0.25', (4.1, 3.7, .2)), ('243:freine', (1.0, 3.7, .2)), ('243:freine+0.3', (0, 3.7, .2)), ('243:forces', (-1.0, 3.7, .2)), ('244:renverse', (1.8, 1.8, .2)), ('244:renverse+0.1', (.6, 1.8, .2)), ('244:renverse+0.05', (2.9, 1.8, .2))))]
    contenu(s, f, '244:renverse+0.1'); O.neige(f, 900, (-7.5, -6.5, 10.5, 6.6), '244:renverse+0.1', f.t('E246') - f.t('244:renverse') + 2.0, 7.5, evite=((-3.6, 1.4, 1.8), (2.3, .6, .3)))
    def apres(): CO.a_bord(s, f, 'vasseur', v.o, (-.10, .40, .30), [('241:démarre-0.1', '244')])
    return {**p, 'apres': apres, 'pare_brise': (CAM1[0] + 1.25, -.52, 2.05), 'env_f': (5.35, -.75, .1), 'remorque_v': (8.1, 4.7, 1.25)}


ICI_S, TOM_S, ROSE_S = (5.35, -.45, 0), (6.35, -.70, 0), (3.95, .1, 0)
f.decor('C', fuite, places={'maire': M, 'toi': T, 'flancs': flancs(), 'portiere': (3.0, 3.1, 0), 'san': ICI_S, 'tom': TOM_S, 'rose_a': (5.0, -.6, 0), 'rose': ROSE_S, 'sorti': (-1.6, 2.9, 0), 'ciel': (1.5, 2, 9), 'ines': (4.3, -1.3, 0), 'camion_v': (-9, 0, 2.2)}, cast={'hero_c': dict(casquette=True)})
P('C', 241, va((5.2, -5.8, 2.4), (5.0, -5.3, 2.3), (5.2, 3.4, 1.0), 26, fstop=9), foule=[x + ' @flancs >remorque_v' for x in ('pointe /shock', 'repos /suspicious', 'menton|repos /think', 'mains_hanches /stern')], hero_c='repos|pointe /stern @toi >remorque_v', vasseur='repos /scared @maire >hero_c')
P('C', '241:Le#1', pres('vasseur', 1.3, 6, lens=35), vasseur='supplie /scared >cam', foule=None, hero_c=None)
P('C', '241:saute-0.2', va((3.5, -.9, 1.6), (3.6, -.5, 1.6), (3.7, 3.8, 1.2), 28), vasseur='poing|poing /scared @maire=>portiere >g')
P('C', '241:démarre', va((-1.6, 1.4, 1.1), (-1.9, 1.6, 1.1), (1.9, 4.7, .9), 30), vasseur='tend|tend /stern ~assis >cam', secousse=[.05, .8, 7])
P('C', 242, va((-10.7, -1.0, 1.55), (-11.0, -.9, 1.55), (-24, 0, 1.6), 30, fstop=9), secousse=[.6, 1.9, 5])
P('C', "242:C'est", va((-9.6, -1.5, .75), (-10.6, -1.45, .7), (-20, .1, 1.9), 26, fstop=9), secousse=[0, 2.4, 9])
P('C', '242:prend', va((-3.5, 3.2, 1.45), (-3.0, 3.35, 1.45), (.4, 4.7, 1.05), 32), vasseur='tend|tend /shock ~assis >cam')
P('C', 243, va((-4.4, 6.5, 1.5), (-5.3, 6.3, 1.45), (-.7, 4.7, 1.0), 29), vasseur='tend|tend /cry_open ~assis >cam', secousse=[.1, 1.2, 8])
P('C', '243:arrête-0.15', va((-.6, -4.4, 2.2), (-.5, -4.0, 2.1), (1.2, 4.2, 1.1), 26, fstop=9), secousse=[0, .3, 8])
P('C', '243:remorque', va((5.6, -1.7, 1.5), (5.4, -1.4, 1.45), (1.7, 3.9, 1.7), 26, fstop=8))
P('C', '244', va((-.1, -3.7, 1.3), (.0, -3.3, 1.3), (1.3, 2.6, 1.25), 28, fstop=8), secousse=[f.t('244:renverse') - f.t('244'), f.t('244:renverse') - f.t('244') + .4, 14])
P('C', '244:coup', va((1.6, -9.5, 9.5), (1.6, -8.2, 8.6), (1.6, 1.4, .3), 26, fstop=11), foule=[x + ' @flancs >ciel' for x in ('bras_haut /shock', 'victoire /shock', 'mains_bouche /shock', 'joues /shock')], hero_c='repos /shock @(5.0,1.7) >ciel', vasseur=None)
P('C', '244:enveloppes', va((3.9, -5.2, 1.4), (4.2, -4.6, 1.5), (5.2, .6, 2.0), 27, fstop=8), hero_c='bras_haut|bras_haut /shock @(5.0,1.7) >ciel', ines='bras_haut|bras_haut /laugh @ines >ciel')
P('C', 245, pres('tom', 1.6, 0, lens=33), tom='bras_haut|bras_haut /shock +pour_lui|pour_lui @tom >ciel', hero_c=None, ines=None)
P('C', '245:Il', pres('tom', 1.2, 10, lens=35), tom='gobelet|gobelet /shock +pour_lui+|pour_lui >cam')
P('C', 246, va((4.3, -3.0, 1.25), (4.45, -2.7, 1.25), (5.35, -.5, 1.02), 29), sandrine='repos|tend /think ~accroupi @san >env_f', tom=None)
P('C', '246:pleine-0.2', pres('sandrine', 1.45, 0, lens=36, v=-.14), sandrine='gobelet|repos /shock ~droit +pour_lui_farine| @san >cam')
P('C', 247, pres('sandrine', 1.4, -12, lens=35), sandrine='gobelet|coeur /sad +pour_lui_farine| >cam')
P('C', '247:Noël', pres('sandrine', 1.2, 14, lens=36), sandrine='gobelet|repos /tired +pour_lui_farine| >cam')
P('C', '247:Il', pres('sandrine', 1.35, -24, lens=35), sandrine='gobelet|repos /angry +pour_lui_farine| >sorti')
P('C', 248, va((2.4, -3.0, 1.5), (2.7, -2.8, 1.5), (3.9, -.1, 1.15), 31), rose='mains_hanches /suspicious @rose_a->rose >g', sandrine=None)
P('C', '248:Dans', pres('rose', 1.2, 10, lens=36), rose='pointe|repos /angry @rose >cam')
P('C', 249, va((-.4, -.4, 1.6), (-.6, -.1, 1.55), (-1.75, 3.0, 1.35), 30), vasseur='victoire /scared ~droit @sorti >cam ; [249:Didier] pointe|repos /angry', rose=None, foule=None)
P('C', '249:feu', pres('vasseur', 1.2, -8, lens=36), vasseur='index_haut|repos /angry >cam')
P('C', '249:Et', va((-4.6, -2.7, 1.35), (-4.9, -2.5, 1.4), (-9.0, -.2, 2.0), 28, fstop=8), vasseur=None)
P('C', '249:dans-0.1', objet('pare_brise', 1.5, 78, 0, lens=40, av=.15))


# ---- 26 et 27 : Papa
PORTE = (-10.1, 7.85, .10)
GV = (6.4, -1.0, 0)


def apres_coup(s, f):
    import bpy, decor_vehicules as VE, objets as O, effets_toi as FX, decor_fac as FAC
    p, v, r, c = CO.apres_coup(s, f, '18:30'); O.bouger(c.portiere, f, [('250', (0, 0, 0)), ("250:s'ouvre-0.2", (0, 0, 4)), ("250:s'ouvre+0.35", (0, 0, 74))], quoi='rotation_euler')
    g = VE.voiture(GV, 180, 'gendarme'); g.o.scale = (KV,) * 3; O.montrer(g.o, f, ('267', '271')); O.montrer(O.boite('dessous', (GV[0] - 1.1, GV[1] - .80, .06), (GV[0] + 2.1, GV[1] + .5, .44), O.uni('#1c1e2e', .9)), f, ('267', '271')); e = O.dessin('env_s', (0, 0, 0), .34, (90, 0, 0), 'pour_lui_farine'); O.montrer(e, f, ('255', '263')); O.saute(e, f, [('255:tombe-0.1', (-7.60, 5.98, 1.05)), ('255:tombe+0.45', (-7.72, 5.72, .04))]); O.bouger(e, f, [('255:tombe-0.1', (90, 0, 0)), ('255:tombe+0.45', (2, 0, -16))], quoi='rotation_euler')
    FX.poussiere(s.sc, f.fps, f.t('255:tombe') + .45, (-7.72, 5.70, .06), 9, .08, .7); FX.choc(s.sc, f.fps, f.t('253:cogne') + .05, (-9.75, 7.7, 1.8), r=.20, vers=(.5, -1, .1))
    l = FAC._lampe('omb', 1, .10, (1, .93, .78), (-1.25, -3.3, .55), (112, 0, 0)); l.data.spread = math.radians(56); bpy.context.view_layer.update(); mur = bpy.data.collections.new('facades'); [mur.objects.link(o) for o in list(bpy.context.scene.objects) if o.type == 'MESH' and max((o.matrix_world @ O.Vector(c)).y for c in o.bound_box) > 7.8 and max((o.matrix_world @ O.Vector(c)).z for c in o.bound_box) > 1.0]; l.light_linking.receiver_collection = mur; q = FAC._lampe('dpo', 120, 1.6, (1, .84, .62), (-7.2, 3.6, 3.6), (52, 0, 28)); a, b = f.t('250:Dans'), f.t('E250')
    for t, k in ((0, 0), (a - .05, 0), (a, 300), (b, 300), (b + .05, 0)): l.data.energy = k; l.data.keyframe_insert('energy', frame=int(round(t * f.fps)) + 1)
    return {**p, 'env_f': (-7.72, 5.72, .05), 'caisse_v': CAISSE, 'mairie_v': (-1.0, 9, 3.4), 'porte_v': (-10.1, 8.6, 1.6)}


FOND = CO.fond(flancs())
RECUL = [(x + 1.6, y - .5, 0) for x, y, _ in FOND]
f.decor('D', apres_coup, places={'ombre': (-1.25, -.1, 0), 'papa1': (-7.0, -.1, 0), 'papa2': (-8.9, 6.1, 0), 'porte_p': PORTE, 'devant_p': (-9.35, 6.9, 0), 'san': (-7.6, 6.15, 0), 'san2': (-8.35, 6.75, 0), 'rose0': (-6.4, 5.2, 0), 'rose1': (-8.9, 4.7, 0), 'fond': FOND, 'recul': RECUL, 'maire_l': (-4.6, 5.9, 0), 'maire_c': (4.0, -1.2, 0), 'arriere': (GV[0] + .96 * KV, GV[1] - .40 * KV, .62), 'gend': (4.4, -2.6, 0), 'ines': (-6.6, 6.7, 0), 'tom': (-6.0, 5.9, 0), 'hero_l': (-6.9, 4.9, 0), 'place_v': (-2, 0, 1)}, cast={'hero_c': dict(casquette=True)})


def flash(s, f):
    import decor_village as DV, decor_village_rue as VR
    p = VR.feu(s.sc, f.fps, f.D, None); DV.lumiere(s.sc, 'nuit'); return p


f.decor('E', flash, places={'fum': (-1.0, 2.75, 0)}, cast={'papa_j': dict(jeune=True)})
P('D', 250, va((-5.0, -3.3, 1.35), (-5.4, -3.0, 1.4), (-8.7, -.7, 1.95), 27, fstop=8), secousse=[.5, .7, 5])
P('D', '250:toute', va((-6.9, -2.7, 2.2), (-7.1, -2.6, 2.2), (-1.5, -3.0, 1.0), 25, fstop=9), foule=[x + ' @fond->recul >cam' for x in PEUR])
P('D', '250:Dans', va((-2.9, -5.0, 1.1), (-2.7, -4.6, 1.0), (-1.05, 8, 3.5), 22, fstop=11), papa='repos /neutral @ombre >dos', foule=None)
P('D', '250:pompons-0.5', va((-2.2, -2.4, 2.4), (-2.1, -2.0, 2.6), (-1.0, 9, 4.6), 30, fstop=11), papa='hausse /neutral @ombre >dos')
P('D', 251, pres('papa', 2.0, 52, lens=31, v=-.10), papa='victoire /scared @papa1 >cam', foule=[x + ' @recul >papa1' for x in PEUR])
P('D', '251:Je', pres('papa', 1.35, 46, lens=35, v=-.08), papa='victoire /nervous >cam')
P('D', 252, va((-8.6, -1.9, 2.9), (-8.4, -1.8, 2.8), (-2.6, -2.4, .8), 27, fstop=8), papa=None)
P('D', '252:Et', va((-5.2, -1.9, .75), (-5.4, -1.7, .8), (-7.0, -.1, .75), 31), papa='victoire /scared ~penche @papa1 >cam')
P('D', "252:c'est#1", pres('papa', 1.15, 48, lens=36, v=-.06), papa='victoire /cry ~droit >cam')
P('D', 253, va((-9.5, 2.0, 1.7), (-9.4, 2.5, 1.7), (-9.2, 6.9, 1.4), 28), papa='victoire /nervous @papa2->porte_p >rose', rose='mains_hanches /suspicious @rose0->rose1 >papa', foule=None)
P('D', '253:cogne', va((-7.6, 4.4, 1.7), (-7.8, 4.6, 1.7), (-9.9, 7.9, 1.65), 32), papa='victoire /shock ~choc @porte_p >cam', rose=None, secousse=[.04, .4, 13])
P('D', 254, va((-8.35, 4.9, 1.65), (-8.5, 5.15, 1.65), (-9.75, 7.5, 1.78), 33), papa='tend|repos /sad ~droit @devant_p >g')
P('D', 255, pres('sandrine', 1.5, 6, lens=34), sandrine='gobelet|repos /shock +pour_lui_farine| @san >papa ; [255:tombe-0.1] repos /shock +-', papa=None)
P('D', '255:mains', objet('env_f', 1.15, 4, 34, lens=38), sandrine=None)
P('D', 256, pres('sandrine', 1.1, 2, lens=37, av=.12), sandrine='repos /shock @san >cam')
P('D', 257, va((-8.0, 4.4, 1.6), (-8.2, 4.7, 1.6), (-9.6, 7.4, 1.55), 31), papa='paume|paume /scared @devant_p >cam', sandrine=None)
P('D', '257:Cette', pres('papa', 1.3, 30, lens=35, v=-.05), papa='tend|repos /nervous >porte_v ; [257:rien#1] hausse /nervous >cam')
P('D', 258, pres('sandrine', 1.25, -8, lens=36), sandrine='frotte /tired @san >papa', papa=None)
P('D', '258:À', pres('sandrine', 1.05, 6, lens=37), sandrine='frotte /cry >cam')
P('D', 259, pres('papa', 1.0, 32, lens=37, v=-.04, av=.12), papa='coeur|repos /sad >cam', sandrine=None)
P('D', 260, pres('sandrine', 1.0, 0, lens=38, av=.14), sandrine='coeur|repos /relief >cam', papa=None)
P('E', '260:voix', va((1.3, .1, 1.6), (1.2, .4, 1.55), (-.5, 3.3, 1.35), 30), papa_j='coeur|repos /sad @fum >(.2,4,1.3)')
P('E', '260:feu', va((.5, .8, 1.5), (.4, 1.4, 1.45), (.1, 4.0, 1.35), 32), papa_j=None)
P('D', '260:vingt', pres('sandrine', .95, 4, lens=38), sandrine='mains_bouche /cry >cam')
P('D', 261, duo('papa', 'sandrine', 1.9, 24, lens=31, v=-.10), papa='repos /nervous @devant_p >sandrine', sandrine='pointe|repos /cry @san2 >papa')
P('D', 262, pres('sandrine', 1.4, -30, lens=35), sandrine='repos /tired @san >maire_l', papa=None)
P('D', '262:Je', pres('vasseur', 1.35, 10, lens=35), vasseur='repos /shock @maire_l >g', sandrine=None)
P('D', '262:pardon-0.3', pres('sandrine', 1.15, -24, lens=36), sandrine='repos /stern @san >maire_l', vasseur=None)

P('D', 263, pres('papa', 1.5, 34, lens=34, v=-.10), papa='victoire /nervous @devant_p >sandrine ; [263:baisse] repos /think', sandrine=None)
P('D', 264, duo('papa', 'sandrine', 1.75, 22, lens=32, v=-.10), papa='repos|paume /shock ~penche >sandrine', sandrine='coeur|repos /shock @san2 >papa')
P('D', '264:Ça', pres('papa', 1.2, 28, lens=36, v=-.10), papa='supplie /sad ~penche >cam', sandrine=None)
P('D', 265, pres('sandrine', 1.15, 4, lens=36), sandrine='joues /laugh @san2 >cam ; [265:mieux-0.2] coeur|repos /cry', papa=None)
P('D', 266, va((-6.6, 3.6, 1.65), (-6.9, 4.0, 1.65), (-8.9, 7.0, 1.4), 29), papa='victoire /shock ~droit @devant_p >cam', sandrine='tend|tend /relief @(-8.74,7.12) >papa')
P('D', '266:alors', va((-7.6, 4.8, 1.75), (-7.8, 5.1, 1.75), (-9.1, 6.9, 1.6), 33), papa='tend|tend /nervous @devant_p >cam')
P('D', 267, pres('papa', 1.35, 40, lens=35, v=.02), papa='tend|tend /think @devant_p >place_v')
P('D', '267:remorque', va((-1.6, -2.4, 1.6), (-1.2, -2.2, 1.5), (1.5, 1.6, .5), 28, fstop=8), papa=None, sandrine=None)
P('D', '267:vieille', objet('caisse_v', 1.35, 6, 16, lens=38, av=.2))
P('D', 268, pres('papa', 1.3, 30, lens=35, v=-.08), papa='pointe|repos /grin @devant_p >cam')
P('D', '268:monsieur', pres('vasseur', 1.4, -12, lens=34), vasseur='repos /shock @maire_l >d ; [268:caisse] joues /scared', papa=None)
P('D', 269, duo('ines', 'tom', 1.8, 4, lens=31, v=-.05), ines='bras_croises /angry @ines >vasseur', tom='mains_hanches /stern @tom >vasseur', vasseur=None)
P('D', '269:Le#1', pres('vasseur', 1.4, -6, lens=35), vasseur='repos /shock @maire_l >d ; [269:ville-0.45] repos /sad >g', ines=None, tom=None)
P('D', '269:monte-0.6', va((3.6, -6.2, 1.7), (4.0, -5.8, 1.65), (6.1, -1.4, 1.15), 28), vasseur='repos /sad ~assis @arriere >cam', gendarme='mains_hanches /shock @gend >vasseur')
P('D', 270, pres('gendarme', 1.4, 8, lens=34), gendarme='salut|repos /stern @gend >cam', vasseur=None)
P('D', '270:peur', pres('gendarme', 1.2, -10, lens=36), gendarme='coeur|repos /sad >cam')
P('D', '270:Mais', va((4.6, -5.4, 1.6), (4.9, -5.0, 1.55), (6.6, -1.5, 1.25), 30), gendarme='gobelet|index_haut /stern +calepin| @(5.6,-2.9) >cam', vasseur='repos /cry ~assis @arriere >cam')
f.jouer()
