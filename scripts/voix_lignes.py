"""Voix ligne par ligne (avec horodatage mot à mot) pour un Short tourné ailleurs (ex. Roblox Studio).

Usage : python scripts/voix_lignes.py assets/roblox/<dossier>/lignes.json
Chaque ligne : [id, perso, texte] ou [id, perso, texte, émotion] (clé de etsi.voice.EMOTIONS : triste, peur…).
Écrit <dossier>/voix/<id>.mp3 et <dossier>/voix/timings.json (mots, débuts/fins en secondes, durée par ligne).
Les lignes déjà générées sont sautées (aucun crédit dépensé deux fois).
Option « reglages » : {perso: {stability, style, speed}} appliqué à toutes ses lignes (ex. narrateur plus expressif) ;
l'émotion d'une ligne passe par-dessus. Le « context » de l'émotion est donné en previous_text pour guider l'intonation.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from etsi.config import load_config  # noqa: E402
from etsi.voice import EMOTIONS, ElevenLabsVoice  # noqa: E402


def main(path: str) -> None:
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    out = Path(spec["dossier"]) / "voix"
    out.mkdir(parents=True, exist_ok=True)
    tpath = out / "timings.json"
    timings = json.loads(tpath.read_text(encoding="utf-8")) if tpath.exists() else {}
    voice = ElevenLabsVoice(load_config())
    lignes = spec["lignes"]
    for i, (lid, who, text, *rest) in enumerate(lignes):
        emo = dict((spec.get("reglages") or {}).get(who) or {})
        if rest and rest[0] in EMOTIONS:
            emo.update(EMOTIONS[rest[0]])
        c = emo.pop("context", None)
        ctx = c.get("fr", "") if isinstance(c, dict) else (c or "")
        mp3 = out / f"{lid}.mp3"
        if lid in timings and mp3.exists():
            continue
        prev = " ".join(l[2] for l in lignes[max(0, i - 2):i] if l[1] == who)
        if ctx:
            prev = (prev + " " + ctx).strip()
        seg = voice.synthesize(text, mp3, previous_text=prev, voice_id=spec["voix"][who], emotion=emo or None)
        timings[lid] = {"perso": who, "texte": text, "duree": seg.duration,
                        "mots": [{"mot": w.word, "debut": w.start, "fin": w.end} for w in seg.words]}
        print(f"{lid} {who} {seg.duration:.2f}s")
        tpath.write_text(json.dumps(timings, ensure_ascii=False, indent=1), encoding="utf-8")
    sons(spec)


def sons(spec: dict) -> None:
    """Bruitages (« sfx » : nom -> [prompt, durée]) et musique (« musique ») via ElevenLabs, sautés s'ils existent."""
    key = os.environ["ELEVENLABS_API_KEY"]
    h = {"xi-api-key": key, "Content-Type": "application/json"}
    d = Path(spec["dossier"]) / "sfx"
    d.mkdir(parents=True, exist_ok=True)
    for name, (prompt, dur) in (spec.get("sfx") or {}).items():
        out = d / f"{name}.mp3"
        if out.exists():
            continue
        r = requests.post("https://api.elevenlabs.io/v1/sound-generation", headers=h, timeout=120,
                          json={"text": prompt, "duration_seconds": max(0.5, dur), "prompt_influence": 0.6})
        print(f"sfx {name} : {r.status_code}")
        if r.ok:
            out.write_bytes(r.content)
    m = spec.get("musique")
    if m and not (d / m["fichier"]).exists():
        r = requests.post("https://api.elevenlabs.io/v1/music", headers=h, timeout=300,
                          json={"prompt": m["prompt"], "music_length_ms": int(m["secondes"] * 1000)})
        print(f"musique : {r.status_code} {'' if r.ok else r.text[:300]}")
        if r.ok:
            (d / m["fichier"]).write_bytes(r.content)


if __name__ == "__main__":
    main(sys.argv[1])
