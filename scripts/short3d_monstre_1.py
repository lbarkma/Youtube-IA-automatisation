"""Short 3D « Tu te réveilles dans le corps d'un MONSTRE », PARTIE 1 (histoire de Bryan, validée le 30/11).
Produit output/<dossier>/script.json, que lit `python -m etsi run --resume` (workflow short-3d.yml).
Héros (« toi ») = rôle wreck ; femme = poor_mom (voix [FA]) ; petite fille = thin_girl (voix [F])."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.models import VideoScript  # noqa: E402


def C(role, action="idle", **k):
    return {"role": role, "action": action, **k}


def S(says, bg, framing="wide", chars=(), **k):
    return {"says": says, "bg": bg, "framing": framing, "chars": list(chars), **k}


ME = lambda a="idle", **k: C("wreck", a, **k)  # noqa: E731
MOM = lambda a="idle", **k: C("poor_mom", a, **k)  # noqa: E731
KID = lambda a="idle", **k: C("thin_girl", a, **k)  # noqa: E731
J1 = "JOUR 1 · 7h12"
E420, E110 = "POCHE : 4,20 €", "POCHE : 1,10 €"

scenes = [
    ("Hier, tu es mort. Ce matin… tu te réveilles dans le corps d'un autre.", [
        S("", "black", "insert", [], items=[{"name": "heart_monitor", "place": "big"}], mood="night"),
        S("Ce matin", "slum_bedroom", "closeup", [ME("sleep")], fx=["zzz"], camera="zoom_out", tag=J1),
        S("tu te réveilles", "slum_bedroom", "medium", [ME("lie_awake")], fx=["exclamation"], camera="shake", tag=J1),
        S("dans le corps", "slum_bedroom", "closeup", [ME("shock")], fx=["exclamation"], camera="shake", tag=J1),
    ], ["mort", "corps d'un autre"]),
    ("Dans le miroir fêlé : des yeux rouges, une barbe sale. Ce n'est pas toi.", [
        S("Dans le miroir", "slum_bedroom", "insert", [], items=[{"name": "mirror_cracked", "place": "big"}], camera="zoom_in", tag=J1),
        S("des yeux rouges", "slum_bedroom", "closeup", [ME("shock")], camera="zoom_in", tag=J1),
        S("Ce n'est pas toi", "slum_bedroom", "closeup", [ME("facepalm")], tag=J1),
    ], ["miroir", "pas toi"]),
    ("Un bruit. Une femme serre une petite fille contre le mur. Dès que tu bouges, elles reculent.", [
        S("Un bruit", "slum_bedroom", "closeup", [ME("look_around")], fx=["question"], tag=J1),
        S("Une femme serre", "slum_bedroom", "wide", [ME("idle", pos="left"), MOM("shield", pos="right"), KID("cower", pos="far_right")], camera="pan_right", tag=J1, focus=1),
        S("Dès que tu bouges", "slum_bedroom", "medium", [MOM("cower", pos="center"), KID("cower", pos="right")], fx=["sweat"], camera="shake", tag=J1),
    ], ["petite fille", "reculent"]),
    ("« [F] Pardon papa… on a pas fait de bruit… »", [
        S("Pardon papa", "slum_bedroom", "closeup", [KID("cower")], camera="zoom_in", tag=J1),
        S("on a pas fait", "slum_bedroom", "closeup", [ME("sad")], thought="?", tag=J1),
    ], ["Pardon papa"]),
    ("Ses bras sont si fins qu'on voit ses os. Et dans le silence, le ventre de ta femme gargouille.", [
        S("Ses bras", "slum_bedroom", "medium", [KID("sad")], camera="tilt_up", tag=J1),
        S("le ventre", "slum_bedroom", "medium", [MOM("tremble", pos="center"), KID("sad", pos="right")], fx=["growl"], tag=J1, focus=0),
        S("gargouille", "slum_bedroom", "closeup", [MOM("blush")], tag=J1),
    ], ["si fins", "gargouille"]),
    ("Tu ouvres le frigo. Vide. Juste des bières. Sous un torchon, un bout de pain dur, gardé pour quand tu dormirais.", [
        S("Tu ouvres le frigo", "slum_kitchen", "insert", [], items=[{"name": "fridge_empty", "place": "ground"}], camera="zoom_in", tag=J1),
        S("Juste des bières", "slum_kitchen", "insert", [], items=[{"name": "beer_cans", "place": "ground"}], tag=J1),
        S("Sous un torchon", "slum_kitchen", "insert", [], items=[{"name": "towel_bread", "place": "big"}], camera="zoom_in", tag=J1),
        S("gardé pour quand", "slum_kitchen", "closeup", [ME("sad")], tag=J1),
    ], ["Vide", "pain dur"]),
    ("Sur le frigo, une lettre rouge. Dans ta poche : quatre euros vingt.", [
        S("Sur le frigo", "slum_kitchen", "insert", [], items=[{"name": "red_letter", "place": "big"}], camera="zoom_in", tag=J1),
        S("Dans ta poche", "slum_kitchen", "medium", [ME("shock")], items=[{"name": "coins", "place": "hand"}], tag=E420),
        S("quatre euros vingt", "black", "wide", [], big="4,20 €", tag=E420),
    ], ["lettre rouge", "quatre euros vingt"]),
    ("Mais quel monstre vivait dans ce corps ? Tu t'habilles, et tu sors sans un mot.", [
        S("Mais quel monstre", "slum_kitchen", "closeup", [ME("angry")], camera="zoom_in", tag=E420),
        S("Tu t'habilles", "slum_bedroom", "wide", [ME("walk", move="exit_right"), MOM("shield", pos="left"), KID("cower", pos="far_left")], focus=0, tag=E420),
    ], ["monstre"]),
    ("« [FA] Il va encore acheter ses bières… Tout va bien, mon cœur. » Dans sa tête : « [FA] Demain matin, on s'en va. Même s'il faut dormir dans la rue. »", [
        S("Il va encore", "slum_bedroom", "medium", [MOM("comfort", pos="left"), KID("cry", pos="right")], tag=E420),
        S("Tout va bien", "slum_bedroom", "closeup", [MOM("sad")], camera="zoom_in", tag=E420),
        S("Demain matin", "slum_bedroom", "closeup", [MOM("think")], tag=E420),
        S("dormir dans la rue", "street", "wide", [MOM("walk", pos="left", moving=True), KID("walk", pos="right")], mood="night", fx=["rain"], tag=E420),
    ], ["Demain matin", "dans la rue"]),
    ("Au magasin, tu passes devant les bières. Du pain, des œufs, des tomates. Il te reste un euro dix.", [
        S("Au magasin", "grocery", "wide", [ME("walk", pos="right", move="enter_left")], camera="pan_left", tag=E420),
        S("devant les bières", "grocery", "insert", [], items=[{"name": "beer_fridge", "place": "ground"}], tag=E420),
        S("Du pain", "grocery", "insert", [], items=[{"name": "bread_basket", "place": "ground"}], tag=E420),
        S("des œufs", "grocery", "insert", [], items=[{"name": "egg_carton", "place": "big"}], tag=E420),
        S("des tomates", "grocery", "insert", [], items=[{"name": "tomatoes", "place": "big"}], tag=E420),
        S("Il te reste", "black", "wide", [], big="1,10 €", tag=E110),
    ], ["bières", "un euro dix"]),
    ("Tu rentres. « [FA] Vite, fais semblant de dormir. » « [F] Maman… j'ai trop faim… » « [FA] Dors, tu sentiras plus la faim. » Elle pleure en silence.", [
        S("Tu rentres", "slum_bedroom", "wide", [ME("carry", move="enter_right", holding="shopping_bag"), MOM("shield", pos="left"), KID("cower", pos="far_left")], tag=E110, focus=0),
        S("Vite, fais semblant", "slum_bedroom", "wide", [MOM("lie", pos="left"), KID("lie", pos="right")], fx=["zzz"], tag=E110, focus=1),
        S("Maman", "slum_bedroom", "closeup", [KID("lie_sad")], camera="zoom_in", tag=E110),
        S("Dors, tu sentiras", "slum_bedroom", "medium", [MOM("lie_sad")], tag=E110),
        S("Elle pleure", "slum_bedroom", "closeup", [MOM("lie_cry")], camera="zoom_in", tag=E110),
    ], ["trop faim", "pleure en silence"]),
    ("Mais dans la cuisine, la poêle grésille. Une odeur d'œufs chauds envahit l'appartement.", [
        S("Mais dans la cuisine", "slum_kitchen", "medium", [ME("crack", holding="egg")], items=[{"name": "frying_pan", "place": "on_table"}], fx=["steam"], tag=E110),
        S("la poêle grésille", "slum_kitchen", "insert", [], items=[{"name": "frying_pan", "place": "big"}], fx=["steam"], camera="zoom_in", tag=E110),
        S("Une odeur", "slum_bedroom", "closeup", [MOM("shock")], fx=["exclamation"], tag=E110),
    ], ["œufs chauds"]),
    ("Trois assiettes sur la table. La plus grosse pour la petite. Puis tu sors sur le balcon, pour qu'elles mangent sans peur.", [
        S("Trois assiettes", "slum_living", "insert", [], items=[{"name": "plate_eggs", "place": "on_table", "count": 3}], fx=["steam"], tag=E110),
        S("La plus grosse", "slum_living", "medium", [ME("place", pos="left"), KID("shock", pos="right")], items=[{"name": "plate_eggs", "place": "on_table"}], focus=0, tag=E110),
        S("Puis tu sors", "balcony", "medium", [ME("walk", moving=True)], tag=E110),
        S("mangent sans peur", "balcony", "closeup", [ME("sad")], tag=E110),
    ], ["Trois assiettes", "sans peur"]),
    ("Derrière la vitre, la petite dévore. Ta femme te fixe sans comprendre… et prépare un sac en cachette.", [
        S("Derrière la vitre", "slum_living", "medium", [KID("devour")], items=[{"name": "plate_eggs", "place": "on_table"}], fx=["sparkle"], tag=E110),
        S("Ta femme te fixe", "slum_living", "closeup", [MOM("tremble")], thought="?", tag=E110),
        S("et prépare un sac", "slum_bedroom", "medium", [MOM("pack")], items=[{"name": "duffel_bag", "place": "ground"}], tag=E110),
    ], ["dévore", "en cachette"]),
    ("Elle part demain à l'aube. Et toi, tu n'en sais rien. Elle doit partir… ou te laisser une chance ? Et vous, quel choix feriez-vous ?", [
        S("Elle part demain", "slum_bedroom", "insert", [], items=[{"name": "duffel_bag", "place": "ground"}], label="DEMAIN / À L'AUBE", tag=E110),
        S("Et toi", "balcony", "closeup", [ME("sad")], camera="zoom_out", tag=E110),
        S("Elle doit partir", "slum_living", "medium", [MOM("sad")], tag=E110),
        S("Et vous", "slum_living", "wide", [MOM("tremble", pos="left"), KID("devour", pos="right")], thought="?", tag=E110, focus=0),
    ], ["une chance", "quel choix"]),
]

# lumière qui suit l'histoire : matin froid (le choc), lumière chaude quand il cuisine et qu'elles mangent
for k, (_, shots, _) in enumerate(scenes):
    for sh in shots:
        if sh.get("mood") or sh["bg"] in ("black", "street", "grocery", "balcony"):
            continue
        if k <= 8:
            sh["mood"] = "morning"
        elif k in (11, 12) or (k == 13 and sh["bg"] == "slum_living"):
            sh["mood"] = "warm"

question = "Et si tu te réveillais dans le corps d'un monstre ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Tu te réveilles dans le corps d'un monstre (partie 1)",
    "youtube_description": "",
    "tags": ["et si", "réincarnation", "deuxième chance", "histoire", "émotion", "famille", "partie 1", "animation 3D", "ifstorm"],
    "short_title": "Tu te réveilles dans le corps d'un MONSTRE 🍺 (partie 1) #Shorts",
    "thumbnail_text": "4,20 €",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded 3D run-down apartment, scared mother holding a thin little girl, no text.",
    "thumbnail_other_label": "TA FEMME",
    "thumbnail_shot": S("", "slum_bedroom", "wide", [ME("shock", pos="left"), MOM("shield", pos="right")]),
    "next_episode_teaser": "Le lendemain matin",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_monstre_1")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("sad_piano\n", encoding="utf-8")   # piano triste synthétisé
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots, "
      f"{sum(len(n) for n, _, _ in scenes)} caractères")
