"""Persos de la longue « dernier humain dans un monde de robots » : la même allure dans tous les chapitres."""
import json, os

W = {'white': True, 'hairOnWhite': True}
GRIS = '#8f9cba'   # la peinture grise du héros


def P(nom, haut, x, graine=1, o=None, pants='#4a5478', opts=None, **k):
    d = {'nom': nom, 'o': dict({'jacket': haut, 'pants': pants}, **(o or {})), 'x': x, 'opts': opts or {'white': True}, 'graine': graine, 'tient': [None, None]}; d.update(k); return d


def robot(nom, metal, graine, o=None, x=None, habit=None, pants=None, **r):
    """Un robot : couleur du métal, puis les options de toi2d (forme, dessus, coiffe, torse…). parle=, geste=, expr=… vont au perso."""
    perso = {k: r.pop(k) for k in ('parle', 'geste', 'expr', 'tient_t', 'marche', 'marche_t', 'jambes', 'dos', 'mode', 'joue') if k in r}
    return P(nom, habit or metal, dict({'robot': dict({'metal': metal}, **r)}, **(x or {})), graine, dict({'hat': None, 'boots': '#5a6488'}, **(o or {})), pants or '#6a7498', **perso)


def hero(nom='hero', deguise=True, passoire=None, ombre=False, collier=None, **k):   # sweat vert de la chaîne ; déguisé = passoire + peinture + carton
    x = {'strings': '#e8f4e8'}
    if deguise: x.update(passoire='#9aa7bf', peinture=GRIS, carton=True)
    if passoire is not None: x['passoire'] = passoire and '#9aa7bf'
    if collier: x['collier'] = collier   # '12' (la clé de sa consigne) ou 'reveil'
    if ombre: x.update(passoire='#aba9a2', peinture='#a5a199')   # à l'ombre, le ciel bleuit tout : gris plus chaud, sinon le visage paraît bleu
    return P(nom, '#2f9a4a', x, 1, {'hair': '#3a2416'}, '#3a5088', W, **k)
def maman(nom='maman', **k): return robot(nom, '#ff8a7a', 8, x={'lashes': True}, plaque='#fff1e8', forme='dome', dessus='ressort', torse='tablier', voyant='#ffd23a', **k)
def puce(nom='puce', **k): return robot(nom, '#ffd23a', 12, o={'build': 'kid'}, x={'lashes': True}, plaque='#fffbe6', dessus='couettes', voyant='#ff6fa0', **k)
def turbine(nom='turbine', **k): return robot(nom, '#a07af0', 21, x={'lashes': True}, plaque='#f6f0ff', forme='dome', coiffe='paille', dessus='helice', voyant='#ff5a8a', **k)
def klaxon(nom='klaxon', **k): return robot(nom, '#4f9af0', 17, plaque='#eaf5ff', coiffe='kepi', klaxon=True, habit='#3558c0', pants='#2a3a8a', **k)
def boulon(nom='boulon', **k): return robot(nom, '#f0964a', 31, plaque='#fff3e0', forme='tv', coiffe='toque', moustache='#8a4218', habit='#fff6ea', **k)
def inspecteur(nom='inspecteur', chapeau=True, gants=True, **k):   # au portique il enlève un gant, l'autre, puis le chapeau : trois tenues
    return robot(nom, '#7a84a8', 41, plaque='#e6eaf4', coiffe='melon' if chapeau else None, torse='manteau', habit='#4a4f78', pants='#2d3152', voyant='#e8203a', gant='#3a3f5c' if gants else '#ffffff', **k)
def inspecteur_humain(nom='humain11', **k):   # sous la coque : un homme, cheveux en pétard, clé 11 au cou, encore ses gants jusqu'à ce qu'il les enlève
    return P(nom, '#4a4f78', {'torse': 'manteau', 'collier': '11', 'petard': True, 'nezRouge': True, 'stubble': True}, 43, {'hair': '#6a5a4a'}, '#2d3152', W, **k)
def cric(nom='cric', **k): return robot(nom, '#4fc0a0', 47, plaque='#eafff6', coiffe='casquette', habit='#3f7ac8', pants='#34549a', voyant='#ffc62e', **k)
def ampoule(nom='ampoule', gel=False, **k): return robot(nom, '#e8c25a', 53, x={'glasses': True}, plaque='#fffbe8', dessus='ampoule', habit='#fdfcf6', pants='#8a5a3a', gel=gel, **k)
def lea(nom='lea', collier=None, **k): return robot(nom, '#e4daf2', 59, x={'lashes': True, **({'collier': collier} if collier else {})}, plaque='#ffeef4', forme='dome', dessus='antenne', habit='#ff8fb8', pants='#5a6ad0', voyant='#ff5a9a', meche='#a8542a', **k)   # la mèche rousse qui dépasse = l'indice


TEINTES = ('#ff7a6a', '#5ac8e8', '#ffb83a', '#7ed98a', '#c08af0', '#ff9ac0', '#6a9af0', '#e8d25a', '#4ad0b0', '#f0a070')


def passant(i, nom=None, **k):
    """Robot figurant n° i : dix couleurs, trois têtes, cinq coiffes, jamais deux voisins pareils."""
    return robot(nom or f'passant{i}', TEINTES[i % 10], 50 + i * 7, forme=('boite', 'dome', 'tv')[i % 3], dessus=('antenne', 'helice', None, 'ampoule', 'antenne', 'couettes', None)[i % 7], coiffe=(None, None, 'paille', None, None, None, 'paille')[i % 7], voyant=TEINTES[(i + 4) % 10], x={'lashes': i % 3 == 1}, **k)


def ecrire(fichier, persos, duree, echelle=2, marge=330):
    os.makedirs(os.path.dirname(fichier), exist_ok=True); json.dump({'fps': 24, 'duree': duree, 'echelle': echelle, 'marge': marge, 'persos': persos}, open(fichier, 'w'))


def figurants(tmp='/tmp/dh_foule'):
    """Vingt robots figurants dessinés une seule fois (foule), partagés par tous les chapitres."""
    import subprocess
    if not os.path.isdir(tmp + '/f19'):
        ecrire(tmp + '.json', [passant(i, f'f{i:02d}', geste=[[0, ('repos', 'coeur', 'repos', 'mains_hanches')[i % 4]]], expr=[[0, ('smile', 'neutral', 'content')[i % 3]]]) for i in range(20)], 1 / 24, 1)
        subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../cartes_toi.js'), tmp + '.json', tmp], check=True)
    return tmp
