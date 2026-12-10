"""Short « Le monstre », PARTIE 5 (07/12 : la P4 a marché, 4,1 k vues en 26 h, +14 ab → P5 validée au point stats).
Suite CANON de la longue youtu.be/yZ7ZAM4d2kY : 10h17 la police l'embarque (empreintes sur la camionnette de Momo,
cambriolage raté de la Boulangerie Rose), Momo sourit. P5 = commissariat : donner un nom ou se taire ; Mme Rose témoigne ;
il écrit MOMO ; libéré ; « BALANCE » sur la porte + SMS de Momo. Style 2D, rappel au début, « Partie 5 » dans le titre.
Personne ne s'assoit (pas de chaise : retour de Bryan du 07/12)."""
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
OLD = lambda a="idle", **k: C("wreck", a, **k)  # noqa: E731
MOM = lambda a="idle", **k: C("poor_mom", a, **k)  # noqa: E731
KID = lambda a="idle", **k: C("thin_girl", a, **k)  # noqa: E731
FLIC = lambda a="idle", **k: C("police", a, **k)  # noqa: E731
ROSE = lambda a="idle", **k: C("grandma", a, **k)  # noqa: E731
MOMO = lambda a="idle", **k: C("boss", a, **k)  # noqa: E731
T1, T2, T3, T4 = "GARDE À VUE · 10h17", "5 ANS DE PRISON ?", "LIBRE · 20h", "MOMO SAIT"

scenes = [
    ("Tu t'es réveillé dans le corps d'un père alcoolique. Pour sauver ta famille, tu as conduit la camionnette de Momo… et ce matin, la police t'a embarqué.", [
        S("Tu t'es réveillé", "slum_entry", "medium", [OLD("shock", pos="center")], fx=["exclamation"], camera="shake", mood="gloomy", tag=T1),
        S("la camionnette", "street", "wide", [MOMO("smile", pos="right"), ME("nervous", pos="left")], mood="night", tag=T1, focus=1),
        S("la police t'a embarqué", "slum_entry", "wide", [FLIC("point", pos="right"), ME("shock", pos="left")], fx=["exclamation"], camera="zoom_in", mood="gloomy", tag=T1, focus=0),
    ], ["père alcoolique", "camionnette", "police"]),
    ("Commissariat. Un policier pose une photo devant toi : la camionnette, devant la Boulangerie Rose. Tes empreintes sur le volant.", [
        S("Commissariat", "office", "wide", [FLIC("angry", pos="right"), ME("nervous", pos="left")], camera="pan_left", mood="gloomy", tag=T1, focus=0),
        S("une photo", "office", "insert", [], items=[{"name": "photo", "place": "big", "label": "BOULANGERIE ROSE"}], camera="zoom_in", mood="gloomy", tag=T1),
        S("Tes empreintes", "office", "closeup", [ME("shock")], fx=["sweat"], camera="shake", mood="gloomy", tag=T1),
    ], ["photo", "empreintes"]),
    ("« [H] Deux hommes cagoulés. Un pied-de-biche. Et toi au volant. Tu prends cinq ans… sauf si tu me donnes un nom. »", [
        S("Deux hommes cagoulés", "office", "medium", [FLIC("angry")], mood="gloomy", tag=T2),
        S("Un pied-de-biche", "office", "insert", [], items=[{"name": "crowbar", "place": "big"}], camera="zoom_in", mood="gloomy", tag=T2),
        S("Tu prends cinq ans", "black", "wide", [], big="5 ANS", sfx=["tick"], tag=T2),
        S("sauf si", "office", "closeup", [FLIC("point")], camera="zoom_in", mood="gloomy", tag=T2),
    ], ["cinq ans", "un nom"]),
    ("Un nom. Si tu parles, Momo se venge. Si tu te tais, ta fille grandit sans toi.", [
        S("Si tu parles", "bar_front", "medium", [MOMO("smile")], camera="zoom_in", mood="night", tag=T2),
        S("Si tu te tais", "slum_kitchen_clean", "insert", [], items=[{"name": "kid_drawing_papa", "place": "big"}], camera="zoom_in", mood="warm", tag=T2),
        S("grandit sans toi", "office", "closeup", [ME("cry")], fx=["sweat"], mood="gloomy", tag=T2),
    ], ["Momo se venge", "sans toi"]),
    ("La porte s'ouvre. Mme Rose, la boulangère. Elle te fixe longtemps… « [VF] C'est lui qui a klaxonné. Sans lui, ils m'auraient trouvée. »", [
        S("La porte s'ouvre", "office", "wide", [ROSE("walk", pos="right", move="enter_right"), FLIC("shock", pos="center"), ME("nervous", pos="left")], mood="warm", tag=T2, focus=0),
        S("Elle te fixe", "office", "medium", [ROSE("think")], camera="zoom_in", mood="warm", tag=T2),
        S("C'est lui qui a klaxonné", "office", "closeup", [ROSE("point")], fx=["sparkle"], mood="warm", tag=T2),
    ], ["Mme Rose", "klaxonné"]),
    ("Le policier te tend une feuille. Tu trembles. Et tu écris un seul nom.", [
        S("Le policier te tend", "office", "wide", [FLIC("give", pos="right", holding="paper"), ME("tremble", pos="left")], mood="gloomy", tag=T2, focus=0),
        S("Et tu écris", "office", "insert", [], items=[{"name": "paper", "place": "big", "label": "MOMO"}], camera="zoom_in", sfx=["tick"], mood="gloomy", tag=T2),
    ], ["une feuille", "un seul nom"]),
    ("Vingt heures. Tu rentres libre. La petite court dans tes bras. Ta femme pleure… de soulagement.", [
        S("Vingt heures", "slum_entry", "wide", [ME("walk", pos="center")], camera="pan_right", mood="warm", tag=T3),
        S("La petite court", "slum_entry", "medium", [KID("hug", pos="right"), ME("cry", pos="left")], fx=["hearts"], mood="warm", tag=T3, focus=1),
        S("Ta femme pleure", "slum_entry", "wide", [MOM("cry", pos="right"), KID("love", pos="center"), ME("smile", pos="left")], fx=["hearts"], mood="warm", tag=T3, focus=0),
    ], ["libre", "soulagement"]),
    ("Mais sur ta porte, quelqu'un a écrit en rouge : BALANCE.", [
        S("Mais sur ta porte", "front_door", "wide", [ME("shock", pos="center")], camera="zoom_in", mood="night", tag=T4),
        S("BALANCE", "front_door", "insert", [], items=[{"name": "paper", "place": "big", "label": "BALANCE"}], sfx=["tick"], camera="shake", mood="night", tag=T4),
    ], ["ta porte", "BALANCE"]),
    ("Ton téléphone vibre. Un message de Momo : « Belle famille. » Momo sait où tu habites. Il va se venger ? Dis-le en commentaire.", [
        S("Ton téléphone vibre", "slum_bedroom", "insert", [], items=[{"name": "phone", "place": "big"}], sfx=["vibrate"], camera="zoom_in", mood="night", tag=T4),
        S("Belle famille", "bar_front", "closeup", [MOMO("smile")], camera="zoom_in", mood="night", tag=T4),
        S("Momo sait", "slum_entry", "closeup", [ME("nervous")], fx=["sweat"], camera="shake", mood="night", tag=T4),
        S("Il va se venger", "slum_kitchen_clean", "wide", [MOM("nervous", pos="right"), KID("idle", pos="center"), ME("think", pos="left")], thought="?", camera="zoom_out", mood="night", tag=T4),
    ], ["Belle famille", "se venger"]),
]

question = "Et si tu te réveillais dans le corps d'un monstre ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Le monstre, partie 5 : tu te réveilles dans le corps d'un monstre",
    "youtube_description": "🎬 L'histoire complète + la suite inédite : https://youtu.be/yZ7ZAM4d2kY",
    "tags": ["et si", "réincarnation", "deuxième chance", "histoire", "émotion", "famille", "partie 5", "animation", "ifstorm"],
    "short_title": "Le monstre, partie 5 : donne un nom ou prends 5 ans 😨 #Shorts",
    "thumbnail_text": "5 ANS",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded police office, no text.",
    "thumbnail_other_label": "POLICE",
    "thumbnail_shot": S("", "office", "medium", [ME("nervous")]),
    "next_episode_teaser": "la vengeance de Momo",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_monstre_5")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("sad_piano\n", encoding="utf-8")
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots")
