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


def _words_from_alignment(alignment: dict) -> list[WordTiming]:
    chars = alignment.get("characters") or []
    starts = alignment.get("character_start_times_seconds") or []
    ends = alignment.get("character_end_times_seconds") or []
    words: list[WordTiming] = []
    buf, w_start, w_end = "", None, None
    for ch, s, e in zip(chars, starts, ends):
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

    def synthesize(self, text: str, out: Path, previous_text: str = "", next_text: str = "") -> AudioSegment:
        body = {
            "text": text,
            "model_id": self.cfg.get("model_id", "eleven_multilingual_v2"),
            "voice_settings": {
                "stability": self.cfg.get("stability", 0.45),
                "similarity_boost": self.cfg.get("similarity_boost", 0.8),
                "style": self.cfg.get("style", 0.35),
                "use_speaker_boost": True,
                "speed": self.cfg.get("speed", 1.0),
            },
        }
        if previous_text:
            body["previous_text"] = previous_text[-1000:]
        if next_text:
            body["next_text"] = next_text[:1000]
        url = API.format(voice_id=self.voice_id) + "?output_format=mp3_44100_128"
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
        data = resp.json()
        out.write_bytes(base64.b64decode(data["audio_base64"]))
        words = _words_from_alignment(data.get("alignment") or {})
        duration = media_duration(out)
        if not words:
            words = estimate_word_timings(text, duration)
        return AudioSegment(path=str(out), duration=duration, words=words)


class DryRunVoice:
    """Voix de test : espeak-ng si installé (audible), sinon silence de durée réaliste."""

    WPS = 2.6  # mots par seconde

    def __init__(self, cfg: Config):
        self.lang = cfg["channel"]["language"]
        self.espeak = shutil.which("espeak-ng") or shutil.which("espeak")

    def synthesize(self, text: str, out: Path, previous_text: str = "", next_text: str = "") -> AudioSegment:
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


def narrate(voice, texts: list[str], folder: Path, prefix: str) -> list[AudioSegment]:
    folder.mkdir(parents=True, exist_ok=True)
    segments = []
    for i, text in enumerate(texts):
        out = folder / f"{prefix}_{i:02d}.mp3"
        prev_text = texts[i - 1] if i > 0 else ""
        next_text = texts[i + 1] if i + 1 < len(texts) else ""
        cache = out.with_suffix(".json")
        if out.exists() and cache.exists():  # reprise : on ne repaie pas une voix déjà générée
            data = json.loads(cache.read_text(encoding="utf-8"))
            if data.get("text") == text:
                segments.append(AudioSegment.model_validate(data["segment"]))
                continue
        log.info("Voix off %s %d/%d", prefix, i + 1, len(texts))
        seg = voice.synthesize(text, out, prev_text, next_text)
        cache.write_text(json.dumps({"text": text, "segment": seg.model_dump()}, ensure_ascii=False), encoding="utf-8")
        segments.append(seg)
    return segments
