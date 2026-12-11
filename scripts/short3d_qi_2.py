"""Short « QI infini », PARTIE 2 (11/12 12h). Vote de la P1 : B (tout dire à ta mère et à la police) très majoritaire.
Bryan (11/12 3h38) : plus de validation, on tourne directement. Règles 20 k (docs/regles-shorts-ifstorm.md, PR 68) :
idée en une phrase sur toi, choc dès la 1re seconde, image forte avant 3 s, un plan toutes les 0,5-1 s au début,
escalade toutes les ~10 s, retournement (ta mère appelle le policier), fin A/B. Compréhensible sans la P1.
Doc : claude.ai/artifact/UTazQsCkz4TYi6oNWjRbQ6"""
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
MOM = lambda a="idle", **k: C("mom", a, **k)  # noqa: E731
LILA = lambda a="idle", **k: C("sister", a, **k)  # noqa: E731
COP = lambda a="idle", **k: C("police", a, **k)  # noqa: E731
BIG = lambda n, label="": {"name": n, "place": "big", **({"label": label} if label else {})}  # noqa: E731
SMS = lambda txt, hr: {"name": "phone_sms", "place": "big", "label": f"Numéro inconnu|{txt}|{hr}"}  # noqa: E731

scenes = [
    ("Tu t'es réveillé ce matin avec un QI infini. Quelqu'un a fait exploser ta maison. Et il sait que tu es vivant.", [
        S("Tu t'es réveillé", "house_across", "insert", [], items=[BIG("house_burning")], fx=["fire", "flash"], sfx=["boom"], camera="shake", mood="danger", label="QI : ∞ / PARTIE 2"),
        S("ce matin", "front_door", "closeup", [ME("scared")], fx=["fire", "sweat"], camera="shake", mood="danger", tag="QI ∞ · 7h43"),
        S("un QI infini", "house_across", "closeup", [ME("shock")], fx=["math"], camera="zoom_in", mood="night", tag="QI ∞ · 7h43"),
        S("Quelqu'un a fait exploser", "front_door", "wide", [MOM("hug", pos="center"), LILA("scared", pos="right"), ME("scared", pos="left")], fx=["fire"], camera="pan_right", mood="danger", tag="QI ∞ · 7h43", focus=2),
        S("ta maison", "house_across", "insert", [], items=[BIG("house_burning")], fx=["fire"], camera="zoom_in", mood="danger", tag="QI ∞ · 7h43"),
        S("il sait que tu es vivant", "house_across", "insert", [], items=[SMS("Tu n'étais pas censé te réveiller.", "07:43")], sfx=["notif"], camera="shake", mood="night", tag="QI ∞ · 7h43"),
    ], ["QI infini", "exploser", "vivant"]),
    ("Alors tu fais ce que ton cerveau dit de plus sûr. Tu dis tout à la police.", [
        S("ton cerveau", "house_across", "closeup", [ME("think")], fx=["math"], camera="zoom_in", mood="night", tag="QI ∞ · 7h50"),
        S("Tu dis tout à la police", "street", "wide", [ME("talk", pos="left"), COP("idle", pos="right")], items=[{"name": "police_van", "place": "drive_across"}], sfx=["horn"], camera="pan_right", mood="morning", tag="QI ∞ · 7h50", focus=0),
    ], ["cerveau", "police"]),
    ("« Monsieur, les traces de pas vont jusqu'à la maison d'en face. » Le policier note. Et ton cerveau voit ses chaussures. Du givre sur la semelle. Taille quarante-trois.", [
        S("les traces de pas", "house_across", "wide", [ME("point", pos="left"), COP("idle", pos="right")], fx=["math"], camera="pan_left", mood="morning", tag="QI ∞ · 7h52", focus=0),
        S("Le policier note", "house_across", "closeup", [COP("talk")], items=[{"name": "notebook", "place": "hand"}], mood="morning", tag="QI ∞ · 7h52"),
        S("ses chaussures", "house_across", "closeup", [ME("think")], fx=["math"], camera="zoom_in", mood="night", tag="QI ∞ · 7h52"),
        S("Du givre sur la semelle", "house_across", "insert", [], items=[BIG("boot_sole_43")], fx=["math"], sfx=["heartbeat"], camera="zoom_in", mood="night", tag="QI ∞ · 7h52"),
        S("Taille quarante-trois", "house_across", "insert", [], items=[BIG("boot_sole_43")], big="43", camera="zoom_in", mood="danger", tag="QI ∞ · 7h52"),
    ], ["traces de pas", "chaussures", "quarante-trois"]),
    ("Les mêmes traces. « [H] Monte dans la voiture, petit. On va prendre ta déposition au commissariat. » Et ta mère te pousse vers la portière.", [
        S("Les mêmes traces", "house_across", "closeup", [ME("shock")], fx=["exclamation"], camera="shake", mood="danger", tag="QI ∞ · 7h53"),
        S("Monte dans la voiture", "street", "closeup", [COP("smile")], camera="zoom_in", mood="morning", tag="QI ∞ · 7h53"),
        S("ta déposition", "street", "wide", [COP("point", pos="right"), ME("scared", pos="left")], items=[{"name": "police_van", "place": "behind"}], mood="morning", tag="QI ∞ · 7h53", focus=1),
        S("ta mère te pousse", "street", "wide", [MOM("point", pos="right"), ME("scared", pos="left")], camera="pan_left", mood="gloomy", tag="QI ∞ · 7h54", focus=1),
    ], ["mêmes traces", "voiture", "ta mère"]),
    ("Clac. Les portières se verrouillent. Ton cerveau calcule la route. Le commissariat, c'est à gauche. Il tourne à droite. Vers la forêt.", [
        S("Les portières se verrouillent", "police_car", "medium", [ME("scared", pos="left"), COP("drive", pos="right")], sfx=["door", "thud"], camera="shake", mood="gloomy", tag="QI ∞ · 7h55", focus=0),
        S("Ton cerveau calcule", "police_car", "closeup", [ME("think")], fx=["math"], camera="zoom_in", mood="night", tag="QI ∞ · 7h55"),
        S("Le commissariat", "police_car", "insert", [], items=[BIG("gps_forest")], fx=["math"], camera="zoom_in", mood="gloomy", tag="QI ∞ · 7h56"),
        S("Il tourne à droite", "police_car", "medium", [COP("drive")], camera="pan_right", mood="gloomy", tag="QI ∞ · 7h56"),
        S("Vers la forêt", "forest_road", "wide", [], items=[{"name": "police_van", "place": "drive_across"}], sfx=["car"], camera="pan_right", mood="gloomy", tag="QI ∞ · 7h57"),
    ], ["verrouillent", "gauche", "droite", "forêt"]),
    ("Le téléphone du policier sonne. « [H] Oui, madame. Il est avec moi. Comme prévu. » Sur l'écran, un prénom. Nathalie. Ta mère.", [
        S("Le téléphone du policier", "police_car", "medium", [COP("phone")], sfx=["vibrate"], camera="zoom_in", mood="gloomy", tag="QI ∞ · 7h58"),
        S("Il est avec moi", "police_car", "closeup", [COP("smile")], camera="zoom_in", mood="danger", tag="QI ∞ · 7h58"),
        S("Sur l'écran", "police_car", "insert", [], items=[BIG("call_incoming", "Nathalie|mobile")], sfx=["heartbeat"], camera="zoom_in", mood="danger", tag="QI ∞ · 7h58"),
        S("Ta mère", "police_car", "closeup", [ME("shock")], fx=["exclamation", "shock_rays"], sfx=["boom"], camera="shake", mood="danger", tag="QI ∞ · 7h58"),
    ], ["sonne", "comme prévu", "ta mère"]),
    ("Et ton cerveau rejoue tout. La tasse de ta mère. Elle n'a pas eu peur quand elle est tombée. Elle savait. Le message de ce matin venait de son téléphone.", [
        S("ton cerveau rejoue tout", "police_car", "closeup", [ME("think")], fx=["math"], camera="zoom_in", mood="night", tag="QI ∞ · 7h59"),
        S("La tasse de ta mère", "kitchen", "insert", [], items=[{"name": "cup", "place": "fall"}], sfx=["glass"], mood="flashback", tag="CE MATIN"),
        S("Elle n'a pas eu peur", "kitchen", "closeup", [MOM("smile")], mood="flashback", tag="CE MATIN"),
        S("Elle savait", "kitchen", "closeup", [MOM("smile")], fx=["math"], camera="zoom_in", mood="flashback", tag="CE MATIN"),
        S("son téléphone", "police_car", "closeup", [ME("cry")], fx=["sweat"], camera="zoom_in", mood="danger", tag="QI ∞ · 7h59"),
    ], ["tasse", "savait", "son téléphone"]),
    ("Tu fais quoi ? A : tu sautes de la voiture en marche. B : tu fais semblant de ne rien savoir. Dis-le en commentaire, la partie trois sort avec ton choix.", [
        S("Tu fais quoi", "police_car", "closeup", [ME("scared")], thought="?", camera="zoom_in", mood="danger", tag="QI ∞"),
        S("A : tu sautes", "forest_road", "wide", [ME("run", pos="left")], items=[{"name": "police_van", "place": "drive_across"}], camera="pan_left", mood="gloomy", tag="A"),
        S("B : tu fais semblant", "police_car", "medium", [ME("smile", pos="left"), COP("drive", pos="right")], mood="gloomy", tag="B", focus=0),
        S("Dis-le en commentaire", "forest_road", "wide", [], items=[{"name": "police_van", "place": "drive_across"}], label="A : SAUTER / B : FAIRE SEMBLANT", mood="gloomy"),
    ], ["sautes", "semblant", "commentaire"]),
]

question = "Et si tu te réveillais avec un QI infini ? (partie 2)"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "QI infini : le policier ne va pas au commissariat, partie 2",
    "youtube_description": "A : tu sautes de la voiture en marche. B : tu fais semblant de ne rien savoir. Ton choix en commentaire décide de la partie 3.\n\n#histoire #animation #pov",
    "tags": ["histoire", "pov", "animation", "qi infini", "génie", "mystère", "famille", "partie 2", "et si", "ifstorm"],
    "short_title": "QI infini : le policier ne va pas au commissariat 😱 Partie 2 #Shorts",
    "thumbnail_text": "QI ∞",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded police car on a foggy forest road, no text.",
    "thumbnail_other_label": "",
    "thumbnail_shot": S("", "police_car", "medium", [ME("shock")], fx=["math"]),
    "next_episode_teaser": "ton choix : sauter ou faire semblant",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_qi_2")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("suspense\n", encoding="utf-8")
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots")
