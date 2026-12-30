# Point détaillé : ce qu'utilisent les Shorts qui font des millions (10/12)

Corpus mesuré (vidéos sur le PC, `D:\Ifstorm\analyse_abs\videos`) :

| id | chaîne | titre | vues | durée |
|---|---|---|---|---|
| wHOlJ0NupH0 | Graphyx Studio | Une mouche de plus chaque jour | 3,1 M | 167 s |
| SskS9VIwT-A | Graphyx Studio | Je suis le dernier enfant | 2,0 M | 141 s |
| nwhjtXn33Zo | Story en blocs | On vit sur le dos d'un caméléon géant | 2,4 M | 154 s |
| YOoz5iEqnE0 | Story en blocs | On vit sur une bascule | 1,6 M | 136 s |
| abs07 | **nous** | Tu peux donner tes années de vie (**76,7 % ont continué**) | – | 78 s |
| abs08 | **nous** | On vit dans un sablier géant (**60,9 %**, notre pire) | – | 93 s |
| abs12 | **nous** | La cabine (08b_appel, avant nouvelle accroche) | – | 73 s |

Méthode : voix et fond séparés avec demucs (htdemucs) ; classement AudioSet (AST) toutes les 0,48 s sur chaque piste ; transitoires du fond (pics ≥ 6 dB au-dessus du fond local) ; hauteur de voix (pyin) ; coupes (scdet) ; planches image par image à 1 et 4 img/s. Les 6 autres vidéos du corpus (SilowBlox, « Dans cette ville », Gelo Stories, 27 k à 150 k vues) servent de groupe témoin. Données brutes : `point_detaille/son_*.json`, `transitoires.json`, `video_*.json`.

---

## 0. Le constat qui résume tout

![débuts](point_detaille/debuts_cmp.jpg)
*De haut en bas, les 3 premières secondes : ép. 7 (a marché), ép. 8 (a raté), Graphyx « mouche », Story en blocs « caméléon ».*

- **Ép. 7 (76,7 %)** : dès l'image 1, **des gens avec un compteur au-dessus de la tête** (« 68 ANS », « 42 ANS »). La règle se lit sur un personnage, en gros plan.
- **Ép. 8 (60,9 %)** : un petit sablier au milieu d'un désert jaune vide. Pas de personnage, pas de visage. La règle reste abstraite pendant 4 s.
- **Graphyx** : un avatar, sa **bulle compteur « ● 8 »** au-dessus de la tête et ses mouches, dès la première frame.
- **Story en blocs** : la peau du caméléon remplit tout l'écran, puis la ville dense sur son dos.

Les hits et notre ép. 7 montrent tous **la règle appliquée à un personnage** dès la 1re seconde. Ils racontent aussi tous **une histoire de famille** : papa, le frère et Mamie (mouche) ; la petite sœur en danger et maman (caméléon) ; le dernier enfant et ses parents (Graphyx 2). C'est exactement ce que Bryan a remarqué.

---

## 1. Bruitages

| | Bruitages audibles / min (pics ≥ 6 dB au-dessus du fond) | Bruitages repérés par AudioSet / min | Niveau |
|---|---|---|---|
| Graphyx mouche | **12,6** | 2,9 | francs, devant la musique |
| Graphyx enfant | **8,1** | 4,3 | idem |
| SeB caméléon | **9,3** | 8,5 | idem |
| SeB bascule | **12,3** | 3,1 | idem |
| **ép. 7** | **0** | 8,5 | noyés : −11 dB + ducking −8 dB |
| **ép. 8** | 0,6 | 7,1 | noyés |
| **ép. 12** | **0** | 3,3 | noyés |

**Ce qu'on fait mal : nos bruitages existent, mais on ne les entend pas.** On en met autant qu'eux (7-8/min). Mais avec le mixage actuel (−11 dB puis −8 dB sous la voix), aucun ne sort du lit musical. Chez eux, 8 à 13 sons par minute **claquent** au-dessus de la musique, environ 6 à 10 dB sous la voix, et toujours entre deux mots.

**Nature des bruitages** (horodatage AudioSet sur la piste fond, extrait de `wHOlJ0NupH0`) :

| t (s) | son | moment |
|---|---|---|
| 3,2 | carillon / « ding » de dessin animé | la règle tombe (1re mouche) |
| 26,2 / 28,1 | whoosh + bourdonnement de mouche | nuage de mouches |
| 49,3 / 49,9 | stinger « TV » (impact court) | gag |
| 61,7 | swoosh (« zipper ») | mouvement rapide |
| 79,3 / 79,9 | sifflet glissé (slide whistle) | quelqu'un s'envole |
| 85,1 | « clink » | objet |
| 113,2 / 151-152 | voix chantée comique (yodel, opéra) | gag |
| 123,1 / 126,3 | couinement, sifflet | réaction |
| 157,9 | hurlement comique | chute |

**Sons signature de la niche**, communs aux 4 hits : sifflet glissé (montée/descente), swoosh rapide sur les mouvements de caméra, « ding » ou carillon sur la règle, couinement en caoutchouc sur les gags (AudioSet le confond avec « Meow »), hoquet de surprise (« Gasp ») sur les révélations, impact sourd sur les chutes, petit chant comique. **Un bruitage par gag ou par onomatopée, pas un par coupe.** Environ 1 coupe sur 4 porte un son.

## 2. Musique

| | Instruments dominants | Humeur | Trous de musique | Fond / voix |
|---|---|---|---|---|
| Graphyx (×2) | flûte, bois, violon, clarinette, piano : **orchestre léger « conte »** | tendre / espiègle, constante | **aucun** | −13 dB |
| SeB caméléon | flûte, bois, piano, **voix chantées** | conte, monte au climax | **13 s de coupure au climax (117 s)**, puis 4 coupures de 0,6 à 3,4 s sur la chute (145-154 s) | −17 dB |
| SeB bascule | idem | idem | 1 coupure (75,7 s) | −16,5 dB |
| ép. 7 / 8 / 12 | marimba, cloches, ambient, new-age | neutre, « boîte à musique » | aucune | −15,5 à −16 dB |

- Les hits utilisent **une musique de conte orchestrale** (bois et cordes), pas une ambiance électronique.
- **Story en blocs coupe la musique net** juste avant le moment fort. Le silence fait monter la tension, puis la musique revient sur la résolution.
- Graphyx garde un seul thème tout du long. Pour eux, le rythme vient des coupes et des bruitages.

## 3. Voix

| | Hauteur médiane | Étendue | Débit | Pauses > 0,5 s | Synthèse probable |
|---|---|---|---|---|---|
| Graphyx (×2) | **224-230 Hz** | 11-12 demi-tons | **4,4-4,6 mots/s** | 34-40 | voix naturelle, jeune (ado), très enjouée ; « Speech synthesizer » à 0,001 |
| SeB (×2) | 168-175 Hz | **15,5 demi-tons** | 3,7 mots/s | **86-99** | IA expressive (ElevenLabs probable, score 0,03-0,06) ; homme adulte, conteur |
| **nous** ép. 7/8/12 | **127-133 Hz** | 12-13 demi-tons | 4,0-4,6 | 26-35 | IA (score 0,04) ; homme grave, ton égal |

- Notre narrateur est **le plus grave et le moins mélodique** des trois styles.
- Graphyx raconte avec **une voix d'enfant/ado** qui colle au « je ».
- Story en blocs prend un conteur adulte, mais très expressif, avec **2 à 3 fois plus de pauses dramatiques** que nous.
- Voix des personnages : chez Graphyx, les répliques des persos sont **écrites à l'écran en grosses lettres jaunes** (« NON NON NON ! », « AU BAIN, LES GARÇONS ! ») et dites par le narrateur. Pas de vraies voix de personnages distinctes.

## 4. Effets vidéo

![captures](point_detaille/captures_cles.jpg)
*De gauche à droite : onomatopée Graphyx « FLOUP ! », réplique écrite « NON NON NON ! », sous-titre Graphyx d'un seul mot, mot-clé jaune de Story en blocs, question finale de Story en blocs.*

| Effet | Graphyx | Story en blocs | Nous (ép. 8 / 12) |
|---|---|---|---|
| Plans / min (scdet) | **38-42** | 32-33 | ép. 7 : **42,5** ; ép. 8 : 27,7 ; ép. 12 : ~31 |
| Durée moyenne d'un plan | 1,4-1,6 s | 1,8 s | ép. 8 : 2,2 s |
| Zoom avant pendant le plan | 5-8 % | 24-28 % (travellings continus) | 24-31 % |
| Zooms brusques / punch-in | 34-39 | 53-78 | 8-13 |
| Secousses | 41-43 | 49-67 | 14-22 |
| Flashs | 14-18 | 4-9 | 7-10 |
| Onomatopées | **oui** : petit texte jaune, contour noir, près de l'action, fondu en ~0,75 s | non | non |
| Répliques des persos écrites | **oui** : MAJUSCULES jaunes, contour noir, en haut | non | non |
| Compteur au-dessus de la tête | **oui** : bulle blanche « ● 8 » | non | ép. 7 : oui (« 42 ANS ») |
| Carton plein écran | « JOUR 5 », « JOUR 30 » | non | non |
| Filtre | sépia sur les flashbacks, flou de profondeur | saturation forte (36-40) | saturation 34-43 |

- Ép. 7 (celui qui a marché) avait **le rythme de Graphyx** (42 plans/min, plans de 1,4 s). L'ép. 8 était **le plus lent** (27,7/min, 2,2 s).
- Les visages comptent beaucoup : Graphyx colle des **faces très expressives** (bouche ouverte, yeux exorbités) aux moments de choc.

## 5. Design et mise en scène

| | Graphyx | Story en blocs | Nous |
|---|---|---|---|
| Cadrage | plan taille / gros plan sur 1-2 avatars, caméra à hauteur d'avatar | aérien plongeant sur l'objet géant, puis plans serrés et contre-plongées | ép. 8 : souvent large et vide |
| Mouvements | surtout fixes, coupes rapides | travellings continus, survols | travellings lents |
| Avatars | vrais avatars Roblox (bacon hair, chemises hawaïennes) | blocs simples, mais **foules de centaines** | v3 (depuis ép. 12) |
| Densité de PNJ | 2-6 par plan, foule au final | très dense | moyenne |
| Lumière | jour plat, propre | lumière dorée, couchers de soleil, guirlandes | presets variés |
| Décors | ville type Brookhaven | décor très détaillé, saturé, rempli jusqu'aux bords | ép. 8 : désert vide |
| Sous-titres | **1 mot**, blanc gras arrondi, contour noir, ~68 % de hauteur, petit | blanc gras (type Montserrat ExtraBold), contour noir, à mi-hauteur ; **le mot-clé de la phrase en plus gros, jaune-vert, avec un pop** | 1 mot, jaune, contour noir |

## 6. Structure (timeline en secondes)

| Bloc | Graphyx mouche (167 s) | SeB caméléon (154 s) | ép. 7 (78 s) | ép. 8 (93 s) |
|---|---|---|---|---|
| Règle + 1re image | 0-5 : avatar + compteur + mouches | 0-3 : peau géante, ville dessus | 0-3 : compteurs sur des gens | 0-4 : sablier vide |
| Exemples drôles | 5-30 : papa 10 mouches, 20 mouches = on décolle | 3-24 : le maire en tutu, l'écharpe verte | 4-20 | 4-30 |
| « Moi » + trait perso | 30-50 : mon frère adore ses mouches | 24-35 : « je suis daltonien » | 20-30 | – |
| Enjeu famille | 51 : un mois chez Mamie | 51 : ma petite sœur chante demain | 30-45 | faible |
| Escalade | 60-118 : le frère s'envole | 62-102 : le serpent, la sœur menacée | 45-65 | 40-80 |
| Climax | 118-157 : le seau d'eau vers le ciel | 96-135 : la gueule ouverte au-dessus de la sœur (**musique coupée**) | 65-75 | 80-90 |
| Fin | boucle : « Une seule. » | twist : le serpent apprend à changer de couleur, puis question à l'écran | | |
| Appel à l'action | aucun | **bulle en haut : « Et toi, tu mettrais quelle couleur ? »** (mots-clés en jaune) | oral | oral |

Les hits durent **135-167 s**, soit deux fois nos épisodes. Ils tiennent parce que **l'enjeu familial est posé avant 50 s**, et que la menace sur un proche dure tout le milieu.

---

## 7. Ce qu'on applique dès maintenant (recette v4)

1. **Image 1 = la règle sur un personnage + un proche ému** (nouvelles accroches hooks_1012) ; plus jamais d'objet seul dans un décor vide.
2. **Compteur au-dessus de la tête** dès qu'une règle se compte (ép. 13 : « 12 CM » au-dessus du papa ; ép. 11 : « 3 JOURS »).
3. **Bruitages audibles** : 8-12 par minute à environ −6/−10 dB sous la voix, placés entre les mots. Sifflet glissé, swoosh, « ding » sur la règle, couinement sur les gags, hoquet de surprise sur les révélations. `mix_audio.py` aura un niveau « bruitage signature » non ducké.
4. **Onomatopées et répliques écrites** façon Graphyx : texte jaune gras arrondi, contour noir, près de l'action, pop puis fondu en 0,75 s, chacune avec son bruitage.
5. **Sous-titres** : garder 1 mot, et passer **le mot-clé de chaque phrase en plus gros et en jaune, avec un pop** (Story en blocs).
6. **Musique de conte** (bois et cordes) à la place du marimba/ambient. **Coupure sèche de 1 à 3 s** juste avant le moment fort, puis reprise.
7. **Rythme** : 38-42 plans/min (plans de 1,4-1,6 s) ; punch-in et secousses sur chaque gag.
8. **Voix** : tester une voix plus jeune et plus mélodique, et ajouter des pauses avant les révélations.
9. **Fin** : boucle ou twist, plus une **question écrite en haut de l'écran** pour les commentaires.
10. **Durée** : viser 110-150 s pour les nouveaux épisodes (ép. 13-14), avec l'enjeu familial avant 40 s.
