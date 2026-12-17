"""14/12 Bryan : « lui il fait ça aussi en automatique avec Claude… et pourtant c'est qualitatif de fou ».

Étape RÉALISATEUR de la chaîne des longues : avant la mise en scène automatique, Claude lit chaque scène du script
(longue_auto) et décide, réplique par réplique, ce que les persos FONT : geste ou émotion, objet montré ou qui agit,
déplacement, don d'objet, poignée de main, rougissement, réaction de celui qui écoute. C'est ce qui a rapproché la
minute « avion » de TOI (mise en scène pensée pour chaque gag), alors que les règles seules donnent la même recette partout.

Ne change JAMAIS "who" ni "text" (les voix sont en cache et payées) : seulement les champs de jeu.
Les règles automatiques du moteur restent le filet de sécurité (gestes qui changent, regards, pas, objets tenus…).

    python -m etsi.anim3d.realisateur script.json script_realise.json [--dry-run]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from pydantic import BaseModel

HERE = Path(__file__).resolve().parent
try:
    from .mise_en_scene import SETS, EMOTION_ACTIONS
    from .coherence import HAND_WORDS
except ImportError:   # lancé en script
    sys.path.insert(0, str(HERE))
    from mise_en_scene import SETS, EMOTION_ACTIONS
    from coherence import HAND_WORDS

EXPRS = ['suspicious', 'angry', 'calm', 'content', 'cry', 'cry_open', 'dazed', 'grin', 'laugh', 'nervous', 'neutral', 'pained', 'relief',
         'sad', 'scared', 'shock', 'sly', 'smile', 'smile_closed', 'smug', 'stern', 'think', 'tired']
ACTS = ["pour", "spill", "fall", "ring", "flip", "burn"]   # flip = crêpe qui saute dans la poêle, burn = casserole qui brûle


class Jeu(BaseModel):
    i: int                 # numéro de la réplique dans la scène
    do: str                # talk | narr | émotion (EMOTION_ACTIONS) | walk_to:<place ou rôle> | give:<objet> | handshake|bise|hug|elbow|highfive:<rôle>
    expr: str              # visage de celui qui parle (ou du héros si narr)
    react: str             # visage de celui qui écoute ("" = rien)
    to: str                # à qui il parle ("" = personne)
    show: str              # "" | nom d'objet montré en gros plan dans la main | JSON {"act": "pour|spill|fall|ring", "name": objet}
    flush: str             # "" | red | pale | green | blush (le visage change de couleur pendant la réplique)
    lieu: str              # "" | décor où l'IMAGE part pendant cette réplique (la voix off raconte un autre lieu / un souvenir)
    pourquoi: str          # une phrase : l'idée visuelle (pour relecture)


class Scene(BaseModel):
    lignes: list[Jeu]
    manques: list[str]     # gestes / objets / actions voulus mais absents du vocabulaire (la bibliothèque les ajoutera)


SYSTEM = """Tu es le réalisateur d'un dessin animé YouTube français au style de la chaîne « TOI » (persos 2D dessinés dans des décors 3D).
Pour CHAQUE réplique d'une scène, tu décides ce que les persos FONT à l'image. Règles tirées de TOI :
- Un perso ne reste jamais planté à parler : il agit, montre, manipule un objet, bouge, réagit. Montre à l'image ce que dit la phrase.
- Chaque gag a SA propre idée visuelle (objet qui agit, perso qui s'approche, réaction exagérée de celui qui écoute, rougissement).
- Le visage change souvent ; la réaction de celui qui écoute compte autant que la réplique.
- Pas plus d'un gros plan d'objet (show) toutes les ~8 s ; pas d'action impossible (seulement le vocabulaire donné).
- show = un objet qui tient DANS LA MAIN. Jamais une télé, un piano, un meuble, un véhicule : pour « à la télé, hier soir », fais une coupe (cut) vers le lieu.
- Une somme DUE ou À TROUVER (dette, loyer, « il te faut 15 000 € ») n'est jamais montrée en billets dans une main : on croirait que le perso l'a. Montre le document qui la réclame, ou rien.
- L'IMAGE SUIT LA VOIX, mot pour mot : si la voix off raconte un autre lieu, un souvenir ou une habitude (« en cuisine, tu as brûlé de l'eau »),
  mets lieu = le décor de cette action et montre l'action (show {"act": "burn"}) ; si elle décrit un geste (« le saut de l'ange, double tour »),
  montre CE geste (show {"act": "flip"} pour une crêpe qui saute), jamais une émotion sans rapport. Un spectateur sans le son doit comprendre.
- La mise en scène ne change JAMAIS l'histoire : aucun geste qui aurait un effet dans le récit si le texte ne le dit pas
  (ex. dans une histoire où serrer une main copie un talent, pas de handshake sans « serre la main » dans le texte).
- N'invente aucun lieu, rôle ou objet hors des listes. Une réplique sans idée forte garde do = "talk" (ou "narr" pour la voix off).
Réponds pour TOUTES les répliques de la scène, dans l'ordre.
Dans « manques », liste en quelques mots chaque geste, objet ou action que tu aurais voulu utiliser mais qui n'est pas dans le vocabulaire
(ex. « se gratter la tête », « croquer une crêpe », « tendre son téléphone vers l'autre ») : la bibliothèque du moteur les ajoutera."""


def _prompt(sc: dict, props: list[str], doc: str) -> str:
    st = SETS.get(sc["set"], {})
    places = sorted((st.get("slots") or {}).keys())
    roles = sorted(sc.get("cast", {}).keys())
    lines = "\n".join(f'{i}. {ln["who"]}{" (voix off sur " + ln.get("on", "hero") + ")" if ln["who"] in ("narr", "narrateur") else ""} : « {ln.get("text") or "(silence)"} »'
                      + (f'  [actuel : do={ln.get("do")}, expr={ln.get("expr")}]' if ln.get("do") or ln.get("expr") else "")
                      for i, ln in enumerate(sc["lines"]))
    return f"""Relevé de mise en scène de TOI (référence) :
{doc}

SCÈNE — lieu : {sc["set"]} ; persos présents : {", ".join(roles)} ; places du lieu (pour walk_to) : {", ".join(places)}
Vocabulaire :
- do : talk, narr, {", ".join(sorted(EMOTION_ACTIONS))}, walk_to:<place ou rôle>, give:<objet>, handshake:<rôle>, bise:<rôle>, hug:<rôle> (câlin), elbow:<rôle> (check du coude), highfive:<rôle> (tope-là)
- expr / react : {", ".join(EXPRS)}
- show : un objet de la liste (gros plan dans la main), ou JSON {{"act": "{'|'.join(ACTS)}", "name": "<objet>"}} (l'objet agit sur la table)
- lieu : "" ou un décor parmi {", ".join(sorted(SETS))}
- flush : red (gêne / colère), pale (peur), green (malade), blush (rougit de plaisir)
- objets : {", ".join(props)}

Répliques :
{lines}"""


HAND_GESTURES = ("hand_out", "handshake", "highfive")   # gestes de main qui comptent quand l'histoire passe par une poignée de main


def _clean(j: Jeu, sc: dict, props: set, power: bool = False) -> dict:
    roles = set(sc.get("cast", {})) | {"hero"}
    places = set((SETS.get(sc["set"], {}).get("slots") or {}))
    out: dict = {}
    do = j.do.strip()
    kind, _, arg = do.partition(":")
    if do in ("talk", "narr") or do in EMOTION_ACTIONS \
            or (kind == "walk_to" and (arg in places or arg in roles)) or (kind == "give" and arg in props) \
            or (kind in ("handshake", "bise", "hug", "elbow", "highfive") and arg in roles):
        out["do"] = do
    # 16/12 règle générale : si serrer une main a un effet dans l'histoire, aucune main tendue / poignée de main
    # que le texte autour ne dit pas (sinon le spectateur croit qu'un talent est copié) → simple réplique
    if power and out.get("do", "").partition(":")[0] in HAND_GESTURES:
        near = " ".join(x.get("text", "") for x in sc["lines"][max(0, j.i - 1): j.i + 2])
        if not HAND_WORDS.search(near):
            out["do"] = "talk"
    if j.expr in EXPRS:
        out["expr"] = j.expr
    if j.react in EXPRS:
        out["react"] = j.react
    if j.to in roles:
        out["to"] = j.to
    if j.show:
        try:
            v = json.loads(j.show)
            if isinstance(v, dict) and v.get("act") in ACTS:
                out["show"] = {"act": v["act"], **({"name": v["name"]} if v.get("name") in props else {})}
        except ValueError:
            if j.show in props:
                out["show"] = j.show
    if j.flush in ("red", "pale", "green", "blush"):
        out["flush"] = j.flush
    ln = sc["lines"][j.i] if 0 <= j.i < len(sc["lines"]) else {}
    # 16/12 plan de coupe vers un autre lieu : seulement pour la voix off qui RACONTE ce lieu. Jamais sur une réplique (le perso qui parle
    # se retrouverait ailleurs, ex. Inès sur le plateau télé), ni quand on regarde un écran (« son téléphone », « la vidéo »).
    if j.lieu in SETS and j.lieu != sc["set"] and ln.get("who") == "narr" \
            and not re.search(r"t[ée]l[ée]phone|vid[ée]o|[ée]cran|photo", ln.get("text", ""), re.I):
        out["cut"] = {"set": j.lieu}
    return out


def realise(script: dict, dry_run: bool = False) -> dict:
    lib = json.loads((HERE / "library.json").read_text(encoding="utf-8"))
    props = sorted(lib["props"])
    doc_p = HERE.parents[1] / "docs" / "mise-en-scene-toi.md"
    doc = doc_p.read_text(encoding="utf-8") if doc_p.exists() else ""
    out = json.loads(json.dumps(script))
    if dry_run:
        return out
    from ..config import load_config
    from ..llm import ask_structured
    cfg = load_config()
    power = HAND_WORDS.search(json.dumps(out.get("scenes", []), ensure_ascii=False)) is not None   # le pouvoir passe par la main
    for sc in out["scenes"]:
        if sc.get("realise") is False:   # scène calée à la main : on n'y touche pas
            continue
        res = ask_structured(cfg, SYSTEM, _prompt(sc, props, doc), Scene)
        for j in res.lignes:
            if 0 <= j.i < len(sc["lines"]):
                ln = sc["lines"][j.i]
                keep = {k: ln[k] for k in ("who", "text", "on") if k in ln}   # jamais touchés (voix payées)
                ln.update(_clean(j, sc, set(props), power))
                ln.update(keep)
                ln["_idee"] = j.pourquoi
        sc["_manques"] = res.manques
    out["_manques"] = sorted({m for sc in out["scenes"] for m in sc.get("_manques", [])})
    return out


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    s = json.loads(Path(a[0]).read_text(encoding="utf-8"))
    r = realise(s, dry_run="--dry-run" in sys.argv)
    Path(a[1]).write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok", sum(len(sc["lines"]) for sc in r["scenes"]), "répliques mises en scène")
