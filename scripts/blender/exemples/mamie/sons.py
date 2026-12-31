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
# 5. docteur des yeux
16-0.05 whoosh .28
16:yeux tic .24
16:dix clochette .24
16:Maman pop .22
16:lunettes tic .24
# 6. le psy
17-0.05 whoosh .28
17:décidé pop .20
17:docteur porte .32
17:tête clochette .22
18 toc .18
18:combien pop .24
19:bâton pop .28
19:canard coin .34
20 craie .22 .5
20:imagination tampon .28
20:après whoosh .20
20:bâtons pop .28
20:rond pop .28
20:progrès clochette .24
21 voiture .22 2.2
21:rouges souffle .20 .6
21:chiffres coeur .28
22 pop .22
22:remède clochette .26
23-0.35 souffle .22 .4
23:vois tic .24
24 tic .22
24:tout+0.25 toc .22
25-0.05 whoosh .26
25:parking verrous .24
25:serré tocs .28
25:boules plop .34
25:boules+0.25 plop .30
25:revu coeur .30
# 7. l'annonce
26-0.05 whoosh .28
26:papa bois .24
26:famille verre .28
27 pop .26
27:rien verre .34
28 applaudissements .34 1.6
28:papi gargouille .34
28:travers tocs .34
28:casquette pop .24
28:fois gliss .18
28:tirait gliss .26
29-0.05 whoosh .24
29:vidée porte .28
29:accroupie grincement .22 .4
30 pop .20
30:accord coeur .24
31 toc .16
31:sûr souffle .14 .5
# 8. le garage
32-0.05 whoosh .28
32:ans clochette .22
32:garage porte .26
32:voiture verrous .22
32:faire voiture .34 1.6
33-0.05 whoosh .24
33:portail grincement .28
33:regardé tic .18
33:haut gliss .18
33:moment coeur .24
34 gliss .20
34:servira plop .30
35 boing .30
35:rien pouet .20
36 pop .16
37 souffle .18 .8
37:retourné whoosh .22
37:zéro revele .30
38 pop .26
38:zéro boing .24
39 pop .20
39:rond plop .28
# 9. sous la table
40-0.05 whoosh .22
40:téléphone sonne .40 .9
40:raccroché toc .30
40:assise bois .24
40:mort coeur .50
41-0.05 whoosh .20
41:monde pas .20
41:table toc .18
41:comptais tic .22
42:un craie .45 .26
42:douze craie .45 .4
42:Papi coeur .26
42:zéro craie .45 .45
43 tenue .22 3.0
43:fois coeur .45
44:pantoufles gliss .14
44:assise bois .24
44:combien coeur .30
45:tiré gliss .28
45:ans boum .28
# 10. vingt-deux ans
46-0.05 whoosh .32
46:Aujourd'hui clochette .24
46:chaussures pop .26
46:glands toc .30
46:baskets plop .28
46:trou pouet .20
47 pop .20
47:mamie clochette .24
47:retire gliss .30
48 pop .22
48:plus porte .26
48:message bip .30
48:message+0.2 bip .26
48:message+0.4 bip .22
49 pop .28
49:lever gliss .22
49:1 coeur .45
49:abonnes clochette .40
49:voilà revele .34
# 11. le gâteau
50-0.05 whoosh .28
50:appelle sonne .38 .8
50:bizarre tic .22
50:bus pneu_bus .34
51 toc .20
51:casquette gliss .30
52 verre .22
52:cuillère verre .28
52:rouge coeur .40
53:tête whoosh .22
53:3 coeur .55
53:3+0.55 coeur .45
54 toc .22
54:refroidit toc .40
54:refroidit+0.12 verre .22
# 12. le portail
55-0.05 whoosh .28
55:klaxonne pouet .44
55:gardien pop .22
55:promis porte .26
55:3 coeur .32
55:2 coeur .55
56 pas_suite .24
56:Et pop .24
57 toc .24
57:2 coeur .45
57:fiche tampon .30
58 eau .16
58:essuie verre .22
58:range verre .24
58:assoit bois .24
59 pouet .30
59:montes toc .20
60 whoosh .20
60:fenêtre whoosh .20
60:rends toc .34
61 pop .20
62 pas_suite .26
62:sonner timbre .40
# 13. la vaisselle
63 porte .36
64 pop .22
65 toc .20
65:faite verre .24
66:placard grincement .24 .4
66:propre verre .28
66:évier eau .30
67 tic .20
67:soupière metal .30
67:mains bois .34
68 eau .26
68:verre ampoule .34
68:viré clochette .22
69:tourner tic .30
69:5 pop .34
69:12 pop .36
69:18 revele .36
70-0.05 whoosh .24
70:21 revele .30
# 14. Karim
71-0.05 whoosh .28
71:Karim plop .28
71:perdu gliss .26
72 metal .24
72:buts boum .24
72:oubliées pouet .24
73 toc .18
73:perdus coeur .34
74 pop .18
74:lacets boing .22
75 revele .28
76 pop .26
76:vingt clochette .28
77 pop .20
77:visité tic .24
77:cher tampon .26
77:garage porte .26
78:voiture pouet .28
# 15. Gérard
79-0.05 whoosh .28
79:radio radio .28
79:triche papier .34
79:poêle metal .34
80 toc .28
80:bouge metal .28
80:là-dedans metal .22
81 pop .24
82 plop .34
82:cheminée whoosh .22
82:Depuis feu .18 .8
82:jamais ampoule .20
83 tic .20
83:pigeon plop .28
84 pop .18
84:soirs tocs .28
85 toc .18
85:raisins tic .28
85:aligne tic .28
85:bord tic .28
85:réponds coeur .24
# 16. la voiture verte
86-0.05 whoosh .28
86:trois tampon .30
86:garage porte .32
86:voiture whoosh .30
87 verrous .28
88:tableau toc .34
88:tenir tic .22
89 serrure .24
90 demarre .44 1.5
90:gâteau whoosh .30
90:sac tampon .34
91 pop .22
91:première demarre .26 1.4
91:village voiture .28 2.2
91:freine freins .10 .5
91:Gérard souffle .16 .6
92 ralenti .26 2.0
93-0.05 whoosh .22
93:roule ralenti .26 2.0
93:Derrière klaxon .16 .6
93:onze pouet .22
# 17. le calcul
94-0.05 whoosh .24
94:portail grincement .26
94:20 pop .30
94:19 pop .30
94:18 coeur .45
95 tic .20
95:quitte gliss .20
95:neuf clochette .24
95:jours coeur .30
96 tic .22
96:jour tic .24
96:dix-huit#1 boum .26
97 pop .18
97:ouvre grincement .36
97:sors toc .26
97:rentre grincement .32
97:ressors toc .26
97:rentre#1 grincement .32
98 coeur .42
98:compte tampon .26
99 porte .26
100 pop .22
100:grince metal .26
# 18. les carottes
101-0.05 whoosh .26
101:râpe craie .36 .5
101:compte tic .26
101:cases tic .26
101:dimanche tic .26
101:rouge revele .26
102 toc .18
103 craie .34 .35
103:s'arrête toc .30
104 pop .18
105 pop .24
106 craie .40 .7
106:coiffeur craie .40 .5
107 toc .20
107:râpe craie .40 .7
107:douze plop .34
107:Gérard tocs .24
# 19. maman
108-0.05 whoosh .28
108:opération boum .24
108:infirmière porte .28
109 freins .10 .4
109:malade coeur .30
110 metal .24
111 toc .18
112 tic .22
112:demain tic .22
113 toc .22
113:carreau tic .20
114 pop .18
114:fenêtre whoosh .28
114:gagne clochette .32
# 20. la tombola
115 pop .24
115:tombola clochette .36
115:samedi whoosh .24
115:ticket papier .36
115:complet applaudissements .24 1.4
116 toc .18
116:jambon plop .32
117 whoosh .22
117:lettres toc .26
117:comprendra tic .22
118 toc .34
119:Z pop .22
119:U pop .22
119:D pop .22
119:cligne boing .28
120 velo .40 2.6
120:manteau pop .20
120:côte pouet .24
121 clochette .30
121:quarante applaudissements .24 1.2
121:jambon gliss .24
122 whoosh .18
122:16 coeur .50
# 21. les cartons
123-0.05 whoosh .28
123:permis tampon .40
123:gâteau pop .24
123:klaxonnant pouet .44
123:klaxonnant+0.4 pouet .38
123:applaudit applaudissements .28 1.4
123:14 coeur .42
124 serrure .28
124:cartons bois .32
125 toc .20
126 papier .32
127 toc .20
127:machine velo .26 .8
127:photo papier .30
127:mien coeur .32
128 tic .22
128:donne papier .24
128:raison coeur .32
129 toc .16
130 pop .16
130+0.35 craie .40 .6
131:carton pas_suite .26
131:marche bois .50
131:craque boum .34
131:rattrape whoosh .34
131:manche billes .30 1.0
132 pop .22
133 toc .22
133:connaît pop .20
# 22. le plan
134-0.05 whoosh .26
134:trouvé clochette .28
134:accident boum .30
135 craie .32 .4
135:marche craie .36 .3
135:prise craie .36 .3
135:tapis craie .36 .3
135:minuit cloche .26
135:trente papiers .24 .8
136 pop .18
136:canard coin .38
137:marche gliss .26
137:glisse whoosh .28
137:baignoire eau .38
138 toc .24
139 gliss .18
139:Gérard plop .26
140 tenue .22 2.0
140:seul coeur .32
141 bois .22
142 pop .16
142:non boing .26
143 pop .20
143:cambrioler plop .28
144 gliss .28
# 23. les cambrioleurs
145-0.05 whoosh .30
145:compte tic .20
145:fenêtre porte .32
145:noir pop .22
145:jaune pouet .34
146 papier .28
147 ampoule .24
147:pas#0 pas .32
147:Sept pas .32
147:table toc .30
147:saute boing .28
148 bois .30
148:marche tocs .34
148:prise metal .24
148:camion camion .34 1.4
148:s'arrête toc .30
149 tocs .28
149:regarde tic .20
149:déçu pouet .18
150 ampoule .20
150:ampoule serrure .22
150:gâteau clochette .24
150:cloche verre .32
151 pop .18
151:voler verre .24
152:part verre .26
152:aligne tic .26
152:raisins tic .26
152:bord tic .26
# 24. l'appel
153-0.05 whoosh .26
153:appelle sonne .40 .9
153:envers gliss .24
153:plafond pouet .18
154 bip .20
154:cambrioleur boum .26
155 pop .28
156 pop .18
156:marche tocs .28
157 toc .18
157:police boum .22
158 pop .18
158:gouttière eau .20
# 25. la liste
159-0.05 whoosh .26
159:thermos metal .24
159:mot papier .36
159:Fermez tic .20
160 verre .28
160:tasses verre .28
161 papier .32
161:liste papiers .28 .9
161:raisins gliss .22
162 pop .18
163 metal .30
163:paquet eau .24
164 toc .18
164:ampoule verre .22
164:marche clochette .20
164:morte ampoule .28
164:changée serrure .22
164:fois verre .24
165-0.05 whoosh .24
165:visse serrure .28
165:s'allume allume .34
166 bip .20
166:ampoule clochette .22
167 tocs .36
167:mur tocs .32
# 26. le portemanteau
168-0.05 whoosh .26
168:lumière serrure .34
168:escalier tenue .22 2.0
168:saute whoosh .32
168:fenêtre fuite .22 .7
168:coincé toc .28
169 tic .28
169:mur bois .34
169:bras boing .28
169:portemanteau pop .28
170 pas .22
170:marche pas .24
170:s'arrête toc .24
170:enlève gliss .16
170:accroche plop .30
171 tic .18
171:noir coeur .28
172 souffle .12 .5
173 pas .20
173:verre verre .28
173:remonte pas_suite .20
173:minutes tic .22
173:lessive souffle .14 .6
# 27. le 8
174-0.05 whoosh .28
174:barrés craie .38 .4
174:dangereux clochette .24
174:pain croc .50
175 whoosh .22
175:lève gliss .20
176 porte .32
176:8 coeur .55
176:rien boum .24
177 pop .18
177:dormi plop .20
178 whoosh .22
178:cartons bois .34
178:plus bois .30
# 28. le congélateur
179-0.05 whoosh .28
179:réparer serrure .24
179:ouverte grincement .34
180 gel .26 .8
180:couvercle grincement .30 .5
180:gâteaux clochette .24
180:partout gel .28 .9
181 pop .22
182 papier .24
182:prénom coeur .28
182:8 toc .24
182:15 toc .24
182:22 toc .24
182:dimanches coeur .30
183 bip .24
183:messages bip .20
183:8 bip .32
183:15 bip .32
183:22 bip .32
184 coeur .34
185 toc .20
185:cinquante coeur .34
186 gel .20 .7
186:tout pop .22
186:Sans papier .28
186:cambrioleur clochette .28
187 coeur .40
188 papier .34
188:pliée papier .34
188:camion camion .30 1.3
188:rouge boum .30
# 29. six heures
189-0.05 whoosh .20
189:descend pas .22
189:table bois .22
189:assiettes verre .28
190 toc .20
191 papier .28
192 tic .20
192:s'assoit bois .24
193 toc .16
193:propriétaire serrure .22
193:minuit tic .24
193:camion camion .22 1.0
194 bois .40
195 radio .18
195:radio radio .20
196 radio .22
196:Je#1 tic .18
197 coeur .26
198 verre .20
198:vaisselle verre .22
198:revoir coeur .34
199 verre .18
199:mange toc .20
199:meilleur coeur .28
199:avaler souffle .16 .6
# 30. les billets
200-0.05 whoosh .30
200:train train .34 1.6
201 bip .30
201:chaque papiers .30 1.1
201:coûte piece .36
201:côté gliss .26
201:payé tampon .38
202 papier .28
202:serre tocs .22
202:exploser allume .26
203 boum .30
203+0.1 coeur .55
204 coeur .40
205 tic .20
205:sept coeur .40
205:déménagement boum .26
206 tenue .24 2.6
206:camion camion .20 1.0
206:autre coeur .45
# 31. la dernière semaine
207-0.05 whoosh .24
207:dîner verre .22
208 toc .18
208:chiffres coeur .28
209 toc .44
209+0.12 verre .22
210 souffle .16 .5
210:ferme porte .28
210:chapeau plop .34
211 tic .22
212 pop .20
213 clochette .24
213:gâteau plop .28
213:sel billes .22 .7
213:petite voiture .28 1.8
213:mer eau .24
214 souffle .20 .9
215-0.05 whoosh .24
215:Karim timbre .32
215:cambrioleur pop .26
215:maman porte .28
215:minuit clochette .22
216 pop .30
216:4 pop .30
216:3 pop .30
216:nuits whoosh .20
216:prises metal .22
# 32. la maison vide
217-0.05 whoosh .24
217:table toc .24
217:fauteuils toc .24
217:cartons bois .30
217:poêle metal .30
218 souffle .20 1.0
218:miettes tic .20
219 toc .18
219:Gérard gliss .20
220 pop .16
220:entrouverte grincement .22
220:soir souffle .18 .9
221 grincement .28
221:1 coeur .60
# 33. le dernier dimanche
222-0.05 whoosh .28
222:baisse gliss .22
222:dimanche clochette .24
222:oreiller plop .32
223 pas .28
223:jardin plop .22
223:garage plop .24
223:voisine timbre .30
223:machine velo .32 .8
224 freins .10 .4
224:toilettes porte .30
225 bois .22
225:chanter pop .24
226 gliss .20
226:faux pouet .22
226:exprès clochette .20
227 tic .26
227:1 tic .26
227:dix-huit tic .28
227:couteaux ciseaux .30
227:soupe verre .24
228 cloche .34
228:aiguille tic .32
228:rouge tic .24
228:passé souffle .24 .8
229 pop .16
229:pas clochette .22
230 souffle .20 .8
230:gaz toc .28
230:radiateurs metal .26
230:froid gel .24 .9
230:ferme souffle .16 .9
# 34. quatre heures
231 feu .30 2.4
231:quatre tic .22
231:gilet souffle .10 .6
232 feu .22 1.8
232:lourde coeur .30
233 tic .14
233:trois tocs .55
234 toc .20
234:gonflé boing .22
234:chambre pouet .18
235 toc .18
236 tic .20
236:cheminée whoosh .20
236:radiateurs metal .20
236:pourquoi coeur .45
237 feu .40 2.2
237:allumé tenue .30 2.2
238 feu .22 2.0
238:froid coeur .30
238:moi coeur .40
239 feu .26 1.8
239:bouche boum .30
239:gaz souffle .26 1.6
240 bois .30
241 coeur .36
241:s'éteint tic .30
241:rallume coeur .36
241:s'éteint#1 tic .30
241:lâcher grille .30 .6
# 35. la fenêtre
242 bois .40
242:tourne whoosh .30
242:vois coeur .42
242:cartons boum .32
243 coeur .36
243:toutes pas .24
243:Sept coeur .36
244:Un toc .40
244:Deux toc .40
244:Trois toc .40
244:saute whoosh .26
244:Six toc .40
244:Sept toc .40
244:poignée serrure .40
245 porte .44
245:glacé souffle .50 1.6
245:Gérard fuite .22 .6
246 souffle .34 .7
246:bloque coeur .40
246:genoux bois .24
246:rien coeur .36
247 pas .30
247:tremblent coeur .42
247:tombe bois .26
248 pas .26
248:tableau pas .26
248:doucement pas .24
248:tient coeur .36
249 toc .28
249:interrupteur serrure .50
249:s'allume allume .50
250 clochette .26
250:marché tic .20
250:fenêtre whoosh .34
# 36. le jardin
251 pas_suite .24
251:herbe plop .22
251:pompiers sonne .34 .8
251:gilet souffle .12 .6
252 souffle .16 1.0
252:huit coeur .34
252:savoir coeur .40
253 coeur .26
254 alarme .10 1.2
254:sirène alarme .16 1.6
254:doigt clochette .22
255 souffle .14 .5
256 coeur .24
256:tellement pop .22
256:voisins pop .22
256:allument pop .22
256:yeux gliss .18
257 coeur .45
257:hésite coeur .42
257:2 revele .44
# 37. l'hôpital
258-0.05 whoosh .24
258:hôpital bip .24
258:pompier toc .24
258:ramoner tampon .28
258:trois toc .28
258:regardant tic .20
259 toc .16
259:montre tic .24
260 tic .18
260:Hein coeur .24
261 coeur .26
262 toc .14
263 voiture .14 1.2
263:rouges coeur .30
264 pas .22
264:fenêtre souffle .14 .8
264:lit bois .18
265 pop .16
265:ampoule clochette .20
266 pop .16
266:morte ampoule .22
266:dévissais serrure .30
267 boing .26
268 souffle .12 .6
268:revenir coeur .36
269 toc .14
269:nuit serrure .20
270 coeur .36
# 38. le camion
271-0.05 whoosh .28
271:rentre voiture .24 1.4
271:camion camion .36 1.6
271:clés serrure .32
272 toc .20
272:Quatre pop .22
273 tic .20
273:Karim tic .22
273:même clochette .32
274 pop .24
275 serrure .36
275:voiture pouet .32
276 papier .28
276:signe craie .32 .4
276:aussi craie .32 .4
276:tend pop .22
277 pop .20
277:bruit clochette .24
278 klaxon .20 .6
279 souffle .26 .7
279:portes porte .34
279:carton bois .36
# 39. le dimanche
280-0.05 whoosh .28
280:assiettes verre .28
280:Gérard plop .30
280:nom clochette .28
281 toc .22
281:congélateur gel .24 .8
281:gâteaux plop .28
282 tic .26
282:bord tic .26
282:mange plop .28
282:regarder plop .24
283 gliss .18
283:chiffre coeur .28
284 toc .40
285 verre .18
285:Pourquoi coeur .24
286 tic .18
286:casquette pop .20
287 whoosh .20
287:portail grincement .24
288 coeur .32
288:lisait revele .32
289 coeur .36
290 porte .22
290:maintenant coeur .26
290:vaisselle eau .18
290:cassé verre .28
291 tic .16
292 toc .16
292:refroidit toc .34
292:refroidit+0.12 verre .22
293 verre .20
293:chaud souffle .14 .7
294 timbre .46
# 40. Odette
295 porte .36
295:chapeau pop .24
295:valises bois .30
295:perroquet boing .28
296 pop .26
296:gare train .24 1.2
297 plop .26
298 pas .24
298:laquelle bois .32
299 whoosh .22
299:6 revele .40
299:Alors pop .22
299:assiette verre .40
"""
AMBIANCES = [('0', 'cuisine', .30), ('3', 'cuisine', .26), ('4-0.1', 'classe', .30), ('10:Et', 'classe', .24), ('13-0.1', 'cuisine', .24), ('25', 'village', .24), ('26-0.05', 'cuisine', .26), ('32', 'cuisine', .22), ('33', 'fontaine_soir', .22), ('40', 'cuisine', .16),
             ('46', 'village', .26), ('50', 'village', .22), ('51', 'cuisine', .24), ('55', 'fontaine_soir', .22), ('63', 'cuisine', .24), ('70', 'nuit', .24), ('71', 'cuisine', .20), ('82:tout', 'village', .20), ('83', 'cuisine', .22), ('91:tour', 'village', .24), ('93', 'nuit', .22),
             ('94', 'nuit', .24), ('101', 'cuisine', .22), ('123', 'village', .26), ('124', 'cuisine', .22), ('134', 'nuit', .14), ('145', 'nuit', .28), ('147', 'nuit', .18), ('153', 'cuisine', .22), ('159', 'nuit', .18), ('174', 'village', .22), ('176', 'cuisine', .22), ('179', 'nuit', .18),
             ('189', 'aube', .20), ('200', 'village', .26), ('207', 'cuisine', .22), ('213:Le#1', 'village', .24), ('215', 'cuisine', .24), ('217', 'cuisine', .16), ('221', 'fontaine_soir', .22), ('222', 'village', .26), ('224', 'cuisine', .20), ('231', 'feu', .20), ('245', 'nuit', .22),
             ('246:retourne', 'feu', .20), ('251', 'nuit', .28), ('258', 'cuisine', .22), ('271', 'village', .28), ('280', 'cuisine', .26), ('287:Et', 'fontaine_soir', .20), ('289', 'cuisine', .24), ('295', 'village', .26)]
HUMEURS = [('0', 'tendre'), ('3', 'leger'), ('7', 'curieux'), ('8:Et', 'leger'), ('10', 'tendre'), ('11', 'leger'), ('12', 'tension'), ('13', 'curieux'), ('15', 'leger'), ('17', 'curieux'), ('21', 'tendre'), ('22', 'curieux'), ('25', 'leger'), ('29', 'tendre'), ('32', 'leger'),
           ('33', 'curieux'), ('34', 'tendre'), ('37:zéro', 'curieux'), ('40', 'tendre'), ('42', 'curieux'), ('43', 'tension'), ('44', 'tendre'), ('46', 'leger'), ('48', 'tendre'), ('49', 'leger'), ('50', 'curieux'), ('52', 'tension'), ('54', 'tendre'), ('55', 'leger'),
           ('57', 'tension'), ('58', 'tendre'), ('63', 'leger'), ('69', 'triomphe'), ('71', 'leger'), ('74', 'curieux'), ('76', 'leger'), ('79', 'curieux'), ('82', 'leger'), ('85', 'tendre'), ('86', 'leger'), ('94', 'curieux'), ('96', 'tension'), ('97', 'leger'),
           ('101', 'curieux'), ('103', 'tension'), ('107', 'leger'), ('108', 'curieux'), ('112', 'tendre'), ('115', 'leger'), ('122', 'curieux'), ('123', 'leger'), ('124', 'curieux'), ('127', 'tendre'), ('128', 'tension'), ('131:troisième', 'action'), ('134', 'curieux'),
           ('140', 'tension'), ('141', 'curieux'), ('145', 'leger'), ('153', 'leger'), ('164', 'curieux'), ('168', 'tension'), ('172', 'tendre'), ('174', 'leger'), ('176', 'tension'), ('179', 'curieux'), ('183', 'tendre'), ('188', 'tension'), ('189', 'tendre'),
           ('200', 'action'), ('203', 'tension'), ('207', 'tendre'), ('210:lendemain', 'leger'), ('216:nuits', 'curieux'), ('217', 'tendre'), ('221', 'tension'), ('222', 'leger'), ('227', 'curieux'), ('229', 'tendre'), ('233', 'curieux'), ('237', 'tension'),
           ('242', 'action'), ('248', 'tension'), ('249:interrupteur', 'action'), ('251', 'tension'), ('253', 'tendre'), ('257:devient', 'triomphe'), ('258', 'leger'), ('260', 'tendre'), ('265', 'curieux'), ('268', 'tendre'), ('271', 'curieux'), ('275', 'leger'), ('280', 'leger'),
           ('283', 'curieux'), ('286', 'tendre'), ('294', 'leger')]
SILENCES = [('E12', '13-0.12'), ('40:mort-0.2', '41'), ('96:Donc', '97'), ('103:s\'arrête', '104'), ('140:seul', '141'), ('176:8-0.15', '176:Exactement'), ('203-0.2', '204'), ('228:pas', '229'), ('236:pourquoi-0.2', '237'), ('240-0.2', '241'), ('252:savoir', '253'), ('257', '257:devient')]
