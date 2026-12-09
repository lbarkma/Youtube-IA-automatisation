"""Musique de fond : piste libre de droits du dossier assets/music, sinon nappe synthétique."""

from __future__ import annotations

import random
from pathlib import Path

from .config import Config, resolve
from .utils import log, run

AUDIO_EXT = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}


def pick_music(cfg: Config, duration: float, out: Path) -> Path | None:
    mcfg = cfg.get_path("video.music", {}) or {}
    if not mcfg.get("enabled", True):
        return None
    style = str(mcfg.get("style", "") or "")
    sf = out.parent.parent / "music_style.txt"   # choix propre à une vidéo (écrit par scripts/short3d_*.py)
    if sf.exists():
        style = sf.read_text(encoding="utf-8").strip()
    if style == "sad_piano":
        return sad_piano(duration, out)
    named = resolve(mcfg.get("folder", "assets/music")) / f"{style}.mp3" if style else None
    src = named.with_suffix(".url") if named is not None else None
    if named is not None and not named.exists() and src.exists():   # piste libre de droits téléchargée au 1er rendu (CI)
        import urllib.request
        try:
            req = urllib.request.Request(src.read_text(encoding="utf-8").split()[0], headers={"User-Agent": "Mozilla/5.0"})
            named.write_bytes(urllib.request.urlopen(req, timeout=60).read())
            log.info("Musique téléchargée : %s", named.name)
        except Exception as exc:  # réseau
            log.warning("Musique %s non téléchargée (%s)", named.name, exc)
    if named is not None and named.exists():   # piste choisie par Bryan pour ce style (ex. assets/music/suspense.mp3)
        log.info("Musique : %s", named.name)
        run(["ffmpeg", "-y", "-stream_loop", "-1", "-i", named, "-t", f"{duration:.2f}",
             "-af", f"afade=t=in:d=0.5,afade=t=out:st={max(0, duration - 2):.2f}:d=2", "-ar", "44100", "-ac", "2", out])
        return out
    folder = resolve(mcfg.get("folder", "assets/music"))
    tracks = sorted(p for p in folder.glob("*") if p.suffix.lower() in AUDIO_EXT) if folder.exists() else []
    if tracks:
        track = random.choice(tracks)
        log.info("Musique : %s", track.name)
        run(["ffmpeg", "-y", "-stream_loop", "-1", "-i", track, "-t", f"{duration:.2f}",
             "-af", f"afade=t=in:d=2,afade=t=out:st={max(0, duration - 3):.2f}:d=3", "-ar", "44100", "-ac", "2", out])
        return out
    log.info("Aucune piste dans %s : nappe d'ambiance synthétique.", folder)
    # Accord grave (la mineur) légèrement modulé : discret, sans droits d'auteur.
    expr = ("0.22*sin(2*PI*110*t)*(0.6+0.4*sin(2*PI*0.07*t))"
            "+0.15*sin(2*PI*164.81*t)*(0.6+0.4*sin(2*PI*0.05*t+1))"
            "+0.12*sin(2*PI*220*t)*(0.5+0.5*sin(2*PI*0.03*t+2))"
            "+0.06*sin(2*PI*329.63*t)*(0.5+0.5*sin(2*PI*0.11*t))")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"aevalsrc={expr}:s=44100:d={duration:.2f}",
         "-af", f"lowpass=f=900,aecho=0.8:0.7:120:0.3,afade=t=in:d=3,afade=t=out:st={max(0, duration - 3):.2f}:d=3",
         "-ac", "2", out])
    return out


def sad_piano(duration: float, out: Path, bpm: float = 66.0, seed: int = 7) -> Path:
    """Piano triste synthétisé (aucun droit d'auteur) : arpèges lents la mineur – fa – do – sol, notes de piano
    (harmoniques amorties), réverbération. Pour les histoires émouvantes (Bryan, 01/12 : « le son crée l'émotion »)."""
    import wave

    import numpy as np

    sr = 44100
    n = int((duration + 2) * sr)
    buf = np.zeros(n)
    beat = 60.0 / bpm
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)  # noqa: E731
    chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]   # Am F C G
    melody = [76, 74, 72, 71, 72, 69, 67, 69, 72, 71, 69, 67, 64, 67, 69, 71]
    rng = np.random.default_rng(seed)

    def note(t0: float, m: int, vel: float, length: float = 3.0) -> None:
        i0 = int(t0 * sr)
        if i0 >= n:
            return
        k = min(n - i0, int(length * sr))
        t = np.arange(k) / sr
        f = hz(m)
        sig = sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (1.6 + h * 0.9))
                  for h, a in ((1, 1.0), (2, 0.45), (3, 0.22), (4, 0.1), (5, 0.05)))
        sig *= np.minimum(1, t / 0.004)
        buf[i0:i0 + k] += vel * sig

    t, bar = 0.0, 0
    while t < duration + 1:
        ch = chords[bar % 4]
        note(t, ch[0] - 12, 0.32, 4.5)                     # basse
        for j, m in enumerate([ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1]]):   # arpège en croches
            note(t + j * beat / 1.5, m, 0.16 + rng.random() * 0.03, 2.5)
        if bar >= 2:                                       # mélodie après 2 mesures
            note(t, melody[(bar * 2) % 16], 0.22, 3.5)
            note(t + 2 * beat, melody[(bar * 2 + 1) % 16], 0.18, 3.0)
        t += 4 * beat
        bar += 1
    buf = buf[: int(duration * sr)]
    buf /= max(1e-6, np.abs(buf).max()) / 0.8
    raw = out.with_suffix(".raw.wav")
    with wave.open(str(raw), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((buf * 32767).astype("<i2").tobytes())
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
         f"aecho=0.8:0.6:90|160:0.35|0.25,lowpass=f=5000,afade=t=in:d=1.5,afade=t=out:st={max(0, duration - 3):.2f}:d=3",
         "-ac", "2", "-ar", "44100", out])
    log.info("Musique : piano triste synthétisé (%.0f s)", duration)
    return out

