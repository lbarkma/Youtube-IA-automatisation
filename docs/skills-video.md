# Quels skills Claude pour nos vidéos, et quand (30/12/2026)

Choix de Bryan le 30/12. Nos propres règles (`regles-shorts-ifstorm.md`, `methode-longues-ifstorm.md`) passent avant un skill quand les deux se contredisent.

| Moment | Skill | Où il est |
|---|---|---|
| Première phrase d'un Short | `social-media-skills:hook-writer` : plusieurs phrases, on garde la meilleure | compte de Bryan |
| Comprendre pourquoi une vidéo a marché (la nôtre ou une autre) | `social-media-skills:viral-reverse-engineering` | compte de Bryan |
| Miniature d'une longue | `social-media-skills:thumbnail-design`, dans le style TOI ; jamais changer une miniature publiée sans l'accord de Bryan | compte de Bryan |
| Écouter nos voix, étudier une vidéo entière | `watch` avec Gemini, sur GitHub | dépôt |
| Lumière, matières, météo, cadrage, compositing dans Blender | `blender-*` (10 skills sur 28) | dépôt |

## Watch : faire regarder une vidéo à Gemini, image et son

- Pousser `.github/regarder.json` (format en tête de `.github/workflows/regarder-video.yml`), réponse dans la release `rendus-3d` : `NOM.regard.md`.
  Retirer le fichier avant de fusionner. Il faut le secret GitHub `GEMINI_API_KEY` ; ne jamais l'écrire dans un fichier ni dans une discussion.
- YouTube est bloqué dans le conteneur, d'où GitHub. Une vidéo déjà publiée passe par son adresse, une vidéo pas encore sortie par son nom de fichier dans la release.
- Version gratuite : 8 h de YouTube par jour, vidéos publiques seulement, et Google peut réutiliser ce qu'on lui envoie. Gemini regarde environ 1 image par seconde :
  il ne remplace pas nos planches image par image. Une remarque de Gemini se vérifie avant de corriger.

## Skills Blender avec notre bpy

- Leurs outils attendent un programme Blender ; nous avons bpy par pip. Passer par `scripts/blender/outil_skill.py scene.blend blender-…/scripts/NOM.py [options]`
  (`--help` donne les options). Essayés le 30/12 sur une vraie scène : rapport d'environnement, contrôle des maillages, cadrage ; ambiance, pluie et contours : aide seulement.
- Cadrage : `camera_frame.py` donne de fausses alertes sur nos persos, parce qu'il mesure la carte vide autour du dessin. Son idée (contrôler tout le plan) est
  dans `VERIF=1` / `controle.sh verif` : « tête coupée » si plus d'un quart de la tête sort de l'image, 1 image sur 3, avec la vraie place de la tête dans le dessin.
- Laissés de côté : squelettes, vêtements, cheveux, visages, sculpture, jeux. Nos persos sont des dessins 2D.
