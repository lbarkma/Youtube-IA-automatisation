"""Vidéo longue « Et si toi et ta crush étiez perdus dans la forêt ? » (idée de Bryan, 02/12 ; sortie demandée le 04/12).

Script relu dans le doc https://claude.ai/artifact/CHLAFrqasYLUg18eB3NeMh, recette de l'analyse de 334 longues :
accroche = la nuit 2 (orage, dernière barre, « avant qu'ils nous retrouvent »), promesse, puis « 52 heures plus tôt » ;
action ou vérité chaque soir ; danger qui monte ; vrais conseils de survie ; callbacks (boussole, vérité, carnet) ;
secret + cliffhanger + question + annonce de l'épisode 2.
Règles de montage (mesure du 02/12) : rythme irrégulier (plans longs de 5-10 s sur l'émotion, rafales d'1 s sur
l'action), plans larges avec le décor et les deux persos, infos lisibles à l'écran (batterie, heure, °C, vivres),
caméra qui bouge, carton titre après l'accroche.
Nouveau style (PR 40 : persos 2D dessinés dans des décors peints) ; décors forêt ajoutés par le fil « style ».
Usage : python scripts/longue_foret.py output/longue_foret"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.models import VideoScript  # noqa: E402


def C(role, action="idle", **k):
    return {"role": role, "action": action, **k}


def S(says, bg, framing="wide", chars=(), **k):
    return {"says": says, "bg": bg, "framing": framing, "chars": list(chars), **k}


ME = lambda a="idle", **k: C("hero", a, **k)  # noqa: E731     toi
IN = lambda a="idle", **k: C("ines", a, **k)  # noqa: E731     Inès, la crush (même prénom que l'ascenseur)
GAR = lambda a="idle", **k: C("coach", a, **k)  # noqa: E731   M. Garnier, prof de sport
KID = lambda a="idle", **k: C("crowd", a, **k)  # noqa: E731
BIG = lambda name, label="": [{"name": name, "place": "big", **({"label": label} if label else {})}]  # noqa: E731
IT = lambda name, place="ground", **k: {"name": name, "place": place, **k}  # noqa: E731

F, FOG, CAMP, RIV, FLOOD = "forest_paint", "forest_fog", "camp_paint", "river_paint", "river_flood"
STORM, FSTORM = "camp_storm", "forest_storm"
TRAIL, CLR, ROAD, CLASS = "trailhead_paint", "clearing_paint", "forest_road", "classroom"

# (chapitre, narration, plans, mots surlignés)
scenes = [
    # ---------------- ACCROCHE : nuit 2, on commence au pire moment ----------------
    ("Nuit 2 · L'orage",
     "L'orage tape sur les sapins. Le feu vient de mourir. Il fait quatre degrés, tu ne sens plus tes doigts, et Inès "
     "te tend la dernière barre de céréales. La toute dernière. Elle la casse en deux, te donne le plus gros morceau, "
     "et elle dit : « [F:peur] Il faut que je te dise un truc. Avant qu'ils nous retrouvent. » Avant qu'ils nous "
     "retrouvent ? Pas « si ». « Avant ». Et elle a l'air d'avoir peur. Pas de l'orage. Peur qu'on vous retrouve. "
     "Et si toi et ta crush étiez perdus dans la forêt ? Avant la fin du troisième jour, tu vas comprendre pourquoi "
     "elle ne voulait pas qu'on vous retrouve. Mais d'abord… cinquante-deux heures plus tôt.",
     [
         S("L'orage tape sur les", STORM, "wide", [ME("tremble", pos="left"), IN("tremble", pos="right")], mood="night",
           fx=["rain", "lightning"], camera="shake", sfx=["boom", "wind"], tag="NUIT 2 · 23h40 · 4 °C"),
         S("Le feu vient de mourir", STORM, "insert", [], items=BIG("campfire_dead"), mood="night", fx=["rain"],
           camera="zoom_in", tag="NUIT 2 · 23h40 · 4 °C"),
         S("Il fait quatre degrés", STORM, "closeup", [ME("tremble")], mood="night", fx=["rain"], tag="NUIT 2 · 23h40 · 4 °C"),
         S("et Inès te tend", STORM, "medium", [ME("tremble", pos="left"), IN("give", pos="right", holding="cereal_bar")],
           focus=1, mood="night", fx=["rain"], camera="zoom_in", tag="NUIT 2 · 23h40 · 4 °C"),
         S("La toute dernière", CAMP, "insert", [], items=BIG("cereal_bar", "1"), mood="night", camera="zoom_in",
           tag="VIVRES : 1 BARRE"),
         S("Elle la casse en", STORM, "medium", [ME("sad", pos="left"), IN("give", pos="right", holding="cereal_bar")],
           focus=1, mood="night", fx=["rain"], sfx=["crunch"], tag="VIVRES : 1 BARRE"),
         S("Il faut que je", STORM, "closeup", [IN("scared")], mood="night", fx=["rain"], camera="zoom_in",
           tag="NUIT 2 · 23h40 · 4 °C"),
         S("Avant qu'ils nous retrouvent", CAMP, "extreme", [IN("scared")], mood="night", sfx=["heartbeat"],
           tag="NUIT 2 · 23h40 · 4 °C"),
         S("Pas « si »", "black", "wide", [], big="AVANT ?"),
         S("Et elle a l'air", STORM, "closeup", [IN("cower")], mood="night", fx=["rain", "lightning"], camera="shake", sfx=["boom"]),
         S("Peur qu'on vous retrouve", STORM, "wide", [ME("think", pos="left"), IN("cower", pos="right")], mood="night",
           fx=["rain"], camera="zoom_out", thought="?"),
         S("Et si toi et", FOG, "wide", [ME("walk", pos="left"), IN("walk", pos="right")], mood="gloomy", camera="tilt_up",
           label="ET SI TOI ET TA CRUSH / ÉTIEZ PERDUS DANS LA FORÊT ?", sfx=["whoosh"]),
         S("Avant la fin du", FOG, "insert", [], items=BIG("notebook"), mood="night", camera="zoom_in"),
         S("elle ne voulait pas", STORM, "closeup", [IN("sad")], mood="night", fx=["rain"]),
         S("Mais d'abord", "black", "wide", [], big="52 H PLUS TÔT", sfx=["whoosh2"]),
     ], ["dernière barre", "Avant qu'ils nous retrouvent", "perdus dans la forêt"]),

    # ---------------- JOUR 1 ----------------
    ("Jour 1 · Le tirage au sort",
     "Sortie de classe dans le massif des Vosges. Course d'orientation. Par deux. Monsieur Garnier, le prof de sport, "
     "tire les binômes au sort dans son bonnet. « [H] Numéro sept… avec Inès. » Inès. La fille qui ne t'a jamais "
     "adressé plus de quatre mots. Elle arrive, elle te regarde de haut en bas, elle regarde tes baskets blanches, et "
     "elle soupire. « [F] Règle numéro un : c'est moi qui tiens la carte. Règle numéro deux : tu ne discutes pas la "
     "règle numéro un. » Puis elle sort de sa poche un vieux truc en cuivre, tout rayé. Une boussole. « [F] C'était à "
     "mon grand-père. Elle n'a jamais perdu personne. » Elle te la met dans la main. « [F] Ne la perds pas. »",
     [
         S("Sortie de classe dans", TRAIL, "wide", [KID("walk", pos="left"), ME("walk", pos="center"), KID("talk", pos="right")],
           mood="morning", camera="pan_right", sfx=["footsteps"], tag="JOUR 1 · 8h50"),
         S("Course d'orientation", TRAIL, "insert", [], items=BIG("map"), mood="morning", camera="zoom_in", tag="JOUR 1 · 8h50"),
         S("Monsieur Garnier, le prof", TRAIL, "medium", [GAR("talk", pos="center", holding="beanie")], mood="morning",
           tag="JOUR 1 · 8h50"),
         S("tire les binômes au", TRAIL, "closeup", [GAR("read", holding="paper")], mood="morning", sfx=["drumroll"]),
         S("Numéro sept", TRAIL, "medium", [ME("shock", pos="left"), GAR("point", pos="right")], focus=0, fx=["exclamation"]),
         S("Inès. La fille qui", TRAIL, "wide", [ME("nervous", pos="left"), IN("walk", pos="right", move="enter_right")],
           focus=1, mood="morning", camera="zoom_in"),
         S("Elle arrive, elle te", TRAIL, "closeup", [IN("think")], mood="morning"),
         S("tes baskets blanches", TRAIL, "insert", [], items=BIG("sneakers"), camera="zoom_in"),
         S("elle soupire", TRAIL, "closeup", [IN("facepalm")], sfx=["sad"]),
         S("Règle numéro un", TRAIL, "medium", [ME("nervous", pos="left"), IN("point", pos="right", holding="map")],
           focus=1, label="RÈGLE N°1 / ELLE TIENT LA CARTE"),
         S("Règle numéro deux", TRAIL, "closeup", [IN("point")], label="RÈGLE N°2 / TU NE DISCUTES PAS"),
         S("Puis elle sort de", TRAIL, "medium", [IN("give", pos="center", holding="compass")], focus=0, camera="zoom_in"),
         S("Une boussole", TRAIL, "insert", [], items=BIG("compass"), camera="zoom_in", sfx=["sparkle"]),
         S("C'était à mon grand-père", TRAIL, "closeup", [IN("smile")], mood="warm"),
         S("Elle n'a jamais perdu", TRAIL, "insert", [], items=BIG("compass"), mood="warm"),
         S("Elle te la met", TRAIL, "medium", [ME("surprised", pos="left", holding="compass"), IN("give", pos="right")],
           mood="warm", camera="zoom_in"),
         S("Ne la perds pas", TRAIL, "closeup", [IN("point")], camera="zoom_in"),
     ], ["Inès", "boussole", "jamais perdu personne"]),

    ("Jour 1 · Le raccourci",
     "Balise numéro un, trouvée en six minutes. Balise numéro deux, en quatre. Inès lit la carte comme si elle l'avait "
     "dessinée. Toi, tu portes le sac et tu fais semblant de comprendre. Ton téléphone affiche douze pour cent de "
     "batterie et une seule barre de réseau. Balise numéro trois. Le sentier fait un énorme virage vers la droite. "
     "Inès s'arrête, elle regarde la carte, elle regarde la pente, et elle dit : « [F] On coupe tout droit. "
     "Raccourci. » Tu montres le panneau « Ne pas quitter les sentiers ». Elle te montre la règle numéro deux. Et vous "
     "quittez le sentier. Petit détail : derrière vous, le brouillard commence à descendre.",
     [
         S("Balise numéro un", F, "wide", [IN("run", pos="left"), ME("run", pos="right")], mood="morning",
           items=[IT("beacon")], camera="pan_right", sfx=["run"], tag="JOUR 1 · 9h30 · BATTERIE 12 %"),
         S("Balise numéro deux", F, "medium", [IN("point", pos="left"), ME("walk", pos="right")], items=[IT("beacon")],
           mood="morning", sfx=["ding"]),
         S("Inès lit la carte", F, "closeup", [IN("read", holding="map")], mood="morning", camera="zoom_in"),
         S("Toi, tu portes le", F, "medium", [ME("tired", pos="center", holding="backpack")], mood="morning", fx=["sweat"]),
         S("Ton téléphone affiche douze", F, "insert", [], items=BIG("phone_battery", "12 %"), camera="zoom_in",
           tag="JOUR 1 · 9h30 · BATTERIE 12 %"),
         S("Balise numéro trois", F, "wide", [IN("walk", pos="left"), ME("walk", pos="right")], mood="morning",
           camera="pan_right"),
         S("Le sentier fait un", F, "wide", [], items=[IT("trail_bend")], camera="tilt_up", mood="morning"),
         S("Inès s'arrête, elle regarde", F, "medium", [IN("think", pos="center", holding="map")], mood="morning"),
         S("On coupe tout droit", F, "closeup", [IN("point")], camera="zoom_in", sfx=["whoosh"]),
         S("Tu montres le panneau", F, "medium", [ME("point", pos="left"), IN("shrug", pos="right")],
           items=[IT("trail_sign", label="NE PAS QUITTER LES SENTIERS")]),
         S("Elle te montre la", F, "closeup", [IN("point")], label="RÈGLE N°2"),
         S("Et vous quittez le", F, "wide", [IN("walk", pos="left", move="exit_right"), ME("walk", pos="right", move="exit_right")],
           camera="pan_right", sfx=["footsteps"]),
         S("Petit détail", FOG, "wide", [], mood="gloomy", camera="zoom_out", sfx=["wind"]),
         S("le brouillard commence à", FOG, "wide", [ME("walk", pos="left"), IN("walk", pos="right")], mood="gloomy",
           camera="tilt_up", sfx=["wind"]),
     ], ["douze pour cent", "Raccourci", "brouillard"]),

    ("Jour 1 · Perdus",
     "Dans la forêt, le brouillard, c'est pas comme en ville. En dix minutes, tu ne vois plus à vingt mètres. Les "
     "sapins se ressemblent tous. Les bruits de la classe ont disparu. Inès marche plus vite. Elle ne parle plus. Tu lui "
     "demandes si on est loin de la balise. Elle répond « [F] Non » beaucoup trop vite. Tu sors ton téléphone. Pas de "
     "réseau. Neuf pour cent. Tu ouvres la carte : un petit point bleu, au milieu d'un grand rectangle vert, sans aucune "
     "route. Inès s'arrête enfin, elle se retourne, et pour la première fois depuis ce matin, elle n'a plus l'air sûre "
     "d'elle. « [F:peur] Ok. Je crois qu'on est perdus. »",
     [
         S("Dans la forêt, le", FOG, "wide", [ME("look_around", pos="center")], mood="gloomy", camera="zoom_out",
           sfx=["wind"], tag="JOUR 1 · 11h05 · BATTERIE 9 %"),
         S("En dix minutes, tu", FOG, "wide", [ME("walk", pos="left"), IN("walk", pos="right")], mood="gloomy", camera="pan_left"),
         S("Les sapins se ressemblent", FOG, "wide", [], mood="gloomy", camera="pan_right"),
         S("Les bruits de la", FOG, "medium", [ME("look_around", pos="center")], mood="gloomy", fx=["question"]),
         S("Inès marche plus vite", FOG, "wide", [IN("walk", pos="center", move="cross")], mood="gloomy", sfx=["footsteps"]),
         S("Tu lui demandes si", FOG, "medium", [ME("talk", pos="left"), IN("walk", pos="right")], mood="gloomy"),
         S("Elle répond", FOG, "closeup", [IN("nervous")], mood="gloomy", fx=["sweat"]),
         S("beaucoup trop vite", FOG, "closeup", [ME("think")], mood="gloomy", thought="?"),
         S("Tu sors ton téléphone", FOG, "medium", [ME("phone", pos="center", holding="phone_battery")], mood="gloomy"),
         S("Pas de réseau", FOG, "insert", [], items=BIG("phone_battery", "9 % · AUCUN RÉSEAU"), camera="zoom_in",
           sfx=["notif"], tag="JOUR 1 · 11h05 · BATTERIE 9 %"),
         S("Tu ouvres la carte", FOG, "insert", [], items=BIG("phone_map"), camera="zoom_in"),
         S("Inès s'arrête enfin", FOG, "wide", [ME("idle", pos="left"), IN("idle", pos="right", facing="left")],
           mood="gloomy", camera="zoom_in"),
         S("et pour la première", FOG, "closeup", [IN("sad")], mood="gloomy", camera="zoom_in"),
         S("Je crois qu'on est", FOG, "extreme", [IN("scared")], mood="gloomy", sfx=["heartbeat"]),
         S("perdus", "black", "wide", [], big="PERDUS", sfx=["impact"]),
     ], ["brouillard", "Neuf pour cent", "perdus"]),

    ("Jour 1 · La règle des trois",
     "Deux heures que vous tournez en rond. Tu le sais, parce que tu reconnais ce tronc couché en forme de banc. Vous "
     "êtes passés devant trois fois. Vous vous asseyez dessus. Inventaire. Dans ton sac : une gourde en métal à moitié "
     "pleine, deux barres de céréales, un paquet de chips écrasé et un sweat. Dans son sac à elle : un briquet, une "
     "couverture de survie, un couteau suisse, et un carnet qu'elle range très vite quand tu le regardes. Ton téléphone "
     "s'éteint. Zéro pour cent. Inès prend un bâton et écrit dans la terre : trois, trois, trois, trois. La règle des "
     "trois. Trois minutes sans air. Trois heures sans chaleur. Trois jours sans eau. Trois semaines sans manger. "
     "« [F] Le froid nous tuera avant la faim. Il faut un abri. »",
     [
         S("Deux heures que vous", F, "wide", [ME("walk", pos="left"), IN("walk", pos="right")], mood="gloomy",
           fx=["clock"], camera="pan_right", tag="JOUR 1 · 13h20"),
         S("Tu le sais, parce", F, "wide", [], items=[IT("log")], mood="gloomy", camera="zoom_in"),
         S("Vous êtes passés devant", "black", "wide", [], big="3 FOIS"),
         S("Vous vous asseyez dessus", F, "wide", [ME("sit", pos="left"), IN("sit", pos="right")], items=[IT("log")],
           mood="gloomy"),
         S("Dans ton sac", F, "insert", [], items=[IT("water_bottle", "big"), IT("cereal_bar", "big", count=2)], camera="zoom_in",
           tag="VIVRES : 2 BARRES · 1 CHIPS · ½ GOURDE"),
         S("un paquet de chips", F, "insert", [], items=BIG("chips_bag"), sfx=["crunch"]),
         S("Dans son sac à", F, "insert", [], items=[IT("lighter", "big"), IT("survival_blanket", "big")], camera="zoom_in"),
         S("un couteau suisse", F, "insert", [], items=BIG("swiss_knife")),
         S("et un carnet qu'elle", F, "medium", [ME("think", pos="left"), IN("nervous", pos="right", holding="notebook")],
           focus=1, camera="zoom_in"),
         S("Ton téléphone s'éteint", F, "insert", [], items=BIG("phone_battery", "0 %"), sfx=["fall"], camera="zoom_in",
           tag="JOUR 1 · 13h20 · BATTERIE 0 %"),
         S("Inès prend un bâton", F, "medium", [IN("write", pos="center", holding="stick")]),
         S("La règle des trois", F, "insert", [], items=BIG("dirt_3333"), camera="zoom_in"),
         S("Trois minutes sans air", "black", "wide", [], big="3 MIN SANS AIR"),
         S("Trois heures sans chaleur", "black", "wide", [], big="3 H SANS CHALEUR"),
         S("Trois jours sans eau", "black", "wide", [], big="3 JOURS SANS EAU"),
         S("Trois semaines sans manger", "black", "wide", [], big="3 SEMAINES SANS MANGER"),
         S("Le froid nous tuera", F, "closeup", [IN("talk")], mood="gloomy", camera="zoom_in"),
         S("Il faut un abri", F, "wide", [ME("idle", pos="left"), IN("point", pos="right")], mood="sunset", camera="zoom_out"),
     ], ["Inventaire", "couverture de survie", "règle des trois"]),

    ("Jour 1 · L'abri",
     "En novembre, dans les Vosges, la nuit tombe à cinq heures. Vous avez une heure. Inès trouve un grand sapin à "
     "moitié tombé, appuyé sur un rocher. En dessous, un vrai petit toit. Elle t'apprend à poser des branches en biais "
     "pour couper le vent, et à mettre une épaisse couche d'aiguilles au sol. « [F] Le sol te vole ta chaleur plus vite "
     "que l'air. Ne dors jamais directement dessus. » Tu ramasses du bois. Elle te renvoie le chercher deux fois. Trop "
     "mouillé. Trop gros. La troisième fois, elle hoche la tête. C'est la première fois qu'elle te fait presque un "
     "compliment. Le soleil disparaît. Et dans la forêt, quelque chose craque.",
     [
         S("En novembre, dans les", F, "wide", [], mood="sunset", camera="tilt_up", fx=["clock"], tag="JOUR 1 · 16h45"),
         S("Vous avez une heure", "black", "wide", [], big="1 HEURE", sfx=["tick"]),
         S("Inès trouve un grand", CAMP, "wide", [IN("point", pos="left"), ME("walk", pos="right")], mood="sunset",
           items=[IT("fallen_pine")], camera="zoom_in"),
         S("En dessous, un vrai", CAMP, "medium", [ME("surprised", pos="center")], mood="sunset"),
         S("Elle t'apprend à poser", CAMP, "wide", [IN("place", pos="left", holding="branch"), ME("place", pos="right", holding="branch")],
           mood="sunset", camera="pan_left", sfx=["scratch"]),
         S("et à mettre une", CAMP, "insert", [], items=BIG("pine_needles"), mood="sunset"),
         S("Le sol te vole", CAMP, "closeup", [IN("talk")], mood="sunset"),
         S("Ne dors jamais directement", "black", "wide", [], label="ASTUCE / JAMAIS DIRECTEMENT SUR LE SOL"),
         S("Tu ramasses du bois", F, "medium", [ME("walk", pos="center", holding="firewood")], mood="sunset", sfx=["crunch"]),
         S("Elle te renvoie le", CAMP, "medium", [ME("sad", pos="left", holding="firewood"), IN("shrug", pos="right")], focus=1),
         S("Trop mouillé", CAMP, "closeup", [IN("angry")], label="TROP MOUILLÉ"),
         S("Trop gros", CAMP, "closeup", [IN("facepalm")], label="TROP GROS"),
         S("La troisième fois, elle", CAMP, "medium", [ME("nervous", pos="left", holding="firewood"), IN("smile", pos="right")],
           focus=1, mood="warm", camera="zoom_in"),
         S("C'est la première fois", CAMP, "closeup", [ME("happy")], mood="warm", fx=["hearts"]),
         S("Le soleil disparaît", CAMP, "wide", [ME("idle", pos="left"), IN("idle", pos="right")], mood="night",
           camera="zoom_out", sfx=["wind"]),
         S("Et dans la forêt", F, "wide", [], mood="night", camera="zoom_in", sfx=["crunch", "heartbeat"]),
     ], ["une heure", "aiguilles", "quelque chose craque"]),

    # ---------------- NUIT 1 ----------------
    ("Nuit 1 · Le feu qui ne prend pas",
     "Le feu ne prend pas. Le bois est humide, le briquet chauffe, rien. Inès s'énerve, elle souffle trop fort, la "
     "petite flamme meurt. Et là, tu te souviens d'une vidéo : l'écorce de bouleau. Elle brûle même mouillée, parce "
     "qu'elle est pleine d'huile naturelle. Il y a un bouleau juste là, tout blanc dans le noir. Tu arraches des petits "
     "copeaux, tu les poses sous les brindilles, tu approches le briquet. Ça crépite. Ça prend. Une vraie flamme. Inès "
     "te regarde, les yeux pleins de lumière orange. « [F] Ok. Ça, c'était pas mal. » Tu viens de gagner ton premier "
     "point. Elle ne le sait pas encore, mais toi tu comptes.",
     [
         S("Le feu ne prend", CAMP, "wide", [ME("tremble", pos="left"), IN("angry", pos="right", holding="lighter")],
           mood="night", items=[IT("campfire_dead")], tag="NUIT 1 · 18h10 · 6 °C"),
         S("Le bois est humide", CAMP, "insert", [], items=BIG("lighter"), mood="night", sfx=["scratch"]),
         S("Inès s'énerve, elle souffle", CAMP, "closeup", [IN("angry")], mood="night", sfx=["wind"]),
         S("la petite flamme meurt", CAMP, "insert", [], items=BIG("campfire_dead"), mood="night", sfx=["fall"]),
         S("Et là, tu te", CAMP, "closeup", [ME("think")], mood="night", fx=["idea"], sfx=["ding"]),
         S("Elle brûle même mouillée", "black", "wide", [], label="ÉCORCE DE BOULEAU / BRÛLE MÊME MOUILLÉE"),
         S("Il y a un", F, "wide", [ME("walk", pos="left")], items=[IT("birch")], mood="night", camera="zoom_in"),
         S("Tu arraches des petits", F, "insert", [], items=BIG("birch_bark"), mood="night", sfx=["scratch"]),
         S("tu les poses sous", CAMP, "medium", [ME("place", pos="center", holding="lighter")], mood="night", camera="zoom_in"),
         S("Ça crépite", CAMP, "insert", [], items=BIG("campfire"), mood="night", sfx=["sparkle"]),
         S("Ça prend", CAMP, "insert", [], items=BIG("campfire"), mood="warm", camera="zoom_out", fx=["fire"]),
         S("Une vraie flamme", CAMP, "wide", [ME("celebrate", pos="left"), IN("surprised", pos="right")], mood="warm",
           items=[IT("campfire")], sfx=["rise"]),
         S("Inès te regarde, les", CAMP, "closeup", [IN("smile")], mood="warm", camera="zoom_in"),
         S("Ça, c'était pas mal", CAMP, "closeup", [IN("smile")], mood="warm"),
         S("Tu viens de gagner", CAMP, "medium", [ME("happy", pos="center")], mood="warm", label="TOI 1 · INÈS 0"),
         S("Elle ne le sait", CAMP, "wide", [ME("happy", pos="left"), IN("sit", pos="right")], items=[IT("campfire")],
           mood="warm", camera="zoom_out"),
     ], ["écorce de bouleau", "Une vraie flamme", "premier point"]),

    ("Nuit 1 · Action ou vérité",
     "Il fait de plus en plus froid. Il y a une seule couverture de survie. Et vous êtes deux. Inès sort un caillou de "
     "sa poche. « [F] Règle numéro trois. Chaque soir, action ou vérité. Celui qui refuse dort sans la couverture. » "
     "Elle commence. « [F] Vérité : pourquoi tu me regardes tout le temps en cours ? » Ton cœur s'arrête. Tu ne peux pas "
     "répondre à ça. Pas ici. Pas maintenant. « Action. » Elle sourit, un vrai sourire en coin. « [F] Va chercher du "
     "bois. Là-bas. Dans le noir. » Tu y vas. Dix mètres. Quinze. Tu ne vois plus le feu. Et juste devant toi, dans les "
     "fougères, quelque chose grogne.",
     [
         S("Il fait de plus", CAMP, "wide", [ME("tremble", pos="left"), IN("tremble", pos="right")], items=[IT("campfire")],
           mood="night", fx=["snow"], tag="NUIT 1 · 20h30 · 2 °C"),
         S("Il y a une", CAMP, "insert", [], items=BIG("survival_blanket", "1"), mood="night", camera="zoom_in"),
         S("Et vous êtes deux", "black", "wide", [], big="2"),
         S("Inès sort un caillou", CAMP, "medium", [IN("give", pos="center", holding="pebble")], mood="warm", camera="zoom_in"),
         S("Règle numéro trois", CAMP, "closeup", [IN("smile")], mood="warm", label="RÈGLE N°3 / ACTION OU VÉRITÉ"),
         S("Celui qui refuse dort", CAMP, "insert", [], items=BIG("survival_blanket"), mood="warm"),
         S("Elle commence", CAMP, "medium", [ME("nervous", pos="left"), IN("sit_talk", pos="right")], items=[IT("campfire")],
           focus=1, mood="warm"),
         S("Vérité : pourquoi tu", CAMP, "closeup", [IN("smile")], mood="warm", camera="zoom_in"),
         S("Ton cœur s'arrête", CAMP, "extreme", [ME("shock")], mood="warm", fx=["sweat"], sfx=["heartbeat"]),
         S("Tu ne peux pas", CAMP, "closeup", [ME("nervous")], mood="warm", fx=["sweat"]),
         S("Action", "black", "wide", [], big="ACTION", sfx=["impact"]),
         S("Elle sourit, un vrai", CAMP, "closeup", [IN("smile")], mood="warm"),
         S("Va chercher du bois", CAMP, "medium", [IN("point", pos="right")], mood="night", camera="pan_left"),
         S("Tu y vas", F, "wide", [ME("sneak", pos="center", move="cross")], mood="night", sfx=["footsteps"]),
         S("Dix mètres", F, "medium", [ME("sneak", pos="center")], mood="night", label="10 M"),
         S("Quinze", F, "medium", [ME("scared", pos="center")], mood="night", label="15 M"),
         S("Tu ne vois plus", F, "wide", [ME("look_around", pos="center")], mood="night", camera="zoom_out"),
         S("Et juste devant toi", F, "closeup", [ME("scared")], mood="night", camera="shake", sfx=["heartbeat"]),
         S("quelque chose grogne", F, "insert", [], items=BIG("ferns"), mood="night", camera="shake", sfx=["thud"]),
     ], ["une seule couverture", "action ou vérité", "grogne"]),

    ("Nuit 1 · Le sanglier",
     "Un grognement grave, mouillé. Puis des pas lourds dans les feuilles. Tu ne bouges plus. Tu ne respires plus. Une "
     "forme noire passe entre deux troncs, énorme, avec le dos tout en poils. Un sanglier. Il s'arrête. Il renifle "
     "l'air. Il sent la fumée. Et il repart dans l'autre sens. Tu reviens au feu avec trois branches et des jambes en "
     "coton. Inès voit ta tête. « [F] T'as vu quoi ? » « Rien. Un hibou. » Elle n'est pas dupe. Elle déplie la "
     "couverture de survie, elle s'enroule dedans… puis elle en soulève un coin. « [F] Viens. Tu l'as gagnée à "
     "moitié. » Vous dormez épaule contre épaule. Toi, tu ne dors pas du tout.",
     [
         S("Un grognement grave, mouillé", F, "closeup", [ME("scared")], mood="night", sfx=["thud"], tag="NUIT 1 · 20h34"),
         S("Puis des pas lourds", F, "insert", [], items=BIG("ferns"), mood="night", camera="shake", sfx=["footsteps"]),
         S("Tu ne bouges plus", F, "extreme", [ME("tremble")], mood="night", sfx=["heartbeat"]),
         S("Une forme noire passe", F, "wide", [ME("scared", pos="far_left")], items=[IT("boar", "drive_across")],
           mood="night", camera="pan_right"),
         S("Un sanglier", F, "medium", [], items=[IT("boar")], mood="night", camera="zoom_in", sfx=["thud"]),
         S("Il s'arrête", F, "closeup", [ME("tremble")], mood="night"),
         S("Il renifle l'air", F, "insert", [], items=BIG("boar"), mood="night", camera="zoom_in"),
         S("Il sent la fumée", F, "wide", [ME("tremble", pos="left")], items=[IT("boar")], mood="night"),
         S("Et il repart dans", F, "wide", [ME("tremble", pos="left")], items=[IT("boar", "drive_across")], mood="night",
           camera="pan_left", sfx=["footsteps"]),
         S("Tu reviens au feu", CAMP, "wide", [ME("walk", pos="left", holding="firewood", move="enter_left"),
                                                IN("sit", pos="right")], items=[IT("campfire")], mood="warm"),
         S("Inès voit ta tête", CAMP, "closeup", [IN("surprised")], mood="warm"),
         S("Rien. Un hibou", CAMP, "closeup", [ME("nervous")], mood="warm", fx=["sweat"]),
         S("Elle n'est pas dupe", CAMP, "closeup", [IN("think")], mood="warm"),
         S("Elle déplie la couverture", CAMP, "medium", [IN("sit", pos="center", holding="survival_blanket")], mood="warm"),
         S("puis elle en soulève", CAMP, "medium", [ME("surprised", pos="left"), IN("smile", pos="right", holding="survival_blanket")],
           focus=1, mood="warm", camera="zoom_in"),
         S("Viens. Tu l'as gagnée", CAMP, "closeup", [IN("smile")], mood="warm", fx=["hearts"]),
         S("Vous dormez épaule contre", CAMP, "wide", [ME("lie_awake", pos="left"), IN("sleep", pos="right")],
           items=[IT("campfire"), IT("survival_blanket")], mood="warm", camera="zoom_out", fx=["zzz"]),
         S("Toi, tu ne dors", CAMP, "closeup", [ME("lie_awake")], mood="warm", fx=["hearts"]),
     ], ["sanglier", "Un hibou", "épaule contre épaule"]),

    # ---------------- JOUR 2 ----------------
    ("Jour 2 · Suivre l'eau",
     "Tu te réveilles avec le nez gelé et Inès déjà debout, en train de regarder la carte qui ne sert plus à rien. La "
     "gourde est presque vide. Trois jours sans eau, tu te souviens. Et c'est toi qui as l'idée cette fois : on n'entend "
     "rien, mais si on trouve un ruisseau, on le suit vers le bas. L'eau descend toujours, et en bas il y a presque "
     "toujours une route, un pont ou un village. Inès te regarde bizarrement. Elle hésite. Longtemps. Trop longtemps. "
     "« [F] On pourrait attendre ici. Ils vont nous chercher. » Elle qui voulait tout faire toute seule hier, elle veut "
     "attendre ? Tu ne comprends pas. Pas encore.",
     [
         S("Tu te réveilles avec", CAMP, "wide", [ME("lie_awake", pos="left"), IN("read", pos="right", holding="map")],
           mood="morning", fx=["snow"], tag="JOUR 2 · 6h50 · 1 °C"),
         S("en train de regarder", CAMP, "closeup", [IN("sad", holding="map")], mood="morning"),
         S("La gourde est presque", CAMP, "insert", [], items=BIG("water_bottle", "PRESQUE VIDE"), mood="morning",
           camera="zoom_in", tag="VIVRES : 2 BARRES · 1 CHIPS · GOURDE VIDE"),
         S("Trois jours sans eau", "black", "wide", [], big="3 JOURS SANS EAU"),
         S("Et c'est toi qui", CAMP, "closeup", [ME("think")], mood="morning", fx=["idea"], sfx=["ding"]),
         S("si on trouve un", RIV, "wide", [], mood="morning", camera="pan_right", sfx=["splash"]),
         S("L'eau descend toujours", "black", "wide", [], label="ASTUCE / SUIVRE L'EAU VERS LE BAS"),
         S("et en bas il", ROAD, "wide", [], mood="morning", camera="zoom_out"),
         S("Inès te regarde bizarrement", CAMP, "closeup", [IN("nervous")], mood="morning"),
         S("Elle hésite", CAMP, "closeup", [IN("think")], mood="morning", sfx=["tick"]),
         S("Trop longtemps", CAMP, "extreme", [IN("nervous")], mood="morning", fx=["sweat"]),
         S("On pourrait attendre ici", CAMP, "medium", [ME("surprised", pos="left"), IN("shrug", pos="right")], focus=1,
           mood="morning"),
         S("Elle qui voulait tout", CAMP, "closeup", [ME("think")], mood="morning", thought="?"),
         S("Tu ne comprends pas", CAMP, "wide", [ME("think", pos="left"), IN("sad", pos="right", facing="right")],
           mood="gloomy", camera="zoom_out"),
     ], ["gourde", "on le suit vers le bas", "attendre"]),

    ("Jour 2 · Le carnet",
     "Vous trouvez le ruisseau en suivant le bruit de l'eau. Il est glacé, transparent, magnifique. Tu veux boire direct. "
     "Inès t'arrête la main. « [F] Jamais. Même l'eau qui a l'air propre peut te rendre malade pendant des jours. » Elle "
     "a raison : dans les ruisseaux il peut y avoir des parasites invisibles. Alors vous allumez un petit feu, et vous "
     "faites bouillir l'eau dans ta gourde en métal. Une minute à gros bouillons, ça suffit. Pendant que ça chauffe, "
     "Inès ouvre son carnet. Elle écrit vite. Tu essaies de lire par-dessus son épaule. Elle le ferme d'un coup sec. "
     "« [F] C'est rien. C'est privé. »",
     [
         S("Vous trouvez le ruisseau", RIV, "wide", [ME("run", pos="left"), IN("walk", pos="right")], mood="morning",
           camera="pan_right", sfx=["splash"], tag="JOUR 2 · 8h15"),
         S("Il est glacé, transparent", RIV, "insert", [], items=BIG("stream_water"), mood="morning", camera="zoom_in"),
         S("Tu veux boire direct", RIV, "medium", [ME("drink", pos="center")], mood="morning"),
         S("Inès t'arrête la main", RIV, "medium", [ME("surprised", pos="left"), IN("shield", pos="right")], mood="morning",
           camera="shake", sfx=["impact"]),
         S("Jamais. Même l'eau qui", RIV, "closeup", [IN("talk")], mood="morning"),
         S("Elle a raison", "black", "wide", [], label="PARASITES INVISIBLES / TOUJOURS FAIRE BOUILLIR"),
         S("Alors vous allumez un", RIV, "wide", [ME("place", pos="left"), IN("sit", pos="right")], items=[IT("campfire")],
           mood="morning"),
         S("et vous faites bouillir", RIV, "insert", [], items=BIG("water_bottle_boil"), sfx=["splash"], camera="zoom_in"),
         S("Une minute à gros", "black", "wide", [], big="1 MINUTE"),
         S("Pendant que ça chauffe", RIV, "medium", [IN("write", pos="center", holding="notebook")], mood="morning"),
         S("Elle écrit vite", RIV, "insert", [], items=BIG("notebook"), sfx=["type"]),
         S("Tu essaies de lire", RIV, "over_shoulder", [ME("sneak", pos="left"), IN("write", pos="right", holding="notebook")],
           focus=1, mood="morning", camera="zoom_in"),
         S("Elle le ferme d'un", RIV, "closeup", [IN("angry", holding="notebook")], camera="shake", sfx=["thud"]),
         S("C'est rien. C'est privé", RIV, "wide", [ME("shrug", pos="left"), IN("nervous", pos="right", holding="notebook")],
           mood="morning", thought="?"),
     ], ["ruisseau", "faites bouillir", "privé"]),

    ("Jour 2 · L'hélicoptère",
     "Un bruit monte dans le ciel. Un vrombissement. Un hélicoptère ! Tu cours, tu cries, tu agites ton sweat. Mais "
     "au-dessus de vous, il n'y a que des branches. Il passe, il tourne, et il repart. Il ne vous a pas vus. Sous les "
     "arbres, vous êtes invisibles. Il faut une clairière. Tu en vois une, en contrebas, à dix minutes. « On va y faire "
     "un SOS géant avec des branches. Trois lettres, cinq mètres chacune. » Inès ne bouge pas. « [F] C'est trop loin. On "
     "va se perdre encore plus. » Dix minutes, c'est trop loin ? Tu la regardes. Elle détourne les yeux. Il y a quelque "
     "chose qu'elle ne te dit pas.",
     [
         S("Un bruit monte dans", F, "medium", [ME("look_around", pos="left"), IN("look_around", pos="right")],
           mood="morning", sfx=["wind"], tag="JOUR 2 · 11h10"),
         S("Un vrombissement", F, "wide", [], items=[IT("helicopter", "fly_across")], mood="morning", camera="tilt_up",
           sfx=["whoosh"]),
         S("Un hélicoptère", F, "closeup", [ME("celebrate")], mood="morning", fx=["exclamation"]),
         S("Tu cours, tu cries", F, "wide", [ME("wave", pos="center", holding="sweater", move="cross")], mood="morning",
           camera="pan_right", sfx=["run"]),
         S("tu agites ton sweat", F, "medium", [ME("wave", pos="center", holding="sweater")], mood="morning", camera="shake"),
         S("Mais au-dessus de vous", F, "wide", [], mood="morning", camera="tilt_up"),
         S("Il passe, il tourne", F, "wide", [], items=[IT("helicopter", "fly_across_left")], mood="morning", sfx=["whoosh2"]),
         S("Il ne vous a", F, "closeup", [ME("sad")], mood="gloomy", sfx=["sad"]),
         S("Sous les arbres, vous", "black", "wide", [], label="SOUS LES ARBRES / VOUS ÊTES INVISIBLES"),
         S("Il faut une clairière", CLR, "wide", [], mood="morning", camera="zoom_in"),
         S("On va y faire", CLR, "insert", [], items=BIG("sos_branches"), mood="morning", camera="zoom_out"),
         S("Trois lettres, cinq mètres", "black", "wide", [], big="SOS"),
         S("Inès ne bouge pas", F, "medium", [ME("point", pos="left"), IN("idle", pos="right")], focus=1, mood="gloomy"),
         S("C'est trop loin", F, "closeup", [IN("nervous")], mood="gloomy"),
         S("Dix minutes, c'est trop", F, "closeup", [ME("think")], mood="gloomy", thought="?"),
         S("Elle détourne les yeux", F, "closeup", [IN("sad", facing="left")], mood="gloomy", camera="zoom_in"),
         S("Il y a quelque", F, "wide", [ME("think", pos="left"), IN("sad", pos="right")], mood="gloomy", camera="zoom_out",
           sfx=["heartbeat"]),
     ], ["hélicoptère", "invisibles", "SOS"]),

    ("Jour 2 · La laie",
     "Tu fais le SOS tout seul. Branche par branche. Pendant ce temps, Inès suit le ruisseau un peu plus loin, pour "
     "« vérifier un truc ». Et là, tu entends un cri. Tu cours. Elle est au bord de l'eau, figée. Devant elle, à cinq "
     "mètres : une laie, une mère sanglier, et derrière elle, quatre petits marcassins rayés. La mère baisse la tête. "
     "Elle gratte le sol. Tu te rappelles ce qu'il ne faut jamais faire : se mettre entre une mère et ses petits, "
     "courir, ou crier. Tu passes doucement devant Inès. Tu écartes les bras pour paraître plus grand. Et tu recules. "
     "Lentement. Un pas. Deux pas. Sans jamais lui tourner le dos.",
     [
         S("Tu fais le SOS", CLR, "wide", [ME("place", pos="center", holding="branch")], items=[IT("sos_branches")],
           mood="morning", camera="zoom_out", tag="JOUR 2 · 12h30"),
         S("Branche par branche", CLR, "insert", [], items=BIG("sos_branches"), sfx=["thud"]),
         S("Pendant ce temps, Inès", RIV, "wide", [IN("walk", pos="center", move="exit_right")], mood="morning"),
         S("Et là, tu entends", CLR, "closeup", [ME("shock")], fx=["exclamation"], sfx=["ooh"]),
         S("Tu cours", F, "wide", [ME("run", pos="center", move="cross")], camera="pan_right", fx=["speed_lines"], sfx=["run"]),
         S("Elle est au bord", RIV, "wide", [IN("scared", pos="left")], mood="danger", camera="zoom_in"),
         S("Devant elle, à cinq", RIV, "wide", [IN("scared", pos="far_left")], items=[IT("sow"), IT("piglet", count=4)],
           mood="danger", tag="5 MÈTRES"),
         S("une laie, une mère", RIV, "insert", [], items=BIG("sow"), mood="danger", camera="zoom_in", sfx=["thud"]),
         S("quatre petits marcassins rayés", RIV, "insert", [], items=[IT("piglet", "big", count=4)], mood="danger"),
         S("La mère baisse la", RIV, "insert", [], items=BIG("sow"), mood="danger", camera="shake", sfx=["thud"]),
         S("Elle gratte le sol", RIV, "insert", [], items=BIG("sow"), mood="danger", camera="shake", sfx=["scratch"]),
         S("Tu te rappelles ce", "black", "wide", [], label="NE JAMAIS : / ENTRE LA MÈRE ET SES PETITS · COURIR · CRIER"),
         S("Tu passes doucement devant", RIV, "wide", [IN("scared", pos="left"), ME("sneak", pos="center")],
           items=[IT("sow")], mood="danger", camera="zoom_in"),
         S("Tu écartes les bras", RIV, "medium", [ME("strong", pos="center")], mood="danger", camera="zoom_in"),
         S("Et tu recules", RIV, "medium", [IN("scared", pos="left"), ME("strong", pos="right", facing="right")],
           mood="danger", sfx=["heartbeat"]),
         S("Un pas", RIV, "closeup", [ME("strong")], mood="danger", label="1"),
         S("Deux pas", RIV, "closeup", [ME("strong")], mood="danger", label="2"),
         S("Sans jamais lui tourner", RIV, "wide", [IN("scared", pos="far_left"), ME("strong", pos="left")],
           items=[IT("sow"), IT("piglet", count=4)], mood="danger", camera="zoom_out", sfx=["heartbeat"]),
     ], ["laie", "marcassins", "Sans jamais lui tourner le dos"]),

    ("Jour 2 · Devant elle",
     "La laie souffle fort par le nez. Elle fait un faux départ vers vous… puis s'arrête. Elle rassemble ses petits, et "
     "ils disparaissent dans les fougères. Vous restez plantés là, dix secondes, à trembler. Puis Inès éclate de rire. Un "
     "rire nerveux, qui se transforme en larmes. Elle s'accroche à ta veste. « [F:triste] T'étais devant moi. T'étais "
     "vraiment devant moi. » Tu ne sais pas quoi dire. Tu dis : « Règle numéro quatre : on ne discute pas quand je me "
     "mets devant. » Elle rit encore, en s'essuyant les yeux. Et pour la première fois, c'est elle qui te prend la main "
     "pour repartir.",
     [
         S("La laie souffle fort", RIV, "insert", [], items=BIG("sow"), mood="danger", camera="zoom_in", sfx=["wind"]),
         S("Elle fait un faux", RIV, "wide", [IN("scared", pos="far_left"), ME("strong", pos="left")],
           items=[IT("sow", "drive_across")], mood="danger", camera="shake", sfx=["run", "impact"]),
         S("puis s'arrête", RIV, "extreme", [ME("tremble")], mood="danger", sfx=["heartbeat"]),
         S("Elle rassemble ses petits", RIV, "wide", [], items=[IT("sow", "drive_across"), IT("piglet", "drive_across", count=4)],
           mood="morning", camera="pan_right"),
         S("Vous restez plantés là", RIV, "wide", [IN("tremble", pos="left"), ME("tremble", pos="right")], mood="morning",
           camera="zoom_out"),
         S("Puis Inès éclate de", RIV, "closeup", [IN("laugh")], mood="morning", sfx=["laugh"]),
         S("Un rire nerveux, qui", RIV, "closeup", [IN("cry")], mood="warm", camera="zoom_in"),
         S("Elle s'accroche à ta", RIV, "medium", [ME("surprised", pos="left"), IN("hug", pos="right")], mood="warm"),
         S("T'étais devant moi", RIV, "closeup", [IN("cry")], mood="warm", camera="zoom_in"),
         S("Tu ne sais pas", RIV, "closeup", [ME("nervous")], mood="warm"),
         S("Règle numéro quatre", RIV, "medium", [ME("smile", pos="left"), IN("cry", pos="right")], mood="warm",
           label="RÈGLE N°4 / ON NE DISCUTE PAS QUAND JE ME METS DEVANT"),
         S("Elle rit encore, en", RIV, "closeup", [IN("laugh")], mood="warm", fx=["hearts"]),
         S("Et pour la première", RIV, "wide", [IN("walk", pos="left"), ME("walk", pos="right")], mood="warm",
           camera="pan_right", label="ELLE TE PREND LA MAIN"),
     ], ["faux départ", "T'étais devant moi", "la main"]),

    ("Jour 2 · La cheville",
     "Pour suivre le ruisseau, il faut le traverser sur des rochers couverts de mousse. Tu passes. Inès passe. Le dernier "
     "rocher bouge. Son pied part. Elle tombe dans l'eau glacée jusqu'à la taille, et sa cheville se tord dans un "
     "craquement horrible. Elle hurle. Tu la sors de l'eau. Elle est trempée, elle claque des dents, sa cheville gonfle à "
     "vue d'œil. Trois heures sans chaleur, la règle. Tu enlèves ton sweat, tu le lui mets. Tu lui enlèves ses "
     "chaussettes mouillées, tu les remplaces par les tiennes. Elle te regarde faire sans rien dire. Puis tu la prends sur "
     "ton dos. Elle pèse plus lourd que le projecteur du lycée. Tu ne dis rien. Tu avances.",
     [
         S("Pour suivre le ruisseau", RIV, "wide", [ME("walk", pos="left"), IN("walk", pos="right")], items=[IT("mossy_rocks")],
           mood="gloomy", tag="JOUR 2 · 15h40 · 5 °C"),
         S("Tu passes", RIV, "medium", [ME("jump", pos="center")], items=[IT("mossy_rocks")], sfx=["boing"]),
         S("Inès passe", RIV, "medium", [IN("jump", pos="center")], items=[IT("mossy_rocks")], sfx=["boing"]),
         S("Le dernier rocher bouge", RIV, "insert", [], items=BIG("mossy_rocks"), camera="shake"),
         S("Son pied part", RIV, "closeup", [IN("fall")], camera="shake", fx=["speed_lines"]),
         S("Elle tombe dans l'eau", RIV, "wide", [IN("fall", pos="center")], camera="shake", fx=["flash"], sfx=["splash"]),
         S("et sa cheville se", RIV, "extreme", [IN("scared")], camera="shake", sfx=["crunch", "impact"]),
         S("Elle hurle", "black", "wide", [], big="CRAC", sfx=["boom"]),
         S("Tu la sors de", RIV, "medium", [ME("carry", pos="left"), IN("tremble", pos="right")], mood="gloomy", sfx=["splash"]),
         S("Elle est trempée, elle", RIV, "closeup", [IN("tremble")], mood="gloomy", fx=["rain"]),
         S("sa cheville gonfle à", RIV, "insert", [], items=BIG("ankle_swollen"), mood="gloomy", camera="zoom_in"),
         S("Trois heures sans chaleur", "black", "wide", [], big="3 H SANS CHALEUR", sfx=["tick"]),
         S("Tu enlèves ton sweat", RIV, "medium", [ME("give", pos="left", holding="sweater"), IN("tremble", pos="right")],
           mood="warm"),
         S("Tu lui enlèves ses", RIV, "insert", [], items=BIG("socks"), mood="warm"),
         S("Elle te regarde faire", RIV, "closeup", [IN("sad")], mood="warm", camera="zoom_in"),
         S("Puis tu la prends", F, "wide", [ME("carry", pos="center", holding="ines_back")], mood="sunset", camera="pan_right"),
         S("Elle pèse plus lourd", F, "medium", [ME("tired", pos="center", holding="ines_back")], mood="sunset", fx=["sweat"]),
         S("Tu ne dis rien", F, "wide", [ME("carry", pos="center", holding="ines_back", move="cross")], mood="sunset",
           camera="zoom_out", sfx=["footsteps"]),
     ], ["rochers", "cheville", "sur ton dos"]),

    # ---------------- NUIT 2 ----------------
    ("Nuit 2 · Vérité",
     "Vous trouvez un creux sous des racines géantes. Tu refais tout ce qu'elle t'a appris : branches en biais, aiguilles "
     "au sol, écorce de bouleau. Le feu prend du premier coup. Inès sourit faiblement. « [F:triste] Tu vois que t'écoutes "
     "quand je parle. » Elle a mal. Elle a faim. Il vous reste une barre de céréales et le fond du paquet de chips. Tu lui "
     "donnes les chips. Elle te donne la moitié. Puis elle sort son caillou. « [F] Action ou vérité. C'est mon tour de "
     "choisir pour moi. » Elle prend une grande inspiration. « [F] Vérité. » Le vent se lève d'un coup. Les flammes se "
     "couchent. Et au loin, le tonnerre gronde.",
     [
         S("Vous trouvez un creux", CAMP, "wide", [ME("carry", pos="center", holding="ines_back")], items=[IT("giant_roots")],
           mood="night", camera="zoom_in", tag="NUIT 2 · 19h00 · 3 °C"),
         S("Tu refais tout ce", CAMP, "medium", [ME("place", pos="center", holding="branch")], mood="night", sfx=["scratch"]),
         S("aiguilles au sol, écorce", CAMP, "insert", [], items=BIG("birch_bark"), mood="night"),
         S("Le feu prend du", CAMP, "insert", [], items=BIG("campfire"), mood="warm", fx=["fire"], sfx=["sparkle"]),
         S("Inès sourit faiblement", CAMP, "closeup", [IN("smile")], mood="warm"),
         S("Tu vois que t'écoutes", CAMP, "medium", [ME("smile", pos="left"), IN("sit_talk", pos="right")],
           items=[IT("campfire")], mood="warm"),
         S("Elle a mal", CAMP, "closeup", [IN("sad")], mood="warm", tag="VIVRES : 1 BARRE · FOND DE CHIPS"),
         S("Il vous reste une", CAMP, "insert", [], items=[IT("cereal_bar", "big"), IT("chips_bag", "big")], mood="warm",
           camera="zoom_in"),
         S("Tu lui donnes les", CAMP, "medium", [ME("give", pos="left", holding="chips_bag"), IN("sit", pos="right")], mood="warm"),
         S("Elle te donne la", CAMP, "medium", [ME("smile", pos="left"), IN("give", pos="right", holding="chips_bag")],
           mood="warm", fx=["hearts"]),
         S("Puis elle sort son", CAMP, "insert", [], items=BIG("pebble"), mood="warm", camera="zoom_in"),
         S("Action ou vérité", CAMP, "closeup", [IN("talk")], mood="warm", label="ACTION OU VÉRITÉ · NUIT 2"),
         S("Elle prend une grande", CAMP, "extreme", [IN("nervous")], mood="warm", sfx=["heartbeat"]),
         S("Vérité", "black", "wide", [], big="VÉRITÉ"),
         S("Le vent se lève", CAMP, "wide", [ME("shock", pos="left"), IN("scared", pos="right")], items=[IT("campfire")],
           mood="night", camera="shake", sfx=["wind"]),
         S("Les flammes se couchent", CAMP, "insert", [], items=BIG("campfire"), mood="night", fx=["rain"], camera="shake"),
         S("Et au loin, le", FSTORM, "wide", [], mood="night", fx=["lightning", "rain"], camera="tilt_up", sfx=["boom"]),
     ], ["racines", "Vérité", "tonnerre"]),

    ("Nuit 2 · L'arbre",
     "L'orage tape sur les sapins. Le feu vient de mourir. Il fait quatre degrés, et Inès te tend la dernière barre de "
     "céréales. Elle la casse en deux, te donne le plus gros morceau. « [F:peur] Il faut que je te dise un truc. Avant "
     "qu'ils nous retrouvent. » Elle ouvre la bouche… Et un craquement énorme déchire la nuit. Un sapin, à vingt mètres, "
     "s'écrase dans un fracas de branches. Le sol tremble. Inès se jette contre toi. Vous restez serrés sous les racines, "
     "pendant que la tempête arrache la forêt autour de vous. Le reste de la nuit, personne ne parle. Mais sa main ne "
     "lâche pas la tienne.",
     [
         S("L'orage tape sur les", STORM, "wide", [ME("tremble", pos="left"), IN("tremble", pos="right")], mood="night",
           fx=["rain", "lightning"], camera="shake", sfx=["boom"], tag="NUIT 2 · 23h40 · 4 °C"),
         S("Le feu vient de", STORM, "insert", [], items=BIG("campfire_dead"), mood="night", fx=["rain"]),
         S("Il fait quatre degrés", STORM, "closeup", [ME("tremble")], mood="night", fx=["rain"]),
         S("Elle la casse en", STORM, "medium", [ME("sad", pos="left"), IN("give", pos="right", holding="cereal_bar")],
           mood="night", fx=["rain"], sfx=["crunch"], tag="VIVRES : 0"),
         S("Il faut que je", STORM, "closeup", [IN("scared")], mood="night", fx=["rain"], camera="zoom_in"),
         S("Elle ouvre la bouche", CAMP, "extreme", [IN("talk")], mood="night", sfx=["heartbeat"]),
         S("Et un craquement énorme", F, "wide", [], items=[IT("falling_pine", "fall")], mood="night", fx=["lightning"],
           camera="shake", sfx=["boom", "impact"]),
         S("Un sapin, à vingt", FSTORM, "wide", [], items=[IT("falling_pine", "fall")], mood="night", fx=["rain"], camera="shake",
           sfx=["thud"]),
         S("Le sol tremble", CAMP, "medium", [ME("shock", pos="left"), IN("scared", pos="right")], mood="night", camera="shake"),
         S("Inès se jette contre", CAMP, "medium", [ME("hug", pos="left"), IN("hug", pos="right")], mood="night",
           camera="zoom_in", sfx=["thud"]),
         S("Vous restez serrés sous", STORM, "wide", [ME("hug", pos="left"), IN("hug", pos="right")], items=[IT("giant_roots")],
           mood="night", fx=["rain", "lightning"], camera="zoom_out", sfx=["wind"]),
         S("Le reste de la", STORM, "wide", [ME("sit", pos="left"), IN("sleep", pos="right")], mood="night", fx=["rain"],
           camera="zoom_out"),
         S("Mais sa main ne", CAMP, "insert", [], items=BIG("hands_holding"), mood="warm", camera="zoom_in", fx=["hearts"]),
     ], ["craquement", "Le sol tremble", "sa main"]),

    # ---------------- JOUR 3 ----------------
    ("Jour 3 · La boussole folle",
     "Au matin, la forêt est dévastée. Des arbres couchés partout. Et le ruisseau… n'est plus un ruisseau. C'est une "
     "rivière en crue, marron, qui arrache tout. Impossible de la suivre. Impossible de la traverser. Inès a de la fièvre. "
     "Sa cheville est violette. Elle n'a plus mangé depuis hier. Tu sors la boussole de son grand-père. « Elle n'a jamais "
     "perdu personne. » Tu regardes la carte trempée : au nord, une route forestière. Tu tournes, la boussole tourne. Tu "
     "marches vers le nord pendant une heure… et tu retombes sur votre abri. Le même. Impossible. Soit la boussole est "
     "cassée. Soit c'est toi.",
     [
         S("Au matin, la forêt", F, "wide", [], items=[IT("fallen_pine", count=3)], mood="gloomy", camera="pan_right",
           tag="JOUR 3 · 7h20 · 2 °C"),
         S("Des arbres couchés partout", F, "wide", [ME("look_around", pos="center")], items=[IT("fallen_pine", count=2)],
           mood="gloomy", camera="zoom_out"),
         S("Et le ruisseau", FLOOD, "wide", [], mood="gloomy", camera="zoom_in", sfx=["splash"]),
         S("C'est une rivière en", FLOOD, "wide", [ME("shock", pos="left")], mood="gloomy", camera="shake", sfx=["wind", "splash"]),
         S("Impossible de la suivre", "black", "wide", [], big="IMPOSSIBLE"),
         S("Inès a de la", CAMP, "closeup", [IN("lie_sad")], mood="gloomy", fx=["sweat"]),
         S("Sa cheville est violette", CAMP, "insert", [], items=BIG("ankle_swollen"), mood="gloomy"),
         S("Elle n'a plus mangé", CAMP, "wide", [ME("sad", pos="left"), IN("lie_sad", pos="right")], mood="gloomy",
           tag="VIVRES : 0"),
         S("Tu sors la boussole", CAMP, "medium", [ME("read", pos="center", holding="compass")], mood="gloomy", camera="zoom_in"),
         S("Elle n'a jamais perdu", CAMP, "insert", [], items=BIG("compass"), mood="warm"),
         S("Tu regardes la carte", CAMP, "insert", [], items=BIG("map", "NORD : ROUTE"), camera="zoom_in"),
         S("Tu tournes, la boussole", F, "insert", [], items=BIG("compass_spin"), sfx=["tick"]),
         S("Tu marches vers le", F, "wide", [ME("walk", pos="center", holding="compass", move="cross")], mood="gloomy",
           camera="pan_right", fx=["clock"]),
         S("et tu retombes sur", CAMP, "wide", [ME("shock", pos="center")], items=[IT("giant_roots")], mood="gloomy",
           camera="zoom_in", sfx=["impact"]),
         S("Le même", CAMP, "closeup", [ME("shock")], fx=["exclamation"]),
         S("Soit la boussole est", CAMP, "insert", [], items=BIG("compass_spin")),
         S("Soit c'est toi", CAMP, "extreme", [ME("think")], thought="?", sfx=["heartbeat"]),
     ], ["rivière en crue", "boussole", "Soit c'est toi"]),

    ("Jour 3 · L'aimant",
     "Tu poses la boussole sur un rocher, et tu la regardes. L'aiguille indique le nord. Tu poses ton sac à côté. "
     "L'aiguille bouge. Tu enlèves le sac, elle revient. Tu remets le sac, elle repart. Tu fouilles le sac. Et tu trouves "
     "ton téléphone, mort depuis deux jours, dans sa coque à rabat. Une coque qui ferme avec un aimant. Un aimant tout "
     "près d'une boussole, ça la rend complètement folle. Depuis le premier jour, tu portais la boussole dans la même "
     "poche que ton téléphone. Elle ne vous a jamais menti. C'est toi qui l'as trompée. Tu jettes la coque. L'aiguille se "
     "stabilise. Plein nord. La route.",
     [
         S("Tu poses la boussole", CAMP, "medium", [ME("place", pos="center", holding="compass")], mood="gloomy",
           tag="JOUR 3 · 9h00"),
         S("L'aiguille indique le", CAMP, "insert", [], items=BIG("compass", "N"), camera="zoom_in"),
         S("Tu poses ton sac", CAMP, "insert", [], items=[IT("compass", "big"), IT("backpack")], sfx=["thud"]),
         S("L'aiguille bouge", CAMP, "insert", [], items=BIG("compass_spin"), camera="shake", sfx=["tick"]),
         S("Tu enlèves le sac", CAMP, "insert", [], items=BIG("compass", "N"), sfx=["whoosh"]),
         S("Tu remets le sac", CAMP, "insert", [], items=BIG("compass_spin"), sfx=["whoosh2"]),
         S("Tu fouilles le sac", CAMP, "medium", [ME("look_around", pos="center", holding="backpack")], mood="gloomy"),
         S("Et tu trouves ton", CAMP, "insert", [], items=BIG("phone_flip_case"), camera="zoom_in", sfx=["ding"]),
         S("Une coque qui ferme", CAMP, "insert", [], items=BIG("magnet"), camera="zoom_in", sfx=["magic"]),
         S("Un aimant tout près", "black", "wide", [], label="UN AIMANT / REND UNE BOUSSOLE FOLLE"),
         S("Depuis le premier jour", F, "wide", [ME("walk", pos="center", holding="phone_battery")], mood="flashback",
           camera="pan_right"),
         S("Elle ne vous a", CAMP, "closeup", [ME("facepalm")], mood="gloomy"),
         S("C'est toi qui l'as", CAMP, "extreme", [ME("sad")], mood="gloomy"),
         S("Tu jettes la coque", CAMP, "medium", [ME("push", pos="center")], items=[IT("phone_flip_case", "fly_across")],
           camera="shake", sfx=["whoosh"]),
         S("L'aiguille se stabilise", CAMP, "insert", [], items=BIG("compass", "N"), mood="hope", camera="zoom_in", sfx=["sparkle"]),
         S("Plein nord. La route", F, "wide", [ME("strong", pos="center")], mood="hope", camera="tilt_up", label="NORD = LA ROUTE"),
     ], ["aimant", "complètement folle", "Plein nord"]),

    ("Jour 3 · Le secret",
     "Tu portes Inès sur ton dos. Elle a les bras autour de ton cou et le front brûlant contre ta nuque. Tu comptes tes "
     "pas pour ne pas t'arrêter. Mille. Deux mille. Elle murmure : « [F:triste] Je dois te dire mon truc. Avant. » Tu lui "
     "dis d'économiser ses forces. Elle insiste. « [F:triste] Le raccourci, le premier jour… je savais que c'était pas un "
     "raccourci. » Tu t'arrêtes. « [F:triste] Je voulais juste… une heure. Une heure toute seule avec toi. Parce que "
     "lundi, je déménage. À Marseille. Mes parents l'ont décidé il y a un mois. C'était ma dernière sortie avec la classe. "
     "Ma dernière chance. Et après… le brouillard est arrivé, et on s'est vraiment perdus. Pardon. »",
     [
         S("Tu portes Inès sur", F, "wide", [ME("carry", pos="center", holding="ines_back", move="cross")], mood="hope",
           camera="pan_right", sfx=["footsteps"], tag="JOUR 3 · 10h40"),
         S("Elle a les bras", F, "closeup", [ME("tired", holding="ines_back")], mood="hope", fx=["sweat"]),
         S("Tu comptes tes pas", F, "medium", [ME("carry", pos="center", holding="ines_back")], mood="hope"),
         S("Mille", "black", "wide", [], big="1 000"),
         S("Deux mille", "black", "wide", [], big="2 000"),
         S("Elle murmure", F, "closeup", [IN("whisper")], mood="warm"),
         S("Tu lui dis d'économiser", F, "closeup", [ME("talk", holding="ines_back")], mood="warm"),
         S("Le raccourci, le premier", TRAIL, "wide", [IN("point", pos="left"), ME("walk", pos="right")], mood="flashback",
           camera="zoom_in"),
         S("Tu t'arrêtes", F, "medium", [ME("shock", pos="center", holding="ines_back")], mood="warm", sfx=["impact"]),
         S("Je voulais juste… une", F, "closeup", [IN("cry")], mood="warm", camera="zoom_in"),
         S("Parce que lundi, je", "black", "wide", [], big="LUNDI : MARSEILLE", sfx=["sad"]),
         S("Mes parents l'ont décidé", F, "closeup", [IN("cry")], mood="warm"),
         S("C'était ma dernière sortie", TRAIL, "wide", [KID("walk", pos="left"), IN("sad", pos="right")], mood="flashback"),
         S("Ma dernière chance", F, "extreme", [IN("cry")], mood="warm"),
         S("Et après… le brouillard", FOG, "wide", [ME("walk", pos="left"), IN("walk", pos="right")], mood="gloomy"),
         S("Pardon", F, "closeup", [IN("cry")], mood="warm", camera="zoom_in"),
     ], ["je savais", "je déménage", "Pardon"]),

    ("Jour 3 · Ta vérité",
     "Alors c'est ça. Elle ne voulait pas qu'on vous retrouve. Pas parce qu'elle était bien perdue. Parce que dès qu'on "
     "vous retrouverait, tout s'arrêterait. Le feu, la couverture, l'action ou vérité. Toi. Tu repars. Tu ne sais pas quoi "
     "répondre, alors tu dis la vérité. Celle que tu lui as refusée le premier soir. « Je te regarde en cours… parce que "
     "depuis la rentrée, c'est la seule chose que j'ai envie de regarder. » Silence. Puis tu sens qu'elle sourit contre "
     "ton cou. « [F] T'as mis trois jours à répondre. » « T'avais dit action ou vérité. T'avais pas dit quand. »",
     [
         S("Alors c'est ça", F, "closeup", [ME("think", holding="ines_back")], mood="warm", tag="JOUR 3 · 10h45"),
         S("Elle ne voulait pas", F, "wide", [ME("carry", pos="center", holding="ines_back")], mood="warm", camera="zoom_out"),
         S("Parce que dès qu'on", CAMP, "insert", [], items=BIG("campfire"), mood="flashback"),
         S("Le feu, la couverture", CAMP, "insert", [], items=BIG("survival_blanket"), mood="flashback"),
         S("l'action ou vérité", CAMP, "insert", [], items=BIG("pebble"), mood="flashback"),
         S("Toi", F, "closeup", [IN("sad")], mood="warm", camera="zoom_in"),
         S("Tu repars", F, "wide", [ME("carry", pos="center", holding="ines_back", move="cross")], mood="warm", sfx=["footsteps"]),
         S("Celle que tu lui", CAMP, "medium", [ME("nervous", pos="left"), IN("smile", pos="right")], mood="flashback"),
         S("Je te regarde en", F, "closeup", [ME("love", holding="ines_back")], mood="warm", camera="zoom_in"),
         S("depuis la rentrée, c'est", F, "medium", [ME("love", pos="center", holding="ines_back")], mood="warm", fx=["hearts"]),
         S("Silence", "black", "wide", [], big="…"),
         S("Puis tu sens qu'elle", F, "closeup", [IN("smile")], mood="warm", fx=["hearts"]),
         S("T'as mis trois jours", F, "closeup", [IN("laugh")], mood="warm", sfx=["laugh"]),
         S("T'avais dit action ou", F, "wide", [ME("happy", pos="center", holding="ines_back")], mood="hope",
           camera="zoom_out", label="TOI 2 · INÈS 1"),
     ], ["tout s'arrêterait", "la seule chose", "pas dit quand"]),

    ("Jour 3 · La route",
     "La forêt s'éclaircit. Tu entends un bruit que tu n'as pas entendu depuis trois jours. Un moteur. Puis un autre. Tu "
     "sors des arbres et tu tombes sur une route forestière, avec une camionnette de gendarmerie, deux pompiers, et "
     "monsieur Garnier, en larmes, qui n'a pas dormi depuis deux nuits. Tout le monde court. On vous enroule dans des "
     "couvertures. On emmène Inès sur un brancard. Avant que les portes de l'ambulance se ferment, elle te fait un signe. "
     "Elle mime une boussole. Puis elle pointe ton sac. Les portes claquent. La sirène s'allume. Et elle est partie.",
     [
         S("La forêt s'éclaircit", F, "wide", [ME("carry", pos="center", holding="ines_back")], mood="hope", camera="tilt_up",
           tag="JOUR 3 · 13h15"),
         S("Tu entends un bruit", F, "closeup", [ME("surprised", holding="ines_back")], mood="hope", fx=["exclamation"]),
         S("Un moteur", ROAD, "insert", [], items=BIG("police_van"), sfx=["horn"]),
         S("Tu sors des arbres", ROAD, "wide", [ME("carry", pos="left", holding="ines_back", move="enter_left"),
                                                 C("police", "shock", pos="right")], items=[IT("police_van"), IT("ambulance")],
           mood="hope", camera="zoom_out", sfx=["footsteps"]),
         S("deux pompiers, et monsieur", ROAD, "medium", [GAR("cry", pos="center")], mood="hope", camera="zoom_in"),
         S("Tout le monde court", ROAD, "wide", [C("police", "run", pos="left"), C("doctor", "run", pos="center"),
                                                  GAR("run", pos="right")], camera="shake", fx=["speed_lines"], sfx=["run"]),
         S("On vous enroule dans", ROAD, "medium", [ME("tired", pos="left", holding="blanket"), GAR("comfort", pos="right")]),
         S("On emmène Inès sur", ROAD, "wide", [C("doctor", "carry", pos="left"), IN("lie", pos="center")],
           items=[IT("stretcher"), IT("ambulance")], camera="pan_right"),
         S("Avant que les portes", ROAD, "medium", [IN("sad", pos="center")], items=[IT("ambulance")], camera="zoom_in"),
         S("Elle mime une boussole", ROAD, "closeup", [IN("point")], camera="zoom_in"),
         S("Puis elle pointe ton", ROAD, "insert", [], items=BIG("backpack"), camera="zoom_in"),
         S("Les portes claquent", ROAD, "insert", [], items=BIG("ambulance"), camera="shake", sfx=["door"]),
         S("La sirène s'allume", ROAD, "wide", [], items=[IT("ambulance", "drive_across")], fx=["red_alert"], sfx=["alarm"]),
         S("Et elle est partie", ROAD, "wide", [ME("sad", pos="center", holding="blanket")], mood="gloomy", camera="zoom_out"),
     ], ["route forestière", "boussole", "partie"]),

    ("Lundi · La lettre",
     "Lundi matin. La salle de classe. La chaise d'Inès est vide. Son nom a déjà disparu de la liste d'appel. Tout le "
     "monde te pose des questions sur le sanglier, sur l'orage, sur la boussole. Toi, tu n'écoutes rien. Tu ouvres ton "
     "sac, comme elle t'a montré. Tout au fond, dans une poche que tu n'avais jamais ouverte, il y a la boussole de son "
     "grand-père. Elle l'avait glissée là pendant que les pompiers vous séparaient. Et dessous, une page arrachée de son "
     "carnet, le fameux carnet privé. Tu la déplies. Il y a une adresse à Marseille, à huit cents kilomètres. Et une seule "
     "phrase : « [F] Elle n'a jamais perdu personne. Viens me retrouver. »",
     [
         S("Lundi matin", CLASS, "wide", [KID("sit_talk", pos="left"), ME("sit", pos="center"), KID("sit_talk", pos="right")],
           mood="morning", camera="pan_right", sfx=["bell"], tag="LUNDI · 8h00"),
         S("La chaise d'Inès est", CLASS, "insert", [], items=BIG("chair"), mood="gloomy", camera="zoom_in"),
         S("Son nom a déjà", CLASS, "insert", [], items=BIG("paper", "INÈS ✗"), mood="gloomy"),
         S("Tout le monde te", CLASS, "wide", [KID("talk", pos="left"), ME("sad", pos="center"), KID("point", pos="right")],
           camera="zoom_in", sfx=["ooh"]),
         S("Toi, tu n'écoutes rien", CLASS, "closeup", [ME("sad")], mood="gloomy"),
         S("Tu ouvres ton sac", CLASS, "medium", [ME("read", pos="center", holding="backpack")], camera="zoom_in"),
         S("Tout au fond, dans", CLASS, "insert", [], items=BIG("backpack"), camera="zoom_in"),
         S("il y a la", CLASS, "insert", [], items=BIG("compass"), mood="warm", sfx=["sparkle"]),
         S("Elle l'avait glissée là", ROAD, "medium", [IN("place", pos="center", holding="compass")], mood="flashback"),
         S("Et dessous, une page", CLASS, "insert", [], items=BIG("torn_page"), camera="zoom_in"),
         S("Tu la déplies", CLASS, "closeup", [ME("read", holding="torn_page")], mood="warm"),
         S("Il y a une", CLASS, "insert", [], items=BIG("torn_page", "MARSEILLE"), camera="zoom_in"),
         S("à huit cents kilomètres", "black", "wide", [], big="800 KM"),
         S("Et une seule phrase", CLASS, "extreme", [ME("shock")], sfx=["heartbeat"]),
         S("Elle n'a jamais perdu", CLASS, "insert", [], items=BIG("torn_page", "VIENS ME RETROUVER"), mood="warm",
           camera="zoom_in"),
         S("Viens me retrouver", CLASS, "closeup", [ME("love")], mood="warm", fx=["hearts"]),
     ], ["chaise", "boussole", "Viens me retrouver"]),

    ("La suite",
     "Alors toi, tu ferais quoi ? Tu prendrais le train tout seul pour huit cents kilomètres avec une boussole et une "
     "adresse ? Ou tu la laisserais partir ? Dis-le en commentaire, je lis tout. Et abonne-toi, parce que dans le "
     "prochain épisode, tu vas devoir traverser la France pour la retrouver… et la boussole ne va pas t'emmener là où tu "
     "crois.",
     [
         S("Alors toi, tu ferais", CLASS, "medium", [ME("think", pos="center", holding="compass")], thought="?", camera="zoom_in"),
         S("Tu prendrais le train", "black", "wide", [], label="LE TRAIN ? / 800 KM"),
         S("Ou tu la laisserais", CLASS, "closeup", [ME("sad", holding="torn_page")], mood="gloomy"),
         S("Dis-le en commentaire", CLASS, "medium", [ME("point", pos="center")], label="DIS-LE EN COMMENTAIRE"),
         S("Et abonne-toi, parce que", CLASS, "wide", [ME("wave", pos="center")], label="ABONNE-TOI", sfx=["ding"]),
         S("tu vas devoir traverser", "black", "wide", [], big="ÉPISODE 2"),
         S("et la boussole ne", CLASS, "insert", [], items=BIG("compass_spin"), mood="danger", camera="zoom_in", sfx=["heartbeat"]),
     ], ["commentaire", "abonne-toi", "épisode"]),
]

# Short d'annonce (accroche de la longue)
short_scenes = [
    ("L'orage tape sur les sapins. Le feu vient de mourir. Et ta crush te tend la toute dernière barre de céréales.", [
        S("L'orage tape sur les", STORM, "wide", [ME("tremble", pos="left"), IN("tremble", pos="right")], mood="night",
          fx=["rain", "lightning"], camera="shake", tag="NUIT 2 · 4 °C"),
        S("Le feu vient de", STORM, "insert", [], items=BIG("campfire_dead"), mood="night", fx=["rain"]),
        S("Et ta crush te", STORM, "medium", [ME("sad", pos="left"), IN("give", pos="right", holding="cereal_bar")], focus=1,
          mood="night", fx=["rain"], tag="VIVRES : 1 BARRE"),
    ], ["dernière barre"]),
    ("Elle te dit : « [F:peur] Il faut que je te dise un truc. Avant qu'ils nous retrouvent. »", [
        S("Elle te dit", STORM, "closeup", [IN("scared")], mood="night", fx=["rain"], camera="zoom_in"),
        S("Avant qu'ils nous retrouvent", CAMP, "extreme", [IN("scared")], mood="night", sfx=["heartbeat"]),
    ], ["Avant"]),
    ("Avant. Pas « si ». Elle avait peur qu'on vous retrouve. Pourquoi ? Toute l'histoire est en vidéo longue sur la chaîne.", [
        S("Avant. Pas « si »", "black", "wide", [], big="AVANT ?"),
        S("Elle avait peur qu'on", STORM, "wide", [ME("think", pos="left"), IN("cower", pos="right")], mood="night",
          fx=["rain", "lightning"], thought="?"),
        S("Toute l'histoire est en", FOG, "wide", [ME("walk", pos="left"), IN("walk", pos="right")], mood="gloomy",
          label="VIDÉO LONGUE / SUR LA CHAÎNE"),
    ], ["Pourquoi", "vidéo longue"]),
]

question = "Et si toi et ta crush étiez perdus dans la forêt ?"
script = {
    "question": question,
    "scenes": [{"time_label": t, "narration": n, "shots": sh, "keywords": kw,
                "highlight": t.split(" · ")[-1] in ("L'orage", "La laie", "L'arbre", "Le secret")}
               for t, n, sh, kw in scenes],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in short_scenes],
    "youtube_title": question,
    "youtube_description": (
        "Une sortie de classe dans les Vosges. Une course d'orientation par deux. Et le tirage au sort te met avec Inès, "
        "la fille qui ne t'a jamais dit plus de quatre mots. Un raccourci, du brouillard, un téléphone à 0 %… et trois "
        "jours pour survivre ensemble. Mais pourquoi Inès avait-elle peur qu'on vous retrouve ?\n\n"
        "Et toi, tu ferais quoi à la fin ? Dis-le en commentaire 👇\n\n0:00\n\n"
        "#EtSi #Crush #Survie #Histoire #Ifstorm"),
    "tags": ["et si", "crush", "perdus dans la forêt", "survie", "histoire", "animation", "action ou vérité",
             "boussole", "ifstorm", "toi et ta crush"],
    "short_title": "Elle avait peur qu'on nous retrouve… 😨 #Shorts",
    "thumbnail_text": "PERDUS",
    "thumbnail_thoughts": ["Il faut que je te dise un truc…"],
    "thumbnail_prompt": ("Cartoon illustration, dark pine forest at night in a thunderstorm, a teenage boy in a turquoise "
                         "hoodie and a teenage girl with a ponytail and hiking jacket huddled under a golden survival "
                         "blanket by a dying campfire, lightning in the sky, huge scared expressions, saturated colors, "
                         "no text."),
    "thumbnail_other_label": "TA CRUSH",
    "thumbnail_shot": S("", STORM, "wide", [ME("scared", pos="left"), IN("scared", pos="right")], mood="night",
                        fx=["rain", "lightning"]),
    "next_episode_teaser": "Tu dois traverser la France pour la retrouver",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/longue_foret")
out.mkdir(parents=True, exist_ok=True)
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for _, n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, _, s, _ in scenes)} plans, {words} mots, "
      f"{sum(len(n) for _, n, _, _ in scenes) + sum(len(n) for n, _, _ in short_scenes)} caractères (longue + Short)")
