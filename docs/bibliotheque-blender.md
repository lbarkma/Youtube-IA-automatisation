# Bibliothèque Blender Ifstorm (Shorts et longues)

Tout ce qui est réutilisable d'une vidéo à l'autre, dans `scripts/blender/`. Avant de construire un décor ou un geste, regarde ici.
À chaque Short, on ajoute ce qui est nouveau. Quand la liste sera assez longue, le moteur automatique piochera dedans (Bryan, 22/12/2026).

## Décors

| Décor | Module | Places des persos |
| --- | --- | --- |
| Maison de campagne, jardin, moulin | `decor_maison_campagne.py` | exemple `exemples/jardin_une_nuit` |
| Hall de gare | `decor_hall_gare.py` | exemple `exemples/fois_1` |
| Rue et cuisine « gravité à minuit » | `decor_rue_minuit.py` | exemple `exemples/gravite_minute1` |
| Salon de Noël (cheminée, sapin, table) et vitrine de bijoutier | `decor_salon_noel.py` : `salon`, `vitrine` | `salon(...)['places']` |
| Amphi (titre du tableau au choix) | `decor_fac.py` : `amphi` | `prof`, `rangs[k][i]` (assis) |
| Cuisine de coloc, frigo ouvert | `decor_fac.py` : `coloc` | `frigo`, `gauche` |
| Cantine (menu au choix) | `decor_fac.py` : `cantine` | `g`, `d`, `gg`, `dd`, `fond` (assis) |
| Campus sous la neige, le soir | `decor_fac.py` : `campus` | `g`, `d` |
| Marché de Noël, le soir | `decor_marche_noel.py` : `marche`, `chalet` | `g`, `d` |
| Piscine vue en coupe (dessus et sous l'eau) | `decor_piscine.py` : `piscine`, `bulles`, `lumiere` | `fond`, `fond_g`, `fond_d` (assis sur un transat), `bord_g`, `bord`, `bord_d` |
| Boulangerie (comptoir, pains, ardoise) | `decor_boulangerie.py` : `boulangerie`, `baguette`, `croissant` | `comptoir`, `g`, `d`, `dd`, `porte` |
| Gymnase (panier, gradins, tableau de score) | `decor_gymnase.py` : `gymnase`, `ballon` | `g`, `d`, `dd`, `panier`, `gradin` |
| Salle des fêtes (`anniversaire`, `bal` ou `nouvel_an`, titre au choix) | `decor_fete.py` : `salle`, `confettis`, `ballon`, `gateau`, `compte` (compte à rebours) | `g`, `c`, `d`, `dd`, `fond_g`, `fond_d`, `table`, `chaise` |
| Chambre d'étudiant, avec ou sans cabane de draps | `decor_chambre.py` : `chambre`, `cabane` (seule, dans n'importe quel décor), `drap` | `cabane`, `g`, `c`, `d`, `porte`, `lit` |
| Appartement de famille en hiver (cuisine, table, buffet, porte d'entrée), fait pour le 16:9 | `decor_appart.py` : `appart(sc, fete='19 ANS')` ou `fete=None`, `lumiere` | `devant_g`, `devant_d`, `table[0..3]`, `cuisine`, `frigo`, `porte`, `bocal` |
| Ville des robots (rue en fête, 7 façades, horloge, bornes de recharge, banderole « BON RETOUR LES HUMAINS »), 16:9 | `decor_ville_robots.py` : `ville(sc, fps, duree, heures=[(t, '8:11')])`, `portique(sc, fps, [(t, 'attente' ou 'vert' ou 'rouge')])`, `bulle(pos)`, `foule(...)` + `file_attente()`, `frigo_mot(pos)`, `fusee(...)`, `lumiere` | exemple `exemples/dernier_humain/min1` |
| Appartement de la famille robot (celui de `decor_appart`, vue sur la ville, liste « Avant de sortir ») | `decor_ville_robots.appart_robots(sc, vue=image, heure='7:00')` | même exemple, décor B |
| Appartement le soir (ville allumée par la fenêtre), chambre d'enfant, garage, gare de jour ou de nuit avec consignes numérotées, boulangerie, cantine, amphi | `decor_lieux_robots.py` : `appart_soir(sc, heure)`, `chambre(sc)`, `garage(sc, fps, duree)`, `gare(sc, fps, duree, heures=, arrive=, part=, nuit=, ouvertes=)`, `boulangerie(sc)`, `cantine(sc)`, `amphi(sc)` ; chacun rend les positions utiles (`P['poubelle']`…). Puis `lumiere(sc, 'interieur' / 'jour' / 'nuit')` | `exemples/dernier_humain/ch2` à `ch5` |
| Fête à l'appartement (« BIENVENUE », fanions, ballons, porte ouverte sur le palier) | `appart_soir` + `decor_appart._decorer('BIENVENUE')` + `decor_lieux_robots.porte_ouverte()` (rend la place de celui qui entre) | `ch5`, décor F |
| Salle de classe de lycée : pendant le cours (tableau, tables d'élèves, trente photos de classe où le prof vieillit) ou le soir du pot de départ (trente gobelets, gâteau, banderole) | `decor_classe.py` : `classe(sc, pot, sans)`, `papier` (feuille lisible, une ligne entourée), `papiers` (retenues agrafées à un dossier), `gobelet`, `lumiere` | `prof`, `rangs[k][i]`, `porte`, `photos` ; exemple `exemples/prof_1` |
| Rue la nuit avec le gros camion rouge de Papa vu de face (cabine éclairée, deux places, dessins d'enfant au fond), son tableau de bord en gros plan (dessins, anniversaires entourés en rouge), boîte de magicien d'où ne sort que la tête, gamelle « PAPA » | `decor_camion.py` : `rue(sc)`, `tableau_de_bord(sc)` (décor à part), `boite_magique(pos)`, `gamelle(pos)`, `dessin(k)`, `lumiere` | Short PÈRE du 7/01 (`exemples/pere_1`) |
| Cuisine de Maman et sa vitrine à rêves (sept niches : guitare, mer, voyage, pâtisserie, photo, diplôme, micro), le soir ou le jour | `decor_maman.py` : `cuisine(sc, heure, jour)`, `eteint` / `allume` / `prend(P, fps, i, t)` (un rêve s'éteint, se rallume, quitte sa niche), `guitare`, `micro_pied`, `lumiere` | `c`, `g`, `d`, `poubelle` ; exemple `exemples/maman_1` |

Contrôle rapide d'un décor vide : `python decor_fac.py cantine sortie 50`, `python decor_marche_noel.py sortie 50`.

## Persos, objets, étiquettes

- `cartes_toi.js` : gestes (`POSES`, `GESTES`), jambes (`JAMBES`), objets tenus (`SPR` : téléphone, billet, cadeau, yaourt, loto, piment, verre, coupe, ballon de basket, baguette…).
  Une pose sur mesure s'écrit `[[4 nombres], [4 nombres]]` (bras gauche, bras droit de l'image).
  Le texte d'un objet tenu (facture, tickets, console) se lit toujours à l'endroit, même quand le perso regarde à gauche. Un geste mal écrit arrête le dessin avec la liste des gestes possibles.
- Objets tenus du 27/12 (suite) : `gobelet_rouge`, `dossier` (BOURSE, CE SOIR), `fiches` (ORAL), `billet_londres`.
- Du 27/12, Short PÈRE : objets tenus `gamelle`, `oignon`, `scie` ; coiffure `hairStyle: 'magicien'` (haut-de-forme) ; un enfant = la même carte avec `co(nom).scale = (.66,) * 3`.
- Objets tenus du 27/12 : `bebe` (emmailloté, pose des deux bras `BERCE` dans `exemples/maman_1`), `guitare` (en bandoulière, pose `JOUE` : une main sur le manche, l'autre gratte), `affiche` (concours, déchirée).
  Un objet dessiné doit tenir dans 256 × 256, sinon il est coupé net : le réduire et augmenter sa taille max (3e valeur de `SPR`).
- Refaire quelques images : `"base"` = le 1er rendu COMPLET (pas un rendu partiel, qui ne contient que ses propres images), et `rendus` = toutes les images refaites depuis.
- Avant de livrer : `python scripts/blender/eclair.py <exemple> montage.mp4`. Il signale l'éclair d'une image quand un réglage du plan suivant change une image trop tôt. Un changement à une coupe se cale sur la 1re image du nouveau plan, pas avant.
- Volumes posés l'un sur l'autre : jamais deux faces exactement au même plan (Blender y fait des taches noires) ; décaler d'un millimètre.
- `chiffres_toi.py` : chiffre au-dessus de la tête (« 3 fois », « 37 mensonges », « 128 battements ») ou étiquette « SECRET » (`fois='secret'` ; `Chiffres(bandeau='RÉSOLUTION')` pour un autre mot).
  Le chiffre disparaît avec son perso, et quand la tête sort du cadre.
- `effets_toi.py` : traits de vitesse (`trainee`, avec `plat=True` si la caméra regarde dans l'axe de la course), nuage de poussière (`poussiere`), fumée (`fumee`).
  Options du 24/12 : `poussiere(..., ecart=.6)` resserre le nuage ; `fumee(..., lum=.18)` pour une vapeur modelée et pas blanche ; `gouttelettes(sc, fps, t0, pos, n, r, portee)` pour un éternuement ou des éclaboussures.
  Déplacer un perso d'un coup : voir `aller()` dans `exemples/vitesse_1/3_scene.py`.
- `effets_toi.eau` : une carafe d'eau lancée (jet liquide, éclaboussure, ruissellement). Avec les objets `carafe` puis `carafe_verse`.
- Manche en feu : alterner les objets tenus `feu1`, `feu2`, `feu3` toutes les 3 images. Autres objets du 23/12 : `assiettes`, `robe` (tachée), `poubelle`.
- Pourcentages : `Chiffres.poser(nom, [(0, '40 %')], fois=False)`, et `roule(…, suffixe=' %')` pour le faire défiler. Le chiffre reste toujours entier à l'image.
- `animaux_toi.js` : animaux animés. Un chien pour l'instant (assis ou dressé ; content, juge, triste, joie, lèche ; queue qui bat ; couleurs au choix). Dans la scène : `s.animaux(json, {nom: position})`.
- `inserts_toi.js` : gros plans dessinés (bague, reçu, étiquette de prix…).

### Robots et déguisement (longue « dernier humain », 23/12)

- `exemples/dernier_humain/roles.py` : `robot(nom, metal, graine, forme=, dessus=, coiffe=, torse=, klaxon=, moustache=)`, `passant(i)` (figurants tous
  différents), `hero(deguise=True)` (passoire + peinture grise + carton), et les rôles Maman, Puce, Turbine, Klaxon, Boulon, inspecteur.
- Cartes : `dort` (plages où le perso dort debout), `coule` (plages où la peinture coule), `passoire`, `peinture`, `carton`.
- Sprites tenus : laisse, detecteur, detecteur_x (« PANNE »), pinceau, passoire. Sons : gargouille, pouet, alarme, bip, allume, fusee.
- `voix_robot.py` : effet robot léger sur des voix déjà faites (0 crédit), une dose par personnage.
- `decor_ville_robots.py` : `ville(en_face=True)` construit les deux côtés de la place (sinon les contre-champs montrent le vide), `_fanions` (guirlandes),
  `tache_soleil(pos, vise, …)` (soleil à quatre carreaux qui entre par une fenêtre hors champ ; placer la lampe SOUS le plafond).
- `exemples/dernier_humain/min1/3_scene.py` : `fixe(plan, position, vise)` = caméra posée ; `epaule(plan, dos, sujet, cote)` = par-dessus l'épaule, l'amorce
  au bord du cadre, sans cacher celui qui parle.
- Remonter une histoire sans racheter de voix : dans le JSON du script, `"src": n` reprend la réplique n déjà enregistrée et `"mots": [[i, j], …]` n'en garde
  que ces mots (`voix_main.extraits`, coupe à l'endroit le plus calme). Vérifier les coupes sur un spectrogramme.

- Objets animables de `decor_lieux_robots.py` : `passoire_3d` (roule en tournant autour de Y), `melon_3d`, `gant_3d`, `tete_robot`, `petits_pois(fps, t0, départ, vers)` (tombent et roulent), `machine_3d(fps, pos, bascule)` (écran 2 puis 3), `detecteur_fumee(pos, fps, sonne=[[t0, t1]])`, `couveuse(pos)`, `pile`. `V._affiche(...)` + `image(...)` = n'importe quel papier lisible en gros plan.
- Vapeur : `effets_toi.vapeur(fps, pos, [[t0, t1]])` (filets ondulés dessinés). `fumee()` fait des boules blanches visibles dès que le plan est serré.
- Mains (24/12) : `pouce` et `index_haut` ont été redessinés dans `toi2d.glove` parce que, vus de près, on lisait un doigt d'honneur. Un geste à un seul doigt se vérifie toujours en gros plan.
- `collier='12'` (clé de consigne) se lit à l'endroit même quand la carte est retournée.

## Fabriquer un Short à la main

1. Script dans `data/shorts-blender/`, voix par `.github/rendu3d.json` (`audio_only`). Voix déjà payées : `voix_main.py` mélange une ancienne bande et des phrases neuves.
2. `temps.py` (avec `temps_main.py`) : découpage en plans calé sur les mots.
3. `2_persos.py` : gestes, expressions, objets. `3_scene.py` (avec `scene_main.py`) : décor, caméras, regards, chiffres.
4. Images d'essai : `PLAN=a1,b2:.9 PCT=40 python 3_scene.py A sortie`. Regarder TOUS les plans, puis `verifier_plans.py`.
5. `4_montage.py`, puis rendu GitHub par `.github/blender_scene.json`. `5_final.py` (avec `final_short.py`) : musique, bruitages, sous-titres, choix A/B, −14 LUFS.
   Avant : `HAUT=hauteurs.json python 3_scene.py A x` mesure où poser les sous-titres de chaque plan pour qu'ils ne couvrent jamais un visage
   (quelques secondes, rien n'est rendu) ; `5_final.py` lit ce fichier.
6. Relire la vidéo entière avec le son, et les 3 premières secondes sans le son.

Modèles les plus récents à copier : `exemples/vitesse_1` (persos qui se déplacent, 3 décors), `exemples/sous_eau_1`, `exemples/ressent_1` (le plus court).

## Fabriquer une longue (16:9)

- Un dossier par scène du script (« chapitre ») : `exemples/deteste/c01_…`, `c02_…`. Les persos communs sont dans un seul fichier (`exemples/deteste/roles.py`), donc la tenue ne change jamais d'un chapitre à l'autre.
- `Scene(…, format=(1920, 1080))`, `assembler_script(…, scenes=[k])` pour la voix d'un seul chapitre, `"pause": 0.3` sur une réplique du script pour un silence après elle.
- `s.placer(nom, [(t, position), …])` change un perso de place pile à la coupe.
- Aucun plan sous 0,5 s : vérifier avec `python temps.py`.

- Cadrages communs d'une longue : `exemples/dernier_humain/cadres.py` (`k = Cadres(s)` : `pres`, `fixe`, `duo`, `epaule`, `aller`, `seulement(noms, plans…)`, `voir(objets, plages…)`, `groupe`, `bouger`). `seulement` : une seule fois par perso.
- Préparer les plans AVANT les voix : `1_assembler.py` sans voix écrit un minutage estimé (17 caractères par seconde), les plans sont calés sur les mots et suivront les vraies voix. Le rendu complet se fait seulement après les voix.
- Réplique ajoutée après coup dans un chapitre déjà réglé : `Temps(__file__, ajouts=(2,))` la sort de la numérotation (`m.AJ[0]`), les autres gardent leur numéro.
- `montage_chap.py chN` écrit `montage.json` et la demande de rendu GitHub. Contrôle avant rendu : milieu, début (4 %) et fin (95 %) de chaque plan.

### Son d'un chapitre de longue (24/12)

- `exemples/dernier_humain/son_chap.py chN muet.mp4 voix.wav sortie.mp4` mixe voix, bruits, musique et ambiances du fichier `chN/sons.py` (listes `B`, `MUS`, `AMB`). `--essai out.wav` vérifie sans voix ni image que chaque mot cité existe et que rien ne tombe hors du chapitre.
- Chaque bruit est calé sur un mot (`w(réplique, 'mot')`), un plan (`R['b2']`) ou une réplique (`T[8]`), jamais sur une seconde : quand les vraies voix remplacent le minutage estimé, le fichier ne change pas.
- Sons ajoutés à `son_toi.py` : `coeur`, `metal`, `roule`, `billes`, `train`, `souffle`, `tampon`, `tchi` (éternuement), `gel`, `chuchotis` ; musique `berceuse` (piano tendre, pour les moments d'émotion). Alarme : volume 0,2 à 0,4 ; au-dessus elle couvre tout.
- `son_toi.moyenne(x, n)` remplace `np.convolve(x, np.ones(n) / n, 'same')` : même résultat, des centaines de fois plus rapide sur une longue.

## Allonger un Short pour TikTok (plus de 60 s, règle de Bryan du 23/12)

1. Images sans sous-titres : `.github/images_sans_texte.json` (images d'un rendu de moins de 3 jours), ou la vidéo déjà dans la release `rendus-3d`.
2. Écrire une vraie scène en plus (12 à 15 s : un retournement, puis un vote de 3 s), pas du remplissage. Voix seules par `.github/rendu3d.json` (`audio_only`).
3. Scène du couloir du lycée (`toi_lib.py`, `visages.py`) : copier `short_chances_suite.py`, rendre par `.github/blender_couloir.json`.
4. Montage : garder le Short jusqu'à la dernière phrase avant son vote, puis la scène en plus. Refaire musique, bruitages, sous-titres et boutons avec `final_short.py`.
   Boutons A et B en haut (y 200 et 335), affichés ensemble dès « Tu réponds quoi ? », rien d'important sous y 1550, moins de 25 Mo.
5. La vidéo s'arrête juste après la réponse B : sur « combien de FOIS », les gens partent dès que le vote commence.

## Pièges

- Deux cartes à moins de 8 cm l'une de l'autre en profondeur se traversent. Devant un meuble (frigo, mur), baisser `cartes_toi.INCLINE_MAX`.
- Un bras trop bas est caché par la table : monter les mains au-dessus du plateau.
- Le chiffre doit être déjà en place à la 1re image : `final_short.py` s'en occupe.
- Pousser `.github/blender_scene.json` ou `.github/rendu3d.json` lance un rendu. Plusieurs rendus d'une même branche peuvent tourner ensemble (20 machines au total).
- Un perso ne regarde jamais une cible presque dans l'axe de la caméra (il se retournerait sans arrêt) ni quelqu'un placé plus loin que lui
  (on ne verrait que l'arrière de sa tête) : viser un point sur le côté, devant lui.
- Sous l'eau, la caméra reste devant la vitre (y < 0) et les chiffres passent devant avec `Chiffres(avance=.62)`.
- La fumée ou un objet posé devant un perso ne doit pas passer devant sa bouche : le décaler de 40 cm sur le côté.
- Objet tenu en gros plan : geste `gobelet` (devant le ventre). Avec `tend`, l'objet sort du cadre en 9:16.
- Un perso qui court : une ligne droite par plan et la caméra qui le suit (`suit()` dans `exemples/resolutions_1/3_scene.py`), les coupes cachent les virages.
- Script sans voix (crédits à attendre) : `voix_main.assembler_script(script, sortie, ICI)` donne un minutage estimé, assez juste pour poser tous les plans.
- Premier changement de plan avant 1 s.

## Ajouts du 24/12 (Short « Papa attend ton appel »)

- `decor_cuisine.py` : cuisine du soir de Papa, `cuisine(sc, ph, tmp, saisons=[(image, 'hiver'|'ete'|'automne')], carte='MON GRAND')` puis `lumiere(sc)`. Table mise pour deux, carte sur la 2e assiette, chaise vide, photo et dessins du fils ; la fenêtre change de saison à l'image voulue (une ellipse sans texte).
- Gare de nuit : voir `exemples/appel_1/3_scene.py` (verrière bleu nuit, lumières baissées, lampes `quai`, tableau « DERNIER TRAIN » qui n'apparaît qu'au bon moment).
- `voix_main.assembler(..., attente={ligne: s}, garde=(lignes))` : silence de plus après une réplique, et lignes dont on garde les pauses (scènes émues). Les sous-titres sont reconstruits depuis le texte : plus de fin de phrase perdue.
- `inserts_toi.js`, téléphone : `"etat": "Ça sonne…"` remplace la durée d'appel. Écrans fixes (contacts, appel) : `exemples/appel_1/ecrans.py`, rangés dans `ecran_*/0001.png` ; outils communs (police, pastille avec la tête d’un perso) dans `ecrans_tel.py`.
- `son_toi.py` : `tonalite` (« ça sonne »), `sonnerie`, `vibreur` ; durée en 4e valeur.
- `cartes_toi.js` : objet tenu `pigeon` (avec la casquette de Théo).
- PIÈGE voix : un personnage absent de « voices » dans le script reçoit la voix de Noé (jeune garçon). Toujours donner une voix à chaque perso ; `prof` et `pere` = H, `mamie` = EMuO6fFLrXKOryHzij6K.
- `chien_toi.js` : un CHIEN animé (même encre que les persos). Dans 2_persos.py : `{'nom': 'biscuit', 'type': 'chien', 'pose': [[0, 'assis']], 'expr': [[0, 'content']], 'queue': [[0, 2]], 'tient_t': [[0, 'laisse']]}`. Poses : assis, patte, saute, debout (avec `marche`), couche ; expressions : content, triste, surpris, malin, dort ; dans la gueule : laisse, cle, papier. Il se pose, regarde (VISE) et reçoit un chiffre comme un perso.
- `decor_chien.py` : `entree(sc, nom='BISCUIT')` (porte rouge, manteaux, panier au nom du chien), `parc(sc)` (allée, bancs, étang, ville au loin, fin d'après-midi), `veto(sc)` (table d'examen, affiches, horloge à 17 h 55), puis `lumiere(sc, 'entree'|'parc'|'veto')`.
  `entree(sc, None, ouverte=True)` : la même entrée sans chien, un dessin d'enfant au mur, porte ouverte sur la rue enneigée le soir.
- `decor_chambre.py` : `chambre(sc, moment, mur=, raie=, affiches=(((mots), fond, encre),), places=((x, z, inclinaison),), pancarte=)` change la chambre d'occupant (bleue pour toi, rose pour la petite sœur) ; `affiches=()` quand un chiffre passe devant ce mur.
- `decor_papi.py` (27/12) : `salon(sc, ouverte=False)` = salon de grand-père (fauteuil rouge, dix photos dessinées, horloge, lampadaire, porte fermée ou ouverte sur la neige) ; `efface(P, fps, i, t, 0|1)` fait pâlir ou revenir la photo i ; `pouf(pos)` pour s'asseoir à côté ; `etang(sc)` = étang d'été avec ponton ; `velo(pos)`, `grenouille(pos)`. `lumiere(sc, 'salon'|'etang')`.
- `decor_garage.py` (27/12) : `garage(sc)` = garage de Papa (voiture de profil, outils, étagères, pneus) ; `voiture(pos, coul)` seule pour une rue ou une allée, `rayure(P['voiture'])`, `velo_raye(pos, rot)`, `vase(pos)` / `vase_casse(pos)`, `frites(P['bocal'])` dans l'aquarium de `decor_appart`. `profil(nom, points, y0, y1, matière)` : toute silhouette épaissie aux arêtes rondes. Exemple `exemples/frere_1`.
- `decor_appart.appart(sc, None, soir=False)` (27/12) : le salon de jour, vue sur un village au soleil (souvenirs d'enfance).
- Coiffure `'hairStyle': 'papi'` (toi2d) : crâne dégarni et touffes blanches. À prendre pour tout grand-père : la frange ordinaire en gris fait un V au milieu du front et lui donne l'air fâché. Objets tenus `album` (photos) et `place` (concert).
- Voix de grand-père : `GFj5Qf6cNQ3Lgp8VKBwc` (Olivier D). Le champ « set » d'un script doit être un décor connu du moteur (`kitchen_real`…), même si tout est fait dans Blender : sinon l'enregistrement des voix s'arrête.
- Gros plan d'un perso à côté d'un autre : le décaler (0,3 m) pendant ce plan avec `s.placer`, pour que l'épaule du voisin ne dépasse pas au bord.
- `exemples/soeur_1/faux_frere.png` : faux grand frère (sweat rempli de coussins, assiette dessinée au feutre), carte posée avec `s.C.carte`.
- Réplique trop faible (chuchotée) : monter le gain puis arrondir les pointes (limiteur doux `tanh`), jamais au-delà de la pointe la plus forte de la voix ; sinon le mélange, calé sur cette pointe, baisse tout le reste.
- Gestes `cache_tete` (deux mains sur le crâne) et `efface` (frotte au-dessus de sa tête) ; objets tenus `cle`, `dino`, `frites`, `effaceur`. Étiquette au-dessus des têtes avec un autre mot en haut : `Chiffres(bandeau='AIME')`.
- Exemples prêts sans voix (24/12) : `chien_1` (41 plans), `amoureux_1` (38 plans). Il reste : voix, `1_assembler.py` avec la voix, relire les plans, hauteurs, `4_montage.py`, rendu.
- Piège : un panneau à LIRE (heure, « DERNIÈRE DANSE ») ne doit jamais être derrière une tête qui porte un chiffre : le poser plus haut ou le décaler sur le côté.
- Foule de cartes transparentes : `transparent_max_bounces` à 48, sinon des trous noirs là où beaucoup de cartes se recouvrent.
- Lampe de couleur près d'un perso (portique rouge) : rester faible, sinon le visage et ses traits disparaissent.
- Une coiffe portée par un personnage important (le melon de l'inspecteur) ne se donne jamais à un figurant.
- Un index levé seul face caméra se lit comme un geste grossier : prendre `pouce`, `salut` ou `hanche`.
- Geste d'un seul bras dans une paire `['repos', …]` : prendre un nom à un bras (`salut`, pas `coucou`).
- Relecture de « dernier humain » (24/12) : `mains_bouche` et `joues` couvrent les yeux des têtes de robot (écran bas) → `supplie`, `frotte` ou `hausse` ; tasse au visage : garder `gobelet`, pas `boit` ; fumée d'un plat entre la caméra et un visage : couper la plage de ce plan ; « IV » se touchent dans la police des panneaux → `_texte()` de `decor_ville_robots` écarte les lettres ; objet `liste` (cases cochées, sans texte) pour un contrôleur, `carnet` porte un prix « 15 € » ; `coule` ne passe plus sur les yeux (joue opposée au regard).
- Lecture de la frise lente (1 s par image dans un grand décor) : `scene_main.sans_decor` met de côté tout ce qui ne bouge pas pendant `orienter` (260 s → moins de 90 s sur la place).
- Deux cartes qui se touchent (câlin) : au moins 0,18 m d'écart en y, sinon l'une coupe le visage de l'autre d'un trait vertical.
- Un décor dont la lettre n'est pas dans `temps.py` dessinait toutes les cartes de la vidéo pour rien : `Scene` s'arrête maintenant avec un message.
- Nuage d'impact en gros plan : `FX.poussiere(..., ecart=.6)`, sinon on voit des boules blanches séparées.
- Grand objet tenu qui cache le pouce ou l'écran : 4e valeur de l'objet dans `cartes_toi.js` = `bord` (part de la largeur entre la main et le centre, 0.34 par défaut, 0.45 = tenu par le bord). Les copies en miroir `nom_m` la gardent.
- Visage bleu à l'ombre : un héros au visage peint placé à l'ombre a besoin de sa propre carte `RO.hero('hero_o', ombre=True)`, visible seulement pendant ces plans.
- Vitre ou bulle de verre entre la caméra et les persos = image voilée : masquer le verre pendant ces plans (`k.voir([...], plages)`).
- Éternuement : petites gouttes bleu clair (r ≈ .010). En blanc et plus gros, on voit une moustache ou des boules.
- Ne jamais lancer deux rendus du même décor en même temps : ils effacent leurs cartes (images magenta).
- Une carte de personnage change d'allure en cours de scène (chapeau, gants ôtés) : une carte par tenue (`RO.inspecteur(nom, chapeau=False, gants=False)`), et `seulement` pour n'en montrer qu'une.
- Relire le DÉBUT et la FIN de chaque plan, pas seulement le milieu : un bras coupé par une porte ou un pilier devant la caméra n'apparaît souvent qu'à un bout.
- Les plans s'écrivent dans l'ordre du temps dans `3_scene.py` (sinon « plans dans le désordre »).

## Ajouts du 28/12 (sept Shorts du 8 au 14 janvier)

Décors (chacun explique son usage en tête de fichier) :
- `decor_porte` : `couloir` et `perron`, la même porte rouge des deux côtés ; `ouvrir`, `oeil` (le cache noir de l'œil de la porte est accroché à la caméra : le cacher hors de ce plan). `decor_entree_vitree` : entrée avec porte vitrée, pluie et escalier noir.
- `decor_quai` (train, portes, `valise`), `decor_rue_gare` (gare et hôpital dans la même image), `decor_portail` (grille du lycée, façade, horloge), `decor_banc` (square et ta maison, `mallette`, `carton`, `dino`).
- `decor_hopital`, `decor_fastfood` (vide de ses affiches, il sert de pizzeria), `decor_mamie`, `decor_fenetre_mamie` (vue de dehors), `decor_cuisine_famille` (frigo couvert de mots), `decor_canape` (`photos=[(image, x, z, largeur)]` au mur), `decor_coiffeur`.
- Une porte qui change d'angle à une coupe : deux clés, `(R[plan] - .06, avant), (R[plan], après)`. Avec moins d'une image d'écart, elle s'ouvre lentement depuis le début du Short.

Outils :
- `fondu_toi.fondu(objet, image ou '#couleur', FPS, [(t, 0..1)])` : une photo ou un texte s'efface. `larme_toi.larme` : une larme qui tombe en 3D. `decor_banc.decalque(…, emit=)` : dessin transparent posé dans la scène (bulle, main, mots).
- `final_short.assembler(…, heures=[(t, '23:12')])` : horloge rouge toujours en haut de l'image, qui bat à 23:59.
- `s.visible(nom, plages)` = visible SEULEMENT pendant ces plages ; `s.cacher(objets, plages)` = caché pendant. Se tromper de sens fait disparaître tous les persos.
- Objets tenus : `manteau`, `courses`, `plan`, `enveloppe_dino`, `combine`, `ciseaux`, `mouchoir`, `feutre`, `boite_repas`, `carnet_rose`. Un gros objet tenu à deux mains : main vers le milieu du torse (x = -0,36 à -0,40), sinon il sort du cadre.
- Persos : `chapeauFete` (chapeau pointu), `meche: '#ffffff'` (une mèche blanche), `wrinkles` avec des cheveux gris (vieillir d'un coup : une carte par âge, échangées à la coupe). Enfant : carte à l'échelle 0,72.
- Orage : lampes de la chambre à 38 %, deux éclairs avec une lampe dont l'énergie change, son `tonnerre`.

Contrôles :
- `python eclair.py <exemple> montage.mp4` signale les éclairs d'une seule image ; les images fautives se remplacent par la précédente au lieu de tout recalculer.
- Un nombre et son compte doivent tomber juste à l'écran : les 30 lignes du carnet ont 30 cœurs.
- Avant le rendu : essayer `5_final.py` sur une vidéo unie de la bonne durée. On vérifie le son, les sous-titres, l'horloge et les boutons sans attendre les images.
- Téléphone tenu à deux mains : rien à lire sous y = 1020 dans l'écran (720 x 1280), les pouces le cachent.
- Corriger UN plan après le rendu : recalculer ses images (`FR=185,186,… python 3_scene.py <décor> …`, PCT=36 suffit si le fond est flou), monter ce plan seul avec `montage_toi.py`, puis le remettre dans le montage image par image.
- **Doigt levé interdit (28/12)** : `index_haut` et `chut` face caméra peuvent passer pour un doigt d'honneur avec nos mains. `cartes_toi.js` s'arrête avec une erreur s'il les trouve ; prendre `paume`, `coeur` ou `hausse`. Pour refaire un ancien Short tel quel : `"doigt_ok": true` dans le JSON des persos. `menton` (et `reflechit`) montre aussi un doigt seul devant la bouche quand le perso est assis ou petit à l'image : prendre `joue`.
- **Taches noires (28/12)** : deux disques posés exactement à la même hauteur et qui se chevauchent (rondelles de pizza, pièces) font un trou noir en Cycles. Décaler chacun d'environ 1 mm (`z + i * .0011`).
- **Bras qui se croisent (28/12)** : deux persos à la même profondeur dont les bras se touchent se traversent, avec une coupe verticale nette. Avancer l'un des deux d'au moins 12 cm (`s.placer`), ou choisir des gestes qui ne se croisent pas. À vérifier sur l'image du vote, qui reste arrêtée.
- **Papier ou enveloppe tenus** : 4e valeur du dessin (`bord`, 0.49 pour une largeur de 0.62) pour que le pouce morde le bord au lieu de flotter sur la feuille ; garder ~15 cm entre le perso et un meuble, sinon la carte inclinée le traverse.
- **Objet qui bouge (28/12)** : un objet déplacé pendant une réplique (cloche posée sur le gâteau) doit avoir une main dessus, sinon il a l'air de bouger tout seul.

## Ajouts du 29/12 (Shorts « MAMIE PENSE » et « dans le corps de ton PÈRE »)

Décors :
- `decor_marche` : marché de village en plein soleil (étals rayés, fruits, façades, fanions), 8 places de foule. `decor_mamie.gateau(pos, manque)`, `part_gateau`, `assiette`.
- `decor_bains` : `bains(sc)`, salle de bains au miroir. Le miroir est une vraie ouverture : on met devant le héros de dos, et « dans » le miroir un AUTRE corps (`P['reflet']`). C'est l'image qui dit « tu es dans le corps de… » sans le son. `chevet(sc, '4:30')` : chambre la nuit, réveil rouge (`sonne` le fait trembler). `liste(pos)` : feuille écrite à la main, une ligne entourée.
- `decor_entrepot` : `entrepot(sc, '6:02')` (rayonnages, quai ouvert sur l'aube, horloge rouge), `pause(sc)` (salle de pause à x = 20), `pomme(pos)`.
- `decor_salon_papa` : `salon(sc, '20:00')`, salon du soir avec porte d'entrée, commode, canapé et porte « PRIVÉ » de ta chambre (`ouvrir`) ; `enveloppe(pos, rot)` « SON VOYAGE », billets qui dépassent.

Outils :
- Bulles (`chiffres_toi`) : `fois='pensee'` (nuage rouge), `'pensee_b'` (nuage blanc), `'dit'` (bulle blanche de parole) ; `|` = à la ligne, `~` / `~~` = le mot s'efface ; `tremble=[(t0, t1)]`. `voix_main.echo_pensees` : léger écho sur les répliques du personnage « pensee ». Sous-titre à la hauteur 0 dans `hauteurs.json` = pas de sous-titre (la bulle dit déjà la phrase).
- Persos : manteau à boutons (`topStyle: 'manteau'`, `fermes` 0 à 4), `x_t` = un détail qui change en cours de route, visage `brave` (sourire inquiet), geste `poing_bas` (poing serré le long du corps). Objets tenus : `sirop`, `liste_papa`, `enveloppe_voyage`, `carton`, `pomme`.
- Mamie en `smile` a l'air sournoise (yeux mi-clos et cils) : prendre `content` ou `brave`.
- Image collée à plat loin de l'origine (x = 20) : 5 mm au-dessus du support, pas 1,5 mm, sinon elle disparaît au rendu.
- Deux décors dans un même fichier : le second posé à x = 20 évite un rendu à part.
- Personne assise sur un canapé (`mode='sit'`) : poser le carton DEVANT le coussin (`P['canape']` de `decor_salon_papa`), sinon le coussin cache les jambes et coupe les doigts.
- Tache noire en ovale sur un motif = deux disques superposés à la même profondeur : décaler chacun de 1,5 mm.
- Refaire quelques plans seulement : `.github/blender_scene.json` avec `rendus` = ces plans et `base` = le numéro du rendu précédent.
- Voix : `.github/ecoute.json` (workflow « Écouter les voix enregistrées ») réécoute chaque réplique sans crédit ; un mot chuchoté mal compris se vérifie à l'oreille ou à la voyelle avant de refaire la voix.
