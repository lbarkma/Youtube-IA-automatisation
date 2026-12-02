"""Short 3D « Le patron tyran », PARTIE 1 (histoire validée par Bryan le 02/12 à 22h36).
Tu meurs et tu te réveilles dans le corps de Marc Delorme, le patron qui a viré 40 personnes par mail à 5 jours de Noël.
Julien (14 ans de maison, 2 filles) sera expulsé le 24 décembre à midi : compte à rebours à l'écran dès qu'on l'apprend.
Règles de Bryan appliquées : 1re phrase = « tu es mort… réveillé dans le corps d'un autre » ; action dès l'image 1 ;
enjeu visible en permanence (étiquette en haut) ; chaque phrase illustrée ; voix adaptée et émotion par réplique ;
bruitages = vrais sons (moniteur cardiaque, vibreur, course dans l'escalier, porte) ; fin en suspense + question.
Héros = ceo (Marc), assistante = assistant (Nadia), employé viré = laid_off (Julien), sa fille = lina ([F])."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.models import VideoScript  # noqa: E402


def C(role, action="idle", **k):
    return {"role": role, "action": action, **k}


def S(says, bg, framing="wide", chars=(), **k):
    return {"says": says, "bg": bg, "framing": framing, "chars": list(chars), **k}


ME = lambda a="idle", **k: C("ceo", a, **k)  # noqa: E731        toi (dans le corps de Marc Delorme)
NADIA = lambda a="idle", **k: C("assistant", a, **k)  # noqa: E731
JUL = lambda a="idle", **k: C("laid_off", a, **k)  # noqa: E731
LINA = lambda a="idle", **k: C("lina", a, **k)  # noqa: E731
BIG = lambda name: [{"name": name, "place": "big"}]  # noqa: E731
# enjeu visible en permanence : d'abord Noël qui approche, puis le compte à rebours de l'expulsion
NOEL, EXP71, EXP70 = "NOËL DANS 5 JOURS", "EXPULSION DANS 71 H", "EXPULSION DANS 70 H"

scenes = [
    ("Tu es mort cette nuit.", [
        S("Tu es mort", "black", "insert", [], items=BIG("heart_monitor"), camera="zoom_in", mood="lamp", tag=NOEL),
    ], ["mort"]),
    ("Et tu t'es réveillé dans le corps d'un autre.", [
        S("Et tu t'es réveillé", "penthouse", "medium", [ME("lie_awake")], fx=["exclamation"], camera="shake", tag=NOEL),
        S("dans le corps d'un autre", "penthouse", "medium", [ME("shock", pos="center")], tag=NOEL),
    ], ["réveillé", "un autre"]),
    ("Marc Delorme. Le patron le plus détesté de la ville.", [
        S("Marc Delorme", "penthouse", "insert", [], items=BIG("gold_watch"), camera="zoom_in", tag=NOEL),
        S("Le patron", "penthouse", "wide", [ME("look_around", pos="center")], camera="pan_left", tag=NOEL),
        S("le plus détesté", "penthouse", "closeup", [ME("idle")], fx=["exclamation"], tag=NOEL),
    ], ["Marc Delorme", "détesté"]),
    ("Sur ton téléphone : quarante-sept messages. « Ordure. » Et lui a répondu : « Joyeux Noël à toi aussi. »", [
        S("Sur ton téléphone", "penthouse", "medium", [ME("phone", holding="phone_hate")], sfx=["vibrate"], tag=NOEL),
        S("quarante-sept messages", "penthouse", "insert", [], items=BIG("phone_hate"), camera="zoom_in", tag=NOEL),
        S("Ordure", "penthouse", "insert", [], items=BIG("phone_hate"), camera="zoom_in", tag=NOEL),
        S("Joyeux Noël", "penthouse", "closeup", [ME("facepalm")], tag=NOEL),
    ], ["quarante-sept", "Ordure", "Joyeux Noël"]),
    ("Hier soir, à vingt-trois heures, il a viré quarante personnes. Par mail. À cinq jours de Noël.", [
        S("Hier soir", "penthouse", "insert", [], items=BIG("laptop_mail"), camera="zoom_in", tag=NOEL),
        S("quarante personnes", "black", "wide", [], big="40 VIRÉS", tag=NOEL),
        S("Par mail", "penthouse", "insert", [], items=BIG("laptop_mail"), tag=NOEL),
        S("cinq jours de Noël", "cite", "wide", [], fx=["snow"], camera="tilt_up", tag=NOEL),
    ], ["quarante personnes", "Par mail"]),
    ("Au bureau : quarante postes vides, des cartons, des photos d'enfants oubliées.", [
        S("Au bureau", "open_office", "wide", [ME("walk", pos="center", move="enter_left")], tag=NOEL),
        S("quarante postes vides", "open_office", "wide", [], camera="pan_right", tag=NOEL),
        S("des photos d'enfants", "open_office", "insert", [], items=BIG("office_box"), camera="zoom_in", tag=NOEL),
    ], ["vides", "photos d'enfants"]),
    ("Seule ton assistante, Nadia, est restée. Elle ne te regarde même pas.", [
        S("Seule ton assistante", "open_office_nadia", "wide", [ME("idle", pos="left"), NADIA("angry", pos="right", facing="left")], focus=1, tag=NOEL),
        S("Elle ne te regarde", "open_office_nadia", "closeup", [NADIA("angry", facing="right")], tag=NOEL),
    ], ["Nadia", "même pas"]),
    ("Elle pose une lettre froissée : « [FA:froid] Celle-là, vous l'avez jetée sans la lire. »", [
        S("Elle pose", "open_office_nadia", "medium", [ME("shock", pos="left"), NADIA("give_cold", pos="right", holding="julien_letter")], focus=1, tag=NOEL),
        S("Celle-là", "open_office_nadia", "closeup", [NADIA("angry")], tag=NOEL),
    ], ["lettre froissée", "sans la lire"]),
    ("Julien. Quatorze ans dans l'entreprise. « [H:brise] Si je perds ce travail, on perd l'appartement. J'ai deux filles. »", [
        S("Julien", "open_office_nadia", "insert", [], items=BIG("julien_letter"), camera="zoom_in", tag=NOEL),
        S("Quatorze ans", "open_office_nadia", "insert", [], items=BIG("family_photo"), tag=NOEL),
        S("Si je perds", "open_office_nadia", "insert", [], items=BIG("julien_letter"), camera="zoom_in", tag=NOEL),
        S("deux filles", "open_office_nadia", "insert", [], items=BIG("family_photo"), camera="zoom_in", tag=NOEL),
    ], ["Quatorze ans", "deux filles"]),
    ("Agrafé derrière : un avis d'expulsion. Le vingt-quatre décembre, à midi.", [
        S("Agrafé derrière", "open_office_nadia", "insert", [], items=BIG("eviction_notice"), camera="zoom_in", tag=NOEL),
        S("Le vingt-quatre décembre", "black", "wide", [], big="24/12 · 12H", sfx=["tick"], tag=EXP71),
        S("à midi", "open_office_nadia", "closeup", [ME("shock")], fx=["exclamation"], camera="shake", tag=EXP71),
    ], ["avis d'expulsion", "à midi"]),
    ("Tu cours jusqu'à sa cité. L'ascenseur est en panne. Neuf étages.", [
        S("Tu cours", "cite", "wide", [ME("run", pos="center", move="enter_left")], fx=["snow"], tag=EXP71),
        S("L'ascenseur", "stairwell", "wide", [], camera="pan_left", tag=EXP71),
        S("Neuf étages", "stairwell_top", "medium", [ME("tired", pos="center")], fx=["sweat"], camera="zoom_out", tag=EXP71),
    ], ["cité", "Neuf étages"]),
    ("Une petite fille ouvre, un dessin de sapin à la main.", [
        S("Une petite fille", "landing", "wide", [LINA("idle", pos="center"), ME("tired", pos="right")], sfx=["door"], focus=0, tag=EXP71),
        S("un dessin de sapin", "landing", "insert", [], items=BIG("tree_drawing"), camera="zoom_in", tag=EXP71),
    ], ["petite fille", "dessin de sapin"]),
    ("Elle recule : « [F:peur] Papa… c'est le monsieur méchant de ton travail. »", [
        S("Elle recule", "landing", "medium", [LINA("cower", pos="center")], tag=EXP71),
        S("Papa", "landing", "closeup", [LINA("scared", pos="center")], camera="zoom_in", tag=EXP71),
    ], ["recule", "méchant"]),
    ("Derrière elle : des cartons de déménagement, et un sapin… sans aucun cadeau.", [
        S("Derrière elle", "flat_moving", "wide", [], camera="pan_left", tag=EXP71),
        S("un sapin", "flat_moving_tree", "insert", [], items=[{"name": "xmas_tree_bare", "place": "ground"}], camera="zoom_out", tag=EXP71),
    ], ["cartons", "aucun cadeau"]),
    ("Julien arrive : « [H:brise] Vous êtes venu voir ce que vous avez fait ? »", [
        S("Julien arrive", "landing", "wide", [JUL("walk", pos="center"), LINA("cower", pos="left"), ME("idle", pos="right")], focus=0, tag=EXP71),
        S("Vous êtes venu", "landing", "closeup", [JUL("cry", pos="center")], tag=EXP71),
        S("ce que vous avez fait", "landing", "medium", [LINA("cower", pos="left"), JUL("cry", pos="center")], focus=1, camera="zoom_in", tag=EXP71),
    ], ["Julien", "ce que vous avez fait"]),
    ("Toi : « Je viens te rendre ton poste. »", [
        S("Je viens", "landing", "medium", [JUL("sad", pos="center"), ME("talk", pos="right")], focus=1, tag=EXP71),
    ], ["ton poste"]),
    ("« [H:amer] Et les trente-neuf autres ? »", [
        S("Et les", "landing", "closeup", [JUL("angry", pos="center")], tag=EXP71),
        S("trente-neuf", "black", "wide", [], big="+39", tag=EXP71),
    ], ["trente-neuf autres"]),
    ("Ton téléphone vibre. Le conseil d'administration : « Si tu réembauches un seul employé, on te vire… et on ferme l'usine. »", [
        S("Ton téléphone vibre", "landing", "medium", [ME("phone", pos="right", holding="phone_board")], sfx=["vibrate"], tag=EXP70),
        S("Le conseil", "landing", "insert", [], items=BIG("phone_board"), camera="zoom_in", tag=EXP70),
        S("on te vire", "landing", "closeup", [ME("shock", pos="right")], fx=["exclamation"], camera="shake", tag=EXP70),
        S("on ferme l'usine", "black", "wide", [], big="USINE FERMÉE", tag=EXP70),
    ], ["un seul employé", "ferme l'usine"]),
    ("Sauver Julien… ou risquer tout pour les quarante ? Et vous, vous feriez quoi ?", [
        S("Sauver Julien", "landing", "wide", [LINA("sad", pos="left"), JUL("sad", pos="center"), ME("think", pos="right")], focus=2, thought="?", tag=EXP70),
        S("ou risquer tout", "landing", "closeup", [LINA("sad", pos="center")], camera="zoom_in", tag=EXP70),
        S("Et vous", "landing", "medium", [ME("think", pos="center")], thought="?", camera="zoom_in", tag=EXP70),
    ], ["Sauver Julien", "les quarante"]),
]

question = "Et si tu te réveillais dans le corps du patron le plus détesté ?"
script = {
    "question": question,
    "scenes": [],
    "short_scenes": [{"narration": n, "shots": sh, "keywords": kw} for n, sh, kw in scenes],
    "youtube_title": "Tu te réveilles dans le corps du patron le plus détesté (partie 1)",
    "youtube_description": "",
    "tags": ["et si", "réincarnation", "deuxième chance", "histoire", "émotion", "noël", "patron", "partie 1", "animation 3D", "ifstorm"],
    "short_title": "Il a viré 40 personnes avant Noël… et tu es dans son corps 😨 (Partie 1) #Shorts",
    "thumbnail_text": "40 VIRÉS",
    "thumbnail_thoughts": ["?!"],
    "thumbnail_prompt": "Toon-shaded 3D empty open-space office with cardboard boxes, no text.",
    "thumbnail_other_label": "JULIEN",
    "thumbnail_shot": S("", "open_office", "wide", [ME("shock", pos="center")]),
    "next_episode_teaser": "Julien",
}
VideoScript.model_validate(script)
out = Path(sys.argv[1] if len(sys.argv) > 1 else "output/short3d_patron_1")
out.mkdir(parents=True, exist_ok=True)
(out / "music_style.txt").write_text("sad_piano\n", encoding="utf-8")   # même piano triste que « Le monstre »
(out / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
words = sum(len(n.split()) for n, _, _ in scenes)
print(f"{out}/script.json : {len(scenes)} scènes, {sum(len(s) for _, s, _ in scenes)} plans, {words} mots, "
      f"{sum(len(n) for n, _, _ in scenes)} caractères")
