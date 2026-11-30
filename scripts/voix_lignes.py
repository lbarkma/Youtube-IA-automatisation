"""Voix ligne par ligne (avec horodatage mot à mot) pour un Short tourné ailleurs (ex. Roblox Studio).

Usage : python scripts/voix_lignes.py assets/roblox/01_lie_100/lignes.json
Écrit <dossier>/voix/<id>.mp3 et <dossier>/voix/timings.json (mots, débuts/fins en secondes, durée par ligne).
Les lignes déjà générées sont sautées (aucun crédit dépensé deux fois).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from etsi.config import load_config  # noqa: E402
from etsi.voice import ElevenLabsVoice  # noqa: E402


def main(path: str) -> None:
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    out = Path(spec["dossier"]) / "voix"
    out.mkdir(parents=True, exist_ok=True)
    tpath = out / "timings.json"
    timings = json.loads(tpath.read_text(encoding="utf-8")) if tpath.exists() else {}
    voice = ElevenLabsVoice(load_config())
    lignes = spec["lignes"]
    for i, (lid, who, text) in enumerate(lignes):
        mp3 = out / f"{lid}.mp3"
        if lid in timings and mp3.exists():
            continue
        prev = " ".join(t for _, w, t in lignes[max(0, i - 2):i] if w == who)
        seg = voice.synthesize(text, mp3, previous_text=prev, voice_id=spec["voix"][who])
        timings[lid] = {"perso": who, "texte": text, "duree": seg.duration,
                        "mots": [{"mot": w.word, "debut": w.start, "fin": w.end} for w in seg.words]}
        print(f"{lid} {who} {seg.duration:.2f}s")
        tpath.write_text(json.dumps(timings, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
