"""Short « QI infini », PARTIE 1 (idée de Bryan du 09/12, script validé par lui le 09/12 à 8h28 dans le doc
claude.ai/artifact/TA7vbV7DqJGznntAej8Prn).
Recette du 08/12 : menace à heure fixe (7h42) dès la 1re phrase, preuve en moins de 15 s (la tasse de ta mère),
escalade (bouton du gaz ouvert exprès, trace de gant), explosion, retournement (traces vers la maison d'en face,
SMS « Tu n'étais pas censé te réveiller »), FIN = vote A/B. Compréhensible seul."""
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
GRIS = lambda a="idle", **k: C("stranger", a, **k)  # noqa: E731
DOG = {"name": "dog", "place": "ground"}
SMS = lambda txt, hr: {"name": "phone_sms", "place": "big", "label": f"Numéro inconnu|{txt}|{hr}"}  # noqa: E731

scenes = [
    ("Tu t'es réveillé ce matin avec un QI infini. Et la première chose que ton cerveau a calculée, c'est que dans quatre minutes, ta maison explose.", [
        S("Tu t'es réveillé", "bedroom", "wide", [ME("lie_awake")], fx=["math"], camera="zoom_in", mood="night", label="QI : ∞ / PARTIE 1"),
        S("ton cerveau a calculée", "bedroom", "closeup", [ME("think")], fx=["math"], camera="zoom_in", mood="night", tag="QI ∞ · 7h38"),
        S("quatre minutes", "bedroom", "insert", [], items=[{"name": "house_xray", "place": "big"}], fx=["math"], sfx=["heartbeat"], mood="danger", tag="7h38 · 4:00"),
        S("ta maison explose", "bedroom", "closeup", [ME("shock")], fx=["exclamation"], camera="shake", mood="danger", tag="7h38 · 4:00"),
    ], ["QI infini", "quatre minutes", "explose"]),
    ("Tu ne sais pas comment tu le sais. Mais tu vois tout. La vitesse de la poussière. Le cœur de ton chien qui bat trop vite. Et une odeur, minuscule, que personne d'autre ne sent. Du gaz.", [
        S("Tu ne sais pas", "bedroom", "medium", [ME("look_around")], fx=["math"], mood="night", tag="QI ∞ · 7h38"),
        S("la poussière", "bedroom", "wide", [ME("think", pos="left")], fx=["math", "sparkle"], camera="pan_right", mood="night", tag="QI ∞ · 7h38", focus=0),
        S("ton chien", "living_room", "medium", [], items=[{"name": "dog_face", "place": "pop"}], fx=["math"], sfx=["heartbeat"], mood="night", tag="QI ∞ · 7h39"),
        S("une odeur", "kitchen", "wide", [ME("look_around", pos="left")], fx=["gas"], camera="pan_left", mood="night", tag="QI ∞ · 7h39"),
        S("Du gaz", "kitchen", "closeup", [ME("shock")], fx=["gas", "sweat"], camera="zoom_in", mood="danger", tag="7h39 · 3:00"),
    ], ["tout", "chien", "gaz"]),
    ("Tu descends. Ta mère boit son café. Ton cerveau te dit : sa tasse tombe dans trois secondes. Trois. Deux. Un.", [
        S("Tu descends", "kitchen", "wide", [MOM("drink", pos="right"), ME("walk", pos="left")], camera="pan_right", mood="morning", tag="QI ∞ · 7h39", focus=1),
        S("sa tasse tombe", "kitchen", "medium", [MOM("drink")], fx=["math"], mood="morning", tag="QI ∞ · 7h39"),
        S("Trois", "kitchen", "insert", [], items=[{"name": "cup", "place": "big"}], big="3", sfx=["tick"], mood="morning", tag="QI ∞ · 7h39"),
        S("Deux", "kitchen", "insert", [], items=[{"name": "cup", "place": "big"}], big="2", sfx=["tick"], camera="zoom_in", mood="morning", tag="QI ∞ · 7h39"),
        S("Un", "kitchen", "insert", [], items=[{"name": "cup", "place": "fall"}], big="1", sfx=["tick"], camera="zoom_in", mood="morning", tag="QI ∞ · 7h39"),
    ], ["tasse", "trois secondes"]),
    ("« [FA] Mais, comment tu savais ? »", [
        S("comment tu savais", "kitchen", "closeup", [MOM("shock")], fx=["exclamation"], sfx=["glass"], camera="shake", mood="morning", tag="QI ∞ · 7h39"),
    ], ["savais"]),
    ("Pas le temps. Il reste trois minutes. Le bouton du gaz est ouvert à fond. Et dessus, une trace de gant. Quelqu'un l'a ouvert exprès. Cette nuit. Pendant que vous dormiez.", [
        S("Pas le temps", "kitchen", "medium", [ME("panic")], fx=["gas"], camera="shake", mood="danger", tag="7h39 · 3:00"),
        S("Le bouton du gaz", "kitchen", "insert", [], items=[{"name": "gas_knob", "place": "big"}], fx=["gas"], camera="zoom_in", mood="night", tag="7h40"),
        S("une trace de gant", "kitchen", "insert", [], items=[{"name": "gas_knob", "place": "big"}], fx=["math"], camera="zoom_in", mood="danger", tag="7h40"),
        S("Quelqu'un l'a ouvert", "kitchen", "wide", [GRIS("sneak", pos="right")], sfx=["footsteps"], camera="pan_left", mood="flashback", tag="CETTE NUIT"),
        S("Pendant que vous dormiez", "bedroom", "wide", [LILA("sleep", pos="center")], mood="night", tag="CETTE NUIT"),
    ], ["trois minutes", "gaz", "gant", "exprès"]),
    ("« [H:peur] Maman, on sort. Maintenant. » « [FA] Arrête, je ne sens rien du tout. » Normal. Il faut un QI infini pour le sentir. Ton cerveau teste mille phrases en une seconde. Une seule marche.", [
        S("Maman, on sort", "kitchen", "wide", [MOM("arms_crossed", pos="right"), ME("point", pos="left")], fx=["gas"], mood="danger", tag="7h40 · 2:00", focus=1),
        S("Arrête", "kitchen", "closeup", [MOM("arms_crossed")], mood="morning", tag="7h40 · 2:00"),
        S("Normal", "kitchen", "closeup", [ME("think")], fx=["math"], camera="zoom_in", mood="night", tag="7h41 · 1:30"),
        S("mille phrases", "kitchen", "closeup", [ME("think")], fx=["math", "speed_lines"], camera="zoom_in", mood="night", tag="7h41 · 1:30"),
        S("Une seule marche", "kitchen", "closeup", [ME("happy")], fx=["idea"], mood="night", tag="7h41 · 1:30"),
    ], ["sors", "QI infini", "mille phrases"]),
    ("« [H] Maman. Lila dort juste au-dessus de la cuisine. »", [
        S("Lila dort", "kitchen", "medium", [MOM("idle", pos="right"), ME("talk", pos="left")], mood="gloomy", tag="7h41 · 1:00", focus=1),
        S("au-dessus de la cuisine", "kitchen", "closeup", [MOM("shock")], fx=["exclamation"], camera="shake", mood="danger", tag="7h41 · 1:00"),
    ], ["Lila", "au-dessus"]),
    ("Elle part en courant. Lila dans les bras, le chien, la porte. Sept heures quarante-deux.", [
        S("Elle part en courant", "living_room", "wide", [MOM("run", pos="center", holding="sister_back")], sfx=["run"], camera="pan_right", mood="danger", tag="7h41 · 0:30"),
        S("le chien, la porte", "front_door", "wide", [MOM("run", pos="center"), ME("run", pos="left")], items=[DOG], sfx=["door"], camera="pan_left", mood="night", tag="7h41 · 0:10", focus=1),
        S("Sept heures quarante-deux", "street", "insert", [], items=[{"name": "house_burning", "place": "big"}], fx=["flash", "explosion", "fire"], sfx=["boom"], camera="shake", mood="danger", tag="7h42"),
    ], ["courant", "Lila", "quarante-deux"]),
    ("Vous êtes vivants. Mais ton cerveau continue de calculer. Des traces de pas dans le givre. Taille quarante-trois. Elles ne partent pas de chez toi. Elles vont jusqu'à la maison d'en face. Et ton téléphone vibre.", [
        S("Vous êtes vivants", "front_door", "wide", [MOM("hug", pos="center"), LILA("hug", pos="right"), ME("tired", pos="left")], fx=["fire"], mood="night", tag="7h42"),
        S("continue de calculer", "house_across", "closeup", [ME("think")], fx=["math"], mood="night", tag="QI ∞ · 7h43"),
        S("Des traces de pas", "house_across", "wide", [], fx=["math"], camera="pan_left", mood="night", tag="QI ∞ · 7h43"),
        S("Taille quarante-trois", "house_across", "wide", [], big="43", camera="zoom_in", mood="night", tag="QI ∞ · 7h43"),
        S("Elles ne partent pas", "house_across", "wide", [], camera="pan_right", fx=["math"], mood="night", tag="QI ∞ · 7h43"),
        S("la maison d'en face", "house_across", "wide", [ME("scared", pos="left")], camera="zoom_in", sfx=["heartbeat"], mood="night", tag="QI ∞ · 7h43", focus=0),
        S("ton téléphone vibre", "house_across", "insert", [], items=[{"name": "phone", "place": "big"}], sfx=["vibrate"], camera="shake", mood="night", tag="7h43"),
    ], ["vivants", "traces de pas", "quarante-trois", "en face"]),
    ("Numéro inconnu : « Tu n'étais pas censé te réveiller. »", [
        S("Numéro inconnu", "house_across", "insert", [], items=[SMS("Tu n'étais pas censé te réveiller.", "07:43")], sfx=["notif"], camera="zoom_in", mood="night", tag="7h43"),
        S("te réveiller", "house_across", "wide", [ME("shock", pos="left")], fx=["exclamation"], camera="shake", mood="danger", tag="7h43", focus=0),
    ], ["inconnu", "réveiller"]),
    ("Tu fais quoi ? A : tu traverses la rue, maintenant. B : tu dis tout à ta mère et à la police. Dis-le en commentaire, et abonne-toi pour la partie deux.", [
        S("Tu fais quoi", "house_across", "closeup", [ME("scared")], thought="?", camera="zoom_in", mood="night", tag="QI ∞"),
        S("A : tu traverses", "house_across", "wide", [ME("walk", pos="left")], camera="zoom_in", mood="night", tag="A"),
        S("B : tu dis tout", "front_door", "wide", [MOM("hug", pos="center"), ME("talk", pos="left"), C("police", "talk", pos="right")], mood="night", tag="B"),
        S("Dis-le en commentaire", "house_across", "wide", [ME("scared", pos="left")], label="A : TRAVERSER / B : LA POLICE", mood="night", focus=0),
    ], ["traverses", "police", "commentaire"]),
]

question = "Et si tu te réveillais avec un QI infini ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "QI infini : ta maison explose à 7h42, partie 1",
    "youtube_description": "A : tu traverses la rue. B : tu dis tout à ta mère et à la police. Ton choix en commentaire décide de la partie 2.\n\n#histoire #animation #pov",
    "tags": ["histoire", "pov", "animation", "qi infini", "génie", "mystère", "famille", "partie 1", "et si", "ifstorm"],
    "short_title": "QI infini : ta maison explose à 7h42 😱 Partie 1 #Shorts",
    "thumbnail_text": "QI ∞",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded bedroom at night, floating equations, no text.",
    "thumbnail_other_label": "",
    "thumbnail_shot": S("", "bedroom", "medium", [ME("shock")], fx=["math"]),
    "next_episode_teaser": "ton choix : traverser la rue ou la police",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_qi_1")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("suspense\n", encoding="utf-8")
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots")
