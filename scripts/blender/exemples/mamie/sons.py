"""Bruits, ambiances et humeurs de la musique de MAMIE ('n° de réplique:mot±s'), lus par 2_son.py. Une ligne de BRUITS = instant  bruit  volume  [durée]."""
BRUITS = """
# 0. la cuisine
0-0.3 mijote .16 5.5
0:FOIS whoosh .22
0:FOIS+0.12 pop .30
0:FOIS+0.45 coeur .30
1-0.05 toc .20
1:écrit gliss .20
1:reste-0.1 whoosh .22
1:3 coeur .55
1:3+0.55 coeur .45
2:refroidit toc .40
2:refroidit+0.12 verre .22
2:refroidit+0.65 souffle .18 .5
# 1. la chaise haute
3-0.05 whoosh .30
3:Léo plop .38
3:ces pop .25
3:chiffres pop .28
3:Au boing .30
3:Au+0.35 toc .28
3:demander toc .28
3:demander+0.2 verre .22
3:quoi tic .22
3:servaient gliss .16
3:parce plop .28
3:savais pouet .20
# 2. la rentrée
4-0.05 clochette .40
4-0.05 whoosh .25
4:rentrée bois .18
4:levé gliss .32
4:levé+0.3 boing .24
5 pas .25
5:chiffres pop .28
6 pop .24
7 toc .20
7:bâton craie .42 .22
7:escargot craie .42 .42
7:rond craie .42 .34
7:rond+0.5 clochette .20
8:plafond gliss .18
8:Et-0.1 whoosh .30
8:Et+0.10 pop .24
8:Et+0.22 pop .24
8:Et+0.34 pop .24
8:Et+0.46 pop .22
8:Et+0.58 pop .20
8:parce whoosh .22
8:savoir pop .22
9:dessinés-0.2 craie .45 .26
9:dessinés+0.15 craie .45 .24
9:au+0.05 craie .45 .22
9:tableau craie .45 .24
9:tableau+0.2 craie .42 .20
9:tableau+0.4 craie .42 .22
9:un-0.05 whoosh .22
9:long revele .26
9:fini-0.34 craie .50 .18
9:fini-0.17 craie .50 .18
9:fini craie .50 .20
9:fini+0.10 craie .55 .55
9:s'appelait pop .25
9:Karim plop .32
9:décidé whoosh .20
9:meilleurs tampon .32
# 3. Enzo
10-0.05 pop .24
10:juste+0.03 craie .50 .34
10:tout toc .30
10:pleuré plop .24
10:pleuré+0.2 mouchoir .22
10:Et whoosh .22
10:Enzo#1 toc .30
11 clochette .28
11:enfants craie .30 .3
11:nouvelle papier .40
12:rapprochement tic .22
12:petit boum .24
12:moi-0.1 gliss .15
# 4. les parents
13-0.05 whoosh .28
13:Comme bois .30
13:petites grincement .32
13:genoux-0.1 boing .34
13:oreilles grincement .30
14 toc .20
14:au pop .28
14:au+0.2 pop .28
15 pop .20
15:bien piece .34
"""
AMBIANCES = [('0', 'cuisine', .30), ('3', 'cuisine', .26), ('4-0.1', 'classe', .30), ('10:Et', 'classe', .24), ('13-0.1', 'cuisine', .24)]
HUMEURS = [('0', 'tendre'), ('3', 'leger'), ('7', 'curieux'), ('8:Et', 'leger'), ('10', 'tendre'), ('11', 'leger'), ('12', 'tension'), ('13', 'curieux'), ('15', 'leger')]
SILENCES = [('E12', '13-0.12')]
