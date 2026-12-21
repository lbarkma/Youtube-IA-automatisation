"""Longue TOI 100 % automatique : script dialogué → voix ElevenLabs → minutage → mise en scène → SPEC + bande son.

    python3 -m etsi.anim3d.longue_auto script.json dossier_sortie [--dry-run]

Script :
{
  "spec": {...champs globaux (real, exposure, extras_badges, roles…)},
  "voices": {"lea": "F", "theo": "G", "prof": "FA"},      # balise de voix (voice.py) ou id ElevenLabs ; héros + narrateur = voix principale
  "scenes": [
    {"set": "classroom_real", "cast": {...},
     "lines": [
       {"who": "narr", "text": "Dans ce lycée, respirer coûte 1 € la minute.", "on": "hero", "do": "think", "expr": "nervous"},
       {"who": "prof", "text": "Sortez vos portefeuilles.", "to": "class", "expr": "sly", "react": "shock"},
       {"who": "theo", "do": "walk_to:hero", "dur": 2.5},                    # action sans parole
       {"who": "theo", "text": "Tiens.", "do": "give:coin", "to": "hero"},
       {"who": "lea", "text": "…", "emo": "peur", "show": "phone"}
     ]}
  ]
}
Sorties : spec.json (avec SPEC.speech = ouverture de bouche image par image tirée de la VRAIE voix), audio.m4a
(voix + bruitages + musique sous la voix), voix/ (cache : une réplique déjà payée n'est jamais regénérée).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from ..config import load_config

# 14/12 règle « ce que dit la voix se voit » : un objet NOMMÉ dans une réplique est montré en gros plan (objet de la
# bibliothèque props*.js), même si le script ne l'a pas demandé. Ex. : « t'as rattrapé ma tasse » sans tasse à l'image
# (Short du 14/12 18h). Le nom doit suivre un déterminant (« ma tasse », « un verre ») : « il montre » n'est pas une montre.
_DET = r"(?:\b(?:ma|ta|sa|la|le|les|mes|tes|ses|mon|ton|son|un|une|des|du|ce|cet|cette|ces|notre|votre|leur|leurs)\s+|\b[ld]['’])"
_DET += r"(?:(?:vieil|vieux|vieilles?|petite?s?|grande?s?|nouvel|nouveaux?|nouvelles?|bel|beaux?|belles?|gross?e?s?|[ée]normes?|jolie?s?|derni[eè]re?s?|premi[eè]re?s?|autres?|seule?s?|propres?)\s+)?"   # 15/12 « sa VIEILLE bague »
SPOKEN_OBJECTS = [(re.compile(_DET + r"(?:" + pat + r")\b", re.I), prop) for pat, prop in [
    (r"tasses?|mugs?|caf[ée]s?", "cup"), (r"verres?", "glass"), (r"bouteilles?", "water_bottle"),
    (r"cl[ée]s?|clefs?", "key"), (r"livres?|bouquins?", "book"), (r"cahiers?|copies?", "notebook"),
    (r"lettres?|enveloppes?", "envelope"), (r"g[âa]teaux?", "cake"), (r"pizzas?", "pizza"), (r"burgers?", "burger"),
    (r"frites", "fries"), (r"sandwichs?", "sandwich"), (r"pommes?", "apple"), (r"cookies?|biscuits?", "cookie"),
    (r"[œo]eufs?", "egg"), (r"bagues?", "ring"), (r"montres?", "watch"), (r"casques?", "headphones"),
    (r"manettes?", "controller"), (r"consoles?", "console"), (r"ordis?|ordinateurs?|pc", "laptop"),
    (r"guitares?", "guitar"), (r"ballons?", "ball"), (r"sacs? (?:[àa] dos)?|cartables?", "backpack"),
    (r"parapluies?", "umbrella"), (r"cadeaux?", "gift"), (r"photos?", "photo"), (r"dessins?", "kid_drawing"),
    (r"micros?", "mic"), (r"troph[ée]es?", "trophy"), (r"calculatrices?|calculettes?", "calculator"),
    (r"portefeuilles?", "wallet"), (r"chewing-gums?", "chewing_gum"), (r"couronnes?", "crown"),
    (r"massues?", "club"), (r"po[êe]les?", "pan_empty"), (r"baguettes? (?:de magicien|magiques?)", "wand"),
    (r"lampes?", "lamp"), (r"assiettes?", "plate_empty"), (r"chips", "chips_bag"), (r"croissants?|baguettes?(?! (?:de magicien|magiques?))|pains?", "bread_loaf"),
]]


# 14/12 Bryan : « tu nous dis "en cuisine tu as brûlé de l'eau" mais on le voit dans la même pièce, pas en cuisine »
# → RÈGLE : quand la voix off RACONTE un autre lieu (souvenir, habitude, ailleurs), l'image y va : plan de coupe dans ce décor,
# avec le perso qui fait l'action racontée. Explicite : réplique "cut": {"set", "on", "do", "expr", "show", "cast"} ;
# automatique (filet de sécurité) : mot de lieu dans la phrase de la voix off → décor correspondant. "cut": false pour l'empêcher.
PLACE_SETS = [
    (r"\ben cuisine\b|\bdans (?:la|ta|sa) cuisine\b|\baux fourneaux\b", "kitchen_real"),
    (r"\ben classe\b|\ben cours\b|\bau coll[èe]ge\b|\bau lyc[ée]e\b", "classroom_real"),
    (r"\bdans (?:ta|sa|la) chambre\b", "teen_bedroom_real"),
    (r"\b[àa] la cantine\b|\bau self\b|\bau resto u\b|\bau restau u\b", "cafeteria_real"),
    (r"\bdans la cour\b|\b[àa] la r[ée]cr[ée]\b", "schoolyard_real"),
    (r"\b[àa] la piscine\b", "pool_real"),
    (r"\bau parc\b", "park_real"),
    (r"\b[àa] la boulangerie\b", "bakery_real"),
    (r"\bdans le bus\b", "bus_real"),
    (r"\bau gymnase\b|\ben sport\b", "gym_real"),
    (r"\b[àa] la gare\b", "station_real"),
    (r"\ben amphi\b|\b[àa] la fac\b", "amphi_real"),
    (r"\b[àa] la cr[êe]perie\b", "crepe_real"),
    (r"\b[àa] la t[ée]l[ée]\b|\bsur le plateau\b", "tv_stage_real"),
]
# action racontée → objet qui JOUE (on la VOIT au lieu de l'entendre seulement)
ACTION_SHOWS = [
    (r"br[ûu]l[ée]s?\b|cram[ée]", {"act": "burn"}),
    (r"cr[êe]pes?.*(?:saut|tour|retourn|l'air)|(?:saut|tour|retourn).*cr[êe]pes?|sauf les cr[êe]pes", {"act": "flip"}),
    (r"renvers|fait tomber|l[âa]ch[ée] (?:la|le|ta|ton)", {"act": "spill"}),
]


def auto_show(txt: str):
    for rx, sh in ACTION_SHOWS:
        if re.search(rx, txt, re.I):
            return dict(sh)
    return None


def sentence_parts(txt: str, seg, t: float, dur: float, min_len: float = 1.1, breaks=()):
    """Découpe une réplique de voix off en phrases, avec leurs instants (mots minutés de la vraie voix).
    Une phrase trop courte (< min_len s) est collée à la suivante. 16/12 une phrase qui contient un des textes de
    `breaks` (cut.from / show_from / do_from du script) commence TOUJOURS un nouveau plan : l'image change sur ces mots-là."""
    brk = [b.lower() for b in breaks if b]
    words = list(getattr(seg, "words", None) or [])
    sents = [m.group(0).strip() for m in re.finditer(r"[^.!?…»]+[.!?…]*(?:\s*»)?", txt) if m.group(0).strip()]   # « … » fermant reste avec sa phrase
    if len(sents) < 2 or not words:
        return [(t, t + dur, txt)]
    out, w = [], 0
    for st in sents:
        n = len(st.split())
        t0 = t + (words[w].start if w < len(words) else 0)
        out.append([t0, st]); w += n
    res = []
    for i, (t0, st) in enumerate(out):
        t1 = out[i + 1][0] if i + 1 < len(out) else t + dur
        hard = any(b in st.lower() for b in brk)
        if res and not hard and (t1 - t0 < min_len and not any(b in out[i + 1][1].lower() for b in brk) if i + 1 < len(out) else t1 - t0 < min_len) \
                or res and not hard and res[-1][1] - res[-1][0] < min_len:
            res[-1][1] = t1; res[-1][2] += " " + st
        else:
            res.append([t0 if res else t, t1, st])
    if len(res) > 1 and res[-1][1] - res[-1][0] < min_len and not any(b in res[-1][2].lower() for b in brk):
        last = res.pop(); res[-1][1] = last[1]; res[-1][2] += " " + last[2]
    return [tuple(r) for r in res]


# phrase → ce qu'on voit (14/12 : un spectateur sans le son doit comprendre chaque phrase de la voix off)
VISUALS = [
    (r"serr\w* la main", lambda to: {"do": f"handshake:{to}"} if to else {}),
    (r"oignons?|d[ée]coup|[ée]minc", lambda to: {"show": {"act": "chop"}}),   # 15/12 un geste « couper » sans planche ni couteau ne se lit pas : on MONTRE la coupe
    (r"po[êe]les? en l'air", lambda to: {"show": {"act": "flip", "turns": 1}}),
    (r"jongl\w* avec (?:sept|huit|neuf|\d+) massues|massues? en l'air", lambda to: {"show": {"act": "juggle", "n": 7}}),   # 16/12 des MASSUES qui volent (v1 : une crêpe sautait sur « jongle avec sept massues »)
    (r"\bjongl", lambda to: {"show": {"act": "juggle", "n": 3}}),
    (r"\bpiano\b", lambda to: {"show": {"act": "piano"}}),
    (r"\bguitare\b", lambda to: {"do": "guitar"}),
    (r"\bfilm(?:e|es|ent|er)\b", lambda to: {"do": "film"}),
    (r"l[èe]ve la main", lambda to: {"do": "raise_hand"}),
    (r"chant\w*|fredonn", lambda to: {"do": "hum"}),
]


def auto_visual(txt: str, to, narr: bool, full: str = "") -> dict:
    if not txt:
        return {}
    m = re.search(r"«\s*([^»]{6,})", txt)
    if narr and m and re.search(r"lettre|courrier|affiche|panneau|message|[ée]crit|facture|mot\b", full or txt, re.I):
        return {"show": {"paper": re.sub(r"\s*([.:!?])\s+", r"\1/", m.group(1).strip().rstrip("» "))}}   # le document en plein cadre, lisible
    if narr and re.search(r"\b(?:\d[\d\s]*|des centaines de|des milliers de) personnes\b|\bune foule\b|\bla foule\b|\bune file\b|\bune queue\b", txt, re.I):
        return {"wide": True}   # 16/12 une foule racontée se VOIT (plan large avec les figurants)
    if narr:
        sh = auto_show(txt)
        if sh:
            return {"show": sh}
    for rx, f in VISUALS:
        m_ = re.search(rx, txt, re.I)
        if m_:
            if re.search(r"\bne\s+$|\bn['’]\s*$", txt[max(0, m_.start() - 6):m_.start()], re.I) and re.match(r"\s*(?:pas|plus|jamais|rien)\b", txt[m_.end():], re.I):
                continue   # 16/12 « une fille qui ne filme pas » : une action NIÉE ne se montre jamais
            r_ = f(to)
            if not narr and str(r_.get("do", "")).startswith("handshake"):
                continue   # 16/12 « J'avais peur qu'on se serre la main » : un perso qui PARLE d'une poignée de main ne la fait pas (seul le script ou la voix off la déclenche)
            if not narr and isinstance(r_.get("show"), dict) and r_["show"].get("act") in ("piano", "juggle"):
                continue   # 16/12 un perso qui PARLE du piano / du jonglage (« Le piano, c'était Monsieur Gus ») ne joue pas : seule la voix off raconte l'action
            return r_
    return {}


def auto_cut(ln: dict, cur_set: str):
    if ln.get("cut") is False:
        return None
    if isinstance(ln.get("cut"), dict):
        return ln["cut"]
    if ln.get("who") not in ("narr", "narrateur") or not ln.get("text"):
        return None
    txt = re.sub(r"\[[^\]]*\]", "", ln["text"])
    for rx, st in PLACE_SETS:
        m = re.search(rx, txt, re.I)
        if m and st != cur_set:
            return {"set": st, "_at": m.start()}
    return None


def split_time(text: str, cut: dict, seg) -> float:
    """Instant (s, dans la réplique) où l'image part dans le lieu raconté : début de la PHRASE qui le nomme
    (« Toi, tu as 19 ans… » reste ici ; « En cuisine, tu as brûlé de l'eau » part en cuisine). 0 = toute la réplique."""
    txt = re.sub(r"\[[^\]]*\]", "", text)
    at = cut.get("_at")
    if at is None and cut.get("from"):
        at = txt.lower().find(cut["from"].lower())
    if not at or at < 0 or seg is None or not getattr(seg, "words", None):
        return 0.0
    starts = [m.end() for m in re.finditer(r"[.!?…]\s+", txt) if m.end() <= at]
    if not starts:
        return 0.0
    nw = len(txt[:starts[-1]].split())
    return float(seg.words[nw].start) if nw < len(seg.words) else 0.0


# 16/12 objets qu'on ne tient JAMAIS dans la main (un gros plan « show » les mettrait dans la main du perso) : on montre le lieu (cut), pas l'objet
NOT_HANDHELD = {"tv", "television", "tele", "piano", "car", "voiture", "bus", "fridge", "frigo", "sofa", "canape", "bed", "lit", "table", "desk",
                "bureau", "door", "porte", "window", "fenetre", "stove", "oven", "four", "counter", "comptoir", "chair", "chaise", "bench", "banc",
                "wardrobe", "armoire", "shelf", "etagere", "house", "maison", "building", "immeuble", "stage", "scene", "train", "plane", "avion"}


def is_debt(text: str) -> bool:
    """16/12 la somme est DUE ou À TROUVER (dette, loyer, « il te faut », « je vais les gagner »), personne ne l'a en main."""
    t = re.sub(r"\[[^\]]*\]", "", text or "")
    if re.search(r"\b(tiens|voici|voil[àa]|je te (les )?donne|j'ai gagn[ée]|il a gagn[ée]|tu as gagn[ée]|on a gagn[ée]|pay[ée]e?s?|chèque|liasse)\b", t, re.I):
        return False
    return bool(re.search(r"\b(avant le|impay[ée]e?s?|dettes?|loyer|il (te|lui|nous|me|leur) faut|il faut|gagner|trouver|rembourser|doi[st]|devons|manque|semaines?)\b", t, re.I))


def spoken_object(text: str) -> str | None:
    """Objet de la bibliothèque nommé dans la phrase (le premier), ou None."""
    hits = [(m.start(), prop) for rx, prop in SPOKEN_OBJECTS for m in rx.finditer(text)
            if not (prop == "notebook" and re.search(r"copie", m.group(0), re.I) and IMITATION.search(text[max(0, m.start() - 6):m.end() + 4]))]
    return min(hits)[1] if hits else None


# 16/12 « Le public crie À LA COPIE » = on l'accuse d'imiter (Lucas tenait un cahier) : « copie » n'est une feuille que « ta copie », « les copies »…
IMITATION = re.compile(r"(?:[àa]|de)\s+la\s+copie\b|\bune\s+copie\s+(?:de|d['’])|\bcopie\s+(?:conforme|de\b|d['’])", re.I)


def owner_of(text: str, obj: str, who: str, to):
    """14/12 « Mamie, c'est quoi TA bague ? » : l'objet est à celui à qui on parle → c'est SA main qu'on montre, pas celle de celui qui parle."""
    for rx, prop in SPOKEN_OBJECTS:
        if prop != obj:
            continue
        m = rx.search(text)
        if m and to and re.match(r"(?:ta|ton|tes|votre|vos)\s", m.group(0), re.I):
            return to
    return None
from ..models import AudioSegment
from ..music import light_toi, pick_music
from ..sfx import sfx_file
from ..utils import log, media_duration, run
from ..voice import CHARACTER_VOICES_BY_LANG, EMOTIONS, get_voice
from .mise_en_scene import SETS, stage

FPS_MOUTH = 25
# 13/12 voix des longues TOI, mesurées (hauteur médiane) sur les extraits ElevenLabs : TOI ≈ 210 Hz, voix d'ados
TOI_VOICES = {"main": None,   # 13/12 Bryan a écouté Léo, Noé, Anatole, Jeunot, Corentin : il garde Hugo (voix principale du config) pour héros + narrateur
              "G": "7pDdnNI6PhXmAp0pXFZm"}      # Noé, jeune garçon (~190 Hz)
SHORT_GAP, SHORT_LEAD = 0.08, 0.05   # Short : la voix démarre à l'image 1, répliques enchaînées
GAP = 0.16          # silence entre deux répliques (TOI enchaîne vite)
LEAD = 0.35         # début de la vidéo avant la 1re réplique
MAIN = {"narr", "narrateur", "hero", "toi", "you"}


def mouth_env(path: Path, t_len: float) -> list[int]:
    """Ouverture de bouche 0-9 par 1/25 s, d'après l'énergie de la voix."""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    import array
    a = array.array("h", raw)
    step = 8000 // FPS_MOUTH
    rms = [(sum(x * x for x in a[i:i + step]) / max(1, len(a[i:i + step]))) ** 0.5 for i in range(0, len(a), step)]
    if not rms:
        return []
    ref = sorted(rms)[int(len(rms) * 0.92)] or 1.0
    out = []
    for k, r in enumerate(rms):
        v = min(1.0, r / ref)
        v = 0 if v < 0.12 else v
        # bouche qui bat : on ferme une image sur trois quand ça parle d'une traite (sinon bouche ouverte figée)
        if v and k % 3 == 2 and out and out[-1] >= 5:
            v *= 0.45
        out.append(round(v * 9))
    return out[: int(t_len * FPS_MOUTH) + 1]


def voice_for(who: str, voices: dict, lang: str) -> tuple[str | None, str]:
    """(id ElevenLabs ou None = voix principale, clé de cache)."""
    if who in MAIN:
        vid = voices.get("main", TOI_VOICES["main"] if lang == "fr" else None)   # 13/12 Bryan : voix d'ados comme TOI (héros + narrateur)
        return (vid, vid) if vid else (None, "main")
    tag = voices.get(who, "G")
    if lang == "fr" and tag in TOI_VOICES:   # élèves : voix jeunes (Dave, trop grave, sonnait adulte)
        return TOI_VOICES[tag], TOI_VOICES[tag]
    base, _, _emo = tag.partition(":")
    vid = CHARACTER_VOICES_BY_LANG.get(lang, CHARACTER_VOICES_BY_LANG["fr"]).get(base, tag if len(tag) > 12 else None)
    return vid, vid or "main"


def synth(voice, line: dict, prev: str, nxt: str, folder: Path, voices: dict, lang: str) -> AudioSegment:
    vid, key = voice_for(line["who"], voices, lang)
    emo = EMOTIONS.get(line.get("emo") or "")
    from ..voice import prononce
    said = prononce(line["text"])[0]   # 14/12 mot réécrit pour la prononciation (sweat → swite) : nouvelle voix pour cette réplique seulement
    h = hashlib.sha1(json.dumps([line["text"] if said == line["text"] else [line["text"], said], key, line.get("emo"), getattr(voice, "cfg", {}).get("model_id", "")], ensure_ascii=False).encode()).hexdigest()[:12]   # changer de modèle = nouvelles voix
    out = folder / f"{line['who']}_{h}.mp3"
    meta = out.with_suffix(".json")
    if out.exists() and meta.exists():   # reprise : une voix déjà générée n'est pas repayée
        return AudioSegment.model_validate(json.loads(meta.read_text(encoding="utf-8")))
    if emo:
        prev = emo["context"].get(lang, emo["context"]["fr"])
    seg = voice.synthesize(line["text"], out, prev, nxt, voice_id=vid, **({"emotion": emo} if emo else {}))
    # chaque voix au même volume (une voix trop basse = inaudible)
    tmp = out.with_name(out.stem + "_n.mp3")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
         "silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-17:TP=-1.5:LRA=11", "-ar", "44100", "-b:a", "160k", tmp])
    try:
        ok = media_duration(tmp) > 0.3
    except RuntimeError:
        ok = False
    if ok:
        tmp.replace(out)
    else:   # voix muette (essai à blanc) : on garde le fichier tel quel
        tmp.unlink(missing_ok=True)
    seg = AudioSegment(path=str(out), duration=media_duration(out), words=seg.words)
    meta.write_text(seg.model_dump_json(), encoding="utf-8")
    return seg


def build(script: dict, outdir: Path, dry_run: bool = False) -> dict:
    cfg = load_config()
    lang = cfg["channel"]["language"]
    voice = get_voice(cfg, dry_run)
    vdir = outdir / "voix"
    vdir.mkdir(parents=True, exist_ok=True)
    voices = script.get("voices", {})

    short = script.get("format") == "short"   # 14/12 Bryan : les Shorts Ifstorm passent sur ce moteur (9:16, voix dès l'image 1, sous-titres)
    gap, lead = (SHORT_GAP, SHORT_LEAD) if short else (GAP, LEAD)
    flat = [ln for sc in script["scenes"] for ln in sc["lines"]]
    spoken = [ln for ln in flat if ln.get("text")]
    # 16/12 RÈGLE : une somme qu'on DOIT ou qu'il FAUT trouver (« 15 000 euros avant le 31 ») n'est jamais montrée en billets dans la main
    # (le spectateur croirait qu'il les a) : on montre le document qui la réclame (la lettre du script), sinon rien.
    debt_doc = next((l_["show"] for l_ in flat if isinstance(l_.get("show"), str) and l_["show"] not in ("money", "coin")
                     and re.search(r"«[^»]*\b(euros?|€)", l_.get("text") or "")), None)
    t = lead
    last_show = -99.0
    placed: list[tuple[float, AudioSegment, dict]] = []
    changes: list[tuple[float, str, object]] = []
    scenes = []
    for sc in script["scenes"]:
        beats = []
        meta = {k: v for k, v in sc.items() if k != "lines"}
        suite = False
        for ln in sc["lines"]:
            who = ln["who"]
            cut = auto_cut(ln, sc.get("set", ""))
            if ln.get("text"):
                i = spoken.index(ln)
                seg = synth(voice, ln, spoken[i - 1]["text"] if i else "", spoken[i + 1]["text"] if i + 1 < len(spoken) else "",
                            vdir, voices, lang)
                dur = max(seg.duration + gap, float(ln.get("min", 0.5 if short else 1.3)))
                placed.append((t, seg, ln))
            else:
                dur = float(ln.get("dur", 2.0))
                if short and not ln.get("keep"):   # Short : jamais de blanc (règle du 29/11 : aucun blanc > 0,18 s)
                    dur = min(dur, 0.6)
                elif not ln.get("keep"):   # 13/12 mesuré sur 5 min de TOI : jamais plus de ~0,6 s sans voix → action muette courte
                    dur = min(dur, 1.0)
            dur += min(float(ln.get("pause", 0)), 0.25) if not ln.get("keep") else float(ln.get("pause", 0))
            if who in ("narr", "narrateur"):   # voix off : on montre le héros (ou ln["on"]) qui vit la phrase, bouche fermée
                bt = {"who": ln.get("on", "hero"), "do": ln.get("do", "narr"), "expr": ln.get("expr", "neutral")}
            else:
                bt = {"who": who, "do": ln.get("do", "talk"), "expr": ln.get("expr")}
            txt = ln.get("text") or ""
            if who in ("narr", "narrateur") and isinstance(ln.get("show"), str) and not ln.get("show_from") and txt:   # 16/12 RÈGLE : l'objet du script arrive quand la voix le NOMME (« … L'amie de la photo » : pas la photo dès « La dernière cliente entre »)
                sents_ = [x.strip() for x in re.split(r"(?<=[.!?…])\s+", re.sub(r"\[[^\]]*\]", "", txt)) if x.strip()]
                hit_ = next((x for x in sents_ if spoken_object(x) == ln["show"] or re.search(r"\b" + re.escape(ln["show"].replace("_", " ")) + r"\b", x, re.I)), None)
                if hit_ and hit_ != sents_[0]:
                    ln = dict(ln, show_from=hit_[:40])
            obj = spoken_object(re.sub(r"\[[^\]]*\]", "", txt)) if txt and not ln.get("translate") and ln.get("auto") is not False else None   # "auto": false = seulement ce que le script demande
            if txt and obj and not ln.get("show") and not str(ln.get("do", "")).startswith(("give", "walk")) and t - last_show > 3:
                bt["show"] = obj   # 14/12 l'objet dont parle la voix est À L'IMAGE (gros plan), plus jamais seulement dit
                if who in ("narr", "narrateur") and not ln.get("show_from"):   # 16/12 RÈGLE : au moment où la voix le NOMME (« … Elle fixe ta bague » : pas la bague dès « Dans la foule »)
                    sents_ = [x.strip() for x in re.split(r"(?<=[.!?…])\s+", re.sub(r"\[[^\]]*\]", "", txt)) if x.strip()]
                    hit_ = next((x for x in sents_ if spoken_object(x) == obj), None)
                    if hit_ and sents_ and hit_ != sents_[0]:
                        ln = dict(ln, show_from=hit_[:40])
            elif txt and not ln.get("show") and not str(ln.get("do", "")).startswith(("give", "walk")) and t - last_show > 8:
                if who not in ("narr", "narrateur") and re.search(r"t[ée]l[ée]phone|portable|\bmessage", txt, re.I):
                    bt["show"] = "phone"   # TOI : on montre l'objet dont on parle, en gros plan dans la main
                elif re.search(r"\beuros?\b|\bballes\b|\bpi[èe]ces?\b|\bargent\b|\bfric\b", txt, re.I):
                    bt["show"] = "coin"   # 13/12 argent dont on parle : la pièce en gros plan dans la main (TOI en montre souvent)
            if (ln.get("show") or bt.get("show")) in ("money", "coin") and is_debt(txt):
                ln = dict(ln, show=debt_doc) if ln.get("show") else ln
                if bt.get("show") in ("money", "coin"):
                    bt["show"] = debt_doc
                if not debt_doc:
                    bt.pop("show", None)
            if isinstance(bt.get("show"), str) and bt["show"] in NOT_HANDHELD:   # 16/12 « Hier soir, à la télé » : Inès tenait une télé dans la main
                bt.pop("show")
            show_before = last_show
            if ln.get("show") or bt.get("show"):
                last_show = t
            for k in ("to", "react", "show", "board", "heights", "climb", "label", "mood", "fx", "translate", "flush", "flush_who", "translate_who", "live"):
                if ln.get(k) is not None:
                    bt[k] = ln[k]
            for r, v in (ln.get("badge") or {}).items():   # compteur d'un perso qui change pendant la réplique
                changes.append((t + float(ln.get("badge_at", 0.6)), r, v))
            txt_clean = re.sub(r"\[[^\]]*\]", "", txt)
            bt.update(start=round(t, 3), end=round(t + dur, 3))
            bt = {k: v for k, v in bt.items() if v is not None}
            narr = who in ("narr", "narrateur")
            # 14/12 Bryan : « les images ne suivent pas du tout la voix » → la voix off est un MONTAGE : un plan par phrase,
            # chaque phrase montre ce qu'elle dit (lieu raconté, action, objet, document). "montage": false pour l'empêcher.
            if isinstance(cut, dict) and isinstance(ln.get("cut"), dict) and not cut.get("from") and not cut.get("_at"):   # 16/12 RÈGLE : « Mardi midi, au resto U. Ce matin, chez Mamie… » : la phrase qui nomme le lieu ACTUEL reste ici, la coupe part à la phrase suivante
                here = [rx for rx, st_ in PLACE_SETS if st_ == sc.get("set")]
                sents = [x.strip() for x in re.split(r"(?<=[.!?…])\s+", txt_clean) if x.strip()]
                if here and len(sents) > 1 and any(re.search(rx, sents[0], re.I) for rx in here):
                    cut = dict(cut, **{"from": sents[1][:40]})
                    if (ln.get("show") or ln.get("do")) and not ln.get("show_from") and not ln.get("do_from"):   # l'objet et le geste racontés vont avec le lieu raconté
                        ln = dict(ln, show_from=sents[1][:40], do_from=sents[1][:40])
            brks = [ln.get("show_from"), ln.get("do_from"), cut.get("from") if isinstance(cut, dict) and isinstance(ln.get("cut"), dict) else None] + [o.get("from") for o in ln.get("parts") or []]
            parts = sentence_parts(txt_clean, seg, t, dur, breaks=brks) if narr and ln.get("text") and ln.get("montage", True) else [(t, t + dur, txt_clean)]
            explicit_show = bt.pop("show", None)
            autos = [{} for _ in parts] if ln.get("auto") is False else [auto_visual(st, bt.get("to") or ln.get("to"), narr or bool(cut), txt_clean) for _, _, st in parts]   # 16/12 "auto": false = seulement ce que le script demande
            _at = lambda key: next((i for i, p_ in enumerate(parts) if ln.get(key) and ln[key].lower() in p_[2].lower()), None)   # 16/12 "show_from" / "do_from" : la phrase où l'image / le geste arrive
            show_k, do_k = _at("show_from"), _at("do_from")
            if explicit_show is not None and show_k is not None:
                autos[show_k] = {k_: v_ for k_, v_ in autos[show_k].items() if k_ != "show"} | {"show": explicit_show}
            elif explicit_show is not None and not any(x.get("show") for x in autos):   # objet choisi par le script : seulement si aucune phrase n'a déjà SON image (v3 : vieille poêle d'œufs sur « un oignon »)
                free = next((x for x in autos if not x.get("show")), None)
                if free is not None:
                    free["show"] = explicit_show
            if narr:   # 15/12 chaque PHRASE qui nomme un objet le montre (« Ce matin, Mamie t'a offert sa vieille bague. » : la bague à l'image)
                ls = show_before
                ex_done = any(au.get("show") == explicit_show for au in autos)
                for (p0, _, st), au in zip(parts, autos):
                    if au.get("show"):
                        ls = p0
                    elif not au and len(parts) > 1:
                        ob = spoken_object(st)
                        if ob and isinstance(explicit_show, str) and (not ex_done or ob in ("envelope", "paper") and explicit_show == "red_letter"):   # même objet, même image (pas lettre rouge puis enveloppe)
                            ob, ex_done = explicit_show, True   # l'objet choisi par le script pour cette réplique (lettre rouge) plutôt que le générique
                        if ob and p0 - ls > 1.5:
                            au["show"] = ob; ls = p0
            in_cut = None   # (décor, beats) du plan de coupe en cours
            for k, ((p0, p1, st), au) in enumerate(zip(parts, autos)):
                pb = bt | {"start": round(p0, 3), "end": round(p1, 3), "_txt": st}
                if len(parts) > 1 and k > 0:
                    pb.pop("label", None)
                if len(parts) > 1 and k != (len(parts) - 1 if do_k is None else do_k):   # le geste / la couleur du script vont sur la DERNIÈRE phrase (la chute) ou sur "do_from", ailleurs : voix off neutre
                    pb.pop("flush", None)
                    if not au.get("do"):
                        pb["do"] = "narr"
                pb.update(au)
                po = None
                for o in ln.get("parts") or []:   # 16/12 "parts": [{"from": "Le Grand Zéphyr", "on": "zephyr", "do": "hand_out"}] : qui / quoi on voit sur CETTE phrase de la voix off
                    if o.get("from") and o["from"].lower() in st.lower():
                        po = o
                        if o.get("on"):
                            pb["who"] = o["on"]
                        pb.update({k_: v_ for k_, v_ in o.items() if k_ in ("do", "show", "expr", "to")})
                if pb.get("to") == pb.get("who"):
                    pb.pop("to", None)
                if isinstance(pb.get("show"), str) and not narr:
                    ow = owner_of(txt_clean, pb["show"], who, ln.get("to"))
                    if ow:
                        pb["show_on"] = ow
                if narr:
                    pb["_narr"] = True
                if pb.get("show"):
                    last_show = p0
                c = None
                if cut and isinstance(ln.get("cut"), dict):   # coupe explicite : toute la réplique (ou à partir de "from")
                    c = cut if (not cut.get("from") or cut["from"].lower() in " ".join(x[2] for x in parts[:k + 1]).lower()) else None
                elif narr and ln.get("cut") is not False:
                    c = auto_cut({"who": "narr", "text": st}, sc.get("set", "")) or (in_cut and in_cut[2])
                if c and c["set"] != sc.get("set"):
                    if in_cut is None or in_cut[0] != c["set"]:
                        if in_cut:
                            scenes.append(in_cut[1])
                        elif beats:
                            scenes.append(meta | ({"suite": True} if suite else {}) | {"beats": beats})
                            beats = []
                        on = c.get("on") or pb["who"]
                        if on not in (sc.get("cast") or {}) and on not in (c.get("cast") or {}) and on != "hero":   # 16/12 le perso du plan de coupe peut être amené par "cast" (Marco dans SA cuisine)
                            on = "hero"
                        slots = list((SETS.get(c["set"], {}).get("slots") or {}).keys()) or ["a"]
                        in_cut = (c["set"], {"set": c["set"], "cast": c.get("cast") or {on: slots[0]}, "cutaway": True, "beats": []}, c, on)
                    on = in_cut[3]
                    if po and po.get("on") and (po["on"] in (in_cut[1]["cast"] or {}) or po["on"] == "hero"):   # 16/12 dans le plan de coupe aussi, "parts" choisit qui on voit sur CETTE phrase (« Il refuse » → Gus)
                        on = po["on"]
                    cb = pb | {"who": on} | {kk: c[kk] for kk in ("do", "expr", "show") if kk in c and not (po and kk in po)}
                    cb.pop("to", None); cb.pop("react", None)
                    if str(cb.get("do", "")).split(":")[0] in ("handshake", "bise", "hug", "elbow", "highfive", "walk_to", "give"):
                        cb["do"] = "narr"
                    if isinstance(cb.get("show"), dict) and cb["show"].get("act"):
                        cb["show"] = cb["show"] | {"on": on}
                    in_cut[1]["beats"].append(cb)
                else:
                    if in_cut:
                        scenes.append(in_cut[1]); in_cut = None; suite = True
                    beats.append(pb)
            if in_cut:
                scenes.append(in_cut[1]); suite = True
            t += dur
        if beats:
            scenes.append(meta | ({"suite": True} if suite else {}) | {"beats": beats})
    total = round(t + 0.6, 3)
    if scenes:
        scenes[-1]["beats"][-1]["end"] = total

    base = dict(script.get("spec") or {})
    if short:
        base.update(W=1080, H=1920, captions=True, short=True, film=True)   # caméra « film » des longues (1 mouvement doux par plan, rougissements, pâleur)
    spec = stage({"scenes": scenes}, base=base)
    spec["duration"] = total
    for t0_, seg_, ln_ in placed:   # 16/12 "wear": {"facteur": "crepe"}, "wear_from": "casquette" : à partir de cette phrase et tant qu'on reste dans ce lieu, le perso porte l'objet sur la tête (la crêpe sur la casquette)
        for role_, prop_ in (ln_.get("wear") or {}).items():
            tw = t0_ + (split_time(ln_.get("text") or "", {"from": ln_["wear_from"]}, seg_) if ln_.get("wear_from") else 0.0)
            bg_ = None
            for sh_ in spec.get("shots") or []:
                if sh_["end"] <= tw + 0.05:
                    continue
                bg_ = bg_ or sh_.get("bg")
                if sh_.get("bg") != bg_:
                    break
                for c_ in sh_.get("chars") or []:
                    if c_.get("role") == role_:
                        c_["head_prop"] = prop_
    if short:   # sous-titres mot à mot (groupes de 2-3 mots, mots-clés en jaune) : le Short se comprend sans le son
        from ..anim import _norm, caption_groups
        from ..models import WordTiming
        words, keys = [], set()
        for t0, seg, ln in placed:
            if ln.get("translate"):   # réplique en langue étrangère : la bulle de traduction suffit (pas de sous-titre en VO)
                continue
            words += [WordTiming(word=w.word, start=w.start + t0, end=w.end + t0) for w in seg.words]
            keys |= {_norm(k) for k in ln.get("keys", [])}
        spec["words"] = caption_groups(words, keys)
    apply_badges(spec, script.get("badges") or {}, changes, bad=bool(script.get("badge_bad")))

    # lèvres : ouverture de bouche par rôle, calée sur l'audio réel
    n = int(total * FPS_MOUTH) + 2
    env: dict[str, list[int]] = {}
    for t0, seg, ln in placed:
        if ln["who"] in ("narr", "narrateur"):
            continue
        e = env.setdefault(ln["who"], [0] * n)
        j0 = int(round(t0 * FPS_MOUTH))
        for k, v in enumerate(mouth_env(Path(seg.path), seg.duration)):
            if j0 + k < n:
                e[j0 + k] = v
    spec["speech"] = {r: {"t0": 0, "fps": FPS_MOUTH, "env": "".join(map(str, e))} for r, e in env.items()}

    # bande son : voix posées à leur instant + bruitages d'action + musique sous la voix
    voice_wav = outdir / "voix.wav"
    inputs, chains = [], []
    for k, (t0, seg, _ln) in enumerate(placed):
        inputs += ["-i", seg.path]
        ms = int(t0 * 1000)
        chains.append(f"[{k}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms}[v{k}]")
    if placed:
        run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex",
             ";".join(chains) + ";" + "".join(f"[v{k}]" for k in range(len(placed))) + f"amix=inputs={len(placed)}:normalize=0,apad=whole_dur={total}[a]",
             "-map", "[a]", "-t", f"{total}", voice_wav])
    else:
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{total}", voice_wav])

    cues = sfx_cues_toi(spec)
    files = [(tt, sfx_file(nm, outdir / "sfx"), v) for tt, nm, v in cues]
    files = [(tt, f, v) for tt, f, v in files if f]
    style = script.get("music_style", "light_toi")   # 14/12 Bryan : la nappe sombre ne ressemble pas à TOI → fond léger et joyeux par défaut
    if not script.get("music", True):
        music = None
    elif style == "light_toi":
        music = light_toi(total, outdir / "musique.m4a")
    elif style == "sad_piano":   # 16/12 histoire émouvante (Short « Dans ta ville ») : piano triste choisi par le script
        from ..music import sad_piano
        music = sad_piano(total, outdir / "musique.m4a")
    else:
        music = pick_music(cfg, total, outdir / "musique.m4a")
    ins = ["-i", str(voice_wav)]
    filt = ["[0:a]aformat=channel_layouts=stereo,asplit=2[voix][key]"]   # 13/12 pas de compresseur sur la voix : Bryan l'a trouvée « robotique, mauvais micro » (bruit de fond remonté)
    mixes = ["[voix]"]
    for k, (tt, f, v) in enumerate(files, start=1):
        ins += ["-i", str(f)]
        ms = int(tt * 1000)
        filt.append(f"[{k}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={v:.3f},adelay={ms}|{ms}[s{k}]")
        mixes.append(f"[s{k}]")
    if music:
        m = len(files) + 1
        ins += ["-i", str(music)]
        # 13/12 mesuré sur 5 min de TOI : pas de mélodie audible, juste un fond grave ~34 dB sous la voix (nous : ~19 dB, mélodie nette) → fond très bas et adouci
        filt.append(f"[{m}:a]aformat=sample_rates=44100:channel_layouts=stereo,{'lowpass=f=7000,volume=0.05' if style == 'light_toi' else 'lowpass=f=5000,volume=0.07' if style == 'sad_piano' else 'lowpass=f=900,volume=0.025'}[mu];[mu][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[mud]")
        mixes.append("[mud]")
    else:
        filt.append("[key]anullsink")
    filt.append("".join(mixes) + f"amix=inputs={len(mixes)}:normalize=0:duration=first,pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1[out]")
    audio = outdir / "audio.m4a"
    raw = outdir / "mix_brut.wav"
    run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(filt), "-map", "[out]", "-ar", "44100", "-t", f"{total}", raw])
    # volume final -14 LUFS comme TOI, par un simple gain + limiteur (le loudnorm dynamique pompait le souffle entre les mots)
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    mi = re.findall(r"I:\s+(-?[\d.]+) LUFS", meas)
    gain = max(-12.0, min(12.0, -14.0 - float(mi[-1]))) if mi else 0.0
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.89:attack=5:release=60:level=disabled",
         "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-t", f"{total}", audio])
    raw.unlink(missing_ok=True)

    (outdir / "spec.json").write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    (outdir / "minutage.json").write_text(json.dumps([{"t": round(t0, 2), "who": ln["who"], "text": ln["text"], "dur": round(s.duration, 2)}
                                                       for t0, s, ln in placed], ensure_ascii=False, indent=1), encoding="utf-8")
    log.info("Longue auto : %.1f s, %d plans, %d répliques, %d bruitages", total, len(spec["shots"]), len(placed), len(files))
    return spec


def fmt(v):
    """1000000 → « 1 000 000 » (comme TOI)."""
    return f"{v:,}".replace(",", " ") if isinstance(v, int) else v


def apply_badges(spec: dict, start: dict, changes: list, bad: bool = False) -> None:
    """Badge au-dessus de chaque perso (la règle du concept chiffrée) : valeur du moment, et changement animé
    (le chiffre défile + « -100 » rouge qui monte) dans le plan où il arrive."""
    if not start:
        return
    changes = sorted(changes, key=lambda x: x[0])
    def value(role, t):
        v = start.get(role)
        for tc, r, nv in changes:
            if r == role and tc <= t:
                v = nv
        return v
    for s in spec["shots"]:
        for c in s.get("chars", []):
            r = c.get("role")
            if r not in start:
                continue
            v0 = value(r, s["start"])
            c["badge"] = fmt(v0)
            ch = [(tc, nv) for tc, rr, nv in changes if rr == r and s["start"] < tc < s["end"]]
            if ch:
                tc, nv = ch[0]
                c["badge_to"], c["badge_at"] = fmt(nv), round(tc - s["start"], 2)
                try:
                    d = float(nv) - float(v0)
                    c["badge_delta"] = ("+" if d > 0 else "-") + f"{abs(d):,.0f}".replace(",", " ")
                    c["badge_red"] = d > 0 if bad else d < 0   # 16/12 compteur « du mal fait » (badge_bad) : monter = rouge
                    if bad:
                        c["badge_bad"] = True
                except (TypeError, ValueError):
                    pass
            elif isinstance(v0, (int, float)) and isinstance(start.get(r), (int, float)) and (v0 > start[r] if bad else v0 < start[r]):
                c["badge_red"] = True


def sfx_cues_toi(spec: dict) -> list[tuple[float, str, float]]:
    """Bruitages discrets façon TOI : pas sur chaque coupe, seulement quand il se passe quelque chose."""
    cues = []
    for s in spec["shots"]:
        t0 = float(s["start"])
        for c in s.get("chars", []):
            a = c.get("action")
            if a == "walk" and c.get("path"):
                cues.append((t0 + 0.1, "footsteps", 0.25))
            if a in ("shock", "panic") and s.get("framing") in ("extreme", "closeup"):
                cues.append((t0 + 0.02, "impact", 0.35))
            if a == "laugh":
                cues.append((t0 + 0.05, "pop", 0.15))
            if c.get("hold_seq") or c.get("reach"):
                cues.append((t0 + 0.6, "cash", 0.3))
        if s.get("paper") or s.get("framing") == "insert":
            cues.append((t0, "whoosh", 0.22))
        if s.get("show") == "phone":
            cues.append((t0 + 0.2, "notif", 0.3))
    out, last = [], -9.0
    for tt, nm, v in sorted(cues):
        if tt - last >= 1.2:
            out.append((round(tt, 3), nm, v))
            last = tt
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("outdir")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    script = json.loads(Path(a.script).read_text(encoding="utf-8"))
    if script.get("realisateur", True) and not a.dry_run and os.environ.get("ANTHROPIC_API_KEY"):
        # 14/12 étape RÉALISATEUR : Claude met en scène chaque réplique (gestes, objets, déplacements) avant les règles automatiques
        from .realisateur import realise
        rp = out / "script_realise.json"
        if rp.exists():   # déjà fait (relance) : on garde la même mise en scène
            script = json.loads(rp.read_text(encoding="utf-8"))
        else:
            script = realise(script)
            rp.write_text(json.dumps(script, ensure_ascii=False, indent=1), encoding="utf-8")
    # 15/12 CONTRÔLE DE COHÉRENCE avant toute voix : chaque phrase doit être comprise par un spectateur sans contexte
    # (ce dont elle parle a été montré ou dit avant, enchaînement, règles de l'histoire, mise en scène qui n'invente rien).
    from .coherence import controle, controle_local, rapport
    if script.get("coherence", True):
        full = not a.dry_run and os.environ.get("ANTHROPIC_API_KEY")
        pb = controle(script) if full else controle_local(script)
        (out / "coherence.md").write_text(rapport(pb) + "\n", encoding="utf-8")
        print(rapport(pb))
        if pb and not a.dry_run:
            raise SystemExit("Script refusé : corriger les problèmes de cohérence (coherence.md) avant les voix.")
    build(script, out, a.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
