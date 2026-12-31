"""Persos de la longue « MAMIE » (31/12) : la même allure dans tous les chapitres. « _ » = le même perso à un autre moment (leo_b, papi_v…)."""
import importlib.util, os
_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'peur')
_s = importlib.util.spec_from_file_location('roles_peur', os.path.join(_P, 'roles.py')); RP = importlib.util.module_from_spec(_s); _s.loader.exec_module(RP)
P, ecrire = RP.P, RP.ecrire
VERT, BRUN = '#2f9a4a', '#3a2416'   # Léo : le même vert et les mêmes cheveux à tous les âges
CASQUETTE = '#8a5a34'   # la casquette de Papi : jamais une autre couleur


def bas(n): return {'opts': {**RP.BLANC, 'genoux': n}} if n else {}
def hero(nom='hero', casquette=False, gilet=False, **k): return P(nom, VERT, {'strings': '#e8f4e8', **({'coiffe': {'type': 'gavroche', 'col': CASQUETTE}} if casquette else {}), **({'cardigan': '#c8566a', 'top': VERT} if gilet else {})}, 1, {'hair': BRUN}, '#3a5088', **k)
def leo3(nom='leo3', cartable=False, bebe=False, **k): return P(nom, '#8fd0f0' if bebe else VERT, {'plainTop': True, **({'puree': True} if bebe else {'topStyle': 'sweater', 'stripe': '#fff6e2'}), **({'backpack': '#e8503a'} if cartable else {})}, 1, {'hair': BRUN, 'build': 'kid'}, '#3a5088', **k)
def mamie(nom='mamie', jeune=False, **k): return P(nom, '#c8566a', {'bun': True, 'glasses': True, 'wrinkles': True, 'lashes': True, 'cardigan': '#c8566a', 'top': '#fff0e0'}, 5, {'hair': '#b8a8a0' if jeune else '#dcdce4'}, '#4a4a68', **k)
def papi(nom='papi', bas=False, **k): return P(nom, '#4a7ab0', {'topStyle': 'shirt', 'wrinkles': True, 'moustache': '#c8c8d0', 'coiffe': {'type': 'gavroche', 'col': CASQUETTE, **({'bas': True} if bas else {})}}, 9, {'hair': '#c8c8d0'}, '#6a5a4a', **k)
def maitresse(nom='maitresse', **k): return P(nom, '#ff8a5a', {'ponytail': True, 'lashes': True, 'cardigan': '#ff8a5a', 'top': '#fff6e2', 'earrings': True}, 25, {'hair': '#c8702a'}, '#3a5a9a', **k)
def maman(nom='maman', manteau=True, basse=0, **k):   # basse = assise sur une chaise de maternelle (genoux aux oreilles)
    return P(nom, '#5a6ac0' if manteau else '#7ab8d8', {'hairStyle': 'bob', 'lashes': True, **({'cardigan': '#5a6ac0', 'top': '#9ad8ea'} if manteau else {'topStyle': 'shirt'})}, 31, {'hair': '#5a3420'}, '#7ab8d8', **bas(basse), **k)
def papa(nom='papa', basse=0, **k): return P(nom, '#e8b03a', {'stubble': True, 'topStyle': 'sweater', 'stripe': '#fff6e2'}, 37, {'hair': BRUN}, '#4a4a68', **bas(basse), **k)
def karim3(nom='karim3', **k): return P(nom, '#ff8a2a', {'curls': True, 'morve': True, 'plainTop': True}, 63, {'hair': '#1e1a22', 'build': 'kid'}, '#2f5a8a', **k)
def enzo(nom='enzo', **k): return P(nom, '#4a9af0', {'topStyle': 'sweater', 'stripe': '#ffffff'}, 44, {'hair': '#d8a850', 'build': 'kid'}, '#5a5a78', **k)


HAUTS = ('#e8503a', '#ffc62e', '#8a5ad0', '#4fc0b0', '#ff8ab0', '#6ac85a', '#ff9a4a', '#5a7ae0', '#e86a9a', '#c8d04a')
CHEVEUX = ('#6a4a2a', '#2a1a1a', '#e0b050', '#a84a22', '#4a3018', '#d88a3a', '#1e1a22')


def habitant(i, nom=None, **k):
    """Les autres élèves de la classe (h01 à h18) : fille un sur deux, coiffure, haut et couleur de cheveux jamais pareils que le voisin."""
    x = dict((({'pigtails': True}, {'ponytail': True}, {'hairStyle': 'bob'}, {'longHair': True}, {'bun': True})[(i // 2) % 5]) if i % 2 else ({}, {'curls': True}, {}, {'glasses': True})[(i // 2) % 4]); x['lashes'] = i % 2 == 1
    x.update(({'plainTop': True}, {'topStyle': 'sweater', 'stripe': '#fff6e2'}, {'cardigan': HAUTS[i % 10], 'top': '#fff6e2'} if i % 2 else {'strings': '#ffffff'}, {'topStyle': 'shirt'})[(i // 3) % 4])
    if i % 7 == 6: x['glasses'] = True
    return P(nom or f'h{i:02d}', HAUTS[i % 10], x, 100 + i * 7, {'hair': CHEVEUX[(i * 3) % 7], 'build': 'kid'}, ('#4a5478', '#5a4a68', '#3a5088', '#7a4a5a')[i % 4], **k)


TAILLE = {'hero': 1.24, 'leo3': .72, 'mamie': 1.08, 'papi': 1.20, 'maitresse': 1.18, 'maman': 1.18, 'papa': 1.32, 'karim3': .76, 'enzo': .70}
def taille_habitant(i): return (.74, .78, .72, .76, .80)[i % 5]
def enfant(n): return n.split('_')[0] in ('leo3', 'karim3', 'enzo') or (n[:1] == 'h' and n[1:].isdigit())
