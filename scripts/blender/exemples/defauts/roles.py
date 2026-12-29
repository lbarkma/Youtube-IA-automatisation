"""Persos de la longue « Et Si Tu Pouvais VENDRE Tes DÉFAUTS ? » : la même allure dans tous les chapitres."""
import os, sys
_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'peur'); sys.path.append(_P)
import importlib.util
_s = importlib.util.spec_from_file_location('roles_peur', os.path.join(_P, 'roles.py')); RP = importlib.util.module_from_spec(_s); _s.loader.exec_module(RP)
P, habitant, ecrire, taille_habitant = RP.P, RP.habitant, RP.ecrire, RP.taille_habitant


def hero(nom='hero', chaussettes=False, tablier=False, **k): return P(nom, '#2f9a4a', {'strings': '#e8f4e8', **({'torse': 'tablier'} if tablier else {})}, 1, {'hair': '#3a2416', **({'boots': 'chaussettes'} if chaussettes else {})}, '#3a5088', **k)
def malo(nom='malo', cle='12', **k): return P(nom, '#f07a2a', {'curls': True, **({'collier': cle} if cle else {})}, 14, {'hair': '#5a3420'}, '#3a5a9a', **k)   # cle = ce que dit l'étiquette du double : « 12 », c'est ta porte
def adrien(nom='adrien', cle=None, **k): return P(nom, '#f4f1ea', {'topStyle': 'shirt', **({'collier': cle} if cle else {})}, 23, {'hair': '#a8743a'}, '#3a4468', **k)
def dame(nom='dame', **k): return P(nom, '#2f8f8a', {'bun': True, 'glasses': True, 'wrinkles': True, 'lashes': True, 'cardigan': '#2f8f8a', 'top': '#ffe9c8'}, 33, {'hair': '#c8c8d4'}, '#5a4a78', **k)
def jade(nom='jade', **k): return P(nom, '#8a5ac8', {'hairStyle': 'bob', 'lashes': True, 'cardigan': '#8a5ac8', 'top': '#fff6e2'}, 41, {'hair': '#2a1f34'}, '#4a4a68', **k)
def bruno(nom='bruno', **k): return P(nom, '#3a3a4a', {'moustache': '#2a2a2a', 'torse': 'tablier'}, 52, {'hair': '#2a2a2a'}, '#4a4a5e', **k)
def inconnu(nom='inconnu', **k): return P(nom, '#1c1638', {'topStyle': 'shirt'}, 3, {'hair': '#120e26'}, '#16112e', **k)   # celui qui achète tout : une silhouette, vue de dos


TAILLE = {'hero': 1.24, 'malo': 1.26, 'adrien': 1.30, 'inconnu': 1.30, 'dame': 1.12, 'jade': 1.20, 'bruno': 1.32}
def enfant(n): return False
