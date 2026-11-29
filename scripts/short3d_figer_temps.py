"""Script du Short 3D « Et si tu pouvais figer le temps ? » (écrit à la main pour comparer 3D et 2D).
Produit output/short3d-figer-temps/script.json, que lit `python -m etsi run --resume` (workflow short-3d.yml)."""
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
    ("Et si tu pouvais figer le temps, juste en claquant des doigts ?", [
        S("", "school", "wide", [H("walk", pos="center", move="cross"), C("teacher", "talk", pos="left"), C("boy", "write", pos="right")],
          mood=F, fx=["freeze"], camera="zoom_in"),
        S("juste en claquant des doigts", "school", "closeup", [H("snap")], fx=["snap"], sfx=["pop"]),
    ], ["figer le temps"]),
    ("Lundi, huit heures douze. « [H] Sortez une feuille. Contrôle surprise ! »", [
        S("Lundi, huit heures douze", "school", "wide", [C("teacher", "talk", pos="left"), H("sit", pos="center"), LEA("sit", pos="right")], tag="LUNDI 8h12"),
        S("Sortez une feuille", "school", "closeup", [C("teacher", "point")], camera="zoom_in", fx=["exclamation"]),
    ], ["Contrôle surprise"]),
    ("Tu paniques. T'as rien révisé. Alors tu claques des doigts.", [
        S("Tu paniques", "school", "closeup", [H("scared")], fx=["sweat"], camera="shake"),
        S("T'as rien révisé", "school", "insert", [], items=[{"name": "paper", "place": "big", "label": "CONTRÔLE / ???"}]),
        S("Alors tu claques des doigts", "school", "medium", [H("snap")], fx=["snap", "freeze"], sfx=["whoosh"]),
    ], ["claques"]),
    ("Silence total. Le prof est figé, la bouche ouverte. Une mouche est bloquée en plein vol.", [
        S("Silence total", "school", "wide", [C("teacher", "talk", pos="left"), H("look_around", pos="center"), LEA("write", pos="right")], mood=F),
        S("Le prof est figé", "school", "closeup", [C("teacher", "talk")], mood=F, camera="zoom_in"),
        S("Une mouche est bloquée", "school", "insert", [C("teacher", "talk")], items=[{"name": "fly_insect", "place": "float"}], mood=F),
    ], ["figé", "mouche"]),
    ("Tu te lèves. Tu fais le tour de la classe. Et là, tu vois la copie de Léa, ta crush.", [
        S("Tu te lèves", "school", "medium", [H("jump")], mood=F),
        S("Tu fais le tour", "school", "medium", [H("sneak", pos="left"), C("boy", "write", pos="right")], mood=F),
        S("Et là, tu vois", "school", "closeup", [LEA("write")], mood=F, label="LÉA / TA CRUSH"),
    ], ["Léa"]),
    ("Au lieu de répondre, elle a dessiné un cœur. Avec tes initiales dedans.", [
        S("Au lieu de répondre", "school", "insert", [], items=[{"name": "paper", "place": "big", "label": "♥ / TOI"}], mood=F),
        S("Avec tes initiales dedans", "school", "closeup", [H("love")], fx=["hearts"], mood=F),
    ], ["cœur"]),
    ("Tu reclaques des doigts. Le temps repart. « [F] Euh… pourquoi tu me regardes comme ça, toi ? »", [
        S("Tu reclaques des doigts", "school", "medium", [H("snap")], fx=["snap", "unfreeze"]),
        S("Euh… pourquoi tu me", "school", "closeup", [LEA("talk")], fx=["question"]),
        S("comme ça, toi", "school", "extreme", [H("nervous")], fx=["sweat"]),
    ], ["repart"]),
    ("À midi, la cantine devient ton terrain de jeu. Temps figé. Tu prends trois flans. Personne ne voit rien.", [
        S("À midi, la cantine", "cafeteria", "wide", [H("walk", move="enter_left"), C("friend", "eat", pos="right"), C("boy", "talk", pos="left")], tag="12h30"),
        S("Temps figé", "cafeteria", "closeup", [H("snap")], fx=["snap", "freeze"], mood=F),
        S("Tu prends trois flans", "cafeteria", "insert", [], items=[{"name": "flan", "place": "pop", "count": 3}], mood=F),
        S("Personne ne voit rien", "cafeteria", "wide", [H("eat", pos="center"), C("friend", "eat", pos="right"), C("boy", "talk", pos="left")], mood=F),
    ], ["trois flans"]),
    ("Au foot, tu figes le ballon devant la cage. Tu marques. Toute la cour hurle ton nom.", [
        S("Au foot, tu figes", "park", "wide", [H("run", pos="left"), C("boy", "run", pos="right")], items=[{"name": "goal", "place": "behind"}], tag="16h"),
        S("le ballon devant la cage", "park", "wide", [H("run")], items=[{"name": "ball", "place": "float"}, {"name": "goal", "place": "behind"}], mood=F, fx=["freeze"]),
        S("Tu marques", "park", "wide", [H("celebrate")], items=[{"name": "goal", "place": "behind"}], fx=["confetti"]),
        S("Toute la cour hurle", "park", "wide", [C("friend", "cheer", pos="left"), C("boy", "cheer", pos="center"), LEA("clap", pos="right")]),
    ], ["tu marques"]),
    ("Mais ce soir, tu claques des doigts… et tout se fige. Sauf Léa.", [
        S("Mais ce soir", "street", "medium", [H("snap")], fx=["snap", "freeze"], mood=F, tag="18h04"),
        S("et tout se fige", "street", "wide", [C("neighbor", "walk", pos="left"), H("look_around", pos="center"), C("stranger", "walk", pos="right")], mood=F),
        S("Sauf Léa", "street", "closeup", [LEA("shock", moving=True)], mood=F, camera="zoom_in", sfx=["impact"]),
    ], ["Sauf Léa"]),
    ("Elle bouge. Elle te regarde. « [F] Attends… toi aussi, tu peux le faire ? »", [
        S("Elle bouge", "street", "medium", [LEA("walk", move="approach", moving=True)], mood=F),
        S("Elle te regarde", "street", "extreme", [H("shock")], mood=F),
        S("Attends… toi aussi", "street", "closeup", [LEA("talk", moving=True)], mood=F, fx=["question"]),
    ], ["toi aussi"]),
    ("Vous êtes deux. Et elle sait pour les trois flans.", [
        S("Vous êtes deux", "street", "wide", [H("shock", pos="left"), LEA("point", pos="right", moving=True), C("stranger", "walk", pos="far_right")], mood=F),
        S("Et elle sait", "street", "closeup", [H("facepalm")], mood=F, fx=["sweat"]),
    ], ["deux"]),
    ("Abonne-toi : dans la partie deux, tu découvres qui vous a donné ce pouvoir.", [
        S("Abonne-toi", "street", "wide", [H("wave", pos="left"), LEA("wave", pos="right", moving=True)], mood=F, label="PARTIE 2 / BIENTÔT"),
        S("qui vous a donné", "street", "closeup", [H("think")], mood=F, thought="?"),
    ], ["Abonne-toi", "partie deux"]),
]

question = "Et si tu pouvais figer le temps en claquant des doigts ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": question,
    "youtube_description": "",
    "tags": ["et si", "superpouvoir", "figer le temps", "arrêter le temps", "crush", "animation 3D", "histoire", "ifstorm"],
    "short_title": "Et si tu pouvais figer le temps ? ⏸️ #Shorts",
    "thumbnail_text": "TEMPS FIGÉ",
    "thumbnail_thoughts": ["TOI AUSSI ?!"],
    "thumbnail_prompt": ("Viral 'what if' YouTube thumbnail in toon-shaded 3D style, a high-school classroom where time is frozen: "
                         "sheets of paper and a pencil suspended in mid-air, classmates frozen mid-gesture, a pale blue icy tint and a "
                         "glowing cyan shockwave ring. The hero on the LEFT in big close-up: blue hoodie, round black head with huge "
                         "white eyes, raising his hand mid finger-snap with a small yellow spark, cocky grin. On the RIGHT, a 16-year-old "
                         "girl with long auburn hair and a green jacket, the only other one still moving, shocked wide eyes, pointing at "
                         "him. One empty white thought bubble above the girl. Highly saturated colors, strong contrast, no text in the image."),
    "thumbnail_other_label": "TA CRUSH",
    "thumbnail_shot": S("", "school", "medium", [H("snap", pos="left"), LEA("shock", pos="right")], mood=F, fx=["freeze"]),
    "next_episode_teaser": "Qui vous a donné ce pouvoir ?",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d-figer-temps")
out.mkdir(parents=True, exist_ok=True)
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots, "
      f"{sum(len(n) for n, _, _ in scenes)} caractères")
