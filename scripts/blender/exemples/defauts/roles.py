"""Persos de la longue « Et Si Tu Pouvais VENDRE Tes DÉFAUTS ? » : la même allure dans tous les chapitres."""
import os, sys
_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'peur'); sys.path.append(_P)
import importlib.util
_s = importlib.util.spec_from_file_location('roles_peur', os.path.join(_P, 'roles.py')); RP = importlib.util.module_from_spec(_s); _s.loader.exec_module(RP)
P, habitant, ecrire, taille_habitant = RP.P, RP.habitant, RP.ecrire, RP.taille_habitant


def hero(nom='hero', chaussettes=False, tablier=False, pyjama=False, pansements=False, cle=None, **k): return P(nom, '#8fc4f0' if pyjama else '#2f9a4a', {'strings': '#e8f4e8', **({'torse': 'tablier'} if tablier else {}), **({'topStyle': 'shirt', 'rayures': '#ffffff'} if pyjama else {}), **({'pansements': True} if pansements else {}), **({'collier': cle} if cle else {})}, 1, {'hair': '#3a2416', **({'boots': 'chaussettes'} if chaussettes else {})}, '#8fc4f0' if pyjama else '#3a5088', **k)
def malo(nom='malo', cle='12', pyjama=False, chaussettes=False, **k): return P(nom, '#ff9a4a' if pyjama else '#f07a2a', {'curls': True, **({'topStyle': 'shirt', 'rayures': '#fff2d8'} if pyjama else {}), **({'collier': cle} if cle else {})}, 14, {'hair': '#5a3420', **({'boots': 'chaussettes'} if chaussettes else {})}, '#ff9a4a' if pyjama else '#3a5a9a', **k)   # cle = ce que dit l'étiquette du double : « 12 », c'est ta porte ; « 13@#3f8cff » = celle d'Adrien, ficelle bleue
def adrien(nom='adrien', cle=None, chaussettes=False, pansements=False, **k): return P(nom, '#f4f1ea', {'topStyle': 'shirt', **({'collier': cle} if cle else {}), **({'pansements': True} if pansements else {})}, 23, {'hair': '#a8743a', **({'boots': 'chaussettes'} if chaussettes else {})}, '#3a4468', **k)
def dame(nom='dame', manteau=False, **k): return P(nom, '#7a4a8a' if manteau else '#2f8f8a', {'bun': True, 'glasses': True, 'wrinkles': True, 'lashes': True, **({'pardessus': True} if manteau else {'cardigan': '#2f8f8a', 'top': '#ffe9c8'})}, 33, {'hair': '#c8c8d4'}, '#5a4a78', **k)
def jade(nom='jade', **k): return P(nom, '#8a5ac8', {'hairStyle': 'bob', 'lashes': True, 'cardigan': '#8a5ac8', 'top': '#fff6e2'}, 41, {'hair': '#2a1f34'}, '#4a4a68', **k)
def bruno(nom='bruno', **k): return P(nom, '#3a3a4a', {'moustache': '#2a2a2a', 'torse': 'tablier'}, 52, {'hair': '#2a2a2a'}, '#4a4a5e', **k)
def inconnu(nom='inconnu', **k): return P(nom, '#1c1638', {'topStyle': 'shirt'}, 3, {'hair': '#120e26'}, '#16112e', **k)   # celui qui achète tout : une silhouette, vue de dos

def karim(nom='karim', **k): return P(nom, '#f2b81e', {'topStyle': 'zip', 'inner': '#3a3a4a', 'coiffe': {'type': 'bonnet', 'col': '#d8402e'}}, 63, {'hair': '#1e1a22'}, '#2a2f55', **k)
def vendeur(nom='vendeur', **k): return P(nom, '#a8543a', {'pardessus': True, 'mustache': '#3a2a22', 'coiffe': {'type': 'paille'}}, 71, {'hair': '#3a2a22'}, '#5a4a3a', **k)
def proprio(nom='proprio', **k): return P(nom, '#6a4a8a', {'topStyle': 'uniform', 'glasses': True, 'wrinkles': True, 'mustache': '#d8d8e0'}, 77, {'hair': '#d8d8e0'}, '#3a3448', **k)
def papa(nom='papa', **k): return P(nom, '#5a9ac8', {'stubble': True, 'topStyle': 'sweater', 'stripe': '#fff6e2'}, 81, {'hair': '#6a4a2a'}, '#5a4a48', **k)   # le papa de sept enfants
def gosse(nom='gosse', **k): i = int(nom.split('_')[1]) if '_' in nom else 0; return P(nom, ('#ffc62e', '#e8503a', '#4fc05a')[i % 3], ({'curls': True}, {'ponytail': True, 'lashes': True}, {})[i % 3], 90 + i, {'hair': ('#6a4a2a', '#8a5a2e', '#4a3018')[i % 3], 'build': 'kid'}, '#4a5478', **k)


TAILLE = {'hero': 1.24, 'malo': 1.26, 'adrien': 1.30, 'inconnu': 1.30, 'dame': 1.12, 'jade': 1.20, 'bruno': 1.32, 'karim': 1.28, 'vendeur': 1.34, 'proprio': 1.30, 'papa': 1.34, 'gosse': .80}
def enfant(n): return n.split('_')[0] == 'gosse' or (n[:1] == 'h' and n[1:].isdigit() and int(n[1:]) % 11 == 3)
