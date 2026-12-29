"""Bruits, ambiances et humeurs de la musique, calés sur les mots (même notation d'instant que les plans : 'n° de réplique:mot±s').
2_son.py lit ce fichier. Une ligne de BRUITS = instant  bruit  volume  [durée]."""
BRUITS = """
# 1. la place se vide
0:VILLE-0.05 whoosh .30
1 pneu_bus .55
1:trois tic .35
1:trois+0.35 tic .35
1:trois+0.70 tic .40
1:s'arrêtent gliss .30
2:coucou pop .30
2:lève pop .35
3:melons melon .5
3:melons+0.2 melon .35
3:caisse piece .45
3:beau pas_suite .30 .8
5:cognes poteau .85
5:cognes+0.02 bois .5
7:lampadaires poteau .22
8:retournes whoosh .30
8:retournes-1.1 fuite .55 1.5
8:disparu souffle .22 1.2
8:monsieur+0.3 fuite .30 1.0
8:bébé+0.4 roule .22 1.2
9:regardes-0.2 pop .22
9:fermée fermeture .40 .35
# 2. la poste
10-0.1 clochette .45
10:devient gliss .22
11 bois .30
13:décembre tampon .40
14 toc .45
15:jambe toc .25
16:distribuer pop .30
18:tend souffle .18 .7
18:balai boing .40
# 3. la tournée
19 timbre .45
19:décidé velo .30 1.6
20:porte porte .40
20:montre pop .35
20:grille-pain metal .40
20:chat pop .45
22 porte .18
22:roule boing .25
22:tires toc .55
22:tires+0.5 roule .16 1.8
22:laisser tic .30
23:mordu croc .40
23:couche bois .40
24 toc .40
24:cadre tic .30
24:retourné toc .40
25:remontes velo .30 1.2
25:chuchote grincement .45
25:Ça souffle .25 1.2
# 4. le gendarme
26:gendarme ralenti .25 1.6
27 toc .40
27+0.2 toc .40
28:arrête bois .30
29:tremblez billes .22 .9
31:café tic .30
33:remonte four .16 1.0
33:verrouille verrous .60
33:ceinture serrure .45
33:La souffle .20 .8
# 5. les enveloppes
34:qu'elle bois .35
35:glissé papier .55
35:glissé+0.35 papier .45
35:Dessus pop .30
36 papier .35
37:regarde tic .30
37:regarde#1 tic .30
37:encore tic .30
39:billet papier .50
39:tombe papier .40
39:chacune papiers .35 1.0
40 papier .45
40:Abonnez-vous clochette .40
41:Demain papier .35
42:balai bois .25
# 6. maman
43:montes pas .40
43:montes+0.35 pas .40
43:appelles sonne .22 .8
44:chat pop .30
47:guêpe guepe .16 .7
48 four .12 .9
48:écharpe pop .30
48:conduit klaxon .30 .8
48:guêpe-0.1 guepe .45 1.4
48:lui bois .40
48:lui+0.05 pas_suite .40 1.0
51:coiffeur+0.3 bip .30
# 7. le coiffeur
52 clochette .40
52:Ses ciseaux .55
52:Ses+0.22 ciseaux .45
52:Ses+0.40 ciseaux .55
52:Ses+0.56 ciseaux .40
52:Ses+0.80 ciseaux .55
52:Ses+0.98 ciseaux .45
52:Ses+1.22 ciseaux .55
53 ciseaux .25
55 metal .40
56 tic .30
56:Un ciseaux .70
56:Un+0.18 cloche .20 1.4
56:range papier .40
59:offert piece .40
59:Au clochette .45
59:Au+0.5 porte .45
60:Alors pop .20
# 8. la boulangerie
61 papier .40
61:farine souffle .35 .5
62 clochette .45
62:collent bois .50
63:four metal .45
65 papier .35
67 pop .30
68 bois .35
70:ours pop .30
71:kebab gargouille .30 .8
73:regarde cloche .16 1.2
# 9. le maire
74:porte clochette .50
74:respire souffle .35 .9
75:pousse bois .45
75:pousse+0.2 pas .35
75:prend papier .30
75:croissant tic .25
78:Lui poteau .40
79:sourire pop .25
79:croissant+0.25 melon .55
79:croissant+0.55 melon .25
82:Venez toc .25
82:Tout+0.5 clochette .35
# 10. le bureau du maire
83:ferme porte .40
83:clé serrure .65
83:pose toc .60
84:bus pneu_bus .22
86 tic .28
86+0.9 tic .28
86+1.8 tic .28
87:Restez bois .55
88 porte .45
88:toute grincement .35
89:rideaux souffle .22 1.2
90 tic .30
90+0.35 tic .30
90+0.7 tic .30
90:Alors cloche .22 1.2
# 11. la rue
91 fuite .40 1.2
91:Alors pop .30
92 klaxon .16 .4
92:pousse four .40 1.6
92:trop timbre .25
93:goûter papier .30
93:poses metal .35
94 bois .35
96:rendent papier .35
96:ajoutent papier .35
96:genoux bois .35
97 velo .25 .9
98 pop .30
99:sortent four .30 .9
99:Et bois .30
100 porte .30
101 fuite .25 .9
# 12. madame Rose
102 velo .20 1.2
102:ouvre porte .40
104:thé eau .30 1.4
104:jusqu'à eau .45 .9
106 tic .20
107 gel .30
108 metal .40
109:coupé tic .35
109:ou papier .35
110 papier .35
110:Et papiers .22 .7
112 bois .30
113 grincement .20 .5
# 13. la photo
114:bal cloche .18 1.4
114:feu fusee .30 1.6
114:caisse metal .35
115 papier .30
115:porte papier .30
117 sonne .20 .6
117:maintenant bois .40
118:personne verre .40
120 pop .25
121 grincement .18 .5
121:sur-0.05 revele .60
122:ride tic .25
123:sur pop .35
123:Et pop .30
124 cloche .30 1.8
# 14. elle a peur aussi
126 souffle .15 .6
126:retire whoosh .28
127 metal .40
128:cognes bois .80
128:cognes+0.05 verre .40
132:tableau souffle .22 .7
133:bizarre pop .25
134 porte .35
134:porte boum .25
134:Même souffle .20 .6
# 15. papa au téléphone
135 porte .30
135:appeler sonne .25 .9
136 porte .35
136:une-0.05 guepe .50 1.2
138:entends camion .30 2.2
141 bois .40
143 pop .30
144 bois .20
# 16. le soir du bal
145 cloche .25 1.8
145:gâteau tic .20
145:fumée-0.1 feu .45 2.4
146:tousse souffle .25 .6
146:porte serrure .55
146:porte+0.45 serrure .50
148 boum 1.0
148:ressort feu .40 2.0
149:monsieur pas .35
149:tient metal .40
150:Va-t'en alarme .10 1.6
151:court pas_suite .45 1.6
151:c'est camion .50 1.8
151:c'est+0.1 klaxon .28 .8
# 17. il comprend
152 bois .20
155:tout cloche .20 1.4
155:maire metal .35
158:boulangerie clochette .30
159:moucher mouchoir .60
159:moucher+0.8 mouchoir .40 .5
162 pop .25
162:suis guepe .35 1.0
# 18. la fontaine
163 pas .40
163:montes bois .35
163:montes+0.3 plop .35
165:baisse souffle .18 .7
166 pas .40
166+0.5 pas .40
167 bois .40
167:PETIT pop .40
168:feu feu .18 1.0
170 cloche .30 1.8
171 piece .40
171:trois#1 piece .40
171:tête pop .25
# 19. Inès le croit
172 porte .40
173:four metal .25
176 papier .30
178-0.12 bois .55
180:assoit bois .35
182 papiers .20 .6
# 20. le four
183 pas .25
184 clochette .40
184:sortir four .60 1.8
186 tic .20
189 bip .35
190:flammes feu .15 .9
190:après bois .30
191 demarre .45 1.8
191:carré pop .22
191:asseoir bois .30
# 21. derrière la mairie
192:bruit bois .45
193 pas .35
193+0.35 pas .35
194 four .25 .9
194:carton bois .40
194:tombent papiers .60 1.4
195 papier .30
197:voiture metal .30
197:s'en serrure .50
200 tic .25
201 pop .25
203 cloche .20 1.3
# 22. faire peur
204:souris pop .20
205 pop .45
206 gliss .30
207:fenêtre whoosh .25
210:cognes bois .85
210:cognes+0.05 grincement .20 .4
210:doigt pop .35
211 cloche .20 1.4
# 23. la guêpe
212 camion .35 2.6
216:bzzz-0.4 guepe .55 1.6
217 guepe .25 1.0
218 guepe .20 .8
219 guepe .40 1.0
220 guepe .16 .8
220:Mon camion .30 1.6
# 24. la file
221 cloche .30 1.8
222:remplit papier .45
222:remplit+0.3 papiers .30 .7
222:moteur ralenti .60 2.2
222:s'en serrure .35
223 papier .35
224 pas .65
224+0.75 pas .65
224+1.5 pas .65
224+2.25 pas .65
225:lampadaire tic .20
225:plein poteau .95
225:plein+0.02 bois .60
226 coeur .55
226+0.8 coeur .55
226:Inès tic .30
227 souffle .20 .8
227:grésille grille .65 1.1
227:s'éteint ampoule .90
228 bois .25
# 25. donne
231:Donne toc .40
232 tic .30
232+0.6 tic .30
232+1.2 tic .30
234 cloche .24 1.5
235 coeur .50
235+0.9 coeur .50
235+1.8 coeur .50
235:donne bois .40
236:ouvres fermeture .55 .6
236:rends papier .55
237 pop .20
240 pop .35
240:remorque metal .40
# 26. il neige
241 whoosh .35
241:saute porte .50
241:démarre demarre .75 1.8
242 camion .85 3.0
242:phares allume .35
242:camion klaxon .75 1.3
243 freins .80 1.5
243:remorque four .50 .9
244:renverse fracas 1.0
244:renverse+0.6 papiers .60 2.6
245 papier .35
246 papier .45
246:farine souffle .30 .6
249 grincement .25 .5
# 27. pardon
250 pchit .75
250:portière porte .60
250:recule fuite .35 .9
252 billes .16 1.0
253:recule pas .40
253:cogne bois .85
253:cogne+0.05 clochette .50
255:tombe papier .45
257 bois .20
260 feu .25 2.2
261 cloche .24 1.8
262 pas .30
# 28. la caisse
266:tapote tocs .45
266:tapote+0.7 tocs .40
266:camion klaxon .14 .4
267:caisse metal .45
269 tic .25
269:monte porte .55
269:gendarme verrous .45
270 serrure .30
# 29. la guêpe est là
271 applaudissements .30 1.8
271:melons melon .45
272:petite guepe .50 1.8
272:sort guepe .35 1.0
273 bois .40
273:LÀ guepe .45 .8
273:SUIVI pas_suite .60 1.2
275:monté metal .55
275:guêpe guepe .35 1.0
276 pop .20
# 30. les noms
277 toc .30
277:feu feu .30 1.0
277:fermé serrure .45
277:quand boum .25
278 timbre .45
278:enveloppes velo .28 1.4
278:nom papier .45
279 porte .45
279:entrer pop .25
279:chat pop .35
280 tic .25
280:mord croc .80
280:mord+0.1 papier .35
281 bip .30
283 pop .25
# 31. le pompon
284 porte .40
284:buée souffle .20 .7
284:chaud verre .25
285 toc .25
285:pompon pop .40
287:four four .50 1.4
287:trois boing .20
289 verre .30
289:four bois .30
# 32. comme lundi
290 timbre .30
290:s'arrêtent gliss .28
291:coucou pop .30
291:cognes poteau .85
291:cognes+0.02 bois .5
293 applaudissements .35 2.0
293+0.3 fuite .18 .8
"""
# ambiance de lieu : (début, nom, volume), jusqu'à la suivante
AMBIANCES = [('0', 'village', .30), ('10-0.05', 'poste', .30), ('19', 'village', .28), ('34', 'poste', .28), ('43', 'fontaine_soir', .20), ('52', 'poste', .24), ('59:Au', 'village', .26), ('62', 'poste', .26), ('83', 'poste', .28), ('88', 'fontaine_soir', .24),
             ('89', 'poste', .26), ('91', 'village', .28), ('102:crie', 'cuisine', .26), ('134', 'village', .26), ('135', 'poste', .22), ('145', 'nuit', .28), ('145:fumée', 'feu', .24), ('151:Alors', 'nuit', .26), ('152', 'poste', .20), ('163', 'village', .30), ('172', 'poste', .26),
             ('192', 'fontaine_soir', .16), ('194', 'fontaine_soir', .28), ('195:Il', 'fontaine_soir', .16), ('212', 'cabine', .40), ('221', 'fontaine_soir', .30), ('277', 'poste', .24), ('278', 'village', .28), ('284', 'cuisine', .22), ('290', 'village', .30)]
# humeur de la musique (un seul morceau, 2_son.py) : change à la mesure la plus proche
HUMEURS = [('0', 'curieux'), ('5', 'leger'), ('8:plus', 'curieux'), ('19', 'leger'), ('25:quelqu', 'curieux'), ('34', 'curieux'), ('43', 'leger'), ('52', 'curieux'), ('72', 'tendre'), ('74', 'curieux'), ('83', 'tension'), ('88', 'tendre'), ('89', 'tension'),
           ('91', 'leger'), ('99', 'curieux'), ('102', 'tendre'), ('107', 'tendre'), ('111', 'curieux'), ('114', 'tension'), ('121', 'tension'), ('125', 'tendre'), ('127', 'curieux'), ('134', 'curieux'), ('135', 'leger'), ('138', 'tension'), ('145', 'curieux'), ('145:fumée', 'action'),
           ('149', 'tension'), ('152', 'tendre'), ('155', 'curieux'), ('156', 'tendre'), ('162:suis', 'leger'), ('163', 'action'), ('166', 'tension'), ('172', 'curieux'), ('178', 'tendre'), ('181', 'curieux'), ('190', 'tendre'), ('192', 'curieux'), ('195', 'tension'), ('201', 'action'),
           ('204', 'curieux'), ('212', 'tendre'), ('216', 'curieux'), ('220', 'triomphe'), ('221', 'tension'), ('234', 'action'), ('236', 'triomphe'), ('238', 'tension'), ('241', 'action'), ('245', 'curieux'), ('249', 'tension'), ('251', 'curieux'), ('255', 'tendre'), ('267', 'curieux'),
           ('269', 'triomphe'), ('272', 'action'), ('276', 'curieux'), ('278', 'triomphe'), ('284', 'leger'), ('290', 'curieux'), ('291:cognes', 'triomphe')]
# silences voulus (la musique s'efface, l'ambiance reste) : (début, fin)
SILENCES = [("1:s'arrêtent", '2'), ('8:disparu', '8:monsieur'), ('79:tête', '81'), ('121:sur-0.6', '121:sur'), ('138', '139'), ('146:porte', '147:Pardon'), ('225:plein', '229'), ('235', '236'), ('242:camion-0.4', '242:camion'), ('253:cogne', '256'), ('258', '261'), ("290:s'arrêtent", '291')]
