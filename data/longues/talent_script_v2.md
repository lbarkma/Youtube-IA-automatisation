# Et si tu pouvais COPIER n'importe quel TALENT en serrant une main ?

Script v2 (14/12, style TOI : un talent par scène, dialogues, public qui grandit, amourette, boucle facteur début/fin).
Règle : la bague en argent de Mamie. Tu serres une main 3 secondes, peau contre peau : tu copies le talent de la personne
pendant 24 heures. Elle le garde. Un seul talent à la fois : une nouvelle main efface l'ancien. Le talent vient avec la manie
de la personne. Danger caché : il existe deux bagues ; si elles se touchent dans une poignée de main, elles s'éteignent pour toujours.
Procédé visuel : étiquette « TALENT COPIÉ » au-dessus de ta main (icône + nom + jauge 24 h).
Contrôle de logique : `controle_logique.md`. Contrôle automatique : `python3 scripts/longue_script.py check script_v2.md`.

```json
{"cast": {
  "TOI": {"role": "hero", "hero": true, "age": 19, "voice": "main",
          "look": {"top": "hoodie", "color": "#2f9a4a", "pants": "#2a2f45", "hair": "short", "hairColor": "#3a2416", "tall": 1.28, "strings": "#e8f4e8"}},
  "MAMIE": {"role": "mamie", "age": 84, "voice": "V",
            "look": {"top": "cardigan", "color": "#c8604a", "inner": "#f4ece0", "pants": "#4a4a52", "hair": "bun", "hairColor": "#e8e8ee", "girl": true, "tall": 1.16, "wrinkles": true, "stoop": 8, "acc": ["glasses"]}},
  "BASTIEN": {"role": "bastien", "age": 19, "voice": "G",
              "look": {"top": "hoodie", "color": "#f2a72e", "pants": "#3a5a9a", "hair": "curly", "hairColor": "#1a1410", "tall": 1.3, "acc": ["cap"], "accColor": "#1a1a22"}},
  "INÈS": {"role": "ines", "age": 20, "voice": "F",
           "look": {"top": "coat", "color": "#d23a3a", "pants": "#2a2f45", "hair": "long", "hairColor": "#2a1a12", "girl": true, "tall": 1.24, "gloves": "#f2e6d0"}},
  "CHEF MARCO": {"role": "marco", "age": 50, "voice": "H",
                 "look": {"top": "chef", "color": "#f4f4f4", "pants": "#2a2a2a", "hair": "short", "hairColor": "#3a3a3a", "tall": 1.3, "mustache": "#2a2a2a", "acc": ["toque"]}},
  "LE FACTEUR": {"role": "facteur", "age": 45, "voice": "H",
                 "look": {"top": "jacket", "color": "#2a5ab0", "pants": "#2a3a6a", "hair": "short", "hairColor": "#5a3a22", "tall": 1.27, "acc": ["cap"], "accColor": "#f2c12e"}},
  "PAULO": {"role": "paulo", "age": 45, "voice": "H",
            "look": {"top": "jacket", "color": "#1a1a22", "pants": "#1a1a22", "hair": "bald", "tall": 1.34, "beard": "rgba(40,30,30,0.7)"}},
  "M. VIDAL": {"role": "vidal", "age": 60, "voice": "H",
               "look": {"top": "shirt", "color": "#c8d8e8", "pants": "#4a4a52", "hair": "short", "hairColor": "#c8c8ce", "tall": 1.24, "acc": ["glasses"], "wrinkles": true}},
  "MONSIEUR GUS": {"role": "gus", "age": 70, "voice": "t4fHUMAMZxaaV2inHOnb",
                   "look": {"top": "jacket", "color": "#6a4a2a", "pants": "#3a3a4a", "hair": "short", "hairColor": "#e8e8ee", "tall": 1.2, "wrinkles": true, "acc": ["cap"], "accColor": "#3a2a1a"}},
  "NATHALIE": {"role": "nathalie", "age": 40, "voice": "FA",
               "look": {"top": "dress", "color": "#e8b02e", "pants": "#e8b02e", "hair": "bob", "hairColor": "#e8c060", "girl": true, "tall": 1.27, "earrings": true}},
  "LE GRAND ZÉPHYR": {"role": "zephyr", "age": 55, "voice": "H",
                      "look": {"top": "jacket", "color": "#4a1a6a", "pants": "#1a1a22", "hair": "slick", "hairColor": "#141018", "tall": 1.32, "mustache": "#141018", "acc": ["tophat"]}},
  "SACHA": {"role": "sacha", "age": 24, "voice": "G",
            "look": {"top": "jersey", "color": "#1a4ab0", "pants": "#f4f4f4", "hair": "short", "hairColor": "#141018", "tall": 1.32, "skin": "brown"}},
  "LE GARDIEN": {"role": "gardien", "age": 21, "voice": "G",
                 "look": {"top": "jersey", "color": "#2ab04a", "pants": "#1a1a22", "hair": "spiky", "hairColor": "#6a4a2a", "tall": 1.3, "gloves": "#f2c12e"}},
  "UNE DAME": {"role": "dame", "age": 50, "voice": "FA", "look": {"top": "coat", "color": "#6a8a4a", "pants": "#3a3a4a", "hair": "bun", "hairColor": "#8a5a3a", "girl": true, "tall": 1.22}},
  "UN ÉTUDIANT": {"role": "etudiant", "age": 20, "voice": "G", "look": {"top": "hoodie", "color": "#6a3a8a", "pants": "#2a2f45", "hair": "spiky", "hairColor": "#1a1410", "tall": 1.28}},
  "LA MAMIE DU BUS": {"role": "mamiebus", "age": 80, "voice": "V", "look": {"top": "cardigan", "color": "#a85aa0", "pants": "#4a4a52", "hair": "bun", "hairColor": "#d8d8de", "girl": true, "tall": 1.12, "wrinkles": true, "stoop": 10, "acc": ["glasses"]}},
  "LUCAS": {"role": "lucas", "age": 22, "voice": "G",
            "look": {"top": "tshirt", "color": "#e04a2e", "pants": "#2a2f45", "hair": "curly", "hairColor": "#c87a2a", "tall": 1.3}},
  "LA MÈRE DE LUCAS": {"role": "merelucas", "age": 50, "voice": "FA", "look": {"top": "cardigan", "color": "#4a7a9a", "pants": "#3a3a4a", "hair": "ponytail", "hairColor": "#a86a2a", "girl": true, "tall": 1.22}},
  "LA JOURNALISTE": {"role": "journaliste", "age": 35, "voice": "FA", "look": {"top": "jacket", "color": "#2a7ab0", "pants": "#2a2f45", "hair": "ponytail", "hairColor": "#2a1a12", "girl": true, "tall": 1.26}},
  "ROSE": {"role": "rose", "age": 84, "voice": "V",
           "look": {"top": "coat", "color": "#e0a0b8", "pants": "#4a4a52", "hair": "short", "hairColor": "#e8e8ee", "girl": true, "tall": 1.14, "wrinkles": true, "stoop": 8}}
 },
 "power": ["serre", "main", "talent", "bague", "copié", "copier"],
 "show": {"poêle|crêpe": "pan", "bague": "ring", "lettre|recommandé": "letter", "vues|abonnés|vidéo": "phone", "massue": "club"},
 "do": {"(tu|te|lui) (la |lui )?serres? la main|te tend la main|Serre-moi la main": "handshake", "check du coude": "elbow_bump", "fait l'avion|faisant l'avion": "airplane"},
 "music_style": "light_toi"
}
```

---

## Lundi, 8 h, la crêperie de Mamie
@ crepe_real | hero=a, facteur=b, mamie=counter
NARR : Et si tu pouvais copier n'importe quel talent en serrant une main ? Il y a trois secondes, tu as serré la main du facteur.
! label hero letter « Facteur »
NARR : Et maintenant, tu connais l'adresse de 40 000 personnes. Par cœur.
LE FACTEUR : Recommandé. Signez ici.
TOI : Recommandé. Signez ici.
LE FACTEUR : Pourquoi tu parles comme moi ?
TOI : Vous habitez 14 rue des Lilas. Deuxième étage. Et votre chat s'appelle Biscotte.
LE FACTEUR : … Je vais prendre une crêpe.

## Lundi, 8 h 05, la bague
@ crepe_real | hero=a, mamie=counter
NARR : Toi, tu as 19 ans, un sweat vert, et tu ne sais rien faire. En cuisine, tu as brûlé de l'eau.
NARR : Sauf les crêpes. Le saut de l'ange. Double tour. Mamie t'a appris à cinq ans.
MAMIE : Une crêpe, ça se mérite.
TOI : Mamie, c'est quoi ta bague ? Je dis « Recommandé, signez ici » toutes les deux minutes.
MAMIE : Tu serres une main trois secondes. Tu as son talent pendant 24 heures. Un seul à la fois. Et ses manies avec.
TOI : Recommandé. Signez ici.
MAMIE : Voilà. Ça, c'est la manie.
TOI : Et pourquoi tu me la donnes ?
MAMIE : Tu as 19 ans et tu crois que tu ne sais rien faire. Essaie un peu le talent des autres. Tu verras.
MAMIE : Mais écoute bien. Il y avait deux bagues. Si tu serres la main de celui qui porte l'autre, elles s'éteignent. Pour toujours.
TOI : Et elle est où, l'autre ?
MAMIE : Je l'ai donnée à une amie. On s'est fâchées. Mange ta crêpe.
NARR : Sur le comptoir, la lettre du facteur. « Loyer impayé : 15 000 euros avant le 31 décembre. » Mamie la glisse sous le pot de sucre.
MAMIE : C'est de la paperasse.

## Lundi, 19 h 02, cuisine du restaurant
@ resto_kitchen_real | hero=a, marco=b
NARR : 19 h 02. Ton petit boulot du soir : la plonge, chez le chef Marco.
CHEF MARCO : Le plongeur ! Bonsoir. Et lave-toi les mains, cette fois.
NARR : Il te serre la main. Trois secondes.
! label hero chef « Chef cuisinier »
CHEF MARCO : Qu'est-ce que tu fais à mon poste ?
NARR : Un oignon en quatre secondes. Six poêles en l'air. Les crevettes retombent dans l'ordre.
TOI : SERVICE !
CHEF MARCO : C'est MON cri, ça ! Depuis quand tu sais cuisiner ?
TOI : Depuis trois secondes, chef.
CHEF MARCO : Demain, tu passes en cuisine. Moi, je vais m'asseoir.
NARR : Et toi, tu copierais le talent de qui ? Dis-le en commentaire. Attention : tu prends aussi ses manies.
TOI : SERVICE !
CHEF MARCO : Arrête de crier mon cri.

## Lundi, 23 h, la coloc
@ kitchen_real | hero=a, bastien=b
BASTIEN : Attends, je lance la vidéo. 212 abonnés, mec. Ils attendent.
TOI : Ils attendent quoi ?
BASTIEN : Que tu me serres la main. Allez.
! label hero mouth « Roter l'alphabet »
NARR : Talent copié : roter l'alphabet. Le chef ? Effacé.
TOI : A, B, C, D, E…
BASTIEN : Jusqu'à Z ! D'une traite ! Ça m'a pris quatre ans !
TOI : Et si on se fait la bise ?
NARR : Bastien te fait la bise. Rien. La bague veut une main. Pas une joue.
BASTIEN : Donc si quelqu'un te fait la bise, t'es foutu.
TOI : On est en France, Bastien. Tout le monde fait la bise.
BASTIEN : T'es foutu.

## Mardi, 8 h, l'entrée de la fac
@ schoolyard_real | hero=a, bastien=b, paulo=gate, ines=c
PAULO : Carte étudiante.
TOI : Paulo, tu me vois tous les jours depuis septembre.
PAULO : Carte étudiante.
NARR : Paulo connaît les 12 000 visages de la fac. Il demande quand même.
NARR : Devant toi, une fille en manteau rouge. Des gants en laine. Inès, nouvelle en musique.
NARR : Elle enlève un gant. Juste un. Elle serre la main d'une vieille dame. Trois secondes. Puis elle remet son gant.
BASTIEN : C'est Mme Lemaire, sa prof de piano. Elle fait ça tous les matins.
TOI : Salut. Moi c'est…
INÈS : Je sais. Le gars au sweat vert. J'ai les mains froides.
NARR : Check du coude. Elle regarde ta bague. Longtemps. Puis elle part très vite.
BASTIEN : Elle t'a regardé la main. C'est bon signe ?
TOI : Personne ne m'a jamais regardé la main.

## Mardi, 10 h, l'amphi de maths
@ amphi_real | hero=a, vidal=board, ines=c
NARR : Amphi de maths. M. Vidal calcule plus vite que sa calculatrice. Et il finit tout par « n'est-ce pas ».
NARR : À la pause, tu lui serres la main.
! label hero calc « Calcul mental »
M. VIDAL : Quelqu'un sait combien font 47 fois 38 ?
TOI : 1 786, n'est-ce pas.
M. VIDAL : … Et la racine carrée de 7 569 ?
TOI : 87, n'est-ce pas. Et votre calculatrice est à l'envers, n'est-ce pas.
NARR : Elle était à l'envers. 300 étudiants se retournent. Dont Inès.
M. VIDAL : Jeune homme, vous voulez mon poste ?
TOI : Non merci, n'est-ce pas.

## Mardi, 12 h, le resto U
@ cafeteria_real | hero=a, bastien=b
TOI : Mamie a fermé à 14 h hier. Elle a toujours fermé à 22 h.
BASTIEN : Elle est fatiguée ?
TOI : Elle doit 15 000 euros. À 6 euros la crêpe, ça fait 2 500 crêpes. Elle en vend 30 par jour. Il lui faut 83 jours, n'est-ce pas.
BASTIEN : Et il lui en reste ?
TOI : 17.
BASTIEN : Regarde. « Le Grand Talent ». En direct à la télé. Finale samedi, 20 h. 50 000 euros.
TOI : Avec un talent copié ? C'est de la triche.
BASTIEN : C'est de la poignée de main.
NARR : Casting demain matin. Il te faut le bon talent. Et la bonne main.

## Mardi, 17 h, le piano de la gare
@ station_real | hero=a, gus=piano, bastien=b, ines=c
NARR : À la gare, Monsieur Gus joue du piano depuis vingt ans. Il fredonne en même temps. Fort.
TOI : Monsieur, je peux vous serrer la main ?
MONSIEUR GUS : Tant que tu ne me demandes pas d'argent, petit.
! label hero piano « Pianiste de gare »
NARR : Tes doigts partent tout seuls. Et tu fredonnes. Faux. Comme lui.
BASTIEN : Attends, je lance la vidéo.
NARR : Au premier morceau, trois voyageurs s'arrêtent. Au deuxième, quarante. Au troisième, le train pour Lyon part vide.
MONSIEUR GUS : Il joue comme moi. Mais en plus jeune.
NARR : Dans la foule, Inès ne filme pas. Elle fixe tes mains. Et elle remet son gant.
BASTIEN : 300 000 vues ! « Le gars au sweat vert joue comme un dieu » ! J'ai 41 000 abonnés !

## Mardi, 19 h 02, retour en cuisine
@ resto_kitchen_real | hero=a, marco=b
CHEF MARCO : Brigade ! Regardez bien le petit. Il a mon tablier.
NARR : Sauf que depuis hier, tu as serré trois mains. Le chef est parti depuis longtemps.
NARR : Tu prends un oignon. Tu fredonnes. Le premier oignon finit au plafond.
CHEF MARCO : Pourquoi tu chantes ?
NARR : Le deuxième, dans la soupe de la table 4. Le troisième, dans le tablier de Marco.
CHEF MARCO : SERVICE !
TOI : Je… je peux vous jouer un petit air ?
CHEF MARCO : Retourne à la plonge.

## Mercredi, 9 h, le casting
@ tv_stage_real | hero=a, nathalie=host, zephyr=jury
NARR : Mercredi, casting du Grand Talent. Tu as encore le piano. Pour 8 heures.
NARR : À l'entrée, le vigile du studio te tend la main. Réflexe. Tu la serres.
! label hero eye « Vigile : mémoire des visages »
TOI : Non, non, non, non.
NATHALIE : Candidat suivant ! C'est quoi, ton talent ?
TOI : Euh… Madame au troisième rang, vous étiez à la boulangerie de la gare le 2 mars.
TOI : Monsieur, au fond, vous avez perdu votre parapluie dans le bus 12.
NARR : Il l'a perdu dans le bus 12. Les 400 personnes du public applaudissent.
LE GRAND ZÉPHYR : Abracadabra. Qualifié.
TOI : Carte étudiante.
NATHALIE : Pardon ?
TOI : Rien. C'est une manie.

## Mercredi, 11 h, la place devant la fac
@ schoolyard_real | hero=a, journaliste=b, bastien=c
NARR : 11 h. Une équipe de télé locale t'attend devant la fac. Avec un micro. Et une main tendue.
LA JOURNALISTE : Bonjour ! Le pianiste de la gare, c'est vous ?
NARR : Si tu ne la serres pas, tu passes pour un malpoli devant 80 000 téléspectateurs. Tu la serres.
! label hero mic « Journaliste »
TOI : Bonjour ! Le pianiste de la gare, c'est vous ?
LA JOURNALISTE : Non, c'est vous.
TOI : Et qu'est-ce que ça fait d'être vous ? Racontez-nous. On vous écoute.
LA JOURNALISTE : Il… il m'interviewe.
BASTIEN : Attends, je lance la vidéo.
TOI : Merci à vous. À vous les studios.
NARR : Le reportage passe au journal de 13 h.
LA JOURNALISTE : « Le jeune homme qui interviewe les journalistes. » Merci à vous. À vous les studios.
TOI : À vous les studios.

## Mercredi, 14 h, le couloir de la fac
@ hallway_real | hero=hall_a, ines=hall_b, etudiant=c
UN ÉTUDIANT : C'est le gars du piano ! Serre-moi la main !
NARR : Tout le monde veut te serrer la main. Et chaque main efface la précédente.
NARR : Alors tu fuis. Check du coude. Salut militaire. Bonjour avec le pied.
INÈS : Salut, sweat vert. Tu joues comme Monsieur Gus. Même le fredonnement.
TOI : C'est un style.
INÈS : C'est son style.
TOI : Tu veux… on se serre la main ? Comme des gens normaux ?
INÈS : J'ai les mains froides.
NARR : Elle te tend son coude. La seule main que tu voudrais serrer, c'est la sienne. Et c'est la seule qu'on ne te tend jamais.
UN ÉTUDIANT : Moi aussi, j'ai les mains froides ! Serre-moi le coude !
TOI : Non.

## Mercredi, 20 h, la crêperie
@ crepe_real | hero=a, mamie=counter, facteur=table
MAMIE : Deux clients. Et l'un des deux, c'est le facteur.
LE FACTEUR : Recommandé. Signez ici.
MAMIE : Une crêpe, ça se mérite.
NARR : Tu prends la poêle. Saut de l'ange. Double tour. Pile au centre.
MAMIE : Tu vois. Ça, personne ne pourra te le copier.
TOI : Mamie. Toi, tu t'en es servie, de la bague ?
MAMIE : Une semaine danseuse. Une semaine couturière. Une semaine pilote d'avion, en 1968. J'ai eu très peur.
MAMIE : Et puis j'ai arrêté. Ce que je sais vraiment faire, je l'ai appris toute seule. Les crêpes. Et toi.
TOI : Moi ?
MAMIE : T'élever, mon grand. Aucune bague ne copie ça.
NARR : Elle pousse la lettre un peu plus loin sous le pot de sucre.

## Mercredi, 22 h, le frigo de Bastien
@ kitchen_real | hero=a, bastien=b
BASTIEN : Le plan. « MAINS À SERRER ». Pilote de chasse. Champion d'échecs. Chirurgien. Sacha Mendy, jeudi, au stade.
TOI : Et t'as écrit Beyoncé.
BASTIEN : On sait jamais. Une main par jour, une vidéo par jour. Dans une semaine, on est millionnaires !
NARR : Il te serre la main pour fêter ça.
! label hero mouth « Roter l'alphabet »
BASTIEN : Oh non. Pardon.
TOI : Pardon.
NARR : Tu l'as roté. En entier.

## Jeudi, 10 h, le stade
@ stadium_real | hero=a, sacha=b, bastien=c
NARR : Au stade, Sacha Mendy, l'attaquant du club, signe des autographes.
TOI : Monsieur Mendy, je peux vous serrer la main ?
SACHA : Avec plaisir, frère.
! label hero ball « Attaquant pro »
NARR : Talent copié : attaquant pro. Et sa célébration : l'avion.
BASTIEN : Cet après-midi, match de la fac contre les ingénieurs. Tu joues.
TOI : Moi ? On me choisit après le sac de ballons.
SACHA : Plus maintenant, frère.

## Jeudi, 15 h, le match
@ stadium_real | hero=a, gardien=goal, bastien=c
NARR : Quarante secondes. But. Du milieu de terrain. Tu fais l'avion. Jusqu'au parking.
BASTIEN : Deuxième ! Troisième ! Attends, je lance la vidéo !
NARR : Au septième but, le gardien vient te voir.
LE GARDIEN : Tu me signes mon gant ?
BASTIEN : Deux millions de vues ! Deux millions !
NARR : Le talent de Sacha te fait marquer. Sa manie te fait courir. Partout.
NARR : Le soir, en cours de rattrapage, M. Vidal te pose une question. Tu te lèves. Et tu fais l'avion jusqu'au tableau.
M. VIDAL : C'est une réponse, ça, n'est-ce pas ?

## Jeudi, 20 h, le piano de la gare
@ station_real | hero=a, ines=piano
NARR : Jeudi soir. Quelqu'un joue au piano de la gare. Mieux que Gus. Avec des gants. Inès.
INÈS : Tu t'assois ? On joue à quatre mains.
TOI : Ce soir, je sais seulement faire l'avion.
INÈS : Alors trois notes. Juste trois. Do, mi, sol.
NARR : Tu les joues avec un doigt. Mal.
INÈS : Tu sais ce que ça fait, de savoir faire un truc qu'on n'a jamais appris ?
TOI : C'est cool ?
INÈS : Non. On se sent voleur.
NARR : Do, mi, sol. Tu les rates encore. Elle ne se moque pas. Elle attend.
INÈS : Mon train. Salut, sweat vert.
NARR : Check du coude. Plus doux que d'habitude.

## Vendredi, 8 h, la crêperie
@ crepe_real | hero=a, mamie=counter, bastien=b
NARR : Vendredi, 8 h. Tu passes avant la fac. La crêperie est fermée. Mamie est assise, toute seule, devant la photo de Rose.
TOI : Mamie, c'est qui, Rose ?
MAMIE : Ma meilleure amie. Pendant vingt ans. Et puis une dispute idiote. Soixante ans de silence.
TOI : Tu lui as donné l'autre bague ?
MAMIE : Le jour de ses vingt ans. Avant la dispute. On ne reprend pas un cadeau.
NARR : Elle décroche la vieille poêle du mur. La toute première de la crêperie. 1971.
MAMIE : Tiens. Pour demain. Ça porte bonheur. Plus que les bagues.
BASTIEN : On peut serrer la main de la poêle ?
MAMIE : Une crêpe, ça se mérite, Bastien.

## Vendredi, 11 h, le bus 12
@ bus_real | hero=aisle_b, dame=seat_l, etudiant=seat_r, mamiebus=c
UNE DAME : C'est le gars de l'avion ! Vous pouvez signer mon ticket ? C'est pour mon petit-fils.
UN ÉTUDIANT : Fais l'avion ! Fais l'avion !
NARR : Sauf que Sacha a expiré à 10 h. Tu n'as plus rien. Tu es redevenu toi.
LA MAMIE DU BUS : Serrez-moi la main, jeune homme. Ça porte bonheur.
! label hero yarn « Tricot »
NARR : Au terminus, tu as tricoté une écharpe verte d'un mètre vingt. Assortie au sweat.
TOI : Vous avez bien mangé, monsieur ? Vous êtes tout pâle.
BASTIEN : « Le gars de l'avion tricote dans le bus » : quatre millions de vues. Ta meilleure vidéo. Avec ton pire talent.

## Vendredi, 19 h, les coulisses de la demi-finale
@ tv_backstage_real | hero=a, lucas=b
NARR : Demi-finale en direct. Ton talent du moment : le tricot. Il en faut un autre. Vite.
NARR : Dans les coulisses, Lucas, 22 ans, s'échauffe avec cinq massues. Il siffle avant chaque lancer.
LUCAS : Ça fait dix ans que je prépare ce numéro. Bonne chance, mec.
NARR : Il te tend la main. Tu sais ce qui va se passer. Tu la serres quand même.
! label hero club « Jongleur (Lucas) »
LUCAS : Tu siffles, toi aussi, avant de monter sur scène ?
TOI : Euh… depuis trois secondes.

## Vendredi, 20 h, la demi-finale
@ tv_stage_real | hero=a, nathalie=host, zephyr=jury
NARR : Tu passes juste avant lui. Cinq massues. Six. Sept. En sifflant.
NATHALIE : C'est… c'est le numéro de Lucas !
LE GRAND ZÉPHYR : Abracadabra. Mais en mieux. Toi, finale. Lucas, éliminé.
NARR : Dans le public, une fille en manteau rouge ne tape pas dans ses mains. Inès.
LE GRAND ZÉPHYR : Et pourquoi tu siffles, petit ?
TOI : C'est… c'est une manie de famille.

## Vendredi, 21 h, le couloir du studio
@ tv_backstage_real | lucas=a, merelucas=b, hero=c, ines=d
LUCAS : Dix ans, maman. Tous les jours. Et un gars me bat avec mon propre numéro.
LA MÈRE DE LUCAS : Tu recommenceras l'an prochain, mon chéri.
LUCAS : Je recommence tous les ans.
NARR : Il ne t'en veut pas. Il ne sait pas. Il répare une massue cassée avec du scotch. Comme tous les soirs.
INÈS : Tu as copié dix ans en trois secondes.
TOI : Je voulais juste sauver la crêperie.
INÈS : Je sais. Moi aussi, je sais ce que c'est.
NARR : Elle enlève un gant. Puis elle le remet. Et elle s'en va.

## Vendredi, 23 h, la coloc
@ teen_bedroom_real | hero=room_mid, bastien=b
BASTIEN : 900 000 abonnés. Demain, dans la loge, tu serres la main du Grand Zéphyr. Magie. Tu gagnes. Fin.
NARR : Ton téléphone vibre. Mamie.
MAMIE : Ne t'inquiète pas pour la crêperie. Je regarderai l'émission. Tu es beau à la télé.
TOI : Mamie, et les 15 000 euros ?
MAMIE : Une crêpe, ça se mérite. Dors.
NARR : Sur ton bureau : la bague. Et la vieille poêle de Mamie. Tu sais laquelle des deux est à toi.
BASTIEN : Tu regardes la poêle, là. Pourquoi tu regardes la poêle ?

## Samedi, 14 h, le piano de la gare
@ station_real | hero=a, gus=piano
NARR : Samedi, 14 h. Six heures avant la finale. Tu n'as aucun talent. Et tu ne veux plus en copier.
TOI : Monsieur Gus. Vous pouvez m'apprendre trois notes ? Pour de vrai. Sans serrer la main.
MONSIEUR GUS : Pour de vrai ? Ça prend du temps, pour de vrai.
TOI : J'ai six heures.
MONSIEUR GUS : Do. Mi. Sol. Le pouce, le majeur, le petit doigt.
NARR : Première fois : tu tapes le pupitre. Dixième fois : do, mi… si. Cinquantième fois : do, mi, sol. Presque.
NARR : Deux heures plus tard, les trois notes sortent. Propres. Lentes. Les tiennes.
MONSIEUR GUS : Voilà. Ça, personne ne pourra te le copier.
TOI : C'est ce que dit ma mamie.
MONSIEUR GUS : Ta mamie, elle a raison. Et toi, tu fredonnes faux.
TOI : Ça, c'était votre manie !
MONSIEUR GUS : Non, petit. Ça, c'est toi.

## Samedi, 19 h 50, la loge
@ tv_backstage_real | hero=a, zephyr=b, bastien=c
LE GRAND ZÉPHYR : Abracadabra. Bonne chance, petit.
NARR : Il te tend la main. La bague brille.
NARR : Tu mets tes mains dans tes poches.
TOI : Merci, monsieur. Je vais me débrouiller.
LE GRAND ZÉPHYR : Abracadabra… ?
BASTIEN : Non. Non, non, non !
NARR : Bastien se tape la tête contre le mur. Doucement. Trois fois.

## Samedi, 20 h 30, la finale
@ tv_stage_real | hero=a, nathalie=host, zephyr=jury
NATHALIE : Trois millions de téléspectateurs ! Notre dernier finaliste. C'est quoi, ton talent ?
NARR : Tu sors de ton sac la vieille poêle de Mamie. Un réchaud. Une bouteille de pâte. Le public rit.
TOI : Cette semaine, j'ai menti. Le piano, c'était Monsieur Gus. Le foot, c'était Sacha Mendy.
TOI : Et hier, le jonglage… c'était Lucas. Son numéro. Ses dix ans.
NARR : Trois millions de personnes. En silence.
TOI : Moi, je sais faire une seule chose. C'est ma mamie qui me l'a apprise. À cinq ans.
NARR : Saut de l'ange. Double tour. La crêpe monte jusqu'aux projecteurs. Pile au centre.
NATHALIE : Encore !
NARR : Une. Deux. Dix. Le public tape dans ses mains, en rythme.
TOI : La crêperie de ma mamie s'appelle Chez Odette. Elle va fermer. Si vous passez, dites-lui que c'est moi qui vous envoie.
TOI : Et ma place en finale, je la rends à Lucas.

## Samedi, 21 h, le résultat
@ tv_stage_real | lucas=a, hero=b, nathalie=host, zephyr=jury
NARR : Lucas revient. Avec ses massues. Et son scotch.
NARR : Il siffle. Sept massues. Huit. Toi, tu n'avais jamais réussi la huitième.
NATHALIE : Le gagnant du Grand Talent… Lucas !
LUCAS : Toi, t'es complètement fou.
LE GRAND ZÉPHYR : Abracadabra. Il est fou. Mais j'achète une crêpe.
NARR : Tu ne gagnes pas les 50 000 euros. Dans le public, une fille en manteau rouge applaudit. Sans ses gants.
BASTIEN : Tu viens de rendre 50 000 euros en direct. Devant trois millions de personnes.
TOI : Oui.
BASTIEN : C'est la meilleure vidéo de ma vie.

## Dimanche, 8 h, devant la crêperie
@ crepe_real | hero=a, mamie=counter, gus=c, sacha=d, paulo=far
MAMIE : Mon grand. Il y a du monde dehors.
NARR : 600 personnes. La file fait le tour du pâté de maisons. Monsieur Gus. Sacha, en casquette. Lucas et sa mère. Et Paulo.
PAULO : Carte étudiante.
TOI : Paulo… tu viens de faire une blague ?
PAULO : Une crêpe au sucre.
MAMIE : Une crêpe, ça se mérite.
NARR : Monsieur Gus fredonne dans la file. Sacha fait l'avion pour les enfants. Lucas jongle avec des crêpes.
NARR : À midi : 1 400 crêpes. Le soir, la vidéo de la file : 6 millions de vues. En deux semaines, les 15 000 euros sont payés.
NARR : Mamie sort la lettre de sous le pot de sucre. Et elle en fait une crêpe. Enfin, elle la jette dans la poêle.
MAMIE : Paperasse.

## Dimanche, 18 h, la crêperie
@ crepe_real | hero=a, ines=b, rose=c, mamie=counter
NARR : La dernière cliente entre. Inès. Avec une vieille dame au bras.
MAMIE : … Rose ?
ROSE : Odette.
NARR : La fille de la photo. Soixante ans plus tard. Elles s'étaient fâchées pour un garçon qui ne savait même pas danser.
INÈS : Mamie Rose m'a donné l'autre bague. Il y a deux ans.
NARR : Elle enlève son gant. Une bague en argent. La même que la tienne.
INÈS : Je sais pas jouer du piano. Je serre la main de Mme Lemaire tous les matins. Les gants, le coude… J'avais peur que nos bagues s'éteignent.
TOI : Pourquoi tu me le dis maintenant ?
INÈS : Parce que toi, tu as rendu ta place. Moi, je sais rien faire.
TOI : Moi, je sais faire les crêpes.
INÈS : Alors apprends-moi.
NARR : Elle te tend la main. Sa vraie main. Si tu la serres, les deux bagues s'éteignent. Pour toujours.
NARR : Tu la serres.
! label hero off
NARR : Un petit éclair. Les bagues deviennent grises. Et elle ne lâche pas ta main.

## Dimanche, 18 h 30, la première crêpe
@ crepe_real | hero=a, ines=b, mamie=counter, rose=c, facteur=table, bastien=d
NARR : Elle porte une écharpe verte d'un mètre vingt. Bastien l'a vendue aux enchères. Elle l'a achetée.
INÈS : Saut de l'ange ?
TOI : Double tour.
NARR : La crêpe monte. Elle tourne. Elle retombe… sur la tête du facteur.
LE FACTEUR : Recommandé. Signez ici.
TOI : Sans la bague, je sais même plus son adresse.
LE FACTEUR : 14 rue des Lilas. Deuxième étage.
ROSE : Odette, tu me dois toujours trois francs. Pour la crêpe de 1965.
MAMIE : Une crêpe, ça se mérite.
BASTIEN : Attends, je lance la vidéo.
NARR : Il n'avait pas appuyé.
INÈS : Do, mi, sol ?
TOI : Do, mi, sol.
NARR : Vous fredonnez. Faux. Tous les deux.
