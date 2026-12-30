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
4 papiers .30 .5
4:propriétaire-0.1 papier .50
4:lundi tampon .50
4:midi boum .40
4:prends papiers .30 .5
4:files pas_suite .35 .8
# 1. en avance
5-0.05 whoosh .25
5:café clochette .40
5:treize tic .30
5:treize+0.45 tic .28
5:tablier pop .28
6 tic .25
6:montre tic .35
6:montre+0.35 tic .35
6:secoue tic .30
6:secoue+0.25 toc .22
7 toc .28
8 papier .25
8:habitude pop .22
9 pop .20
10:canard pop .30
11 toc .20
13 pop .22
13:sauf boum .25
14-0.2 tic .25
14:retard gliss .22
14:treizième toc .45
15 pop .22
15:vendre piece .40
# 2. le camion jaune
16-0.05 clochette .35
16:camion revele .30
16:vendre toc .25
17 toc .25
17:pâte pop .22
17:clients pop .22
18:onze piece .55
18:onze+0.22 piece .45
18:onze+0.44 piece .40
18:bouton toc .30
18:poses papiers .50 .6
18:bouton#1 toc .22
19 pop .30
20:boutique revele .28
20:achète grincement .25
21:toi whoosh .22
22 papier .30
22:camion revele .30
# 3. la méfiance
23:papa boing .25
23:cent verre .35
23:bain plop .30
24 papier .30
24:trois papiers .35 .6
24:allumettes tic .25
25 pop .22
25:deux verre .45
26:écrit bip .45
26:Salut pop .25
26:piège boum .22
27:souffles souffle .60 1.0
27:méfiance pop .40
27:méfiance+0.25 verre .35
27:vérifie toc .30
27:vérifie+0.3 toc .28
28 papiers .30 .7
29:lu tic .20
29:signes papier .30
29:signes+0.25 tampon .45
30 pop .25
30:c'est whoosh .30
30:acheter-0.1 verre .50
30:Et boum .30
30:meilleur gliss .28
# 4. le palier
31-0.1 whoosh .28
31:sors porte .40
31:sors+0.5 papier .30
31:chaussettes pop .38
31:claque+0.08 boum .85
31:claque+0.10 porte .60
31:encore toc .20
31:Parce toc .22
32 pop .28
32:double serrure .45
33 tic .25
35 whoosh .18
36 grincement .45
36:essaies+0.2 bois .35
36:depuis grincement .35
36:tout boing .28
36:tout+0.45 bois .18
36:tout+0.95 bois .16
37 grincement .50
37:passer bois .45
38:large pop .25
39 grincement .55
39:passer bois .60
39:dis pop .35
40:voisin-0.35 serrure .35
40:voisin-0.15 porte .35
40:chaussette-0.05 pop .38
40:repassée clochette .22
41 pop .20
42:depuis whoosh .18
42:Mais-0.65 grincement .30
42:Mais-0.22 porte .45
42:Mais-0.15 serrure .40
42:entend boum .22
# 6. sans retard
43:réveilles pop .28
43:minute tic .30
43:minute+0.5 tic .30
43:loyer piece .45
43:fièvre boing .25
44-0.05 whoosh .22
44:armoire bois .35
44:lui pas .30
44:lui+0.5 pas .30
45 pop .35
46 tic .30
49 toc .22
50 papier .45
50:Deux papiers .40 .7
51 pop .25
52:résonne bois .25
52:œilleton gliss .22
52:noir boum .40
53 verre .35
# 7. le quiz
54-0.05 clochette .35
54:répondu bip .30
55 pop .20
57 bip .35
58:égalité tampon .35
58:Karim croc .30
59 toc .40
59:douze verre .35
60 pop .25
61 toc .18
62 croc .35
63:mains verre .30
63:mains+0.3 verre .32
63:mains+0.6 verre .34
63:mains+0.9 verre .36
63:prendre verre .38
64 bip_rec .30
65 clochette .45
65+0.15 pop .35
66 applaudissements .25 1.0
66:bras whoosh .40
66:fêter-0.1 fracas .85
66:Bruno tic .35
66:paie piece .35
# 8. les paris
67-0.05 clochette .35
67:vends souffle .50 .8
67:dés toc .35
67:dés+0.2 toc .35
67:dés+0.4 toc .32
67:dés+0.6 toc .30
67:partout pop .30
68 gliss .22
68:client verre .30
69:méfies boum .18
70 papier .35
71:quatre papiers .35 .6
71:camion revele .24
72:mains pop .25
72:pansement toc .20
74 pop .22
75 verre .45
75+0.5 chevre .40
75+1.0 bois .50
# 9. l'armoire abandonnée
76-0.05 whoosh .20
76:mesures gliss .30
76:quatre tic .30
76:quatre+0.35 tic .30
76:jamais toc .30
77 gliss .25
78:Malo grincement .30
78:dire boum .22
79 bois .30
80 papier .40
81:voisin-0.3 porte .35
81:courant whoosh .32
81:boutonnée boing .35
81:toi pop .20
82:papier papier .40
82:lendemain whoosh .25
82:disparu gliss .30
# 10. d'accord
83 clochette .30
83:Karim pop .25
83:quinze verre .36
83:merci pop .22
83:Tout#1 boum .22
83:retourne gliss .22
83:accroche bois .40
83:employé tampon .40
84 papier .25
85 pop .25
86 tic .30
87 pop .25
88 papier .35
89 pop .28
90:accord toc .28
90:cinéma verre .25
91 papier .35
92 pop .25
93:Avant tic .20
93:essuyer verre .30
94 papier .30
# 11. minuit sur les marches
95 cloche .18 1.6
95:clés papier .25
95:disparu gliss .22
96 porte .35
98:ouvre serrure .45
98:ouvre+0.3 porte .35
98:deux tic .20
99 croc .25
100 verre .28
102 metal .30
104 boum .32
# 12. le nuage
105 clochette .30
105:nuage souffle .35 .9
105:tourne gliss .22
106 papier .40
106:dix piece .40
107:chaussures papier .30
107:huit papiers .45 .9
107:écris papier .25
108:clés metal .35
108:incroyable clochette .28
# 13. la ficelle rendue
109 papier .30
109:tout papier .30
109:seul tic .22
110:frapper whoosh .20
110:ouvres porte .45
112 metal .35
112:crochet tic .25
113 papier .40
114 papiers .35 .6
114:douze toc .25
115 papier .30
117:enlève souffle .14 .6
117:pose metal .50
118 pas .30
119 metal .30
120:accroches metal .40
120:place porte .30
120:place+0.35 serrure .25
# 14. sa chaise
121:sonne sonne .16 .7
121:rire pas .20
121:bouchons plop .35
121:quiz clochette .35
122:veste toc .25
124 bois .35
125 tic .30
125+0.6 tic .30
126:arrive clochette .45
126:essoufflé souffle .35 .8
127:canard pop .30
129 whoosh .22
130 applaudissements .30 1.6
130:tienne boum .40
131 bois .40
131+0.1 verre .35
132 toc .45
133:finit verre .25
133:crie applaudissements .40 1.6
133:fouille papier .30
134 papier .30
135:ficelle gliss .28
135:clé metal .40
135:Au metal .30
135:deuxième boum .30
136 gliss .20
137 boum .18
# 15. cinq fois le même nom
138:cours pas_suite .45 1.0
138:boutique clochette .45
138:étiquettes verre .30
138:Adrien boum .55
139 verre .45
140 papier .40
141 verre .35
142 papiers .30 .6
142:souffle souffle .25 .6
144:toute boum .28
144:dimanche tampon .40
144:vingt tic .35
144:vingt+0.5 tic .35
# 16. enfermé
145:sonnes sonne .30 .8
145:cogne bois .65
146 tocs .40
148 serrure .40
148:clé serrure .30
149:beurre plop .40
149:ouvre-0.25 serrure .45
149:ouvre porte .40
# 17. chez Adrien
150 pas .28
150:chaise toc .25
150:assiette verre .25
150:verre verre .30
150:armoire boum .50
151 bois .35
152 bois .30
152:démonté metal .40
153 bois .30
154:doigt tic .28
155 whoosh .18
156 whoosh .20
156:argent papier .25
156:retard#1 clochette .30
158 bois .25
159 toc .22
161 bois .30
162 pop .20
163 porte .40
163:sonnes sonne .22 .5
163:non toc .30
163:neuf#1 porte .30
163:accord toc .30
163:accord+0.3 porte .30
# 18. ils arrivent
164:appelles bip .30
164:arrive porte .40
164:arrive+0.2 pas_suite .35 .7
165 pop .22
166 papier .45
167 bois .28
168 tic .20
168:heure tic .20
168:raconte tic .20
169 gliss .20
173 souffle .12 .6
175 papier .35
177 bois .45
# 19. le plan
178 bois .40
178:armoire clochette .40
178:pari pop .25
178:vingt tic .28
179 papier .30
179:heure tic .25
179:retard toc .28
180 papier .28
180:quarante pop .25
181 toc .20
183 papier .40
184 bois .40
184:quatre tic .25
185 papier .25
187 papier .22
189 toc .25
# 20. le pari
190:sonnes sonne .30 .7
190:cachent pas_suite .22 .6
191 porte .35
192:parier boum .28
193:blanc gliss .28
193:porte porte .45
193:rouvre porte .45
193:rouvre+0.4 grincement .25
194:heures tic .28
194:retard toc .30
195 croc .30
196 boing .35
196:sort boing .30
197-0.05 boum .80
197+0.45 porte .70
198 toc .18
199 pop .25
# 21. le petit non
200 pas .25
200:pancarte papier .45
201 metal .40
201+0.3 metal .30
202 pop .25
203 gliss .15
204 toc .35
207:main whoosh .16
208 boum .45
209:tête gliss .22
210 clochette .28
# 22. deux heures d'avance
211 alarme .22 .8
211:part porte .35
212 pas_suite .35 1.0
212:manteau whoosh .22
212:heures#1 pas_suite .35 .8
212:four#1 boing .30
213 pas_suite .30 .7
213:chaussette pop .28
213:double-0.2 serrure .65
213:double+0.2 serrure .65
214 papier .25
215 papiers .40 .9
215:beurre plop .35
215:dix-neuf tic .35
216:perdu boum .30
216:téléphone bip .30
217:garde gliss .18
218:repose toc .35
218:assoit bois .25
# 23. personne ne vient
221 tic .30
221:perdu clap .45
222:porte-0.15 clochette .40
222:personne souffle .22 1.0
224 toc .25
224+0.3 toc .25
226 tic .30
226+0.6 tic .30
227:sonne sonne .40 1.0
230 bois .35
231 pas_suite .45 .9
231:bleue metal .40
# 24. la course
232:ouvre-0.3 serrure .50
232:ouvre porte .50
232:tombe boum .45
233 metal .45
234 tic .30
235 pas_suite .40 1.2
236 boing .30
237:retard gliss .35
238:casse croc .40
238:chat miaou .35
238:arrête freins .35 .8
238:arrête+0.5 klaxon .25 .4
239:canard coin .60
239:petits coin .35
239:petits+0.5 coin .30
240 coin .30
241 tic .30
241+0.6 tic .30
241:vingt boum .25
242 whoosh .30
243 whoosh .35
245:soulevez bois .35
245:courez pas_suite .50 1.0
246 pas_suite .40 1.0
246+0.6 coin .35
# 25. dans le mauvais sens
247:manteau papier .20
247:porte bois .75
248 bois .40
249 bois .55
250 grincement .35
251:tournes whoosh .32
251:passe clochette .45
251:aligne verre .40
251:aligne+0.25 verre .40
251:aligne+0.5 verre .40
# 26. on souffle
253 verre .35
254 toc .30
256:chèvre chevre .35
256:chèvre+0.5 souffle .60 1.0
257:retombe verre .45
257:retombe+0.15 chevre .45
257:respires souffle .45 .9
257:cogner bois .60
258 pop .22
259 metal .28
260 verre .35
262 pop .22
263:souffle souffle .50 .7
263:paris toc .30
263:reprends whoosh .30
263:cinquante-neuf tic .40
263:reste tic .40
263:Adrien souffle .55 1.0
263:passe toc .22
264 cloche .45 1.6
264+0.8 cloche .45 1.6
265 verre .35
266:entêtement pop .22
266:lis papiers .35 .6
266:page revele .40
267 tic .25
268 tic .20
269 papier .28
271 bois .40
272:soupire souffle .20 .7
272:enlève papier .30
273:violette pop .40
273:violette+0.2 verre .45
273:essoufflée souffle .35 .7
# 27. bonsoir
274 cloche .14 1.6
274:boîte papier .25
274:seul pas .28
274:seul+0.5 pas .24
275 pas .20
275+0.6 pas .16
276 whoosh .18
277:poches papier .28
277:chaussure pop .30
279 metal .40
# 28. la crêpe au plafond
280:sonné tic .30
280:crêpe pop .28
280:seul boum .22
281 four .20 1.0
281:repris metal .25
282 tic .20
282:ficelle metal .30
283 metal .35
284 whoosh .28
284+0.3 plop .45
285:assiette verre .30
285:lance whoosh .32
285:bleue metal .45
286 papier .40
287 papier .30
287:toute+0.65 bois .45
288:frappe tocs .45
288:lundi-0.2 porte .45
289 bois .25
290:poses bois .45
290:autres clochette .25
# 29. cinq mille
291 whoosh .22
291:pancarte papier .35
293:méfiance gliss .25
294 toc .28
295 pas .30
296 bois .40
297:Trois whoosh .28
297:supplie pop .25
298 bois .35
299:onze piece .50
299:onze+0.3 piece .40
299:bouton toc .30
300 papier .40
300:caisse piece .30
301 bois .35
301+0.1 four .30 1.0
302:paie papiers .35 .6
302:clés metal .45
303-0.05 whoosh .55
303+0.3 boum .60
# 30. samedi
304 clochette .30
304:reprends bois .30
306 bip_rec .25
307 pop .20
307:Samedi pop .22
307:Un pop .24
308 verre .30
309 papier .25
310 pop .20
311 clochette .22
# 31. le palier
312 papier .28
312:chaussettes pop .35
312:claquer boum .85
312:claquer+0.02 porte .60
313 papier .30
314 croc .28
315 tic .28
316:montes pas_suite .45 1.2
316:ficelle metal .30
316:retard souffle .30 .7
317 bois .35
318:assis bois .40
318:voisine pas .24
318:voisine+0.5 pas .24
318:courses papier .22
319 pop .25
319:prénom clochette .28
"""
AMBIANCES = [('0', 'poste', .28), ('5', 'poste', .24), ('16', 'village', .28), ('23', 'poste', .26), ('31', 'cuisine', .24), ('43', 'cuisine', .24), ('54', 'poste', .24), ('67', 'poste', .26), ('76', 'cuisine', .24), ('83', 'poste', .24), ('95', 'nuit', .20), ('98', 'cuisine', .22),
             ('105', 'poste', .26), ('108', 'fontaine_soir', .26), ('109', 'cuisine', .22), ('121:quiz', 'poste', .24), ('138', 'poste', .24), ('145', 'cuisine', .22), ('200', 'village', .28), ('211', 'cuisine', .22), ('221', 'poste', .24), ('228', 'cuisine', .20), ('231', 'village', .24), ('232', 'cuisine', .22), ('238', 'village', .30),
             ('247', 'village', .22), ('251', 'poste', .24), ('274', 'fontaine_soir', .28), ('280', 'cuisine', .24), ('291', 'village', .28), ('297:Trois', 'fontaine_soir', .26), ('304', 'poste', .24), ('312', 'cuisine', .24)]
HUMEURS = [('0', 'curieux'), ('1', 'leger'), ('4', 'tension'), ('4:Donc', 'action'), ('5', 'leger'), ('14', 'tension'), ('15', 'triomphe'), ('16', 'tendre'), ('18', 'leger'), ('20:La', 'curieux'), ('21', 'leger'), ('22:quatre', 'triomphe'), ('23', 'leger'), ('24', 'curieux'), ('26', 'tendre'), ('27', 'curieux'), ('30', 'tension'), ('31', 'leger'), ('42:Mais', 'curieux'), ('43', 'leger'), ('52:Et', 'curieux'),
           ('54', 'leger'), ('58', 'action'), ('66:fêter', 'leger'), ('68', 'curieux'), ('70', 'leger'), ('75', 'curieux'), ('78', 'tendre'), ('81', 'curieux'), ('83', 'leger'), ('90:Le', 'tendre'), ('95', 'leger'), ('98', 'tendre'), ('104', 'tension'), ('105', 'curieux'), ('107', 'triomphe'), ('109', 'leger'), ('115', 'tendre'), ('121', 'tendre'), ('126', 'leger'),
           ('130:Tu', 'tension'), ('131', 'leger'), ('135:La', 'tendre'), ('136', 'tension'), ('145', 'curieux'), ('150', 'curieux'), ('155', 'tendre'), ('161', 'leger'), ('164', 'action'), ('169', 'tendre'), ('175', 'curieux'), ('178', 'action'), ('187', 'tendre'), ('190', 'curieux'), ('193', 'action'), ('198', 'curieux'), ('200', 'tension'), ('203', 'tendre'), ('207', 'tension'), ('209', 'triomphe'),
           ('211', 'leger'), ('215', 'tension'), ('217', 'tendre'), ('221', 'triomphe'), ('222:Et', 'tension'), ('231', 'action'), ('239', 'curieux'), ('241', 'tension'), ('245', 'action'), ('252', 'curieux'), ('256', 'action'), ('259', 'tendre'), ('263', 'tension'), ('266', 'curieux'), ('267', 'triomphe'), ('270', 'leger'), ('274', 'tendre'), ('276', 'leger'),
           ('280', 'leger'), ('288', 'tendre'), ('291', 'curieux'), ('297', 'leger'), ('302', 'action'), ('304', 'tendre'), ('312', 'leger'), ('316', 'triomphe'), ('318:une', 'tendre')]
SILENCES = [('31:claque', '31:et'), ('42:Mais-0.75', '42:Mais'), ('52:noir', '53'), ('130:tienne', '131'), ('138:Adrien', '139'), ('157', '158'), ('160', '161'), ('172', '173'), ('208', '209'), ('219', '221'), ('263:passe', '264'), ('312:claquer', '312:encore')]
