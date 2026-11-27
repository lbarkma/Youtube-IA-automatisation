"""Étape 2 : écriture du script (version longue + Short + métadonnées) via Claude."""

from __future__ import annotations

from .config import Config
from .llm import ask_structured
from .models import AnimChar, AnimProp, AnimShot, Scene, ShortScene, VideoScript

WORDS_PER_MINUTE = {"fr": 190, "en": 190}  # rythme TikTok (débit mesuré sur les vidéos de référence : 180-220)

ANIM_GUIDE = """
ANIMATED SHOTS (2D puppet animation engine, flat vector style, rendered by code). Every scene/short_scene has a list
`shots`: consecutive shots that split the narration of that scene, one shot every ~{shot_seconds} seconds of narration
(about one shot per 7 to 9 spoken words). Each shot MUST illustrate literally what is being said at that moment,
like a TikTok story animation: a concrete everyday situation, the hero acting it out, an expressive reaction.
- bg: the setting (bedroom, bedroom_night, kitchen, living_room, street, city_night, school, office, park, beach,
  desert, snow, ocean, forest, hospital, lab, stage, cinema, space, earth, future_city) or a graphic background for
  strong emotions/ideas (rays = excitement, red_alert = danger, blue_rays = wonder, dark = fear/mystery, plain).
- chars: 1 to 4 puppets. role "hero" is the viewer ("you"), in almost every shot. Others: friend, mom, dad, sister,
  brother, girl, boy, grandma, grandpa, teacher, boss, doctor, scientist, police, baby, alien, robot, stranger, crowd.
  action: idle, walk, run, talk, wave, point, jump, celebrate, shock, scared, laugh, cry, sad, think, angry, love,
  sit, sit_talk, sleep, lie, fly, fall, float, dance, eat, phone, tired, strong, shrink, grow.
  pos: far_left, left, center_left, center, center_right, right, far_right (spread characters, no two on one spot).
  facing: right/left (make characters face each other when they talk). holding: one emoji in hand or "".
- camera: static, zoom_in, zoom_out, pan_left, pan_right, closeup (hero's face: reactions!), shake (impact),
  scroll (the background scrolls: use with walk/run/fly). Vary the camera from one shot to the next.
- fx (0-2): speed_lines, rain, snow, leaves, confetti, stars, hearts, money, fire, explosion, zzz, question,
  exclamation, idea, sweat, clock, night, red_alert, flash.
- props (0-2): animated emoji objects {{emoji, motion, count}}; motion: float, fly_across, fly_across_left, fall,
  rise, orbit, pop, grow, shake, behind (big, behind the characters, e.g. a planet or a building), ground, above_head.
  Use them to show the objects of the story (📱 🍕 🚗 🌍 🌙 ☀️ 🏠 🐱 💸 ⏰ 🧠 🚀 …).
- label: big number or keyword shown on screen when the narration says a striking figure ("1600 KM/H", "6 MOIS"),
  otherwise "". At most one shot in four has a label.
Change something visible at every shot (setting, action, camera or framing): nothing must stay still.
keywords: 1 to 4 words copied exactly from the narration, highlighted in yellow in the captions.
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
1. ACCROCHE (scène 1) : les 3 premières secondes doivent saisir : une première phrase choc, concrète,
   à la deuxième personne, sans « bonjour », sans présentation de la chaîne. Puis une promesse claire
   de ce que le spectateur va découvrir.
2. ESCALADE TEMPORELLE : chaque scène avance dans le temps et monte en intensité
   (ex : « 1 seconde après » → « 1 heure » → « 1 jour » → « 1 an » → « 1 000 ans » → « 1 million d'années »).
   Renseigne time_label pour chaque scène. Relance la curiosité à la fin de chaque scène (boucle ouverte).
3. FIN : une conclusion marquante, puis un appel à la suite : annonce la prochaine question
   (next_episode_teaser, un autre scénario « Et si… ? » captivant) et invite à s'abonner pour ne pas la rater.
Pour chaque scène, donne ses plans animés (shots, voir le guide ANIMATED SHOTS), soit environ {shots} plans au total.
Marque highlight=true sur les 3 ou 4 scènes les plus spectaculaires.

HISTOIRE VERTICALE (9:16, publiée en Short YouTube et sur TikTok), environ {short_words} mots, en {short_min} à {short_max}
short_scenes de 1 à 3 phrases chacune. C'est une vidéo COMPLÈTE et autonome, pas une bande-annonce :
- la première phrase pose la question « Et si tu… ? » (2 secondes max), puis une action immédiate ;
- une vraie histoire vécue par « tu » : situations du quotidien, montée en puissance, rebondissement, chute marquante ;
- dernière phrase : une chute qui donne envie de commenter, puis « Abonne-toi pour la suite ».
Chaque short_scene a 1 à 3 shots (un toutes les ~{short_shot_seconds} secondes), soit environ {short_shots} plans au total.

MÉTADONNÉES (en français) :
- youtube_title : 70 caractères max, intrigant, commence par « Et si ».
- short_title : 90 caractères max, finit par « #Shorts ».
- youtube_description : 3 à 5 phrases accrocheuses, puis une ligne vide, puis des chapitres au format
  « 0:00 Titre » ne mettant QUE « 0:00 » pour le premier (les autres horodatages seront ajoutés automatiquement,
  donc écris uniquement la ligne « 0:00 Introduction »), puis 3 hashtags.
- tags : 10 à 15 mots-clés.
- thumbnail_text : 2 à 4 mots en MAJUSCULES, percutants (pas la question entière).
- thumbnail_shot : un plan unique ultra expressif (le héros en gros plan ou en pleine action, un objet emoji fort).
Les narrations sont en français, sans indications scéniques ni emojis, nombres écrits en toutes lettres
quand c'est plus naturel à l'oral.""",
    "en": """Write the full video for the question: "{question}"

LONG VERSION (16:9), about {words} words of narration in total, in {scenes_min} to {scenes_max} scenes:
1. HOOK (scene 1): the first 3 seconds must grab: a shocking, concrete first sentence in the second person,
   no "hello", no channel intro. Then a clear promise of what the viewer will discover.
2. TIME ESCALATION: each scene moves forward in time and rises in intensity
   (e.g. "1 second later" → "1 hour" → "1 day" → "1 year" → "1,000 years" → "1 million years").
   Fill time_label for every scene. Reopen curiosity at the end of each scene (open loop).
3. ENDING: a striking conclusion, then a call to the next one: announce the next question
   (next_episode_teaser, another gripping "What if…?" scenario) and invite to subscribe so they don't miss it.
For each scene give its animated shots (see the ANIMATED SHOTS guide), about {shots} shots in total.
Set highlight=true on the 3 or 4 most spectacular scenes.

VERTICAL STORY (9:16, published as a YouTube Short and on TikTok), about {short_words} words, in {short_min} to {short_max}
short_scenes of 1 to 3 sentences each. It is a COMPLETE standalone video, not a trailer:
- the first sentence asks "What if you…?" (2 seconds max), then immediate action;
- a real story lived by "you": everyday situations, escalation, a twist, a striking ending;
- last sentence: a punchline that makes people comment, then "Follow for part two".
Each short_scene has 1 to 3 shots (one every ~{short_shot_seconds} seconds), about {short_shots} shots in total.

METADATA (in English):
- youtube_title: 70 characters max, intriguing, starts with "What if".
- short_title: 90 characters max, ends with "#Shorts".
- youtube_description: 3 to 5 catchy sentences, a blank line, then only the line "0:00 Intro"
  (other chapter timestamps are added automatically), then 3 hashtags.
- tags: 10 to 15 keywords.
- thumbnail_text: 2 to 4 punchy words in CAPITALS (not the full question).
- thumbnail_shot: one ultra-expressive shot (hero in closeup or in full action, one strong emoji object).
Narration without stage directions or emojis.""",
}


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
    system = SYSTEM[lang].format(persona=cfg.get_path("channel.narrator_persona", ""),
                                 channel=cfg.get_path("channel.name", "Ifstorm"))
    system += "\n" + ANIM_GUIDE.format(shot_seconds=shot_seconds)
    prompt = PROMPT[lang].format(
        question=question, words=words, short_words=short_words, short_min=short_min, short_max=short_max,
        scenes_min=scenes_min, scenes_max=scenes_max,
        shots=max(scenes_min, round(minutes * 60 / shot_seconds)),
        short_shot_seconds=short_shot_seconds, short_shots=max(short_min, round(short_seconds / short_shot_seconds)),
    )
    script = ask_structured(cfg, system, prompt, VideoScript)
    script.question = question
    hero = [AnimChar(role="hero", action="talk")]
    for scene in list(script.scenes) + list(script.short_scenes):
        scene.shots = scene.shots or [AnimShot(bg="rays", chars=hero)]
    return script


def _shot(bg: str, *chars: tuple, camera: str = "static", fx: list[str] | None = None,
          props: list[tuple] | None = None, label: str = "") -> AnimShot:
    """Raccourci : chars = (rôle, action, position[, facing]) ; props = (emoji, mouvement[, nombre])."""
    return AnimShot(
        bg=bg, camera=camera, fx=fx or [], label=label,
        chars=[AnimChar(role=c[0], action=c[1], pos=c[2] if len(c) > 2 else "center",
                        facing=c[3] if len(c) > 3 else "right") for c in chars],
        props=[AnimProp(emoji=p[0], motion=p[1], count=p[2] if len(p) > 2 else 1) for p in props or []],
    )


def demo_script(cfg: Config, question: str) -> VideoScript:
    """Script factice (dry-run) : même structure que celui de Claude, sans appel API."""
    lang = cfg["channel"]["language"]
    s1 = [_shot("bedroom_night", ("hero", "sleep", "center_left"), fx=["zzz"]),
          _shot("street", ("hero", "fly", "center"), camera="scroll", fx=["speed_lines", "leaves"], label="1600 KM/H")]
    s2 = [_shot("ocean", ("hero", "scared", "center"), camera="shake", props=[("🌊", "behind")]),
          _shot("city_night", ("hero", "run", "center"), camera="scroll", fx=["rain"])]
    s3 = [_shot("desert", ("hero", "tired", "left"), fx=["sweat"], props=[("☀️", "behind")]),
          _shot("snow", ("hero", "scared", "center"), camera="zoom_in", fx=["snow"], label="6 MOIS")]
    s4 = [_shot("space", ("hero", "float", "center"), props=[("🌙", "orbit")]),
          _shot("rays", ("hero", "point", "center"), camera="closeup", fx=["exclamation"])]
    thumb = _shot("red_alert", ("hero", "shock", "center"), camera="closeup", props=[("🌍", "behind")])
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
            next_episode_teaser="What if the Moon disappeared?",
        )
    return VideoScript(question=question, scenes=scenes, short_scenes=shorts, thumbnail_shot=thumb, **meta)
