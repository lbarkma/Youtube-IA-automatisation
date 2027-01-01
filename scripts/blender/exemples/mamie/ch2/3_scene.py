# Chapitre 2 (répliques 16 à 45) : le docteur des yeux, le psy, « Le mien, tu me le dis pas », la casquette de Papi, sous la table. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import roles as RO
from commun import ASS, CHI, KID, cuisine, dans_voiture, lieu, nombres
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan


# ---------------------------------------------------------------- A : le centre de santé, les yeux puis la porte du psy
def sante(s, f):
    p = lieu(s, f, 'sante'); c = p['chaises']; return {**p, 'c1': c[1], 'c2': c[2], 'pan': (-3.3, -.6, 1.45)}


f.decor('A', sante, cast={'leo3_e': dict(essai=True)})
P('A', 16, pres('leo3_e', 1.25, 4, v=-.04, lens=35), leo3_e='repos /neutral ~assis @c2 >cam ; [16:yeux] repos /think >g')
P('A', "16:J'avais-0.1", va((-1.35, -.52, 1.46), (-1.75, -.55, 1.46), (-3.3, -.6, 1.43), 30))
P('A', '16:Maman-0.1', duo('maman', 'leo3_e', 1.75, 2, v=-.04, lens=33), maman='coeur|repos /sad +-|sac ~assis @c1 >leo3_e', leo3_e='repos /smile ~assis @c2 >maman')
P('A', '16:besoin-0.1', pres('maman', 1.25, 10, lens=36), maman='coeur|repos /tired +-|sac ~assis @c1 >cam', leo3_e=None)
P('A', 17, va((1.55, -1.9, 1.35), (1.75, -1.55, 1.32), (1.85, 2.0, 1.05), 27), maman='repos|tend /nervous +- ~droit @(.70,1.25)->(1.72,1.95) >plaque', leo3='tend|repos /neutral ~droit @(1.25,1.15)->(2.35,1.85) >plaque')
P('A', '17:décidé', pres('leo3', 1.35, 8, v=.05, lens=34), maman=None, leo3='repos /think @(2.35,1.85) >maman')
P('A', '17:psychologue-0.25', objet('plaque', .95, 0, 2, lens=38, av=.14), leo3=None)
P('A', '17:Un#1-0.1', pres('leo3', 1.40, 2, v=.05, lens=34), leo3='repos|gratte /think @(2.35,1.85) >cam ; [17:tête] repos|index_haut /shock')


# ---------------------------------------------------------------- B : chez le psychologue, douze séances
def psy(s, f):
    import objets as O, decor_village as DV
    p = lieu(s, f, 'psy'); page = O.decalque('page', DV.affiche('imagination', [('Léo', 70, 60), ("beaucoup d'imagination", 62, 170), ('!!!', 80, 270)], 760, 340, '#fffdf4', '#22308a', '#c8d0f0'), .40, .179, (0, -.17, .546), (0, 0, -4), .15); O.montrer(page, f, ('20', '20:semaine-0.1'))
    p['apres'] = lambda: nombres(f, [('psy', [('18', '12'), ('20:semaine-0.1', '11'), ('20:bâton-0.1', '10'), ('22', '1')], 95 + ASS, dict(taille=.95))])
    return {**p, 'page': (0, -.15, .55), 'dessus': (1.02, .36, 2.25)}


f.decor('B', psy)
P('B', 18, pres('psy', 1.65, -10, v=.16, lens=34), psy='repos|menton /smile +calepin_psy|- ~assis @psy >leo3 ; [18:Et] coeur|repos /smile')
P('B', 19, va((.62, -1.35, 1.36), (.40, -1.05, 1.34), (-1.02, .36, 1.12), 30), leo3='repos|pointe /neutral ~assis @leo >dessus', psy=None)
P('B', '19:canard-0.35', epaule('leo3', 'psy', 1, recul=1.35, ecart=1.0, h=.22, lens=30), leo3='repos|index_haut /smile ~assis @leo >psy', psy='gobelet|repos /shock +calepin_psy|- ~assis @psy >leo3')
P('B', 20, objet('page', .72, -4, 52, lens=38, av=.10), leo3=None, psy=None)
P('B', '20:semaine-0.1', pres('psy', 1.60, -8, v=.16, lens=34), psy='repos|menton /think +calepin_psy|- ~assis @psy >leo3')
P('B', '20:bâton-0.1', duo('leo3', 'psy', 2.6, 0, v=.12, lens=30), leo3='repos|index_haut /tired ~assis @leo >psy', psy='repos|pouce /smile +calepin_psy|- ~assis @psy >leo3')
P('B', '20:Lui-0.1', pres('psy', 1.45, -4, v=.14, lens=35), leo3=None, psy='repos|v /grin +calepin_psy|- ~assis @psy >cam')


# ---------------------------------------------------------------- C : la voiture du mercredi
def voiture(s, f): return dans_voiture(lieu(s, f, 'roule', f.fps, [(0, 0), (8, 60)], genre='bleue'), enfant=('arriere',))


f.decor('C', voiture)
P('C', 21, va((2.75, -3.75, 2.0), (2.60, -3.65, 1.98), (-.25, -1.5, 1.42), 30), maman='volant /sad ~assis @siege >(9,-1.5,1.4)', leo3='repos /neutral ~assis @arriere >(3,-3.4,1.5)')
P('C', '21:maman-0.1', va((1.75, -1.75, 1.90), (1.62, -1.70, 1.88), (-.2, -1.12, 1.50), 36), maman='volant /larme >cam', leo3=None)
P('C', '21:toujours-0.1', va((-.72, -4.0, 1.62), (-.80, -3.8, 1.61), (-1.15, -1.6, 1.36), 40), maman='volant /larme >(9,-1.5,1.4)', leo3='repos|menton /sad ~assis @arriere >cam')
P('B', 22, pres('leo3', 1.30, 14, v=.02, lens=35), leo3='poing|poing /think ~assis @leo >(-.9,-2,2.4) ; [22:remède] poing|poing /gonfle >cam')
P('B', 23, pres('leo3', 1.15, 10, v=.0, lens=36), leo3='repos|repos /neutral ~assis @leo >dessus')
P('B', 24, pres('psy', 1.50, -8, v=.16, lens=34), leo3=None, psy='repos|index_haut /shock +calepin_psy|- ~assis @psy >leo3')
P('B', 25, duo('leo3', 'psy', 2.6, 0, v=.12, lens=30), leo3='repos|salut /smile_closed ~assis @leo >psy', psy='repos|salut /smile +calepin_psy|- ~assis @psy >leo3')


# ---------------------------------------------------------------- D : le parking, les deux boules de glace
def parking(s, f):
    p = lieu(s, f, 'parking'); p['apres'] = lambda: nombres(f, [('maman', [('25', '20600')], 95, dict(taille=.78, plages=[('25:Sur-0.2', '25:je-0.1')])), ('papa', [('25', '19400')], 95, dict(taille=.78, plages=[('25:Sur-0.2', '25:je-0.1')]))]); return p


f.decor('D', parking)
P('D', '25:Sur-0.1', va((.25, -3.6, 1.55), (.18, -3.15, 1.50), (0, .4, 1.22), 27), papa='coeur|tend /laugh ~penche @(.60,.55) >leo3', maman='tend|coeur /laugh ~penche @(-.60,.55) >leo3', leo3='repos|gobelet /neutral +-|glace2 @(0,.12) >cam')
P('D', '25:deux-0.1', pres('leo3', 1.25, 0, v=.06, lens=35), papa=None, maman=None, leo3='repos|gobelet /smile +-|glace2 @(0,.12) >cam')
P('D', '25:je-0.1', pres('leo3', 1.10, -6, v=.04, lens=36), leo3='repos|gobelet /think +-|glace2 @(0,.12) >(1.4,-1.5,2.4)')


# ---------------------------------------------------------------- E : le dimanche chez Mamie
def dimanche(s, f):
    p = cuisine(s, f, 'bebe', haute=False)
    p['apres'] = lambda: nombres(f, [('maman', [('26', '20600')], 95 + ASS - 150, dict(taille=.5, plages=[('26', '27')])), ('papa', [('26', '19400')], 160 + ASS, dict(taille=.5, plages=[('26', '27')]))])   # Papi cache le sien, celui de Mamie n'est jamais montré
    return {**p, 'l_d': (.40, -1.05, 0), 'm_d': (-.42, -1.02, 0)}


f.decor('E', dimanche, cast={'maman': dict(manteau=False), 'papi_v': dict(bas=True)})
P('E', 26, va((1.0, -3.0, 1.95), (.75, -2.75, 1.88), (.0, .8, 1.10), 23, fstop=10), papi_v='gobelet|gobelet /smile +fourchette|- ~assis @papi >papa', mamie='repos|gobelet /smile ~assis @mamie >leo3', maman='repos|coeur /smile ~assis @maman >papa', papa='repos|gobelet /grin +-|verre ~assis @papa >maman', leo3='repos /neutral ~assis @leo >dos')
P('E', 27, pres('papa', 1.45, -30, v=.06, lens=34), papa='index_haut|bras_haut /laugh +-|verre ~assis @papa >cam', papi_v=None, mamie=None, maman=None, leo3=None)
P('E', 28, va((.30, -1.75, 1.55), (.22, -1.55, 1.53), (-.05, 1.0, 1.24), 27), papa='clap_a|clap_b /laugh +- ~assis @papa >leo3', maman='clap_a|clap_b /laugh ~assis @maman >leo3', mamie='repos|coeur /think ~assis @mamie >leo3', papi_v='gobelet|gobelet /neutral +cuillere|- ~assis @papi >leo3')
P('E', '28:sauf-0.1', pres('papi_v', 1.45, 34, lens=34), papi_v='poing|poing /shock +- ~choc ~assis @papi >cam', papa=None, maman=None, mamie=None)
P('E', '28:avalé-0.1', duo('papi_v', 'mamie', 1.65, 22, v=.0, lens=33), papi_v='poing|poing /pained ~assis @papi >cam', mamie='tend|repos /stern ~assis @mamie >leo')
P('E', '28:Papi#1-0.1', pres('papi', 1.40, 30, lens=34), papi_v=None, mamie=None, papi='gobelet|repos /smile +fourchette|- ~assis @papi >cam')
P('E', '28:chaque-0.1', va((.05, .98, 1.48), (.04, .84, 1.40), (0, -.30, 1.02), 31), papi=None, leo3='repos /think ~assis @leo >(-1.0,.6,2.0)')
P('E', '28:lui-0.1', pres('papi_v', 1.30, 30, lens=35), leo3=None, papi_v='repos|visiere /nervous ~assis @papi >cam')
P('E', 29, duo('mamie', 'leo3', 1.72, 0, v=-.02, lens=26), papi_v=None, mamie='repos|repos /calm ~accroupi @m_d >leo3', leo3='repos /neutral ~droit @l_d >mamie')
P('E', '29:accroupie-0.1', epaule('leo3', 'mamie', 1, recul=1.2, ecart=1.0, h=.12, lens=33, v=-.02), leo3='repos /neutral @l_d >mamie', mamie='repos|repos /smile ~accroupi @m_d >leo3')
P('E', 30, pres('mamie', 1.10, 12, v=-.06, lens=36), leo3=None, mamie='repos|chut /calm ~accroupi @m_d >cam')
P('E', "30:D'accord-0.1", pres('mamie', 1.0, 8, v=-.06, lens=37), mamie='repos|coeur /smile ~accroupi @m_d >leo3')
P('E', 31, pres('leo3', 1.15, -8, v=.02, lens=36), mamie=None, leo3='repos /shock ~droit @l_d >mamie ; [31:jamais] coeur|repos /smile_closed')
P('E', '31:sûr-0.35', duo('mamie', 'leo3', 1.62, 0, v=-.04, lens=26), mamie='repos|tend /smile_closed ~accroupi @m_d >leo3', leo3='repos /smile @l_d >mamie')


# ---------------------------------------------------------------- G : le garage de Papi
def garage(s, f): p = dans_voiture(lieu(s, f, 'garage'), enfant=('siege',)); return {**p, 'vol': p['siege'], 'cot': p['passager']}


f.decor('G', garage, cast={'papi': dict(bas=True)})
P('G', 32, va((2.9, -2.75, 1.70), (2.5, -2.55, 1.66), (.05, .05, 1.20), 25), leo8='volant /smile ~assis @siege >(5,.5,1.5)', papi='repos /smile ~assis @passager >leo8')
P('G', '32:dimanches-0.1', va((3.95, .30, 1.62), (3.70, .30, 1.60), (-.1, .05, 1.32), 32), leo8='volant /grin ~assis @siege >cam', papi='repos /smile ~assis @passager >leo8')
P('G', '32:petite-0.1', va((3.85, -2.4, 1.35), (3.85, -1.9, 1.35), (.4, .1, 1.0), 27), leo8='volant /laugh', papi='repos /laugh ~assis >cam')
P('G', '32:faire-0.1', va((3.80, .42, 1.55), (3.65, .42, 1.53), (-.1, .10, 1.32), 38), leo8='volant /gonfle ~assis @siege >cam', papi='bras_haut|bras_haut /scared ~assis @passager >cam', secousse=[(0, 3, 6, .025, 0)])


# ---------------------------------------------------------------- H : le portail, le dernier soir
def portail(s, f):
    p = lieu(s, f, 'dehors', 'soir', heure='soir')
    p['apres'] = lambda: nombres(f, [('papi_n', [('37', '0')], 95, dict(taille=1.15, plages=[('37:dessus-0.1', '40')]))])
    return {**p, 'pa': (.42, -6.15, .10), 'le': (1.34, -6.18, .10), 'haut_l': (1.34, -6.18, 2.25), 'loin': (4.4, -6.35, .10)}


f.decor('H', portail, cast={'papi_n': dict(nu=True), 'leo8_b': dict(basse=True), 'leo8_c': dict(casquette=True), 'papi': dict(bas=True)})
P('H', 33, va((1.35, -10.4, 1.75), (1.15, -9.9, 1.70), (.85, -5.6, 1.45), 27), papi='repos|repos /calm ~accroupi @pa >leo8', leo8='repos /smile @le >papi')
P('H', '33:Pas-0.1', pres('papi', 1.35, 12, v=.0, lens=35), leo8=None, papi='repos /calm ~accroupi @pa >haut_l')
P('H', '33:Un#1-0.1', epaule('papi', 'leo8', -1, recul=1.5, ecart=1.0, h=.0, lens=27, av=.6), papi='repos /calm ~accroupi @pa >leo8', leo8='repos /think @le >papi')
P('H', '33:long-0.2', duo('papi', 'leo8', 2.2, 0, v=.02, lens=31), papi='repos /triste ~accroupi @pa >haut_l', leo8='repos|gratte /neutral @le >papi')
P('H', 34, pres('papi_n', 1.75, 8, v=-.16, lens=32), papi=None, leo8=None, papi_n='gobelet|repos /smile +gavroche|- ~accroupi @pa >leo8')
P('H', '34:plus-0.1', duo('papi_n', 'leo8_b', 2.1, 0, v=.02, lens=32), papi_n='repos|tend /smile +- ~accroupi @pa >leo8_b', leo8_b='repos /shock ~choc @le >cam')
P('H', 35, pres('leo8_b', 1.20, -4, v=.04, lens=35), papi_n=None, leo8_b='tend|tend /talk ~choc @le >cam')
P('H', 36, pres('papi_n', 1.25, 10, v=-.02, lens=36), leo8_b=None, papi_n='repos|coeur /smile ~accroupi @pa >leo8_b ; [36:pour] repos|repos /triste')
P('H', 37, va((.95, -8.6, 1.35), (.92, -8.25, 1.33), (.88, -6.1, 1.12), 33), papi_n='tend|tend /smile_closed ~accroupi @(.88,-6.0) >cam', leo8_b='tend|tend /neutral @(.90,-6.28) >dos')
P('H', '37:beaucoup-0.1', pres('papi_n', 1.15, 14, v=-.04, lens=37), leo8_b=None, papi_n='coeur|coeur /larme ~accroupi @(.88,-6.0) >cam')
P('H', '37:Et-0.1', va((6.4, -8.6, 1.45), (6.1, -8.4, 1.42), (3.6, -6.35, 1.05), 30), papi_n=None, leo8_c='repos|salut /smile @(2.7,-6.35)->(4.3,-6.35) >cam')
P('H', '37:dessus-0.15', pres('papi_n', 2.0, 0, v=.26, lens=32), leo8_c=None, papi_n='repos|salut /smile ~droit @portail_h >cam')
P('H', 38, pres('leo8_c', 1.35, 6, v=.08, lens=34), papi_n=None, leo8_c='repos|pointe /laugh ~saute @loin >g')
P('H', 39, pres('papi_n', 1.85, 0, v=.26, lens=33), leo8_c=None, papi_n='repos|bras_haut /smile ~droit @portail_h >cam')
P('H', '39:tout-0.1', va((4.9, -8.7, 1.55), (5.2, -8.5, 1.55), (1.0, -5.9, 1.45), 30), papi_n='repos|bras_haut /smile ~droit @portail_h >(4.6,-7.2,1.2)')


# ---------------------------------------------------------------- I : le téléphone ; puis le garage sans lui
f.decor('I', lambda s, f: lieu(s, f, 'entree', heure='soir'), cast={'maman_s': dict(sol=1)})
P('I', 40, va((.75, -1.55, 1.52), (.62, -1.35, 1.50), (.0, .5, 1.34), 29), maman='telephone|repos /shock +tel|- @(.05,.55) >cam')
P('I', '40:Maman-0.1', pres('maman', 1.30, -6, lens=35), maman='gobelet|repos /triste +tel|- >(.3,-.6,1.0)')
P('I', "40:elle-0.1", va((.42, -1.50, 1.05), (.34, -1.28, 1.00), (.05, .35, .72), 30), maman=None, maman_s='repos|repos /larme +tel|- ~assis @(.05,.35,.05) >(.6,-1.2,.2)')
P('G', '40:Papi-0.15', va((3.3, -2.5, 1.55), (3.0, -2.3, 1.52), (-.1, .2, 1.15), 27), leo8=None, papi=None)
P('G', '40:mort-0.1', va((1.7, -2.6, 1.50), (1.5, -2.35, 1.48), (.05, .10, 1.22), 34))


# ---------------------------------------------------------------- J : sous la table
def table(s, f):
    import decor_ecole as DE, decor_mamie_lieux as ML, objets as O
    from decor_village_interieurs import _l
    p = lieu(s, f, 'sous_table'); z = 1.352
    for t, x, a, c in (('1', -.80, '42', '#ffffff'), ('12', -.05, '42:psy-0.1', '#ffe27a'), ('0', .80, '42:Papi-0.1', '#ff9ab8')):
        o = DE.craie('st' + t, t, 0, 0, .46, c, graine=5, y=0); o.rotation_euler = (3.14159, 0, 0); o.location = (x, .05, z); O.montrer(o, f, (a, '43'))
    q = ML.souliers((1.02, 1.05, 0), 0, '#c86ae0', genre='pantoufles', bas='#4a4a68'); O.bouger(q, f, [('44', (1.30, 1.95, 0)), ('44:arrivées', (.72, .80, 0))]); O.montrer(q, f, ('44-0.2', '44:Elle-0.1')); r = _l('lueur', 7, .30, (1, .06, .06), (.52, -.22, 1.30), (0, 0, 0)); O.montrer(r, f, ('44:Elle-0.1', '45:mes'))
    return {**p, 'l': (-.36, .22, .06), 'm': (.52, .20, .06), 'bois': (0, .05, z)}


f.decor('J', table, cast={'leo8': dict(casquette=True, sol=1), 'leo8_b': dict(basse=True, sol=1), 'mamie': dict(deuil=True, sol=1)})
P('J', 41, va((.30, -3.1, .82), (.20, -2.75, .80), (-.05, .5, .72), 27), leo8='repos /neutral ~assis @l >cam')
P('J', '41:personne-0.1', va((-1.0, -.9, .42), (.9, -.9, .42), (.1, 1.5, .28), 30), leo8=None)
P('J', '41:Moi-0.1', pres('leo8', 1.30, 4, v=.12, lens=34), leo8='index_haut|repos /think ~assis @l >cam ; [41:comptais] v|repos /think >(0,-.4,1.3)')
P('J', 42, va((-.35, -1.15, .30), (-.40, -1.05, .32), (-.55, .10, 1.35), 26), leo8=None)
P('J', '42:psy-0.1', va((-.10, -1.15, .30), (-.10, -1.05, .32), (-.10, .10, 1.35), 26))
P('J', '42:Papi-0.1', va((.45, -1.10, .32), (.60, -.90, .38), (.80, .08, 1.35), 28))
P('J', 43, pres('leo8', 1.20, 0, v=.16, lens=36), leo8='repos /neutral ~assis @l >cam')
P('J', '43:reste-0.1', pres('leo8', 1.0, -4, v=.17, lens=37), leo8='repos /triste ~assis @l >cam')
P('J', 44, va((.15, -1.05, .42), (.25, -.75, .42), (.66, 1.0, .20), 32), leo8=None)
P('J', '44:Elle-0.1', va((.20, -2.75, .80), (.16, -2.45, .78), (.10, .25, .64), 31), leo8='repos /triste ~assis @l >(-.4,-1.2,.4)', mamie='repos /triste ~assis @m >leo8')
P('J', '44:sans-0.1', pres('mamie', 1.15, 0, v=.04, lens=35), leo8=None, mamie='repos /smile_closed ~assis @m >leo')
P('J', '44:Je-0.1', pres('leo8', 1.15, 8, v=.16, lens=35), mamie=None, leo8='repos /nervous ~assis @l >(-.4,-1.2,.3)')
P('J', '44:savoir-0.1', va((.20, -2.20, .62), (.16, -2.05, .60), (.10, .25, .56), 35), leo8='repos /triste ~assis @l >(-.3,-1.2,.3)', mamie='repos /calm ~assis @m >leo8')
P('J', 45, pres('leo8_b', 1.15, 4, v=.17, lens=35), leo8=None, mamie=None, leo8_b='visiere|visiere /triste ~assis @l >cam')
P('J', '45:quatorze-0.5', pres('leo8_b', .95, 0, v=.18, lens=37), leo8_b='visiere|visiere /triste ~assis @l >cam')
f.jouer()
