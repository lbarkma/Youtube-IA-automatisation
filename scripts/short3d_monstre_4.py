"""Short 3D « Tu te réveilles dans le corps d'un MONSTRE », PARTIE 4 (04/12 : la P3 a marché, 79 % continué → règle de Bryan « si la P3 marche, fais la P4 »).
Suite de la partie 3 (le verre devant le bar Chez Momo). Rappel de 8 s au début, puis le verre touche ses lèvres.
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
OLD = lambda a="idle", **k: C("wreck", a, **k)  # noqa: E731  le monstre d'avant
POTE1 = lambda a="idle", **k: C("barfly", a, **k)  # noqa: E731
POTE2 = lambda a="idle", **k: C("barfly2", a, **k)  # noqa: E731
# compteur d'enjeu visible en permanence
J2, J6, J6B, J7 = "JOUR 2 · 2 844 €", "JOUR 6 · 2 532 €", "JOUR 6 · 2 332 €", "DEMAIN 10h · 2 332 €"

scenes = [
    # RAPPEL (règle de Bryan 02/12) : compréhensible sans avoir vu les parties 1 à 3.
    ("Tu t'es réveillé dans le corps d'un père alcoolique. Tu dois trois mille euros à Karim… et ce soir, tes anciens potes te tendent un verre.", [
        S("Tu t'es réveillé", "slum_bedroom", "medium", [OLD("shock", pos="center")], fx=["exclamation"], camera="shake", mood="gloomy", tag=J2),
        S("trois mille euros", "slum_bedroom", "insert", [], items=[{"name": "debt_notebook", "place": "big"}], camera="zoom_in", mood="gloomy", tag=J2),
        S("tes anciens potes", "bar_front", "wide", [WORK("tremble", pos="left"), POTE1("give", pos="right", holding="beer_glass")], mood="gloomy", tag=J2, focus=1),
    ], ["père alcoolique", "trois mille euros", "un verre"]),
    ("Le verre touche tes lèvres. L'odeur. Ton corps tremble de partout.", [
        S("Le verre touche", "bar_front", "medium", [WORK("drink", holding="beer_glass")], fx=["sweat"], camera="zoom_in", mood="gloomy", tag=J2),
        S("Ton corps tremble", "bar_front", "closeup", [WORK("tremble")], fx=["sweat"], camera="shake", mood="gloomy", tag=J2),
    ], ["tes lèvres", "tremble"]),
    ("Dans la mousse, tu revois le dessin de ta fille. Un monstre noir. Avec écrit : PAPA.", [
        S("Dans la mousse", "bar_front", "insert", [], items=[{"name": "beer_glass", "place": "big"}], camera="zoom_in", mood="gloomy", tag=J2),
        S("le dessin de ta fille", "slum_kitchen_clean", "insert", [], items=[{"name": "kid_drawing", "place": "big"}], camera="zoom_in", mood="gloomy", tag=J2),
    ], ["dessin", "PAPA"]),
    ("Tu reposes le verre. Non.", [
        S("Tu reposes le verre", "bar_front", "wide", [WORK("place", pos="left"), POTE1("shock", pos="center"), POTE2("shock", pos="right")], mood="gloomy", tag=J2, focus=0),
        S("Non", "bar_front", "medium", [WORK("strong")], camera="zoom_in", mood="gloomy", tag=J2),
    ], ["reposes", "Non"]),
    ("Ils éclatent de rire : « [H] Alors le monstre, t'es devenu une fillette ? »", [
        S("Ils éclatent de rire", "bar_front", "wide", [POTE1("laugh", pos="left", holding="beer_glass"), POTE2("laugh", pos="right", holding="beer_glass")], mood="gloomy", tag=J2),
        S("une fillette", "bar_front", "medium", [POTE2("point", holding="beer_glass")], mood="gloomy", tag=J2),
    ], ["éclatent de rire", "fillette"]),
    ("Tu ne réponds rien. Tu rentres à pied, sous la pluie.", [
        S("Tu ne réponds rien", "bar_front", "wide", [WORK("walk", pos="center", move="enter_left")], fx=["rain"], sfx=["rain_amb"], camera="pan_left", mood="gloomy", tag=J2),
        S("sous la pluie", "street", "medium", [WORK("walk", pos="center")], fx=["rain"], sfx=["rain_amb"], camera="pan_right", mood="night", tag=J2),
    ], ["rentres à pied", "la pluie"]),
    ("Derrière la porte, la petite t'attendait. Elle te serre fort… et murmure : « [F] Tu sens pas la bière, papa. »", [
        S("la petite t'attendait", "slum_entry", "wide", [KID("walk", pos="right", move="enter_right"), ME("idle", pos="left")], mood="warm", tag=J2, focus=0),
        S("Elle te serre fort", "slum_entry", "medium", [KID("hug", pos="right"), ME("cry", pos="left")], fx=["hearts"], mood="warm", tag=J2, focus=1),
        S("Tu sens pas la bière", "slum_entry", "closeup", [KID("love")], fx=["sparkle"], camera="zoom_in", mood="warm", tag=J2),
    ], ["t'attendait", "pas la bière"]),
    ("Jour trois, quatre, cinq, six. Le chantier à l'aube. Les sacs de ciment. Les mains en sang.", [
        S("Jour trois", "black", "wide", [], big="JOUR 6", sfx=["tick"], tag=J6),
        S("cinq", "construction_site", "wide", [WORK("carry", pos="center", holding="cement_bag")], items=[{"name": "cement_pile", "place": "ground"}], camera="pan_left", mood="gloomy", tag=J6),
        S("Les mains en sang", "construction_site", "insert", [], items=[{"name": "hands_blood", "place": "big"}], camera="zoom_in", mood="sunset", tag=J6),
    ], ["chantier", "en sang"]),
    ("Le sixième soir, tu comptes tout. Quatre cent soixante-huit euros. Il en manque plus de deux mille.", [
        S("tu comptes tout", "slum_kitchen_clean", "medium", [ME("think", pos="center")], items=[{"name": "coins", "place": "on_table"}], mood="gloomy", tag=J6),
        S("Quatre cent soixante-huit", "black", "wide", [], big="468 €", sfx=["tick"], tag=J6),
        S("Il en manque", "slum_kitchen_clean", "closeup", [ME("facepalm")], fx=["sweat"], mood="gloomy", tag=J6),
    ], ["468 €", "deux mille"]),
    ("Ta femme pose une enveloppe sur la table. Ses économies, cachées depuis des années.", [
        S("Ta femme pose", "slum_kitchen_clean", "wide", [MOM("give", pos="right", holding="envelope"), ME("shock", pos="left")], mood="warm", tag=J6, focus=0),
        S("Ses économies", "slum_kitchen_clean", "insert", [], items=[{"name": "envelope", "place": "big"}], fx=["sparkle"], camera="zoom_in", mood="warm", tag=J6B),
    ], ["une enveloppe", "économies"]),
    ("« [FA:triste] Deux cents euros. C'est tout ce que j'ai. Pour qu'il ne te fasse pas de mal. »", [
        S("Deux cents euros", "slum_kitchen_clean", "medium", [MOM("cry")], fx=["hearts"], mood="warm", tag=J6B),
        S("Pour qu'il ne te fasse", "slum_kitchen_clean", "wide", [MOM("comfort", pos="right"), ME("cry", pos="left")], mood="warm", tag=J6B, focus=0),
    ], ["Deux cents euros", "pas de mal"]),
    ("Toujours pas assez. Et demain, à dix heures… Karim revient avec sa batte.", [
        S("Toujours pas assez", "black", "wide", [], big="2 332 €", sfx=["tick"], tag=J7),
        S("Et demain", "slum_entry_empty", "medium", [KARIM("angry", pos="center", holding="baseball_bat")], fx=["exclamation"], camera="shake", mood="gloomy", tag=J7),
    ], ["pas assez", "sa batte"]),
    ("Minuit. Ton téléphone vibre. Momo, le patron du bar : « [H] J'ai un boulot pour toi. Mille euros. Une nuit. Pas de questions. »", [
        S("Ton téléphone vibre", "slum_bedroom", "insert", [], items=[{"name": "phone", "place": "big"}], sfx=["vibrate"], camera="zoom_in", mood="night", tag=J7),
        S("Momo, le patron", "bar_front", "medium", [C("barfly", "phone", pos="center")], mood="night", tag=J7),
        S("Mille euros", "black", "wide", [], big="1 000 €", tag=J7),
        S("Pas de questions", "bar_front", "closeup", [C("barfly", "whisper")], camera="zoom_in", mood="night", tag=J7),
    ], ["téléphone vibre", "Mille euros"]),
    ("Mille euros en une nuit… ou Karim demain matin. Tu acceptes ou tu refuses ? Et vous, quel choix feriez-vous ?", [
        S("Mille euros en une nuit", "slum_bedroom", "medium", [ME("think", holding="phone")], thought="?", mood="night", tag=J7),
        S("Tu acceptes ou tu refuses", "slum_bedroom", "closeup", [ME("nervous")], fx=["sweat"], camera="zoom_in", mood="night", tag=J7),
        S("Et vous", "slum_bedroom", "wide", [ME("think", pos="center", holding="phone")], thought="?", camera="zoom_out", mood="night", tag=J7),
    ], ["une nuit", "quel choix"]),
]

question = "Et si tu te réveillais dans le corps d'un monstre ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Le monstre, partie 4 : tu te réveilles dans le corps d'un monstre",
    "youtube_description": "",
    "tags": ["et si", "réincarnation", "deuxième chance", "histoire", "émotion", "famille", "partie 4", "animation", "ifstorm"],
    "short_title": "Le monstre, partie 4 : 1 000 € pour une nuit… 😨 #Shorts",
    "thumbnail_text": "1 000 €",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded night bedroom lit by a phone screen, no text.",
    "thumbnail_other_label": "MOMO",
    "thumbnail_shot": S("", "slum_bedroom", "medium", [ME("think", holding="phone")]),
    "next_episode_teaser": "la nuit de Momo",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_monstre_4")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("sad_piano\n", encoding="utf-8")
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots, "
      f"{sum(len(n) for n, _, _ in scenes)} caractères")
