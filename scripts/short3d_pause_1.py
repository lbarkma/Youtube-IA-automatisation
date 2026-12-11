"""Short « Tu as mis le monde sur pause… mais lui bouge encore » (12/12 12h). Nouveau Short sur le pouvoir de la pause
(« Monde sur pause » = 25,7 k vues), écrit avec les règles 20 k (docs/regles-shorts-ifstorm.md, PR 68) : choc dès la
1re seconde (voiture sur Lila), image forte avant 3 s (tout se fige), 5 plans en 3 s, compteur 60 s qui descend,
escalade (quelqu'un marche, il te connaît, c'était lui au volant), retournement, fin A/B.
Doc : claude.ai/artifact/CfCrZruvqFjAkaHLrb1Jid"""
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
LILA = lambda a="idle", **k: C("sister", a, **k)  # noqa: E731
GRIS = lambda a="idle", **k: C("stranger", a, **k)  # noqa: E731
CAR = {"name": "sedan", "place": "behind"}

scenes = [
    ("Une voiture fonce sur ta petite sœur. Tu claques des doigts. Et le monde s'arrête.", [
        S("Une voiture fonce", "street", "wide", [LILA("scared", pos="center")], items=[{"name": "sedan", "place": "behind"}], sfx=["horn"], camera="shake", mood="danger", label="PAUSE"),
        S("ta petite sœur", "street", "closeup", [LILA("scared")], fx=["exclamation"], camera="zoom_in", mood="danger"),
        S("Tu claques des doigts", "street", "closeup", [ME("snap")], fx=["snap"], sfx=["snap"], camera="zoom_in", mood="danger"),
        S("le monde", "street", "wide", [LILA("scared", pos="center")], items=[CAR], fx=["freeze"], sfx=["freeze"], camera="zoom_in", mood="frozen", tag="PAUSE"),
        S("s'arrête", "street", "medium", [], items=[{"name": "ball", "place": "pop"}, {"name": "bird", "place": "float"}], fx=["freeze"], camera="pan_right", mood="frozen", tag="PAUSE"),
    ], ["voiture", "petite sœur", "s'arrête"]),
    ("Tu as soixante secondes. Après, tout repart.", [
        S("soixante secondes", "street", "wide", [ME("look_around", pos="left"), LILA("scared", pos="right")], fx=["freeze"], mood="frozen", tag="PAUSE · 60 s", focus=0),
        S("tout repart", "street", "closeup", [ME("nervous")], sfx=["tick"], camera="zoom_in", mood="frozen", tag="PAUSE · 58 s"),
    ], ["soixante secondes", "repart"]),
    ("Tu portes Lila sur le trottoir. Cinquante secondes.", [
        S("Tu portes Lila", "street", "wide", [ME("walk", pos="center", holding="sister_back")], camera="pan_left", mood="frozen", tag="PAUSE · 52 s"),
        S("Cinquante secondes", "street", "medium", [ME("tired", pos="left"), LILA("scared", pos="right")], sfx=["tick"], mood="frozen", tag="PAUSE · 50 s", focus=0),
    ], ["Lila", "cinquante"]),
    ("Et là, tu entends des pas. Quelqu'un marche. Dans un monde où rien ne bouge.", [
        S("tu entends des pas", "street", "closeup", [ME("shock")], fx=["exclamation"], sfx=["footsteps"], camera="shake", mood="frozen", tag="PAUSE · 44 s"),
        S("Quelqu'un marche", "street", "wide", [GRIS("walk", pos="right"), C("boy", "idle", pos="left"), C("girl", "idle", pos="center")], sfx=["footsteps"], camera="pan_right", mood="frozen", tag="PAUSE · 42 s"),
        S("rien ne bouge", "street", "medium", [GRIS("walk", pos="center")], sfx=["footsteps"], camera="zoom_in", mood="frozen", tag="PAUSE · 40 s"),
    ], ["des pas", "marche", "rien ne bouge"]),
    ("« [H:menace] Enfin. Je savais que tu viendrais la sauver. »", [
        S("Enfin", "street", "closeup", [GRIS("smile")], camera="zoom_in", mood="frozen", tag="PAUSE · 36 s"),
        S("tu viendrais la sauver", "street", "wide", [ME("scared", pos="left"), GRIS("smile", pos="right")], camera="pan_left", mood="frozen", tag="PAUSE · 34 s", focus=0),
    ], ["Enfin", "sauver"]),
    ("Tu regardes la voiture. Le siège conducteur est vide. C'est lui qui conduisait. Il a foncé sur Lila exprès, pour voir qui figerait le temps.", [
        S("Tu regardes la voiture", "street", "medium", [ME("look_around", pos="left")], items=[CAR], camera="pan_right", mood="frozen", tag="PAUSE · 30 s"),
        S("Le siège conducteur est vide", "car", "wide", [], sfx=["heartbeat"], camera="zoom_in", mood="frozen", tag="PAUSE · 28 s"),
        S("C'est lui qui conduisait", "street", "closeup", [ME("shock")], fx=["shock_rays"], sfx=["boom"], camera="shake", mood="danger", tag="PAUSE · 26 s"),
        S("exprès", "street", "closeup", [GRIS("smile")], camera="zoom_in", mood="danger", tag="PAUSE · 22 s"),
        S("qui figerait le temps", "street", "wide", [LILA("scared", pos="right"), GRIS("arms_crossed", pos="left")], mood="frozen", tag="PAUSE · 20 s"),
    ], ["voiture", "vide", "conduisait", "exprès"]),
    ("« [H:menace] Moi aussi, je peux le faire. Mais il ne peut y en avoir qu'un. »", [
        S("Moi aussi", "street", "closeup", [GRIS("snap")], fx=["snap", "lightning"], sfx=["snap"], camera="shake", mood="danger", tag="PAUSE · 14 s"),
        S("il ne peut y en avoir qu'un", "street", "wide", [ME("scared", pos="left"), GRIS("fist", pos="right")], fx=["lightning"], camera="zoom_in", mood="danger", tag="PAUSE · 12 s", focus=0),
    ], ["Moi aussi", "qu'un"]),
    ("Tu fais quoi ? A : tu relances le monde et tu cours avec Lila. B : tu restes et tu l'affrontes dans le temps figé. Dis-le en commentaire.", [
        S("Tu fais quoi", "street", "closeup", [ME("scared")], thought="?", sfx=["tick"], camera="zoom_in", mood="frozen", tag="PAUSE · 5 s"),
        S("A : tu relances le monde", "street", "wide", [ME("run", pos="left", holding="sister_back")], fx=["unfreeze"], camera="pan_left", mood="day", tag="A"),
        S("B : tu restes", "street", "wide", [ME("fist", pos="left"), GRIS("fist", pos="right")], fx=["lightning"], mood="frozen", tag="B", focus=0),
        S("Dis-le en commentaire", "street", "wide", [ME("strong", pos="left"), GRIS("arms_crossed", pos="right")], label="A : COURIR / B : L'AFFRONTER", mood="frozen", tag="PAUSE · 3 s", focus=0),
    ], ["relances", "affrontes", "commentaire"]),
]

question = "Et si tu pouvais mettre le monde sur pause… mais quelqu'un bouge encore ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Tu as mis le monde sur pause… mais lui bouge encore",
    "youtube_description": "A : tu relances le monde et tu cours avec Lila. B : tu restes et tu l'affrontes dans le temps figé. Ton choix en commentaire décide de la suite.\n\n#histoire #animation #pov",
    "tags": ["histoire", "pov", "animation", "pause", "figer le temps", "pouvoir", "et si", "famille", "ifstorm"],
    "short_title": "Tu as mis le monde sur pause… mais lui bouge encore 😨 #Shorts",
    "thumbnail_text": "PAUSE",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded frozen street, blue tint, no text.",
    "thumbnail_other_label": "",
    "thumbnail_shot": S("", "street", "wide", [ME("snap")], mood="frozen"),
    "next_episode_teaser": "ton choix : courir ou l'affronter",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_pause_1")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("suspense\n", encoding="utf-8")
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots")
