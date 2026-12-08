"""Short « Ne fais confiance à personne », PARTIE 1 (série de 18h, 09/12).
1re série écrite avec la RECETTE du 08/12 (Bryan : « 80 k vues par Short, l'histoire est primordiale ») :
modèle = séries POV survie de la chaîne « Dans cette ville » (@Comment_survivre : 662 k → 421 k → 172 k par partie)
+ nos hits (Monstre P1/P3 : danger physique dans les 3 premières secondes, famille).
- menace à heure fixe annoncée dès la 1re réplique (« avant 20 h »), compteur en coin ;
- preuve en moins de 15 s (le téléphone de papa sonne dans le sac de ta mère) ;
- escalade toutes les ~10 s (SMS inconnu, Sami sait, l'homme à la grille, le faux oncle) ;
- FIN = VOTE A/B en commentaire, la partie 2 (le lendemain) commence pile sur ce choix."""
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
DAD = lambda a="idle", **k: C("dad", a, **k)  # noqa: E731
MOM = lambda a="idle", **k: C("mom", a, **k)  # noqa: E731
SAMI = lambda a="idle", **k: C("sami", a, **k)  # noqa: E731
GRIS = lambda a="idle", **k: C("stranger", a, **k)  # noqa: E731
DIR = lambda a="idle", **k: C("teacher", a, **k)  # noqa: E731
SMS = lambda txt, hr: {"name": "phone_sms", "place": "big", "label": f"Numéro inconnu|{txt}|{hr}"}  # noqa: E731

scenes = [
    ("Trois heures douze. Quelqu'un marche dans ta maison. Ton père entre dans ta chambre, terrifié : « [H:peur] Ne fais confiance à personne avant vingt heures. Personne. »", [
        S("Quelqu'un marche", "living_room", "wide", [GRIS("sneak", pos="center")], sfx=["footsteps"], camera="pan_right", mood="night", tag="03h12"),
        S("Ton père entre", "bedroom", "wide", [DAD("scared", pos="right"), ME("shock", pos="left")], fx=["exclamation"], camera="shake", mood="night", tag="03h12", focus=0),
        S("Ne fais confiance", "bedroom", "closeup", [DAD("whisper")], fx=["sweat"], camera="zoom_in", mood="night", tag="03h12"),
        S("Personne", "bedroom", "medium", [DAD("point", pos="right"), ME("scared", pos="left")], camera="shake", mood="night", tag="AVANT 20H"),
    ], ["Trois heures douze", "personne", "vingt heures"]),
    ("Au matin, il a disparu. Ta mère sourit : « [FA] Papa est parti tôt au travail. » Et là… le téléphone de ton père sonne. Dans le sac de ta mère.", [
        S("Au matin", "kitchen", "wide", [MOM("cook", pos="right"), ME("think", pos="left")], camera="pan_left", mood="morning", tag="7h02", focus=0),
        S("Papa est parti", "kitchen", "medium", [MOM("talk")], mood="morning", tag="7h02"),
        S("le téléphone sonne", "kitchen", "insert", [], items=[{"name": "phone", "place": "big"}], sfx=["vibrate"], camera="shake", mood="morning", tag="7h03"),
        S("Dans le sac", "kitchen", "closeup", [ME("shock")], fx=["exclamation"], camera="zoom_in", mood="gloomy", tag="7h03"),
    ], ["disparu", "téléphone", "sac de ta mère"]),
    ("Elle te ment. Ton téléphone vibre : « C'est papa. Va au collège. Ne lui dis rien. »", [
        S("Elle te ment", "kitchen", "medium", [MOM("smile", pos="right"), ME("nervous", pos="left")], thought="?", mood="gloomy", tag="7h04", focus=1),
        S("C'est papa", "kitchen", "insert", [], items=[SMS("C'est papa. Va au collège. Ne lui dis rien.", "07:04")], sfx=["notif"], camera="zoom_in", mood="gloomy", tag="7h04"),
    ], ["te ment", "papa"]),
    ("Huit heures. Ton pote Sami te demande : « [G] Il est où, ton père ? » Tu n'as rien dit à personne.", [
        S("Huit heures", "school", "wide", [SAMI("walk", pos="right"), ME("walk", pos="left")], camera="pan_right", mood="morning", tag="8h00", focus=1),
        S("Il est où", "school", "closeup", [SAMI("talk")], mood="morning", tag="8h00"),
        S("rien dit", "school", "closeup", [ME("shock")], fx=["sweat"], camera="shake", mood="gloomy", tag="8h01"),
    ], ["Sami", "rien dit"]),
    ("Dix heures. Derrière la grille, un homme en sweat gris te fixe. Le même que cette nuit.", [
        S("Derrière la grille", "school", "wide", [GRIS("idle", pos="right"), ME("scared", pos="left")], camera="zoom_in", mood="gloomy", tag="10h00", focus=0),
        S("Le même", "school", "medium", [GRIS("point")], camera="shake", sfx=["heartbeat"], mood="danger", tag="10h00"),
    ], ["sweat gris", "cette nuit"]),
    ("Midi. Le principal t'arrête : « [H] Ton oncle est venu te chercher. » Tu n'as pas d'oncle.", [
        S("Le principal", "hallway", "wide", [DIR("talk", pos="right"), ME("idle", pos="left")], camera="pan_left", mood="morning", tag="12h00", focus=0),
        S("Ton oncle", "hallway", "closeup", [DIR("point")], mood="morning", tag="12h00"),
        S("pas d'oncle", "hallway", "closeup", [ME("scared")], fx=["sweat"], camera="shake", mood="gloomy", tag="12h01"),
    ], ["oncle", "pas d'oncle"]),
    ("Nouveau message : « Ne sors pas par la grande porte. Cours à la cantine. »", [
        S("Nouveau message", "hallway", "insert", [], items=[SMS("Ne sors pas par la grande porte. Cours à la cantine.", "12:02")], sfx=["notif"], camera="zoom_in", mood="gloomy", tag="12h02"),
        S("Cours", "cafeteria", "wide", [ME("run", pos="center")], camera="pan_right", mood="gloomy", tag="12h02"),
    ], ["grande porte", "cantine"]),
    ("Mais au bout du couloir, ta mère arrive. Elle te tend la main : « [FA] Viens, mon chéri. On rentre. » Et derrière elle… l'homme en sweat gris.", [
        S("ta mère arrive", "hallway", "wide", [MOM("walk", pos="center"), ME("shock", pos="left")], camera="zoom_in", sfx=["footsteps"], mood="gloomy", tag="12h03", focus=0),
        S("Viens, mon chéri", "hallway", "medium", [MOM("give")], mood="warm", tag="12h03"),
        S("Et derrière elle", "hallway", "wide", [GRIS("idle", pos="right"), MOM("smile", pos="center"), ME("scared", pos="left")], camera="shake", sfx=["heartbeat"], mood="danger", tag="12h03", focus=0),
    ], ["ta mère", "sweat gris"]),
    ("Tu prends la main de ta mère, ou tu cours à la cantine ? Dis-le en commentaire : la partie deux suivra ton choix.", [
        S("Tu prends la main", "hallway", "closeup", [ME("think")], thought="?", camera="zoom_in", mood="gloomy", tag="AVANT 20H"),
        S("Dis-le en commentaire", "hallway", "wide", [GRIS("idle", pos="right"), MOM("smile", pos="center"), ME("scared", pos="left")], label="A : TA MÈRE / B : LA CANTINE", mood="gloomy"),
    ], ["ta mère", "cantine", "commentaire"]),
]

question = "Et si ton père te disait : ne fais confiance à personne ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Ne fais confiance à personne, partie 1",
    "youtube_description": "A ou B ? Ton choix en commentaire décide de la partie 2.\n\n#histoire #animation #pov",
    "tags": ["histoire", "pov", "animation", "survie", "mystère", "famille", "partie 1", "ne fais confiance à personne", "ifstorm"],
    "short_title": "Ne fais confiance à PERSONNE avant 20h. Partie 1 😨 #Shorts",
    "thumbnail_text": "PERSONNE",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded school hallway, no text.",
    "thumbnail_other_label": "",
    "thumbnail_shot": S("", "hallway", "medium", [ME("scared")]),
    "next_episode_teaser": "ton choix : ta mère ou la cantine",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_confiance_1")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("suspense\n", encoding="utf-8")
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots")
