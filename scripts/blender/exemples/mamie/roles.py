"""Persos de la longue « MAMIE » (31/12) : la même allure dans tous les chapitres. « _ » = le même perso à un autre moment (leo_b, papi_v…)."""
import importlib.util, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'peur')
_s = importlib.util.spec_from_file_location('roles_peur', os.path.join(_P, 'roles.py')); RP = importlib.util.module_from_spec(_s); _s.loader.exec_module(RP)
P, ecrire = RP.P, RP.ecrire
import leo as LEO   # Léo : défini une seule fois pour toutes les vidéos
LEO.CHAUVE = False   # vidéo publiée le 02/01/2027, avant « Léo est chauve » : ici il garde ses cheveux. Ne pas recopier cette ligne ailleurs
VERT, BRUN = LEO.VERT, LEO.BRUN
CASQUETTE = '#8a5a34'   # la casquette de Papi : jamais une autre couleur


TAILLEUR = {'genoux': 1, 'tailleur': True}   # assis par terre
def bas(n): return {'opts': {**RP.BLANC, 'genoux': n}} if n else {}
def coif(basse=False): return {'coiffe': {'type': 'gavroche', 'col': CASQUETTE, **({'bas': True} if basse else {})}}
def hero(nom='hero', casquette=False, basse=False, gilet=False, noir=False, sac=False, sol=0, **k):
    """Léo à 22 ans. casquette (basse = visière sur les yeux) ; gilet = celui de Mamie sur son sweat ; noir = tout en noir avec un bonnet (la nuit de garde) ; sol = assis par terre."""
    d = LEO.leo('adulte', nom, {**(coif(basse) if casquette or basse else {}), **({'cardigan': '#c8566a', 'top': VERT} if gilet else {}), **({'coiffe': {'type': 'bonnet', 'col': '#2a2840'}, 'topStyle': 'zip'} if noir else {}), **({'backpack': '#3f8ed0'} if sac else {})}, **({'haut': '#26243a'} if noir else {'haut': '#c8566a'} if gilet else {}), **k)
    if sol: d['opts'] = {**d['opts'], **TAILLEUR}
    return d
def leo8(nom='leo8', casquette=False, basse=False, sol=0, **k):
    d = LEO.leo('petit', nom, coif(basse) if casquette or basse else {}, **k)
    if sol: d['opts'] = {**d['opts'], **TAILLEUR}
    return d
def leo3(nom='leo3', cartable=False, bebe=False, essai=False, **k): return LEO.leo('bebe' if bebe else 'petit', nom, {**({'puree': True} if bebe else {}), **({'bigGlasses': '#3a3f58'} if essai else {}), **({'backpack': '#e8503a'} if cartable else {})}, **k)
def mamie(nom='mamie', jeune=False, paille=False, robe=False, manteau=False, deuil=False, sol=0, couvert=False, gants=False, chemise=False, **k):
    """paille = chapeau de paille ; robe = robe de chambre (la nuit) ; manteau = pour sortir ; deuil = gilet sombre ; sol = assise par terre."""
    c, t = ('#8a6ac8', '#f4e4ff') if robe else ('#3a4a7a', '#c8566a') if manteau else ('#3a3a50', '#5a5a70') if deuil else ('#c8566a', '#fff0e0')
    if chemise: c = '#fff0e0'   # son gilet est sur les épaules de Léo
    return P(nom, c, {'bun': True, 'glasses': True, 'wrinkles': True, 'lashes': True, **({'topStyle': 'sweater', 'stripe': '#e2557a'} if chemise else {'cardigan': c, 'top': t}), **({'coiffe': {'type': 'paille'}} if paille else {}), **({'gants': '#ffa23a'} if gants else {})}, 5, {'hair': '#b8a8a0' if jeune else '#dcdce4'}, '#4a4a68', **({'opts': {**RP.BLANC, **TAILLEUR}} if sol else {}), **k)
def papi(nom='papi', bas=False, nu=False, **k): return P(nom, '#4a7ab0', {'topStyle': 'shirt', 'wrinkles': True, 'moustache': '#c8c8d0', **({} if nu else {'coiffe': {'type': 'gavroche', 'col': CASQUETTE, **({'bas': True} if bas else {})}})}, 9, {'hair': '#c8c8d0'}, '#6a5a4a', **k)
def psy(nom='psy', **k): return P(nom, '#6a8a5a', {'glasses': True, 'mustache': '#8a6a4a', 'cardigan': '#6a8a5a', 'top': '#fff6e2'}, 51, {'hair': '#8a6a4a'}, '#5a5048', **k)
def karim(nom='karim', cire=False, foot=False, casque=False, sol=0, **k): return P(nom, '#ffc62e' if cire else '#3fa0e8' if foot else '#e8a23a', {'curls': True, **({'topStyle': 'sweater', 'stripe': '#ffffff'} if foot else {'plainTop': True} if cire else {'strings': '#fff6e2'})}, 63, {'hair': '#1e1a22'}, '#2f5a8a', **({'opts': {**RP.BLANC, **TAILLEUR}} if sol else {}), **k)
def odette(nom='odette', paille=False, **k): return P(nom, '#3a8a9a', {'bun': True, 'glasses': True, 'wrinkles': True, 'lashes': True, 'cardigan': '#3a8a9a', 'top': '#fff0e0', **({'coiffe': {'type': 'paille'}} if paille else {})}, 5, {'hair': '#dcdce4'}, '#4a4a68', **k)
def proprio(nom='proprio', **k): return P(nom, '#5a4a6a', {'tie': '#e8a23a', 'cardigan': '#5a4a6a', 'top': '#ffffff', 'wrinkles': True}, 71, {'hair': '#9a9aa8'}, '#4a3e58', **k)
def pompier(nom='pompier', **k): return P(nom, '#2f3a6a', {'topStyle': 'zip', 'mustache': '#5a3a24', 'stripe': '#ffe04a'}, 77, {'hair': '#5a3a24'}, '#2a2f55', **k)
def demenageur(nom='demenageur', **k): return P(nom, '#2f6fd0', {'topStyle': 'zip', 'stubble': True, 'coiffe': {'type': 'bonnet', 'col': '#ff8a2a'}}, 79, {'hair': '#3a2a20'}, '#2a3a68', **k)
def voisin(nom='voisin', **k): return P(nom, '#c86a3a', {'topStyle': 'shirt', 'wrinkles': True}, 81, {'hair': '#7a6a5a'}, '#4a5478', **k)
def voisine(nom='voisine', **k): return P(nom, '#8a5ad0', {'longHair': True, 'lashes': True, 'cardigan': '#8a5ad0', 'top': '#fff6e2'}, 85, {'hair': '#a84a22'}, '#4a4a68', **k)
def maitresse(nom='maitresse', **k): return P(nom, '#ff8a5a', {'ponytail': True, 'lashes': True, 'cardigan': '#ff8a5a', 'top': '#fff6e2', 'earrings': True}, 25, {'hair': '#c8702a'}, '#3a5a9a', **k)
def maman(nom='maman', manteau=True, basse=0, sol=0, blouse=False, age=False, **k):   # basse = assise sur une chaise de maternelle (genoux aux oreilles)
    if blouse: return P(nom, '#ffffff', {'hairStyle': 'bob', 'lashes': True, 'wrinkles': True, 'cardigan': '#f4f8ff', 'top': '#4fc0b0'}, 31, {'hair': '#7a5040'}, '#4fc0b0', **k)   # infirmière, vingt ans plus tard
    if age: return P(nom, '#7ab8d8', {'hairStyle': 'bob', 'lashes': True, 'wrinkles': True, 'cardigan': '#5a6ac0', 'top': '#9ad8ea'}, 31, {'hair': '#7a5040'}, '#4a5a88', **k)
    return P(nom, '#5a6ac0' if manteau else '#7ab8d8', {'hairStyle': 'bob', 'lashes': True, **({'cardigan': '#5a6ac0', 'top': '#9ad8ea'} if manteau else {'topStyle': 'shirt'})}, 31, {'hair': '#5a3420'}, '#7ab8d8', **({'opts': {**RP.BLANC, **TAILLEUR}} if sol else bas(basse)), **k)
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


TAILLE = {'hero': 1.24, 'leo3': .72, 'mamie': 1.08, 'papi': 1.20, 'maitresse': 1.18, 'maman': 1.18, 'papa': 1.32, 'karim3': .76, 'enzo': .70,
          'leo8': .86, 'psy': 1.26, 'karim': 1.26, 'odette': 1.08, 'proprio': 1.24, 'pompier': 1.32, 'demenageur': 1.34, 'voisin': 1.24, 'voisine': 1.18}
def taille_habitant(i): return (.74, .78, .72, .76, .80)[i % 5]
def enfant(n): return n.split('_')[0] in ('leo3', 'leo8', 'karim3', 'enzo') or (n[:1] == 'h' and n[1:].isdigit())
