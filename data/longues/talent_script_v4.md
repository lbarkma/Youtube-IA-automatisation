# Et si tu pouvais COPIER n'importe quel TALENT en serrant une main ?

Script v4 (14/12, chutes plus folles, rappels surprise à la télé, secret d'Inès ; étiquette « talent copié » à chaque poignée de main ; réécrit après relecture complète de TOI « Comprendre toutes les langues ») :
le narrateur raconte en « tu », les persos ne disent que la réplique qui fait rire ; le pouvoir n'est jamais expliqué,
on le comprend en le voyant marcher (une main serrée = son talent ET sa manie, jusqu'à la main suivante ; la bise ne compte pas) ;
enjeux légers (aucune dette, aucun méchant), escalade par le public ; 3 indices cachés (créneau, SERVICE, carte étudiante)
rappelés dans la révélation : Mamie a le même pouvoir depuis ses 19 ans. Boucle : la crêpe sur la casquette du facteur.
Contrôle automatique : `python3 scripts/longue_script.py check talent_script_v3.md`.

```json
{"cast": {
  "TOI": {"role": "hero", "hero": true, "age": 19, "voice": "main",
          "look": {"top": "hoodie", "color": "#2f9a4a", "pants": "#2a2f45", "hair": "short", "hairColor": "#3a2416", "tall": 1.28, "strings": "#e8f4e8"}},
  "MAMIE": {"role": "mamie", "age": 78, "voice": "V",
            "look": {"top": "cardigan", "color": "#c8604a", "inner": "#f4ece0", "pants": "#4a4a52", "hair": "bun", "hairColor": "#e8e8ee", "girl": true, "tall": 1.16, "wrinkles": true, "stoop": 8, "acc": ["glasses"]}},
  "BASTIEN": {"role": "bastien", "age": 19, "voice": "G",
              "look": {"top": "hoodie", "color": "#f2a72e", "pants": "#3a5a9a", "hair": "spiky", "hairColor": "#1a1410", "tall": 1.3, "acc": ["cap"], "accColor": "#1a1a22"}},
  "INÈS": {"role": "ines", "age": 20, "voice": "F",
           "look": {"top": "jacket", "color": "#d23a3a", "pants": "#2a2f45", "hair": "ponytail", "hairColor": "#2a1a12", "girl": true, "tall": 1.24}},
  "LE FACTEUR": {"role": "facteur", "age": 45, "voice": "H",
                 "look": {"top": "jacket", "color": "#2a5ab0", "pants": "#2a3a6a", "hair": "short", "hairColor": "#5a3a22", "tall": 1.27, "acc": ["cap"], "accColor": "#f2c12e"}},
  "LE CHAUFFEUR": {"role": "chauffeur", "age": 50, "voice": "H",
                   "look": {"top": "shirt", "color": "#8ab0d8", "pants": "#2a2f45", "hair": "bald", "tall": 1.28, "mustache": "#3a2a22"}},
  "UNE DAME": {"role": "dame", "age": 50, "voice": "FA", "look": {"top": "cardigan", "color": "#6a8a4a", "pants": "#3a3a4a", "hair": "bun", "hairColor": "#8a5a3a", "girl": true, "tall": 1.22}},
  "PAULO": {"role": "paulo", "age": 45, "voice": "H",
            "look": {"top": "jacket", "color": "#1a1a22", "pants": "#1a1a22", "hair": "bald", "tall": 1.34, "beard": "rgba(40,30,30,0.7)"}},
  "M. VIDAL": {"role": "vidal", "age": 60, "voice": "H",
               "look": {"top": "shirt", "color": "#c8d8e8", "pants": "#4a4a52", "hair": "short", "hairColor": "#c8c8ce", "tall": 1.24, "acc": ["glasses"], "wrinkles": true}},
  "CHEF MARCO": {"role": "marco", "age": 50, "voice": "H",
                 "look": {"top": "shirt", "color": "#f4f4f4", "pants": "#2a2a2a", "hair": "short", "hairColor": "#3a3a3a", "tall": 1.3, "mustache": "#2a2a2a"}},
  "MONSIEUR GUS": {"role": "gus", "age": 70, "voice": "t4fHUMAMZxaaV2inHOnb",
                   "look": {"top": "jacket", "color": "#6a4a2a", "pants": "#3a3a4a", "hair": "short", "hairColor": "#e8e8ee", "tall": 1.2, "wrinkles": true, "acc": ["cap"], "accColor": "#3a2a1a"}},
  "LE PICKPOCKET": {"role": "pickpocket", "age": 35, "voice": "G",
                    "look": {"top": "jacket", "color": "#3a3a4a", "pants": "#2a2a2a", "hair": "short", "hairColor": "#1a1410", "tall": 1.26, "acc": ["stubble"]}},
  "MALIK": {"role": "malik", "age": 21, "voice": "G",
            "look": {"top": "shirt", "color": "#e04a2e", "pants": "#1a1a22", "hair": "short", "hairColor": "#141018", "tall": 1.45, "skin": "brown"}},
  "L'ARBITRE": {"role": "arbitre", "age": 40, "voice": "H",
                "look": {"top": "shirt", "color": "#1a1a22", "pants": "#1a1a22", "hair": "bald", "tall": 1.28}},
  "LA MAMIE DU BUS": {"role": "mamiebus", "age": 80, "voice": "V", "look": {"top": "cardigan", "color": "#a85aa0", "pants": "#4a4a52", "hair": "bun", "hairColor": "#d8d8de", "girl": true, "tall": 1.12, "wrinkles": true, "stoop": 10, "acc": ["glasses"]}},
  "MONSIEUR ROGER": {"role": "roger", "age": 75, "voice": "V",
                     "look": {"top": "shirt", "color": "#e8d8a0", "pants": "#6a5a3a", "hair": "bald", "tall": 1.18, "wrinkles": true, "acc": ["cap"], "accColor": "#f4f4f4"}},
  "LE FORAIN": {"role": "forain", "age": 45, "voice": "H",
                "look": {"top": "jacket", "color": "#6a2a8a", "pants": "#2a2a2a", "hair": "slick", "hairColor": "#141018", "tall": 1.28, "mustache": "#141018"}},
  "LÉA": {"role": "lea", "age": 20, "voice": "F", "look": {"top": "cardigan", "color": "#4a7ab0", "pants": "#2a2f45", "hair": "bob", "hairColor": "#c8902a", "girl": true, "tall": 1.22, "acc": ["glasses"]}},
  "NATHALIE": {"role": "nathalie", "age": 40, "voice": "FA",
               "look": {"top": "dress", "color": "#e8b02e", "pants": "#e8b02e", "hair": "bob", "hairColor": "#e8c060", "girl": true, "tall": 1.27, "earrings": true}},
  "LE CHAMPION": {"role": "champion", "age": 30, "voice": "G",
                  "look": {"top": "shirt", "color": "#f4f4f4", "pants": "#2a2f45", "hair": "short", "hairColor": "#6a4a2a", "tall": 1.27, "acc": ["glasses"]}},
  "LE MAIRE": {"role": "maire", "age": 58, "voice": "H",
               "look": {"top": "jacket", "color": "#2a2f45", "pants": "#2a2f45", "hair": "short", "hairColor": "#a8a8ae", "tall": 1.27, "wrinkles": true}},
  "LA PROF": {"role": "prof", "age": 50, "voice": "FA",
              "look": {"top": "cardigan", "color": "#8a5a9a", "pants": "#3a3a4a", "hair": "bob", "hairColor": "#6a4a2a", "girl": true, "tall": 1.22, "acc": ["glasses"]}},
  "LA CHAMPIONNE": {"role": "championne", "age": 45, "voice": "FA",
                    "look": {"top": "shirt", "color": "#f4f4f4", "pants": "#2a2a2a", "hair": "bun", "hairColor": "#3a2416", "girl": true, "tall": 1.24}}
 },
 "power": ["serre", "main", "talent", "copié", "copier", "trois secondes"],
 "seeds": ["créneau", "service", "carte étudiante"],
 "show": {"poêle|crêpe": "pan", "lettre|recommandé": "letter", "vues|abonnés|vidéo|en direct": "phone"},
 "do": {"(te|lui|la|leur) (la |lui )?serres? la main|te serre la main|te tend la main|serre la main": "handshake"},
 "music_style": "light_toi"
}
```

---

## La crêperie, lundi matin
@ crepe_real | hero=a, facteur=b, mamie=counter
NARR : Et si tu pouvais copier n'importe quel talent en serrant une main ? Lundi, 8 h. Le facteur te serre la main pour te donner une lettre.
! label hero letter « Facteur »
NARR : Trois secondes plus tard, tu connais par cœur l'adresse de tout le quartier. Hier soir, tu t'es trompé d'étage dans ton propre immeuble.
LE FACTEUR : Recommandé. Signez ici.
NARR : Tu signes. Et sans réfléchir, tu ajoutes :
TOI : Madame Pons, 14 rue des Lilas. Deuxième à gauche. Attention au chien.
LE FACTEUR : Le chien s'appelle Biscotte. Comment tu sais ça ?
NARR : Derrière le comptoir, ta grand-mère, Mamie Odette, retourne une crêpe sans la regarder.
MAMIE : Depuis quand tu sais où habitent les gens, toi ?
TOI : Depuis la poignée de main ? Je crois.

## La crêpe
@ crepe_real | hero=a, mamie=counter, facteur=b
NARR : Toi, tu as 19 ans, un sweat vert, et un seul talent : les crêpes. Mamie t'a appris à cinq ans. Le saut de l'ange, double tour.
MAMIE : Une crêpe, ça se mérite.
NARR : Elle te tend la poêle. Tu lances. La crêpe monte, tourne deux fois, et retombe à plat sur la casquette du facteur.
NARR : Le facteur ne bouge pas. Il soulève sa casquette. La crêpe reste dessus.
LE FACTEUR : Recommandé. Signez ici.
TOI : Recommandé. Signez ici.
NARR : Tu l'as dit en même temps que lui. Avec sa voix. Mamie te regarde par-dessus ses lunettes.
MAMIE : Ça, mon grand, ça va te coller toute la journée.
NARR : Puis elle accroche une pancarte sur la vitrine. « Fermeture définitive dimanche. »
MAMIE : Je prends ma retraite. Sauf si tu me prouves que tu as un talent à toi. Un vrai.
TOI : J'ai les crêpes.
MAMIE : Les crêpes, c'est le mien. Je te l'ai prêté.

## Le bus 12
@ bus_real | hero=aisle_b, chauffeur=seat_l, dame=seat_r
NARR : 8 h 20, bus 12. Le chauffeur te rend la monnaie et te serre la main. Comme à ta grand-mère, tous les matins.
! label hero star « Chauffeur de bus »
NARR : Trois secondes. Les adresses du quartier : envolées. À la place, tu sais faire un créneau avec un bus de douze mètres.
LE CHAUFFEUR : On avance au fond, s'il vous plaît !
TOI : On avance au fond, s'il vous plaît !
NARR : Avec sa voix. En plus fort. Tout le bus avance au fond. Même ceux qui y étaient déjà. Même la fille en veste rouge qui dessinait au fond.
NARR : Une dame se retrouve collée contre la vitre arrière, son sac sur la tête.
UNE DAME : Mais il est où, le fond ?!

## L'entrée de la fac
@ schoolyard_real | hero=a, paulo=gate, bastien=b
NARR : Devant la fac, Paulo, le gardien. 12 000 étudiants passent devant lui chaque jour. Il retient chaque visage. Il demande quand même.
PAULO : Carte étudiante.
NARR : Il te serre la main en vérifiant ta carte. Le créneau : envolé. Maintenant, tu reconnais tout le monde. Même de dos.
! label hero eye « Physionomiste »
NARR : Ton coloc Bastien arrive en courant. Capuche sur la tête, lunettes de soleil, écharpe jusqu'au nez.
BASTIEN : C'est pas moi. Je suis malade aujourd'hui.
TOI : Carte étudiante, Bastien.
NARR : Avec la voix de Paulo. Paulo se tourne très lentement.
PAULO : Il a raison. Carte étudiante, Bastien.

## L'amphi de maths
@ amphi_real | hero=a, vidal=board, bastien=b
NARR : Amphi de maths. M. Vidal calcule de tête plus vite que sa calculatrice. Et il finit chaque phrase par « n'est-ce pas ».
NARR : Il rend les copies. En te rendant la tienne, il te serre la main pour te consoler de ton 4 sur 20.
! label hero calc « Calcul mental »
NARR : Trois secondes. Tu lèves les yeux vers le tableau. Tu vois l'erreur. En haut à droite. Comme si elle clignotait.
TOI : Monsieur, c'est deux pi. Pas pi, n'est-ce pas.
NARR : 300 étudiants se retournent. M. Vidal recule, regarde le tableau, regarde sa craie.
M. VIDAL : Vingt-deux ans que je fais ce calcul faux. Personne n'avait rien dit, n'est-ce pas.
NARR : Au dernier rang, un crayon gratte très vite sur un carnet. M. Vidal reprend ta copie, barre le 4 et écrit 5.
M. VIDAL : Je ne peux pas faire plus. C'est déjà corrigé, n'est-ce pas.

## La coloc, le soir
@ kitchen_real | hero=a, bastien=b
NARR : Le soir, tu racontes tout à Bastien. Il t'écoute très sérieusement. Puis il sort son téléphone.
BASTIEN : Attends, je lance la vidéo.
NARR : Bastien a une chaîne. 212 abonnés. Son talent : roter l'alphabet. D'une traite. Il s'entraîne depuis le collège.
NARR : Il te tend la main. Tu hésites. Tu la serres. Les maths : envolées.
! label hero mouth « Roter l'alphabet »
TOI : A, B, C, D…
NARR : Tu vas jusqu'à Z. Bastien coupe la vidéo, les larmes aux yeux.
BASTIEN : Quatre ans d'entraînement. Toi, trois secondes.
NARR : Il réfléchit. Puis il te fait la bise, pour voir. Rien ne se passe. Tu sais toujours seulement roter.
BASTIEN : La bise, ça marche pas. On est en France, mec. T'es foutu.

## La cuisine du chef Marco
@ resto_kitchen_real | hero=a, marco=b
NARR : Ton petit boulot du soir : la plonge, chez le chef Marco. Marco crie « SERVICE ! » environ 400 fois par soir.
NARR : Ce soir, son commis est malade. Il te serre la main et te traîne jusqu'aux fourneaux.
! label hero chef « Chef cuisinier »
CHEF MARCO : Tu coupes les oignons. Et tu pleures en silence.
NARR : Trois secondes. Un oignon en quatre coups de couteau. Six poêles en l'air. Les crevettes retombent dans l'ordre.
TOI : SERVICE !
CHEF MARCO : Hé ! C'est mon cri, ça.
NARR : À 22 h, pour la première fois en vingt ans, Marco s'assoit dans sa propre salle et goûte sa propre cuisine.
CHEF MARCO : Hmm. C'est trop salé.
NARR : C'est sa recette. Au grain de sel près.

## Le resto U
@ cafeteria_real | hero=a, ines=b, bastien=c
NARR : Mardi midi, au resto U, tu glisses sur une flaque de sauce tomate. Plateau en l'air.
NARR : Une fille te tend la main pour t'aider à te relever. Veste rouge, carnet de croquis sous le bras. Inès, deuxième année d'arts.
! label hero brush « Dessin »
INÈS : Ça va ? Tu t'es fait mal ?
NARR : Trois secondes. La cuisine : envolée. Tu prends son carnet, son crayon, et en dix secondes, tu dessines son portrait.
NARR : Elle regarde le dessin. Elle te regarde. Elle reprend son carnet très vite. Un carnet avec un petit autocollant vert sur la couverture.
INÈS : Tu dessines exactement comme moi.
TOI : C'est un hasard.
INÈS : Tu as même dessiné la tache d'encre sur mon pouce.
NARR : À la table d'à côté, Bastien chuchote :
BASTIEN : Attends, je lance la vidéo.

## Le piano de la gare
@ station_real | hero=a, gus=piano, bastien=b
NARR : Le soir, gare centrale. Un piano en libre-service. Monsieur Gus y joue tous les jours. Toujours les trois mêmes notes : do, mi, sol.
NARR : Puis, quand plus personne n'écoute, il joue du Chopin. Les yeux fermés.
NARR : Tu lui serres la main en lui donnant une pièce. Le dessin : envolé.
! label hero piano « Pianiste de gare »
NARR : Tu t'assois. Tu joues. Les voyageurs s'arrêtent. Une dame rate son train exprès. Un pigeon se pose sur le piano.
MONSIEUR GUS : Pas trop bien, petit. C'est mon coin.
NARR : Bastien poste la vidéo. Le lendemain matin : 300 000 vues. Bastien n'avait jamais dépassé 400.
BASTIEN : Mec. Ma mère m'a appelé. Elle m'appelle jamais.

## Le bus de nuit
@ bus_real | hero=aisle_b, pickpocket=seat_r, dame=seat_l
NARR : Dans le bus de nuit, un homme te bouscule. Il te serre la main pour s'excuser. Très poliment.
! label hero star « Pickpocket »
NARR : Trois secondes. Tu mets la main dans ta poche. Il y a quatre portefeuilles.
NARR : Le piano : envolé. Tu as copié le talent d'un pickpocket. Et tes doigts bougent tout seuls.
NARR : Tu rends un portefeuille à la dame d'à côté. Un au chauffeur. Le troisième au pickpocket. Il ne s'était rendu compte de rien.
LE PICKPOCKET : Ah, merci. C'est à moi, ça ?
NARR : Le quatrième, c'est le tien. Il te l'avait pris en te serrant la main.
TOI : Et rendez-moi mes dix euros.
NARR : Il te les rend. Avec une poignée de main. Tu vérifies tes poches. Encore quatre portefeuilles.
LE PICKPOCKET : Bon. On recommence ?

## Le parking à vélos
@ schoolyard_real | hero=a, maire=b, bastien=c
NARR : Mercredi matin, le maire inaugure le nouveau parking à vélos de la fac. Il serre 200 mains. Dont la tienne.
! label hero mic « Discours »
NARR : Trois secondes. Tu sais parler douze minutes sans rien dire. Avec les mains qui montent et qui descendent.
LE MAIRE : Ce parking à vélos, c'est l'avenir. Et l'avenir, c'est demain.
TOI : Et demain, c'est l'avenir.
NARR : Le maire s'arrête net. Il te regarde comme on regarde un concurrent.
LE MAIRE : Vous êtes de quel parti, jeune homme ?

## L'oral d'histoire
@ amphi_real | hero=a, prof=board, bastien=b
NARR : À 10 h, oral d'histoire. Sujet : la Révolution française. Tu n'as rien révisé. Mais tu as encore la main du maire.
NARR : Tu parles douze minutes. Tu dis « les Français » quarante fois. Tu ne donnes pas une seule date. À la fin, tu lèves le poing.
LA PROF : Je n'ai rien compris. Mais j'ai envie de voter pour vous. Quinze sur vingt.
BASTIEN : Moi, j'ai eu 3. J'ai donné toutes les dates.

## Le créneau de Mamie
@ crepe_real | hero=a, mamie=counter, bastien=b
NARR : Mercredi, crêperie. Une camionnette de livraison bloque la rue. Le livreur n'arrive pas à se garer.
NARR : Mamie pose sa poêle, prend les clés, et fait un créneau parfait. En une seule fois. Entre deux scooters.
BASTIEN : Votre grand-mère conduit des camions ?
TOI : Elle n'a jamais eu le permis.
NARR : Le livreur lui serre la main pour la remercier. Paulo passe prendre sa crêpe du mercredi. Il serre la main de Mamie. Elle sert Bastien.
MAMIE : Une crêpe, ça se mérite. Carte étudiante ?
BASTIEN : Mais pourquoi tout le monde me dit ça ?
NARR : Sur la vitrine, la pancarte n'a pas bougé. « Fermeture définitive dimanche. » Tu as serré quarante mains cette semaine. Aucun talent n'était à toi.
TOI : Mamie, si je trouve mon talent avant dimanche, tu gardes la crêperie ?
MAMIE : Je la garde pas. Je te la donne.

## Le direct
@ teen_bedroom_real | hero=room_mid, bastien=b
NARR : La vidéo du piano a maintenant 2 millions de vues. En dessous, une seule question, des milliers de fois : « Fake ? »
BASTIEN : Attends, je lance la vidéo. En direct. On va leur prouver.
NARR : 40 000 personnes connectées. Bastien te tend la main pour te donner un talent.
NARR : Tu la serres. Roter l'alphabet. Encore. Devant 40 000 personnes.
BASTIEN : C'est le seul talent que j'ai, mec.
NARR : Tout en haut des commentaires, un message : « Demain, 8 h, devant la fac. Je viens te serrer la main. Inès. »
BASTIEN : Elle a mis un cœur. Mec. Elle a mis un cœur.
TOI : C'est un point.
BASTIEN : C'est un cœur.

## La file d'attente
@ schoolyard_real | hero=a, bastien=b, paulo=gate, ines=c
NARR : Le lendemain, devant la fac, 200 personnes font la queue pour te serrer la main. Paulo a sorti des barrières.
PAULO : Carte étudiante. Carte étudiante. Carte étudiante.
NARR : Une jongleuse : tu jongles. Un beatboxer : tu fais la batterie avec ta bouche. Une fan d'origami : tu plies un dragon.
NARR : Inès est la dernière de la file. Juste devant elle, un mime.
NARR : Tu serres la main du mime. Silence. Plus un son ne sort de ta bouche.
! label hero star « Mime »
INÈS : Samedi soir, il y a un concert à la gare. Tu viens avec moi ?
NARR : Tu ouvres la bouche. Rien. Tu tires une corde invisible. Tu ouvres une porte invisible. Tu tombes à genoux.
INÈS : Je vais prendre ça pour un oui.

## Le terrain de basket
@ stadium_real | hero=hoop, malik=a, bastien=bench
NARR : Jeudi, terrain de basket. Malik, deux mètres cinq, capitaine de l'équipe de la fac, te serre la main avant le match. Pour être sympa.
! label hero basket « Basket »
NARR : Trois secondes. Tu sais dunker. Tu as le talent de Malik. Pas ses deux mètres cinq.
NARR : Premier ballon. Tu cours, tu sautes, tu dunkes. Et tu restes pendu au panier. Tes pieds sont à un mètre du sol.
MALIK : Lâche, je te rattrape !
TOI : Je peux pas. J'ai aussi ta peur du vide.
MALIK : Comment tu sais que j'ai peur du vide ?
NARR : Tout le terrain se tourne vers Malik. Deux mètres cinq. Peur du vide. Bastien filme. 800 000 vues.
MALIK : Bon. Je vais chercher une échelle.

## Le match de futsal
@ gym_real | hero=court, arbitre=a, bastien=stand
NARR : Le soir, match de futsal. L'arbitre est en retard. Il te serre la main en arrivant, pour s'excuser.
! label hero book « Arbitre »
NARR : Trois secondes. Tu connais tout le règlement par cœur. Les 17 lois. Les notes en bas de page.
NARR : Tu vois tout. La main de Bastien. Le maillot tiré. Le gardien qui avance d'un pas. Tu siffles. Tu siffles encore. Tu n'as pas de sifflet.
L'ARBITRE : Et ça, c'était quoi ?
TOI : Faute. Sur moi. Par moi.
NARR : Tu sors un carton jaune imaginaire. Et tu te le donnes.
BASTIEN : Mec. Tu t'es auto-averti.

## La mamie du bus
@ bus_real | hero=aisle_b, mamiebus=seat_l
NARR : Vendredi matin, bus 12. Une vieille dame tricote une écharpe. Tu lui serres la main pour l'aider à s'asseoir.
! label hero yarn « Tricot »
NARR : Trois secondes. Tu sors deux crayons de ta trousse. Quatre arrêts plus tard, tu as tricoté une écharpe rouge. Avec un cœur au milieu.
LA MAMIE DU BUS : C'est pour la petite à la veste rouge ?
TOI : Comment vous savez ?
LA MAMIE DU BUS : Tu as tricoté son prénom en dessous. Six fois.

## Le partiel
@ hallway_real | hero=hall_a, bastien=hall_b, lea=c
NARR : Partiel de maths. Dans le couloir, Bastien te pousse vers Léa, la major de promo.
BASTIEN : Tu lui serres la main, tu copies son talent, tu me fais passer les réponses. Plan parfait.
NARR : Léa te tend la main, toute souriante. Tu regardes sa main. Tu regardes Bastien. Tu mets tes mains dans tes poches.
TOI : Un talent, ça se mérite.
NARR : Ça, c'est la phrase de ta grand-mère. Avec les crêpes en moins.
NARR : Résultat : 6 sur 20. Tout seul. Bastien : 2. Léa : 20, comme d'habitude.
BASTIEN : Six, mec. Tout seul. Je suis fier de toi. Et un peu jaloux.

## Le parc, sans les mains
@ park_real | hero=bench_p, bastien=path
NARR : Vendredi, 17 h. Plus que deux jours avant la fermeture. Tu décides de chercher ton talent à toi. Sans serrer une seule main.
NARR : Tu jongles avec trois oranges. Les trois tombent. Une roule jusqu'au lac. Un canard la prend.
NARR : Tu dessines Bastien. On dirait une patate avec une casquette. Bastien trouve que ça lui ressemble.
NARR : Tu siffles. Un chien arrive en courant. Puis repart, déçu.
BASTIEN : Et si ton talent, c'était juste de copier les autres ?
TOI : Ça, c'est pas un talent. C'est un défaut de fabrication.
BASTIEN : Moi, je rote l'alphabet. Je suis pas mieux loti.

## La fête foraine
@ fair_real | hero=booth, forain=a, ines=b
NARR : Le soir, fête foraine avec Inès. Au stand de tir, le forain te tend la carabine. Et te serre la main. Les forains font ça.
! label hero eye « Tir forain »
NARR : Trois secondes. Tu connais son secret. Le viseur penche à gauche. La cible du milieu est collée.
NARR : Tu vises un peu à droite. Dix sur dix. Tu choisis le plus gros lot : une girafe en peluche de deux mètres.
LE FORAIN : Pourquoi tu connais mon truc, toi ?
TOI : Le viseur penche à gauche.
NARR : Inès porte la girafe jusqu'au bus. Le chauffeur la fait payer. La girafe.
INÈS : Elle a une place assise, au moins.

## La pétanque
@ petanque_real | hero=pitch, roger=a, bastien=wall_p
NARR : Samedi matin, sur la place, Monsieur Roger, 75 ans, champion du quartier, cherche un partenaire. Il te serre la main.
! label hero ball « Pétanque »
NARR : Trois secondes. Tu sais tirer au carreau. Ta boule part, tape la boule de Bastien et prend sa place.
MONSIEUR ROGER : Tu tires ou tu pointes ?
TOI : Tu tires ou tu pointes ?
NARR : Tu le dis à chaque boule. Avec son accent. Tu ne sais même pas d'où vient l'accent.
NARR : Fin de la partie : 13 à 0. Bastien a perdu contre un champion de 75 ans et un étudiant de 19 ans qui parle comme lui.
BASTIEN : C'est pas une partie, c'est une agression.

## L'invitation
@ crepe_real | hero=a, mamie=counter, ines=b
NARR : Samedi midi, tu emmènes Inès à la crêperie. Mamie l'examine de la tête aux pieds. Inès lui tend la main. Mamie la serre. Longtemps.
MAMIE : Elle a des mains d'artiste, celle-là.
NARR : Au comptoir, le chef Marco finit sa crêpe. Il serre la main de Mamie en partant. Mamie fait sauter trois crêpes en même temps. Elles retombent dans trois assiettes.
MAMIE : SERVICE !
TOI : Mamie, c'est le cri de mon chef.
MAMIE : Ah bon ? Tout le monde dit ça, voyons.
NARR : Ton téléphone vibre. Une émission de télé t'invite en direct, ce soir. « Le Grand Imposteur ». 100 000 euros pour celui qui prouvera que tu es un fake.
MAMIE : À la télé ? Mets un pull propre.

## Les coulisses
@ tv_backstage_real | hero=a, bastien=b, nathalie=c, pickpocket=d
NARR : 20 h, dans les coulisses. Nathalie, la présentatrice, arrive. Tu lui tends la main.
NARR : Elle te fait la bise. Le régisseur te fait la bise. Le maquilleur te fait la bise. Même le vigile te fait la bise.
NARR : Tu le reconnais. Le pickpocket du bus de nuit. Il te rend ton portefeuille. Tu ne savais même pas qu'il l'avait.
LE PICKPOCKET : Reconversion. Bonne chance, petit.
NATHALIE : Désolée, mon chou. Consigne de la production. Ce soir, personne ne te serre la main.
BASTIEN : Je te l'avais dit. On est en France.
NARR : Il te tend la main. Discrètement. Derrière un rideau.
! label hero mouth « Roter l'alphabet »
BASTIEN : Au cas où. On sait jamais.
NARR : Tu entres sur le plateau avec un seul talent : roter l'alphabet.

## La première épreuve
@ tv_stage_real | hero=a, nathalie=host, champion=b, bastien=c, vidal=d
NARR : Sur le plateau, 3 millions de téléspectateurs. Première épreuve : le champion de France de calcul mental.
LE CHAMPION : Quatre mille huit cent trente-sept fois vingt-neuf ?
NARR : Tu n'as aucun talent en maths. Tu ouvres la bouche. Et tu rotes. A, B, C… jusqu'à Z. D'une traite.
NARR : Le champion est tellement choqué qu'il oublie sa propre réponse.
NARR : Silence total. Puis, du public, une voix calme :
M. VIDAL : Cent quarante mille deux cent soixante-treize, n'est-ce pas.
NATHALIE : Monsieur, vous êtes dans le public.
M. VIDAL : Je sais, n'est-ce pas.
NATHALIE : On… on va dire que c'est un match nul.
NARR : Au premier rang, Inès. À côté d'elle, la girafe en peluche. Elle lui a payé une place.
NARR : Dans le public, Bastien est debout sur son siège. Il pleure. Son talent passe à la télé.
BASTIEN : C'EST MOI ! C'EST MON TALENT !

## La finale
@ tv_stage_real | hero=a, nathalie=host, championne=b, mamie=c
NARR : Finale. La production a fait venir la championne de France de crêpes. Elle porte des gants. Elle ne serre la main à personne.
NATHALIE : Tu n'as serré aucune main ce soir. Alors si tu réussis le saut de l'ange double tour, ce talent est à toi.
NARR : On te tend une poêle. Ce geste, tu l'as fait dix mille fois. Mamie te l'a appris à cinq ans.
NARR : Si c'est vraiment le talent de Mamie, la crêpe va tomber par terre. Devant 3 millions de personnes. Et dimanche, la crêperie ferme.
NARR : Tu lances. Saut de l'ange. Double tour. La crêpe monte jusqu'aux projecteurs. Et retombe à plat. Dans l'assiette de la championne.
! label hero off
LA CHAMPIONNE : C'est une vraie. Ce garçon n'est pas un imposteur.
NARR : Les 100 000 euros restent dans le coffre de la production. Et dans le public, quelqu'un crie :
MAMIE : SERVICE !

## Le concert de la gare
@ station_real | hero=a, ines=b, gus=piano
NARR : 23 h, après l'émission, concert à la gare. Monsieur Gus joue. Pas do, mi, sol. Du Chopin. Devant 500 personnes.
NARR : Inès porte une écharpe rouge. Avec son prénom tricoté six fois.
NARR : Elle te tend son carnet. Celui avec l'autocollant vert. Dedans, quarante dessins du même garçon en sweat vert.
NARR : Dans le bus 12. Au dernier rang de l'amphi. Au resto U, avec la sauce tomate. Le premier date de septembre.
INÈS : Tu dessines exactement comme moi. Mais moi, je te dessine depuis septembre.
NARR : Elle te tend la main. Si tu la serres, tu vas dessiner toute la nuit.
TOI : J'ai peur de copier ta façon de rougir.
NARR : Elle te prend la main. Elle la garde. Elle rougit. Toi aussi. Ça, c'était déjà à toi.
! label hero brush « Dessin »
INÈS : Et demain, tu me copies quoi ?
TOI : Rien. Demain, c'est moi qui te dessine.

## Dimanche, la file
@ crepe_real | hero=a, mamie=counter, bastien=b, paulo=far, malik=c
NARR : Dimanche, la vidéo de la crêpe fait 6 millions de vues. La queue devant la crêperie fait le tour du pâté de maisons.
NARR : Paulo gère l'entrée. Il a apporté ses barrières.
PAULO : Carte étudiante. Carte étudiante. Ah non. Carte de fidélité.
NARR : Chaque client veut te serrer la main. Tu refuses tout le monde. Aujourd'hui, tu ne veux que ton talent à toi.
NARR : Tu fais 600 crêpes. Tu n'en rates pas une. Bastien filme. Il a 90 000 abonnés.
NARR : À 18 h, Mamie décroche la pancarte. Malik accroche la nouvelle enseigne. Il est en haut d'une échelle.
MALIK : Je regarde pas en bas. Je regarde pas en bas.
NARR : L'enseigne dit : « Chez Odette et son petit-fils ». Mamie te passe son tablier.
MAMIE : Elle est à toi. Le loyer, c'est toi qui le paies, maintenant.
BASTIEN : Attends, je lance la vidéo. Non, attends. Elle tourne déjà depuis ce matin.

## Lundi, le facteur
@ crepe_real | hero=a, mamie=counter, facteur=b
NARR : Lundi matin. Ton premier jour de patron. Mamie est quand même là, derrière le comptoir. Le facteur entre. Mamie lui serre la main.
LE FACTEUR : Recommandé. Signez ici.
MAMIE : Recommandé. Signez ici.
NARR : Elle l'a dit en même temps que lui. Avec sa voix.
NARR : Tu repenses au créneau de la camionnette. Mamie n'a jamais eu le permis. Au « SERVICE ! » du chef Marco. Au « Carte étudiante » de Paulo.
TOI : Mamie. Tu le fais aussi.
MAMIE : Depuis mes 19 ans, mon grand. Comme toi.
TOI : Et tu ne m'as rien dit ?
MAMIE : Une crêpe, ça se mérite.

## La dernière crêpe
@ crepe_real | hero=a, mamie=counter, facteur=b
NARR : Mamie te tend la main. Tu la serres. Trois secondes. D'un coup, tu connais à nouveau l'adresse de tout le quartier. Le talent du facteur. Celui qu'elle avait.
NARR : Et elle, elle a pris le tien. Elle prend la poêle. Saut de l'ange. Double tour. Ton geste exact. La crêpe monte, monte…
NARR : Et retombe à plat. Sur la casquette du facteur.
MAMIE : Mince. J'ai copié ton talent. Et ta manie de viser le facteur.
LE FACTEUR : Recommandé. Signez ici.
