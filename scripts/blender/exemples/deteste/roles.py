"""Persos de la longue « combien chacun te DÉTESTE » : la même tenue dans tous les chapitres (sauf changement voulu dans l'histoire)."""
import json, os

W = {'white': True, 'hairOnWhite': True}
LUNETTES = '#8a4218'   # les lunettes de Papi : grosses, rondes, marron


def P(nom, haut, dessin, x, graine=1, pants='#3a5088', **k):
    d = {'nom': nom, 'o': dict({'jacket': haut, 'pants': pants}, **dessin), 'x': x, 'opts': W, 'graine': graine, 'tient': [None, None]}; d.update(k); return d


def hero(nom='hero', lunettes=True, **k): return P(nom, '#2f9a4a', {'hair': '#3a2416'}, dict({'strings': '#e8f4e8'}, **({'bigGlasses': LUNETTES} if lunettes else {})), 1, **k)
def mamie(nom='mamie', **k): return P(nom, '#a85aa0', {'hair': '#e2e2ea'}, {'bun': True, 'wrinkles': True, 'cardigan': True, 'lashes': True}, 5, '#4a4468', **k)
def maman(nom='maman', **k): return P(nom, '#f0803a', {'hair': '#4a2c1a'}, {'longHair': True, 'lashes': True, 'cardigan': True}, 8, **k)
def zoe(nom='zoe', **k): return P(nom, '#ffc62e', {'hair': '#4a2c1a', 'build': 'kid'}, {'pigtails': True, 'lashes': True, 'strings': '#ffffff'}, 12, '#3f7ac8', **k)
def theo(nom='theo', **k): return P(nom, '#3f8cff', {'hair': '#c8702a', 'hat': 'cap', 'cap': '#e8503a'}, {'strings': '#ffffff'}, 17, '#3a3a52', **k)


def ecrire(fichier, persos, duree, echelle=2, marge=330):
    os.makedirs(os.path.dirname(fichier), exist_ok=True); json.dump({'fps': 24, 'duree': duree, 'echelle': echelle, 'marge': marge, 'persos': persos}, open(fichier, 'w'))


def couleur(n):
    """Couleur du chiffre : vert = presque rien, orange = moyen, rouge = beaucoup."""
    from chiffres_toi import ORANGE, ROUGE, VERT
    return ROUGE if n >= 50 else ORANGE if n >= 10 else VERT
