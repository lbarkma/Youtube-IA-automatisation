"""Persos de la longue « Et Si Tu Faisais PEUR À Toute La VILLE » : la même allure dans tous les chapitres."""
import json, os

ORANGE = '#ff8a2a'   # l'écharpe à pompons : l'indice qui innocente Papa, jamais une autre couleur
BLANC = {'white': True, 'hairOnWhite': True}


def P(nom, haut, x=None, graine=1, o=None, pants='#4a5478', **k):
    """Un perso au format de cartes_toi.js : couleur du haut, options de toi2d (x), coiffure et carrure (o)."""
    d = {'nom': nom, 'o': dict({'jacket': haut, 'pants': pants}, **(o or {})), 'x': x or {}, 'opts': BLANC, 'graine': graine, 'tient': [None, None]}
    d.update(k)
    return d


def hero(nom='hero', sacoche=True, casquette=False, **k): return P(nom, '#2f9a4a', {'strings': '#e8f4e8', **({'sacoche': True} if sacoche else {}), **({'coiffe': {'type': 'casquette', 'grande': True}} if casquette else {})}, 1, {'hair': '#3a2416'}, '#3a5088', **k)
def ines(nom='ines', **k): return P(nom, '#3a6fc8', {'ponytail': True, 'lashes': True, 'cardigan': '#3a6fc8', 'top': '#fff6e2'}, 4, {'hair': '#2a1812'}, '#4a4a68', **k)
def sandrine(nom='sandrine', jeune=False, **k): return P(nom, '#f4f1ea', {'bun': True, 'lashes': True, 'torse': 'tablier', **({} if jeune else {'wrinkles': True})}, 7, {'hair': '#7a4a2a' if jeune else '#5a3420'}, '#7a5a48', **k)
def tom(nom='tom', casquette=False, **k): return P(nom, '#f2c12e', {'curls': True, **({'coiffe': {'type': 'casquette', 'grande': True}} if casquette else {})}, 12, {'hair': '#5a3420', 'build': 'kid'}, '#3a5a9a', **k)
def vasseur(nom='vasseur', jeune=False, echarpe=True, **k): return P(nom, '#c8a878', {'pardessus': True, 'moustache': '#5a4a40' if jeune else '#8a8a90', **({} if jeune else {'wrinkles': True, 'tricolore': echarpe})}, 17, {'hair': '#5a4a40' if jeune else '#8a8a90'}, '#4a4a5e', **k)
def rose(nom='rose', chaud=False, buee=False, **k):   # chaud=True : la dernière visite, robe à fleurs et plus de bonnet
    if chaud: return P(nom, '#e8709a', {'bun': True, 'glasses': True, 'wrinkles': True, 'lashes': True, 'robe': True, 'plainTop': True, **({'buee': True} if buee else {})}, 21, {'hair': '#e8e8ec'}, '#e8709a', **k)
    return P(nom, '#a85a7a', {'glasses': True, 'wrinkles': True, 'lashes': True, 'pardessus': True, 'coiffe': {'type': 'bonnet', 'col': '#4fb4a8'}}, 21, {'hair': '#e8e8ec'}, '#6a5478', **k)
def papa(nom='papa', jeune=False, enfant=False, **k):   # jeune = le visage du héros, à l'identique ; aujourd'hui vingt ans de plus (rides, barbe naissante)
    return P(nom, '#3a4a6a', {'echarpe': ORANGE, **({} if jeune or enfant else {'wrinkles': True, 'stubble': True})}, 1, {'hair': '#3a2416', **({'build': 'kid'} if enfant else {})}, '#3a5088', **k)
def ombre(nom='ombre', **k): return P(nom, '#1c1638', {'topStyle': 'zip'}, 3, {'hair': '#120e26'}, '#16112e', **k)   # le Didier que toute la ville imagine : vu de dos, une silhouette, sans écharpe
def maman(nom='maman', **k): return P(nom, '#e8763a', {'longHair': True, 'lashes': True, 'cardigan': '#e8763a', 'top': '#fff6e2'}, 25, {'hair': '#3a2416'}, '#4a4a68', **k)
def gendarme(nom='gendarme', **k): return P(nom, '#2f4486', {'topStyle': 'uniform', 'coiffe': {'type': 'kepi'}}, 31, {'hair': '#2a2a2a'}, '#2a2f55', **k)
def marchand(nom='marchand', **k): return P(nom, '#d8543a', {'torse': 'tablier', 'mustache': '#c87a2a'}, 36, {'hair': '#c87a2a'}, '#4a4a5e', **k)
def coiffeur(nom='coiffeur', **k): return P(nom, '#e8a8c8', {'curls': True}, 41, {'hair': '#2a2a2a'}, '#2a2f45', **k)
def morel(nom='morel', **k): return P(nom, '#3a3a44', {'topStyle': 'zip', 'stubble': True}, 47, {'hair': '#2a2a2a'}, '#2a2f45', **k)


TAILLE = {'hero': 1.24, 'ombre': 1.40, 'ines': 1.20, 'sandrine': 1.22, 'tom': .88, 'vasseur': 1.30, 'rose': 1.06, 'papa': 1.42, 'maman': 1.24, 'gendarme': 1.26, 'marchand': 1.22, 'coiffeur': 1.24, 'morel': 1.40}   # Papa et Morel dépassent tout le monde


def enfant(n): return n.split('_')[0] == 'tom' or n == 'papa_e' or (n[:1] == 'h' and n[1:].isdigit() and int(n[1:]) % 11 == 3)


def taille_habitant(i): return .84 if i % 11 == 3 else (1.16, 1.24, 1.20, 1.28, 1.18, 1.26, 1.22)[i % 7]


HAUTS = ('#e2604a', '#3f8ed0', '#f2b83a', '#54a868', '#9a6cc8', '#e88aa8', '#4ab0a8', '#d0885a', '#6a7ac8', '#c8b04a', '#b8506a', '#7a9a48')
CHEVEUX = ('#3a2416', '#8a5a2e', '#2a2a2e', '#c89a4a', '#a84a22', '#b8b8c0', '#5a3420', '#e8e8ec')


def habitant(i, nom=None, **k):
    """Figurant n° i de Valbrume : âge, coiffure, haut et bas tirés de son numéro, jamais deux voisins pareils."""
    fille, vieux, enfant = i % 2 == 1, i % 8 in (5, 7), i % 11 == 3
    x = {'lashes': fille, 'wrinkles': vieux and not enfant}
    x.update(({'longHair': True}, {'bun': True}, {'ponytail': True}, {'hairStyle': 'bob'})[(i // 2) % 4] if fille else ({}, {'curls': True}, {}, {'mustache': CHEVEUX[i % 8]})[(i // 2) % 4])
    x.update(({}, {'topStyle': 'zip'}, {'pardessus': True}, {'topStyle': 'shirt'}, {'glasses': True}, {'coiffe': {'type': 'bonnet', 'col': HAUTS[(i + 5) % 12]}})[i % 6])
    if enfant: x.pop('mustache', None)
    return P(nom or f'h{i:02d}', HAUTS[i % 12], x, 60 + i * 7, {'hair': CHEVEUX[i % 8], **({'build': 'kid'} if enfant else {})}, ('#4a5478', '#5a4a48', '#3a5088', '#4a4a5e', '#6a5a78')[i % 5], **k)


def ecrire(fichier, persos, duree, echelle=2, marge=330, fps=24):
    os.makedirs(os.path.dirname(fichier), exist_ok=True)
    json.dump({'fps': fps, 'duree': duree, 'echelle': echelle, 'marge': marge, 'persos': persos}, open(fichier, 'w'))
