# Mise en scène des longues : ce que fait TOI et que notre moteur ne fait pas

Relevé plan par plan de la 1re minute de « Et si tu pouvais comprendre TOUTES les langues ? » (TOI, 13/12/2026),
comparé à `etsi/anim3d/mise_en_scene.py` (branche du moteur TOI). Bryan, 13/12 : « on a l'impression de regarder
un vrai film d'animation ». Planche : `/mnt/project-files/ifstorm/analyse-toi-langues/toi_1re_minute_plan_par_plan.jpg`.

## Ce qu'on a mesuré (0:00-1:00)

- 34 plans, dont 5 inserts d'objets, 2 lieux de souvenir et 1 schéma 2D. Image immobile 16 % du temps.
- Au moins 9 sortes d'angles : grande plongée sur toute l'allée, gros plan 2 persos, par-dessus l'épaule derrière les
  sièges, contrechamp côté hôtesse, vue de face depuis le bout de l'avion, travelling latéral le long des sièges,
  gros plan à hauteur de tablette, très gros plan sur un objet, plan de dos des sièges.

## Les 8 écarts, du plus visible au moins visible

1. **La caméra raconte.** Le 1er plan est un seul mouvement de 3 s : plongée sur toute la cabine, puis descente jusqu'au
   hublot et au visage du héros. Chez nous : `dolly`, `pan` ou `zoom_in` de quelques centimètres autour du sujet.
   → Ajouter des mouvements longs avec un point de départ et d'arrivée (grue, plongée vers gros plan, travelling le long
   d'une rangée), au moins 1 par scène, toujours sur le plan d'ouverture d'un lieu.
2. **Des angles variés.** Notre `cam_for` tourne autour du sujet à hauteur de tête (±20 à 70°). TOI filme aussi d'en haut,
   à hauteur de table, de dos, à travers une vitre, depuis l'arrière d'un siège.
   → Hauteurs de caméra par plan (plongée, hauteur de table, contre-plongée) et caméra placée derrière un objet du décor.
3. **Des avant-plans.** Presque chaque plan a un objet ou une épaule floue devant (dossier, bouteilles, cheveux).
   → Placer un élément du décor ou un perso entre la caméra et le sujet sur 1 plan sur 2.
4. **Les objets jouent.** Le jus coule, le verre se remplit puis déborde, le pantalon est trempé en très gros plan, on lit
   l'étiquette de la bouteille. Chez nous, les objets sont tenus, pas animés, et les inserts sont des feuilles de papier.
   → Inserts d'objets en 3D dans le vrai décor avec une action (verser, déborder, tomber, s'allumer).
5. **Le visage change pendant le plan.** L'hôtesse passe du blanc au rouge pendant qu'on dit « rouge tomate » ;
   le héros rougit. → Couleur de visage animée (rougir, pâlir) et expressions qui changent au milieu du plan.
6. **Les persos bougent pour de vrai.** L'hôtesse verse, la mère se penche pour redresser la bouteille, le héros lève
   les mains quand ça déborde, le monsieur cherche ses lunettes qui sont sur sa tête. Chez nous : poses de mains sur un
   perso debout face caméra. → Actions liées à un objet et au décor (se pencher, verser, attraper, se retourner).
7. **Un lieu pour une seule phrase.** « Hier à Tokyo… » = restaurant japonais complet, 2 plans, 3 s. Le schéma de
   l'avion en 2D avec les drapeaux qui apparaissent explique qui parle quelle langue. → Lieux « souvenir » courts et
   schémas 2D quand la voix explique une situation.
8. **Un seul sujet par plan.** Pas de badges partout : l'œil va droit au visage ou à l'objet.
   → Badges seulement quand ils servent la réplique, figurants flous et sans badge.

## Ordre de travail proposé

1 et 2 d'abord (c'est ce qui donne l'impression de film), puis 4 et 6, puis 3, 5, 7, 8.
Valider chaque étape sur la même minute (avion) refaite par notre moteur, côte à côte avec TOI.
