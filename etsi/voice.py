"""Étape 3 : voix off ElevenLabs (avec horodatage mot à mot pour les sous-titres)."""

from __future__ import annotations

import base64
import json
import os
import re
import shutil
import time
from pathlib import Path

import requests

from .config import Config
from .models import AudioSegment, WordTiming
from .utils import log, media_duration, run

API = "https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps"
# 12/12 (Bryan : « la voix off n'a pas assez d'émotion ») : Eleven v4 joue les balises d'émotion écrites dans le
# texte, en anglais minuscule entre crochets : « [curious] Dans ton garage… [whispers] Tu regardes… [gasps] [shouting]
# Ta rue est INONDÉE ! ». Elles ne sont ni affichées (sous-titres) ni envoyées aux anciens modèles.
EMO_TAG_RE = re.compile(r"\[[a-z][a-z '-]*\]\s*")
TAG_MODELS = ("eleven_v3", "eleven_v4")


# 14/12 Bryan : « "tu as 19 ans, un souhait de verre", c'est quoi un souhait de verre ? » → la voix lisait « sweat vert » à la
# française. Dictionnaire de prononciation : le mot est RÉÉCRIT pour la voix seulement (sous-titres et script gardent l'orthographe).
PRONONCE_FR = {
    r"\bsweats?\b": "swite", r"\bhoodies?\b": "houdi", r"\bstreamers?\b": "strimeur", r"\bstream\b": "strime",
    r"\bfeat\b": "fite", r"\bmeeting\b": "mitingue", r"\bcrush\b": "creuche",
    r"\bchallenge\b": "tchalènje", r"\btalk-show\b": "tok-cho",
}


def prononce(text: str) -> tuple[str, dict[str, str]]:
    """Texte réécrit pour la voix + table mot réécrit → mot d'origine (pour remettre l'orthographe dans les sous-titres)."""
    back: dict[str, str] = {}
    for rx, say in PRONONCE_FR.items():
        def rep(m, say=say):
            back[say.lower()] = m.group(0)
            return say
        text = re.sub(rx, rep, text, flags=re.I)
    return text, back


def strip_emotion_tags(text: str) -> str:
    return re.sub(r"\s{2,}", " ", EMO_TAG_RE.sub("", text)).strip()


def _words_from_alignment(alignment: dict) -> list[WordTiming]:
    chars = alignment.get("characters") or []
    starts = alignment.get("character_start_times_seconds") or []
    ends = alignment.get("character_end_times_seconds") or []
    words: list[WordTiming] = []
    buf, w_start, w_end, depth = "", None, None, 0
    for ch, s, e in zip(chars, starts, ends):
        if ch == "[":   # balise d'émotion v4 : jamais un mot affiché
            depth += 1
            continue
        if depth:
            depth -= ch == "]"
            continue
        if ch.isspace():
            if buf:
                words.append(WordTiming(word=buf, start=w_start, end=w_end))
            buf, w_start = "", None
            continue
        if w_start is None:
            w_start = s
        buf += ch
        w_end = e
    if buf:
        words.append(WordTiming(word=buf, start=w_start, end=w_end))
    return words


def estimate_word_timings(text: str, duration: float) -> list[WordTiming]:
    """Répartit les mots proportionnellement à leur longueur (utilisé sans horodatage réel)."""
    tokens = text.split()
    if not tokens:
        return []
    weights = [len(t) + 2 + (4 if re.search(r"[.!?…]$", t) else 0) for t in tokens]
    total = sum(weights)
    t, out = 0.0, []
    for tok, w in zip(tokens, weights):
        d = duration * w / total
        out.append(WordTiming(word=tok, start=round(t, 3), end=round(t + d * 0.92, 3)))
        t += d
    return out


class ElevenLabsVoice:
    def __init__(self, cfg: Config):
        self.cfg = cfg.section("voice")
        self.lang = cfg["channel"]["language"]
        self.key = os.environ.get("ELEVENLABS_API_KEY")
        self.voice_id = self.cfg.get("voice_id")
        if not self.key:
            raise RuntimeError("ELEVENLABS_API_KEY manquant (ou lance avec --dry-run).")
        if not self.voice_id:
            raise RuntimeError("Aucune voix configurée : renseigne voice.voice_id ou le secret ELEVENLABS_VOICE_ID.")

    def synthesize(self, text: str, out: Path, previous_text: str = "", next_text: str = "",
                   voice_id: str | None = None, emotion: dict | None = None) -> AudioSegment:
        said, back = prononce(text)
        if back:
            seg = self._synthesize(said, out, previous_text, next_text, voice_id, emotion)
            for w in seg.words:
                k = re.sub(r"[^\w-]", "", w.word).lower()
                if k in back:
                    w.word = w.word.lower().replace(k, back[k])
            return seg
        return self._synthesize(text, out, previous_text, next_text, voice_id, emotion)

    def _synthesize(self, text: str, out: Path, previous_text: str = "", next_text: str = "",
                    voice_id: str | None = None, emotion: dict | None = None) -> AudioSegment:
        emo = emotion or {}
        model = emo.get("model_id", self.cfg.get("model_id", "eleven_multilingual_v2"))
        if model.startswith(TAG_MODELS):
            try:
                return self._synthesize_v4(text, out, model, voice_id, emo)
            except RuntimeError as exc:   # jamais de Short bloqué : repli sur Multilingual v2, sans balises
                log.warning("%s indisponible (%s) : repli sur eleven_multilingual_v2", model, str(exc)[:200])
                model = "eleven_multilingual_v2"
        text = strip_emotion_tags(text)
        body = {
            "text": text,
            "model_id": model,
            "voice_settings": {
                "stability": emo.get("stability", self.cfg.get("stability", 0.45)),
                "similarity_boost": self.cfg.get("similarity_boost", 0.8),
                "style": emo.get("style", self.cfg.get("style", 0.35)),
                "use_speaker_boost": True,
                # débit de base × facteur d'émotion, borné aux limites ElevenLabs (0,7 à 1,2)
                "speed": round(min(1.2, max(0.7, float(self.cfg.get("speed", 1.0)) * float(emo.get("speed", 1.0)))), 3),
            },
        }
        if previous_text:
            body["previous_text"] = previous_text[-1000:]
        if next_text:
            body["next_text"] = next_text[:1000]
        data = self._post(body, voice_id)
        out.write_bytes(base64.b64decode(data["audio_base64"]))
        words = _words_from_alignment(data.get("alignment") or {})
        duration = media_duration(out)
        if not words:
            words = estimate_word_timings(text, duration)
        return AudioSegment(path=str(out), duration=duration, words=words)

    def _synthesize_v4(self, text: str, out: Path, model: str, voice_id: str | None, emo: dict) -> AudioSegment:
        """Eleven v3/v4 : balises d'émotion dans le texte ; seuls stability/similarity existent (pas de style, de
        vitesse ni de previous_text). Le débit voulu (voice.speed, 1,15 pour Hugo) est appliqué après coup (atempo)."""
        if emo.get("tag") and not text.lstrip().startswith("["):
            text = f"{emo['tag']} {text}"
        body = {"text": text, "model_id": model,
                "voice_settings": {"stability": float(self.cfg.get("stability_v4", 0.5)),
                                   "similarity_boost": self.cfg.get("similarity_boost", 0.8)}}
        data = self._post(body, voice_id)
        raw = out.with_name(out.stem + "_v4raw.mp3")
        raw.write_bytes(base64.b64decode(data["audio_base64"]))
        words = _words_from_alignment(data.get("alignment") or {})
        tempo = round(min(1.25, max(0.8, float(self.cfg.get("speed", 1.0)) * float(emo.get("speed", 1.0)))), 3)
        if abs(tempo - 1.0) > 0.01:
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-filter:a", f"atempo={tempo}", "-ar", "44100", "-b:a", "128k", out])
            words = [WordTiming(word=w.word, start=w.start / tempo, end=w.end / tempo) for w in words]
        else:
            out.write_bytes(raw.read_bytes())
        duration = media_duration(out)
        if not words:
            words = estimate_word_timings(strip_emotion_tags(text), duration)
        return AudioSegment(path=str(out), duration=duration, words=words)

    def _post(self, body: dict, voice_id: str | None) -> dict:
        url = API.format(voice_id=voice_id or self.voice_id) + "?output_format=mp3_44100_128"
        headers = {"xi-api-key": self.key, "Content-Type": "application/json"}
        for attempt in range(5):
            resp = requests.post(url, json=body, headers=headers, timeout=180)
            if resp.status_code in (429, 500, 502, 503, 504):
                wait = 2 ** attempt * 3
                log.warning("ElevenLabs %s, nouvel essai dans %ss", resp.status_code, wait)
                time.sleep(wait)
                continue
            if resp.status_code >= 400:
                raise RuntimeError(f"ElevenLabs a répondu {resp.status_code} : {resp.text[:500]}")
            break
        else:
            raise RuntimeError("ElevenLabs indisponible après plusieurs essais.")
        return resp.json()


class DryRunVoice:
    """Voix de test : espeak-ng si installé (audible), sinon silence de durée réaliste."""

    WPS = 2.6  # mots par seconde

    def __init__(self, cfg: Config):
        self.lang = cfg["channel"]["language"]
        self.espeak = shutil.which("espeak-ng") or shutil.which("espeak")

    def synthesize(self, text: str, out: Path, previous_text: str = "", next_text: str = "",
                   voice_id: str | None = None, emotion: dict | None = None) -> AudioSegment:
        text = strip_emotion_tags(text)
        if self.espeak:
            wav = out.with_suffix(".wav")
            run([self.espeak, "-v", self.lang, "-s", "165", "-w", wav, text])
            run(["ffmpeg", "-y", "-i", wav, "-ar", "44100", "-ac", "1", "-b:a", "128k", out])
            wav.unlink(missing_ok=True)
        else:
            duration = max(1.5, len(text.split()) / self.WPS)
            run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{duration:.2f}",
                 "-b:a", "128k", out])
        duration = media_duration(out)
        return AudioSegment(path=str(out), duration=duration, words=estimate_word_timings(text, duration))


def get_voice(cfg: Config, dry_run: bool):
    return DryRunVoice(cfg) if dry_run else ElevenLabsVoice(cfg)


# Répliques des AUTRES personnages : « [F] texte » (fille/ado), [FA] (femme adulte), [G] (garçon/ado),
# [H] (homme adulte), [V] (vieil homme), [VF] (vieille femme, 03/12 : mamie Jeanne). Le narrateur et le héros (« tu ») gardent la voix principale (Hugo).
# Émotion facultative après la balise : « [FA:triste] … » (retour de Bryan 01/12 : la mère malheureuse sonnait joyeuse).
SPEAKER_RE = re.compile(r"«\s*\[(FA|F|G|H|VF|V)(?::([a-zé]+))?\]\s*([^»]*?)\s*»")
# Réglages par émotion : voix plus posée, moins d'énergie, débit lent, et un contexte (previous_text) qui guide l'intonation.
# 09/12 : « speed » = facteur appliqué au débit de base (voice.speed, 1,15 comme Hugo), jamais sous 0,95 :
# l'ancien débit fixe 0,9 + « elle murmure… » rendait la mère lente et hachée (blancs au milieu des phrases).
EMOTIONS = {
    "triste": {"tag": "[sad] [trembling voice]", "stability": 0.5, "style": 0.25, "speed": 0.96,
               "context": {"fr": "Elle dit d'une traite, épuisée, la voix brisée :",
                           "en": "She says in one breath, exhausted, her voice breaking:"}},
    "peur": {"tag": "[scared] [breathless]", "stability": 0.4, "style": 0.35, "speed": 1.0,
             "context": {"fr": "Elle dit très vite, terrifiée, la voix tremblante :", "en": "She says quickly, terrified, her voice trembling:"}},
    # 02/12 (série « Tu te réveilles dans le corps de… ») : harceleur qui menace à voix basse ; mère épuisée mais tendre
    "menace": {"tag": "[menacing] [low voice]", "stability": 0.45, "style": 0.45, "speed": 0.97,
               "context": {"fr": "Il ricane, menaçant, à voix basse, sûr de lui :", "en": "He sneers, threatening, in a low cocky voice:"}},
    "doux": {"tag": "[warmly] [softly]", "stability": 0.55, "style": 0.25, "speed": 0.97,
             "context": {"fr": "Elle dit tendrement, d'une traite, avec un sourire fatigué :",
                         "en": "She says tenderly, in one breath, with a tired smile:"}},
    # série « Le patron tyran » (02/12) : assistante glaciale, employé viré à bout, rire amer
    "froid": {"tag": "[coldly]", "stability": 0.7, "style": 0.15, "speed": 0.97,
              "context": {"fr": "Elle dit d'une voix glaciale, sèche, pleine de mépris :", "en": "She says in an icy, curt voice, full of contempt:"}},
    "brise": {"tag": "[crying softly]", "stability": 0.5, "style": 0.2, "speed": 0.96,
              "context": {"fr": "Il dit, épuisé, la voix brisée, au bord des larmes :", "en": "He says, exhausted, his voice breaking, close to tears:"}},
    "amer": {"tag": "[bitter laugh]", "stability": 0.45, "style": 0.35, "speed": 0.97,
             "context": {"fr": "Il lâche avec un petit rire amer, plein de colère :", "en": "He scoffs with a bitter laugh, full of anger:"}},
    # 11/12 Absurville (Bryan : « garder Hugo, plus expressif ») ; 12/12 balises v4
    "conteur": {"tag": "[curious]", "stability": 0.3, "style": 0.6, "speed": 1.0,
                "context": {"fr": "Il raconte avec passion, la voix vivante et pleine de suspense, comme un conteur captivant :",
                            "en": "He tells the story with passion, lively and full of suspense:"}},
    "revelation": {"tag": "[whispers]", "stability": 0.32, "style": 0.65, "speed": 0.9,
                   "context": {"fr": "Il révèle, en retenant son souffle, plein de suspense :", "en": "He reveals, holding his breath, full of suspense:"}},
    "emu": {"tag": "[sad] [softly]", "stability": 0.4, "style": 0.5, "speed": 0.92,
            "context": {"fr": "Il dit, ému, la gorge serrée :", "en": "He says, moved, with a lump in his throat:"}},
}
# Voix des autres personnages, par langue de la piste (vidéo anglaise + piste française doublée).
CHARACTER_VOICES_BY_LANG = {
    "fr": {
        # 09/12 (Bryan : « il y a des espaces quand elle parle, pas naturel ») : Anna et Philippine remplacées par
        # deux voix conversationnelles au débit continu (mesuré : pauses de virgule < 0,1 s).
        "F": "KmqhNPEmmOndTBOPk4mJ",   # Lucie : jeune fille parisienne, claire (avant : Philippine Yx2a8qp2EqI9c5i8MzBo)
        "FA": "d3AXX0BlgJHYFCuH9X88",  # Emilie : femme, voix de podcast naturelle (avant : Anna PSVUmed8NvS8aUA3d5oO)
        "G": "mQS95w8LbLFsF6QihxDH",   # Dave : jeune homme
        "H": "papd083UqIoSWdSkh3fG",   # Julien : homme adulte, acting dynamique
        "V": "GFj5Qf6cNQ3Lgp8VKBwc",   # Olivier D : vieil homme (dessin animé)
        "VF": "EMuO6fFLrXKOryHzij6K",  # Grandma Clo : grand-mère douce et fragile (série « Le pire petit-fils »)
    },
    "en": {
        "F": "ofWwoMxOYgLntvYlQLiB",   # Lyra : jeune fille américaine (personnage animé)
        "FA": "hpp4J3VqNfWAUOO0d1Us",  # Bella : femme adulte américaine, chaleureuse
        "G": "6IwYbsNENZgAB1dtBZDp",   # Jett : jeune homme américain, énergique
        "H": "rLl4PSDTzX3VHL4wjSFI",   # Jesse : homme adulte américain, sympathique (animation)
        "V": "6sFKzaJr574YWVu4UuJF",   # Cornelius : vieil homme
        "VF": "nyQ6Ftl3gFwx4EgtQvN1",  # Dolly : grand-mère chaleureuse
    },
}
DEFAULT_CHARACTER_VOICES = CHARACTER_VOICES_BY_LANG["fr"]


def strip_speaker_tags(text: str) -> str:
    """Texte affiché / lu sans les balises de personnage ni les balises d'émotion v4."""
    return strip_emotion_tags(SPEAKER_RE.sub(lambda m: f"« {m.group(3)} »", text))


def split_speakers(text: str) -> list[tuple[str | None, str]]:
    """Découpe une narration en morceaux (voix, texte) : None = voix principale. Voix « FA:triste » si émotion."""
    parts, pos = [], 0
    for m in SPEAKER_RE.finditer(text):
        before = text[pos:m.start()].strip()
        if before:
            parts.append((None, before))
        parts.append((m.group(1) + (f":{m.group(2)}" if m.group(2) else ""), f"« {m.group(3)} »"))
        pos = m.end()
    rest = text[pos:].strip()
    if rest:
        parts.append((None, rest))
    return parts or [(None, text)]


# Pause maximale à l'intérieur d'une réplique de personnage (virgule, point) : débit continu comme Hugo.
CHARACTER_MAX_GAP = 0.09


def _speak(voice, text: str, out: Path, prev: str, nxt: str, voice_id: str | None, emotion: dict | None = None) -> AudioSegment:
    try:
        if emotion:
            return voice.synthesize(text, out, prev, nxt, voice_id=voice_id, emotion=emotion)
        return voice.synthesize(text, out, prev, nxt, voice_id=voice_id)
    except RuntimeError as exc:
        if not voice_id:
            raise
        log.warning("Voix de personnage %s indisponible (%s) : voix principale à la place", voice_id, str(exc)[:120])
        return voice.synthesize(text, out, prev, nxt)


def _synthesize_multi(voice, text: str, out: Path, prev_text: str, next_text: str,
                      character_voices: dict[str, str]) -> AudioSegment:
    parts = split_speakers(text)
    if len(parts) == 1 and parts[0][0] is None:
        return voice.synthesize(parts[0][1], out, prev_text, next_text)
    segs: list[AudioSegment] = []
    for k, (spk, chunk) in enumerate(parts):
        piece = out.with_name(f"{out.stem}_p{k}.mp3")
        prev = parts[k - 1][1] if k else prev_text
        nxt = parts[k + 1][1] if k + 1 < len(parts) else next_text
        who, _, emo_name = (spk or "").partition(":")
        emo = EMOTIONS.get(emo_name)
        if emo:   # le contexte donné au modèle remplace la phrase du narrateur (qui, elle, est énergique)
            prev = emo["context"].get(getattr(voice, "lang", "fr"), emo["context"]["fr"])
        seg = _speak(voice, chunk, piece, prev, nxt, character_voices.get(who) if who else None, emo)
        if who:   # réplique d'un personnage : pauses internes resserrées, plus de trou en début/fin (09/12)
            seg = tighten_segment(seg, piece.with_name(f"{piece.stem}_t.mp3"), max_gap=CHARACTER_MAX_GAP, edge=0.02)
        segs.append(seg)
    inputs = []
    for sg in segs:
        inputs += ["-i", sg.path]
    # chaque voix ramenée au même volume (une voix de personnage trop basse = inaudible, retour de Bryan 01/12)
    norm = "".join(f"[{i}:a]loudnorm=I=-17:TP=-1.5:LRA=11,aresample=44100[n{i}];" for i in range(len(segs)))
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex",
         norm + "".join(f"[n{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[a]",
         "-map", "[a]", "-ar", "44100", "-b:a", "128k", out])
    words, offset = [], 0.0
    for sg in segs:
        d = media_duration(sg.path)
        words += [WordTiming(word=w.word, start=w.start + offset, end=w.end + offset) for w in sg.words]
        offset += d
    return AudioSegment(path=str(out), duration=media_duration(out), words=words)


def narrate(voice, texts: list[str], folder: Path, prefix: str,
            character_voices: dict[str, str] | None = None, lang: str | None = None) -> list[AudioSegment]:
    folder.mkdir(parents=True, exist_ok=True)
    lang = lang or getattr(voice, "lang", "fr")
    voices = {**CHARACTER_VOICES_BY_LANG.get(lang, DEFAULT_CHARACTER_VOICES), **(character_voices or {})}
    segments = []
    for i, text in enumerate(texts):
        out = folder / f"{prefix}_{i:02d}.mp3"
        prev_text = strip_speaker_tags(texts[i - 1]) if i > 0 else ""
        next_text = strip_speaker_tags(texts[i + 1]) if i + 1 < len(texts) else ""
        cache = out.with_suffix(".json")
        if out.exists() and cache.exists():  # reprise : on ne repaie pas une voix déjà générée
            data = json.loads(cache.read_text(encoding="utf-8"))
            if data.get("text") == text:
                segments.append(AudioSegment.model_validate(data["segment"]))
                continue
        log.info("Voix off %s %d/%d", prefix, i + 1, len(texts))
        seg = _synthesize_multi(voice, text, out, prev_text, next_text, voices)
        cache.write_text(json.dumps({"text": text, "segment": seg.model_dump()}, ensure_ascii=False), encoding="utf-8")
        segments.append(seg)
    return segments


def _silences(path: str, noise_db: float, min_len: float) -> list[tuple[float, float]]:
    """Intervalles de silence (début, fin) détectés par ffmpeg silencedetect."""
    import subprocess

    res = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                          f"silencedetect=n={noise_db}dB:d={min_len}", "-f", "null", "-"],
                         capture_output=True, text=True)
    out, cur = [], None
    for line in res.stderr.splitlines():
        m = re.search(r"silence_start: (-?[0-9.]+)", line)
        if m:
            cur = max(0.0, float(m.group(1)))
        m = re.search(r"silence_end: ([0-9.]+)", line)
        if m and cur is not None:
            out.append((cur, float(m.group(1))))
            cur = None
    if cur is not None:
        out.append((cur, media_duration(path)))
    return out


def tighten_segment(seg: AudioSegment, out: Path, max_gap: float = 0.15, edge: float = 0.03,
                    noise_db: float = -40.0) -> AudioSegment:
    """Coupe les blancs d'une réplique : silences internes ramenés à `max_gap` s,
    début/fin rognés à `edge` s. Les horodatages des mots sont recalés.
    Règle Shorts (Bryan, 29/11) : aucun « moment de blanc »."""
    dur = seg.duration or media_duration(seg.path)
    sil = _silences(seg.path, noise_db, max(0.08, max_gap))
    if sum(b - a for a, b in sil) > 0.8 * dur:  # voix muette (test / dry-run) : on ne touche à rien
        return seg
    cuts = []  # (début, fin) des portions retirées
    for a, b in sil:
        if a <= 0.01:                      # silence de tête
            cuts.append((0.0, max(0.0, b - edge)))
        elif b >= dur - 0.01:              # silence de queue
            cuts.append((min(dur, a + edge), dur))
        elif b - a > max_gap:              # pause interne trop longue
            mid = (a + b) / 2
            cuts.append((mid - (b - a - max_gap) / 2, mid + (b - a - max_gap) / 2))
    cuts = [(a, b) for a, b in cuts if b - a > 0.02]
    if not cuts:
        return seg
    keep, t = [], 0.0
    for a, b in cuts:
        if a > t:
            keep.append((t, a))
        t = b
    if t < dur:
        keep.append((t, dur))
    if not keep:
        return seg
    graph = "".join(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,"
                    f"afade=t=in:d=0.008,afade=t=out:st={max(0.0, b - a - 0.008):.4f}:d=0.008[k{i}];"
                    for i, (a, b) in enumerate(keep))
    graph += "".join(f"[k{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[a]"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", seg.path, "-filter_complex", graph,
         "-map", "[a]", "-ar", "44100", "-b:a", "128k", str(out)])

    def remap(x: float) -> float:
        removed = 0.0
        for a, b in cuts:
            if x >= b:
                removed += b - a
            elif x > a:
                removed += x - a
        return max(0.0, x - removed)

    words = [WordTiming(word=w.word, start=remap(w.start), end=max(remap(w.end), remap(w.start) + 0.01))
             for w in seg.words]
    return AudioSegment(path=str(out), duration=media_duration(out), words=words)
