"""Short 3D « Tu te réveilles dans le corps d'un MONSTRE », PARTIE 3 (histoire validée par Bryan le 02/12, version longue et détaillée).
Suite de la partie 2 (Karim frappe à la porte à 10h). Accroche propre dès la 1re seconde : trois hommes, une batte.
Héros = wreck_clean (au chantier : hero_work, casque) ; femme = poor_mom ; petite = thin_girl ([F]) ; Karim = creditor + 2 hommes de main.
5 règles visuelles : action dès l'image 1, compteur d'enjeu permanent, plans larges qui bougent, bleu froid / doré, émotions lisibles."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.models import VideoScript  # noqa: E402


def C(role, action="idle", **k):
    return {"role": role, "action": action, **k}


def S(says, bg, framing="wide", chars=(), **k):
    return {"says": says, "bg": bg, "framing": framing, "chars": list(chars), **k}


ME = lambda a="idle", **k: C("wreck_clean", a, **k)  # noqa: E731
WORK = lambda a="idle", **k: C("hero_work", a, **k)  # noqa: E731
MOM = lambda a="idle", **k: C("poor_mom", a, **k)  # noqa: E731
KID = lambda a="idle", **k: C("thin_girl", a, **k)  # noqa: E731
KARIM = lambda a="idle", **k: C("creditor", a, **k)  # noqa: E731
TH1 = lambda a="idle", **k: C("thug", a, **k)  # noqa: E731
TH2 = lambda a="idle", **k: C("thug2", a, **k)  # noqa: E731
# compteur d'enjeu visible en permanence
K, J7, J1, J1B, J2 = "10h00 · KARIM EST LÀ", "7 JOURS · 3 000 €", "JOUR 1 · 3 000 €", "JOUR 1 · 2 922 €", "JOUR 2 · 2 844 €"

OLD = lambda a="idle", **k: C("wreck", a, **k)  # noqa: E731  le monstre d'avant (sale)

scenes = [
    # RAPPEL (retour de Bryan 02/12) : qui tombe sur la partie 3 sans avoir vu la 1 et la 2 doit comprendre en 8 s.
    ("Tu t'es réveillé dans le corps d'un père violent. Ta fille te dessine en monstre. Tu dois trois mille euros… et ce matin, on frappe à ta porte.", [
        S("Tu t'es réveillé", "slum_bedroom", "medium", [OLD("lie_awake")], fx=["exclamation"], camera="shake", mood="gloomy", tag=K),
        S("un père violent", "slum_bedroom", "wide", [OLD("angry", pos="left"), MOM("shield", pos="right"), KID("cower", pos="far_right")], items=[{"name": "beer_cans", "place": "ground"}], fx=["exclamation"], camera="shake", mood="gloomy", tag=K, focus=0),
        S("Ta fille te dessine", "slum_kitchen_clean", "insert", [], items=[{"name": "kid_drawing", "place": "big"}], camera="zoom_in", mood="gloomy", tag=K),
        S("trois mille euros", "slum_bedroom", "insert", [], items=[{"name": "debt_notebook", "place": "big"}], camera="zoom_in", mood="gloomy", tag=K),
        S("on frappe à ta porte", "slum_entry_empty", "closeup", [], sfx=["pound"], fx=["exclamation"], camera="shake", mood="gloomy", tag=K),
    ], ["père violent", "monstre", "trois mille euros"]),
    ("Tu ouvres. Trois hommes. Le plus grand tient une batte.", [
        S("Tu ouvres", "slum_entry_empty", "wide", [TH1("point", pos="left", holding="baseball_bat"), KARIM("angry", pos="center"), TH2("angry", pos="right")], sfx=["pound"], camera="shake", mood="gloomy", tag=K, focus=0),
        S("Le plus grand", "slum_entry_empty", "medium", [TH1("point", holding="baseball_bat")], fx=["exclamation"], camera="zoom_in", mood="gloomy", tag=K),
    ], ["Trois hommes", "une batte"]),
    ("Karim entre sans demander : « [H] Alors, le monstre… mes trois mille ? »", [
        S("Karim entre", "slum_living_clean", "wide", [KARIM("walk", pos="right", move="enter_right"), ME("shock", pos="left")], mood="gloomy", tag=K, focus=0),
        S("Alors, le monstre", "slum_living_clean", "medium", [KARIM("point", pos="center")], mood="gloomy", tag=K),
    ], ["Karim", "trois mille"]),
    ("Il voit l'appartement qui brille… et s'arrête, surpris.", [
        S("Il voit", "slum_living_clean", "wide", [], fx=["sparkle"], camera="pan_left", mood="gloomy", tag=K),
        S("surpris", "slum_living_clean", "closeup", [KARIM("shock")], thought="?", mood="gloomy", tag=K),
    ], ["qui brille", "surpris"]),
    ("Ta femme serre la petite contre elle. Avant, ce corps aurait hurlé, frappé, tout cassé.", [
        S("Ta femme serre", "slum_kitchen_clean", "wide", [MOM("shield", pos="left"), KID("cower", pos="right")], fx=["sweat"], mood="gloomy", tag=K, focus=1),
        S("Avant, ce corps", "slum_living", "medium", [C("wreck", "angry", pos="center")], items=[{"name": "beer_cans", "place": "ground"}], fx=["exclamation"], camera="shake", mood="gloomy", tag=K),
    ], ["serre la petite", "tout cassé"]),
    ("Toi, tu te mets devant elles et tu dis calmement : « Je n'ai pas l'argent. Mais je te rendrai tout. Jusqu'au dernier euro. »", [
        S("tu te mets devant elles", "slum_kitchen_clean", "wide", [MOM("cower", pos="far_left"), KID("cower", pos="left"), ME("shield", pos="center"), KARIM("angry", pos="right")], mood="gloomy", tag=K, focus=2),
        S("Je n'ai pas l'argent", "slum_living_clean", "closeup", [ME("talk")], camera="zoom_in", mood="gloomy", tag=K),
        S("Jusqu'au dernier euro", "slum_kitchen_clean", "wide", [ME("strong", pos="left"), KARIM("think", pos="far_right")], mood="gloomy", tag=K, focus=0),
    ], ["Je n'ai pas l'argent", "dernier euro"]),
    ("Karim lève la batte… elle s'arrête à un centimètre de ton visage. Tu ne bouges pas.", [
        S("Karim lève la batte", "slum_living_clean", "medium", [KARIM("point", pos="right", holding="baseball_bat"), ME("idle", pos="left")], fx=["exclamation"], camera="shake", mood="gloomy", tag=K, focus=0),
        S("Tu ne bouges pas", "slum_living_clean", "closeup", [ME("idle")], camera="zoom_in", mood="gloomy", tag=K),
    ], ["la batte", "ne bouges pas"]),
    ("« [H] Sept jours. Pas un de plus. » Il frappe la batte contre la porte… et s'en va.", [
        S("Sept jours", "black", "wide", [], big="7 JOURS", sfx=["tick"], tag=J7),
        S("Il frappe la batte", "slum_entry", "wide", [KARIM("angry", pos="center", holding="baseball_bat")], sfx=["pound"], camera="shake", mood="gloomy", tag=J7),
    ], ["Sept jours", "s'en va"]),
    ("La porte claque. La petite sort de derrière sa mère… et prend ta main.", [
        S("La porte claque", "slum_entry_empty", "medium", [], sfx=["pound"], camera="shake", mood="gloomy", tag=J7),
        S("La petite sort", "slum_kitchen_clean", "wide", [MOM("idle", pos="far_right"), KID("walk", pos="right", move="enter_right"), ME("idle", pos="left")], mood="warm", tag=J7, focus=0),
        S("et prend ta main", "slum_kitchen_clean", "medium", [KID("hug", pos="right"), ME("cry", pos="left")], fx=["hearts"], mood="warm", tag=J7, focus=1),
    ], ["claque", "ta main"]),
    ("Le lendemain, cinq heures. Il fait froid. Tu fais la queue avec les journaliers devant un chantier.", [
        S("Le lendemain, cinq heures", "black", "wide", [], big="5h00", tag=J1),
        S("Tu fais la queue", "construction_site", "wide", [C("worker", "tired", pos="far_left"), C("old_worker", "idle", pos="left"), WORK("tired", pos="center"), C("worker", "tired", pos="right"), C("thug", "idle", pos="far_right")], camera="pan_left", mood="gloomy", tag=J1, focus=2),
    ], ["cinq heures", "journaliers"]),
    ("Le chef te regarde : « [H] Toi, le costaud. Les sacs de ciment. »", [
        S("Le chef", "construction_site", "wide", [C("foreman", "point", pos="right"), WORK("idle", pos="left")], mood="gloomy", tag=J1, focus=0),
        S("Les sacs de ciment", "construction_site", "insert", [], items=[{"name": "cement_pile", "place": "big"}], camera="zoom_in", mood="gloomy", tag=J1),
    ], ["le costaud", "sacs de ciment"]),
    ("Trente-cinq kilos. Cent fois. Ce corps détruit par l'alcool tremble… et tombe à genoux.", [
        S("Trente-cinq kilos", "construction_site", "wide", [WORK("carry", pos="center", holding="cement_bag")], items=[{"name": "cement_pile", "place": "ground"}], camera="pan_left", mood="gloomy", tag=J1),
        S("Cent fois", "construction_site", "medium", [WORK("tremble", holding="cement_bag")], fx=["sweat"], mood="gloomy", tag=J1),
        S("et tombe à genoux", "construction_site", "wide", [WORK("fall", pos="center")], fx=["sweat"], camera="shake", mood="gloomy", tag=J1),
    ], ["Trente-cinq kilos", "à genoux"]),
    ("Le soir, tes mains sont en sang. Un vieux collègue te tend sa gourde : « [V] Tiens bon, mon grand. »", [
        S("tes mains sont en sang", "construction_site", "insert", [], items=[{"name": "hands_blood", "place": "big"}], camera="zoom_in", mood="sunset", tag=J1),
        S("Un vieux collègue", "construction_site", "wide", [C("old_worker", "give", pos="right", holding="canteen"), WORK("sad", pos="left")], mood="sunset", tag=J1, focus=0),
        S("Tiens bon", "construction_site", "closeup", [C("old_worker", "idle")], mood="sunset", camera="zoom_out", tag=J1),
    ], ["en sang", "Tiens bon"]),
    ("Quatre-vingts euros. Tu en gardes deux… pour une petite brioche dorée.", [
        S("Quatre-vingts euros", "construction_site", "insert", [], items=[{"name": "money_80", "place": "big"}], camera="zoom_in", mood="sunset", tag=J1B),
        S("Tu en gardes deux", "bakery", "medium", [ME("give", pos="center")], items=[{"name": "brioche", "place": "on_table"}], mood="warm", tag=J1B),
        S("une petite brioche dorée", "bakery", "insert", [], items=[{"name": "brioche", "place": "big"}], fx=["sparkle"], camera="zoom_in", mood="warm", tag=J1B),
    ], ["Quatre-vingts euros", "brioche"]),
    ("La petite la regarde comme un trésor. Elle en coupe un morceau… pour sa mère.", [
        S("comme un trésor", "slum_kitchen_clean", "closeup", [KID("love")], fx=["sparkle"], mood="warm", tag=J1B),
        S("pour sa mère", "slum_kitchen_clean", "wide", [KID("give", pos="right", holding="brioche"), MOM("cry", pos="left")], mood="warm", tag=J1B, focus=0),
    ], ["un trésor", "pour sa mère"]),
    ("Ta femme voit tes mains. Sans un mot, elle les lave dans l'eau tiède. Pour la première fois… elle n'a plus peur de toi.", [
        S("Ta femme voit tes mains", "slum_kitchen_clean", "insert", [], items=[{"name": "hands_blood", "place": "big"}], mood="warm", tag=J1B),
        S("elle les lave", "slum_kitchen_clean", "wide", [MOM("comfort", pos="right"), ME("sad", pos="left")], items=[{"name": "water_basin", "place": "on_table"}], mood="warm", tag=J1B, focus=0),
        S("elle n'a plus peur", "slum_kitchen_clean", "closeup", [MOM("cry")], fx=["hearts"], camera="zoom_in", mood="warm", tag=J1B),
    ], ["tes mains", "plus peur"]),
    ("Jour deux. En rentrant du chantier, tu passes devant le bar, Chez Momo.", [
        S("Jour deux", "black", "wide", [], big="JOUR 2", tag=J2),
        S("tu passes devant le bar", "bar_front", "medium", [WORK("walk", pos="left", move="enter_left")], camera="pan_left", mood="gloomy", tag=J2),
    ], ["Jour deux", "Chez Momo"]),
    ("Les anciens potes du monstre crient : « [H] Hé ! Ta tournée, comme d'hab ! » Un verre plein t'attend.", [
        S("Les anciens potes", "bar_front", "wide", [C("barfly", "cheer", pos="left", holding="beer_glass"), C("barfly2", "laugh", pos="center", holding="beer_glass")], mood="gloomy", tag=J2, focus=0),
        S("Un verre plein", "bar_front", "insert", [], items=[{"name": "beer_glass", "place": "big"}], camera="zoom_in", mood="gloomy", tag=J2),
    ], ["anciens potes", "verre plein"]),
    ("Ton corps hurle. Tes mains tremblent. Juste une gorgée…", [
        S("Ton corps hurle", "bar_front", "closeup", [WORK("tremble")], fx=["sweat"], camera="shake", mood="gloomy", tag=J2),
        S("Juste une gorgée", "bar_front", "wide", [WORK("tremble", pos="left"), C("barfly", "give", pos="right", holding="beer_glass")], mood="gloomy", tag=J2, focus=0),
    ], ["hurle", "une gorgée"]),
    ("Ta main s'approche du verre… Tu bois, ou tu rentres ? Et vous, quel choix feriez-vous ?", [
        S("Ta main s'approche", "bar_front", "insert", [], items=[{"name": "beer_glass", "place": "big"}], camera="zoom_in", mood="gloomy", tag=J2),
        S("Tu bois, ou tu rentres", "bar_front", "closeup", [WORK("think")], thought="?", mood="gloomy", tag=J2),
        S("Et vous", "bar_front", "wide", [WORK("idle", pos="center"), C("barfly", "cheer", pos="far_right", holding="beer_glass")], thought="?", camera="zoom_in", mood="gloomy", tag=J2),
    ], ["Tu bois", "quel choix"]),
]

question = "Et si tu te réveillais dans le corps d'un monstre ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Le monstre, partie 3 : tu te réveilles dans le corps d'un monstre",
    "youtube_description": "",
    "tags": ["et si", "réincarnation", "deuxième chance", "histoire", "émotion", "famille", "partie 3", "animation 3D", "ifstorm"],
    "short_title": "Le monstre, partie 3 : il lève sa batte sur toi 😨 #Shorts",
    "thumbnail_text": "7 JOURS",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded 3D night street in front of a bar with a pink neon sign, no text.",
    "thumbnail_other_label": "KARIM",
    "thumbnail_shot": S("", "bar_front", "wide", [WORK("tremble", pos="center")]),
    "next_episode_teaser": "le verre",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_monstre_3")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("sad_piano\n", encoding="utf-8")   # même piano triste que les parties 1 et 2
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots, "
      f"{sum(len(n) for n, _, _ in scenes)} caractères")
