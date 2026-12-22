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

Contrôle rapide d'un décor vide : `python decor_fac.py cantine sortie 50`, `python decor_marche_noel.py sortie 50`.

## Persos, objets, étiquettes

- `cartes_toi.js` : gestes (`POSES`, `GESTES`), jambes (`JAMBES`), objets tenus (`SPR` : téléphone, billet, cadeau, yaourt, loto, piment, verre…).
  Une pose sur mesure s'écrit `[[4 nombres], [4 nombres]]` (bras gauche, bras droit de l'image).
  Un objet avec du texte tenu par un perso qui regarde à gauche : ajouter `_m` au nom (`loto_m`), sinon le texte est à l'envers.
- `chiffres_toi.py` : chiffre au-dessus de la tête (« 3 fois », « 37 mensonges », « 128 battements ») ou étiquette « SECRET » (`fois='secret'`).
- `inserts_toi.js` : gros plans dessinés (bague, reçu, étiquette de prix…).

## Fabriquer un Short à la main

1. Script dans `data/shorts-blender/`, voix par `.github/rendu3d.json` (`audio_only`). Voix déjà payées : `voix_main.py` mélange une ancienne bande et des phrases neuves.
2. `temps.py` (avec `temps_main.py`) : découpage en plans calé sur les mots.
3. `2_persos.py` : gestes, expressions, objets. `3_scene.py` (avec `scene_main.py`) : décor, caméras, regards, chiffres.
4. Images d'essai : `PLAN=a1,b2:.9 PCT=40 python 3_scene.py A sortie`. Regarder TOUS les plans, puis `verifier_plans.py`.
5. `4_montage.py`, puis rendu GitHub par `.github/blender_scene.json`. `5_final.py` (avec `final_short.py`) : musique, bruitages, sous-titres, choix A/B, −14 LUFS.
6. Relire la vidéo entière avec le son, et les 3 premières secondes sans le son.

Modèles les plus récents à copier : `exemples/ressent_1` (le plus court), `exemples/secrets_1`, `exemples/mensonges_1`.

## Pièges

- Deux cartes à moins de 8 cm l'une de l'autre en profondeur se traversent. Devant un meuble (frigo, mur), baisser `cartes_toi.INCLINE_MAX`.
- Un bras trop bas est caché par la table : monter les mains au-dessus du plateau.
- Le chiffre doit être déjà en place à la 1re image : `final_short.py` s'en occupe.
- Pousser `.github/blender_scene.json` ou `.github/rendu3d.json` lance un rendu. Un seul rendu en attente par branche : le suivant remplace celui qui attend.
