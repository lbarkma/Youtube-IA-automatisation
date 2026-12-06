"""Short 3D « Ta mère, un an avant », PARTIE 1 (04/12, nouvelle série).
Concept repris des Shorts d'animation « regrets envers sa mère » qui font des dizaines de millions de vues (Onion Stories,
« Value your mom before it's too late », 37 M) : texte, personnages et enjeu écrits par nous, au format Ifstorm « tu ».
Tu as enterré ta mère hier ; tu te réveilles un an plus tôt, quand tu étais l'ado qui l'ignorait. Tu découvres la prise de
sang qu'elle n'a jamais faite (« pas le temps, faut payer le loyer ») : aujourd'hui, la maladie se soigne encore. Mais le
rendez-vous est demain 7 h et sa garde de nuit finit à 8 h. Fin : elle part travailler, « tu la laisses partir ou tu
l'en empêches ? ».
Règles de Bryan : action dès l'image 1, enjeu visible en permanence (compte à rebours), chaque phrase illustrée, voix
adaptée et émotion par réplique (maman = [FA:doux]), vrais bruitages, fin suspense + question + abonnement.
Toi = enzo (sweat violet), ta mère = nurse_mom (aide-soignante, tenue turquoise, cernes)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.models import VideoScript  # noqa: E402


def C(role, action="idle", **k):
    return {"role": role, "action": action, **k}


def S(says, bg, framing="wide", chars=(), **k):
    return {"says": says, "bg": bg, "framing": framing, "chars": list(chars), **k}


ME = lambda a="idle", **k: C("enzo", a, **k)  # noqa: E731
MAMAN = lambda a="idle", **k: C("nurse_mom", a, **k)  # noqa: E731
BIG = lambda name: [{"name": name, "place": "big"}]  # noqa: E731
AN, RDV14, RDV12, RDV10 = ("IL LUI RESTE 1 AN", "RENDEZ-VOUS DANS 14 H", "RENDEZ-VOUS DANS 12 H", "RENDEZ-VOUS DANS 10 H")

scenes = [
    ("Hier, tu as enterré ta mère. Ce matin, ton réveil sonne… un an plus tôt.", [
        S("Hier", "bedroom", "medium", [ME("lie_awake")], fx=["exclamation"], camera="shake", sfx=["alarm"], tag=AN),
        S("un an plus tôt", "bedroom", "insert", [], items=[{"name": "calendar", "place": "big", "label": "DÉC. 2025"}], camera="zoom_in", tag=AN),
        S("ton réveil sonne", "bedroom", "wide", [ME("shock", pos="center")], camera="zoom_out", tag=AN),
    ], ["enterré", "un an plus tôt"]),
    ("On frappe. « [FA:doux] Mon cœur, je t'ai fait ton petit-déj avant de partir. » Il y a un an, tu lui avais claqué la porte au nez.", [
        S("On frappe", "bedroom", "wide", [MAMAN("idle", pos="left", holding="plate_eggs"), ME("idle", pos="right")], focus=0, sfx=["knock"], tag=AN),
        S("ton petit-déj", "bedroom", "insert", [], items=BIG("plate_eggs"), camera="zoom_in", tag=AN),
        S("claqué la porte au nez", "living_room", "medium", [MAMAN("sad", pos="center")], sfx=["door"], mood="gloomy", camera="zoom_in", tag=AN),
    ], ["Mon cœur", "claqué la porte"]),
    ("Ce matin, tu la serres dans tes bras. Elle ne bouge plus. Ça fait trois ans que tu ne l'as pas touchée.", [
        S("tu la serres", "bedroom", "medium", [MAMAN("hug", pos="left"), ME("hug", pos="right")], mood="warm", camera="zoom_in", tag=AN),
        S("Elle ne bouge plus", "bedroom", "closeup", [MAMAN("shock")], fx=["exclamation"], mood="warm", tag=AN),
        S("trois ans", "black", "wide", [], big="3 ANS", sfx=["heartbeat"], tag=AN),
    ], ["dans tes bras", "trois ans"]),
    ("Sur ton téléphone : quarante-sept messages d'elle. Tu n'en as jamais ouvert un seul.", [
        S("Sur ton téléphone", "bedroom", "medium", [ME("phone", pos="center", holding="phone")], sfx=["notif"], tag=AN),
        S("quarante-sept messages", "black", "insert", [], items=BIG("phone_mom"), camera="zoom_in", tag=AN),
        S("jamais ouvert", "bedroom", "closeup", [ME("cry")], mood="gloomy", tag=AN),
    ], ["quarante-sept", "jamais"]),
    ("Dans la cuisine, une lettre de l'hôpital, cachée sous le sucrier : prise de sang à faire en urgence.", [
        S("Dans la cuisine", "kitchen", "wide", [ME("look_around", pos="center")], camera="pan_left", tag=AN),
        S("une lettre de l'hôpital", "kitchen", "insert", [], items=BIG("hospital_letter"), camera="zoom_in", sfx=["rustle"], tag=AN),
        S("en urgence", "black", "wide", [], big="URGENT", sfx=["heartbeat"], tag=AN),
    ], ["lettre de l'hôpital", "urgence"]),
    ("Ce qu'ils trouveront dans un an, tu le sais. Mais aujourd'hui… ça se soigne encore.", [
        S("Ce qu'ils trouveront", "kitchen", "medium", [ME("think", pos="center")], thought="!", mood="gloomy", tag=AN),
        S("ça se soigne encore", "kitchen", "closeup", [ME("shock")], fx=["idea"], mood="warm", tag=AN),
    ], ["tu le sais", "se soigne encore"]),
    ("« Maman, demain matin, tu vas faire cette prise de sang. » « [FA:triste] Pas le temps, mon cœur. Je fais la nuit, sinon on paie pas le loyer. »", [
        S("Maman, demain matin", "kitchen", "wide", [MAMAN("tired", pos="left"), ME("point", pos="right")], focus=1, tag=RDV14),
        S("Pas le temps", "kitchen", "closeup", [MAMAN("tired")], tag=RDV14),
        S("le loyer", "kitchen", "insert", [], items=BIG("red_letter"), camera="zoom_in", tag=RDV14),
    ], ["prise de sang", "loyer"]),
    ("Le rendez-vous est demain, sept heures. Sa garde de nuit finit à huit heures.", [
        S("Le rendez-vous", "kitchen", "insert", [], items=BIG("clock"), camera="zoom_in", sfx=["tick"], tag=RDV12),
        S("sept heures", "black", "wide", [], big="7:00", tag=RDV12),
        S("finit à huit heures", "black", "wide", [], big="8:00", sfx=["heartbeat"], tag=RDV12),
    ], ["sept heures", "huit heures"]),
    ("Si elle le rate, le prochain, c'est dans trois mois. Trop tard.", [
        S("Si elle le rate", "kitchen", "medium", [ME("scared", pos="center")], camera="zoom_in", mood="gloomy", tag=RDV12),
        S("trois mois", "black", "wide", [], big="3 MOIS", sfx=["heartbeat"], tag=RDV12),
    ], ["trois mois", "trop tard"]),
    ("Le soir, elle enfile sa blouse et prend son sac. Elle t'embrasse sur le front. Elle va partir.", [
        S("elle enfile sa blouse", "living_room", "medium", [MAMAN("pack", pos="center", holding="duffel_bag")], mood="night", tag=RDV10),
        S("Elle t'embrasse", "living_room", "wide", [MAMAN("comfort", pos="left"), ME("sad", pos="right")], focus=0, mood="night", tag=RDV10),
        S("Elle va partir", "front_door", "wide", [MAMAN("walk", pos="center", move="exit_left")], sfx=["door"], mood="night", tag=RDV10),
    ], ["blouse", "partir"]),
    ("Tu la laisses partir… ou tu l'en empêches, quitte à ce qu'elle te déteste ? Dis-moi en commentaire. Abonne-toi, la partie deux arrive.", [
        S("Tu la laisses partir", "living_room", "medium", [ME("think", pos="center")], thought="?", camera="zoom_in", mood="night", tag=RDV10),
        S("ou tu l'en empêches", "front_door", "wide", [MAMAN("idle", pos="left"), ME("shield", pos="right")], focus=1, mood="night", tag=RDV10),
        S("Dis-moi en commentaire", "front_door", "closeup", [MAMAN("tired")], camera="zoom_in", mood="night", tag=RDV10),
        S("Abonne-toi", "living_room", "wide", [ME("think", pos="center")], thought="?", camera="zoom_out", mood="night", tag=RDV10),
    ], ["partir", "te déteste", "partie deux"]),
]

question = "Et si tu te réveillais un an avant la mort de ta mère ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Tu te réveilles un an avant la mort de ta mère (Partie 1)",
    "youtube_description": "",
    "tags": ["et si", "deuxième chance", "maman", "mère", "histoire", "émotion", "regret", "partie 1", "animation", "ifstorm"],
    "short_title": "Tu te réveilles 1 AN avant la mort de ta mère 💔 (Partie 1) #Shorts",
    "thumbnail_text": "1 AN",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded 3D family kitchen at night, no text.",
    "thumbnail_other_label": "MAMAN",
    "thumbnail_shot": S("", "kitchen", "wide", [MAMAN("tired", pos="left"), ME("shock", pos="right")]),
    "next_episode_teaser": "7:00",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_mere_1")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("sad_piano\n", encoding="utf-8")
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots, "
      f"{sum(len(n) for n, _, _ in scenes)} caractères")
