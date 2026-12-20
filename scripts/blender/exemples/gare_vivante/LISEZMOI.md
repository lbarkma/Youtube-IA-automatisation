# Exemple : gare vivante façon TOI (20/12)

Test refait après le retour de Bryan (« on dirait qu'on est à ciel ouvert, pas assez de détails, couleurs plus sombres,
tout le monde a la même émotion et ne bouge pas »). Dossier de travail : `/tmp/hall`.

1. `python 1_decor.py` (bpy) : hall `decor_hall_gare.hall()` + `lumiere_toi()` + piano → `/tmp/hall/hall.blend`
   (`VUES=1` rend 4 vues de contrôle du décor vide).
2. `python 2_persos.py` puis `node ../../cartes_toi.js /tmp/hall/p/loin.json /tmp/hall/cards` et idem `pres.json` :
   25 persos (échelle 2 pour ceux qui passent près de la caméra, 1 pour le fond).
3. `FR=1,2,...,96 python 3_scene.py /tmp/hall/fin` (bpy) : cartes, marcheurs, 3 plans, Gus de dos / de profil, puis
   `Cartes.orienter()` (chacun regarde sa cible dans chaque plan) et les cartes sont redessinées (`REDESSINE=0` pour sauter).
   Avant le rendu : `python ../../verifier_plans.py /tmp/hall/test3.blend --fin 4` → 0 défaut.

Règles apprises : une foule où chacun a SON action (filme, applaudit, boit, lit, mange une glace, discute, marche avec
une valise, téléphone) et son émotion qui change ; personne ne regarde la caméra sans raison ; dans un contrechamp, les
dessins sont retournés automatiquement (`Cartes.tourner`) sauf ceux qui ont `miroir = 0` ; un perso assis au piano a
deux dessins (dos / profil vers le clavier) et on n'en montre qu'un par plan ; deux boîtes confondues rendent NOIR.


2e retour (20/12 23h42) : téléphone à l'envers et pas reconnaissable, un enfant « impressionné » qui ne regarde pas le
piano → téléphone redessiné (droit, écran allumé quand on filme) et règle des regards `Cartes.orienter()` (méthode §17).
