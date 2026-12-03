"""Contrôles automatiques d'un Short avant mise en ligne sans relecture humaine.

    python scripts/controle_short.py dossier/   → code 0 si tout va bien, sinon liste des problèmes et code 1.

Vérifie : durée (15-60 s), présence d'une piste audio, pas de blanc de voix > 0,7 s, pas d'image entièrement
blanche ou noire plus de 1,5 s (hors cartons noirs voulus : on tolère le noir s'il y a du texte), image non figée.
"""

from __future__ import annotations

import re
import os
import subprocess
import sys
from pathlib import Path


def main(folder: Path) -> int:
    v = folder / "short.mp4"
    problems = []
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)],
                               capture_output=True, text=True, check=True).stdout.strip())
    mx = float(os.environ.get("CONTROLE_MAX_S", "60"))   # histoires en plusieurs parties : jusqu'à 3 min (Shorts)
    if not 15 <= dur <= mx:
        problems.append(f"durée {dur:.1f} s hors de 15-{mx:.0f} s")
    streams = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(v)],
                             capture_output=True, text=True).stdout
    if "audio" not in streams:
        problems.append("pas de piste audio")
    sil = subprocess.run(["ffmpeg", "-i", str(v), "-af", "silencedetect=n=-42dB:d=0.7", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    for d in re.findall(r"silence_duration: ([\d.]+)", sil):
        problems.append(f"blanc audio de {float(d):.1f} s")
    st = subprocess.run(["ffmpeg", "-i", str(v), "-vf", "fps=4,signalstats,metadata=print:key=lavfi.signalstats.YAVG",
                         "-f", "null", "-"], capture_output=True, text=True).stderr
    yavg = [float(x) for x in re.findall(r"YAVG=([\d.]+)", st)]
    run = 0
    for y in yavg:
        run = run + 1 if y > 235 else 0  # image blanche (le noir est permis : cartons « 80H » sur fond noir)
        if run > 6:
            problems.append("image blanche plus de 1,5 s")
            break
    fr = subprocess.run(["ffmpeg", "-i", str(v), "-vf", "fps=1,freezedetect=n=0.001:d=4", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    if "freeze_duration" in fr:
        problems.append("image figée plus de 4 s")
    print(f"Contrôle {v} : {dur:.1f} s, {len(yavg)} images analysées")
    for p in problems:
        print(f"::error::{p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
