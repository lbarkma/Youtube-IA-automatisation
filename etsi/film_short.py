"""Shorts Ifstorm sur le MOTEUR DES LONGUES (« film », style TOI) — décision de Bryan du 14/12/2026.

Bryan (14/12) : « utilise notre moteur vidéo longue pour créer les Shorts aussi […] il faut quand même garder en tête
que c'est un Short » et « prendre des concepts de vidéos longues à succès (MrCoolBoy, TOI) et en faire un Short ».

Chaîne : question (data/idees-film.txt en priorité) → Claude écrit un script DIALOGUÉ (FilmShort) → script au format
etsi.anim3d.longue_auto (format "short") → voix ElevenLabs + mise en scène automatique + son → SPEC 9:16 → rendu.
"""

from __future__ import annotations

import re

import json
import os
from pathlib import Path

from pydantic import BaseModel, Field

from .anim3d.longue_auto import SPOKEN_OBJECTS
from .config import Config
from .llm import ask_structured
from .utils import log, run

ACTIONS = ["talk", "think", "shock", "laugh", "nervous", "angry", "sad", "cry", "scared", "panic", "point", "wave",
           "celebrate", "facepalm", "shrug", "phone", "read", "clap", "tremble", "cower",
           # 15/12 : actions que la voix raconte souvent (manger, boire, courir…) et que le moteur sait jouer (chars2d)
           "eat", "devour", "drink", "fan", "hand_mouth", "run", "fall", "jump", "dance", "hug", "write", "type", "sleep",
           "shiver", "cook", "guitar", "piano", "hands_up", "push", "show_obj", "look_around", "whisper", "surprised", "cheer",
           "scratch_head", "sulk", "thumbs_up", "raise_hand", "hand_out"]
FACES = ["neutral", "smile", "grin", "laugh", "shock", "scared", "nervous", "angry", "stern", "sad", "cry", "think",
         "smug", "calm", "content", "sly", "relief", "tired", "shy", "love", "embarrassed"]
SETS_HELP = {
    "classroom_real": "salle de classe pleine (places assises: left, center, right, far_left, far_right ; debout: board)",
    "hallway_real": "couloir à casiers (hall_a, hall_b, locker, door)",
    "schoolyard_real": "cour (yard_a, yard_b, yard_c, bench)",
    "cafeteria_real": "cantine (caf_a, caf_b, caf_c, caf_d, counter)",
    "teen_bedroom_real": "chambre (room_mid, bed, desk_chair, door_room, window)",
    "kitchen_real": "cuisine familiale (a, b, c, table, stove, door_k)",
    "bus_real": "intérieur de bus (aisle_b, seat_l, seat_r, a, b)",
    "park_real": "parc de jour (a, b, c, bench_p, slide)",
    "bakery_real": "boulangerie (a, b, counter_b)",
    "crepe_real": "crêperie (a, b, c, counter, table)",
    "amphi_real": "amphi de fac (a, b, c, d, board)",
    "station_real": "gare avec piano (a, b, piano, bench_s)",
    "pool_real": "piscine couverte (pool_edge, pool_bench, pool_a, pool_b)",
    "stadium_real": "terrain de basket en plein air (a, b, c, hoop, bench)",
    "gym_real": "gymnase (a, b, c, court, stand)",
    "tv_stage_real": "plateau télé (host, jury, center, a, b)",
}
# 15/12 : seuls ces objets existent dans la bibliothèque du moteur (dessinés dans la main / gros plan). Un objet hors liste
# (« un piment », Short du 15/12 18h) n'apparaît jamais à l'image → l'histoire doit en prendre un de la liste.
SHOW_OBJECTS = sorted({prop for _, prop in SPOKEN_OBJECTS} | {"phone", "coin"})
LANGS = "es (espagnol), it (italien), de (allemand), en (anglais), ja (japonais), ru (russe), zh (chinois), ko (coréen), pt (portugais), ar (arabe)"


class FilmLine(BaseModel):
    who: str = Field(description="narr (narrateur, voix off qui parle à « tu ») ou un rôle du casting (hero = toi)")
    text: str = Field(description="Ce qui est dit (court : 4 à 16 mots). Balise d'émotion v4 en anglais au début possible : [whispers], [laughs], [shocked], [nervous], [sly]")
    on: str = Field(description="Pour narr : le rôle que l'image montre pendant la phrase (souvent hero). Sinon vide")
    to: str = Field(description="À qui la réplique s'adresse (rôle) ou vide")
    do: str = Field(description="Action : " + ", ".join(ACTIONS) + ", ou walk_to:<rôle ou place>, give:<objet>")
    expr: str = Field(description="Visage de celui qu'on montre : " + ", ".join(FACES))
    react: str = Field(description="Visage de celui qui écoute (même liste) ou vide")
    keys: list[str] = Field(description="0 à 2 mots de la phrase à mettre en JAUNE dans les sous-titres")
    show: str = Field(description="Objet montré en gros plan dans la main, UNIQUEMENT parmi : " + ", ".join(SHOW_OBJECTS) + " ; sinon vide")
    translate_lang: str = Field(description="Si la réplique est dite dans une langue étrangère : code langue (" + LANGS + "), sinon vide")
    translate_fr: str = Field(description="Si langue étrangère : la traduction française affichée dans la bulle, sinon vide")
    label_role: str = Field(description="Si la phrase parle de quelque chose d'ÉCRIT ou VISIBLE sur une personne (secret, pensée, chiffre, "
                                        "compte à rebours…) : le rôle qui le porte (présent dans la scène), sinon vide")
    label_text: str = Field(description="Le texte affiché à l'image au-dessus de ce rôle, 2 à 4 mots, 22 caractères max (ex. « A triché au bac »), sinon vide")


class FilmScene(BaseModel):
    set: str = Field(description="Décor : " + ", ".join(SETS_HELP))
    cast: list[str] = Field(description="Placement de chaque rôle présent, « rôle=place » (ex. « hero=a », « sofia=b »)")
    lines: list[FilmLine]


class FilmRole(BaseModel):
    role: str = Field(description="Identifiant court en minuscules (hero, sofia, theo, prof, maman…)")
    girl: bool
    adult: bool = Field(description="true pour un parent, un prof, un patron (plus grand)")
    top: str = Field(description="hoodie, cardigan, shirt, jacket ou dress")
    color: str = Field(description="Couleur du haut en hexadécimal (#rrggbb), bien distincte des autres")
    hair: str = Field(description="short, spiky, long, bob, bun, ponytail, pigtails ou bald")
    hair_color: str = Field(description="Couleur des cheveux (#rrggbb)")
    voice: str = Field(description="F (fille/jeune femme), FA (femme adulte), G (garçon/jeune homme), H (homme adulte), V (vieil homme)")


class FilmShort(BaseModel):
    question: str
    short_title: str = Field(description="Titre YouTube du Short (< 70 caractères) = la question « Et si tu … ? » de la 1re réplique, "
                             "mot clé en MAJUSCULES, 1 emoji à la fin, sans #Shorts")
    tags: list[str]
    vote: str = Field(description="Le dilemme A ou B posé à la fin, entre DEUX PERSONNES qu'on aime, en une phrase "
                      "(« A : tu vas au café avec Léa / B : tu rattrapes Théo »). Jamais garder ou non le pouvoir.")
    roles: list[FilmRole] = Field(description="Tous les personnages SAUF hero (déjà défini : toi, sweat bleu)")
    scenes: list[FilmScene] = Field(description="1 à 3 scènes (lieux)")


SYSTEM = """Tu écris des Shorts YouTube français de 30 à 40 secondes pour la chaîne Ifstorm, animés par notre moteur
« style TOI » : personnages dessinés à tête ronde blanche dans de vrais décors 3D, voix ElevenLabs, sous-titres mot à mot.
Le spectateur est « tu » (le héros, rôle hero). Le narrateur (who = narr) lui parle à la 2e personne.

RÈGLES DES 20 000 VUES (Bryan, obligatoires) :
1. Une idée en une phrase, sur « toi » : un pouvoir rêvé, compréhensible sans contexte. Le pouvoir est de préférence un
   CHIFFRE ou un MOT visible au-dessus des personnes (note /10, jauge, compteur, mot) qui CHANGE EN DIRECT (2 → 7, 10 → 0)
   au fil des répliques (label_text mis à jour sur le même perso) : il se lit sans le son, sur tout le monde.
   Pour un chiffre, label_text = la VALEUR SEULE (« 2/10 », « 75 % », « 3 ») : le moteur l'affiche en grand panneau
   coloré au-dessus de la tête, fait défiler le chiffre quand il change (10/10 → 0/10) et note aussi toute la foule.
2. 1re réplique (17/12, stats Studio) = la QUESTION du concept dite par le narrateur (who = narr) :
   « Et si tu … ? » en 12 mots max, mot clé en MAJUSCULES. on = la PERSONNE VISÉE (ta crush, pas hero) et son
   étiquette (label_role = cette personne, label_text = son chiffre) : la 1re image est SON visage avec le chiffre
   au-dessus (21/12 : « la NOTE » ouvre sur le visage de Léa avec « 2/10 » dès l'image 1 → 75,7 % ont continué ;
   « combien de FOIS » ouvrait sur le héros seul, sans chiffre pendant 2,5 s → 56 %). Nos 5 Shorts à 10-32 k vues ouvraient tous ainsi (75-78 % « ont continué ») ;
   ceux qui ouvraient au milieu d'un dialogue (« Madame, j'ai volé… ») plafonnent à 1-2 k (62-69 % « ont continué »).
3. 2e réplique (avant 4 s) : le pouvoir EN ACTION sur cette autre personne (sa pensée, son secret, sa réaction), choc ou
   gêne immédiat. Jamais de réveil, de plan vide ou d'heure seule.
4. Ça monte toutes les ~10 s : 3 situations de plus en plus fortes, chacune avec une personne qui RÉAGIT (gêne, choc, rire).
5. Trois personnages que tout le monde connaît : TA CRUSH, TON MEILLEUR AMI, un adulte (prof, parent, patron).
6. RETOURNEMENT SOCIAL dans les 10 dernières secondes (20/12, « la NOTE » : 40,5 k vues, 136 commentaires, +159 abonnés) :
   ce que le pouvoir t'a fait gagner BLESSE quelqu'un que tu aimes (ton meilleur ami l'aimait aussi : sa note passe de
   10 à 0 parce que TU as dit oui à ta crush). La victoire se paie, le spectateur se sent coupable et veut trancher.
7. Dernière réplique (narr, on = hero) : un DILEMME A/B entre DEUX PERSONNES qu'on aime (ta crush ou ton meilleur ami,
   ta famille ou ta crush, toi ou ton ami), sans bonne réponse, + « Dis-le en commentaire. » JAMAIS « tu gardes le
   pouvoir ou pas », « tout lire ou rien », « une grosse chance ou une petite » : ces fins sans personne à choisir font
   2 à 14 commentaires (« MENSONGES » : 78,7 % ont continué mais 8,5 k vues, 2 commentaires).
8. Humour et gêne d'abord, ton léger. Pas de mort, pas d'accident, pas de petite sœur en danger.
9. Personnages de 18 ans et plus (étudiants, coloc, premier job) ou famille ; rien de séduisant ni d'explicite.
10. CE QUE DIT LA VOIX SE VOIT (Bryan, 14/12 : « les images ne suivent pas la voix ») :
   - tout ce que la voix dit lire, voir écrit, voir au-dessus de quelqu'un (secret, pensée, chiffre) est AFFICHÉ :
     label_role + label_text sur la réplique où on le découvre (le texte affiché = ce que dit la voix, en court) ;
   - un objet nommé est montré (show) ou tenu ; une action dite (manger, tomber, brûler, courir) est jouée (do) ;
   - le lieu nommé est le décor de la scène ; le narrateur ne décrit jamais une chose absente de l'image ;
   - seuls les objets de la liste « show » existent : si l'histoire parle d'un autre objet ou aliment, CHANGE-LE pour un
     objet de la liste (jamais un objet qu'on ne verra pas) ;
   - une sensation physique (douleur, pincement, brûlure, faim) se voit : la réplique montre (on) celui qui la CAUSE en
     train d'agir (do), puis celui qui la RESSENT qui réagit (do + expr) ; celui qui agit est bien celui qu'on montre.
11. LE POUVOIR SE VOIT DANS L'IMAGE (16/12, Short « respirer sous l'eau » bloqué : on voyait le héros debout et SEC au
   bord du bassin pendant « vingt minutes sous l'eau ! ») : le moteur ne montre que des persos debout, assis ou qui marchent
   dans un décor, des objets dans la main, des étiquettes, des bulles, des effets (hearts, stars, money, confetti, rain).
   Il ne sait PAS montrer : sous l'eau, voler, rapetisser/grandir, se transformer, devenir invisible, se téléporter,
   un fil/rayon entre deux personnes. Si le concept en a besoin, écris les scènes où la PREUVE du pouvoir se voit
   (étiquette sur un perso, chrono ou photo tenus par un témoin choqué, objet), jamais une réplique qui décrit l'impossible
   en train d'arriver devant nous.

FORMAT : 10 à 14 répliques en tout, 80 à 110 mots prononcés. Les persos PARLENT (au moins la moitié des répliques
sont des dialogues, pas du narrateur). Répliques courtes (4 à 16 mots). Chaque réplique de narr a un « on ».
Une réplique dite dans une autre langue : text dans cette langue, translate_lang + translate_fr remplis (une bulle
de traduction s'affiche). Les rôles d'une scène sont tous placés dans cast. Utilise seulement les places listées.
Ne recopie jamais le texte d'une vidéo existante : reprends le concept, écris des scènes à nous."""


def write_film_short(cfg: Config, question: str) -> FilmShort:
    sets = "\n".join(f"- {k} : {v}" for k, v in SETS_HELP.items())
    prompt = (f"Concept (déjà un succès en vidéo longue chez TOI / MrCoolBoy) : {question}\n\n"
              f"Écris le Short. Décors disponibles et leurs places :\n{sets}\n\n"
              "Vérifie avant de répondre : 1re réplique = narr « Et si tu … ? » filmée sur la personne visée (on = elle) avec son chiffre (label) ; "
              "2e réplique = le pouvoir en action ; retournement où quelqu'un que tu aimes paie le prix ; "
              "fin = dilemme A/B entre deux PERSONNES (jamais garder ou non le pouvoir) ; "
              "chaque perso a une raison crédible d'agir ; 30-40 s.")
    fs = ask_structured(cfg, SYSTEM, prompt, FilmShort)
    for _ in range(2):   # 14-15/12 : tout ce que dit la voix doit être à l'image, sinon le script est réécrit
        bad = unseen_lines(fs) + invalid_lines(fs) + power_vote(fs) + static_score(fs)
        if not bad:
            bad = review_visible(cfg, fs)
        if not bad:
            break
        log.warning("Short film : %d réplique(s) dont l'image ne suit pas la voix, réécriture : %s", len(bad), bad)
        fs = ask_structured(cfg, SYSTEM, prompt + "\n\nATTENTION, version précédente REFUSÉE car l'image ne montrerait pas ce que "
                            "dit la voix (règle 10) ou que la fin n'est pas un dilemme entre deux personnes (règle 7). Problèmes : " + " | ".join(bad), FilmShort)
    fs.question = question
    _force_question_hook(fs)
    _hook_on_target(fs)
    return fs


def _hook_on_target(fs: FilmShort) -> None:
    """21/12 (Short « combien de FOIS » : 56 % ont continué contre 75,7 % pour « la NOTE ») : la 1re image doit montrer
    le pouvoir. La 1re réplique filme donc la personne visée avec son étiquette (chiffre) dès l'image 1, jamais le héros
    seul. On prend la 1re étiquette d'un perso de la 1re scène."""
    if not fs.scenes or not fs.scenes[0].lines:
        return
    first = fs.scenes[0].lines[0]
    cast0 = {c.partition("=")[0].strip() for c in fs.scenes[0].cast}
    lab = next((ln for ln in fs.scenes[0].lines if ln.label_text.strip() and ln.label_role and ln.label_role != "hero"
                and ln.label_role in cast0), None)
    if lab is None:
        return
    if first.on in ("", "hero") or not first.label_text.strip():
        fs.scenes[0].lines[0] = first.model_copy(update={"on": (first.label_role if first.label_role in cast0 and first.label_role != "hero" else lab.label_role) if first.on in ("", "hero") else first.on,
                                                          "label_role": first.label_role or lab.label_role,
                                                          "label_text": first.label_text or lab.label_text})


def _force_question_hook(fs: FilmShort) -> None:
    """17/12 (Bryan : « nos Shorts restent bloqués à 1-2 k ») : les Shorts qui percent ouvrent sur la question
    « Et si tu … ? » dite par le narrateur et ont un titre « Et si … ? ». Garde-fou si Claude ne l'a pas fait."""
    import re

    q = fs.question.strip()
    if not q.lower().startswith("et si"):
        return
    first = fs.scenes[0].lines[0] if fs.scenes and fs.scenes[0].lines else None
    if first is not None and not first.text.strip().lower().startswith("et si"):
        lab = next((ln for sc in fs.scenes for ln in sc.lines if ln.label_text.strip()), None)
        cast0 = {c.partition("=")[0].strip() for c in fs.scenes[0].cast}
        on = lab.label_role if lab and lab.label_role in cast0 else "hero"   # on voit la personne visée par le pouvoir
        hook = first.model_copy(update={"who": "narr", "text": q, "on": on, "to": "", "do": "", "expr": "",
                                        "react": "", "show": "", "keys": [], "translate_lang": "", "translate_fr": "",
                                        "label_role": lab.label_role if lab else "", "label_text": lab.label_text if lab else ""})
        fs.scenes[0].lines.insert(0, hook)
    if not fs.short_title.strip().lower().startswith("et si"):
        emo = re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", fs.short_title)
        fs.short_title = (q + (" " + emo[-1] if emo else ""))[:95]


POWER_VOTE = ("pouvoir", "garder", "garde ", "rien du tout", "rien lire", "ne rien", "toute ta vie", "petite chance",
              "grosse chance", "jamais mentir", "perdre ton", "rester normal", "redevenir")


def static_score(fs: FilmShort) -> list[str]:
    """21/12 (« la NOTE ») : un pouvoir chiffré doit CHANGER en direct sur au moins une personne (Théo 10 → 0)."""
    vals: dict[str, set[str]] = {}
    for sc in fs.scenes:
        for ln in sc.lines:
            if ln.label_role and SCORE_RE.match(ln.label_text or ""):
                vals.setdefault(ln.label_role, set()).add(ln.label_text.strip())
    if vals and max(len(v) for v in vals.values()) < 2:
        return ["le chiffre au-dessus des têtes ne change jamais : fais-le monter ou chuter en direct sur un proche "
                "(même label_role, nouvelle valeur) au moment du retournement (règle 1 et 6)"]
    return []


def power_vote(fs: FilmShort) -> list[str]:
    """20/12 (« la NOTE » 136 commentaires vs « MENSONGES » 2) : la fin doit opposer deux PERSONNES, jamais
    « garder le pouvoir ou pas ». Renvoie le vote s'il a la forme refusée."""
    v = fs.vote.lower()
    if any(w in v for w in POWER_VOTE):
        return [f"fin A/B refusée (règle 7, doit opposer deux personnes) : {fs.vote}"]
    return []


SEEN_WORDS = ("tu lis", "lis :", "c'est écrit", "est écrit", "écrit :", "au-dessus", "clignote", "s'affiche", "affiché", "tu vois écrit")


def unseen_lines(fs: FilmShort) -> list[str]:
    """Répliques qui annoncent un texte visible (« au-dessus de ton prof, tu lis… ») sans étiquette à l'image."""
    bad = []
    for sc in fs.scenes:
        cast = {c.partition("=")[0].strip() for c in sc.cast}
        for i, ln in enumerate(sc.lines):
            t = ln.text.lower()
            if not any(w in t for w in SEEN_WORDS):
                continue
            near = sc.lines[max(0, i - 1): i + 2]
            if not any(x.label_text.strip() and x.label_role in cast for x in near):
                bad.append(ln.text)
    return bad


def invalid_lines(fs: FilmShort) -> list[str]:
    """Champs que le moteur ne sait pas montrer : objet hors bibliothèque, action inconnue, étiquette trop longue."""
    bad = []
    for sc in fs.scenes:
        for ln in sc.lines:
            if ln.show.strip() and ln.show.strip() not in SHOW_OBJECTS:
                bad.append(f"« {ln.text} » : objet show « {ln.show} » inexistant (choisis dans la liste ou change l'objet de l'histoire)")
            d = ln.do.strip()
            if d.startswith("give:") and d[5:] not in SHOW_OBJECTS:
                bad.append(f"« {ln.text} » : give:{d[5:]} inexistant")
            elif d and not d.startswith(("walk_to:", "give:")) and d not in ACTIONS:
                bad.append(f"« {ln.text} » : action « {d} » inconnue")
            if len(ln.label_text.strip()) > 26:
                bad.append(f"« {ln.text} » : label_text trop long (22 caractères max)")
    return bad


class VisibleReview(BaseModel):
    problems: list[str] = Field(description="Une entrée par réplique dont l'image ne montrera PAS ce que dit la voix : "
                                            "« texte de la réplique » : ce qui manque. Liste vide si tout se voit.")


REVIEW = """Tu es le monteur d'un Short dessiné. Le moteur montre UNIQUEMENT : le décor de la scène, le perso « on » (ou
celui qui parle), son action « do », son visage « expr », la réaction « react » de celui à qui il parle, l'objet « show »
en gros plan dans sa main, l'étiquette « label » au-dessus d'un perso, et la bulle de traduction. Rien d'autre.
Pour chaque réplique, vérifie que tout ce que la voix dit (objet, aliment, action, geste, sensation physique, lieu, chose
écrite ou visible) sera réellement à l'image grâce à ces champs, et que l'action est montrée sur LE BON perso (si la voix
dit « tu croques », c'est hero qui mange, pas un autre). Signale aussi une phrase absurde ou incompréhensible.
Signale toute réplique qui décrit une image que le moteur ne sait pas faire (être sous l'eau, voler, rapetisser, se
transformer, disparaître, un fil ou rayon entre deux personnes) : l'image montrerait un perso debout qui ne fait rien.
Sois strict mais concret : ne signale que ce qui manquerait vraiment à l'écran."""


def review_visible(cfg: Config, fs: FilmShort) -> list[str]:
    """Relecture par Claude : chaque réplique est-elle montrée par les champs que le moteur sait rendre ?"""
    rows = []
    for sc in fs.scenes:
        rows.append(f"## Scène {sc.set} (présents : {', '.join(sc.cast)})")
        for ln in sc.lines:
            f = {k: getattr(ln, k) for k in ("on", "to", "do", "expr", "react", "show", "label_role", "label_text") if getattr(ln, k)}
            rows.append(f"- {ln.who} : « {ln.text} » {json.dumps(f, ensure_ascii=False)}")
    try:
        return ask_structured(cfg, REVIEW, "\n".join(rows), VisibleReview).problems
    except Exception as e:   # la relecture ne doit jamais bloquer la production
        log.warning("Relecture « l'image suit la voix » impossible : %s", e)
        return []


HERO = {"top": "hoodie", "color": "#2f5fe0", "pants": "#2a2f45", "hair": "bald", "strings": "#7fd0ff"}


def to_longue_script(fs: FilmShort) -> dict:
    """FilmShort (sortie de Claude) → script etsi.anim3d.longue_auto au format "short"."""
    roles = {"hero": dict(HERO)}
    voices = {}
    for r in fs.roles:
        look = {"top": r.top, "color": r.color, "pants": "#3a3a4a", "hair": r.hair, "hairColor": r.hair_color}
        if r.girl:
            look["girl"] = True
        if r.adult:
            look["tall"] = 1.28
        if r.top == "dress":
            look["pants"] = r.color
        roles[r.role] = look
        voices[r.role] = r.voice if r.voice in ("F", "FA", "G", "H", "V") else ("F" if r.girl else "G")
    scenes = []
    for sc in fs.scenes:
        cast = {}
        for c in sc.cast:
            role, _, place = c.partition("=")
            if role.strip() in roles and place.strip():
                cast[role.strip()] = place.strip()
        lines = []
        for ln in sc.lines:
            who = ln.who if ln.who in roles or ln.who == "narr" else "narr"
            d = {"who": who, "text": ln.text}
            if who == "narr":
                d["on"] = ln.on if ln.on in cast else "hero" if "hero" in cast else next(iter(cast), "hero")
            for k in ("to", "do", "expr", "react", "show"):
                v = getattr(ln, k)
                if v and (k != "to" or v in cast):
                    d[k] = v
            if ln.keys:
                d["keys"] = ln.keys[:2]
            if ln.translate_lang and ln.translate_fr:
                import re

                d["translate"] = {"lang": ln.translate_lang, "vo": re.sub(r"^\s*\[[^\]]*\]\s*", "", ln.text), "vf": ln.translate_fr}
            if ln.label_text.strip() and ln.label_role in cast:   # 14/12 ce que la voix dit lire/voir s'affiche au-dessus du perso
                d["label"] = {"role": ln.label_role, "text": ln.label_text.strip()[:26], "icon": "eye", "at": 0.2}
            lines.append(d)
        for d in lines:   # un perso qui parle doit être dans le décor
            if d["who"] != "narr" and d["who"] not in cast:
                cast[d["who"]] = next((p for p in ("a", "b", "c", "d") if p not in cast.values()), "a")
        scenes.append({"set": sc.set, "cast": cast, "lines": lines})
    _label_from_first_image(scenes)
    crowd = crowd_scores(scenes)
    return {"format": "short", "title": fs.question,
            "spec": {"real": True, "exposure": 1.1, "extras_badges": crowd or False, **({"badge_icon": "score"} if crowd else {}), "skin": "beige",
                     "grade": {"tintH": [0.035, 0.015, -0.03], "sat": [1.0, 1.12, 1.04]}, "roles": roles},
            "voices": voices, "scenes": scenes}


SCORE_RE = re.compile(r"^\s*[+-]?\d+(?:[.,]\d+)?\s*(/\s*(\d+)|%)?\s*$")


def crowd_scores(scenes: list[dict]) -> list[str]:
    """21/12 (« la NOTE », 56 k vues) : quand le pouvoir est un CHIFFRE au-dessus des têtes, toute la foule en porte un
    (le couloir entier noté) : le pouvoir se lit sur tout le monde dès le plan large. Renvoie les valeurs des figurants."""
    for sc in scenes:
        for d in sc["lines"]:
            m = SCORE_RE.match(str((d.get("label") or {}).get("text", "")))
            if m:
                if m.group(2):
                    n = int(m.group(2))
                    return [f"{max(0, min(n, round(n * f)))}/{n}" for f in (0.4, 0.7, 0.2, 0.8, 0.5, 0.3, 0.6, 0.9)]
                if m.group(1) and "%" in m.group(1):
                    return [f"{v} %" for v in (35, 72, 18, 84, 51, 27, 63, 91)]
                return [str(v) for v in (4, 7, 2, 8, 5, 3, 6, 9)]
    return []


def _label_from_first_image(scenes: list[dict]) -> None:
    """17/12 règle 2 (choc dès la 1re seconde) : l'étiquette du pouvoir apparaissait au moment où la voix en parle
    (~7 s dans « ta pire ennemie ne peut plus te mentir »), donc le test des 3 s sans le son ne montrait pas le pouvoir.
    La 1re étiquette du Short est avancée à la 1re réplique où son perso est dans le décor (elle reste ensuite affichée)."""
    first = None
    for si, sc in enumerate(scenes):
        for li, d in enumerate(sc["lines"]):
            if "label" in d:
                first = (si, li, d["label"])
                break
        if first:
            break
    if not first:
        return
    si0, li0, lab = first
    for si, sc in enumerate(scenes):
        if lab["role"] not in sc["cast"]:
            continue
        d = sc["lines"][0] if sc["lines"] else None
        if d is None or (si, 0) >= (si0, li0):
            return
        if "label" not in d:
            d["label"] = dict(lab, at=0.0)
            del scenes[si0]["lines"][li0]["label"]
        return


def film_video_script(question: str, short_title: str, tags: list[str], vote: str):
    """Fiche VideoScript minimale (titres, tags, vote) pour le reste du pipeline (métadonnées, historique)."""
    from .models import AnimShot, VideoScript

    desc = f"{vote}\nDis-le en commentaire et abonne-toi pour la suite !\n\n#histoire #animation #pov"
    return VideoScript(question=question, scenes=[], short_scenes=[], youtube_title=short_title, youtube_description=desc,
                       tags=list(tags)[:12], short_title=short_title, thumbnail_text="", thumbnail_shot=AnimShot(bg="plain"),
                       next_episode_teaser="")


def render_film_short(cfg: Config, script: dict, out: Path, work: Path, fps: int = 30, dry_run: bool = False) -> dict:
    """Voix + mise en scène + son (longue_auto), puis rendu 9:16 et mixage. Étape « prepare » : s'arrête au SPEC
    (work/short_anim.spec.json), rendu fait en tranches par le workflow, puis reprise ici (rien n'est repayé)."""
    from .anim import render_spec
    from .anim3d.longue_auto import build

    fdir = work / "film"
    fdir.mkdir(parents=True, exist_ok=True)
    spec_path = fdir / "spec.json"
    if spec_path.exists() and (fdir / "audio.m4a").exists():
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
    else:
        spec = build(script, fdir, dry_run=dry_run)
    os.environ.setdefault("RENDER3D_SCALE", "1")  # Short film : pleine définition
    silent = render_spec(spec, work / "short_anim.mp4", fps=fps)
    total = float(spec["duration"])
    if os.environ.get("ETSI_STAGE") == "prepare":
        return {"path": None, "duration": total, "scene_starts": [0.0]}
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", fdir / "audio.m4a", "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-t", f"{total:.3f}", "-movflags", "+faststart", out])
    log.info("Short film prêt : %s (%.1f s)", out, total)
    return {"path": str(Path(out).resolve()), "duration": total, "scene_starts": [0.0]}
