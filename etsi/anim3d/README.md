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

## Style « TOI » (09/12) : `"look": "toi"` dans le SPEC

D'après la longue modèle de Bryan (chaîne TOI, « Tu as dormi pendant tous les cours… », 586 k vues en 4 jours).
- Persos `lib/toi2d.js` : grosse tête ronde, contour indigo épais, yeux ovales avec paupières (blasé, endormi, choqué)
  et sourcils épais, sweat à capuche, bras en tube, mains-moufles, baskets. Le rôle `hero` / `toi` a la tête blanche.
  Action `doze` = endormi assis à son bureau.
- Décor `classroom_toi` (`lib/sets_toi.js`) : classe meublée et lumineuse + `extras` = places des figurants (élèves
  assis, tirés au sort). Par plan : `"extras": 0` pour les cacher, `"extras_action": "laugh"` pour toute la classe.
  Autres décors TOI : `gym_toi` (gymnase), `street_night_toi` (rue la nuit, boulangerie), `market_toi` (marché couvert
  le soir, guirlandes, tables à nappe à carreaux), `home_kitchen_toi` (cuisine de maison le soir). Gymnase, rue et
  marché ont des figurants DEBOUT (`extrasStand`). Aussi : `hallway_toi` (couloir à casiers), `schoolyard_toi` (cour de
  récré, préau, platane), `cafeteria_toi` (cantine, figurants assis), `teen_bedroom_toi` (chambre d'ado, lit, bureau),
  `tv_studio_toi` (plateau télé « LE GRAND DÉFI » pour les finales).
- Vue subjective : `"framing": "pov"` = on voit par les yeux du perso `focus` (caché), ses deux mains-moufles et ses
  manches entrent par le bas de l'image, caméra à l'épaule. Les autres persos se placent en face (`"pov_dist"`, 1,35 m
  par défaut). `"pov_hands"` : idle, talk, shock, scared, phone (téléphone en main), point, write (crayon), angry,
  wave, think ; par défaut l'action du perso.
- Caméra : plans larges à hauteur d'élève, gros plans plus serrés, travelling plus ample, l'image bouge tout le temps.
- `"paper": "ligne 1 / ligne 2"` = gros plan plein écran d'une feuille à carreaux écrite à la main (police Caveat,
  `npm install @fontsource/caveat`). `"captions": false` enlève les sous-titres (la référence n'en a pas).
- Miniatures : `scripts/thumb_toi.py` (illustration manga, 2 persos + 2 objets opposés) puis
  `scripts/thumb_toi_texte.py` (2 mots jaunes + flèche).
Essai : 20 s de la classe de « corps 1 » (avant/après dans le dossier du projet `ifstorm/style-toi/`).

## Mode « film » (13/12) : `"film": true` dans le SPEC

D'après le relevé plan par plan de la longue TOI « Et si tu pouvais comprendre TOUTES les langues ? »
(`docs/mise-en-scene-toi.md` sur main). La caméra raconte, comme dans un film d'animation.
- Caméra (`lib/director.js`, `"camera"`) : `crane_down` / `crane_up` (grue : vue d'en haut sur tout le lieu → visage),
  `truck_left` / `truck_right` (travelling latéral, parallaxe), `orbit_left` / `orbit_right` (arc), `push_far`
  (avancée franche), `path` (trajet `cam_path: [{t, pos, look, fov}]`) ; `"angle": "table"` (hauteur de table), `"top"`.
- `mise_en_scene.py` les choisit tout seul quand `spec.film` : grue sur le 1er plan de chaque lieu, puis rotation
  arc / travelling / avancée (jamais deux fois le même de suite) ; les plans posés exprès (static, locked) restent.
- Un sujet par plan : badge seulement sur le perso du plan (ou celui dont le compteur change), figurants sans badge.
- Tête qui change de couleur : perso `"flush": [[t, "red"|"pink"|"pale"|"green"|"none", force]]`, mis tout seul selon
  l'émotion (colère, gêne, peur), ou `"flush": "red"` dans une réplique du script.
- Objets qui jouent (`lib/props_act.js`) : réplique `"show": {"act": "pour"|"spill"|"fall"|"ring", "on": rôle, "by": rôle,
  "color", "overflow"}` → gros plan sur la table du perso `on` : bouteille tenue par la main-moufle et la manche de `by`,
  le verre se remplit puis déborde ; tasse renversée ; objet qui tombe ; téléphone qui vibre.

### Écrans plein cadre et schémas (13/12)
- Script : `"show": {"chat": {"name": "Léa", "msgs": ["T'as vu ?", ">Quoi ?"]}}` → l'écran du téléphone en plein cadre, les messages s'écrivent (">" = toi).
- Script : `"live": {"title": "…", "viewers": [340, 48000], "comments": ["pseudo: texte", …]}` sur un temps → interface de direct par-dessus tous ses plans (compteur continu d'un plan à l'autre).
- Script : `"show": {"schema": {"title": "Comment ça marche ?", "steps": ["👂 Tu entends", "🧠 Ton cerveau traduit"]}}` → schéma au feutre sur cahier, étapes + flèches.
- Spec directe : plan `{"insert2d": "phone_chat" | "live" | "schema", "insert_opts": {…}}` (`"bg3d": true` pour dessiner par-dessus la 3D).
- Script : `"translate": {"lang": "ja", "vo": "Kimi wa…", "vf": "T'es bizarre"}` sur un temps → bulle de traduction (drapeau + VO petite + VF grosse) accrochée à la tête de celui qui parle, sur ses plans (spec : plan `"bubble"`).
