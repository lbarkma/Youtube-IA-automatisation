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

Contrôle rapide d'un décor vide : `python decor_fac.py cantine sortie 50`, `python decor_marche_noel.py sortie 50`.

## Persos, objets, étiquettes

- `cartes_toi.js` : gestes (`POSES`, `GESTES`), jambes (`JAMBES`), objets tenus (`SPR` : téléphone, billet, cadeau, yaourt, loto, piment, verre, coupe, ballon de basket, baguette…).
  Une pose sur mesure s'écrit `[[4 nombres], [4 nombres]]` (bras gauche, bras droit de l'image).
  Le texte d'un objet tenu (facture, tickets, console) se lit toujours à l'endroit, même quand le perso regarde à gauche. Un geste mal écrit arrête le dessin avec la liste des gestes possibles.
- `chiffres_toi.py` : chiffre au-dessus de la tête (« 3 fois », « 37 mensonges », « 128 battements ») ou étiquette « SECRET » (`fois='secret'` ; `Chiffres(bandeau='RÉSOLUTION')` pour un autre mot).
  Le chiffre disparaît avec son perso, et quand la tête sort du cadre.
- `effets_toi.py` : traits de vitesse (`trainee`, avec `plat=True` si la caméra regarde dans l'axe de la course), nuage de poussière (`poussiere`), fumée (`fumee`).
  Déplacer un perso d'un coup : voir `aller()` dans `exemples/vitesse_1/3_scene.py`.
- `inserts_toi.js` : gros plans dessinés (bague, reçu, étiquette de prix…).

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

## Pièges

- Deux cartes à moins de 8 cm l'une de l'autre en profondeur se traversent. Devant un meuble (frigo, mur), baisser `cartes_toi.INCLINE_MAX`.
- Un bras trop bas est caché par la table : monter les mains au-dessus du plateau.
- Le chiffre doit être déjà en place à la 1re image : `final_short.py` s'en occupe.
- Pousser `.github/blender_scene.json` ou `.github/rendu3d.json` lance un rendu. Un seul rendu en attente par branche : le suivant remplace celui qui attend.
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
- Gestes `cache_tete` (deux mains sur le crâne) et `efface` (frotte au-dessus de sa tête) ; objets tenus `cle`, `dino`, `frites`, `effaceur`. Étiquette au-dessus des têtes avec un autre mot en haut : `Chiffres(bandeau='AIME')`.
- Exemples prêts sans voix (24/12) : `chien_1` (41 plans), `amoureux_1` (38 plans). Il reste : voix, `1_assembler.py` avec la voix, relire les plans, hauteurs, `4_montage.py`, rendu.
- Piège : un panneau à LIRE (heure, « DERNIÈRE DANSE ») ne doit jamais être derrière une tête qui porte un chiffre : le poser plus haut ou le décaler sur le côté.
