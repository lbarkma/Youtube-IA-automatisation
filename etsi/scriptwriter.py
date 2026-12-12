"""Étape 2 : écriture du script (version longue + Short + métadonnées) via Claude."""

from __future__ import annotations

from pydantic import BaseModel

from .config import Config
from .llm import ask_structured
from .utils import log
from .models import AnimChar, AnimItem, AnimShot, Scene, ShortScene, VideoScript

WORDS_PER_MINUTE = {"fr": 190, "en": 190}  # rythme TikTok (débit mesuré sur les vidéos de référence : 180-220)

ANIM_GUIDE = """
ANIMATED SHOTS (2D puppet animation rendered by code, flat vector cartoon like the TikTok account Nexor: characters
seen in 3/4 profile, detailed everyday sets, tight framings, moody lighting). Every scene/short_scene has a list
`shots`: consecutive shots splitting its narration, one shot every ~{shot_seconds} seconds (about 6 to 8 spoken words).
Each shot shows LITERALLY what is said at that moment, as a concrete everyday situation acted out by the characters.
- says (MANDATORY): the 3 to 6 words of the narration this shot starts on, copied EXACTLY in order (same spelling,
  without the voice tag). The shot appears on screen exactly when the voice says them, so the image and the voice
  match. Shots follow the narration in order; the first shot of a scene starts on its first words.
- ONE SHOT PER DETAIL: every concrete thing the voice mentions is SEEN when it is said: an object (the controller he
  puts down, the 4 cookies, the cracked phone), a gesture (he gets up from his bed, she hangs up), a clothing detail
  (a yellow sweater → outfit "yellow"), a place (the bedroom, the street at night), another person (your mom calling →
  show your mom on the phone in her kitchen), a number or time (the clock showing 3:04), a message (insert of the phone
  screen with its text as label). A dialogue line shows the character who speaks it, in closeup or over_shoulder.
  A memory is shown in its own set with mood flashback. Never a generic shot (characters just sitting) while the
  voice describes something visible: max 1 such shot per scene, only for silence or a pause.
- bg (the set, drawn in detail): bedroom, bedroom_night, kitchen, living_room, bathroom, street, bus_stop, bus (inside
  a moving bus), city_night, school (classroom), hallway (lockers), cafeteria, office, hospital, lab, supermarket,
  party, cinema, stage, dark_room, park, beach, forest, snow, desert, rooftop, road, space, earth, ocean, future_city.
  Graphic sets, sparingly (max 1 shot in 6): black (with `big`), rays, red_alert, blue_rays, dark, plain.
- framing: wide (whole set, several characters), medium (character from the knees, cut by the edge of the frame),
  closeup (face and shoulders: reactions!), extreme (just the eyes: shock, realisation), over_shoulder (we see the
  other character over the hero's shoulder: dialogues), insert (one object in huge close-up: the phone screen, the
  broken console, the test paper). focus = index of the character the camera frames.
- chars (0-4). role "hero" is the viewer ("you", teal hoodie). Others: friend, mom, dad, sister, brother, girl, boy,
  grandma, grandpa, teacher, boss, doctor, scientist, police, baby, alien, robot, stranger (threatening, red glow), crowd.
  action: idle, walk, run, sneak, talk, sit_talk, wave, point, jump, celebrate, cheer, shock, scared, laugh, cry, sad,
  think, angry, love, sit, sleep, lie, fly, fall, float, dance, eat, drink, phone, read, write, type, play (video games,
  draws the TV and controller), tired, strong, facepalm, shrug, clap, hug, push, look_around, bow, shrink, grow.
  Sitting actions automatically get a chair, type/write/play a desk. pos: far_left, left, center, right, far_right.
  facing: auto (characters face each other). move: "", enter_left, enter_right, exit_left, exit_right, cross, approach,
  drop_in. holding: an item name in hand (phone, controller, book, cup, money, paper, key…) or "".
- items (0-3): DRAWN objects of the story, never emojis: {{name, place, count, label}}. name: console, console_broken,
  tv, laptop, phone, phone_cracked, desk, table, chair, bus, car, bike, cat, dog, pizza, burger, fries, bowl, glass, cup,
  cookie, cake, apple, book, paper, envelope, backpack, school_bag, clock, alarm_clock, calendar, money, coin, wallet,
  trophy, gift, crown, heart, heart_broken, brain, bulb, star, ghost, skull, fire, rocket, plane, boat, house, tree,
  sun, moon, earth, planet, cloud, ball, guitar, umbrella, mic, controller, key, syringe, headphones, bed, sofa, fridge,
  lamp, plant, door, trash. place: on_desk, on_table, ground, wall, behind, hand, drive_across (bus/car/bike passing),
  above_head, orbit, fall, rise, fly_across, pop (appears big in the middle), big. label = short text written on it
  ("2/20" on a paper, "LUNDI" on a calendar). Show each object IN CONTEXT: the console on a desk in the bedroom, the bus
  at the bus stop, the test paper on the school desk.
- camera: static, zoom_in, zoom_out, pan_left, pan_right, shake (impact), tilt_up, scroll (set scrolls: walking/running).
- mood: "" (normal), night, lamp (dark room, light on the face), sunset, flashback (memory: desaturated blue),
  dream, danger (pulsing red), gloomy (misery: cold blue), warm (tenderness: golden), morning (cold dawn), hope.
- fx (0-2): speed_lines, rain, snow, leaves, confetti, stars, hearts, money, fire, explosion, zzz, question,
  exclamation, idea, sweat, clock, flash.
- thought: bubble over the framed character with an item name or 1-2 words (what they imagine), else "".
- big: a shocking number shown huge in red on a black screen ("7", "24H", "1 000 000") with bg "black";
  label: short card text, lines separated by "/" ("SHE'S / 10", "DAY 3"); tag: corner tag ("DAY 1", "7:02 AM").
  At most one shot in five has big or label. ALL on-screen text (label, tag, big, thought, item labels) is written
  in the language of the narration.
- sfx (0-2, optional): extra sound effects (whoosh, pop, boing, impact, thud, ding, sparkle, scratch, laugh, ooh, aww,
  heartbeat, tick, alarm, boom, notif, cash, door, horn, sad, drumroll, splash, wind, glass, magic, gulp, crunch, type,
  game, bell, kiss). Common sounds are added automatically from actions and effects.
VARIETY RULES (mandatory): never the same bg more than 2 shots in a row; never the same framing twice in a row;
at least 40% of shots have 2 or more characters interacting; alternate wide / medium / closeup / over_shoulder /
insert; every shot changes something visible; one reaction closeup or extreme after each surprising sentence.
SHORTS THAT GO VIRAL (Bryan, 01/12, mandatory): (1) the very first shot is ACTION, never a title card or a still face;
(2) the stake stays on screen: every tag carries the countdown or the stake ("5:00 AM · 5 H LEFT", "€4.20 LEFT");
(3) at most ONE closeup or extreme in four shots: prefer wide and medium shots where characters DO something;
(4) mood carries the emotion with clear colours: misery or fear = gloomy or night, tenderness =
warm or sunset, joy = normal day; (5) emotions must read on a phone: sad characters use cry / sad / tremble (tears
are drawn), scared ones cower / scared / shield, and their dialogue tag carries the emotion (« [FA:triste] … »).
keywords: 1 to 4 words copied exactly from the narration, highlighted in yellow capitals in the captions.
"""

GUIDE_3D = """
LONG VERSION = 3D ANIMATION (toon-shaded 3D sets, characters with black round heads and big white eyes, like the
successful « TOI » channel videos). These rules OVERRIDE the variety rules above for `scenes` (not for short_scenes):
- ONE MAIN SET for most of the story (e.g. the whole story stuck in a car, an elevator, a classroom…), with 1 to 3
  secondary sets for flashbacks or the ending. Repeating the same bg for many shots in a row is GOOD here: variety
  comes from framing (wide / medium / closeup / over_shoulder / extreme / insert), focus, actions and expressions.
- 3D sets available: {sets}. Other bg names fall back to a neutral set, so prefer these.
- 3D roles available: {roles}. The crush is role "girl" (or "boy"). Name characters in the narration only.
- Extra actions in 3D: drive (hands on the wheel, in bg "car"), nervous (sweat + blush), blush.
- Objects drawn in 3D: {props}. Prefer them for items/holding.
- tag = time marker shown in a corner ("JOUR 1", "19h12", "VENDREDI") on the first shot of each scene.
- A new set, character or object that the story really needs can be used anyway: it will be added to the 3D library.
STORY SHAPE of the successful 3D long videos (follow it):
- ONE situation lived by "you" + your crush (named), stuck together over 3 days (JOUR 1, JOUR 2, JOUR 3), with
  precise time markers in the narration and in tag ("JOUR 1 · 19h12", "JOUR 2 · 3h04"…).
- 2 or 3 RUNNING GAGS set up early and paid off several times (an object, a habit, a catchphrase of the crush…).
- Rising stakes each day (hunger, cold, phone battery, a secret revealed…), small funny conflicts between you two.
- ONE sincere, quiet moment around two thirds (a confession, a fear shared), shot with closeups, no gag.
- A false misunderstanding near the end (you think she likes someone else / she thinks you lied), then a final twist
  that resolves it and lands the last running gag. End on a short punchline, not a moral.
- New camera angle every 2-3 seconds: alternate wide / medium / closeup / over_shoulder / extreme / insert.
- The crush and other characters SPEAK (tagged lines « [F] … ») often: real dialogue, not only narration.
"""

GUIDE_3D_SHORT = """
VERTICAL STORY (short_scenes) = 3D ANIMATION (toon-shaded 3D sets, characters with black round heads and big white
eyes, like the successful « TOI » channel videos), rendered in 9:16. For short_scenes:
- 3D sets available: {sets}. Other bg names fall back to a neutral set, so use these. bg "black" / "rays" /
  "red_alert" are flat full-screen cards for a big number (`big`) or a shock beat.
- 3D roles available: {roles}. Name characters in the narration only.
- Extra actions in 3D: drive (in bg "car"), nervous (sweat + blush), blush, snap.
- Objects drawn in 3D: {props}. Use them for items/holding: the viewer must SEE what the voice says.
- 1 or 2 main sets for the whole Short (variety comes from framing, actions, expressions and fx), plus flat cards.
- Each shot's `says` = the first 3 to 6 words of the narration it illustrates, copied exactly.
- All the Short rules still apply: action on frame 1, counter in `tag` on the first shot of each scene, a gag every
  5-8 seconds, loop ending, "YES or NO?".
"""

SYSTEM = {
    "fr": """Tu es scénariste pour la chaîne YouTube « {channel} », consacrée aux scénarios « Et si… ? », spécialiste du storytelling de rétention.
Persona du narrateur : {persona}
Tu écris pour l'oreille, au rythme TikTok : phrases de 3 à 12 mots, aucune phrase molle, une idée par phrase.
Tu racontes une HISTOIRE vécue par le spectateur, à la deuxième personne (« tu »), avec des situations concrètes
du quotidien (ta mère, ton pote, le prof, ton téléphone…), des rebondissements et une pointe d'humour.
Jamais de ton de documentaire ni de cours. Les chiffres restent exacts ; quand c'est spéculatif, tu le dis en trois mots.""",
    "en": """You are the scriptwriter for the YouTube channel "{channel}", dedicated to "What if…?" scenarios, an expert in retention storytelling.
Narrator persona: {persona}
You write for the ear at TikTok pace: 3 to 12 word sentences, one idea per sentence, nothing flat.
You tell a STORY lived by the viewer, in the second person ("you"), with concrete everyday situations
(your mom, your friend, the teacher, your phone…), twists and a touch of humor.
Never a documentary or lecture tone. Numbers stay accurate; when speculative, say so in three words.""",
}

PROMPT = {
    "fr": """Écris la vidéo complète pour la question : « {question} »

VERSION LONGUE (16:9), environ {words} mots de narration au total, en {scenes_min} à {scenes_max} scènes :
C'est UNE SEULE HISTOIRE CONTINUE, comme un épisode de série, pas une liste d'étapes ni un exposé :
1. PERSONNAGES : « tu » (le héros) + un personnage clé avec un prénom (ta crush, ton meilleur pote, ta sœur…)
   qui revient tout au long de l'histoire, + 2 à 4 personnages secondaires nommés (un pote, un prof, ta mère…).
   Privilégie les relations qui font réagir : ta crush, ton pote, ta famille, le lycée.
2. ACCROCHE (scène 1) : pose la question en une phrase, puis plonge dans une situation absurde et concrète
   avec une heure précise (« Il est 10h47, tu es… »). Une conséquence visible arrive en moins de 15 secondes.
   Pas de « bonjour », pas de présentation de la chaîne.
3. DÉROULÉ : une suite de mini-scènes du quotidien (cours, cantine, bus, soirée, maison) qui avancent dans le temps
   (heures précises ou « Jour 1 », « Jour 3 », « Jour 10 ») ; time_label = ce repère. Chaque scène apporte un
   problème, un gag ou un rebondissement, et finit sur une boucle ouverte. Des gags reviennent (running gags).
   Mets un peu de dialogue court entre guillemets (répliques des personnages).
4. ARC ÉMOTIONNEL : la relation avec le personnage clé évolue (gêne → complicité → moment fort).
5. FIN : un retournement émotionnel qui recadre toute l'histoire, puis une question directe au spectateur
   pour qu'il réponde en commentaire (« Et toi, tu aurais fait quoi ? »), puis annonce la prochaine question
   (next_episode_teaser) et invite à s'abonner.
Reste tous publics et monétisable : pas de nudité, pas de sous-entendu sexuel, pas d'humour scatologique.
Pour chaque scène, donne ses plans animés (shots, voir le guide ANIMATED SHOTS), soit environ {shots} plans au total.
Marque highlight=true sur les 3 ou 4 scènes les plus spectaculaires.

HISTOIRE VERTICALE (9:16, publiée en Short YouTube et sur TikTok), environ {short_words} mots, en {short_min} à {short_max}
short_scenes de 1 à 3 phrases chacune. C'est une vidéo COMPLÈTE et autonome, pas une bande-annonce :
- LA QUESTION DÈS LA 1re SECONDE : la toute première phrase est exactement la question « Et si tu… ? » (moins
  d'une seconde et demie à l'oral, aucun mot avant), pendant que l'image bouge déjà ;
- L'IMAGE 1 EST DE L'ACTION, JAMAIS UN CARTON : le premier plan bouge déjà (pas de `big`, pas de `label`, pas de fond
  noir dans les 2 premières short_scenes) ; le titre « Et si… » est incrusté automatiquement par-dessus ;
- RÈGLE DES 20 000 VUES (Bryan, 11/12, obligatoire ; nos Shorts à plus de 20 000 vues font tous ça) :
  · CHOC DÈS LA 1re SECONDE : la phrase qui suit la question montre tout de suite le pouvoir en action de façon
    spectaculaire, ou un danger avec une heure précise. Jamais un réveil banal, une routine, une heure seule ou
    un plan vide au début (« Ton réveil sonne… » = interdit ; « Ta mère hurle. Tu claques des doigts. Silence
    total. » = bien) ;
  · IMAGE FORTE AVANT 3 SECONDES : un des 3 premiers plans montre une image qu'on n'a jamais vue (une tasse qui
    flotte, un chat figé en plein saut, un cœur plat) ;
  · ÇA BOUGE TOUT DE SUITE : la 1re short_scene a 3 ou 4 plans courts (un toutes les 0,5 à 1 seconde, 2 à 4 mots
    de `says` chacun, exception à la règle des 3 à 6 mots), jamais le même plan fixe plus d'une seconde et demie au début ;
  · ÇA MONTE toutes les 10 secondes environ (pouvoir plus fort, enjeu plus gros), avec un retournement avant la fin ;
  · TEST : quelqu'un qui n'a jamais vu la chaîne regarde les 3 premières secondes sans le son. S'il ne comprend
    pas l'idée ET le pouvoir ou le danger, réécris le début ;
- un COMPTEUR VISIBLE qui monte pendant toute la vidéo dans le `tag` de chaque plan (heure « 7h02 » → « 23h59 »,
  « JOUR 1 » → « JOUR 30 », pensées entendues, euros gagnés…) : on reste pour voir où il s'arrête ;
- une vraie histoire vécue par « tu » (toi + ton pouvoir, ou toi + ta crush) : situations du quotidien, montée en
  puissance, rebondissement ; un gag ou une surprise toutes les 5 à 8 secondes, moins d'explications, plus de chutes ;
- FIN = un choix à deux options à commenter (« Tu prendrais ce pouvoir ? OUI ou NON ? », ou « A : … B : … »), et la dernière phrase se raccroche à la
  première pour que le Short BOUCLE (le dernier plan ressemble au premier). Jamais « abonne-toi pour la partie 2 »
  si cette partie 2 n'existe pas.
Chaque short_scene a 1 à 3 shots (la 1re en a 3 ou 4 très courts ; ensuite un toutes les ~{short_shot_seconds} secondes), soit environ {short_shots} plans au total.

VOIX DES PERSONNAGES : le narrateur et « tu » (le héros) ont la voix principale. Quand UN AUTRE personnage parle,
écris sa réplique entre guillemets avec une balise de voix juste après « : « [F] … » fille ou ado, « [FA] … » femme
adulte (mère, prof), « [G] … » garçon ou ado, « [H] … » homme adulte (père, prof), « [V] … » personne âgée.
Ex. : Ta mère te sourit : « [FA] Bien dormi, mon chéri ? » Les répliques du héros n'ont pas de balise.
Personnage triste, épuisé ou qui pleure : ajoute « :triste » (« [FA:triste] … ») ; apeuré : « :peur ».
ÉMOTION DE LA VOIX OFF (Eleven v4) : avant une phrase forte, place une balise de jeu en anglais minuscule entre
crochets, jamais affichée : [whispers], [nervous], [scared], [gasps], [shouting], [excited], [sad], [curious],
[menacing]. Ex. : « [whispers] Tu ouvres la porte… [gasps] [shouting] Il est DERRIÈRE toi ! » 3 à 8 par vidéo,
sur les moments de tension, de surprise et de révélation (jamais deux phrases de suite avec la même).
Répliques courtes (2 à 10 mots), 2 à 5 dans la vidéo.

MÉTADONNÉES (en français) :
- youtube_title : 70 caractères max, intrigant, commence par « Et si ».
- short_title : 4 à 8 mots, un mot en MAJUSCULES, un emoji, finit par « #Shorts »
  (ex. « Et si tu entendais TOUTES les pensées ? 🧠 #Shorts ») ; pas de remplissage du type « pendant 24 h ».
- youtube_description : 3 à 5 phrases accrocheuses, puis une ligne vide, puis des chapitres au format
  « 0:00 Titre » ne mettant QUE « 0:00 » pour le premier (les autres horodatages seront ajoutés automatiquement,
  donc écris uniquement la ligne « 0:00 Introduction »), puis 3 hashtags.
- tags : 10 à 15 mots-clés.
MINIATURE : elle est vue AVANT le titre, par quelqu'un qui fait défiler. Elle doit se comprendre seule,
sans le titre : en une seconde on voit le pouvoir ou la situation, et on a envie de savoir la suite.
- thumbnail_text : 1 à 3 mots en MAJUSCULES qui nomment le concept du point de vue du héros
  (ex. pour lire dans les pensées : « J'ENTENDS TOUT », « IL MENT », « TROP DE VOIX ») ; jamais une
  référence que seul le titre explique.
- thumbnail_thoughts : 1 à 8 pensées très courtes (1 à 3 mots) qui MONTRENT le concept et intriguent
  (ex. « MENTEUR », « VIRÉ. », « JE L'AIME », « ??? »). Une par personnage secondaire, dans l'ordre des
  personnages ; si le héros est seul, elles l'entourent (6 à 8 bulles = il est submergé).
- thumbnail_prompt (EN ANGLAIS) : l'illustration de la miniature, façon chaînes « Et si » virales : 1 ou 2 personnages
  en GROS PLAN, émotions exagérées (choc, rougeur, sueur), couleurs saturées, décor de la scène la plus forte de
  l'histoire (ex. split-screen en diagonale, « Jour 1 » / « Jour 10 », deux lieux). Écris « the hero » pour le héros,
  placé à GAUCHE ; l'autre personnage (décris-le : âge, cheveux, tenue NORMALE et couverte) à DROITE ;
  une bulle de pensée blanche VIDE par pensée de thumbnail_thoughts. Pas de texte dans l'image.
  Tous publics : jamais de nudité, de pose suggestive, de toilettes ou de pipi.
- thumbnail_other_label : étiquette du 2e personnage en MAJUSCULES (« TA CRUSH », « TON PROF », « TA MÈRE ») ou "".
- thumbnail_shot : plan unique avec le héros (rôle hero) et une émotion forte (shock, scared, celebrate…),
  0 à 4 personnages secondaires aux émotions variées, un fond saturé et contrasté (blue_rays, rays,
  red_alert ou un décor coloré ; jamais dark, black ou plain). Pas d'objet qui encombre.
Les narrations sont en français, sans indications scéniques ni emojis, nombres écrits en toutes lettres
quand c'est plus naturel à l'oral.""",
    "en": """Write the full video for the question: "{question}"

LONG VERSION (16:9), about {words} words of narration in total, in {scenes_min} to {scenes_max} scenes:
It is ONE CONTINUOUS STORY, like a series episode, not a list of steps or a lecture:
1. CHARACTERS: "you" (the hero) + one key character with a first name (your crush, your best friend, your sister…)
   who comes back throughout, + 2 to 4 named secondary characters (a friend, a teacher, your mom…).
   Favour relationships that make people react: your crush, your friend, your family, high school.
2. HOOK (scene 1, the first 30 seconds decide everything): open INSIDE an everyday scene with a mystery, not on
   "What if…". Model (820k views): "You walk into the kitchen. Your mom serves pancakes a little too fast.
   « [FA] Please don't let him bring up the car. » Wait… her lips didn't move. And what car?" The power is only
   named around 0:20, followed by a promise ("The best power in the world? Let's see how long that lasts.").
   No hello, no channel intro.
3. FLOW: a chain of everyday mini-scenes (class, lunch, bus, party, home) moving forward in time (exact times or
   "Day 1", "Day 3", "Day 10"); time_label = that marker. Each scene brings a problem, a gag or a twist and ends on
   an open loop. Some gags come back (running gags). Add a little short dialogue in quotes.
4. STORY ARC (not a timeline, never "1 second later / 10 minutes later" chapters that feel like a documentary):
   the rules of the power (30 s) → the fun phase (winning everything, the perfect gift for your best friend) →
   an emotional moment (someone who feels alone) → the power goes wrong (the whole city in your head) → a moving
   ending with a lesson. The relationship with the key character evolves (awkward → close → big moment).
   A gag or a surprise every 5 to 8 seconds, with absurd precise details ("a soda can that expired in 1987").
   Slip in 2 or 3 REAL numbers ("a human has about 6,200 thoughts a day") and one setup line that creates
   anticipation ("Remember that. It matters later.").
5. ENDING: an emotional twist that reframes the whole story, then a direct question to the viewer to answer in the
   comments ("What would you have done?"), then announce the next question (next_episode_teaser) and invite to subscribe.
Keep it family friendly and advertiser friendly: no nudity, no sexual innuendo, no toilet humour.
For each scene give its animated shots (see the ANIMATED SHOTS guide), about {shots} shots in total.
Set highlight=true on the 3 or 4 most spectacular scenes.

VERTICAL STORY (9:16, published as a YouTube Short and on TikTok), about {short_words} words, in {short_min} to {short_max}
short_scenes of 1 to 3 sentences each. It is a COMPLETE standalone video, not a trailer:
- FRAME 1 IS ACTION, NEVER A TEXT CARD: the first shot already moves (no `big`, no `label`, no black bg in the
  first 2 short_scenes); the "What if…" title is overlaid on top automatically. Good openings: a before/after,
  a flash-forward of the craziest moment, or a funny line of dialogue mid-action. The first sentence still asks
  "What if you…?" in under 2 seconds, while the scene plays;
- THE 20,000-VIEW RULE (Bryan, 11/12, mandatory; all our Shorts above 20,000 views do this):
  · SHOCK IN THE FIRST SECOND: the sentence after the question shows the power in action in a spectacular way, or a
    danger with an exact time. Never a plain wake-up, a routine, a time alone or an empty shot at the start;
  · A STRONG IMAGE BEFORE 3 SECONDS: one of the first 3 shots shows something never seen (a floating mug, a cat
    frozen mid-jump, a flat heart line);
  · IT MOVES RIGHT AWAY: the first short_scene has 3 or 4 short shots (one every 0.5 to 1 second, 2 to 4 words of
    `says` each, exception to the 3-to-6-word rule), never the same still shot for more than 1.5 seconds at the start;
  · ESCALATION about every 10 seconds (stronger power, bigger stakes), with a twist before the end;
  · TEST: someone who never saw the channel watches the first 3 seconds with no sound. If they don't get the idea
    AND the power or the danger, rewrite the opening;
- a VISIBLE COUNTER that climbs through the whole video in the `tag` of every shot (time "7:02 AM" → "11:59 PM",
  "DAY 1" → "DAY 30", thoughts heard, dollars earned, speed…): viewers stay to see where it stops;
- a real story lived by "you": everyday situations, escalation, a twist; a gag or a surprise every 5 to 8 seconds,
  fewer explanations, more punchlines;
- ENDING = a choice to comment ("Would you take this power? YES or NO?"), and the last sentence links back into
  the first one so the Short LOOPS (the last shot looks like the first). Never "follow for part two" unless a
  part two already exists.
Each short_scene has 1 to 3 shots (the first one has 3 or 4 very short ones; then one every ~{short_shot_seconds} seconds), about {short_shots} shots in total.

CHARACTER VOICES: the narrator and "you" (the hero) use the main voice. When ANOTHER character speaks, write the line
in « » with a voice tag right after «: « [F] … » girl or teen, « [FA] … » adult woman, « [G] … » boy or teen,
« [H] … » adult man, « [V] … » elderly person. E.g. Your mom smiles: « [FA] Slept well, honey? » The hero's lines have
no tag. Sad, exhausted or crying character: add ":triste" (« [FA:triste] … »); frightened: ":peur". Short lines (2 to 10 words), 2 to 5 per video.

METADATA (in English):
- question: the video question in natural English, exactly as people would type it in YouTube search
  ("What If You Could Read Minds?"). If the question given above is in another language, translate it.
- youtube_title: 70 characters max, the question as people search it, short, starts with "What if".
- short_title: 4 to 8 words, one word in CAPITALS, one emoji, ends with "#Shorts"
  (e.g. "What if you heard EVERY thought? 🧠 #Shorts"); no filler like "for 24 hours".
- youtube_description: 3 to 5 catchy sentences, a blank line, then only the line "0:00 Intro"
  (other chapter timestamps are added automatically), then 3 hashtags.
- tags: 10 to 15 keywords.
THUMBNAIL: it is seen BEFORE the title, by someone scrolling. It must make sense on its own, without the
title: in one second the viewer sees the power or the situation and wants to know more.
- thumbnail_text: 1 to 3 words in CAPITALS naming the concept from the hero's point of view
  (e.g. for mind reading: "I HEAR EVERYTHING", "HE'S LYING", "TOO MANY VOICES"); never a reference only the
  title explains.
- thumbnail_thoughts: 1 to 8 very short thoughts (1 to 3 words) that SHOW the concept and intrigue
  (e.g. "LIAR", "FIRED.", "I LOVE HIM", "???"). One per secondary character, in character order; if the hero
  is alone, they surround him (6 to 8 bubbles = overwhelmed).
- thumbnail_prompt (IN ENGLISH): the thumbnail illustration, like viral "What if" channels: 1 or 2 characters in
  CLOSE-UP, exaggerated emotions (shock, blushing, sweat), saturated colors, set in the story's strongest moment
  (e.g. diagonal split-screen, "Day 1" / "Day 10", two places). Write "the hero" for the hero, placed on the LEFT;
  the other character (describe age, hair, NORMAL fully covered outfit) on the RIGHT; one EMPTY white thought bubble
  per thumbnail_thoughts item. No text in the image. Family friendly: never nudity, suggestive poses, toilets or pee.
- thumbnail_other_label: the second character's label in CAPITALS ("YOUR CRUSH", "YOUR TEACHER") or "".
- thumbnail_shot: one shot with the hero (role hero) showing a strong emotion (shock, scared, celebrate…),
  0 to 4 secondary characters with varied emotions, a saturated high-contrast background (blue_rays, rays,
  red_alert or a colourful set; never dark, black or plain). No clutter.
Narration without stage directions or emojis.""",
}


def _shorts_only(prompt: str, lang: str) -> str:
    """Mode Shorts uniquement : retire la consigne de version longue (scenes reste vide)."""
    a, b = ("VERSION LONGUE", "HISTOIRE VERTICALE") if lang == "fr" else ("LONG VERSION", "VERTICAL STORY")
    if a in prompt and b in prompt:
        note = ("PAS DE VERSION LONGUE pour l'instant : scenes = [] (liste vide). Concentre-toi sur l'histoire verticale.\n\n"
                if lang == "fr" else "NO LONG VERSION for now: scenes = [] (empty list). Focus on the vertical story.\n\n")
        prompt = prompt[:prompt.index(a)] + note + prompt[prompt.index(b):]
    return prompt


def _lib_guide(guide: str) -> str:
    from .anim3d import library

    lib = library()
    return "\n" + guide.format(sets=", ".join(lib["sets"]), roles=", ".join(lib["roles"]), props=", ".join(lib["props"]))


def build_system(cfg: Config, long3d: bool = False) -> str:
    """Consignes système : persona + guide des plans animés (+ règles 3D des vidéos longues)."""
    lang = cfg["channel"]["language"]
    system = SYSTEM[lang].format(persona=cfg.get_path("channel.narrator_persona", ""),
                                 channel=cfg.get_path("channel.name", "Ifstorm"))
    system += "\n" + ANIM_GUIDE.format(shot_seconds=float(cfg.get_path("script.seconds_per_shot", 3)))
    if long3d and str(cfg.get_path("video.long.engine", "2d")).lower() == "3d":
        system += _lib_guide(GUIDE_3D)
    if str(cfg.get_path("video.short.engine", "2d")).lower() == "3d":  # Shorts en 3D (choix de Bryan, 29/11)
        system += _lib_guide(GUIDE_3D_SHORT)
    return system


def write_script(cfg: Config, question: str) -> VideoScript:
    lang = cfg["channel"]["language"]
    minutes = float(cfg.get_path("script.target_minutes", 7))
    words = int(minutes * WORDS_PER_MINUTE[lang])
    short_seconds = float(cfg.get_path("script.short_max_seconds", 150))
    short_words = int(short_seconds / 60 * WORDS_PER_MINUTE[lang])
    short_min = max(4, round(short_seconds / 8))
    short_max = max(short_min + 2, round(short_seconds / 5))
    scenes_min = max(5, round(minutes * 1.4))
    scenes_max = scenes_min + 4
    shot_seconds = float(cfg.get_path("script.seconds_per_shot", 3))
    short_shot_seconds = float(cfg.get_path("script.short_seconds_per_shot", 2.5))
    system = build_system(cfg)
    prompt = PROMPT[lang].format(
        question=question, words=words, short_words=short_words, short_min=short_min, short_max=short_max,
        scenes_min=scenes_min, scenes_max=scenes_max,
        shots=max(scenes_min, round(minutes * 60 / shot_seconds)),
        short_shot_seconds=short_shot_seconds, short_shots=max(short_min, round(short_seconds / short_shot_seconds)),
    )
    if cfg.get_path("script.shorts_only", False):
        prompt = _shorts_only(prompt, lang)
    else:
        system = build_system(cfg, long3d=True)
    script = ask_structured(cfg, system, prompt, VideoScript)
    if lang == "fr" or not script.question.strip():
        script.question = question  # en anglais : la question traduite par Claude (les idées peuvent être en français)
    if script.scenes and cfg.get_path("script.visual_pass", True):
        try:
            revise_shots(cfg, script, system)
        except Exception as exc:  # la passe visuelle améliore les plans ; sans elle le script reste utilisable
            log.warning("Passe « on voit ce qu'on entend » impossible (%s) : plans d'origine gardés", exc)
    hero = [AnimChar(role="hero", action="talk")]
    for scene in list(script.scenes) + list(script.short_scenes):
        scene.shots = scene.shots or [AnimShot(bg="rays", chars=hero)]
    return script


VISUAL_PASS = """You are now the STORYBOARD ARTIST of this animated video. The narration is final and recorded:
never change it. Rewrite the shots of each scene below so that the viewer SEES everything the voice says, at the
moment it is said (see the ANIMATED SHOTS guide{guide3d}).
Method, for each scene:
1. Split the narration into beats: each sentence, and each concrete detail inside a long sentence (object, gesture,
   place, clothing, person, number, message, sound, dialogue line).
2. One shot per beat, in order, about one every 2 to 3 seconds (6 to 9 words); a short punchy sentence can get its own
   reaction shot. `says` = the first 3 to 6 words of the beat, copied EXACTLY from the narration (no voice tag).
3. Make the detail visible: right set, right characters, items with readable labels (message text, time on a clock,
   "MATHS" on a book), holding, outfit if a clothing colour is mentioned, insert framing for a small object, fx for
   sounds or emotions, mood night/lamp for darkness, flashback mood for memories.
4. Keep the same characters' roles as the original shots (the crush keeps her role) and keep each scene's tag
   on its first shot. Vary framings as the guide says.
Return every scene listed, with its index, and its full new list of shots."""


class ScenePlan(BaseModel):
    index: int
    shots: list[AnimShot]


class ScenePlans(BaseModel):
    scenes: list[ScenePlan]


def revise_shots(cfg: Config, script: VideoScript, system: str, batch: int = 4) -> VideoScript:
    """Passe « on voit ce qu'on entend » : réécrit les plans de chaque scène, un plan par détail cité, calé sur ses mots."""
    guide3d = " and the 3D rules" if str(cfg.get_path("video.long.engine", "2d")).lower() == "3d" else ""
    roles = sorted({c.role for sc in script.scenes for sh in sc.shots for c in sh.chars})
    done = 0
    for b in range(0, len(script.scenes), batch):
        part = list(enumerate(script.scenes))[b:b + batch]
        body = "\n\n".join(
            f"SCENE {i} — tag « {sc.time_label} »\nNARRATION: {sc.narration}\nORIGINAL SHOTS (bg/roles): " +
            "; ".join(f"{sh.bg}:" + ",".join(c.role for c in sh.chars) for sh in sc.shots)
            for i, sc in part)
        prompt = (VISUAL_PASS.format(guide3d=guide3d) + f"\n\nStory: {script.question}\nRoles used: {', '.join(roles)}\n\n"
                  + body)
        plans = ask_structured(cfg, system, prompt, ScenePlans)
        for p in plans.scenes:
            if 0 <= p.index < len(script.scenes) and len(p.shots) >= 2:
                if not p.shots[0].tag:
                    p.shots[0].tag = script.scenes[p.index].shots[0].tag if script.scenes[p.index].shots else ""
                script.scenes[p.index].shots = p.shots
                done += 1
    log.info("Passe visuelle : plans réécrits pour %d / %d scènes", done, len(script.scenes))
    return script


def _shot(bg: str, *chars: tuple, framing: str = "wide", camera: str = "static", fx: list[str] | None = None,
          items: list[tuple] | None = None, label: str = "", **kw) -> AnimShot:
    """Raccourci : chars = (rôle, action[, position[, holding]]) ; items = (nom, place[, nombre[, label]])."""
    return AnimShot(
        bg=bg, framing=framing, camera=camera, fx=fx or [], label=label, **kw,
        chars=[AnimChar(role=c[0], action=c[1], pos=c[2] if len(c) > 2 else "center",
                        holding=c[3] if len(c) > 3 else "") for c in chars],
        items=[AnimItem(name=i[0], place=i[1], count=i[2] if len(i) > 2 else 1, label=i[3] if len(i) > 3 else "")
               for i in items or []],
    )


def demo_script(cfg: Config, question: str) -> VideoScript:
    """Script factice (dry-run) : même structure que celui de Claude, sans appel API."""
    lang = cfg["channel"]["language"]
    s1 = [_shot("bedroom_night", ("hero", "sleep", "left"), framing="medium", mood="lamp", fx=["zzz"]),
          _shot("street", ("hero", "fly", "center"), framing="medium", camera="scroll", fx=["speed_lines"], label="1600 KM/H")]
    s2 = [_shot("kitchen", ("hero", "shock", "left"), ("mom", "scared", "right"), framing="over_shoulder", focus=0),
          _shot("city_night", ("hero", "run", "center"), framing="wide", camera="scroll", fx=["rain"])]
    s3 = [_shot("desert", ("hero", "tired", "left"), framing="closeup", fx=["sweat"], items=[("sun", "behind")]),
          _shot("black", big="6", label="MOIS / DE NUIT")]
    s4 = [_shot("space", ("hero", "float", "center"), items=[("moon", "orbit")]),
          _shot("bedroom", ("hero", "point", "left", "phone"), framing="extreme", fx=["exclamation"])]
    thumb = _shot("street", ("hero", "shock", "center"), framing="medium", items=[("bus", "ground")])
    if lang == "fr":
        scenes = [
            Scene(time_label="0 seconde", shots=s1, keywords=["projeté", "toi"], narration=f"{question} Dans une seconde, tout ce qui n'est pas attaché au sol serait projeté vers l'est à plus de mille six cents kilomètres à l'heure. Toi y compris."),
            Scene(time_label="1 heure après", shots=s2, keywords=["océans"], highlight=True, narration="Une heure plus tard, des vents plus violents que n'importe quel ouragan balaient la planète. Les océans, eux, continuent leur course et déferlent sur les continents."),
            Scene(time_label="1 an après", shots=s3, keywords=["année", "gèle"], narration="Un an après, un jour dure désormais une année entière. Une moitié de la Terre brûle sous un soleil qui ne se couche plus, l'autre gèle dans une nuit de six mois."),
            Scene(time_label="La suite", shots=s4, keywords=["Lune", "abonne-toi"], narration="Et si la Lune disparaissait du jour au lendemain ? C'est le sujet de la prochaine vidéo. Abonne-toi pour ne pas la rater."),
        ]
        shorts = [
            ShortScene(narration=f"{question} En une seconde, tu serais projeté à mille six cents kilomètres à l'heure.", shots=s1, keywords=["projeté"]),
            ShortScene(narration="Puis les océans submergeraient les continents.", shots=s2[:1], keywords=["océans"]),
            ShortScene(narration="La suite complète est sur la chaîne.", shots=s4[1:], keywords=["suite"]),
        ]
        meta = dict(
            youtube_title=question,
            youtube_description="Une seconde, une heure, un an : voici ce qui arriverait vraiment.\n\n0:00 Introduction\n\n#etsi #science #scenario",
            tags=["et si", "science", "terre", "scénario", "hypothèse"],
            short_title=f"{question} #Shorts",
            thumbnail_text="LA TERRE S'ARRÊTE",
            thumbnail_thoughts=["AU SECOURS", "JE VOLE !", "???"],
            next_episode_teaser="Et si la Lune disparaissait ?",
        )
    else:
        scenes = [
            Scene(time_label="0 seconds", shots=s1, keywords=["flung", "you"], narration=f"{question} In one second, everything not bolted down would be flung east at over a thousand miles per hour. Including you."),
            Scene(time_label="1 hour later", shots=s2, keywords=["oceans"], highlight=True, narration="One hour later, winds stronger than any hurricane sweep the planet, and the oceans keep moving, crashing over the continents."),
            Scene(time_label="1 year later", shots=s3, keywords=["year", "freezes"], narration="A year later, a single day lasts a whole year. One half of Earth burns under a sun that never sets, the other freezes in a six month night."),
            Scene(time_label="Next", shots=s4, keywords=["Moon", "Subscribe"], narration="What if the Moon disappeared overnight? That's the next video. Subscribe so you don't miss it."),
        ]
        shorts = [
            ShortScene(narration=f"{question} In one second you'd be flung at a thousand miles per hour.", shots=s1, keywords=["flung"]),
            ShortScene(narration="Then the oceans would swallow the continents.", shots=s2[:1], keywords=["oceans"]),
            ShortScene(narration="Full story on the channel.", shots=s4[1:], keywords=["story"]),
        ]
        meta = dict(
            youtube_title=question,
            youtube_description="One second, one hour, one year: here is what would really happen.\n\n0:00 Intro\n\n#whatif #science #scenario",
            tags=["what if", "science", "earth", "scenario", "hypothetical"],
            short_title=f"{question} #Shorts",
            thumbnail_text="EARTH STOPS",
            thumbnail_thoughts=["HELP", "I'M FLYING!", "???"],
            next_episode_teaser="What if the Moon disappeared?",
        )
    return VideoScript(question=question, scenes=scenes, short_scenes=shorts, thumbnail_shot=thumb, **meta)
