"""Voix gratuite pour RuleBall (edge-tts, voix Microsoft en ligne) : aucun crédit ElevenLabs.

synth(text) → (wav, durée, mots) avec l'instant de chaque mot pour les sous-titres karaoké.
RULEBALL_NO_TTS=1 : pas de voix (aperçu local sans réseau) ; les instants des mots sont estimés.
"""

from __future__ import annotations

import asyncio
import os
import subprocess
from pathlib import Path

VOICE = "en-US-AndrewNeural"


async def _synth(text: str, mp3: Path, rate: str):
    import edge_tts
    com = edge_tts.Communicate(text, VOICE, rate=rate, boundary="WordBoundary")
    words = []
    with open(mp3, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append((ch["offset"] / 1e7, ch["duration"] / 1e7, ch["text"]))
    return words


def synth(text: str, out_wav: Path, rate: str = "+6%") -> tuple[float, list[tuple[float, float, str]]]:
    if os.environ.get("RULEBALL_NO_TTS"):
        words, t = [], 0.15
        k = 1 / (1 + int(rate.strip("%+")) / 100)
        for w in text.split():
            d = (0.12 + 0.04 * len(w)) * k
            words.append((t, d, w.strip(".,!?…")))
            t += d + (0.25 if w[-1] in ".!?…" else 0.04)
        dur = t + 0.2
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
                        "-t", f"{dur:.3f}", str(out_wav)], check=True)
        return dur, words
    mp3 = out_wav.with_suffix(".mp3")
    last = None
    for _ in range(4):
        try:
            words = asyncio.run(_synth(text, mp3, rate))
            break
        except Exception as e:  # réseau : on réessaie
            last = e
    else:
        raise RuntimeError(f"edge-tts indisponible : {last}")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-ar", "48000", "-ac", "1", str(out_wav)],
                   check=True)
    mp3.unlink(missing_ok=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(out_wav)], capture_output=True, text=True, check=True).stdout)
    return dur, words
