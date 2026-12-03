---
name: ifstorm-look-pro
description: Rendu « dessin animé pro » des Shorts/longues 3D Ifstorm (moteur etsi/anim3d) d'après le skill de Mr omi (cartoon-3d-short). À utiliser pour améliorer le look d'une vidéo 3D, comparer avec une chaîne modèle, ou quand Bryan trouve un rendu « cheap ».
---

# Look « pro » du moteur 3D Ifstorm

Source : skill libre MIT de Mr omi (`.claude/skills/cartoon-3d-short/`, vidéo « How to Make Viral Animated Shorts
Using Claude »). Sa chaîne est en Remotion + React ; la nôtre est en three.js pur rendu par Playwright
(`etsi/anim3d/render3d.js`). On reprend ses **mesures et ses passes**, pas son code React.

## Ce qui est branché dans le moteur (03/12)
`etsi/anim3d/lib/post.js`, actif par défaut (désactiver : `"post": false` dans le SPEC pour un avant/après).
1. **Encre** : lignes noires calculées à l'écran (silhouettes = sauts de profondeur, plis = angle des normales > 35°),
   5,6 px à 1,5 m → 3,2 px à 25 m (px à 1080 de large), presque noires sur le décor, prune sur les persos.
   Remplace l'ancien `OutlineEffect` (contour fin bleu-violet).
2. **Flou d'objectif** (`DOF` dans post.js) : 0 en plan large, 18 plan taille, 26 gros plan, 30 très gros plan,
   24 insert ; mise au point sur la tête du perso principal ou sur l'objet de l'insert. Voiture : 6 max.
3. **Étalonnage** : noirs relevés (pas de noirs bouchés), courbe douce, tons moyens saturés ×1,16,
   ombres bleu-violet, lumières chaudes, vignettage 14 %. S'ajoute aux ambiances (`MOODS` de director.js).
4. **Peinture** : `paintify()` dans core.js, variation de teinte ±6 % + grain fin sur le décor (pas sur les persos).
5. **Ombres de contact** sous les pieds des persos debout/assis.
6. **Caméra** : chaque plan arrive en « coup de caméra » qui se pose en ~8 images ; inclinaison 2-4° sur les plans
   serrés ou dramatiques. (Déjà là avant : travelling avant + léger arc, tremblement `shake`.)

Coût : rendu ~3× plus lent (≈ 2,5 img/s sur 2 pages au lieu de 7). Un Short de 65 s ≈ 12 min sur GitHub.

## Règles de la référence à respecter en écrivant les plans
- Caméra jamais figée plus de 4 images ; glissés en ease-out ; coupes franches seulement sur un vrai changement.
- Chaque phrase illustrée littéralement (déjà une règle de Bryan) ; un objet porte la blague.
- Accessoires au premier plan dans ~1/3 des plans ; éviter un objet coupé par le bord qui ne ressemble à rien.
- Script : paradoxe dès la 1re phrase, escalade 3-6 temps, pivot « En fait… » + image du quotidien, chute ironique
  (adapté : nos séries finissent sur un suspense + question, règle de Bryan prioritaire).
- Son : -14 LUFS, musique 5-10 dB sous la voix.

## Boucle de comparaison (comme sa vidéo, pour aller plus loin)
1. Mesurer la chaîne modèle par sujet (mouvement, profondeur, textures, persos, lumière, contours, étalonnage) en
   CHIFFRES : voir `cartoon-3d-short/references/reports/*.md` pour la méthode.
2. Rendre des images fixes avant/après : `node etsi/anim3d/preview3d.js spec.json dossier t1,t2 720`.
3. Planche côte à côte nous / référence, note sur 10 par sujet + liste de corrections, puis corriger le fichier
   concerné (décor : sets*.js, persos : chars.js, lumière : MOODS de director.js, post : post.js).

## Pistes pas encore faites (les plus gros écarts restants avec la référence)
- Décors : textures peintes (briques, bois, joints sombres) et plus d'objets, flaques de lumière (fenêtres, lampes).
- Lumière : vraie lumière clé chaude + ombres portées violettes, ciel saturé dégradé, brume au loin dehors.
- Bloom sur les sources lumineuses (lampes, écrans).
