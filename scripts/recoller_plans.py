"""Remplace des plans d'une vidéo déjà rendue par des plans refaits (mêmes numéros d'image), sans toucher au son.

    python scripts/recoller_plans.py source.mp4 sortie.mp4 A:B:plan.mp4 [A:B:plan.mp4 ...]

A:B = images [A, B) de la source (30 i/s) remplacées par les B-A premières images de plan.mp4.
Chaque tronçon est ré-encodé avec les mêmes réglages puis recollé (concat) ; le son de la source est copié tel quel.
17/12 : 7 plans de la longue « talent » corrigés en local après la revue image par image.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30", "-an"]


def frames(p: Path) -> int:
    out = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                          "stream=nb_read_packets", "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True).stdout
    return int(out.strip().strip(","))


def main(src: Path, out: Path, specs: list[str]) -> None:
    patches = sorted((int(a), int(b), Path(f)) for a, b, f in (s.split(":", 2) for s in specs))
    n = frames(src)
    tmp = Path(tempfile.mkdtemp())
    segs: list[tuple[Path, int]] = []
    cur = 0

    def cut(a: int, b: int, name: str) -> None:
        if b <= a:
            return
        p = tmp / name
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a / 30:.6f}", "-i", str(src), "-frames:v", str(b - a), *ENC, str(p)], check=True)
        segs.append((p, b - a))

    for k, (a, b, f) in enumerate(patches):
        assert a >= cur and b > a, (a, b)
        cut(cur, a, f"s{k:02d}a.mp4")
        p = tmp / f"s{k:02d}b.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(f), "-frames:v", str(b - a), *ENC, str(p)], check=True)
        segs.append((p, b - a))
        cur = b
    cut(cur, n, "zz.mp4")
    for p, want in segs:   # chaque tronçon doit avoir EXACTEMENT le bon nombre d'images (sinon le son se décale)
        got = frames(p)
        if got != want:
            raise SystemExit(f"{p.name} : {got} images au lieu de {want}")
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p, _ in segs))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(src),
                    "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    if frames(out) != n:
        raise SystemExit(f"sortie : {frames(out)} images au lieu de {n}")
    print(f"OK {out} : {n} images, {len(patches)} plans remplacés")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:])
