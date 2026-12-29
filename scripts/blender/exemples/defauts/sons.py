"""Bruits, ambiances et humeurs de la musique de « vendre tes défauts » ('n° de réplique:mot±s'), lus par 2_son.py. Une ligne de BRUITS = instant  bruit  volume  [durée]."""
BRUITS = """
# 0. la boutique
0-0.1 clochette .40
0:VENDRE-0.05 whoosh .30
0:DÉFAUTS revele .28
1:souffles souffle .60 1.0
1:mettre souffle .55 .8
1:sauf gliss .30
1:sauf+0.3 toc .25
2 whoosh .20
2:arrive pop .30
3 tic .35
3+0.35 tic .35
3+0.70 tic .35
3:petite+0.02 gliss .35
3:petite+0.42 boing .50
3:petite+0.70 melon .45
3:essoufflée souffle .35 .45
3:essoufflée+0.5 souffle .30 .4
3:Et whoosh .22
3:deux papiers .50 .5
3:euros piece .50
3:euros+0.25 piece .40
4 pop .25
4:c'est whoosh .30
4:acheter-0.1 verre .50
4:Et boum .30
4:meilleur gliss .28
# 1. le palier
5-0.1 whoosh .28
5:sors porte .40
5:sors+0.5 papier .30
5:chaussettes pop .38
5:claque+0.08 boum .85
5:claque+0.10 porte .60
5:encore toc .20
6 pop .28
6:double serrure .45
7 tic .25
9 papier .50
10 papier .35
10:lundi tampon .50
10:lundi+0.45 tampon .30
10:ou boum .45
11 pop .22
11:perdre-0.2 toc .45
12 whoosh .18
13 grincement .45
13:essaies+0.2 bois .35
13:depuis grincement .35
13:tout boing .28
13:tout+0.45 bois .18
13:tout+0.95 bois .16
14 grincement .50
14:passer bois .45
15:large pop .25
16 grincement .55
16:passer bois .60
16:dis pop .35
17:voisin-0.35 serrure .35
17:voisin-0.15 porte .35
17:chaussette-0.05 pop .38
17:repassée clochette .22
18 pop .20
19:depuis whoosh .18
19:Mais-0.65 grincement .30
19:Mais-0.22 porte .45
19:Mais-0.15 serrure .40
19:entend boum .22
"""
AMBIANCES = [('0', 'poste', .28), ('4:Et', 'poste', .24), ('5', 'cuisine', .24)]
HUMEURS = [('0', 'curieux'), ('1', 'leger'), ('4', 'tension'), ('5', 'leger'), ('10', 'tension'), ('11', 'leger'), ('19:Mais', 'curieux')]
SILENCES = [('5:claque', '5:et'), ('19:Mais-0.75', '19:Mais')]
