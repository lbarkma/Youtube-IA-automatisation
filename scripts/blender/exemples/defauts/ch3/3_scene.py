# Chapitre 3 (scènes 6 à 9) : à l'heure, le quiz et les assiettes, les paris, l'entêtement. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import lieux as L
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan
REV = (-1.54, 2.50, .78)


def matin(s, f):
    p = L.chez_toi(s, f); p['reveil_h'].regler([('43', '6:59'), ('43:attends', '7:00')], f); return {**p, 'rev': REV, 'bord': (-1.86, 1.55, .60)}


f.decor('A', matin, cast={'hero': dict(pyjama=True)})
# ---- 6 : tu n'as plus ton retard
P('A', 43, va((.35, .2, 1.55), (.05, .5, 1.50), (-1.55, 1.8, 1.36), 28), hero='bras_croises /calm ~droit @(-1.05,1.75) >g')
P('A', '43:réveilles', objet(REV, .78, -8, 6, lens=40, av=.10), hero=None)
P('A', '43:attends', pres('hero', 1.35, 40, lens=35), hero='index_haut|repos /smug ~droit @(-1.05,1.75) >cam')


def palier(s, f):
    import objets as O
    p = L.palier(s, f); d = O.decalque('pap', O.papier_adonner(), .84, .364, (-.55, .795, 1.54), L.CLOU, .3); O.montrer(d, f, ('80:logique', 'E82')); return {**p, 'arm': (-.44, .85, 1.55)}


f.decor('B', palier, cast={'malo': {}})
P('B', '43:midi', va((-.35, -2.3, 1.75), (-.45, -2.1, 1.74), (-1.35, -.1, 1.50), 28), hero='repos|tend /smile +-|liasse50 ~droit @(-1.75,-.15) >proprio', proprio='repos /shock @(-.85,-.15) >hero')
P('B', '43:propriétaire', va((-1.30, -1.85, 1.75), (-1.30, -1.65, 1.76), (-1.30, -.1, 1.72), 31), hero='repos /smile +- @(-1.75,-.15) >proprio', proprio='montre|repos /nervous @(-.80,-.15) >hero')
P('B', '43:fièvre', pres('proprio', 1.4, -20, lens=35), proprio='gratte /think >cam', hero=None)


def palier_soir(s, f):
    import objets as O
    from decor_maison_campagne import cylindre, uni
    p = L.palier(s, f, 'soir'); l = cylindre('oeil_l', (2.603, 0, 1.82), .026, .026, .004, uni('#fff0b0', .3, 0, 5), 24, 0, (-1, 0, 0)); O.montrer(l, f, ('44', '52:noir')); gb = O.bocal_plein('#b8b4a4', (.10, -.62, 1.00), .86); g = O.gratuit((.10, -.62, 1.022), 1.28); [O.montrer(o, f, ('53:regarder-0.3', '53:celui-là')) for o in (gb, g)]; return {**p, 'grat': (.10, -.62, 1.22), 'arm': (-.44, .85, 1.55)}


f.decor('C', palier_soir)
P('C', 44, va((.95, -2.35, 1.75), (.70, -2.25, 1.74), (-.35, .5, 1.45), 25), hero='repos|repos /calm ~droit @(-1.15,-.35) >arm')
P('C', '44:dix-neuf', pres('hero', 1.45, 16, lens=34), hero='repos|gobelet /smile +-|montre >cam')
P('C', '44:Et', va((.95, -2.35, 1.80), (.85, -2.2, 1.78), (-.30, .3, 1.42), 25), hero='repos|gobelet /calm +-|montre @(-1.15,-.35) >cam', malo='coucou /smile_closed @(1.75,-.55)->(.55,-.10) >(-2,0,1.5)')
P('C', '44:demi-heure', va((.85, -2.0, 1.75), (.72, -1.9, 1.74), (-.35, .1, 1.45), 28), malo='joues /shock ~choc @(.35,-.15) >hero', hero='salut|repos /smile @(-1.05,-.40) >malo')
P('C', 45, pres('malo', 1.4, -14, lens=35), malo='coeur /shock @(.35,-.35) >hero', hero=None)
P('C', 46, pres('hero', 1.4, 14, lens=35), hero='index_haut|gobelet /smile +-|montre ~droit @(-1.0,-.40) >malo', malo=None)
P('C', 47, va((-.35, -2.35, 1.72), (-.32, -2.22, 1.71), (-.32, -.35, 1.50), 28), malo='gratte /nervous @(.35,-.40) >hero', hero='repos /think +- @(-1.0,-.40) >malo')
P('C', '47:quand', pres('malo', 1.25, -8, lens=37), malo='hausse /nervous >hero', hero=None)
P('C', 48, pres('hero', 1.35, 12, lens=36), hero='menton /think >malo', malo=None)
P('C', 49, pres('malo', 1.4, -10, lens=35), malo='hausse /calm >hero', hero=None)
P('C', 50, pres('hero', 1.55, 10, lens=33), hero='index_haut /laugh >malo', malo=None)
P('C', '50:boutique', va((.55, -2.3, 1.74), (.42, -2.15, 1.72), (-.38, -.35, 1.48), 28), hero='hausse|repos /grin @(-1.0,-.40) >malo', malo='repos /think @(.25,-.45) >hero')
P('C', '50:Deux', pres('hero', 1.35, 4, v=-.12, lens=35), hero='gobelet|gobelet /laugh +liasse50|liasse50 >cam', malo=None)
P('C', 51, pres('malo', 1.45, -12, lens=35), malo='reflechit /think @(.35,-.40) >hero', hero=None)
P('C', '51:payer', pres('malo', 1.3, -4, lens=36), malo='coeur /laugh ~penche >hero')
P('C', 52, va((-.35, -2.35, 1.70), (-.32, -2.12, 1.68), (-.32, -.35, 1.42), 28), malo='coeur /laugh ~penche @(.25,-.40) >hero', hero='coeur /laugh +- ~penche @(-.90,-.40) >malo')
P('C', '52:résonne', va((-1.4, -2.2, 2.7), (-1.2, -2.1, 2.6), (.2, .6, 1.1), 22, fstop=9), malo='mains_hanches /laugh >hero', hero='coeur /laugh >malo')
P('C', '52:porte', va((.45, -.55, 1.72), (.75, -.40, 1.74), (2.7, .0, 1.62), 28), malo=None, hero=None)
P('C', "52:l'œilleton", objet('oeil13', .92, -90, 2, lens=46, av=.34))
P('C', 53, va((-.55, -2.3, 1.68), (-.52, -2.1, 1.67), (-.40, -.4, 1.55), 30), hero='repos|gobelet /smile +-|bocal_v @(-.40,-.40) >cam')
P('C', '53:Dis-le', pres('hero', 1.25, 2, lens=36), hero='pointe|gobelet /laugh +-|bocal_v >cam')
P('C', '53:regarder-0.3', objet('grat', .95, -14, 12, lens=38, av=.10), hero=None)
P('C', '53:celui-là', pres('hero', 1.35, 6, lens=36), hero='index_haut|gobelet /smug +-|bocal_v @(-.40,-.40) >cam')


def quiz(s, f):
    import objets as O
    p = L.cafe(s, f, heure='soir', score=(14, 14), barres=12); p['horloge'].mettre('20:40'); C = (-.15, -.35, 1.75); [O.montrer(o, f, ('66:fêter', 'E66+1')) for o in O.assiettes_en_l_air(f, '66:fêter', C)]; e = O.eclats((-.15, -.45, 0)); O.montrer(e, f, ('66:Bruno', 'E66+1')); return {**p, 'air': (-.15, -.35, 2.5)}


f.decor('D', quiz, cast={'hero': dict(tablier=False)})
f.groupe('salle', ['h05', 'h06', 'h08'])
f.teinte('D', 'hero', [('54', 'pink', 0), ('56', 'pink', 0), ('56+0.5', 'pink', .55), ('57:excuses', 'pink', .75), ('58', 'pink', 0)])
# ---- 7 : le quiz
P('D', 54, va((-.2, -1.2, 1.85), (.05, -1.0, 1.80), (2.2, 1.6, 1.22), 25, fstop=8), jade='salut|repos /smile ~assis @a_n >hero', malo='repos /grin ~assis @a_e >hero', hero='repos|salut /smile @(-.4,1.75)->(1.0,1.60) >jade', h05='repos /neutral ~assis @a_t3_e >karim')
P('D', '54:répondu', pres('hero', 1.35, -22, lens=35), hero='telephone|repos /smile +tel|- @(1.0,1.15) >cam', h05=None, jade=None, malo=None)
P('D', '54:équipe', va((.85, -.95, 1.62), (.98, -.80, 1.58), (2.30, 1.60, 1.30), 27), hero='repos /smile +- ~assis @a_o >d', jade='clap_a|clap_b /laugh ~assis @a_n >hero', malo='pouce /laugh ~assis @a_e >hero')
P('D', 55, pres('jade', 1.45, -14, lens=35), jade='reflechit /smug >hero', hero=None, malo=None)
P('D', "55:J'ai", va((1.35, .0, 1.50), (1.50, .12, 1.50), (2.35, 2.35, 1.40), 34), jade='menton|repos /grin >hero')
P('D', 56, pres('hero', 1.45, -20, lens=34), hero='gratte /nervous >cam', jade=None)
P('D', 57, pres('jade', 1.45, -8, lens=35), jade='repos|gobelet /smile +-|tel_jade >cam', hero=None)
P('D', '57:excuses', va((1.25, -.85, 1.58), (1.38, -.72, 1.56), (2.32, 1.65, 1.32), 27), jade='joues /laugh +- >hero', hero='facepalm /triste >cam', malo='coeur /laugh >hero')
P('D', 58, objet('sco', 1.75, 90, 0, lens=34, av=.18), jade=None, hero=None, malo=None)
P('D', '58:Karim', pres('karim', 1.55, 24, lens=34), karim='frotte /smug ~assis @a_k_e >cam', h06='repos /grin ~assis @a_k_o >karim')
P('D', 59, pres('karim', 1.35, 34, lens=35), karim='pointe|repos /grin >(2.0,1.2,1.4)')
P('D', '59:douze', pres('hero', 1.35, -36, lens=35), hero='repos /shock ~assis @a_o >karim', karim=None, h06=None)
P('D', 60, pres('malo', 1.4, -30, lens=35), malo='joues /shock ~assis @a_e >hero', hero=None)
P('D', '60:sait', pres('malo', 1.2, -22, lens=37), malo='facepalm /tired >cam')
P('D', '60:gomme', va((1.0, -.05, 1.55), (1.1, .05, 1.55), (2.75, 1.7, 1.40), 32), malo='index_haut /tired >jade', jade='repos /shock >malo')
P('D', 61, pres('jade', 1.3, 6, lens=36), jade='joues /laugh ~assis @a_n >malo', malo=None)
P('D', 62, pres('malo', 1.2, -14, lens=37), malo='repos /tired >cam', jade=None)
P('D', 63, pres('hero', 1.6, -20, v=-.10, lens=32), hero='repos /nervous @(.10,.55) >cam', malo=None)
P('D', '63:pourtant', va((.05, -1.75, 1.60), (.05, -1.5, 1.56), (.05, .5, 1.34), 29), hero='gobelet|gobelet /nervous +assiettes|assiettes @(.05,.55) >cam')
P('D', 64, va((-.10, -1.95, 1.80), (-.15, -1.75, 1.78), (-.42, .9, 1.42), 25, fstop=8), bruno='repos|gobelet /nervous +-|micro @(-1.15,.95) >hero', hero='gobelet|gobelet /pained +douze|douze @(.35,.45) >cam', karim=None, h05=None)
P('D', "64:l'Australie", pres('bruno', 1.4, 8, lens=35), bruno='repos|gobelet /stern +-|micro >hero', hero=None, karim=None, h05=None)
P('D', 65, pres('hero', 1.6, 6, v=-.08, lens=32), hero='gobelet|gobelet /laugh +douze|douze @(-.05,.35) >cam', bruno=None)
P('D', 66, va((.45, -2.2, 1.74), (.35, -2.05, 1.72), (-.15, .5, 1.42), 25), hero='gobelet|gobelet /laugh +douze|douze @(-.15,.20) >cam', bruno='bras_haut|repos /shock +- @(-1.35,.75) >hero', malo='victoire /laugh ~saute @(1.05,.65) >hero')
P('D', '66:fêter', va((-.35, -2.75, 1.25), (-.32, -2.6, 1.20), (-.15, .1, 2.00), 22, fstop=9), hero='victoire /laugh +- >air', bruno='bras_haut /shock >air', malo='joues /shock ~choc >air')
P('D', '66:Bruno', va((.75, -2.45, 1.72), (.65, -2.3, 1.72), (-.55, .2, 1.40), 28), bruno='repos|gobelet /stern +-|calculatrice @(-1.0,-.10) >hero', hero='repos /triste ~fatigue @(-.05,-.10) >bruno', malo=None)
P('D', '66:paie', pres('bruno', 1.25, 6, lens=36), bruno='index_haut|gobelet /stern >cam', hero=None)


def boutique(s, f):
    import decor_defauts as DD, objets as O
    from decor_maison_campagne import boite, cylindre, uni
    p = L.boutique(s, f, trou=((1.22, 1.46), (1.48, 1.46), (1.35, 1.46), (1.10, 1.46), (1.60, 1.46))); (x, y, z), HB = L.BOC, L.HB; v = DD.bocal_vide(L.BOC, HB); O.montrer(v, f, ('67', '67:Dans')); q = O.bocal_plein('#ff9ac0', L.BOC); O.montrer(q, f, ('67:Dans', 'E70')); c = O.bocal_plein('#ffb04a', L.BOC); O.montrer(c, f, ('75', 'E75+2'))
    d1, d2 = O.de((x, y, z), 5, ech=.95), O.de((x, y, z), 6, '#3f6fd0', .95); O.dans_bocal(f, d1, '67:Dans', 'E70', x - .055, y - .02, z + .022, .16, .50, .02); O.dans_bocal(f, d2, '67:Dans', 'E70', x + .055, y + .02, z + .022, .13, .62, -.02); [O.montrer(d, f, ('67:Dans', 'E70')) for d in (d1, d2)]
    ch = O.chevre((x, y, z + .022), 1.05, -70); O.montrer(ch, f, ('75', 'E75+2')); K = []; t = f.t('75')
    while t < f.t('E75') + 1: K += [(t, (x - .035, y, z + .022)), (t + .16, (x + .045, y, z + .022)), (t + .26, (x + .040, y, z + .022))]; t += .52
    O.bouger(ch, f, K, 'LINEAR')
    pou = uni('#c08a62', .95); boite('pou', (.96, 2.64, 1.4605), (1.76, 2.96, 1.4625), pou, 0); [cylindre('rond', (a, 2.78, 1.4626), .085, .085, .0012, uni('#7a3218', .4), 40) for a in (1.22, 1.48)]
    return {**p, 'eta': (1.35, 2.78, 1.48)}


f.decor('E', boutique, cast={'hero': dict(pansements=True)})
# ---- 8 : les paris, puis l'entêtement
P('E', 67, va((-1.55, 1.75, 1.72), (-1.42, 1.65, 1.70), (-.12, .62, 1.50), 31), hero='gobelet|gobelet /gonfle ~penche @client >boc')
P('E', '67:Dans', objet((L.BOC[0], L.BOC[1], 1.22), 1.05, 8, 6, lens=36, av=.10), hero=None)
P('E', '67:sautent', objet((L.BOC[0], L.BOC[1], 1.18), .72, -10, 8, lens=40, av=.05))
P('E', 68, pres('dame', 1.6, 26, lens=33), dame='tend|repos /smile @(.95,2.05) >eta')
P('E', '68:partis-0.35', va((1.35, 1.45, 1.92), (1.35, 1.62, 1.86), (1.35, 2.80, 1.47), 38), dame=None)
P('E', "68:J'ai", pres('dame', 1.25, 0, lens=37), dame='index_haut /smile_closed @derr >hero')
P('E', 69, pres('dame', 1.5, -16, lens=34), dame='repos /smug >hero')
P('E', '69:Mais', pres('hero', 1.6, 184, lens=33), hero='repos /smile @client >dame', dame=None)
P('E', '69:dis', pres('hero', 1.15, 178, lens=38), hero='repos /smile_closed >cam')
P('E', 70, pres('hero', 1.35, 190, lens=36), hero='coeur|repos /smile +liasse50|- >dame')


def rue(s, f): return L.rue(s, f)


f.decor('H', rue)
P('H', 71, va((-.8, .6, 1.5), (-.4, .9, 1.7), (2.2, 5.3, 2.0), 25, fstop=9))
P('H', '71:Encore', va((5.4, 1.3, 1.7), (4.9, 1.5, 1.75), (2.0, 5.3, 2.0), 27, fstop=9))
P('E', 72, pres('dame', 1.35, 4, lens=36), dame='menton /think @derr >hero', hero=None)
P('E', '72:mains', pres('hero', 1.35, 182, v=-.24, lens=33), hero='gobelet|gobelet /smile +- @client >cam', dame=None)
P('E', '72:cause', pres('hero', 1.45, 188, lens=34), hero='hausse /smile >dame')
P('E', 73, pres('dame', 1.35, -6, lens=36), dame='bras_croises /think >hero', hero=None)
P('E', 74, pres('hero', 1.3, 186, lens=36), hero='mains_hanches /stern >dame', dame=None)
P('E', 75, va((-1.05, .25, 1.62), (-.95, .38, 1.60), (.05, 1.5, 1.48), 32), dame='tend|repos /smile @(.05,1.86) >cam', hero=None)
P('E', '75:mille+0.55', objet((L.BOC[0], L.BOC[1], 1.16), .74, 14, 7, lens=38, av=.06), dame=None)
# ---- 9 : l'armoire, sans entêtement
P('B', 76, va((.85, -2.35, 1.75), (.70, -2.2, 1.74), (.0, .5, 1.40), 25), hero='tend|repos /calm +metre|- @(.95,.30) >arm', malo='tend|repos /pained ~penche @(-1.55,.35) >arm', proprio=None)
P('B', '76:mesures', pres('hero', 1.45, -20, lens=34), hero='gobelet|menton /think +metre|- @(-1.15,-.30) >p12', malo=None)
P('B', '76:quatre', pres('hero', 1.15, 4, lens=38), hero='repos /calm +- >cam')
P('B', '76:jamais', va((.2, -1.9, 1.62), (.0, -1.7, 1.60), (-.4, .9, 1.50), 27), hero=None)
P('B', 77, pres('hero', 1.45, 14, lens=34), hero='hausse /calm @(-.75,-.35) >malo')
P('B', 78, va((-1.05, -2.3, 1.72), (-1.12, -2.1, 1.70), (-1.35, .3, 1.42), 29), malo='tend|tend /shock ~penche @(-1.55,.30) >hero', hero=None)
P('B', '78:onze', va((-.35, -2.35, 1.78), (-.35, -2.2, 1.76), (-.55, .1, 1.42), 26), malo='tend|tend /shock ~penche @(-1.55,.30) >hero', hero='repos /smile @(.35,-.20) >malo')
P('B', '78:jamais', pres('malo', 1.25, 16, lens=36), malo='tend|repos /dazed @(-1.55,.30) >hero', hero=None)
P('B', 79, pres('malo', 1.4, 20, lens=35), malo='hausse /triste ~droit @(-1.35,-.20) >hero')
P('B', '79:Mais', epaule('hero', 'malo', -1, ecart=1.3, lens=31), malo='tend|repos /triste >hero', hero='repos /calm @(.05,-.35) >malo')
P('B', 80, pres('hero', 1.45, -10, lens=34), hero='index_haut /smile @(.05,-.35) >malo', malo=None)
P('B', '80:logique', va((-.55, -1.25, 1.62), (-.55, -1.05, 1.60), (-.55, .8, 1.55), 34), hero=None)
P('B', 81, va((-1.95, -2.05, 1.90), (-1.8, -1.95, 1.88), (.35, .5, 1.45), 23, fstop=8), adrien='bras_haut|repos /pained +chaussure|- @(1.9,1.72,1.05)=>(.15,.55,1.0) >(-2,0,1.5)', hero='repos /smile @(.95,-.65) >adrien')
P('B', '81:chemise', va((-.5, -2.3, 1.55), (-.7, -2.2, 1.55), (-.6, -.2, 1.55), 28), adrien='bras_haut|bras_haut /pained +chaussure|- @(.35,-.05,.35)=>(-1.75,-.1,0) >(-3,0,1.5)', hero=None)
P('B', '81:Et', pres('hero', 1.3, 12, lens=36), hero='coucou /smile_closed @(.45,-.45) >cam', adrien=None)
P('B', 82, va((-.55, -1.9, 1.70), (-.55, -1.35, 1.62), (-.55, .8, 1.54), 30), hero=None)


def lendemain(s, f):
    import objets as O
    p = L.palier(s, f, avec_armoire=False, rayure=True); O.decalque('pap2', O.papier_adonner(), .70, .303, (-.55, .35, .012), (0, 0, 14), .25); return p


f.decor('G', lendemain)
P('G', '82:lendemain', va((-1.2, -2.2, 1.95), (-1.05, -2.0, 1.80), (-.3, .8, .55), 26, fstop=8))
P('G', '82:disparu', va((-.55, -1.15, .95), (.65, -1.05, .95), (-.1, .55, .1), 28, vise2=(2.5, .05, .9)))
f.jouer()
