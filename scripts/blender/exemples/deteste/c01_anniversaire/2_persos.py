# Persos du chapitre 1 (cartes 2D façon TOI) : /tmp/deteste1/p_A.json
from temps import D, DEB as R, EAU, FEU, T, parle, w
import roles as RO
feu = [[round(FEU + i / 8, 3), [None, f'feu{i % 3 + 1}']] for i in range(int((EAU + .42 - FEU) * 8) + 1)]   # la flamme bouge toutes les 3 images
RO.ecrire('/tmp/deteste1/p_A.json', [
  RO.mamie(parle=parle(2, 5),
    geste=[[0, ['gobelet', 'gobelet']], [R['d1'], 'coeur'], [R['e2'], ['repos', 'tend']], [R['e3'], 'coeur'], [T[5], 'coeur'], [R['f3'], 'frotte'], [R['f4'], 'supplie'], [R['g1'], 'coucou'], [FEU + .15, 'mains_bouche'], [T[9], 'joues'], [R['k1'], 'supplie'], [T[12], 'coeur'], [R['n2'], 'coeur']],
    expr=[[0, 'smile'], [T[2], 'laugh'], [T[3], 'smile'], [R['f1'], 'content'], [R['f3'], 'nervous'], [R['g1'], 'smile'], [FEU + .15, 'shock'], [T[9], 'scared'], [R['k1'], 'nervous'], [T[12], 'content'], [R['n2'], 'smile']]),
  RO.hero(tient_t=[[0, [None, None]], [R['e2'], [None, 'cadeau']], [R['e3'], [None, None]], *feu, [EAU + .45, [None, None]]],
    geste=[[0, 'joues'], [R['b1'], 'hausse'], [R['b3'], 'gratte'], [R['d3'], 'mains_bouche'], [R['e1'], ['repos', 'oreille']], [R['e2'], ['repos', 'gobelet']], [R['e3'], 'joues'], [R['f1'], 'reflechit'], [R['g1'], ['dos', 'tend']], [FEU + .5, ['bouche', 'tend']], [R['h2'], ['joue', 'bras_haut']], [EAU + .4, 'hausse'], [R['k1'], 'bras_croises'], [R['m1'], 'mains_bouche'], [R['m3'], 'reflechit'], [R['n1'], 'index_haut'], [R['n3'], 'joues']],
    expr=[[0, 'shock'], [R['b1'], 'nervous'], [R['b3'], 'shock'], [R['d3'], 'scared'], [R['e1'], 'think'], [R['e2'], 'smile'], [R['e3'], 'shock'], [R['f1'], 'think'], [R['g1'], 'smile'], [FEU + .35, 'shock'], [T[7], 'scared'], [EAU + .4, 'dazed'], [R['k1'], 'tired'], [R['m1'], 'scared'], [R['m3'], 'think'], [R['n1'], 'think'], [R['n3'], 'scared']]),
  RO.zoe(geste=[[0, 'coucou'], [R['b1'], 'victoire'], [R['d1'], 'coeur'], [R['g1'], 'victoire'], [FEU + .1, 'pointe'], [T[9], 'mains_bouche'], [T[11], 'mains_hanches']],
    expr=[[0, 'grin'], [R['g1'], 'laugh'], [FEU + .1, 'shock'], [EAU + .4, 'laugh'], [T[12], 'smile']]),
  RO.maman(parle=parle(7), tient_t=[[0, [None, None]], [R['h2'], [None, 'carafe']], [EAU - .05, [None, 'carafe_verse']], [R['j2'], [None, None]]],
    geste=[[0, 'coeur'], [R['b1'], 'coucou'], [R['e3'], 'mains_hanches'], [R['g1'], 'coeur'], [T[7], 'bras_haut'], [R['h2'], ['pointe', 'gobelet']], [T[8], ['poing', 'gobelet']], [EAU - .1, ['hanche', 'bras_haut']], [R['j2'], 'mains_hanches'], [T[12], 'poing'], [R['m2'], 'bras_croises']],
    expr=[[0, 'smile'], [R['e3'], 'stern'], [R['g1'], 'smile'], [T[7], 'angry'], [T[9], 'angry'], [R['k1'], 'stern'], [T[12], 'angry']]),
  RO.theo(parle=parle(10), tient=[None, 'phone'], bras_d=[[0, 'filme']], bras_g=[[0, 'repos'], [R['b1'], 'pouce'], [T[7], 'bouche'], [T[10], 'index_haut'], [T[11], 'gratte'], [R['l2'], 'victoire'], [R['m2'], 'pouce']],
    expr=[[0, 'grin'], [T[7], 'laugh'], [T[10], 'talk'], [T[11], 'laugh'], [T[12], 'laugh']]),
], D)
