"""Short 3D « TA crush », PARTIE 2 (histoire validée par Bryan le 01/12, au LYCÉE).
Suite du Short auto du 01/12 (« Et si tu te réveillais dans le corps de ta crush ? », youtube.com/shorts/CmXXZo51XUo).
Produit output/<dossier>/script.json, que lit `python -m etsi run --resume` (workflow short-3d.yml).
Règle de Bryan : chaque partie 2 a sa PROPRE accroche forte dès la 1re seconde.
Rôles : « toi », coincé dans le corps de Léa = girl ; Léa, coincée dans TON corps = hero (voix [F], comme en partie 1) ;
Théo, le plus populaire = rival (voix [G]) ; la mère de Léa = mom (voix [FA])."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.models import VideoScript  # noqa: E402


def C(role, action="idle", **k):
    return {"role": role, "action": action, **k}


def S(says, bg, framing="wide", chars=(), **k):
    return {"says": says, "bg": bg, "framing": framing, "chars": list(chars), **k}


ME = lambda a="idle", **k: C("girl", a, **k)  # noqa: E731   toi, dans le corps de Léa
LEA = lambda a="idle", **k: C("hero", a, **k)  # noqa: E731  Léa, dans ton corps
THEO = lambda a="idle", **k: C("rival", a, **k)  # noqa: E731
MERE = lambda a="idle", **k: C("mom", a, **k)  # noqa: E731
T7, T8, T10, T12, T21, T23 = "JOUR 2 · 7h02", "JOUR 2 · 8h05", "JOUR 2 · 10h15", "JOUR 2 · 12h30", "JOUR 2 · 21h", "JOUR 2 · 23h58"

scenes = [
    ("Ta crush est dans ton corps… et elle vient de lire TOUS tes messages.", [
        S("Ta crush", "bedroom", "closeup", [LEA("phone", holding="phone_notes")], fx=["exclamation"], camera="shake", tag=T7),
        S("et elle vient", "bedroom", "insert", [], items=[{"name": "phone_notes", "place": "big"}], camera="zoom_in", tag=T7),
        S("TOUS tes messages", "bedroom", "closeup", [ME("shock")], fx=["exclamation"], camera="shake", tag=T7),
    ], ["ton corps", "TOUS tes messages"]),
    ("Jour deux. Tu es toujours dans le corps de Léa. Ton téléphone vibre : « [F] Pourquoi j'aime Léa… quarante-sept raisons ?! »", [
        S("Jour deux", "bedroom", "medium", [ME("lie_awake")], fx=["question"], tag=T7),
        S("Ton téléphone vibre", "bedroom", "medium", [ME("phone")], fx=["buzz"], tag=T7),
        S("Pourquoi j'aime", "bedroom", "insert", [], items=[{"name": "phone_notes", "place": "big"}], camera="zoom_in", tag=T7),
        S("quarante-sept", "black", "wide", [], big="47", tag=T7),
    ], ["Pourquoi j'aime Léa", "quarante-sept"]),
    ("Tu veux disparaître. Au lycée, Théo, le plus populaire, t'attend devant ton casier.", [
        S("Tu veux disparaître", "bedroom", "closeup", [ME("facepalm")], tag=T7),
        S("Au lycée", "hallway", "wide", [ME("walk", pos="left", move="enter_left"), THEO("wave", pos="right")], camera="pan_right", tag=T8, focus=1),
        S("le plus populaire", "hallway", "medium", [THEO("point")], fx=["sparkle"], tag=T8),
    ], ["Théo", "casier"]),
    ("« [G] Léa… tu viens à ma soirée ce soir ? »", [
        S("Léa", "hallway", "closeup", [THEO("love")], tag=T8),
        S("tu viens", "hallway", "insert", [], items=[{"name": "party_flyer", "place": "big"}], camera="zoom_in", tag=T8),
    ], ["ma soirée"]),
    ("Tu bégaies, avec la voix de Léa : « [F] Euh… non… merci. » Tout le couloir se retourne.", [
        S("Tu bégaies", "hallway", "closeup", [ME("nervous")], fx=["sweat"], tag=T8),
        S("Euh", "hallway", "closeup", [ME("blush")], tag=T8),
        S("Tout le couloir", "hallway", "wide", [C("crowd", "shock", pos="left"), THEO("shock", pos="center"), C("friend", "shock", pos="right")], fx=["exclamation"], camera="shake", tag=T8, focus=1),
    ], ["non merci", "se retourne"]),
    ("En sport, Léa joue au foot… avec ton corps. Elle dribble. Elle marque. Toute la classe l'applaudit.", [
        S("En sport", "pitch", "wide", [LEA("run", pos="center", moving=True)], items=[{"name": "football", "place": "ground"}], camera="pan_left", tag=T10),
        S("Elle dribble", "pitch", "medium", [LEA("run", moving=True), THEO("shock", pos="right")], items=[{"name": "football", "place": "ground"}], fx=["speed_lines"], tag=T10, focus=0),
        S("Elle marque", "pitch", "insert", [], items=[{"name": "goal", "place": "ground"}, {"name": "football", "place": "ground"}], camera="zoom_in", fx=["flash"], tag=T10),
        S("Toute la classe", "pitch", "medium", [LEA("celebrate", pos="center"), C("friend", "cheer", pos="right")], fx=["confetti"], tag=T10, focus=0),
    ], ["foot", "marque"]),
    ("Pour la première fois de ta vie, ton corps est populaire.", [
        S("Pour la première fois", "pitch", "closeup", [ME("shock")], thought="?!", tag=T10),
        S("ton corps est populaire", "pitch", "closeup", [LEA("cheer")], fx=["stars"], tag=T10),
    ], ["populaire"]),
    ("À midi, elle te glisse un mot : « [F] Minuit. Le pont. Il faut que… » La suite est déchirée.", [
        S("À midi", "cafeteria", "medium", [LEA("give", pos="left", holding="torn_note"), ME("sit", pos="center")], tag=T12, focus=0),
        S("Minuit", "cafeteria", "insert", [], items=[{"name": "torn_note", "place": "big"}], camera="zoom_in", tag=T12),
        S("La suite est déchirée", "cafeteria", "closeup", [ME("think")], fx=["question"], tag=T12),
    ], ["Minuit", "déchirée"]),
    ("Le soir, elle sonne chez Léa. Donc chez toi. Sa mère ouvre : « [FA] C'est ton nouveau copain ? »", [
        S("Le soir", "front_door", "wide", [LEA("wave", pos="center"), ME("shock", pos="far_left")], sfx=["doorbell"], tag=T21, focus=0),
        S("Sa mère ouvre", "front_door", "medium", [MERE("shock", pos="right"), LEA("wave", pos="center")], tag=T21, focus=0),
        S("C'est ton nouveau", "front_door", "closeup", [MERE("laugh")], tag=T21),
        S("copain", "front_door", "closeup", [ME("blush")], fx=["exclamation"], tag=T21),
    ], ["sonne", "nouveau copain"]),
    ("Vingt-trois heures cinquante-huit. Le pont. Elle te prend la main : « [F] Il faut qu'on s'embrasse. »", [
        S("Vingt-trois", "black", "wide", [], big="23h58", tag=T23),
        S("Le pont", "bridge", "wide", [LEA("idle", pos="left"), ME("nervous", pos="right")], camera="zoom_in", tag=T23, focus=1),
        S("Elle te prend", "bridge", "medium", [LEA("hug", pos="left"), ME("shock", pos="right")], tag=T23, focus=1),
        S("Il faut qu'on", "bridge", "closeup", [LEA("love")], fx=["hearts"], tag=T23),
    ], ["Le pont", "embrasse"]),
    ("Tu fermes les yeux… Flash. Quelqu'un vous filme. C'est Théo.", [
        S("Tu fermes les yeux", "bridge", "closeup", [ME("kiss")], camera="zoom_in", fx=["hearts"], tag=T23),
        S("Flash", "bridge", "insert", [], items=[{"name": "phone_rec", "place": "big"}], fx=["flash"], camera="shake", tag=T23),
        S("C'est Théo", "bridge", "closeup", [THEO("laugh", holding="phone_rec")], fx=["exclamation"], camera="zoom_in", tag=T23),
    ], ["Flash", "Théo"]),
    ("Tu l'embrasses quand même… ou tu cours après Théo ? Dis-le en commentaire !", [
        S("Tu l'embrasses", "bridge", "medium", [LEA("kiss", pos="left"), ME("shock", pos="right")], thought="?", tag=T23, focus=1),
        S("ou tu cours", "bridge", "wide", [THEO("run", pos="right", move="exit_right"), ME("point", pos="left")], tag=T23, focus=0),
        S("Dis-le", "bridge", "closeup", [ME("think")], thought="?", tag=T23),
    ], ["quand même", "commentaire"]),
]

# lumière : matin froid dans la chambre, jour au lycée, nuit sur le porche et le pont (les décors de nuit ont leur ambiance)
for k, (_, shots, _) in enumerate(scenes):
    for sh in shots:
        if sh.get("mood") or sh["bg"] in ("black",):
            continue
        if sh["bg"] == "bedroom":
            sh["mood"] = "morning"
        elif sh["bg"] in ("front_door", "bridge"):
            sh["mood"] = "night"

question = "Et si ta crush lisait TOUS tes messages ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Ta crush est dans ton corps… et elle a lu tes messages (partie 2)",
    "youtube_description": "",
    "tags": ["et si", "crush", "échange de corps", "lycée", "histoire", "amour", "partie 2", "animation 3D", "ifstorm"],
    "short_title": "Ta crush a lu TOUS tes messages 😳 (partie 2) #Shorts",
    "thumbnail_text": "47 RAISONS",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded 3D teen bedroom, shocked girl holding a phone, no text.",
    "thumbnail_other_label": "TA CRUSH",
    "thumbnail_shot": S("", "bedroom", "wide", [ME("shock", pos="left"), LEA("phone", pos="right")]),
    "next_episode_teaser": "La vidéo de Théo",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_crush_2")
out.mkdir(parents=True, exist_ok=True)
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots, "
      f"{sum(len(n) for n, _, _ in scenes)} caractères")
