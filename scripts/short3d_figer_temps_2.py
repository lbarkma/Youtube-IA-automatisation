"""Script du Short 3D « Figer le temps », PARTIE 2 (écrit à la main, suite demandée par Bryan le 30/11).
Produit output/short3d_figer_temps_2/script.json, que lit `python -m etsi run --resume` (workflow short-3d.yml)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.models import VideoScript  # noqa: E402


def C(role, action="idle", **k):
    return {"role": role, "action": action, **k}


def S(says, bg, framing="wide", chars=(), **k):
    return {"says": says, "bg": bg, "framing": framing, "chars": list(chars), **k}


H = lambda a="idle", **k: C("hero", a, **k)  # noqa: E731
LEA = lambda a="idle", **k: C("girl", a, **k)  # noqa: E731
F = "frozen"

scenes = [
    ("Et si tu n'étais pas le seul à pouvoir figer le temps ?", [
        S("", "street", "wide", [H("snap", pos="left"), LEA("walk", pos="right", moving=True), C("stranger", "walk", pos="center")],
          mood=F, fx=["freeze"], camera="zoom_in", tag="CLAQUEMENTS : 97"),
        S("le seul à pouvoir", "street", "closeup", [LEA("point", moving=True)], mood=F, fx=["exclamation"], tag="CLAQUEMENTS : 97"),
    ], ["figer le temps"]),
    ("Ce matin, Léa t'attend devant le lycée. « [F] Montre-moi ta main. »", [
        S("Ce matin, Léa t'attend", "school", "wide", [LEA("idle", pos="right"), H("walk", pos="left", move="enter_left")], tag="MARDI 7h58 · 97"),
        S("Montre-moi ta main", "school", "closeup", [LEA("talk")], camera="zoom_in", tag="MARDI 7h58 · 97"),
    ], ["Léa"]),
    ("Sur ta paume, une petite horloge brille. Sur la sienne aussi.", [
        S("Sur ta paume", "school", "insert", [], items=[{"name": "clock", "place": "big"}], fx=["sparkle"], tag="MARDI 7h59 · 97"),
        S("Sur la sienne aussi", "school", "medium", [H("shock", pos="left"), LEA("shock", pos="right")], fx=["exclamation"], tag="MARDI 7h59 · 97"),
    ], ["horloge"]),
    ("Vous claquez des doigts en même temps. Tout le lycée se fige.", [
        S("Vous claquez des doigts", "school", "medium", [H("snap", pos="left"), LEA("snap", pos="right", moving=True)], fx=["snap"], sfx=["pop"], tag="8h00 · 98"),
        S("Tout le lycée se fige", "school", "wide", [C("teacher", "talk", pos="left"), C("boy", "write", pos="center"), C("friend", "laugh", pos="right")],
          mood=F, fx=["freeze"], sfx=["whoosh"], tag="8h00 · 98"),
    ], ["se fige"]),
    ("Vous fouillez partout. Le bureau du proviseur. La salle des profs. Rien.", [
        S("Vous fouillez partout", "hallway", "wide", [H("sneak", pos="left"), LEA("sneak", pos="right", moving=True)], mood=F, tag="8h00 · 98"),
        S("Le bureau du proviseur", "office", "medium", [H("look_around", pos="left"), LEA("think", pos="right", moving=True)], mood=F, tag="8h00 · 98"),
        S("Rien", "office", "closeup", [H("facepalm")], mood=F, fx=["sweat"], tag="8h00 · 98"),
    ], ["partout"]),
    ("Puis tu remarques un truc. Le vieux concierge… a cligné des yeux.", [
        S("Puis tu remarques", "hallway", "medium", [H("think", pos="left"), C("grandpa", "idle", pos="right")], mood=F, tag="8h00 · 98"),
        S("Le vieux concierge", "hallway", "extreme", [C("grandpa", "laugh", moving=True)], mood=F, camera="zoom_in", sfx=["impact"], tag="8h00 · 98"),
    ], ["concierge"]),
    ("« [V] Quarante ans que je fige le temps, les jeunes. Et vous avez trouvé mes montres. »", [
        S("Quarante ans que je", "hallway", "closeup", [C("grandpa", "talk", moving=True)], mood=F, tag="8h00 · 98"),
        S("Et vous avez trouvé", "hallway", "medium", [H("shock", pos="left"), C("grandpa", "point", pos="center", moving=True), LEA("shock", pos="right", moving=True)],
          mood=F, items=[{"name": "clock", "place": "float", "count": 2}], tag="8h00 · 98"),
    ], ["Quarante ans"]),
    ("« [V] Une seule règle : au centième claquement, le temps ne repart plus. Jamais. »", [
        S("Une seule règle", "hallway", "closeup", [C("grandpa", "talk", moving=True)], mood=F, tag="8h01 · 98"),
        S("au centième claquement", "black", "wide", [], big="100", label="LE TEMPS / NE REPART PLUS", tag="8h01 · 98"),
    ], ["centième"]),
    ("Tu regardes ton compteur. Quatre-vingt-dix-neuf.", [
        S("Tu regardes ton compteur", "hallway", "insert", [], items=[{"name": "clock", "place": "big", "label": "99"}], mood=F, tag="CLAQUEMENTS : 99"),
        S("Quatre-vingt-dix-neuf", "hallway", "extreme", [H("scared")], mood=F, fx=["sweat"], camera="shake", tag="CLAQUEMENTS : 99"),
    ], ["Quatre-vingt-dix-neuf"]),
    ("Léa, elle, en est à zéro. Elle te sourit… et lève la main.", [
        S("Léa, elle, en est", "hallway", "closeup", [LEA("laugh", moving=True)], mood=F, tag="CLAQUEMENTS : 99"),
        S("et lève la main", "hallway", "medium", [H("shock", pos="left"), LEA("snap", pos="right", moving=True)], mood=F, fx=["exclamation"], tag="CLAQUEMENTS : 99"),
    ], ["zéro"]),
    ("Tu rendrais la montre, ou tu claques une dernière fois ? Dis-le en commentaire.", [
        S("Tu rendrais la montre", "street", "wide", [H("snap", pos="left"), LEA("walk", pos="right", moving=True), C("stranger", "walk", pos="center")],
          mood=F, fx=["freeze"], tag="CLAQUEMENTS : 99"),
        S("Dis-le en commentaire", "street", "closeup", [H("think")], mood=F, thought="?", tag="CLAQUEMENTS : 99"),
    ], ["commentaire"]),
]

question = "Et si tu n'étais pas le seul à pouvoir figer le temps ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Et si tu pouvais figer le temps ? (partie 2)",
    "youtube_description": "",
    "tags": ["et si", "superpouvoir", "figer le temps", "arrêter le temps", "crush", "partie 2", "animation 3D", "histoire", "ifstorm"],
    "short_title": "Figer le temps : la RÈGLE secrète ⏸️ (partie 2) #Shorts",
    "thumbnail_text": "99 / 100",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded 3D school hallway with time frozen, an old janitor winking, no text.",
    "thumbnail_other_label": "LE CONCIERGE",
    "thumbnail_shot": S("", "hallway", "medium", [H("shock", pos="left"), C("grandpa", "point", pos="right")], mood=F),
    "next_episode_teaser": "Le centième claquement",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d-figer-temps-2")
out.mkdir(parents=True, exist_ok=True)
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots, "
      f"{sum(len(n) for n, _, _ in scenes)} caractères")
