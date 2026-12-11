"""Short « Le bus de 8h15 », PARTIE 1 (11/12 : début recoupé selon docs/regles-shorts-ifstorm.md, plan toutes les 0,6 s) (série de 18h, 11/12). Histoire validée par Bryan le 10/12 à 20h20
(doc claude.ai/artifact/4vL4AbtvesYGVJf2GBiM3p) après le flop de « Ne fais confiance à personne ».
Recette du 08/12 : DANGER PHYSIQUE dès l'image 1 (le bus passe à travers la rambarde), menace à heure fixe (8h15) avec
compteur en coin, preuve en moins de 15 s (bol, radio, SMS de Malik), escalade (mère, cartable, police, bus en avance,
chauffeur, portes verrouillées), retournement (« c'est la septième fois »), FIN = vote A/B. Compréhensible seul."""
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
DRIVER = lambda a="idle", **k: C("driver", a, **k)  # noqa: E731
SMS = lambda who, txt, hr: {"name": "phone_sms", "place": "big", "label": f"{who}|{txt}|{hr}"}  # noqa: E731
BIG = lambda n, label="": {"name": n, "place": "big", **({"label": label} if label else {})}  # noqa: E731

scenes = [
    ("Dans quarante-sept minutes, ce bus va tomber du pont. Et tu seras dedans.", [
        S("Dans quarante-sept", "bridge_crash", "wide", [], fx=["flash"], sfx=["crack", "impact"], camera="shake", mood="morning", label="8h15 / PARTIE 1"),
        S("minutes", "bus_stand", "closeup", [LILA("scared")], fx=["sweat"], camera="zoom_in", mood="danger", tag="8h15"),
        S("ce bus va tomber", "bridge_crash", "medium", [], sfx=["splash"], camera="zoom_in", mood="danger", tag="8h15"),
        S("du pont", "bus", "insert", [], items=[BIG("windshield_bridge")], camera="shake", mood="danger", tag="8h15"),
        S("Et tu seras dedans", "bus", "closeup", [ME("scared")], fx=["sweat"], camera="zoom_in", mood="danger", tag="8h15"),
    ], ["quarante-sept minutes", "pont", "dedans"]),
    ("Tu viens de te réveiller avec ce souvenir dans la tête. Le bruit du métal. L'eau glacée. Et la main de ta petite sœur qui lâche la tienne.", [
        S("Tu viens de te réveiller", "bedroom", "wide", [ME("lie_awake")], fx=["sweat", "exclamation"], camera="zoom_in", mood="morning", tag="7h28 · 47 MIN"),
        S("ce souvenir", "bedroom", "closeup", [ME("shock")], fx=["sweat"], camera="zoom_in", mood="gloomy", tag="7h28 · 47 MIN"),
        S("Le bruit du métal", "bridge_crash", "wide", [], fx=["flash"], sfx=["crack"], camera="shake", mood="flashback", tag="7h28 · 47 MIN"),
        S("L'eau glacée", "bridge_crash", "insert", [], items=[BIG("hands_water")], sfx=["splash"], camera="zoom_in", mood="flashback", tag="7h28 · 47 MIN"),
        S("la main de ta petite sœur", "bedroom", "closeup", [ME("cry")], sfx=["heartbeat"], camera="zoom_in", mood="gloomy", tag="7h28 · 47 MIN"),
    ], ["souvenir", "métal", "eau glacée", "petite sœur"]),
    ("Tu descends. Et tout ce dont tu te souviens arrive, dans l'ordre. Le bol de ta mère qui tombe.", [
        S("Tu descends", "kitchen", "wide", [MOM("cook", pos="right"), ME("walk", pos="left")], camera="pan_right", mood="morning", tag="7h31 · 44 MIN", focus=1),
        S("dans l'ordre", "kitchen", "closeup", [ME("think")], camera="zoom_in", mood="morning", tag="7h31 · 44 MIN"),
        S("Le bol de ta mère", "kitchen", "insert", [], items=[{"name": "bowl", "place": "fall"}], sfx=["glass"], camera="zoom_in", mood="morning", tag="7h31 · 44 MIN"),
    ], ["souviens", "bol"]),
    ("La radio : « [H] Verglas sur le pont de la D douze. » Ton téléphone qui vibre. Malik : « T'as pris ta veste rouge ? » Les mêmes mots. Ce n'est pas un rêve.", [
        S("La radio", "kitchen", "insert", [], items=[BIG("kitchen_radio", "VERGLAS D12")], camera="zoom_in", mood="morning", tag="7h32 · 43 MIN"),
        S("Ton téléphone qui vibre", "kitchen", "insert", [], items=[SMS("Malik", "T'as pris ta veste rouge ?", "07:32")], sfx=["vibrate"], camera="zoom_in", mood="morning", tag="7h32 · 43 MIN"),
        S("Les mêmes mots", "kitchen", "closeup", [ME("shock")], fx=["exclamation"], camera="shake", mood="danger", tag="7h32 · 43 MIN"),
        S("pas un rêve", "kitchen", "medium", [ME("scared", pos="left"), MOM("idle", pos="right")], fx=["sweat"], camera="pan_left", mood="gloomy", tag="7h32 · 43 MIN", focus=0),
    ], ["radio", "verglas", "Malik", "pas un rêve"]),
    ("« Maman, Lila ne prend pas le bus aujourd'hui. » « [FA] Arrête tes bêtises, j'ai une réunion, je ne peux pas la conduire. » « [F] T'es bizarre ce matin. »", [
        S("Maman, Lila", "kitchen", "wide", [ME("point", pos="left"), MOM("idle", pos="right")], mood="morning", tag="7h35 · 40 MIN", focus=0),
        S("Arrête tes bêtises", "kitchen", "closeup", [MOM("arms_crossed")], fx=["steam_head"], mood="morning", tag="7h35 · 40 MIN"),
        S("une réunion", "kitchen", "wide", [MOM("angry", pos="right"), LILA("idle", pos="left")], items=[{"name": "school_bag", "place": "hand"}], mood="morning", tag="7h35 · 40 MIN", focus=1),
        S("T'es bizarre", "kitchen", "closeup", [LILA("shrug")], fx=["question"], mood="morning", tag="7h35 · 40 MIN"),
    ], ["Lila", "réunion", "bizarre"]),
    ("Tu caches le cartable de Lila sous ton lit. Ta mère le retrouve en trente secondes.", [
        S("Tu caches le cartable", "bedroom", "wide", [ME("sneak", pos="center")], items=[{"name": "school_bag", "place": "hand"}], sfx=["rustle"], camera="pan_right", mood="morning", tag="7h41 · 34 MIN"),
        S("Ta mère le retrouve", "bedroom", "wide", [MOM("angry", pos="right"), ME("nervous", pos="left")], items=[{"name": "school_bag", "place": "hand"}], fx=["steam_head"], mood="morning", tag="7h41 · 34 MIN", focus=0),
    ], ["cartable", "trente secondes"]),
    ("Tu appelles la police : « Un bus va tomber du pont à huit heures quinze. » « [V] On ne se déplace pas pour une blague, petit. » Ils ont raccroché.", [
        S("Tu appelles la police", "street", "medium", [ME("phone", pos="center")], camera="zoom_in", mood="morning", tag="7h47 · 28 MIN"),
        S("Un bus va tomber", "street", "closeup", [ME("panic")], fx=["sweat"], camera="shake", mood="danger", tag="7h47 · 28 MIN"),
        S("On ne se déplace pas", "street", "insert", [], items=[BIG("phone")], mood="morning", tag="7h47 · 28 MIN"),
        S("Ils ont raccroché", "street", "insert", [], items=[BIG("call_ended", "Police 17|00:09")], sfx=["buzz"], camera="zoom_in", mood="gloomy", tag="7h47 · 28 MIN"),
    ], ["police", "huit heures quinze", "raccroché"]),
    ("Le bus arrive. Trois minutes en avance. Comme dans ton souvenir. Lila monte en courant. Tu n'as plus le choix. Tu montes.", [
        S("Le bus arrive", "bus_stop", "wide", [ME("scared", pos="left"), LILA("idle", pos="right")], items=[{"name": "school_bus", "place": "drive_across"}], sfx=["bus"], camera="pan_right", mood="morning", tag="7h52 · 23 MIN", focus=0),
        S("Trois minutes en avance", "bus_stop", "closeup", [ME("shock")], fx=["exclamation"], camera="zoom_in", mood="gloomy", tag="7h52 · 23 MIN"),
        S("Lila monte en courant", "bus_stop", "wide", [LILA("run", pos="center")], sfx=["run", "door"], camera="pan_left", mood="morning", tag="7h52 · 23 MIN"),
        S("Tu montes", "bus_stand", "medium", [ME("walk", pos="center"), C("boy", "laugh", pos="far_left")], sfx=["door"], camera="zoom_in", mood="gloomy", tag="7h53 · 22 MIN", focus=0),
    ], ["en avance", "Lila", "plus le choix"]),
    ("Tu vas voir le chauffeur. « Monsieur, ne prenez pas le pont. Il y a du verglas. » « [H:menace] Assieds-toi. » Sur son téléphone, un message.", [
        S("Tu vas voir le chauffeur", "bus_stand", "medium", [ME("walk", pos="left"), DRIVER("drive", pos="right")], camera="pan_right", mood="gloomy", tag="8h02 · 13 MIN", focus=0),
        S("ne prenez pas le pont", "bus", "closeup", [ME("talk")], fx=["sweat"], camera="zoom_in", mood="gloomy", tag="8h02 · 13 MIN"),
        S("Assieds-toi", "bus", "closeup", [DRIVER("angry")], camera="zoom_in", mood="danger", tag="8h02 · 13 MIN"),
        S("Sur son téléphone", "bus", "medium", [DRIVER("drive", pos="center")], camera="zoom_in", sfx=["notif"], mood="gloomy", tag="8h02 · 13 MIN"),
    ], ["chauffeur", "verglas", "message"]),
    ("« Pont. Huit heures quinze. Comme prévu. » Ce n'est pas un accident.", [
        S("Pont", "bus", "insert", [], items=[SMS("Inconnu", "Pont. 8h15. Comme prévu.", "08:02")], sfx=["notif"], camera="zoom_in", mood="danger", tag="8h02 · 13 MIN"),
        S("pas un accident", "bus", "closeup", [ME("shock")], fx=["exclamation", "shock_rays"], camera="shake", mood="danger", tag="8h03 · 12 MIN"),
    ], ["comme prévu", "accident"]),
    ("Tu tires la poignée d'urgence. Rien. Les portes se verrouillent toutes seules. Derrière toi, les autres rigolent. Ils ne savent pas.", [
        S("Tu tires la poignée", "bus", "insert", [], items=[BIG("emergency_handle")], sfx=["snap"], camera="zoom_in", mood="danger", tag="8h09 · 6 MIN"),
        S("Rien", "bus", "closeup", [ME("panic")], fx=["sweat"], camera="shake", mood="danger", tag="8h09 · 6 MIN"),
        S("Les portes se verrouillent", "bus_stand", "medium", [ME("scared", pos="center")], sfx=["door", "thud"], camera="zoom_in", mood="danger", tag="8h09 · 6 MIN"),
        S("les autres rigolent", "bus_stand", "medium", [C("boy", "laugh", pos="far_left"), C("girl", "laugh", pos="left"), C("friend", "laugh", pos="far_right")], sfx=["laugh"], camera="pan_left", mood="gloomy", tag="8h10 · 5 MIN"),
    ], ["poignée", "verrouillent", "rigolent"]),
    ("Le pont apparaît. Lila te prend la main : « [F:peur] Pourquoi tu trembles ? »", [
        S("Le pont apparaît", "bus", "insert", [], items=[BIG("windshield_bridge")], sfx=["heartbeat"], camera="zoom_in", mood="gloomy", tag="8h13 · 2 MIN"),
        S("Lila te prend la main", "bus_stand", "medium", [ME("tremble", pos="left"), LILA("scared", pos="right")], fx=["sweat"], camera="zoom_in", mood="gloomy", tag="8h13 · 2 MIN", focus=1),
        S("Pourquoi tu trembles", "bus", "closeup", [LILA("scared")], mood="gloomy", tag="8h13 · 2 MIN"),
    ], ["pont", "main", "trembles"]),
    ("Le chauffeur te regarde dans le rétroviseur. Et il sourit. « [H:menace] Encore toi ? C'est la septième fois que tu essaies de m'arrêter. » Toi, tu ne te souviens que d'une seule.", [
        S("dans le rétroviseur", "bus", "insert", [], items=[BIG("rearview_eyes")], sfx=["heartbeat"], camera="zoom_in", mood="danger", tag="8h14 · 1 MIN"),
        S("Et il sourit", "bus", "closeup", [DRIVER("smile")], camera="zoom_in", mood="danger", tag="8h14 · 1 MIN"),
        S("Encore toi", "bus", "closeup", [DRIVER("smile")], fx=["shock_rays"], sfx=["boom"], camera="shake", mood="danger", tag="8h14 · 1 MIN"),
        S("la septième fois", "bus_stand", "medium", [ME("shock", pos="left"), DRIVER("drive", pos="right")], camera="zoom_in", mood="danger", tag="8h14 · 1 MIN", focus=0),
        S("Toi, tu ne te souviens", "bus", "closeup", [ME("scared")], fx=["sweat"], camera="zoom_in", mood="danger", tag="8h14 · 1 MIN"),
    ], ["rétroviseur", "septième fois", "souviens"]),
    ("Il te reste soixante secondes. A : tu arraches le volant. B : tu casses la vitre et tu sautes avec Lila. Dis-le en commentaire. La partie deux sort demain, avec ton choix.", [
        S("Il te reste soixante secondes", "bus", "closeup", [ME("panic")], fx=["sweat"], sfx=["tick"], camera="zoom_in", mood="danger", tag="8h14"),
        S("A : tu arraches le volant", "bus_stand", "medium", [ME("strong", pos="left"), DRIVER("drive", pos="right")], camera="pan_right", mood="danger", tag="A", focus=0),
        S("B : tu casses la vitre", "bus_stand", "medium", [ME("fist", pos="left"), LILA("scared", pos="right")], sfx=["glass"], camera="pan_left", mood="danger", tag="B", focus=0),
        S("Dis-le en commentaire", "bridge_frost", "wide", [], items=[{"name": "school_bus", "place": "drive_across"}], label="A : LE VOLANT / B : LA VITRE", mood="morning", tag="8h15"),
    ], ["soixante secondes", "volant", "vitre", "commentaire"]),
]

question = "Et si tu savais que ton bus allait tomber du pont à 8h15 ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Le bus de 8h15, partie 1",
    "youtube_description": "A : tu arraches le volant. B : tu casses la vitre et tu sautes avec Lila. Ton choix en commentaire décide de la partie 2.\n\n#histoire #animation #pov",
    "tags": ["histoire", "pov", "animation", "bus", "pont", "boucle temporelle", "mystère", "famille", "partie 1", "ifstorm"],
    "short_title": "Dans 47 minutes, ton bus tombe du pont. Partie 1 😨 #Shorts",
    "thumbnail_text": "8h15",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded school bus crashing through a frosty bridge railing, no text.",
    "thumbnail_other_label": "",
    "thumbnail_shot": S("", "bridge_crash", "wide", []),
    "next_episode_teaser": "ton choix : le volant ou la vitre",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_bus_1")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("suspense\n", encoding="utf-8")
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots")
