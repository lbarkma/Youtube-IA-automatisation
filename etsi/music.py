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
