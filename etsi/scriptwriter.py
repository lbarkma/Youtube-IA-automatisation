"""Étape 2 : écriture du script (version longue + Short + métadonnées) via Claude."""

from __future__ import annotations

from .config import Config
from .llm import ask_structured
from .models import Scene, ShortScene, VideoScript

WORDS_PER_MINUTE = {"fr": 190, "en": 190}  # rythme TikTok (débit mesuré sur les vidéos de référence : 180-220)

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
Pour chaque scène, donne 1 à 3 visual_prompts EN ANGLAIS (un plan toutes les ~{shot_seconds} secondes de narration,
soit environ {shots} plans au total),
descriptifs, sans texte à l'image, sans personne célèbre. Le héros de l'histoire (le « tu ») apparaît dans la
plupart des plans : écris littéralement « the hero » dans le prompt et décris sa pose et son action.
Marque highlight=true sur les 3 ou 4 scènes visuellement les plus spectaculaires (hors scène 1) : leur premier
plan sera animé en vidéo, donc décris dans son prompt une action qui bouge (vague, explosion, nuages, foule…).

HISTOIRE VERTICALE (9:16, publiée en Short YouTube et sur TikTok), environ {short_words} mots, en {short_min} à {short_max}
short_scenes de 1 à 3 phrases chacune. C'est une vidéo COMPLÈTE et autonome, pas une bande-annonce :
- la première phrase pose la question « Et si tu… ? » (2 secondes max), puis une action immédiate ;
- une vraie histoire vécue par « tu » : situations du quotidien, montée en puissance, rebondissement, chute marquante ;
- dernière phrase : une chute qui donne envie de commenter, puis « Abonne-toi pour la suite ».
visual_prompt en anglais, cadrage vertical (portrait), avec « the hero » en action.

MÉTADONNÉES (en français) :
- youtube_title : 70 caractères max, intrigant, commence par « Et si ».
- short_title : 90 caractères max, finit par « #Shorts ».
- youtube_description : 3 à 5 phrases accrocheuses, puis une ligne vide, puis des chapitres au format
  « 0:00 Titre » ne mettant QUE « 0:00 » pour le premier (les autres horodatages seront ajoutés automatiquement,
  donc écris uniquement la ligne « 0:00 Introduction »), puis 3 hashtags.
- tags : 10 à 15 mots-clés.
- thumbnail_text : 2 à 4 mots en MAJUSCULES, percutants (pas la question entière).
- thumbnail_prompt : prompt anglais d'une image unique ultra lisible, un sujet central, fort contraste.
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
For each scene give 1 to 3 visual_prompts (one shot every ~{shot_seconds} seconds of narration,
about {shots} shots in total),
descriptive, no text in the image, no famous people. The story's hero (the "you") appears in most shots:
write literally "the hero" in the prompt and describe their pose and action.
Set highlight=true on the 3 or 4 most visually spectacular scenes (besides scene 1): their first shot will be
animated as video, so describe motion in that prompt (wave, explosion, clouds, crowd…).

VERTICAL STORY (9:16, published as a YouTube Short and on TikTok), about {short_words} words, in {short_min} to {short_max}
short_scenes of 1 to 3 sentences each. It is a COMPLETE standalone video, not a trailer:
- the first sentence asks "What if you…?" (2 seconds max), then immediate action;
- a real story lived by "you": everyday situations, escalation, a twist, a striking ending;
- last sentence: a punchline that makes people comment, then "Follow for part two".
visual_prompt with vertical (portrait) framing, with "the hero" in action.

METADATA (in English):
- youtube_title: 70 characters max, intriguing, starts with "What if".
- short_title: 90 characters max, ends with "#Shorts".
- youtube_description: 3 to 5 catchy sentences, a blank line, then only the line "0:00 Intro"
  (other chapter timestamps are added automatically), then 3 hashtags.
- tags: 10 to 15 keywords.
- thumbnail_text: 2 to 4 punchy words in CAPITALS (not the full question).
- thumbnail_prompt: one ultra-readable image, single central subject, high contrast.
Narration without stage directions or emojis.""",
}


def write_script(cfg: Config, question: str) -> VideoScript:
    lang = cfg["channel"]["language"]
    minutes = float(cfg.get_path("script.target_minutes", 7))
    words = int(minutes * WORDS_PER_MINUTE[lang])
    short_seconds = float(cfg.get_path("script.short_max_seconds", 150))
    short_words = int(short_seconds / 60 * WORDS_PER_MINUTE[lang])
    short_min = max(4, round(short_seconds / 8))   # une image toutes les ~5 à 8 s
    short_max = max(short_min + 2, round(short_seconds / 5))
    scenes_min = max(5, round(minutes * 1.4))
    scenes_max = scenes_min + 4
    shot_seconds = int(cfg.get_path("script.seconds_per_shot", 15))
    system = SYSTEM[lang].format(persona=cfg.get_path("channel.narrator_persona", ""),
                                 channel=cfg.get_path("channel.name", "Ifstorm"))
    prompt = PROMPT[lang].format(
        question=question, words=words, short_words=short_words, short_min=short_min, short_max=short_max, scenes_min=scenes_min, scenes_max=scenes_max,
        shot_seconds=shot_seconds, shots=max(scenes_min, round(minutes * 60 / shot_seconds)),
    )
    script = ask_structured(cfg, system, prompt, VideoScript)
    script.question = question
    for scene in script.scenes:
        scene.visual_prompts = [p for p in scene.visual_prompts if p.strip()][:3] or [scene.narration[:200]]
    return script


def demo_script(cfg: Config, question: str) -> VideoScript:
    """Script factice (dry-run) : même structure que celui de Claude, sans appel API."""
    lang = cfg["channel"]["language"]
    if lang == "fr":
        scenes = [
            Scene(time_label="0 seconde", narration=f"{question} Dans une seconde, tout ce qui n'est pas attaché au sol serait projeté vers l'est à plus de mille six cents kilomètres à l'heure. Toi y compris.", visual_prompts=["Earth seen from space at sunrise, dramatic", "city street with debris flying sideways, motion blur"]),
            Scene(time_label="1 heure après", highlight=True, narration="Une heure plus tard, des vents plus violents que n'importe quel ouragan balaient la planète. Les océans, eux, continuent leur course et déferlent sur les continents.", visual_prompts=["gigantic tsunami wave over a coastal city, storm clouds"]),
            Scene(time_label="1 an après", narration="Un an après, un jour dure désormais une année entière. Une moitié de la Terre brûle sous un soleil qui ne se couche plus, l'autre gèle dans une nuit de six mois.", visual_prompts=["half of the Earth scorched desert, half frozen ice, split composition"]),
            Scene(time_label="La suite", narration="Et si la Lune disparaissait du jour au lendemain ? C'est le sujet de la prochaine vidéo. Abonne-toi pour ne pas la rater.", visual_prompts=["the Moon fading away in a starry night sky"]),
        ]
        shorts = [
            ShortScene(narration=f"{question} En une seconde, tu serais projeté à mille six cents kilomètres à l'heure.", visual_prompt="person silhouette thrown by violent wind, vertical framing"),
            ShortScene(narration="Puis les océans submergeraient les continents.", visual_prompt="giant ocean wave towering over skyscrapers, vertical"),
            ShortScene(narration="La suite complète est sur la chaîne.", visual_prompt="Earth in space, cinematic, vertical"),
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
            Scene(time_label="0 seconds", narration=f"{question} In one second, everything not bolted down would be flung east at over a thousand miles per hour. Including you.", visual_prompts=["Earth seen from space at sunrise, dramatic", "city street with debris flying sideways, motion blur"]),
            Scene(time_label="1 hour later", highlight=True, narration="One hour later, winds stronger than any hurricane sweep the planet, and the oceans keep moving, crashing over the continents.", visual_prompts=["gigantic tsunami wave over a coastal city, storm clouds"]),
            Scene(time_label="1 year later", narration="A year later, a single day lasts a whole year. One half of Earth burns under a sun that never sets, the other freezes in a six month night.", visual_prompts=["half of the Earth scorched desert, half frozen ice, split composition"]),
            Scene(time_label="Next", narration="What if the Moon disappeared overnight? That's the next video. Subscribe so you don't miss it.", visual_prompts=["the Moon fading away in a starry night sky"]),
        ]
        shorts = [
            ShortScene(narration=f"{question} In one second you'd be flung at a thousand miles per hour.", visual_prompt="person silhouette thrown by violent wind, vertical framing"),
            ShortScene(narration="Then the oceans would swallow the continents.", visual_prompt="giant ocean wave towering over skyscrapers, vertical"),
            ShortScene(narration="Full story on the channel.", visual_prompt="Earth in space, cinematic, vertical"),
        ]
        meta = dict(
            youtube_title=question,
            youtube_description="One second, one hour, one year: here is what would really happen.\n\n0:00 Intro\n\n#whatif #science #scenario",
            tags=["what if", "science", "earth", "scenario", "hypothetical"],
            short_title=f"{question} #Shorts",
            thumbnail_text="EARTH STOPS",
            next_episode_teaser="What if the Moon disappeared?",
        )
    return VideoScript(question=question, scenes=scenes, short_scenes=shorts,
                       thumbnail_prompt="Earth cracking with fire, dramatic space background", **meta)
