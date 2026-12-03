# Moteur 3D des vidéos longues (style « TOI »)

Décors 3D en *toon shading* et personnages « boule noire + gros yeux blancs », rendus par code avec three.js
(WebGL logiciel, sans GPU ni API payante). Il lit **le même SPEC que le moteur 2D** (`etsi/anim`) : mêmes plans
`AnimShot` écrits par Claude (décor, cadrage, personnages, actions, objets, effets…).

- Activé par `video.long.engine: 3d` et `video.short.engine: 3d` dans `config.yaml` (Shorts en 3D aussi depuis le 29/11 ; textes dessinés dans la langue de la vidéo via `tr()` de lib/core.js).
- Rendu : `node etsi/anim3d/render3d.js spec.json sortie.mp4 [fps] [pages] [image_début image_fin]`
  (rendu à 2/3 de la taille puis agrandi : `RENDER3D_SCALE`). Environ 15 images/s sur 4 cœurs CPU.
- Aperçu : `node etsi/anim3d/preview3d.js spec.json dossier/ 1,2.5,4 [largeur]` → une image par instant.

## Une bibliothèque qui grandit

| Quoi | Fichier | Comment ajouter |
|---|---|---|
| Décors | `lib/sets.js` | une fonction dans `SETS` (pièce : `room()`, puis meubles avec `put()` / `mesh()`), qui renvoie les positions `slots` |
| Personnages | `lib/chars.js` | une entrée dans `ROLES` (vêtements, couleur, coiffure, accessoires) |
| Objets | `lib/props.js` | une fonction dans `PROPS` (primitives toon, taille réelle en mètres, posée sur y = 0) |
| Actions / expressions | `lib/chars.js` | un `case` dans `pose()` + une entrée dans `EXPR` |
| Effets / cartons | `lib/overlay.js` | calque 2D au-dessus de la 3D |

Après un ajout : `node etsi/anim3d/catalog.mjs` (met à jour `library.json`, que lit le scénariste et le test).

Quand un script demande un décor, un personnage ou un objet inconnu, le rendu utilise un repli (décor neutre,
passant, paquet-cadeau) et la liste est écrite dans `work/long_anim_a_ajouter_moteur3d.txt` (et dans le résumé
du workflow GitHub). On l'ajoute à la bibliothèque, puis on relance le rendu : il sert ensuite pour toujours.

## Shorts verticaux (9:16)

Le moteur rend aussi du vertical (`video.short.engine: 3d` ou `ETSI__VIDEO__SHORT__ENGINE=3d`) : champ de caméra élargi
selon le cadrage, titre sur 2-3 lignes en haut, sous-titres à 70 % de la hauteur (au-dessus des boutons des Shorts).
Test de comparaison 3D/2D : `scripts/short3d_*.py` + workflow `short-3d.yml` (rendu dans `assets/short3d_rendu/`).

Ajouts du 29/11 : ambiance `mood: frozen` (temps figé : seuls le héros et les persos `moving: true` bougent, objets en
suspens), effets `freeze` / `unfreeze` / `snap`, action `snap` (claquement de doigts), objets `fly_insect` (mouche),
`flan`, `goal` (cage de foot) ; les objets plats (copie, lettre) en `place: big` sont redressés face caméra.

## Rendu « pro » (03/12) : encre, flou d'objectif, étalonnage

`lib/post.js` (d'après le skill libre de Mr omi, copié dans `.claude/skills/cartoon-3d-short/`, adapté dans
`.claude/skills/ifstorm-look-pro/`) : lignes d'encre calculées à l'écran, flou d'arrière-plan sur les plans serrés,
étalonnage (ombres bleu-violet, lumières chaudes), surfaces « peintes », ombres de contact, caméra qui arrive en
glissé et s'incline sur les plans serrés. Actif par défaut ; `"post": false` dans le SPEC rend l'ancien look.
Rendu environ 3 fois plus lent.
