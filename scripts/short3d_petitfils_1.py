"""Short 3D « Le pire petit-fils », PARTIE 1 (03/12, nouvelle série dans l'esprit du « Monstre » P1, demandée par Bryan).
Même mécanique que le Monstre : tu te réveilles dans le corps de celui qui fait peur à sa propre famille (ici Théo, 20 ans,
qui vole la pension de sa grand-mère), la victime tremble devant toi, misère visible (pain trempé dans l'eau, médicaments
arrêtés), petit geste de rachat (repas, médicaments), et la menace qui arrive (Steve et la dette de 800 € à 20h).
Règles de Bryan appliquées : 1re phrase « Tu es mort cette nuit. Et tu t'es réveillé dans le corps de… » ; action dès
l'image 1 ; enjeu visible en permanence (étiquette) ; chaque phrase illustrée ; voix adaptée et émotion par réplique
(mamie Jeanne = [VF], Steve = [H:menace]) ; vrais bruitages ; fin en suspense + question + appel à s'abonner.
Héros = theo (sweat bordeaux, casquette blanche), grand-mère = jeanne."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.models import VideoScript  # noqa: E402


def C(role, action="idle", **k):
    return {"role": role, "action": action, **k}


def S(says, bg, framing="wide", chars=(), **k):
    return {"says": says, "bg": bg, "framing": framing, "chars": list(chars), **k}


ME = lambda a="idle", **k: C("theo", a, **k)  # noqa: E731     toi (dans le corps de Théo)
MAMIE = lambda a="idle", **k: C("jeanne", a, **k)  # noqa: E731
BIG = lambda name: [{"name": name, "place": "big"}]  # noqa: E731
# enjeu visible en permanence : la dette, puis le compte à rebours avant l'arrivée de Steve
D0, D12, D8, D4, D2M, ICI = ("800 € · AVANT 20H", "ILS ARRIVENT DANS 12 H", "ILS ARRIVENT DANS 8 H",
                             "ILS ARRIVENT DANS 4 H", "ILS ARRIVENT DANS 2 MIN", "ILS SONT LÀ")

scenes = [
    ("Tu es mort cette nuit. Et tu t'es réveillé dans le corps de Théo, vingt ans.", [
        S("Tu es mort", "black", "insert", [], items=BIG("heart_monitor"), camera="zoom_in", mood="lamp", sfx=["flatline"], tag=D0),
        S("Et tu t'es réveillé", "slum_bedroom", "medium", [ME("lie_awake")], fx=["exclamation"], camera="shake", tag=D0),
        S("dans le corps de Théo", "slum_bedroom", "wide", [ME("shock", pos="center")], camera="zoom_out", tag=D0),
    ], ["mort", "Théo"]),
    ("Dans sa poche : un porte-monnaie de vieille dame. Brodé dessus : Jeanne. Sa grand-mère.", [
        S("Dans sa poche", "slum_bedroom", "medium", [ME("look_around", pos="center", holding="granny_purse")], tag=D0),
        S("un porte-monnaie", "slum_bedroom", "insert", [], items=BIG("granny_purse"), camera="zoom_in", tag=D0),
        S("Sa grand-mère", "slum_bedroom", "closeup", [ME("shock")], fx=["exclamation"], tag=D0),
    ], ["vieille dame", "Jeanne"]),
    ("Son téléphone vibre. « [H:menace] T'as l'argent de la vieille ? Huit cents euros, ce soir vingt heures. Sinon on monte chez elle. »", [
        S("Son téléphone vibre", "slum_bedroom", "medium", [ME("phone", pos="center", holding="phone_debt")], sfx=["vibrate"], tag=D0),
        S("T'as l'argent", "black", "insert", [], items=BIG("phone_debt"), camera="zoom_in", tag=D0),
        S("Huit cents euros", "black", "wide", [], big="800 €", sfx=["tick"], tag=D12),
        S("Sinon on monte", "slum_bedroom", "closeup", [ME("scared")], camera="shake", tag=D12),
    ], ["la vieille", "vingt heures", "chez elle"]),
    ("Tu cours chez elle. Elle ouvre… et cache aussitôt son sac derrière son dos.", [
        S("Tu cours", "cite", "wide", [ME("run", pos="center", move="enter_left")], sfx=["run"], tag=D12),
        S("Elle ouvre", "landing", "medium", [MAMIE("scared", pos="center"), ME("tired", pos="right")], sfx=["door"], focus=0, tag=D12),
        S("cache aussitôt son sac", "landing", "wide", [MAMIE("shield", pos="left"), ME("idle", pos="right")], focus=0, camera="zoom_in", tag=D12),
    ], ["cours", "cache"]),
    ("« [VF:peur] Théo… j'ai plus rien, mon grand. Tu as tout pris lundi. »", [
        S("Théo", "landing", "closeup", [MAMIE("tremble")], tag=D12),
        S("j'ai plus rien", "landing", "medium", [MAMIE("cower", pos="left"), ME("shock", pos="right")], focus=0, camera="zoom_in", tag=D12),
    ], ["plus rien", "tout pris"]),
    ("Dans sa cuisine, le frigo est vide. Sur la table : du pain dur trempé dans de l'eau chaude. C'est son dîner.", [
        S("Dans sa cuisine", "kitchen", "wide", [ME("look_around", pos="right")], camera="pan_left", tag=D12),
        S("le frigo est vide", "kitchen", "insert", [], items=[{"name": "fridge_empty", "place": "ground"}], sfx=["fridge"], camera="zoom_out", tag=D12),
        S("du pain dur", "kitchen", "insert", [], items=BIG("bread_water"), camera="zoom_in", tag=D12),
        S("C'est son dîner", "kitchen", "medium", [MAMIE("sad", pos="left"), ME("sad", pos="right")], focus=1, tag=D12),
    ], ["frigo est vide", "pain dur", "dîner"]),
    ("À côté : ses médicaments pour le cœur. La boîte est vide depuis deux semaines.", [
        S("ses médicaments", "kitchen", "insert", [], items=BIG("pill_box_empty"), camera="zoom_in", tag=D12),
        S("deux semaines", "black", "wide", [], big="14 JOURS", sfx=["heartbeat"], tag=D12),
    ], ["cœur", "vide"]),
    ("Elle a arrêté de se soigner… pour te donner son argent.", [
        S("Elle a arrêté", "kitchen", "medium", [MAMIE("tired", pos="left"), ME("shock", pos="right")], focus=0, camera="zoom_in", mood="gloomy", tag=D12),
        S("pour te donner", "kitchen", "closeup", [ME("cry")], mood="gloomy", tag=D12),
    ], ["arrêté", "son argent"]),
    ("Elle sort une enveloppe de sous son matelas : « [VF:triste] C'était pour l'enterrement de Papi… Prends-la. Mais ne crie pas. »", [
        S("Elle sort une enveloppe", "bedroom", "wide", [MAMIE("give", pos="left", holding="funeral_envelope"), ME("idle", pos="right")], focus=0, sfx=["rustle"], tag=D8),
        S("l'enterrement de Papi", "bedroom", "insert", [], items=BIG("funeral_envelope"), camera="zoom_in", tag=D8),
        S("Prends-la", "bedroom", "medium", [MAMIE("cry", pos="center")], camera="zoom_in", tag=D8),
        S("ne crie pas", "bedroom", "wide", [MAMIE("cower", pos="left"), ME("sad", pos="right")], focus=0, tag=D8),
    ], ["enveloppe", "Papi", "ne crie pas"]),
    ("Tu reposes l'enveloppe. Et tu ressors sans un mot.", [
        S("Tu reposes", "bedroom", "medium", [ME("place", pos="center")], items=[{"name": "funeral_envelope", "place": "ground"}], tag=D8),
        S("sans un mot", "landing", "wide", [ME("walk", pos="center", move="exit_left")], sfx=["door"], camera="pan_left", tag=D8),
    ], ["reposes", "sans un mot"]),
    ("Tu vends ta console. Ta chaîne en or. Avec l'argent : ses médicaments, et un vrai repas.", [
        S("Tu vends ta console", "grocery", "medium", [ME("give", pos="right", holding="console"), C("cashier", "idle", pos="left")], focus=0, sfx=["cash"], tag=D4),
        S("Ta chaîne en or", "grocery", "insert", [], items=BIG("gold_chain"), camera="zoom_in", sfx=["clink"], tag=D4),
        S("ses médicaments", "kitchen", "insert", [], items=BIG("pharmacy_bag"), camera="zoom_out", tag=D4),
        S("un vrai repas", "kitchen", "medium", [ME("cook", pos="center")], sfx=["sizzle"], mood="warm", tag=D4),
    ], ["console", "chaîne en or", "vrai repas"]),
    ("Quand tu reviens, elle n'ose pas toucher l'assiette. « [VF:triste] C'est… pour moi ? »", [
        S("elle n'ose pas", "kitchen", "wide", [MAMIE("scared", pos="left"), ME("idle", pos="right")], items=[{"name": "hot_meal", "place": "on_table"}], focus=0, mood="warm", tag=D4),
        S("l'assiette", "kitchen", "insert", [], items=BIG("hot_meal"), camera="zoom_in", mood="warm", tag=D4),
        S("pour moi", "kitchen", "closeup", [MAMIE("cry")], mood="warm", tag=D4),
    ], ["n'ose pas", "pour moi"]),
    ("Elle mange en pleurant. Et toi, tu regardes l'horloge : dix-neuf heures cinquante-huit.", [
        S("Elle mange en pleurant", "kitchen", "medium", [MAMIE("eat_sit", pos="left"), ME("comfort", pos="right")], focus=0, mood="warm", tag=D4),
        S("l'horloge", "kitchen", "insert", [], items=BIG("clock"), camera="zoom_in", sfx=["tick"], mood="night", tag=D2M),
        S("dix-neuf heures", "black", "wide", [], big="19:58", sfx=["heartbeat"], tag=D2M),
    ], ["pleurant", "dix-neuf heures cinquante-huit"]),
    ("On frappe à la porte. Ils sont là. Et il te manque huit cents euros.", [
        S("On frappe", "landing", "medium", [ME("shock", pos="right")], sfx=["pound"], camera="shake", mood="night", tag=ICI),
        S("Ils sont là", "kitchen", "medium", [MAMIE("cower", pos="left"), ME("scared", pos="right")], focus=1, mood="night", tag=ICI),
        S("huit cents euros", "black", "wide", [], big="0 €", tag=ICI),
    ], ["frappe", "huit cents euros"]),
    ("Tu ouvres… ou tu caches ta grand-mère ? Et vous, vous feriez quoi ? Abonne-toi, la partie deux arrive.", [
        S("Tu ouvres", "landing", "medium", [ME("think", pos="center")], thought="?", camera="zoom_in", mood="night", tag=ICI),
        S("ou tu caches", "kitchen", "wide", [MAMIE("scared", pos="left"), ME("shield", pos="right")], focus=1, mood="night", tag=ICI),
        S("Et vous", "kitchen", "closeup", [MAMIE("tremble")], camera="zoom_in", mood="night", tag=ICI),
        S("Abonne-toi", "landing", "wide", [ME("think", pos="center")], thought="?", camera="zoom_out", mood="night", sfx=["pound"], tag=ICI),
    ], ["Tu ouvres", "grand-mère", "partie deux"]),
]

question = "Et si tu te réveillais dans le corps du pire petit-fils ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Tu te réveilles dans le corps du pire petit-fils (Partie 1)",
    "youtube_description": "",
    "tags": ["et si", "réincarnation", "deuxième chance", "histoire", "émotion", "grand-mère", "mamie", "partie 1", "animation", "ifstorm"],
    "short_title": "Tu te réveilles dans le corps du PIRE petit-fils 👵 (Partie 1) #Shorts",
    "thumbnail_text": "800 €",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded 3D small old lady kitchen at night, no text.",
    "thumbnail_other_label": "MAMIE",
    "thumbnail_shot": S("", "kitchen", "wide", [MAMIE("scared", pos="left"), ME("shock", pos="right")]),
    "next_episode_teaser": "Steve",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_petitfils_1")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("sad_piano\n", encoding="utf-8")   # même piano triste que « Le monstre »
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots, "
      f"{sum(len(n) for n, _, _ in scenes)} caractères")
