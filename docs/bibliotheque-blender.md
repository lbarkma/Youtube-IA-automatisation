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

Contrôle rapide d'un décor vide : `python decor_fac.py cantine sortie 50`, `python decor_marche_noel.py sortie 50`.

## Persos, objets, étiquettes

**LÉO, héros unique (règle de Bryan, 31/12)** : toutes les longues et tous les Shorts ont le même héros, Léo. Il est défini une
seule fois dans `scripts/blender/leo.py` (`leo.leo('adulte' | 'petit' | 'bebe', nom, {accessoires}, …)`) ; planche :
`assets/persos/leo_reference.png`. Sweat à capuche vert à cordons clairs, pantalon bleu nuit, tête blanche ronde et CHAUVE (Bryan, 02/01/2027).
Voix : Hugo adulte et narrateur, Lucie remontée enfant (`VOIX_ENFANT`). Ne jamais recopier ses couleurs ni lui donner un autre haut.
Miniatures : ce Léo-là aussi (donner la planche en référence au générateur d'images).
Son caractère, sa façon de parler, sa famille et ses voix : `docs/heros-leo.md` (y ajouter chaque voix dès qu'elle est fixée).

- `cartes_toi.js` : gestes (`POSES`, `GESTES`), jambes (`JAMBES`), objets tenus (`SPR` : téléphone, billet, cadeau, yaourt, loto, piment, verre, coupe, ballon de basket, baguette…).
  Une pose sur mesure s'écrit `[[4 nombres], [4 nombres]]` (bras gauche, bras droit de l'image).
  Le texte d'un objet tenu (facture, tickets, console) se lit toujours à l'endroit, même quand le perso regarde à gauche. Un geste mal écrit arrête le dessin avec la liste des gestes possibles.
- `chiffres_toi.py` : chiffre au-dessus de la tête (« 3 fois », « 37 mensonges », « 128 battements ») ou étiquette « SECRET » (`fois='secret'` ; `Chiffres(bandeau='RÉSOLUTION')` pour un autre mot).
  Le chiffre disparaît avec son perso, et quand la tête sort du cadre.
- `effets_toi.py` : traits de vitesse (`trainee`, avec `plat=True` si la caméra regarde dans l'axe de la course), nuage de poussière (`poussiere`), fumée (`fumee`).
  Options du 24/12 : `poussiere(..., ecart=.6)` resserre le nuage ; `fumee(..., lum=.18)` pour une vapeur modelée et pas blanche ; `gouttelettes(sc, fps, t0, pos, n, r, portee)` pour un éternuement ou des éclaboussures.
  Déplacer un perso d'un coup : voir `aller()` dans `exemples/vitesse_1/3_scene.py`.
- `effets_toi.eau` : une carafe d'eau lancée (jet liquide, éclaboussure, ruissellement). Avec les objets `carafe` puis `carafe_verse`.
- Manche en feu : alterner les objets tenus `feu1`, `feu2`, `feu3` toutes les 3 images. Autres objets du 23/12 : `assiettes`, `robe` (tachée), `poubelle`.
- Pourcentages : `Chiffres.poser(nom, [(0, '40 %')], fois=False)`, et `roule(…, suffixe=' %')` pour le faire défiler. Le chiffre reste toujours entier à l'image.
- `animaux_toi.js` : animaux animés. Un chien pour l'instant (assis ou dressé ; content, juge, triste, joie, lèche ; queue qui bat ; couleurs au choix). Dans la scène : `s.animaux(json, {nom: position})`.
  Depuis le 27/12, un chat aussi (`"espece": "chat"` : juge, content, rond, dort ; `regard` pour les pupilles). Le poser à l'échelle .72, avec `ob['tete'] = (545, 770)`.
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

- Objets animables de `decor_lieux_robots.py` : `passoire_3d` (roule en tournant autour de Y), `reveil_3d` (le gros réveil rouge, il roule autour de Y), `melon_3d`, `gant_3d`, `tete_robot`, `petits_pois(fps, t0, départ, vers)` (tombent et roulent), `machine_3d(fps, pos, bascule)` (écran 2 puis 3), `detecteur_fumee(pos, fps, sonne=[[t0, t1]])`, `couveuse(pos)`, `pile`. `V._affiche(...)` + `image(...)` = n'importe quel papier lisible en gros plan.
- Vapeur : `effets_toi.vapeur(fps, pos, [[t0, t1]])` (filets ondulés dessinés). `fumee()` fait des boules blanches visibles dès que le plan est serré.
- Mains (24/12) : `pouce` et `index_haut` ont été redessinés dans `toi2d.glove` parce que, vus de près, on lisait un doigt d'honneur. Un geste à un seul doigt se vérifie toujours en gros plan.
- `collier='12'` (clé de consigne) se lit à l'endroit même quand la carte est retournée.

## Fabriquer un Short à la main

1. Script dans `data/shorts-blender/`, voix par `.github/rendu3d.json` (`audio_only`). Voix déjà payées : `voix_main.py` mélange une ancienne bande et des phrases neuves.
2. `temps.py` (avec `temps_main.py`) : découpage en plans calé sur les mots.
3. `2_persos.py` : gestes, expressions, objets. `3_scene.py` (avec `scene_main.py`) : décor, caméras, regards, chiffres.
4. Images d'essai : `PLAN=a1,b2:.9 PCT=40 python 3_scene.py A sortie`. Regarder TOUS les plans, puis `verifier_plans.py`. Outils des skills Blender : `docs/skills-video.md`.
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

### Rendu rapide et par lots d'une longue (27/12)

- `.github/blender_scene.json` : `"ech": 5, "debruit": "FAST"` = environ 37 s par image en 1080p au lieu de 67, écart invisible (comparé côte à côte sur deux décors).
- Un long chapitre se rend en lots d'environ 115 images par machine (`"sans_montage": true`), puis un dernier rendu `"completer": true` + `"base": [tous les lots]` ne calcule que les images absentes et fait le montage.
- Refaire quelques plans : `"rendus"` ne liste que ces images et `"base"` les lots d'avant, du plus ancien au plus récent (le plus récent gagne).
- Relire chaque chapitre sur planches (1 image sur 6 + la 1re de chaque plan), puis regarder image par image les endroits où quelque chose tombe, se pose ou change de main.

### Voix d'une longue (26/12)

- Un personnage = une voix. Deux personnages qui partagent une voix se confondent dès qu'ils sont dans la même scène : vérifier la table des voix avant d'enregistrer.
- Réécouter sans oreille : `.github/ecoute.json` `{"noms": ["NOM"]}` lance `ecouter-voix.yml` (Whisper, 0 crédit) et écrit `NOM.ecoute.json` (texte entendu, score, date de chaque mot). Copier le fichier dans `data/longues/voix/` : seules les répliques nouvelles sont réécoutées ensuite. Score bas = réplique à lire ; un « hic » ou un « atchoum » mal transcrit se contrôle au volume, il n'est pas forcément raté.
- `exemples/dernier_humain/0_bande.py` : une seule bande dans l'ordre du script, à partir de plusieurs enregistrements, effet robot par personnage, mots datés par la réécoute (bien plus juste que l'estimation).
- `assembler_script(…, complete=True, souffle=.16)` : la bande a déjà toutes les répliques ; `souffle` ajoute un petit silence après chacune.
- `exemples/dernier_humain/6_longue.py images voix sortie` : tous les chapitres au même volume, −14 LUFS, plus `fond.m4a` (sans voix) et `repliques.json` pour les autres langues.
- `.github/monter_longue.json` → `scripts/monter_longue.py` : chapitres + son, couleurs bt709 pour YouTube, dépose l'asset final. Puis `scripts/blender/planche_son.py video repliques.json dossier` : une image par réplique avec son texte, à regarder en entier avant de publier.
- Rendu partagé avec un autre fil : `"machines": 10` dans `.github/blender_scene.json`.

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
6. Exemple complet pour un Short fait à la main (sans couloir) : `exemples/appel_tiktok` (scène neuve de 16 s glissée dans `appel_1`, question au spectateur juste avant le vote, tout recalé par la table `SEG` de `5_final.py`).
   Quand un chiffre occupe le haut de l'image pendant le vote, mettre les boutons plus bas : `y_choix=(1215, 1350)`, sous-titres à 1490.
   La sortie fait environ 65 Mo : la réencoder en 2 passes à 2 700 kb/s pour rester sous 25 Mo.

## Écrire un TikTok comme une vraie histoire (27/12)

Le schéma est dans `docs/regles-shorts-ifstorm.md`, « TikTok : une histoire avant une idée ». Exemple complet : `exemples/papi_tiktok` (82 s, 72 plans rendus et 6 plans de pages d'album).

- Une page d'album, une lettre, un écran : la dessiner au montage plutôt que la rendre. Dans `temps.py`, ces plans ont le décor `I` ; `4_montage.py` les saute, `5_final.py` les remet à leur place (`ecrans.py`, mots écrits au stylo en même temps que la voix). Ici, 10 secondes de rendu en moins, et on peut les corriger sans rien relancer.
- Changer une photo du mur de Papi : remplacer les deux images de sa matière (la photo et sa version effacée), voir `Mur` dans `3_scene.py`.
- Rien d'important à droite de x = 930 entre y = 800 et 1 600 : les boutons de TikTok passent devant (estimation).
- Un geste qui change au début d'un plan part 0,3 s avant la coupe quand le perso n'était pas à l'image, sinon il bouge encore sur la première image.
- Deux persos ne tiennent jamais le même objet unique dans un plan : vérifier `tient_t` des deux quand il passe de main en main.

## Pièges

- Deux cartes à moins de 8 cm l'une de l'autre en profondeur se traversent. Devant un meuble (frigo, mur), baisser `cartes_toi.INCLINE_MAX`.
- Un tissu (serviette, nappe, foulard) ne tombe jamais raide : `physique_toi.tissu_tombe(nom, centre, taille, mats, dessous, f0, f1, bord=, retire=)`. Il plane, épouse ce qu'il recouvre, pend au bord, et retombe à plat quand on prend l'objet qui était dessous.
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
- Foule de cartes transparentes : `transparent_max_bounces` à 48, sinon des trous noirs là où beaucoup de cartes se recouvrent.
- Lampe de couleur près d'un perso (portique rouge) : rester faible, sinon le visage et ses traits disparaissent.
- Une coiffe portée par un personnage important (le melon de l'inspecteur) ne se donne jamais à un figurant.
- Un index levé seul face caméra se lit comme un geste grossier : prendre `pouce`, `salut` ou `hanche`.
- Geste d'un seul bras dans une paire `['repos', …]` : prendre un nom à un bras (`salut`, pas `coucou`).
- Relecture de « dernier humain » (24/12) : `mains_bouche` et `joues` couvrent les yeux des têtes de robot (écran bas) → `supplie`, `frotte` ou `hausse` ; tasse au visage : garder `gobelet`, pas `boit` ; fumée d'un plat entre la caméra et un visage : couper la plage de ce plan ; « IV » se touchent dans la police des panneaux → `_texte()` de `decor_ville_robots` écarte les lettres ; objet `liste` (cases cochées, sans texte) pour un contrôleur, `carnet` porte un prix « 15 € » ; `coule` ne passe plus sur les yeux (joue opposée au regard).
- Lecture de la frise lente (1 s par image dans un grand décor) : `scene_main.sans_decor` met de côté tout ce qui ne bouge pas pendant `orienter` (260 s → moins de 90 s sur la place).
- Deux cartes qui se touchent (câlin) : au moins 0,18 m d'écart en y, sinon l'une coupe le visage de l'autre d'un trait vertical.
- Un décor dont la lettre n'est pas dans `temps.py` dessinait toutes les cartes de la vidéo pour rien : `Scene` s'arrête maintenant avec un message.
- Coup, claque, choc sur du dur : `FX.choc(sc, fps, t0, pos)` (étoile de BD cernée d'encre + traits), jamais `poussiere` en couleur (on voit des boules jaunes). Geste `claque` (cartes_toi.js) : le bras traverse le corps et tape l'objet tenu par l'autre main ; étoile posée sur cet objet. Exemple : dernier_humain/ch3 plans i1 et i2.
- Nuage d'impact en gros plan : `FX.poussiere(..., ecart=.6)`, sinon on voit des boules blanches séparées.
- Grand objet tenu qui cache le pouce ou l'écran : 4e valeur de l'objet dans `cartes_toi.js` = `bord` (part de la largeur entre la main et le centre, 0.34 par défaut, 0.45 = tenu par le bord). Les copies en miroir `nom_m` la gardent.
- Visage bleu à l'ombre : un héros au visage peint placé à l'ombre a besoin de sa propre carte `RO.hero('hero_o', ombre=True)`, visible seulement pendant ces plans.
- Vitre ou bulle de verre entre la caméra et les persos = image voilée : masquer le verre pendant ces plans (`k.voir([...], plages)`).
- Éternuement : petites gouttes bleu clair (r ≈ .010). En blanc et plus gros, on voit une moustache ou des boules.
- Ne jamais lancer deux rendus du même décor en même temps : ils effacent leurs cartes (images magenta).
- Une carte de personnage change d'allure en cours de scène (chapeau, gants ôtés) : une carte par tenue (`RO.inspecteur(nom, chapeau=False, gants=False)`), et `seulement` pour n'en montrer qu'une.
- Relire le DÉBUT et la FIN de chaque plan, pas seulement le milieu : un bras coupé par une porte ou un pilier devant la caméra n'apparaît souvent qu'à un bout.
- Les plans s'écrivent dans l'ordre du temps dans `3_scene.py` (sinon « plans dans le désordre »).

## Longue « Peur à toute la ville » (28/12) : ce qui est réutilisable

**Écrire les plans d'une longue** : `scripts/blender/mise_en_scene.py`, UNE ligne par plan (notation en tête du fichier). 614 plans
écrits en une journée. Tout est calé sur les mots : quand les vraies voix remplacent le minutage estimé, rien n'est à refaire.
Toujours lancer `VERIF=1 python 3_scene.py A x` (têtes hors cadre ou cachées) avant de calculer une image.

| Décors | Fonction | À savoir |
|---|---|---|
| Place de village (fontaine, mairie, boutiques, marché, guirlandes) | `decor_village.place(sc, heure, heures, marche=)` | jour, soir, nuit ; visible de tous les côtés ; horloge de la mairie à l'heure ; lampadaire qui s'éteint (`.etat`) |
| Intérieurs du village | `decor_village_interieurs` : `poste`, `mairie`, `cuisine(chaud=, photo=)`, `chambre`, `coiffeur`, `boulangerie(four=, soir=)` | rend un dictionnaire de places (comptoir, porte, fenêtre…) |
| Rue, incendie, parking, route, cabine de camion, entrées de maisons | `decor_village_rue` : `rue`, `feu`, `parking`, `route`, `cabine`, `entrees` | route et cabine défilent toutes seules |
| Véhicules | `decor_vehicules` : `voiture`, `remorque`, `camion(texte=, cabine=)`, `velo`, `bus`, `rouler` | un objet vide à déplacer, places conducteur et selle |
| Cour de nuit | `exemples/peur/objets.cour_mairie` | mur au nord, on filme depuis le sud |

**Objets** (`exemples/peur/objets.py`) : enveloppes en tas ou en pluie (`neige`), billets, sac ouvert, table pliante, cageots, landau,
guêpe, volet entrouvert, carton, diable, remorque qui se renverse (`verser`), rideau de fer, croissant, thé qui coule. `montrer`,
`bouger` et `saute` les animent avec les mêmes instants que les plans.

**Sons** : `sons_ville.py` ajoute 40 bruits (guêpe, poteau, papiers, moteur, klaxon, freins, fracas, ampoule, serrure, clochette…) et
`musique(durée, humeurs)`, UN SEUL morceau pour toute la vidéo : même thème, l'humeur change à la mesure (leger, curieux, tension,
tendre, action, triomphe). Les repères sont dans `exemples/peur/sons.py`, `2_son.py --essai` les vérifie tous.

**Pièges trouvés** : fumée en boules = « rochers » → matière à bords doux ; façade et voiture de la même couleur = la voiture disparaît ;
personnage d'un groupe placé entre la caméra et le héros → zone interdite dans le tirage des places ; duo de deux persos écartés →
distance 2,1 au lieu de 1,75 ; deux gestes `gobelet` sans objet au volant = mains en l'air → geste `volant`.

## Longue « Vendre tes défauts » (29/12) : ce qui est réutilisable

- Sacs qui pendent au bout du bras : `ANSES` dans `scripts/blender/cartes_toi.js` (poubelle, courses). Le héros garde le bras en bas (`repos`) et le sac pend à la main, il ne flotte plus à côté.

| Décor | Fonction | Notes |
|---|---|---|
| Boutique aux bocaux | `decor_defauts.boutique(sc, trou=())` | étagères de bocaux à yeux, comptoir, balance, échelle ; `trou` = places laissées vides |
| Palier d'immeuble | `decor_defauts.palier(sc, ouverte_toi, ouverte_adrien, avec_armoire)` | deux portes qui s'ouvrent (intérieur dessiné derrière, `_couloir`), escalier, armoire ; caméra à garder dans la pièce (x < 2,7 m, y < 2,5 m) |
| Café Chez Bruno | `decor_defauts_lieux.cafe(sc, barres, photo, score, chaises, heure)` | comptoir, ardoise des retards, table du fond (3 ou 4 chaises), micro, photo encadrée (`photo='mur'` ou `'dos'`) |
| Rue du camion à crêpes | `decor_defauts_lieux.rue(...)` (`lieux.rue(s, f, 'jour'/'soir'/'nuit')`) | camion jaune ouvert, pancarte, café, boutique, marchepied ; le camion occupe x 1 à 5,5 et y 4,2 à 6,5 : pas de caméra dedans |
| Studio du héros | `decor_defauts_lieux.chez_toi(...)` | lit, table, cuisine, crochets à clés, crêpe au plafond, porte à l'est |
| Chez Adrien | `decor_defauts_lieux.chez_adrien(...)` | une seule chaise, armoire, frigo, porte avec œilleton |
| Carrefour | décor S de `defauts/ch7` | passage piéton, canard et neuf canetons, voitures arrêtées |

- **Contrôle sans crédit** : `scripts/blender/controle.sh verif|plans|github` (placements, images choisies, début et fin de chaque plan).
- **Objets** (`exemples/defauts/objets.py`) : créatures `mefiance`, `de`, `chevre`, `nuage`, `gratuit` ; `telephone`, `page_trois`, `paume` (main ouverte, texte au stylo),
  `boite_camion`, `onze_euros`, `assiettes_en_l_air`, `poubelle`, `veste`, `dehors` (la rue vue par une porte ouverte), `adrien_raide` et `raide_parle` (perso porté comme un meuble).
- **Cadrage** : regarder vers plus loin = perso dessiné de dos → `>cam`, `>g` ou `>d` pour voir le visage ; `mains_bouche` et `facepalm` cachent la bouche ;
  un perso assis de face a besoin d'un siège visible (chaise, banc) sinon il a l'air debout ; caméra plus basse (`v=-.20`) pour montrer un objet tenu.
- **Bocaux** : `bocal(coul, pos, h)`, `bocal_vide`. **Créature** `retard` (`exemples/defauts/objets.py`) : le défaut qui sort de la bouche et tombe
  dans le bocal ; `souffle_court`, `mot_proprio`, `rangees_billets`.
- **Persos** : posture `~quatre` (à quatre pattes, de profil, marche avec `@a->b`), expression `gonfle` (joues gonflées),
  `boots: 'chaussettes'` (rayées, orteil dans le trou).
- **Œil derrière la porte** : trois boules aplaties sur l'œilleton, montrées à la fin du dernier plan.
- **Voix d'un autre script** : `peur/0_bande.py rel sortie NOM_VOIX SCRIPT` ; **son** : `defauts/2_son.py` relance le mélange de « peur » avec
  les chapitres et le `sons.py` du dossier (à copier pour la prochaine longue).
- **Pièges** : une image posée derrière une porte doit être créée avant le groupe de la porte, sinon elle tourne avec ; une porte qui se ferme
  devant un perso le coupe → la fermer dans un plan à part, sans lui.
- **Miniature** : ChatGPT gratuit, UNE planche en référence (notre miniature « peur » pour le style, la boutique, la dame, la créature),
  une seule image demandée : `assets/miniatures/defauts_reference.jpg` → `defauts.jpg`.

## Longue « MAMIE » (31/12) : ce qui est réutilisable
| Quoi | Où | Notes |
|---|---|---|
| Cuisine de Mamie | `decor_mamie.cuisine(sc, epoque, casq, couvert, chaud)` | `epoque='adulte'` (table pour deux, vieux poêle froid couvert de photos, frigo au calendrier, casquette sur la table) ou `'bebe'` (chaise haute, toute la famille) ; même pièce aux deux époques |
| Classe de maternelle | `decor_ecole.maternelle(sc, enzo=, soir=)` + `lumiere(sc, 'jour'/'soir')` | tableau, porte-manteaux à étiquettes, tables rondes, `sieges`, `file` (17 enfants en file), `craie(nom, texte, x, z, h, coul)` écrit au tableau OU sur le mur, `dessin_craie`, `petite_chaise` |
| Maison de Mamie, dehors | `decor_mamie_lieux.dehors(sc, heure, garage=, porte=, fen=, cartons_=, gerard=, voisins=)` | jour, soir ou nuit ; la 2e valeur règle l'heure du décor (fenêtres allumées), `heure=` seulement la lumière ; `voisins=True` : la rue entière qui s'allume |
| Couloir et escalier | `couloir(sc, cartons_=, marche='cassee', nu=, haut_allume=)` | cartons au sud : caméra à y ≥ −2,4 |
| Garage, toit, cellier | `garage`, `toit_gerard` (nid du pigeon), `cellier` (congélateur et gâteaux datés) | |
| Voiture qui roule | `roule(sc, fps, [(t, m)…], file=, genre=)` | la voiture reste sur place, le village défile ; maisons et arbres sans ombre, sinon l'intérieur est noir |
| Santé et psy | `sante`, `psy`, `hopital`, `parking` | panneau de lettres percé, deux gros fauteuils, deux lits |
| Autres lieux | `plage`, `entree`, `bus_dedans`, `sous_table` | sous la table : nappe en cabane, `souliers(genre='pantoufles')` tout autour |
| Objets | `exemples/mamie/objets.py` | gâteau (avec ou sans raisins), cartons, plan de la maison, téléphone et billets de train, cheminée en coupe (`coupe_cheminee`), pendule réglable, facture, `couchee` (perso allongé ou porté) |

- Persos : `exemples/mamie/roles.py` (Léo adulte et petit, bébé avec purée, Mamie jeune ou âgée, Papi en casquette, parents, maîtresse, Karim, Enzo, 17 élèves tous différents). Voix d'enfant : Lucie remontée de 4,5 demi-tons (`ENFANTS` dans `peur/0_bande.py`).
- `opts.genoux` (`papa(basse=75)`) : adulte plié sur une chaise de maternelle, genoux aux oreilles. La petite chaise se pose 0,19 DERRIÈRE le perso, sinon elle est dessinée devant ses jambes.
- Cartes : cheveux dessinés (mèches, reflet, chignon) aussi de DOS ; objets tenus `assiette_chaude`, `fourchette`, `craie`, `cuillere_puree`, `etiquette_enzo`.
- `Chiffres.poser(haut=)` : 95 adulte, 118 avec un chignon, +125 assis, ~330 petit. Deux têtes côte à côte : `taille=.68`, sinon les nombres se touchent. Clé `'0-0.6'` = déjà là à la 1re image.
- Gros plan de main (TOI en met un toutes les ~10 s) : `f.insert('craie0', '9:fini+0.10', "9:s'appelait-0.1", fond='9:fini+0.06')` avec `chN/inserts/craie0.json` (`inserts_toi.js`, type `craie` : la main écrit 0, 1 ou 6). Le fond est l'image floutée de l'instant `fond`, tenue : le choisir quand le décor est déjà dans l'état que le spectateur vient de voir. Posé au montage, sans refaire d'image 3D.
- Sons : `craie` (un trait), `mijote` (la poêle), ambiance `classe`.
- Première image : un visage qui nous regarde, jamais deux persos de dos.
- Secousse d'un plan : `secousse=[(image début, image fin, fréquence, amplitude en m, 0)]` ; moins d'une seconde = choc, plus = tangage (vertige, ronflement).
- Regarder les images finales avant le montage : `.github/images_rendu.json`, puis début et fin de chaque plan en planches ; un objet caché trop tard ou trop tôt se voit à la coupe (les pantoufles restées derrière Mamie, partie 2).

**Pièges trouvés en regardant les images finales (1/01)** : caméra posée à l'intérieur d'une pile de cartons = images noires → cacher
l'objet pendant le plan (`O.montrer`) ; objet du couvert (carafe, verre) resté à la place du gâteau → le retirer quand on pose le gâteau ;
perso couché ou porté trop sombre (gris, l'air mort) → `O.couchee(..., emit=.5)` ; un chiffre qui change sur la dernière réplique d'un
chapitre a besoin d'une plage qui va jusqu'à la réplique suivante, sinon il disparaît au lieu de changer ; un perso ne doit pas
traverser le champ devant celui qui parle. Regarder une image par seconde du chapitre monté, puis 3 images/s sur les plans repris.
**Montage entier** : `.github/monter_longue.json` avec `"legere"` dépose aussi une copie 720p à regarder et à envoyer.

## Miniature d'une longue (27/12, « dernier humain »)

- `exemples/dernier_humain/miniature/` : `1_image.py` (vrai décor, vrais persos, une image + une 2e passe des deux persos
  principaux sur fond transparent) puis `2_texte.py` (couleurs franches, liseré blanc, deux étiquettes opposées avec flèches,
  gouttes, traits de surprise, 1280 × 720). Codes repris des miniatures de TOI : deux persos énormes à mi-corps, un duo
  d'étiquettes qui raconte l'idée (« HUMAIN » / « 412 ROBOTS »), témoins choqués derrière. Aucun crédit d'image.
- `coule: [[-200, fin]]` sur un perso peint : tout le visage déteint (peau blanche, peinture qui pend du front).
- Pour isoler des persos : RETIRER les autres objets (les cacher ne suffit pas, les voyants ont une visibilité animée).
- **27/12, Bryan : la miniature d'une longue n'est JAMAIS une image du moteur.** Elle est illustrée avec Runware
  (`scripts/miniature_runware.py`, une seule image), avec deux vraies miniatures de TOI en référence de style. L'image Blender
  ci-dessus sert seulement de référence pour que la miniature montre les vrais personnages de la vidéo.
