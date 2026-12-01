"""Short 3D « Tu te réveilles dans le corps d'un MONSTRE », PARTIE 2 (contenu validé par Bryan le 30/11 à 23h35).
Suite de la partie 1 (youtube.com/shorts/Cbsxavqow9s). Produit output/<dossier>/script.json (workflow short-3d.yml).
Règle de Bryan : chaque partie 2 a sa PROPRE accroche forte dès la 1re seconde → on ouvre sur les coups dans la porte (10h),
puis « cinq heures plus tôt ». Héros sale = wreck ; après la douche et le rasage = wreck_clean ; femme = poor_mom ; petite = thin_girl ([F])."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.models import VideoScript  # noqa: E402


def C(role, action="idle", **k):
    return {"role": role, "action": action, **k}


def S(says, bg, framing="wide", chars=(), **k):
    return {"says": says, "bg": bg, "framing": framing, "chars": list(chars), **k}


ME = lambda a="idle", **k: C("wreck", a, **k)  # noqa: E731       toi, encore sale
NEW = lambda a="idle", **k: C("wreck_clean", a, **k)  # noqa: E731  toi, lavé et rasé
MOM = lambda a="idle", **k: C("poor_mom", a, **k)  # noqa: E731
KID = lambda a="idle", **k: C("thin_girl", a, **k)  # noqa: E731
# compte à rebours visible en permanence (enjeu à l'écran, comme les Shorts à succès)
H10, H5, H6, H7, H9 = "10h00 · IL EST LÀ", "5h00 · PLUS QUE 5 H", "6h40 · PLUS QUE 3 H 20", "7h15 · PLUS QUE 2 H 45", "9h20 · PLUS QUE 40 MIN"

scenes = [
    ("BOUM. BOUM. BOUM. Un homme veut défoncer ta porte… pour trois mille euros que tu n'as pas.", [
        S("BOUM", "slum_entry_empty", "closeup", [], sfx=["pound"], fx=["exclamation"], camera="shake", tag=H10),
        S("Un homme veut", "slum_entry_empty", "closeup", [NEW("shock", pos="center")], fx=["exclamation"], camera="shake", tag=H10),
        S("trois mille euros", "black", "wide", [], big="3 000 €", tag=H10),
    ], ["défoncer ta porte", "trois mille euros"]),
    ("Cinq heures plus tôt. Il fait nuit. Tout le monde dort… sauf toi.", [
        S("Cinq heures plus tôt", "black", "wide", [], big="5h00", tag=H5),
        S("Il fait nuit", "slum_bedroom", "wide", [MOM("lie", pos="left"), KID("lie", pos="right")], fx=["zzz"], mood="night", tag=H5, focus=1),
        S("sauf toi", "slum_living", "closeup", [ME("look_around")], tag=H5),
    ], ["Cinq heures plus tôt", "sauf toi"]),
    ("Tu ramasses quarante canettes. Tu frottes le sol jusqu'à ce qu'il brille.", [
        S("Tu ramasses", "slum_living", "medium", [ME("carry", holding="trash_bag")], items=[{"name": "beer_cans", "place": "ground"}], tag=H5),
        S("Tu frottes le sol", "slum_living_clean", "wide", [ME("push", holding="mop")], items=[{"name": "mop_bucket", "place": "ground"}], tag=H5),
        S("jusqu'à ce qu'il brille", "slum_living_clean", "wide", [], fx=["sparkle"], camera="pan_left", tag=H5),
    ], ["quarante canettes", "brille"]),
    ("Puis la douche. L'eau qui coule de toi est noire.", [
        S("Puis la douche", "slum_bathroom_shower", "medium", [ME("shock")], fx=["steam"], tag=H5),
        S("L'eau qui coule", "slum_bathroom_shower", "insert", [], items=[{"name": "drain_black", "place": "big"}], camera="zoom_in", tag=H5),
        S("est noire", "slum_bathroom_shower", "closeup", [ME("facepalm")], fx=["steam"], tag=H5),
    ], ["douche", "noire"]),
    ("Tu rases cette barbe sale. Dans le miroir fêlé… un homme normal te regarde enfin.", [
        S("Tu rases", "slum_bathroom", "insert", [], items=[{"name": "razor_foam", "place": "big"}], camera="zoom_in", tag=H5),
        S("Dans le miroir", "slum_bathroom", "insert", [], items=[{"name": "mirror_cracked", "place": "big"}], tag=H5),
        S("un homme normal", "slum_bathroom", "closeup", [NEW("idle", pos="left")], fx=["sparkle"], camera="zoom_in", tag=H5),
    ], ["barbe sale", "homme normal"]),
    ("Sur le frigo, un dessin de la petite. Un monstre noir, avec écrit : PAPA.", [
        S("Sur le frigo", "slum_kitchen_clean", "medium", [NEW("walk", pos="left", move="enter_left")], tag=H6),
        S("un dessin", "slum_kitchen_clean", "insert", [], items=[{"name": "kid_drawing", "place": "big"}], camera="zoom_in", tag=H6),
        S("avec écrit", "slum_kitchen_clean", "closeup", [NEW("sad")], camera="zoom_in", tag=H6),
    ], ["un monstre noir", "PAPA"]),
    ("À l'aube, ta femme se lève, son sac à la main… et s'arrête net. L'appartement brille.", [
        S("À l'aube", "slum_entry", "medium", [MOM("sneak", pos="center", holding="duffel_bag")], tag=H6),
        S("et s'arrête net", "slum_entry", "closeup", [MOM("shock")], fx=["exclamation"], tag=H6),
        S("L'appartement brille", "slum_living_clean", "wide", [MOM("shock", pos="right")], fx=["sparkle"], camera="pan_left", mood="morning", tag=H6),
    ], ["son sac", "brille"]),
    ("Elle pose le sac. La petite te regarde : « [F:peur] Papa… t'es malade ? »", [
        S("Elle pose le sac", "slum_entry", "insert", [], items=[{"name": "duffel_bag", "place": "ground"}], tag=H6),
        S("La petite", "slum_kitchen_clean", "medium", [KID("cower", pos="right"), NEW("idle", pos="left")], mood="morning", tag=H6, focus=0),
        S("Papa", "slum_kitchen_clean", "closeup", [KID("cower")], thought="?", camera="zoom_in", mood="morning", tag=H6),
    ], ["pose le sac", "t'es malade"]),
    ("Au petit déjeuner, il reste une seule tomate. Tu la coupes… et tu donnes tout à la petite.", [
        S("Au petit déjeuner", "slum_kitchen_clean", "insert", [], items=[{"name": "tomato", "place": "big"}], camera="zoom_in", mood="morning", tag=H7),
        S("Tu la coupes", "slum_kitchen_clean", "insert", [], items=[{"name": "plate_tomato", "place": "big"}], mood="morning", tag=H7),
        S("et tu donnes tout", "slum_living_clean", "wide", [NEW("give", pos="left"), KID("devour", pos="right")], items=[{"name": "plate_tomato", "place": "on_table"}], mood="warm", tag=H7, focus=0),
    ], ["une seule tomate", "à la petite"]),
    ("Ton assiette est vide. Sans un mot, ta femme pousse la moitié de la sienne vers toi.", [
        S("Ton assiette", "slum_living_clean", "insert", [], items=[{"name": "plate_empty", "place": "big"}], mood="warm", tag=H7),
        S("Sans un mot", "slum_living_clean", "wide", [MOM("give", pos="right"), NEW("shock", pos="left")], items=[{"name": "plate_eggs", "place": "on_table"}], mood="warm", tag=H7, focus=0),
        S("vers toi", "slum_living_clean", "medium", [NEW("cry")], mood="warm", tag=H7),
    ], ["vide", "la moitié"]),
    ("Puis, sous le matelas, tu trouves un carnet. Karim. Trois mille euros. Mardi, dix heures. On est mardi.", [
        S("sous le matelas", "slum_bedroom", "medium", [NEW("look_around")], items=[{"name": "mattress", "place": "ground"}], mood="morning", tag=H9),
        S("tu trouves un carnet", "slum_bedroom", "insert", [], items=[{"name": "debt_notebook", "place": "big"}], camera="zoom_in", mood="morning", tag=H9),
        S("Mardi, dix heures", "black", "wide", [], big="MARDI 10H", tag=H9),
        S("On est mardi", "slum_bedroom", "closeup", [NEW("shock")], fx=["exclamation"], camera="shake", mood="morning", tag=H9),
    ], ["Karim", "On est mardi"]),
    ("Dix heures pile. BOUM. BOUM. BOUM. Ta femme cache la petite derrière elle.", [
        S("Dix heures pile", "black", "wide", [], big="10h00", sfx=["tick"], tag=H10),
        S("BOUM", "slum_entry_empty", "medium", [], sfx=["pound"], camera="shake", tag=H10),
        S("Ta femme cache", "slum_living_clean", "wide", [MOM("shield", pos="left"), KID("cower", pos="right")], fx=["sweat"], camera="shake", mood="morning", tag=H10),
    ], ["Dix heures pile", "cache la petite"]),
    ("Tu ouvres à Karim… ou tu caches ta famille ? Et vous, quel choix feriez-vous ?", [
        S("Tu ouvres", "slum_entry_empty", "closeup", [NEW("think", pos="center")], thought="?", tag=H10),
        S("ou tu caches", "slum_kitchen_clean", "wide", [NEW("shield", pos="left"), MOM("shield", pos="right"), KID("cower", pos="far_right")], mood="morning", tag=H10, focus=0),
        S("Et vous", "slum_entry_empty", "medium", [NEW("idle", pos="center")], thought="?", camera="zoom_in", tag=H10),
    ], ["Karim", "quel choix"]),
]

question = "Et si tu te réveillais dans le corps d'un monstre ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Tu te réveilles dans le corps d'un monstre (partie 2)",
    "youtube_description": "",
    "tags": ["et si", "réincarnation", "deuxième chance", "histoire", "émotion", "famille", "partie 2", "animation 3D", "ifstorm"],
    "short_title": "Il frappe à ta porte pour 3 000 € 😨 (Le monstre, partie 2) #Shorts",
    "thumbnail_text": "3 000 €",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded 3D run-down apartment entrance, shaking front door, no text.",
    "thumbnail_other_label": "KARIM",
    "thumbnail_shot": S("", "slum_entry", "wide", [NEW("shock", pos="center")]),
    "next_episode_teaser": "Karim",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_monstre_2")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("sad_piano\n", encoding="utf-8")   # même piano triste que la partie 1
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots, "
      f"{sum(len(n) for n, _, _ in scenes)} caractères")
