"""LÉO, le héros de TOUTES les vidéos Ifstorm, longues et Shorts (règle de Bryan, 31/12/2026). Une seule définition : ne jamais recopier ses couleurs ailleurs.

    import leo
    leo.leo(nom='hero', geste=…, expr=…)          adulte (22 ans) : sweat à capuche VERT à cordons clairs, pantalon bleu nuit, cheveux bruns au bol
    leo.leo('petit', nom='leo8')                  enfant (3 à 12 ans) : pull VERT uni, mêmes cheveux, carrure d'enfant
    leo.leo('bebe', nom='leo_b', puree=True)      bébé : body bleu ciel, mêmes cheveux
    x={…}  options de toi2d.js EN PLUS (coiffe, cardigan, backpack, sacoche…) : un accessoire de l'histoire, jamais une autre couleur de haut.

Visage blanc rond, trait indigo, graine 1 : le même visage à tous les âges. Seule exception de tenue : un pyjama ou un déguisement joué dans l'histoire (haut=…).
VOIX (Eleven v4) : adulte et narrateur = Hugo ; enfant = Lucie remontée au montage (VOIX_ENFANT, en demi-tons, appliqué par exemples/peur/0_bande.py)."""
VERT, BRUN, PANTALON, CORDONS, CIEL = '#2f9a4a', '#3a2416', '#3a5088', '#e8f4e8', '#8fd0f0'
BLANC = {'white': True, 'hairOnWhite': True}
VOIX_ENFANT = {'leo3': 4.5, 'leo8': 2.5}   # âge → demi-tons au-dessus de Lucie


def leo(age='adulte', nom='hero', x=None, haut=None, **k):
    """Le perso au format de cartes_toi.js."""
    assert age in ('adulte', 'petit', 'bebe'), age
    o = {'jacket': haut or (CIEL if age == 'bebe' else VERT), 'pants': PANTALON, 'hair': BRUN, **({} if age == 'adulte' else {'build': 'kid'})}
    base = {'adulte': {'strings': CORDONS}, 'petit': {'plainTop': True}, 'bebe': {'plainTop': True}}[age]
    return {'nom': nom, 'o': o, 'x': {**base, **(x or {})}, 'opts': BLANC, 'graine': 1, 'tient': [None, None], **k}
