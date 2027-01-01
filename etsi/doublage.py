"""Piste audio doublée d'une LONGUE Ifstorm déjà montée (22/12, test espagnol) : même image, mêmes bruitages, autre langue.

    python -m etsi.doublage .github/doublage.json dossier            → traduction + devis (0 crédit ElevenLabs)
    python -m etsi.doublage .github/doublage.json dossier --voix     → voix + piste (seulement si les crédits suffisent)
    … --dry-run                                                      → sans Claude ni ElevenLabs (texte français, voix muette)

Le JSON : {"nom", "lang": "es", "minutage": chemin, "fond": chemin (musique + bruitages SANS voix, durée exacte de la vidéo),
"voix": {rôle: F|FA|G|H|V|id}, "personnages": {rôle: "qui c'est"}, "lignes": traduction relue (facultatif : [texte, …] ou [{fr, trad}, …], « fr » bloque les voix si l'histoire a changé depuis)}.
Facultatif : "robots": {rôle: dose} (même effet que la piste française, scripts/blender/voix_robot.py), "robots_sauf": [n° de réplique sans effet],
"tons": {rôle: demi-tons} (voix d'enfant : une voix jeune remontée, comme VOIX_ENFANT de scripts/blender/leo.py ; ne change pas la durée),
"essai": [n° de réplique] (ne paie que ces répliques, pour choisir les voix), "ecoute": true (Whisper réécoute les voix nouvelles, sans crédit).
"fond_pret": true si le fond sort de 6_longue.py (volume final, déjà baissé sous les voix) : seul le volume des voix est réglé.
"segments": [[début, fin], …] (secondes de la longue, dans l'ordre du Short) + "court": nom → piste d'un Short tiré de la longue :
seules ses répliques sont payées (celles déjà dites pour la longue ou un autre Short ne coûtent rien) ; le fond est coupé pareil,
sauf "fond_coupe": true (fond du Short déjà monté). "partielles": {n° de réplique: texte} pour une réplique coupée au mot par le Short.
Sans « fond » : la piste sort avec les voix seules, pour contrôle ; relancée avec le fond, elle ne repaie rien.
Minutage accepté : liste [{t, dur, who, text}] (longue_auto), {"duree", "lignes": [{t0, t1, qui, texte}]} (Blender),
{"duration", "lines": [{start, end, who, text}]} (voix_main) ou [{debut, fin, qui, texte}] (repliques.json des longues par chapitres).

Le doublage automatique de YouTube ne fait que l'anglais depuis le français : les autres langues s'importent à la main
dans Studio > Langues > langue > Audio > Ajouter (pas d'API).
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from pydantic import BaseModel

from .config import Config, load_config
from .models import AudioSegment, WordTiming
from .subtitles import build_srt
from .utils import media_duration, run
from .voice import EMOTIONS, get_voice, strip_emotion_tags

LANGUES = {"es": "espagnol d'Amérique latine neutre (tuteo, jamais « vosotros » ni « vos »)",
           "en": "anglais américain parlé, naturel, phrases courtes"}
# Voix natives par langue. Choisies le 22/12 d'après leur fiche ElevenLabs, PAS ENCORE ÉCOUTÉES : à valider au 1er essai.
VOIX = {"es": {
    "main": "YKUjKbMlejgvkOZlnnvt",   # Alejandro Ballesteros : Mexicain vif et chaleureux (narrateur + héros)
    "F": "zJtOCbdQjTZt7YZtkRDP",      # Natalia : juvénile, doublage
    "FA": "4SvoAvHFF1wAZU7uCg9D",     # Guadalupe : femme d'âge mûr, expressive
    "G": "15bJsujCI3tcDWeoZsQP",      # Santiago : jeune Latino-Américain
    "H": "MS8Qo3Hvu9TAfl6zv8lS",      # Ernesto : homme, dessin animé
    "V": "w1rsvPqUG3rlqfR8qlTU",      # Lalo : grand-père
}, "en": {   # 29/12, d'après leur fiche, PAS ENCORE ÉCOUTÉES
    "main": "TX3LPaxmHKxFdv7VOQHJ",   # Liam : jeune Américain énergique, créateur vidéo (narrateur + héros)
    "F": "vGfq3y2g8QTWjuUhrNYc",      # Yuria : jeune femme vive, pleine d'esprit
    "FA": "8fwYhwfiWkLjR4FKLHSQ",     # Elise Hart : femme d'âge mûr, chaleureuse
    "G": "6IwYbsNENZgAB1dtBZDp",      # Jett : jeune homme, un peu bagarreur
    "H": "rLl4PSDTzX3VHL4wjSFI",      # Jesse : homme chaleureux, dessin animé
    "V": "KTPVrSVAEUSJRClDzBw7",      # Cowboy Bob : homme âgé
}}
PRINCIPAUX = {"narr", "hero", "main"}
ETIRE_MAX = 1.25        # accélération max d'une réplique (au-delà, la voix devient artificielle)
CAR_PAR_S = 14.5        # débit réel mesuré le 29/12, pauses resserrées (en 14,8 ; es 16,2) ; 17 laissait passer des répliques à ×1,5
CAR_PAR_S_RECIT = 17.5  # phrases d'au moins 40 caractères du narrateur : 18 mesuré le 31/12 sur « PEUR », en et es ; les autres voix 13 à 17
PAUSE_MIN = 0.14        # silence gardé entre deux phrases quand une réplique déborde de son plan
COUT_CAR = 0.52         # crédits par caractère en eleven_v4, mesuré : 0,52 (« Dernier humain » es), 0,46 (« PEUR » fr)
RESERVE_JOUR = 850      # 1 Short Ifstorm par jour depuis le 31/12 : 1 200 caractères × 0,52 = 640 crédits, plus les reprises


class Ligne(BaseModel):
    n: int
    text: str


class Traduction(BaseModel):
    lignes: list[Ligne]


def lire_minutage(data, duree: float | None = None) -> tuple[list[dict], float | None]:
    """→ [{n, t, fin, who, text}], durée de la vidéo (None si le fichier ne la donne pas)."""
    if isinstance(data, dict):
        duree = duree or data.get("duree") or data.get("duration")
        data = data.get("lignes") or data.get("lines") or []
    out = []
    for x in data:
        t = float(next(x[k] for k in ("t", "t0", "start", "debut") if k in x))
        fin = next((x[k] for k in ("t1", "end", "fin") if k in x), None)
        fin = float(fin) if fin is not None else t + float(x["dur"])
        out.append({"t": t, "fin": fin, "who": x.get("who") or x.get("qui"), "emo": x.get("emo"),
                    "text": x.get("text") or x.get("texte")})
    out.sort(key=lambda x: x["t"])
    return [{"n": i, **x} for i, x in enumerate(out)], duree


def creneaux(lignes: list[dict], duree: float) -> list[float]:
    """Temps disponible pour chaque réplique : jusqu'au début de la suivante (petite respiration gardée)."""
    suites = [x["t"] for x in lignes[1:]] + [duree]
    return [max(0.3, s - x["t"] - 0.06) for x, s in zip(lignes, suites)]


def traduire(cfg: Config, lignes: list[dict], places: list[float], lang: str, persos: dict) -> list[str]:
    from .llm import ask_structured

    system = ("Tu es adaptateur-dialoguiste : tu écris le doublage d'histoires animées YouTube « Et si tu… ? » "
              "(le spectateur est le héros). Tu écris pour l'oreille, comme un créateur natif, jamais mot à mot.")
    data = [{"n": x["n"], "qui": x["who"], "max": max(6, int(p * CAR_PAR_S)), "text": x["text"]}
            for x, p in zip(lignes, places)]
    prompt = (f"Langue : {LANGUES.get(lang, lang)}.\nPersonnages : {json.dumps(persos, ensure_ascii=False)}\n"
              "L'image ne change pas : chaque réplique garde son sens et ce qu'elle montre. « max » = nombre de caractères "
              "à ne pas dépasser (sinon la voix doit accélérer) ; raccourcis la tournure plutôt que de perdre l'idée. "
              "Garde les balises d'émotion anglaises entre crochets ([whispers]…). Tutoiement. Accorde selon le "
              "personnage qui parle et à qui. Nombres écrits comme ils se disent. Garde les noms propres. Même nombre de lignes, "
              f"mêmes « n ».\n\n{json.dumps(data, ensure_ascii=False)}")
    res = {x.n: x.text.strip() for x in ask_structured(cfg, system, prompt, Traduction).lignes}
    manque = [x["n"] for x in lignes if not res.get(x["n"])]
    if manque:
        raise SystemExit(f"Traduction incomplète, répliques manquantes : {manque}")
    return [res[x["n"]] for x in lignes]


def debit(texte: str, qui: str | None) -> float:
    return CAR_PAR_S_RECIT if qui in PRINCIPAUX and len(strip_emotion_tags(texte)) >= 40 else CAR_PAR_S


def devis(textes: list[str], places: list[float], faites: int = 0, qui: list[str] | None = None) -> tuple[int, list[int]]:
    """(crédits restant à payer, répliques trop longues pour leur créneau)."""
    longues = [i for i, (t, p, w) in enumerate(zip(textes, places, qui or [None] * len(textes)))
               if len(strip_emotion_tags(t)) / debit(t, w) > p * ETIRE_MAX]
    return math.ceil((sum(map(len, textes)) - faites) * COUT_CAR), longues


def perimees(lignes: list[dict], relu: list) -> list[int]:
    """Répliques dont le texte français a changé depuis la traduction (lignes relues données avec leur « fr »)."""
    def norme(s: str) -> str:
        return re.sub(r"\W", "", strip_emotion_tags(s or "").lower())
    return [x["n"] for x, r in zip(lignes, relu) if isinstance(r, dict) and r.get("fr") and norme(r["fr"]) != norme(x["text"])]


def credits_ok(besoin: int, sub: dict, now: float | None = None) -> tuple[bool, str]:
    """Les crédits doivent couvrir la piste ET les Shorts quotidiens Ifstorm + Absurville jusqu'au renouvellement."""
    now = now or time.time()
    reste = max(0, int(sub.get("character_limit", 0)) - int(sub.get("character_count", 0)))
    fin = sub.get("next_character_count_reset_unix") or now + 30 * 86400   # date inconnue : un mois entier de réserve
    jours = max(0, int((fin - now) // 86400) + 1)
    reserve, marge = jours * RESERVE_JOUR, int(besoin * 1.1)
    ok = reste >= marge + reserve
    return ok, (f"Crédits : {reste} restants ; piste ≈ {besoin} (+10 % de marge) ; réserve des Shorts {jours} j × "
                f"{RESERVE_JOUR} = {reserve}. " + ("OK." if ok else f"STOP : il manque {marge + reserve - reste}, aucune voix lancée."))


def garder(lignes: list[dict], segments: list[list[float]], partielles: set[int] = frozenset()) -> tuple[list[int], list[dict], float]:
    """Short tiré d'une longue : (positions gardées, répliques recalées sur le temps du Short, durée du Short)."""
    pos, out, t0 = [], [], 0.0
    for a, b in segments:
        if b <= a:
            raise SystemExit(f"Segment invalide : {a} → {b}")
        for i, x in enumerate(lignes):
            dedans = min(b, x["fin"]) - max(a, x["t"])
            if dedans > 0.15:
                if (x["t"] < a - 0.15 or x["fin"] > b + 0.15) and x["n"] not in partielles:
                    raise SystemExit(f"La coupe {a} → {b} tombe au milieu de la réplique {x['n']} ({x['t']:.2f} → {x['fin']:.2f}).")
                pos.append(i)
                out.append({**x, "t": max(t0, t0 + x["t"] - a), "fin": t0 + min(b, x["fin"]) - a})
        t0 += b - a
    return pos, out, round(t0, 3)


def couper(fond: Path, segments: list[list[float]], out: Path) -> Path:
    """Même coupe que l'image, avec 8 ms de fondu à chaque raccord (pas de clic)."""
    f = [f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={b - a - 0.008:.3f}:d=0.008[s{i}]"
         for i, (a, b) in enumerate(segments)]
    f.append("".join(f"[s{i}]" for i in range(len(segments))) + f"concat=n={len(segments)}:v=0:a=1[o]")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", fond, "-filter_complex", ";".join(f), "-map", "[o]", "-ar", "48000", out])
    return out


def id_voix(who: str, voix: dict, lang: str) -> str:
    table = VOIX.get(lang, {})
    tag = str(voix.get("main", "main") if who in PRINCIPAUX else voix.get(who, "G")).partition(":")[0]
    vid = table.get(tag, tag if len(tag) > 12 else None)
    if not vid:
        raise SystemExit(f"Pas de voix {lang} pour « {who} » ({tag}) : la choisir avant de lancer.")
    return vid


def cache_voix(dossier: Path, texte: str, vid: str, emo: str | None, modele: str) -> Path:
    h = hashlib.sha1(json.dumps([texte, vid, emo, modele], ensure_ascii=False).encode()).hexdigest()[:14]
    return dossier / f"{h}.mp3"


def deja_payee(mp3: Path) -> bool:
    return mp3.exists() and mp3.with_suffix(".json").exists()


def dire(voice, texte: str, vid: str, emo: str | None, mp3: Path) -> AudioSegment:
    meta = mp3.with_suffix(".json")
    if deja_payee(mp3):
        return AudioSegment.model_validate({**json.loads(meta.read_text(encoding="utf-8")), "path": str(mp3)})
    e = EMOTIONS.get(emo or "")
    seg = voice.synthesize(texte, mp3, voice_id=vid, **({"emotion": e} if e else {}))
    meta.write_text(seg.model_dump_json(), encoding="utf-8")
    return seg


def bords(path: str, duree: float) -> tuple[float, float]:
    """Début et fin réels de la voix (silences du fichier ôtés). Voix muette (essai à blanc) : tout le fichier."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "silencedetect=noise=-45dB:d=0.05", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    s = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
    f = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    a = f[0] if s and f and s[0] <= 0.01 else 0.0
    b = s[-1] if s and (len(f) < len(s) or f[-1] >= duree - 0.03) and s[-1] > a else duree
    return (max(0.0, a - 0.02), min(duree, b + 0.04)) if b - a > 0.1 else (0.0, duree)


def pauses(path: str, a: float, b: float, trop: float) -> list[tuple[float, float]]:
    """Morceaux à garder pour gagner « trop » secondes en raccourcissant d'abord les silences : moins de voix accélérée."""
    if trop <= 0.02:
        return [(a, b)]
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "silencedetect=noise=-38dB:d=0.15", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    s = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
    f = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    trous = [(p, q) for p, q in zip(s, f) if a < p and q < b and q - p > PAUSE_MIN]
    part = min(1.0, trop / max(1e-6, sum(q - p - PAUSE_MIN for p, q in trous)))
    out, debut = [], a
    for p, q in trous:
        ote = (q - p - PAUSE_MIN) * part / 2
        out.append((debut, (p + q) / 2 - ote))
        debut = (p + q) / 2 + ote
    return out + [(debut, b)]


def en_robot(wav: Path, dose: float) -> None:
    """Même voix de robot que la piste française (scripts/blender/voix_robot.py), posée sur une réplique déjà calée."""
    dossier = str(Path(__file__).resolve().parents[1] / "scripts/blender")
    if dossier not in sys.path:
        sys.path.append(dossier)
    import numpy as np
    from voix_robot import SR, lire, robot

    x = robot(lire(str(wav)), dose).astype(np.float32)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(wav)],
                   input=x.tobytes(), check=True)


def lufs(son: Path) -> float | None:
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(son), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    mes = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(mes[-1]) if mes else None


def ecouter(segs: list[AudioSegment], textes: list[str], ns: list[int], lang: str) -> list[str]:
    """Whisper réécrit ce qu'il entend dans chaque voix : balise lue à voix haute, mot avalé, mauvaise langue."""
    import difflib
    import unicodedata

    import numpy as np
    from faster_whisper import WhisperModel

    def norme(s: str) -> str:
        return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())

    modele, res = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8"), []
    for n, seg, t in zip(ns, segs, textes):
        dit = strip_emotion_tags(t)
        # lu par ffmpeg : l'ouverture de fichier de faster-whisper casse avec les versions récentes de PyAV
        son = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(seg.path), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        entendu = " ".join(s.text.strip() for s in modele.transcribe(np.frombuffer(son, np.float32), language=lang, beam_size=5,
                                                                     condition_on_previous_text=False)[0])
        score = difflib.SequenceMatcher(None, norme(dit), norme(entendu)).ratio()
        if score < 0.85:
            res.append(f"écoute {n} ({score:.2f}) : « {dit} » entendu « {entendu} »")
    return [f"Réécoute : {len(segs)} voix, {len(res)} à vérifier."] + res


def piste(segs: list[AudioSegment], lignes: list[dict], places: list[float], fond: Path | None, duree: float,
          out: Path, nom: str, robots: dict[int, float] | None = None, fond_pret: bool = False, tons: dict[int, float] | None = None) -> tuple[Path, list[WordTiming], list[str]]:
    """Pose chaque voix à l'instant de la réplique française, ajoute le fond, renvoie (piste, mots, avertissements)."""
    calees = out / "calees"
    calees.mkdir(exist_ok=True)
    mots, soucis, entrees, filtres = [], [], [], []
    for i, (seg, x, place) in enumerate(zip(segs, lignes, places)):
        a, b = bords(seg.path, media_duration(seg.path))
        bouts = pauses(seg.path, a, b, b - a - place)
        vite = max(1.0, sum(q - p for p, q in bouts) / place)
        if vite > ETIRE_MAX:
            soucis.append(f"réplique {x['n']} ({x['t']:.1f} s) : ×{vite:.2f}, texte à raccourcir")
        w = calees / f"{i:03d}.wav"
        k = 2 ** ((tons or {}).get(x["n"], 0) / 12)
        hauteur = f"aresample=48000,asetrate={round(48000 * k)},aresample=48000,atempo={1 / k:.5f}," if k != 1 else ""
        tempo = hauteur + ",".join(["atempo=2.0"] * int(vite > 2) + [f"atempo={vite / (2 if vite > 2 else 1):.4f}"])
        choix = "+".join(f"between(t,{p:.4f},{q:.4f})" for p, q in bouts)
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", seg.path, "-af",
             f"asetnsamples=64,aselect='{choix}',asetpts=N/SR/TB,{tempo},loudnorm=I=-17:TP=-1.5:LRA=11,aresample=48000,atrim=0:{place:.3f}", "-ac", "1", w])
        if (robots or {}).get(x["n"]):
            en_robot(w, robots[x["n"]])
        def ou(s: float, bouts=bouts) -> float:   # instant du fichier → instant dans la réplique montée
            return sum(max(0.0, min(s, q) - p) for p, q in bouts)
        mots += [WordTiming(word=m.word, start=round(x["t"] + ou(m.start) / vite, 3),
                            end=round(x["t"] + max(0.05, ou(m.end)) / vite, 3)) for m in seg.words]
        entrees.append((w, x["t"]))
    # voix posées par paquets : une seule commande à 240 entrées serait lente et fragile
    bandes = []
    for k in range(0, len(entrees), 40):
        lot, bande = entrees[k:k + 40], calees / f"bande_{k:03d}.wav"
        ins = [y for w, _ in lot for y in ("-i", str(w))]
        filtres = [f"[{j}:a]adelay={round(t * 1000)}:all=1[v{j}]" for j, (_, t) in enumerate(lot)]
        run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(filtres) + ";"
             + "".join(f"[v{j}]" for j in range(len(lot))) + f"amix=inputs={len(lot)}:normalize=0,apad=whole_dur={duree}[a]",
             "-map", "[a]", "-t", f"{duree}", bande])
        bandes.append(bande)
    ins = [y for b in bandes for y in ("-i", str(b))]
    n, brut, final = len(bandes), out / "brut.wav", out / f"{nom}.m4a"
    entree_fond = ["-i", fond] if fond else ["-f", "lavfi", "-t", f"{duree}", "-i", "anullsrc=r=48000:cl=stereo"]
    voix_f = "".join(f"[{j}:a]" for j in range(n)) + f"amix=inputs={n}:normalize=0,aformat=channel_layouts=stereo"
    fond_f = f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={duree}"
    limite = "alimiter=limit=0.79:attack=5:release=60:level=disabled"
    if fond and fond_pret:
        # fond déjà au volume final et déjà baissé sous les voix françaises : on ne règle que les voix, jusqu'à -14 LUFS au total
        gain = 2.5
        for _ in range(4):
            run(["ffmpeg", "-y", "-loglevel", "error", *ins, *entree_fond, "-filter_complex",
                 f"{voix_f},volume={gain:.2f}dB[v];{fond_f}[f];[v][f]amix=inputs=2:normalize=0,{limite}[o]",
                 "-map", "[o]", "-ar", "48000", "-t", f"{duree}", brut])
            ecart = -14.0 - (lufs(brut) or -14.0)
            if abs(ecart) < 0.15:
                break
            gain = max(-12.0, min(12.0, gain + ecart))
        finition = "anull"
    else:
        run(["ffmpeg", "-y", "-loglevel", "error", *ins, *entree_fond, "-filter_complex",
             f"{voix_f},asplit=2[v][k];{fond_f}[f];"
             "[f][k]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=350[fd];[v][fd]amix=inputs=2:normalize=0[o]",
             "-map", "[o]", "-ar", "48000", "-t", f"{duree}", brut])
        # -14 LUFS par simple gain + limiteur (le loudnorm dynamique fait pomper le souffle, retour de Bryan 13/12)
        mes = lufs(brut)
        gain = max(-12.0, min(12.0, -14.0 - mes)) if mes is not None else 0.0
        finition = f"volume={gain:.2f}dB,{limite}"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", brut, "-af", finition, "-c:a", "aac", "-b:a", "192k", "-t", f"{duree}", final])
    brut.unlink()
    return final, mots, soucis


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("demande")
    ap.add_argument("dossier")
    ap.add_argument("--voix", action="store_true", help="générer les voix (dépense des crédits ElevenLabs)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    d, out = json.loads(Path(a.demande).read_text(encoding="utf-8")), Path(a.dossier)
    (out / "voix").mkdir(parents=True, exist_ok=True)
    lang, nom = d.get("lang", "es"), f"{d['nom']}_{d.get('lang', 'es')}"
    if lang not in VOIX:
        raise SystemExit(f"Langue « {lang} » pas encore prête : ajouter ses voix dans etsi/doublage.py.")
    lignes, duree = lire_minutage(json.loads(Path(d["minutage"]).read_text(encoding="utf-8")))
    segments, partielles = d.get("segments"), {int(k): v for k, v in d.get("partielles", {}).items()}
    if d.get("fond") and Path(d["fond"]).exists() and not (segments and d.get("fond_coupe")):
        duree = media_duration(d["fond"])   # le fond a la durée exacte de la vidéo publiée
    duree = duree or lignes[-1]["fin"] + 0.5
    places = creneaux(lignes, duree)
    base = load_config()
    cfg = Config(copy.deepcopy(dict(base)))
    cfg["channel"]["language"] = lang

    trad = out / f"{nom}.lignes.json"
    relu = Path(d["lignes"]) if d.get("lignes") else trad
    vieilles: list[int] = []
    if relu.exists():
        lu = json.loads(relu.read_text(encoding="utf-8"))
        textes = [x["trad"] if isinstance(x, dict) else x for x in lu]
        if len(textes) != len(lignes):
            raise SystemExit(f"{relu} : {len(textes)} répliques pour {len(lignes)} dans le minutage.")
        vieilles = perimees(lignes, lu)
    else:
        textes = [x["text"] for x in lignes] if a.dry_run else traduire(base, lignes, places, lang, d.get("personnages", {}))
    trad.write_text(json.dumps([{**x, "trad": t} for x, t in zip(lignes, textes)], ensure_ascii=False, indent=1), encoding="utf-8")

    if segments:
        choix, lignes, duree = garder(lignes, segments, set(partielles))
        if d.get("fond_coupe") and d.get("fond") and Path(d["fond"]).exists():
            duree = media_duration(d["fond"])   # le Short finit souvent par un vote sans voix
        textes, places = [partielles.get(x["n"], textes[i]) for i, x in zip(choix, lignes)], creneaux(lignes, duree)
        vieilles = [n for n in vieilles if n in {x["n"] for x in lignes}]
        nom += f"_{re.sub(r'[^a-z0-9]+', '-', str(d.get('court', 'short')).lower())}"
        if d.get("fond") and Path(d["fond"]).exists() and not d.get("fond_coupe"):
            d["fond"] = str(couper(Path(d["fond"]), segments, out / "fond_court.wav"))
    if d.get("essai"):
        choix = [i for i, x in enumerate(lignes) if x["n"] in set(d["essai"])]
        lignes, textes, places = ([y[i] for i in choix] for y in (lignes, textes, places))
        nom += "_essai"
    sauf = set(d.get("robots_sauf", []))
    robots = {x["n"]: float(d.get("robots", {}).get(x["who"], 0)) for x in lignes if x["n"] not in sauf}

    modele = "essai" if a.dry_run else str(base.get_path("voice.model_id", ""))
    ids = [id_voix(x["who"], d.get("voix", {}), lang) for x in lignes]
    fichiers = [cache_voix(out / "voix", t, v, x["emo"], modele) for t, v, x in zip(textes, ids, lignes)]
    neuves = [i for i, f in enumerate(fichiers) if not deja_payee(f)]
    paye = sum(len(t) for t, f in zip(textes, fichiers) if deja_payee(f))
    besoin, longues = devis(textes, places, paye, [x["who"] for x in lignes])
    longues = [i for i in longues if i in neuves]   # une voix déjà payée a sa vraie durée, contrôlée au montage
    bilan = [f"{len(lignes)} répliques, {duree:.0f} s, {lang} : ≈ {besoin} crédits à dépenser ({paye} caractères déjà payés)."]
    if vieilles:
        bilan.append(f"Texte français modifié depuis la traduction, à retraduire : {vieilles}")
    if longues:
        bilan.append("Trop longues pour leur créneau (à raccourcir) : " + ", ".join(f"{lignes[i]['n']} ({lignes[i]['t']:.1f} s)" for i in longues))
    code = 0
    if a.voix or a.dry_run:
        fond = Path(d["fond"]) if d.get("fond") else None
        if fond and not fond.exists():
            raise SystemExit(f"« fond » introuvable : {fond}")
        ok = True
        if not a.dry_run:
            if vieilles:
                ok = False
                bilan.append("STOP : la traduction ne correspond plus à l'histoire, aucune voix lancée.")
            elif longues and not d.get("forcer"):
                ok = False
                bilan.append("STOP : raccourcir ces répliques avant de payer les voix.")
            elif besoin:
                from .credits import subscription

                ok, msg = credits_ok(besoin, subscription(os.environ["ELEVENLABS_API_KEY"]))
                bilan.append(msg)
        if ok:
            voice = get_voice(cfg, a.dry_run)
            segs = [dire(voice, t, v, x["emo"], f) for t, v, x, f in zip(textes, ids, lignes, fichiers)]
            final, mots, soucis = piste(segs, lignes, places, fond, duree, out, nom, robots, d.get("fond_pret") is True,
                                       {x["n"]: float(d.get("tons", {}).get(x["who"], 0)) for x in lignes})
            build_srt([m.model_copy(update={"word": strip_emotion_tags(m.word)}) for m in mots if strip_emotion_tags(m.word).strip()],
                      out / f"{nom}.srt")
            bilan.append(f"Piste prête : {final.name} ({media_duration(final):.2f} s pour {duree:.2f} s).")
            if not fond:
                bilan.append("VOIX SEULES : il manque le fond (musique + bruitages sans voix, à la durée exacte de la vidéo), ne pas publier.")
            bilan += soucis
            if d.get("ecoute") and neuves and not a.dry_run:
                bilan += ecouter([segs[i] for i in neuves], [textes[i] for i in neuves], [lignes[i]["n"] for i in neuves], lang)
        else:
            code = 1
    texte = "\n".join(bilan)
    (out / f"{nom}.bilan.md").write_text(texte + "\n", encoding="utf-8")
    print(texte)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(texte.replace("\n", "  \n") + "\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
