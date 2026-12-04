"""Short 3D « Ton père a 17 ans », PARTIE 1 (04/12, nouvelle série).
Concept repris d'un Short FR qui a percé (« Et si tu te réveillais à côté de ton père quand il avait 17 ans ? », 69 k vues
en 2 jours) : texte, personnages, enjeu et retournement écrits par nous. Tu te réveilles en 2007 dans la chambre de ton
père ado, le soir de l'accident qui a brisé sa vie ; il ne te croit pas, tu le convaincs (le mot de sa mère caché sous
son lit, la photo de lui à 40 ans) ; il promet de rester… mais c'est ce soir-là qu'il rencontre ta mère : pas d'accident,
pas de rencontre, pas de toi. Fin : Kevin klaxonne, « tu le laisses monter ou tu effaces ta propre vie ? ».
Règles de Bryan : action dès l'image 1, enjeu visible en permanence (étiquette compte à rebours), chaque phrase illustrée,
voix adaptée et émotion par réplique (papa à 17 ans = [G]), vrais bruitages, fin suspense + question + abonnement.
Toi = nathan (sweat moutarde), ton père en 2007 = papa17 (maillot bleu), ta future mère = sarah (veste rose)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.models import VideoScript  # noqa: E402


def C(role, action="idle", **k):
    return {"role": role, "action": action, **k}


def S(says, bg, framing="wide", chars=(), **k):
    return {"says": says, "bg": bg, "framing": framing, "chars": list(chars), **k}


ME = lambda a="idle", **k: C("nathan", a, **k)  # noqa: E731     toi
PAPA = lambda a="idle", **k: C("papa17", a, **k)  # noqa: E731   ton père, 17 ans
SARAH = lambda a="idle", **k: C("sarah", a, **k)  # noqa: E731
BIG = lambda name: [{"name": name, "place": "big"}]  # noqa: E731
H6, H5, H3, H1, LA = ("ACCIDENT DANS 6 H", "ACCIDENT DANS 5 H", "ACCIDENT DANS 3 H", "ACCIDENT DANS 1 H", "KEVIN EST LÀ")

scenes = [
    ("Tu t'es endormi en 2026. Tu te réveilles le 14 juin 2007… dans la chambre de ton père.", [
        S("Tu t'es endormi", "bedroom", "medium", [ME("lie_awake")], fx=["exclamation"], camera="shake", tag=H6),
        S("le 14 juin 2007", "black", "wide", [], big="14 JUIN 2007", sfx=["tick"], tag=H6),
        S("dans la chambre de ton père", "bedroom", "wide", [ME("look_around", pos="center")], camera="zoom_out", tag=H6),
    ], ["2007", "ton père"]),
    ("La porte s'ouvre. Ton père. Dix-sept ans. « [G] T'es qui, toi ?! Dégage de ma chambre ! »", [
        S("La porte s'ouvre", "bedroom", "wide", [PAPA("walk", pos="left", move="enter_left"), ME("shock", pos="right")], focus=0, sfx=["door"], tag=H6),
        S("Dix-sept ans", "bedroom", "medium", [PAPA("angry", pos="center")], camera="zoom_in", tag=H6),
        S("Dégage de ma chambre", "bedroom", "wide", [PAPA("point", pos="left"), ME("shield", pos="right")], focus=0, camera="shake", tag=H6),
    ], ["ton père", "dix-sept ans"]),
    ("Cette date, tu la connais par cœur. Ce soir, la voiture de Kevin finit dans un poteau. Et ton père ne rejouera plus jamais au foot.", [
        S("Cette date", "bedroom", "insert", [], items=[{"name": "calendar", "place": "big", "label": "14 JUIN"}], camera="zoom_in", tag=H6),
        S("la voiture de Kevin", "city_night", "wide", [], items=[{"name": "car", "place": "ground"}], sfx=["impact"], camera="shake", mood="night", tag=H6),
        S("plus jamais au foot", "pitch", "wide", [PAPA("sad", pos="center")], items=[{"name": "football", "place": "ground"}], camera="zoom_in", mood="gloomy", tag=H6),
    ], ["par cœur", "poteau", "plus jamais"]),
    ("« Ce soir, tu montes pas dans la voiture de Kevin ! » Il éclate de rire. « [G] T'es complètement fou, toi. »", [
        S("tu montes pas", "bedroom", "medium", [ME("point", pos="center")], camera="zoom_in", tag=H5),
        S("Il éclate de rire", "bedroom", "wide", [PAPA("laugh", pos="left"), ME("sad", pos="right")], focus=0, tag=H5),
        S("complètement fou", "bedroom", "closeup", [PAPA("laugh")], tag=H5),
    ], ["voiture de Kevin", "fou"]),
    ("Alors tu lui dis ce que personne ne sait : sous son lit, il cache encore le dernier mot de sa mère.", [
        S("Alors tu lui dis", "bedroom", "medium", [ME("whisper", pos="right"), PAPA("idle", pos="left")], focus=1, tag=H5),
        S("le dernier mot de sa mère", "bedroom", "insert", [], items=BIG("mom_note"), camera="zoom_in", sfx=["rustle"], tag=H5),
        S("personne ne sait", "bedroom", "closeup", [PAPA("shock")], fx=["exclamation"], tag=H5),
    ], ["personne ne sait", "sa mère"]),
    ("« [G:peur] Comment tu sais ça ?! » Tu lui montres une photo : lui, à quarante ans. Et toi, dans ses bras.", [
        S("Comment tu sais ça", "bedroom", "wide", [PAPA("scared", pos="left"), ME("idle", pos="right")], focus=0, camera="zoom_in", tag=H3),
        S("Tu lui montres", "bedroom", "medium", [ME("phone", pos="center", holding="phone")], sfx=["notif"], tag=H3),
        S("lui, à quarante ans", "black", "insert", [], items=BIG("family_photo"), camera="zoom_in", tag=H3),
    ], ["photo", "quarante ans", "dans ses bras"]),
    ("« [G:brise] T'es… mon fils ? » Il te jure de rester ici ce soir. Tu as réussi.", [
        S("T'es mon fils", "bedroom", "closeup", [PAPA("cry")], mood="warm", tag=H3),
        S("Il te jure", "bedroom", "wide", [PAPA("hug", pos="left"), ME("hug", pos="right")], mood="warm", camera="zoom_in", tag=H3),
        S("Tu as réussi", "bedroom", "medium", [ME("celebrate", pos="center")], mood="warm", tag=H3),
    ], ["mon fils", "rester ici"]),
    ("Mais il sort un flyer de sa poche. La fête de ce soir. Et un prénom écrit au stylo : Sarah.", [
        S("il sort un flyer", "bedroom", "medium", [PAPA("give", pos="left", holding="party_flyer"), ME("idle", pos="right")], focus=0, tag=H1),
        S("La fête de ce soir", "bedroom", "insert", [], items=BIG("party_flyer"), camera="zoom_in", tag=H1),
        S("Sarah", "black", "wide", [], big="SARAH", sfx=["heartbeat"], tag=H1),
    ], ["flyer", "Sarah"]),
    ("Sarah. Ta mère. Ce soir-là, c'est elle qui a appelé les secours. C'est comme ça qu'ils se sont rencontrés.", [
        S("Ta mère", "bedroom", "closeup", [ME("shock")], fx=["exclamation"], tag=H1),
        S("appelé les secours", "city_night", "medium", [SARAH("phone", pos="center", holding="phone")], mood="night", camera="zoom_in", tag=H1),
        S("ils se sont rencontrés", "city_night", "wide", [SARAH("comfort", pos="right"), PAPA("tired", pos="left")], focus=1, mood="night", tag=H1),
    ], ["Ta mère", "rencontrés"]),
    ("Pas d'accident… pas de rencontre. Et pas de toi.", [
        S("Pas d'accident", "bedroom", "medium", [ME("scared", pos="center")], camera="zoom_in", mood="gloomy", tag=H1),
        S("Et pas de toi", "black", "wide", [], big="PAS DE TOI", sfx=["heartbeat"], tag=H1),
    ], ["pas de rencontre", "pas de toi"]),
    ("Dehors, un klaxon. C'est Kevin.", [
        S("Dehors, un klaxon", "city_night", "wide", [], items=[{"name": "car", "place": "ground"}], sfx=["horn"], mood="night", camera="pan_left", tag=LA),
        S("C'est Kevin", "bedroom", "wide", [PAPA("look_around", pos="left"), ME("scared", pos="right")], focus=1, mood="night", tag=LA),
    ], ["klaxon", "Kevin"]),
    ("Tu le laisses monter… ou tu effaces ta propre vie ? Dis-le en commentaire. Abonne-toi, la partie deux arrive.", [
        S("Tu le laisses monter", "bedroom", "medium", [ME("think", pos="center")], thought="?", camera="zoom_in", mood="night", tag=LA),
        S("ou tu effaces", "bedroom", "wide", [PAPA("idle", pos="left"), ME("tremble", pos="right")], focus=1, mood="night", tag=LA),
        S("Dis-le en commentaire", "bedroom", "closeup", [PAPA("think")], camera="zoom_in", mood="night", tag=LA),
        S("Abonne-toi", "city_night", "wide", [], items=[{"name": "car", "place": "ground"}], camera="zoom_out", mood="night", sfx=["horn"], tag=LA),
    ], ["monter", "ta propre vie", "partie deux"]),
]

question = "Et si tu te réveillais dans la chambre de ton père quand il avait 17 ans ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Tu te réveilles en 2007… ton père a 17 ans (Partie 1)",
    "youtube_description": "",
    "tags": ["et si", "voyage dans le temps", "père", "papa", "histoire", "émotion", "2007", "partie 1", "animation", "ifstorm"],
    "short_title": "Tu te réveilles en 2007… ton PÈRE a 17 ans 😳 (Partie 1) #Shorts",
    "thumbnail_text": "2007",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded 3D teenage bedroom in 2007, evening, no text.",
    "thumbnail_other_label": "PAPA",
    "thumbnail_shot": S("", "bedroom", "wide", [PAPA("angry", pos="left"), ME("shock", pos="right")]),
    "next_episode_teaser": "Kevin",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_pere17_1")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("sad_piano\n", encoding="utf-8")
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots, "
      f"{sum(len(n) for n, _, _ in scenes)} caractères")
