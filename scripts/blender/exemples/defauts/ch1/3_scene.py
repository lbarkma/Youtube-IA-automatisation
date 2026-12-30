# Chapitre 1 (scènes 0 et 1) : tu vends ton retard, et une demi-heure après tu es en avance au travail. Voir scripts/blender/mise_en_scene.py.
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI.parents[2]), str(ICI.parent), str(ICI.parents[1] / 'peur')]
import commun as CO
import lieux as L
import roles as RO
from mise_en_scene import Film, duo, epaule, fixe, objet, pres, va
f = Film(__file__, RO); P = f.plan

PORTE = -102   # degrés d'une porte ouverte
BOC = (-.18, 1.04, .99); HB = .46; ETA = (1.22, 2.70, 1.46)   # le bocal ouvert sur le comptoir ; la place du bocal « RETARD » sur l'étagère


def boutique(s, f):
    import bpy, decor_defauts as DD, objets as O
    p = DD.boutique(s.sc, trou=((1.22, 1.46), (1.05, 1.46), (1.38, 1.46))); DD.lumiere(s.sc, 'jour'); DD.bocal_vide(BOC, HB)
    r = O.retard((BOC[0], BOC[1], 1.012), 1.28, 0); O.montrer(r, f, ('3:petite', 'E4')); z = 1.012
    O.saute(r, f, [('3:petite', (BOC[0], BOC[1], 1.95)), ('3:petite+0.42', (BOC[0], BOC[1], z)), ('3:petite+0.70', (BOC[0], BOC[1], z)), ('3:petite+0.86', (BOC[0], BOC[1], z))]); O.souffle_court(r, f, '3:petite+0.9', 'E4', 1.28)
    b = O.rangees_billets((.40, .835, .995), 1, 9, .25, cap=0); O.montrer(b, f, ('3:deux', 'E3'))
    w2, c2 = (.62, .40, 1.40), (.62, -.50, 1.52); mp = L.ecran('mot', O.mot_proprio(), .62, .465, w2, c2, .4); O.montrer(mp, f, ('4:propriétaire-0.1', '4:lundi-0.1'))
    return {**p, 'mot': w2, 'mot_c': c2, 'boc': (BOC[0], BOC[1], BOC[2] + .22), 'eta': (ETA[0], ETA[1], ETA[2] + .18), 'client': (-.18, .28, 0), 'bas': (-.18, .34, -.62), 'derr': (.10, 1.86, 0), 'main': (1.86, 2.02, 0), 'mur': (1.75, 7, 1.6)}


f.decor('A', boutique)
f.groupe('clients', ['h05', 'h06', 'h08', 'h09'])
# ---- 0 : la boutique. Tu vends ton retard
P('A', 0, va((1.30, 2.05, 1.70), (1.05, 1.82, 1.66), (-.16, .45, 1.58), 28), hero='gobelet|gobelet /gonfle ~penche @client >boc')
P('A', '0:VENDRE', va((.55, -2.75, 2.05), (.40, -2.35, 1.95), (-.10, 1.9, 1.55), 23, fstop=9), hero='repos /smile @(-.95,.15) >dame', dame='repos /smile_closed @derr >hero')
P('A', 1, va((-1.75, 1.85, 1.75), (-1.55, 1.70, 1.72), (-.10, .62, 1.50), 30), hero='gobelet|gobelet /gonfle ~penche @client >boc', dame=None)
P('A', '1:mettre', va((.62, 1.72, 1.50), (.50, 1.60, 1.48), (-.20, .60, 1.46), 38), hero='gobelet|gobelet /gonfle ~penche @client >boc')
P('A', '1:sauf', va((-.10, 2.10, 1.28), (-.12, 1.92, 1.27), (-.18, .34, 1.24), 38), hero='repos /shock ~droit @bas >boc')
P('A', '1:rien', va((-.75, 2.05, 1.40), (-.68, 1.92, 1.39), (-.18, .40, 1.28), 36), hero='repos /think @bas >dame')
P('A', 2, pres('dame', 1.85, -8, lens=33), hero=None, dame='bras_croises /smile_closed @derr >hero')
P('A', '2:Les', epaule('hero', 'dame', 1, lens=30), hero='hausse /think @client >dame', dame='index_haut|croise_b /smug >hero')
P('A', 3, va((1.9, 2.2, 1.95), (1.8, 2.1, 1.92), (-.2, .5, 1.35), 27), hero='repos|joue /tired ~fatigue @client >boc', dame=None)
P('A', '3:petite-0.12', objet((BOC[0], BOC[1], 1.26), 1.25, 8, 6, lens=36, av=.10), hero=None)
P('A', '3:essoufflée', objet((BOC[0], BOC[1], 1.15), .74, -6, 7, lens=40, av=.10), hero=None)
P('A', '3:Et', duo('dame', 'hero', 2.3, 62, lens=29, v=-.18), dame='tend|repos /smile_closed +liasse50|- @derr >hero', hero='repos /shock @client >dame')
P('A', '3:deux', va((.50, .22, 1.70), (.47, .34, 1.62), (.36, .92, 1.02), 36), hero=None, dame=None)
P('A', '3:devant', pres('hero', 1.45, 168, lens=36), hero='joues /laugh @client >cam', dame=None)
P('A', 4, pres('hero', 1.45, 16, h=-.05, lens=34), hero='gobelet|gobelet /smile +liasse50|proprio @(-.95,-.35) >g', dame=None, inconnu=None)
P('A', '4:propriétaire-0.1', va((.62, -.62, 1.54), (.62, -.50, 1.52), (.62, .40, 1.40), 44), hero=None)
P('A', '4:lundi-0.1', va((.95, 2.0, 1.72), (.85, 1.85, 1.70), (-.95, -.35, 1.52), 38), hero='joues /shock ~choc +-|- @(-.95,-.35) >cam')
P('A', '4:Donc', pres('hero', 1.35, 6, lens=36), hero='gobelet|pouce /grin +liasse50|- @(-.95,-.35) >cam')
P('A', '4:files-0.1', va((.95, 1.9, 2.0), (.75, 1.7, 1.95), (-.4, -1.3, 1.15), 24, fstop=8), hero='gobelet|repos /laugh +liasse50|- @(-.30,-.35)=>(-.85,-2.1) >d')


def cafe(s, f):
    p = L.cafe(s, f, barres=12); p['horloge'].mettre('1:59'); return p


f.decor('B', cafe, cast={'hero': dict(tablier=True)})
# ---- 1 : en avance. Le canard, une dernière fois
P('B', 5, va((-2.6, 2.2, 1.95), (-2.3, 1.9, 1.90), (-.1, -1.5, 1.28), 25, fstop=8), hero='salut|repos /smile ~droit @(-.62,-1.15)->(-.65,-.50) >bruno', h05='repos /smile ~assis @a_k_e >hero', h06='repos /neutral ~assis @a_t3_o >hero', h09='repos /smile ~assis @a_t3_e >hero')
P('B', '5:treize-0.1', objet('hor', 1.35, 6, -8, lens=42, av=.12), hero=None, clients=None)
P('B', '5:déjà-0.15', pres('hero', 1.5, 186, lens=34), hero='mains_hanches /smug ~droit @(-.65,-.55) >cam')
P('B', '5:tablier-0.1', pres('hero', 1.6, 178, v=-.30, lens=33), hero='pouce|pouce /grin >cam')
P('B', 6, va((-1.55, -.9, 1.75), (-1.35, -.6, 1.75), (-.75, 1.0, 1.55), 30), hero=None, bruno='gobelet|gobelet /stern +montre|montre ~droit @(-.75,.72) >cam')
P('B', '6:montre', pres('bruno', 1.2, 8, lens=36, v=-.24), bruno='gobelet|gobelet /shock')
P('B', '6:secoue-0.2', pres('bruno', 1.4, -6, lens=35, v=-.10), bruno='oreille|gobelet /think +montre|montre >cam ; [6:secoue+0.10] gobelet|oreille /shock +montre|montre ; [6:secoue+0.42] oreille|gobelet /stern +montre|montre ; [6:secoue+0.72] gobelet|oreille /shock +montre|montre')
P('B', 7, pres('bruno', 1.2, 4, lens=37), bruno='gobelet|gobelet /stern +montre|montre >cam')
P('B', 8, va((.55, .35, 1.62), (.75, .50, 1.60), (2.35, 1.95, 1.50), 34), jade='lit|lit /neutral +-|livre ~assis @a_n >(2.0,1.2,.9) ; [8:lève+0.1] repos|lit /shock +-|livre >hero', bruno=None)
P('B', '8:habitude-0.2', va((.75, .60, 1.62), (.85, .70, 1.60), (2.35, 1.95, 1.52), 38), jade='repos|lit /grin +-|livre ~assis @a_n >hero')
P('B', 9, va((.95, .75, 1.60), (1.02, .82, 1.59), (2.35, 1.95, 1.54), 40), jade='menton|repos /smile +-|livre ~assis @a_n >hero')
P('B', 10, pres('hero', 1.5, 196, lens=34), hero='hausse /grin ~droit @(-.65,-.55) >bruno', bruno=None, jade=None)
P('B', '10:ascenseur-0.2', epaule('bruno', 'hero', 1, ecart=1.45, recul=1.7, lens=32), hero='supplie /laugh >bruno', bruno='repos|repos /stern @(-.75,.72) >hero')
P('B', 11, pres('bruno', 1.5, 10, lens=35), bruno='bras_croises /stern +- >hero', hero=None)
P('B', 12, pres('hero', 1.25, 188, lens=38), hero='index_haut /calm >bruno', bruno=None)
P('B', 13, va((-2.9, 2.6, 2.1), (-2.7, 2.3, 2.05), (.3, -1.5, 1.2), 24, fstop=8), hero='repos /smile @(-.65,-.55) >bruno', h05='coeur /laugh ~assis @a_k_e >hero', h06='coeur /laugh ~assis @a_t3_o >hero', h09='mains_bouche /laugh ~assis @a_t3_e >hero', bruno=None)
P('B', '13:sauf', pres('bruno', 1.2, 0, lens=38), bruno='repos /stern @(-.75,.72) >hero', hero=None, clients=None)
P('B', 14, va((-1.35, 1.35, 1.75), (-1.15, 1.55, 1.78), (.05, 3.2, 1.80), 32), bruno='tend|repos /calm @(.62,2.80) >ard')
P('B', '14:retard', objet('ard', 1.35, -4, 2, lens=42, av=.10), bruno=None)
P('B', '14:Au', pres('bruno', 1.5, -28, lens=34), bruno='index_haut|repos /stern @(.62,2.80) >cam')
P('B', '14:rendais', pres('hero', 1.3, 190, lens=36), hero='mains_hanches /smug @(-.65,-.55) >bruno', bruno=None)
P('B', 15, pres('hero', 1.5, 176, lens=34), hero='pouce /grin @(-.65,-.55) >cam')
P('B', '15:vendre-0.3', va((-2.6, 2.2, 1.95), (-2.95, 2.55, 2.10), (.1, -1.3, 1.25), 25, fstop=8), hero='victoire /laugh @(-.65,-.55) >cam', h05='coeur /laugh ~assis @a_k_e >hero', h06='coeur /laugh ~assis @a_t3_o >hero', h09='mains_bouche /laugh ~assis @a_t3_e >hero')
f.jouer()
