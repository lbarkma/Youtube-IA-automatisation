"""Short 3D, série « Tu te réveilles dans le corps de… », ÉPISODE 1 : un collégien harcelé (idée choisie par Bryan le 02/12).
Une nouvelle personne à chaque épisode (ép. 2 prévu : SDF par -6 °C, si celui-ci marche bien).
Produit output/<dossier>/script.json (workflow short-3d.yml).
Règles appliquées : action dès l'image 1 (pas de titre incrusté), compte à rebours visible en permanence (tag), plans larges qui
bougent, couleurs franches (bleu froid au collège, doré pour la mère), émotions lisibles (larmes, lèvres qui tremblent),
voix des persos avec émotion (Dylan [G:menace], la mère [FA:doux]), fin sur suspense + question aux spectateurs.
Héros = lucas (12 ans, œil au beurre noir, pansement) ; harceleurs = dylan (chef, survêt rouge), kevin (sweat vert), sami (blond) ;
mère = nurse_mom (infirmière de nuit, blouse turquoise)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.models import VideoScript  # noqa: E402


def C(role, action="idle", **k):
    return {"role": role, "action": action, **k}


def S(says, bg, framing="wide", chars=(), **k):
    return {"says": says, "bg": bg, "framing": framing, "chars": list(chars), **k}


LU = lambda a="idle", **k: C("lucas", a, **k)  # noqa: E731   toi, dans le corps de Lucas
DY = lambda a="idle", **k: C("dylan", a, **k)  # noqa: E731
KE = lambda a="idle", **k: C("kevin", a, **k)  # noqa: E731
SA = lambda a="idle", **k: C("sami", a, **k)  # noqa: E731
MA = lambda a="idle", **k: C("nurse_mom", a, **k)  # noqa: E731
# compte à rebours visible en permanence (enjeu à l'écran)
T54, T56, T58, T59, T00 = ("09:54 · PLUS QUE 6 MIN", "09:56 · PLUS QUE 4 MIN", "09:58 · PLUS QUE 2 MIN",
                          "09:59 · PLUS QUE 1 MIN", "10:00 · C'EST L'HEURE")
MATIN = "CE MATIN · 7:10"
TOI = "school_toilets"

scenes = [
    ("Tu te réveilles dans le corps d'un gamin de douze ans. Dans six minutes, trois mecs vont le tabasser.", [
        S("Tu te réveilles", "school", "medium", [LU("shock", pos="center")], fx=["exclamation"], camera="shake", mood="gloomy", tag=T54),
        S("douze ans", "school", "closeup", [LU("scared")], camera="zoom_in", mood="gloomy", tag=T54),
        S("Dans six minutes", "school", "wide", [DY("laugh", pos="left"), KE("angry", pos="center"), SA("point", pos="right")], camera="pan_left", mood="gloomy", tag=T54),
        S("vont le tabasser", TOI, "wide", [], camera="zoom_in", sfx=["heartbeat"], tag=T54),
    ], ["douze ans", "tabasser"]),
    ("Sur sa table, quelqu'un a gravé : Lucas le boloss. Derrière toi, ils rigolent déjà.", [
        S("Sur sa table", "school", "insert", [], items=[{"name": "desk_carved", "place": "big"}], camera="zoom_in", mood="gloomy", tag=T54),
        S("Derrière toi", "school", "wide", [LU("sad", pos="left"), DY("laugh", pos="center"), SA("laugh", pos="right")], camera="pan_right", mood="gloomy", tag=T54, focus=1),
    ], ["Lucas le boloss", "rigolent"]),
    ("Son téléphone vibre. Quarante-sept messages. Toilettes. Dix heures. Viens seul.", [
        S("Son téléphone vibre", "school", "medium", [LU("phone", pos="center")], items=[{"name": "phone_threats", "place": "hand"}], mood="gloomy", tag=T56),
        S("Quarante-sept messages", "school", "insert", [], items=[{"name": "phone_threats", "place": "big"}], camera="zoom_in", mood="gloomy", tag=T56),
        S("Viens seul", "school", "closeup", [LU("tremble")], fx=["sweat"], mood="gloomy", tag=T56),
    ], ["Quarante-sept", "Viens seul"]),
    ("Tu remontes sa manche. Son bras est couvert de bleus. Des vieux… et des tout neufs.", [
        S("Tu remontes sa manche", "school", "insert", [], items=[{"name": "arm_bruises", "place": "big"}], camera="zoom_in", mood="gloomy", tag=T56),
        S("Des vieux", "school", "medium", [LU("cry", pos="center")], camera="zoom_in", mood="gloomy", tag=T56),
    ], ["couvert de bleus", "tout neufs"]),
    ("Dans son sac, un mot pour sa mère, jamais donné. Maman, je veux plus y aller.", [
        S("Dans son sac", "school", "medium", [LU("pack", pos="center")], items=[{"name": "school_bag", "place": "ground"}], mood="gloomy", tag=T56),
        S("un mot pour sa mère", "school", "insert", [], items=[{"name": "mom_note", "place": "big"}], camera="zoom_in", mood="gloomy", tag=T56),
    ], ["jamais donné", "je veux plus y aller"]),
    ("Sa mère est infirmière de nuit. Ce matin, épuisée, elle lui a demandé : « [FA:doux] Ça va, l'école, mon cœur ? » "
     "Il a répondu oui. Comme tous les matins.", [
        S("infirmière de nuit", "kitchen", "wide", [MA("tired", pos="left"), LU("sad", pos="right")], camera="zoom_in", mood="warm", tag=MATIN, focus=0),
        S("Ça va, l'école", "kitchen", "wide", [MA("talk", pos="left"), LU("sad", pos="right")], camera="pan_right", mood="warm", tag=MATIN, focus=0),
        S("Il a répondu oui", "kitchen", "medium", [LU("sad")], camera="zoom_in", mood="warm", tag=MATIN),
    ], ["infirmière de nuit", "Comme tous les matins"]),
    ("Dring. Dans le couloir, Dylan, le chef, te plaque contre un casier : « [G:menace] Dix heures. Oublie pas. »", [
        S("Dring", "hallway", "wide", [LU("walk", pos="left", move="enter_left")], sfx=["bell"], mood="gloomy", tag=T58),
        S("te plaque", "hallway", "wide", [LU("cower", pos="left"), DY("push", pos="right")], items=[{"name": "locker_dented", "place": "ground"}], camera="shake", mood="gloomy", tag=T58, focus=1),
        S("Dix heures", "hallway", "closeup", [DY("angry")], camera="zoom_in", mood="gloomy", tag=T58),
    ], ["Dylan", "Oublie pas"]),
    ("Tout le monde regarde. Personne ne bouge.", [
        S("Tout le monde regarde", "hallway", "wide", [C("stranger", "idle", pos="far_left"), C("girl", "shock", pos="left"), LU("cower", pos="center"),
                                                      C("boy", "idle", pos="right"), C("cousin", "phone", pos="far_right")], camera="pan_right", mood="gloomy", tag=T58, focus=2),
    ], ["Personne ne bouge"]),
    ("Lui se serait caché à l'infirmerie. Toi, tu lances l'enregistrement du téléphone… et tu pousses la porte des toilettes.", [
        S("Lui se serait caché", "hallway", "medium", [LU("look_around", pos="center")], mood="gloomy", tag=T59),
        S("tu lances l'enregistrement", "hallway", "closeup", [LU("phone")], items=[{"name": "phone_rec_toilets", "place": "hand"}], mood="gloomy", tag=T59),
        S("tu pousses la porte", TOI, "wide", [LU("walk", pos="center", move="enter_left")], sfx=["door"], camera="zoom_in", tag=T00),
    ], ["l'enregistrement", "la porte des toilettes"]),
    ("Ils sont trois. Dylan ferme le verrou : « [G:menace] Alors… t'es venu, en fait. »", [
        S("Ils sont trois", TOI, "wide", [DY("angry", pos="left"), KE("laugh", pos="center"), SA("laugh", pos="right")], camera="zoom_in", tag=T00),
        S("ferme le verrou", TOI, "medium", [DY("talk", pos="center")], sfx=["door"], tag=T00),
    ], ["trois", "t'es venu"]),
    ("Tu frappes le premier… ou tu leur montres ce que ton téléphone filme ? Et vous, quel choix feriez-vous ?", [
        S("Tu frappes le premier", TOI, "wide", [LU("angry", pos="left"), DY("laugh", pos="right")], camera="shake", tag=T00, focus=0),
        S("ce que ton téléphone filme", TOI, "insert", [], items=[{"name": "phone_rec_toilets", "place": "big"}], camera="zoom_in", tag=T00),
        S("Et vous", TOI, "wide", [DY("angry", pos="left"), LU("think", pos="center"), KE("angry", pos="right")],
          thought="?", camera="zoom_in", tag=T00, focus=1),
    ], ["le premier", "quel choix"]),
]

question = "Et si tu te réveillais dans le corps d'un collégien harcelé ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Tu te réveilles dans le corps d'un collégien harcelé",
    "youtube_description": "",
    "tags": ["et si", "tu te réveilles dans le corps de", "harcèlement", "collège", "histoire", "émotion", "animation 3D", "ifstorm"],
    "short_title": "Tu te réveilles dans le corps d'un collégien harcelé 😨 #Shorts",
    "thumbnail_text": "10H",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded 3D school toilets, three bullies waiting, no text.",
    "thumbnail_other_label": "DYLAN",
    "thumbnail_shot": S("", TOI, "wide", [DY("angry", pos="left"), LU("scared", pos="center"), KE("laugh", pos="right")]),
    "next_episode_teaser": "Dylan",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_corps_1_college")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("sad_piano\n", encoding="utf-8")
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots, "
      f"{sum(len(n) for n, _, _ in scenes)} caractères")
