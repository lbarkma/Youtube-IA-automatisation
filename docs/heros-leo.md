# Léo, le héros de toutes les vidéos Ifstorm

Bryan, 31/12/2026, 4 h 33 : « Pour les longues et les short on garde toujours le même personnages (héros) Léo. Toujours le même ton et le même genre de miniature.
On prend que des sujet gagnant qui fonctionne soit chez d'autres chaines soit dans nos propre short qui ont percé. »

À lire avant chaque script, long ou court. Référence : `data/longues/mamie_v1.json`. Ce que Bryan a dit est entre guillemets ; le reste vient du script de MAMIE ou est un choix de Claude, à corriger s'il le demande.

## Qui est Léo
- **22 ans**, un petit boulot, un petit appartement, pas beaucoup d'argent. Gardien de but dans l'équipe de son ami Karim.
- **Son défaut** : il remet à plus tard et il promet trop vite (« dimanche prochain, promis »). C'est presque toujours sa petite faute ordinaire qui lance l'histoire.
- **Sa qualité** : quand il comprend, il ne promet plus, il FAIT. Il lave une assiette propre, il achète les billets, il répare la marche la nuit.
- **Sa peur** : perdre les gens qu'il aime. Il la cache, et il dit que tout va bien pour ne pas inquiéter sa mère.
- **Il n'est pas bête.** Il observe, il compte, il teste la règle (il passe et repasse le portail), il change d'idée quand elle est fausse. Si une phrase de lui suffit à finir l'histoire, on change l'histoire.
- **Il n'est jamais méchant**, ni moqueur avec plus faible que lui.

## Comment il parle
- Il raconte **en « je »**, au présent. Son enfance est au passé.
- Phrases courtes, reliées : « donc », « sauf que », « du coup », « alors ». Chaque scène dit où il est et pourquoi il y va.
- **Drôle sans faire de blague** : il décrit sérieusement un détail ridicule (« ils avaient les genoux à la hauteur des oreilles »). Il se moque de lui, pas des autres.
- Quand c'est grave, il parle encore plus simplement, et d'un objet. Jamais « je suis triste », jamais de morale ni de slogan.
- Il dit « ma mamie », « mon papi », « maman », « papa ». Pas de gros mots, pas d'argot qui vieillit.
- Dans les dialogues, on mange les « ne » (« T'as oublié quelque chose ? »). Quand il raconte, il les garde.
- **Le ton de la chaîne** : on rit toutes les 10 à 15 secondes, et une fois ou deux on a la gorge serrée. Jamais sombre longtemps.

## Sa tête et sa voix (fixées par le fil de fabrication)
- Bryan, 02/01/2027, 20 h 23 : « pour les prochaines miniatures je veux que le personnage soit **chauve** comme le personnage dans TOI on garde le sweet vert il faut que ça soit **toujours le même personnage** dans nos histoire ».
- Tête blanche, ronde et **chauve à tous les âges**, **sweat vert à capuche** (`#2f9a4a`, pull vert enfant, body bleu ciel bébé), jean bleu. Le même dans les longues, les Shorts et les miniatures.
- **Personne d'autre n'est chauve**, et personne d'autre ne porte ce vert : c'est à ça qu'on le reconnaît. Dans un texte, jamais « ses cheveux », « il se recoiffe ».
- Ce qui est sorti ou programmé avant le 02/01/2027 garde l'ancien Léo aux cheveux bruns (« MAMIE » et ses extraits, « PEUR »), miniatures comprises.
- Un costume seulement si l'histoire le demande (facteur dans « PEUR »), par-dessus le sweat vert.
- Voix : **Hugo**, pour Léo adulte et pour ce qu'il raconte. Léo à 3 ans et à 8 ans : Lucie, remontée au montage de 4,5 et 2,5 demi-tons (`leo.py`). Toujours les mêmes.
- Dessin : `scripts/blender/leo.py` (une seule définition, commune aux longues et aux Shorts), planche `assets/persos/leo_reference.png` (refaite par `scripts/blender/planche_leo.py`), à donner au générateur d'images pour chaque miniature. Miniature : §26 et §29 de `docs/methode-longues-ifstorm.md`.

## Sa famille et son ami

| Qui | Ce qui ne change pas | Voix |
|---|---|---|
| **Mamie** | La mère de sa mère. Chignon gris, lunettes, gilet rose. Fait des gâteaux, triche aux cartes, devine tout et ne dit rien : elle fait un geste. « Mange, ça refroidit. » | celle du Short MAMIE |
| **Maman** | Infirmière, toujours pressée, regarde sa montre. S'inquiète en silence. | Corinne |
| **Papa** | Gentil, à côté de la question (« Et… il compte bien ? »). Pull jaune, barbe de trois jours. | Voxan |
| **Papi** | Casquette marron, même à table. Parle peu, casse les verres exprès. | Peter |
| **Karim** | Son meilleur ami depuis la maternelle, 22 ans, cheveux bouclés. Dit oui aux pires idées et pose la question que tout le monde se pose. Veut une coloc avec un vrai garage. | Corentin |

## Ce qui reste vrai partout, ce qui change

| Toujours pareil | Change à chaque vidéo |
|---|---|
| Son prénom, son âge, sa tête, sa voix, son caractère, sa façon de parler | Le pouvoir ou la règle, et ce que ça lui coûte |
| Mamie, Maman, Papa, Karim : mêmes têtes, mêmes voix, mêmes caractères | Le proche au centre de l'histoire |
| Le ton : drôle, tendre, puis la gorge serrée | Son travail, son logement, les lieux |
| Le genre de miniature | Papi vivant ou mort, une petite sœur, un chien, une amoureuse |

**Chaque vidéo est un nouveau « et si ».** Léo ne se souvient pas des autres vidéos, et personne n'en parle. Dans « PAPI », Papi peut être vivant ; dans « MAMIE », il est mort quand Léo avait 8 ans. Ce n'est pas une erreur,
à condition que chaque vidéo soit cohérente du début à la fin.
- Jamais deux pouvoirs dans la même vidéo.
- Un inconnu comprend tout sans avoir vu une autre vidéo.
- Un clin d'œil au plus par vidéo (le pigeon Gérard sur un toit, les raisins au bord de l'assiette), jamais nécessaire pour comprendre, et seulement si la vidéo d'où il vient est déjà sortie.
- Un fait nouveau sur Léo ou sa famille, inventé dans un script, est ajouté ici en même temps que le script.

## Dans une longue
Il se présente (« Moi, c'est Léo »), et on le voit découvrir son pouvoir. **Cette découverte ne se passe jamais deux fois pareil** : varier l'âge, le lieu, la première personne qui ne le croit pas, et comment il comprend.

| Longue | Où il découvre | Qui ne le croit pas | Comment il comprend |
|---|---|---|---|
| MAMIE | la maternelle, à 3 ans | la maîtresse, les parents, le psy | le zéro de Papi, à 8 ans |

## Dans un Short
1. La question « Et si tu… » reste dite **dès 0 seconde** (nos chiffres, `docs/regles-shorts-ifstorm.md`).
2. Tout de suite après, Léo prend la parole en « je », sans autre présentation : « Moi, c'est Léo, et ma mamie, il me reste 3 fois. » Moins de 3 secondes, avec la perte dedans.
3. Pas d'enfance ni de découverte du pouvoir : l'histoire commence.
4. La question de la fin revient au spectateur (« Et ta mamie à toi ? »).

**À vérifier** : tous nos Shorts qui ont percé disaient « tu » du début à la fin. Le passage à « je » est un choix de Claude pour que Léo existe vraiment.
Comparer « ont continué » à 24 h sur les trois premiers. S'ils tombent sous 70 % alors que le sujet est du même genre que MAMIE, revenir à « tu », garder la tête et la voix de Léo, et ne dire son prénom que dans la bouche des autres.
Les Shorts déjà finis restent comme ils sont.

## Seulement des sujets qui ont fait leurs preuves
Avant d'écrire, noter dans `concept_source` la vidéo qui prouve le sujet, avec ses vues et la date du relevé. Sans preuve, pas de script. Seuils choisis par Claude :
- **chez nous** : un Short à 20 000 vues ou plus, ou qui retient au moins 75 % des gens et monte encore à 24 h (CHIEN, ÂGE MENTAL) ;
- **ailleurs** : une vidéo de moins de six mois à 1 million de vues ou plus, ou au moins trois fois la médiane de sa chaîne.

**On prend le sujet, jamais l'histoire** (Bryan, 28/12 : « J'aime pas les histoires refait »). Le personnage, les scènes, les gags et la fin sont à nous.

| Nos sujets gagnants (vues relevées entre le 11 et le 29/12) | Shorts | En longue |
|---|---|---|
| Combien de fois il te reste avec quelqu'un que tu aimes | MAMIE 127 000 | MAMIE, en fabrication |
| Dans le corps de quelqu'un en danger | MONSTRE 86 000 et 59 000 | « Le monstre » (4 Shorts recollés) : à refaire comme un film |
| Ce que les autres pensent de toi en secret | NOTE 60 000, PROF 32 000, PARENTS 25 500, CRUSH 24 000 | « Pensées » (06/12), ancien style |
| Arrêter le monde | PAUSE 25 700 | pas faite ; en Short, les copies ont raté |
| Une intelligence sans limite | QI INFINI 22 000 | pas faite |
| Ce qu'on te cache, tes chances | CHANCES 22 000, MENSONGES 21 000 | pas faite |

Les sujets gagnants des autres chaînes : le dernier `data/veille-longues/concepts-*.md`. Attention aux sujets que tout le monde vient de copier (« entraîné en secret », fin décembre).

## Contrôle avant de valider un script
1. Cacher les noms : reconnaît-on Léo à sa façon de parler ?
2. Est-ce SA faute au départ, et est-ce LUI qui répare, par un geste ?
3. La preuve du sujet est-elle notée ?
4. Rien ne contredit la colonne de gauche ?
5. Un inconnu comprend-il sans avoir vu une autre vidéo ?
