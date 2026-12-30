"""15/12 CONTRÔLE DE COHÉRENCE d'un script de longue, AVANT les voix et le rendu.

Retour de Bryan (test « talent », 2 scènes) : « je dis Recommandé, signez ici toutes les 2 min » arrivait sans que l'on ait vu
le facteur (la scène qui l'amenait avait été coupée), et la mise en scène faisait serrer la main de Mamie (ce qui, dans
l'histoire, remplace le talent). Règle générale : un spectateur qui découvre la vidéo sans contexte doit comprendre CHAQUE
phrase. Toute réplique qui parle d'un objet, d'une personne, d'une manie, d'un événement ou d'un lieu doit l'avoir montré ou
dit AVANT ; chaque réplique découle de la précédente ; rien ne contredit les règles de l'histoire ; la mise en scène (do, show)
n'ajoute aucun événement que le texte ne dit pas.

Deux niveaux :
- controle_local(script) : vérifications sans IA (perso qui parle absent de la scène, geste à deux avec un absent,
  geste qui a un effet dans l'histoire alors que le texte n'en parle pas).
- controle_ecriture(script) : phrases reliées, une image par réplique, chaque scène provoquée par une autre (27/12).
  Champs attendus dans une longue : « voir » sur chaque réplique (ce qu'on voit), « lien » sur chaque scène sauf la 1re (sa cause) ;
- controle_retention(script) : rythme mesurable (17/12) : ouverture sur le pouvoir en action ;
  aucune scène de plus de 45 s dans les 2:30 premières.
- controle(script) : Claude relit tout le script comme un spectateur et liste les vrais problèmes (avec une correction).
longue_auto refuse de lancer les voix tant qu'il reste un problème (script "coherence": false pour forcer).

    python -m etsi.anim3d.coherence script.json        # affiche les problèmes, code 1 s'il y en a
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from pydantic import BaseModel


class Probleme(BaseModel):
    scene: int        # numéro de la scène (0 = première)
    ligne: int        # numéro de la réplique dans la scène
    texte: str        # la réplique en cause (copiée)
    probleme: str     # ce qu'un spectateur ne comprendrait pas, en une phrase
    correction: str   # la correction proposée (réplique à ajouter avant, à déplacer ou à réécrire)


class Rapport(BaseModel):
    problemes: list[Probleme]


SYSTEM = """Tu es un spectateur exigeant qui découvre une vidéo YouTube française (dessin animé, voix off en « tu ») SANS AUCUN
contexte : tu ne connais que ce que le script a déjà dit ou montré. Tu relis le script réplique par réplique, dans l'ordre.
Pour chaque réplique, vérifie :
1. AMENÉ AVANT : tout ce qu'elle mentionne (objet, personne, manie, phrase répétée, événement, lieu, règle, chiffre) a déjà été
   montré ou dit plus tôt dans CE script. « Je dis X toutes les deux minutes » sans avoir vu d'où vient X = problème.
2. ENCHAÎNEMENT : elle répond ou découle de ce qui précède ; une question reçoit une réponse ; on ne réagit pas à une chose avant
   qu'elle arrive (« Qu'est-ce que tu fais à mon poste ? » avant de voir le héros à ce poste = problème).
3. RÈGLES DE L'HISTOIRE : rien ne contredit une règle énoncée ou ce qui s'est passé (ex. un pouvoir qui ne garde que la dernière
   personne touchée ; un objet donné qu'on n'a jamais vu donner ; « pourquoi tu me la donnes » alors qu'on ne l'a pas vu).
4. MISE EN SCÈNE : les champs do / show / lieu ne doivent pas ajouter un événement que le texte ne dit pas et qui changerait
   l'histoire (ex. do "handshake:<rôle>" alors que, dans l'histoire, serrer une main a un effet que personne ne mentionne).
5. MOTIVATION : chaque perso a une raison crédible de dire ou faire ce qu'il fait.
6. RYTHME (17/12 : nos longues perdent la plupart des gens avant 2:00, vs TOI qui les garde) : compte ~3,4 mots par seconde.
   Signale (a) tout passage de plus de 40 s sans nouvel événement (danger, gag avec chute, révélation, pouvoir utilisé) ;
   (b) toute explication de règle de plus de 2 répliques d'affilée qui n'est pas montrée EN ACTION ; (c) l'absence, entre
   1:30 et 2:00, d'une nouvelle menace qui redit l'enjeu ; (d) une 1re utilisation spectaculaire du pouvoir après 0:45
   (le teaser d'ouverture compte). Pour chacun, la correction = couper, montrer en action ou avancer l'événement.
7. PREMIÈRE MINUTE (objectif de Bryan, 19/12 : 80 % des spectateurs encore là à 1:00 ; « talent » en perdait la moitié entre
   0:30 et 0:45, pendant que Mamie EXPLIQUAIT la règle). Les temps [m:ss] sont estimés. Comme les longues de TOI à millions
   de vues, signale dans les 60 premières secondes :
   (a) la 1re ou la 2e phrase (avant 0:06) ne met pas « tu » DÉJÀ en plein pouvoir ou en plein danger, de façon concrète
       (« Aujourd'hui, t'as choisi 500 km/h. », « Tu es à 10 m de l'arrivée, ton compteur passe de 3 à 2. ») ;
   (b) une présentation du héros ou du contexte (âge, tenue, ce qu'il sait faire, famille, d'où vient l'objet) AVANT que le
       pouvoir ait été montré en action ;
   (c) plus de ~10 s sans chute (gag, rival humilié, surprise, chiffre qui tombe) ou une phrase qui ne décrit rien de visible ;
   (d) la règle donnée par un personnage qui l'explique (cours magistral), au lieu d'être découverte par ce qui arrive au
       héros (compteur qui baisse, effet visible, « Bip. Tu viens de payer pour ça. ») ;
   (e) ce que promettent le titre et la miniature n'est pas montré avant 0:30 (mêmes personnages, même lieu) ;
   (f) rien entre 0:45 et 1:00 qui ouvre une nouvelle question (danger plus proche, promesse chiffrée, « tu vas… »).
8. HISTOIRE (28/12, « déteste » v3 rejetée par Bryan alors qu'elle passait ce contrôle). Signale en premier, sur la réplique où ça se voit :
   (a) le titre n'est pas vrai au mot près du début à la fin (il dit « combien chacun te déteste », le chiffre mesure autre chose) ;
   (b) l'histoire ne dure que parce que quelqu'un est bête, sourd ou malchanceux : une seule phrase évidente, que rien n'empêche de
       dire, la terminerait ;
   (c) une réplique qu'une vraie personne ne dirait pas dans cette situation : maxime, phrase fétiche répétée, émotion expliquée.
Ne signale QUE les vrais problèmes qu'un spectateur remarquerait (pas le style en dehors du point 8c, pas les blagues absurdes assumées, pas ce qui sera
expliqué juste après de façon évidente). Pour chacun, propose une correction concrète et courte, dans le ton du script
(réplique à ajouter AVANT, à déplacer, ou à réécrire). Si tout est clair, renvoie une liste vide."""

# gestes qui ont un EFFET dans l'histoire quand le script le dit (règle du pouvoir) : jamais ajoutés par la mise en scène seule
STORY_GESTURES = ("handshake",)
HAND_WORDS = re.compile(r"serr\w* la main|poignée de main|main tendue|tend la main|serrer une main", re.I)


def _texte(script: dict) -> str:
    out, t = [], 0.0
    mini = script.get("miniature")
    if mini:
        out.append(f"MINIATURE (vue avant de cliquer) : {json.dumps(mini, ensure_ascii=False)}")
    for si, sc in enumerate(script.get("scenes", [])):
        cast = ", ".join(sorted(sc.get("cast", {})))
        out.append(f"\n=== SCÈNE {si} — décor {sc.get('decor') or sc.get('set', '?')} — présents : {cast}")
        for li, ln in enumerate(sc.get("lines", [])):
            extra = {k: ln[k] for k in ("do", "show", "lieu", "voir") if ln.get(k)}
            who = "VOIX OFF" if ln.get("who") == "narr" else ln.get("who")
            out.append(f"[{si}.{li}] [{int(t) // 60}:{int(t) % 60:02d}] {who} : {ln.get('text', '')}"
                       + (f"   (mise en scène : {json.dumps(extra, ensure_ascii=False)})" if extra else ""))
            t += len(str(ln.get("text", "")).split()) / MOTS_PAR_S
    return "\n".join(out)


def controle_local(script: dict) -> list[dict]:
    """Vérifications sans IA : erreurs que l'on peut voir sans comprendre l'histoire."""
    res = []
    power = HAND_WORDS.search(json.dumps(script.get("scenes", []), ensure_ascii=False)) is not None   # le pouvoir passe par la main
    for si, sc in enumerate(script.get("scenes", [])):
        cast = set(sc.get("cast", {}))
        for li, ln in enumerate(sc.get("lines", [])):
            who, txt, do = ln.get("who"), ln.get("text", ""), str(ln.get("do") or "")
            if who and who != "narr" and cast and who not in cast and not ln.get("off"):   # "off": voix entendue au téléphone ou sur un répondeur
                res.append(dict(scene=si, ligne=li, texte=txt, probleme=f"« {who} » parle mais n'est pas dans la scène.", correction=f"ajouter {who} au cast ou changer qui parle"))
            if ":" in do:
                g, other = do.split(":", 1)
                if g in ("handshake", "bise", "hug", "elbow", "highfive") and cast and other not in cast:
                    res.append(dict(scene=si, ligne=li, texte=txt, probleme=f"geste {g} avec « {other} », absent de la scène.", correction="changer le geste ou ajouter le perso"))
                if power and g in STORY_GESTURES:   # serrer une main a un effet dans cette histoire : il faut que le texte le dise
                    near = " ".join(x.get("text", "") for x in sc["lines"][max(0, li - 1): li + 2])
                    if not HAND_WORDS.search(near):
                        res.append(dict(scene=si, ligne=li, texte=txt, probleme="la mise en scène fait serrer une main (ce qui a un effet dans l'histoire) mais le texte n'en parle pas.",
                                        correction="geste sans effet (point, show) ou dire la poignée de main dans le texte"))
    return res


MOTS_PAR_S = 4.0          # débit mesuré sur « PEUR » (4 386 mots en 18:18) ; « talent » : 3,4 (1 838 mots en 9:03)
TEASER_MAX_S = 25         # ouverture : le moment le plus fort de l'histoire, la suite peut être dans l'ordre ou revenir en arrière (30/12)
SCENE_MAX_S = 45          # dans les 2:30 premières, une scène plus longue est découpée (nouveau lieu ou nouvel événement)
DEBUT_S = 150
DUREE_MIN_S = 15 * 60     # 20/12, Bryan : « ses vidéos sont beaucoup plus longues que les nôtres » (TOI 15-20 min, nous 9)


def _mots(sc: dict) -> int:
    return sum(len(str(l.get("text", "")).split()) for l in sc.get("lines", []))


def controle_retention(script: dict) -> list[dict]:
    """17/12 : la longue « âge » (1:58 de durée moyenne) et la longue « talent » (1:57) perdent les gens au même endroit.
    Les deux ouvrent sur une scène calme qui explique la règle (talent : 79 s de crêperie avant la 1re action), alors que
    TOI ouvre en plein pouvoir. 30/12 : le retour en arrière n'est plus exigé (« talent » et « Dernier humain » en avaient un, et perdaient
    les gens pareil). Règles de rythme mesurables, sans IA."""
    res, scenes = [], script.get("scenes", [])
    if script.get("short") or not scenes:
        return res
    s0 = scenes[0]
    total = sum(_mots(sc) for sc in scenes) / MOTS_PAR_S
    if not script.get("test") and total < DUREE_MIN_S:
        res.append(dict(scene=len(scenes) - 1, ligne=0, texte="", probleme=f"longue de {total / 60:.0f} min : TOI fait 15 à 20 min (grand-mère, 20/12 : 20 min, 4 400 mots).",
                        correction=f"viser {DUREE_MIN_S // 60}-20 min : plus d'étapes dans l'histoire (âges, épreuves), pas des scènes plus longues (\"test\": true pour un essai)"))
    if s0.get("ouverture_directe"):
        pass   # TOI grand-mère (20/12) : la 1re phrase = le titre, la 1re scène = le concept déjà en action, sans teaser ni retour en arrière
    elif not s0.get("cold_open"):
        res.append(dict(scene=0, ligne=0, texte=(s0.get("lines") or [{}])[0].get("text", ""),
                        probleme="la vidéo n'ouvre ni sur le moment le plus fort (\"cold_open\"), ni directement sur le concept en action (\"ouverture_directe\").",
                        correction=f"ajouter une scène 0 \"cold_open\": true de {TEASER_MAX_S} s max = le pouvoir déjà vendu, gagné ou utilisé + ce que ça change tout de suite"))
    else:
        d = _mots(s0) / MOTS_PAR_S
        if d > TEASER_MAX_S:
            res.append(dict(scene=0, ligne=0, texte=s0["lines"][0].get("text", ""), probleme=f"ouverture de {d:.0f} s (max {TEASER_MAX_S} s).",
                            correction="garder seulement le moment le plus fort et sa chute"))
    t = 0.0
    for si, sc in enumerate(scenes):
        d = _mots(sc) / MOTS_PAR_S
        if t < DEBUT_S and d > SCENE_MAX_S and not sc.get("cold_open"):
            res.append(dict(scene=si, ligne=0, texte=(sc.get("lines") or [{}])[0].get("text", ""),
                            probleme=f"scène de {d:.0f} s dans les {DEBUT_S // 60}:{DEBUT_S % 60:02d} premières (max {SCENE_MAX_S} s) : on perd les gens ici.",
                            correction="découper : nouveau lieu ou nouvel événement (danger, gag, pouvoir) toutes les 30-45 s, règle montrée en action"))
        t += d
    res += controle_premiere_minute(script) + controle_debut(script)
    return res


PREMIERE_MIN_S = 60
VOIX_DEBUT_MAX = 3        # 30/12, six débuts de TOI (4,5 à 41 M) : une petite scène suivie, pas une présentation de personnages
LIEUX_DEBUT_MAX = 2       # les deux avant 0:45
PROMESSE_S = 30           # ce que montre la miniature doit être à l'écran avant 0:30
_NB = r"(?:\d+|une?|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|douze|quinze|vingt(?:[- ]quatre)?|trente|cent|mille)"
REGLE = re.compile(r"\bsi tu\b|\bà la fois\b|\bpour toujours\b|\bil faut\b|\btu dois\b|\btu ne peux\b|\btant que\b|\binterdit|\brègle"
                   r"|\bchaque (?:fois|jour|matin|soir|nuit|heure)\b|\bpendant " + _NB + r"\b"
                   r"|\b" + _NB + r" (?:secondes?|minutes?|heures?|jours?|fois)\b", re.I)


def _minutage(script: dict):
    """(scène, ligne, début estimé en s, réplique) pour chaque réplique, au débit moyen."""
    t = 0.0
    for si, sc in enumerate(script.get("scenes", [])):
        for li, ln in enumerate(sc.get("lines", [])):
            yield si, li, t, ln
            t += len(str(ln.get("text", "")).split()) / MOTS_PAR_S


def controle_premiere_minute(script: dict) -> list[dict]:
    """19/12, objectif de Bryan : garder 80 % des gens à 1:00. « talent » en perdait la moitié entre 0:30 et 0:45 :
    Mamie y explique la règle (3 s, 24 h, un seul à la fois, la 2e bague), et la miniature (le piano à la gare) n'arrive
    qu'à 3:52. Les 4 longues de TOI relevées (1 à 9 M de vues) ne font jamais expliquer la règle par un perso dans la
    1re minute : le héros la découvre en la subissant. Contrôles mesurables, sans IA."""
    res, scenes = [], script.get("scenes", [])
    if script.get("short") or not scenes:
        return res
    # 1) la promesse de la miniature (mêmes persos, même lieu) est à l'écran avant 0:30
    mini = script.get("miniature")
    if not mini:
        res.append(dict(scene=0, ligne=0, texte=(scenes[0].get("lines") or [{}])[0].get("text", ""),
                        probleme="le script ne dit pas ce que montre la miniature : impossible de vérifier qu'on la voit avant 0:30.",
                        correction='ajouter "miniature": {"set": <décor>, "persos": [<rôles>], "texte": <mots écrits>} et ouvrir sur ce moment'))
    else:
        vus = {(sc.get("set"), r) for si, li, t, ln in _minutage(script) if t < PROMESSE_S
               for sc in [scenes[si]] for r in (sc.get("cast") or {})}
        lieux = {s for s, _ in vus}
        manque = [r for r in mini.get("persos", []) if (mini.get("set"), r) not in vus]
        if scenes[0].get("set") != mini.get("set"):   # courbe réelle de talent : 27 % partis dès 0:10
            res.append(dict(scene=0, ligne=0, texte=(scenes[0].get("lines") or [{}])[0].get("text", ""),
                            probleme=f"la 1re image n'est pas le lieu de la miniature ({mini.get('set')}) : « talent » perdait 27 % des gens dans les 10 premières secondes.",
                            correction="la scène 0 (cold_open) se passe dans le lieu de la miniature, avec ses persos"))
        elif mini.get("set") not in lieux or manque:
            res.append(dict(scene=0, ligne=0, texte=(scenes[0].get("lines") or [{}])[0].get("text", ""),
                            probleme=f"la miniature promet {mini.get('set')} avec {', '.join(mini.get('persos', []))}, mais on ne le voit pas avant 0:{PROMESSE_S}"
                                     + (f" (manque : {', '.join(manque)})" if manque and mini.get("set") in lieux else "") + " : sentiment d'arnaque, on part.",
                            correction="ouvrir (cold_open) sur le moment de la miniature, mêmes persos, même lieu"))
    # 2) pas de cours magistral dans la 1re minute
    suite = 0
    for si, li, t, ln in _minutage(script):
        if t >= PREMIERE_MIN_S:
            break
        who, txt = ln.get("who"), str(ln.get("text", ""))
        n = len(REGLE.findall(txt))
        expl = n >= 2
        if expl and who not in ("narr", "hero", None):
            res.append(dict(scene=si, ligne=li, texte=txt,
                            probleme=f"à {int(t) // 60}:{int(t) % 60:02d}, {who} EXPLIQUE la règle : c'est là que « talent » perdait la moitié des gens.",
                            correction="supprimer l'explication : le héros découvre la règle en la subissant (effet visible, compteur, chute), une seule phrase de voix off au plus"))
        suite = suite + 1 if expl else 0
        if suite == 2 and who in ("narr", "hero", None):
            res.append(dict(scene=si, ligne=li, texte=txt,
                            probleme=f"à {int(t) // 60}:{int(t) % 60:02d}, deux phrases d'explication de règle d'affilée dans la 1re minute.",
                            correction="garder une seule phrase, la suivante montre ce qui arrive (gag, danger)"))
    return res


def controle_debut(script: dict) -> list[dict]:
    """30/12 : « Dernier humain » a gardé 34 % des gens à 1:00, comme « talent » (38 %), avec un autre moteur et une autre ouverture.
    Six débuts de TOI lus en entier : des phrases longues et reliées, un ou deux lieux, peu de voix, une seule petite scène suivie.
    Mesures sur la 1re minute ; le reste (avantage secret, conséquence montrée) se relit à la main, voir §25 de la méthode."""
    if script.get("short") or not script.get("scenes"):
        return []
    debut = [(si, li, ln) for si, li, t, ln in _minutage(script) if t < PREMIERE_MIN_S]
    texte = " ".join(str(ln.get("text", "")) for _, _, ln in debut)
    n = [len(p.split()) for p in re.split(r"(?<=[.!?…])\s+", texte) if p.strip()]
    if len(n) < 6:
        return []
    premier, res = str(debut[0][2].get("text", "")), []
    moyenne, courtes = sum(n) / len(n), sum(x <= 3 for x in n) / len(n)
    if moyenne < MOTS_PAR_PHRASE_MIN or courtes > PHRASES_COURTES_MAX:
        res.append(dict(scene=0, ligne=0, texte=premier, probleme=f"1re minute hachée : {moyenne:.1f} mots par phrase, {courtes:.0%} de phrases de 3 mots ou moins (« Dernier humain » : 4,2 mots).",
                        correction="une seule petite scène suivie : action, réaction, chute, avec des phrases reliées"))
    voix = {ln.get("who") for _, _, t, ln in _minutage(script) if t < SCENE_MAX_S} - {"narr", "hero", None}
    if len(voix) > VOIX_DEBUT_MAX:
        res.append(dict(scene=0, ligne=0, texte=premier, probleme=f"{len(voix)} personnages parlent avant 0:45 (max {VOIX_DEBUT_MAX}) : {', '.join(sorted(voix))}.",
                        correction="garder ceux de la petite scène, les autres arrivent quand l'histoire a besoin d'eux"))
    lieux = {script["scenes"][si].get("set") for si, _, t, _ in _minutage(script) if t < SCENE_MAX_S}
    if len(lieux) > LIEUX_DEBUT_MAX:
        res.append(dict(scene=0, ligne=0, texte=premier, probleme=f"{len(lieux)} lieux avant 0:45 (max {LIEUX_DEBUT_MAX}).", correction="rester dans la scène du pouvoir jusqu'à sa chute"))
    return res


LIENS = re.compile(r"(?<!\w)(alors|sauf que|parce que|quand|jusqu'|pour|pendant|puis|mais|donc|dès que|du coup|comme)(?!\w)", re.I)
MOTS_PAR_PHRASE_MIN = 6.5   # TOI « grand-mère » : 9,2 ; « Dernier humain » : 4,3 (Bryan, 27/12 : « texte bizarre et souvent incohérent »)
PHRASES_COURTES_MAX = 0.25  # part des phrases de 3 mots ou moins : TOI 10 %, « Dernier humain » 43 %
LIENS_POUR_1000_MIN = 17    # mots qui relient les phrases, comptés avec LIENS : TOI 20,3 pour 1 000 mots, « Dernier humain » 14,0, « déteste » v2 10,9
JOUR_SEUL = re.compile(r"^(lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche|le lendemain)( matin| midi| soir)?,", re.I)
LIEUX_REVUS_MIN = 0.5       # part des scènes (après la 1re) dans un lieu déjà vu : « Dernier humain » donnait l'impression de vidéos collées


def controle_ecriture(script: dict) -> list[dict]:
    """Longues : phrases reliées (pas de style télégramme) et une image écrite en face de chaque réplique (champ « voir »)."""
    if script.get("short"):   # pas d'exception pour « test » : « Dernier humain » portait ce drapeau et y échappait
        return []
    lignes = [(si, li, ln) for si, sc in enumerate(script.get("scenes", [])) for li, ln in enumerate(sc.get("lines", []))]
    texte = " ".join(str(ln.get("text", "")) for _, _, ln in lignes)
    mots = len(texte.split())
    if mots < 1000:
        return []
    longueurs = [len(p.split()) for p in re.split(r"(?<=[.!?…])\s+", texte) if p.strip()]
    res = []

    def signale(probleme, correction, si=0, li=0, extrait=""):
        res.append(dict(scene=si, ligne=li, texte=extrait, probleme=probleme, correction=correction))

    moyenne, courtes = sum(longueurs) / len(longueurs), sum(n <= 3 for n in longueurs) / len(longueurs)
    liens = len(LIENS.findall(texte)) / mots * 1000
    if moyenne < MOTS_PAR_PHRASE_MIN or courtes > PHRASES_COURTES_MAX:
        signale(f"texte haché : {moyenne:.1f} mots par phrase, {courtes:.0%} de phrases de 3 mots ou moins (TOI : 9,2 et 10 %).",
                "regrouper les morceaux en vraies phrases : qui fait quoi, et ce que ça provoque")
    if liens < LIENS_POUR_1000_MIN:
        signale(f"phrases empilées : {liens:.0f} mots de liaison pour 1 000 mots (TOI : 20).",
                "relier chaque phrase à la précédente : alors, sauf que, parce que, pour, quand")
    sans = [(si, li, ln) for si, li, ln in lignes if not ln.get("voir")]
    if sans:
        si, li, ln = sans[0]
        signale(f"{len(sans)} réplique(s) sans image écrite (champ « voir »).",
                "écrire ce qu'on voit pendant la réplique ; si on ne trouve pas, la réplique est à couper", si, li, str(ln.get("text", "")))
    scenes = script.get("scenes", [])
    for i, sc in enumerate(scenes[1:], 1):
        debut = str((sc.get("lines") or [{}])[0].get("text", ""))
        if not sc.get("lien"):
            signale("scène sans « lien » : rien ne dit quelle scène la provoque (effet « plusieurs vidéos collées »).",
                    "écrire dans « lien » ce qui, dans une scène d'avant, provoque celle-ci ; sinon la couper", i, 0, debut)
        elif JOUR_SEUL.match(debut) and not LIENS.search(debut):
            signale("la scène s'ouvre sur un simple nom de jour.", "ouvrir sur la cause : « Comme tu n'as pas répondu, … »", i, 0, debut)
    lieux = [re.sub(r"_(jour|nuit|soir|matin)$", "", str(sc.get("set") or sc.get("decor") or "?")) for sc in scenes]
    revus = sum(lieu in lieux[:i] for i, lieu in enumerate(lieux) if i)
    if len(lieux) > 1 and revus / (len(lieux) - 1) < LIEUX_REVUS_MIN:
        signale(f"trop de lieux nouveaux : {len(set(lieux))} lieux pour {len(lieux)} scènes, {revus} scène(s) seulement dans un lieu déjà vu.",
                "regrouper les scènes dans quelques lieux et y revenir")
    return res


def controle(script: dict) -> list[dict]:
    """Contrôle complet : local + rythme + relecture par Claude comme un spectateur sans contexte."""
    res = controle_local(script) + controle_retention(script) + controle_ecriture(script)
    from ..config import load_config
    from ..llm import ask_structured
    titre = script.get("title", "")
    prompt = (f"Titre de la vidéo : {titre}\n(Le titre est la promesse : le spectateur le connaît.)\n"
              f"Script complet, dans l'ordre :\n{_texte(script)}\n\nListe les problèmes de compréhension et d'histoire.")
    rep = ask_structured(load_config(), SYSTEM, prompt, Rapport)
    res += [p.model_dump() for p in rep.problemes]
    return res


def rapport(problemes: list[dict]) -> str:
    if not problemes:
        return "Cohérence : aucun problème."
    lignes = [f"Cohérence : {len(problemes)} problème(s)"]
    for p in problemes:
        lignes.append(f"- [{p['scene']}.{p['ligne']}] « {p['texte'][:90]} » : {p['probleme']} → {p['correction']}")
    return "\n".join(lignes)


if __name__ == "__main__":
    s = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    pb = controle_local(s) + controle_retention(s) + controle_ecriture(s) if "--local" in sys.argv else controle(s)
    print(rapport(pb))
    sys.exit(1 if pb else 0)
