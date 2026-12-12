"""Short « Tout ce que tu fais à ta maquette arrive en vrai » (12/12, idée de Bryan). Un seul épisode, règles 20 k
(docs/regles-shorts-ifstorm.md) : choc dès la 1re seconde (tu souffles sur la maquette → tempête dans la vraie rue),
5 plans en 3 s, escalade (inondation, tu te vois dans ta petite maison, quelqu'un souffle sur TA ville, la vitre au
bout du monde), visage géant à CONTRE-JOUR derrière la vitre (le spectateur s'imagine que c'est lui), le héros regarde
la caméra et parle au spectateur : abonne-toi + like pour l'aider à sortir, fin A/B."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.models import VideoScript  # noqa: E402


def C(role, action="idle", **k):
    return {"role": role, "action": action, **k}


def S(says, bg, framing="wide", chars=(), **k):
    return {"says": says, "bg": bg, "framing": framing, "chars": list(chars), **k}


ME = lambda a="idle", **k: C("hero", a, **k)  # noqa: E731
VOIS = lambda a="idle", **k: C("neighbor", a, **k)  # noqa: E731

scenes = [
    ("Tout ce que tu fais à la maquette de ta ville arrive en vrai.", [
        S("Tout ce que tu fais", "maquette", "wide", [], camera="zoom_in", label="TA VILLE EN MAQUETTE"),
        S("à la maquette de ta ville", "garage", "medium", [ME("point", pos="center")], camera="zoom_in"),
        S("arrive en vrai", "street", "wide", [C("boy", "shock", pos="left"), VOIS("scared", pos="right")], fx=["exclamation"], sfx=["boom"], camera="shake", mood="danger"),
    ], ["maquette", "en vrai"]),
    ("Tu l'as construite dans ton garage, rue par rue. Un soir, tu souffles dessus pour enlever la poussière. Et dehors, une tempête arrache les arbres de ta rue.", [
        S("Tu l'as construite dans ton garage", "garage", "wide", [ME("place", pos="center")], camera="pan_right"),
        S("rue par rue", "maquette", "medium", [], camera="pan_left"),
        S("tu souffles dessus", "garage", "closeup", [ME("whisper")], fx=["leaves"], sfx=["wind"], camera="zoom_in"),
        S("pour enlever la poussière", "maquette", "wide", [], fx=["leaves"], sfx=["wind"], camera="pan_right"),
        S("Et dehors", "street", "medium", [C("boy", "scared", pos="left"), C("girl", "cower", pos="right")], fx=["leaves", "speed_lines"], sfx=["wind"], camera="shake", mood="gloomy"),
        S("une tempête arrache les arbres", "street", "wide", [VOIS("cower", pos="left"), C("boy", "run", pos="right")], fx=["leaves", "rain"], sfx=["wind"], camera="shake", mood="danger"),
    ], ["garage", "souffles", "tempête"]),
    ("Tu renverses un verre d'eau dans la rue des Lilas. Dix secondes plus tard, la vraie rue des Lilas est sous l'eau.", [
        S("Tu renverses un verre d'eau", "garage_flood", "medium", [ME("shock", pos="center")], sfx=["splash"], camera="zoom_in"),
        S("dans la rue des Lilas", "maquette_flood", "wide", [], sfx=["splash"], camera="pan_left"),
        S("Dix secondes plus tard", "garage", "closeup", [ME("phone")], items=[{"name": "phone_sms", "place": "hand", "label": "ALERTE|Inondation rue des Lilas|10:42"}], sfx=["notif"], camera="zoom_in"),
        S("sous l'eau", "rue_inondee", "wide", [VOIS("scared", pos="center")], fx=["rain"], sfx=["splash"], camera="shake", mood="gloomy"),
    ], ["verre d'eau", "Lilas", "sous l'eau"]),
    ("Ce n'est pas un hasard. C'est ta maquette.", [
        S("Ce n'est pas un hasard", "garage", "closeup", [ME("shock")], fx=["shock_rays"], sfx=["boom"], camera="shake"),
        S("C'est ta maquette", "maquette_flood", "medium", [], camera="zoom_in"),
    ], ["hasard", "ta maquette"]),
    ("Alors tu te penches sur ta propre maison. Et par la petite fenêtre, tu te vois. Un petit toi, penché sur une petite maquette.", [
        S("tu te penches", "garage", "medium", [ME("sneak", pos="center")], camera="zoom_in"),
        S("sur ta propre maison", "maquette", "medium", [], camera="zoom_in"),
        S("tu te vois", "maquette_moi", "closeup", [], sfx=["heartbeat"], camera="zoom_in", mood="night"),
        S("Un petit toi", "garage", "closeup", [ME("shock")], fx=["exclamation"], camera="shake"),
        S("penché sur une petite maquette", "maquette_moi", "medium", [], sfx=["heartbeat"], camera="pan_right", mood="night"),
    ], ["ta maison", "tu te vois", "petit toi"]),
    ("Et là, un vent glacé traverse ton garage. Quelqu'un vient de souffler. Sur TA ville.", [
        S("un vent glacé", "garage_cold", "wide", [ME("cower", pos="center")], fx=["leaves", "snow"], sfx=["wind"], camera="shake"),
        S("Quelqu'un vient de souffler", "garage_cold", "closeup", [ME("scared")], fx=["leaves"], sfx=["wind"], camera="zoom_in"),
        S("Sur TA ville", "street", "wide", [ME("look_around", pos="center")], fx=["leaves"], camera="shake", mood="danger"),
    ], ["vent glacé", "souffler", "TA ville"]),
    ("Tu cours jusqu'au bout de la ville. Et tu tapes contre une vitre. Immense.", [
        S("Tu cours", "street", "wide", [ME("run", pos="center")], fx=["speed_lines"], sfx=["footsteps"], camera="pan_left", mood="danger"),
        S("jusqu'au bout de la ville", "vitre", "wide", [ME("run", pos="center")], fx=["speed_lines"], camera="zoom_in"),
        S("tu tapes contre une vitre", "vitre", "medium", [ME("push", pos="center")], sfx=["impact"], camera="shake"),
        S("Immense", "vitre", "wide", [ME("shock", pos="center")], camera="pan_right"),
    ], ["cours", "vitre", "Immense"]),
    ("Elle se fissure. Derrière, dans le noir, un visage géant te regarde.", [
        S("Elle se fissure", "vitre_visage", "medium", [ME("cower", pos="center")], fx=["flash"], sfx=["crack"], camera="shake"),
        S("un visage géant", "visage", "wide", [], sfx=["heartbeat"], camera="zoom_in"),
        S("te regarde", "vitre_visage", "wide", [ME("scared", pos="center")], sfx=["heartbeat"], camera="zoom_in"),
    ], ["fissure", "visage géant"]),
    ("« Toi. Oui, toi, derrière ton écran. Je te vois. »", [
        S("Toi", "vitre_visage", "closeup", [ME("point")], camera="zoom_in"),
        S("derrière ton écran", "visage", "wide", [], camera="zoom_in"),
        S("Je te vois", "vitre_visage", "closeup", [ME("talk")], camera="zoom_in"),
    ], ["Toi", "écran", "Je te vois"]),
    ("« Aide-moi à sortir d'ici. Abonne-toi, et like la vidéo. Chaque like fissure la vitre. »", [
        S("Aide-moi à sortir d'ici", "vitre_visage", "closeup", [ME("scared")], camera="zoom_in"),
        S("Abonne-toi", "vitre_visage", "medium", [ME("point", pos="center")], fx=["exclamation"], camera="zoom_in", label="ABONNE-TOI"),
        S("et like la vidéo", "vitre_visage", "medium", [ME("cheer", pos="center")], fx=["hearts"], camera="zoom_in", label="LIKE"),
        S("Chaque like fissure la vitre", "vitre_visage", "wide", [ME("push", pos="center")], sfx=["crack"], camera="shake"),
    ], ["Aide-moi", "Abonne-toi", "like"]),
    ("« Et dis-moi en commentaire. A : je casse la vitre. B : je reste dans ma ville. »", [
        S("A : je casse la vitre", "vitre_visage", "medium", [ME("strong", pos="center")], fx=["lightning"], camera="zoom_in", tag="A"),
        S("B : je reste dans ma ville", "street", "wide", [ME("sad", pos="center")], camera="pan_right", tag="B"),
        S("en commentaire", "vitre_visage", "closeup", [ME("talk")], label="A : SORTIR / B : RESTER", camera="zoom_in"),
    ], ["commentaire", "casse la vitre", "reste"]),
]

question = "Et si tout ce que tu faisais à la maquette de ta ville arrivait en vrai ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Tout ce que tu fais à ta maquette arrive en vrai…",
    "youtube_description": "Il t'a vu. Abonne-toi et like pour l'aider à sortir. A : il casse la vitre. B : il reste dans sa ville. Ton choix en commentaire.\n\n#histoire #animation #pov",
    "tags": ["histoire", "pov", "animation", "maquette", "simulation", "pouvoir", "et si", "ville", "ifstorm"],
    "short_title": "Tout ce que tu fais à ta maquette arrive en vrai… 😨 #Shorts",
    "thumbnail_text": "MAQUETTE",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded miniature city in a garage, no text.",
    "thumbnail_other_label": "",
    "thumbnail_shot": S("", "garage", "wide", [ME("shock")]),
    "next_episode_teaser": "ton choix : sortir ou rester",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_maquette_1")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("suspense\n", encoding="utf-8")
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots")
