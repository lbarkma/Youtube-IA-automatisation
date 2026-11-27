"""Crée une fois pour toutes la banque de bruitages (ElevenLabs Sound Effects) dans assets/sfx/.

Usage : ELEVENLABS_API_KEY=... python scripts/make_sfx.py   (les sons déjà présents ne sont pas refaits)
"""
import os
import sys
from pathlib import Path

import requests

OUT = Path("assets/sfx")
SFX = {
    "whoosh": ("fast cartoon whoosh swish transition, very short", 0.8),
    "whoosh2": ("quick air swoosh pass by, snappy, short", 0.7),
    "pop": ("cartoon bubble pop, cute and crisp", 0.5),
    "boing": ("cartoon spring boing bounce", 0.8),
    "impact": ("cartoon punch impact hit, punchy", 0.6),
    "thud": ("soft cartoon body fall thud on floor", 0.7),
    "ding": ("bright idea ding bell, single clear chime", 1.0),
    "sparkle": ("magical sparkle twinkle shimmer", 1.2),
    "rise": ("cartoon slide whistle going up", 1.0),
    "fall": ("cartoon slide whistle going down", 1.0),
    "scratch": ("vinyl record scratch stop, comedic", 0.8),
    "laugh": ("small audience laughing briefly, sitcom style", 2.0),
    "ooh": ("small crowd surprised ooooh reaction", 1.5),
    "aww": ("small crowd saying aww tender", 1.5),
    "heartbeat": ("two loud heartbeats, tense", 1.5),
    "tick": ("clock ticking fast, tense", 2.0),
    "alarm": ("alarm clock ringing loudly", 1.5),
    "boom": ("cartoon explosion boom, short", 1.2),
    "run": ("cartoon running feet zip away", 1.0),
    "footsteps": ("quick footsteps on floor", 1.2),
    "notif": ("smartphone notification sound, two tones", 0.7),
    "cash": ("cash register cha-ching", 1.0),
    "door": ("door slam", 0.8),
    "horn": ("bus horn honk, short", 0.8),
    "sad": ("sad trombone wah wah wah, comedic", 2.0),
    "drumroll": ("short snare drumroll ending with cymbal crash", 2.0),
    "splash": ("water splash", 1.0),
    "wind": ("strong wind gust whoosh", 1.5),
    "glass": ("glass shattering", 1.0),
    "magic": ("magic spell poof transformation", 1.0),
    "gulp": ("cartoon nervous gulp swallow", 0.6),
    "crunch": ("eating crunchy chips bite crunch", 0.7),
    "type": ("fast keyboard typing", 1.2),
    "game": ("retro video game blip and coin sound", 0.8),
    "bell": ("school bell ringing", 1.5),
    "kiss": ("cartoon kiss smooch", 0.6),
}


def main():
    key = os.environ["ELEVENLABS_API_KEY"]
    OUT.mkdir(parents=True, exist_ok=True)
    failed = []
    for name, (prompt, dur) in SFX.items():
        out = OUT / f"{name}.mp3"
        if out.exists():
            continue
        r = requests.post("https://api.elevenlabs.io/v1/sound-generation", timeout=120,
                          headers={"xi-api-key": key, "Content-Type": "application/json"},
                          json={"text": prompt, "duration_seconds": max(0.5, dur), "prompt_influence": 0.6})
        if r.status_code >= 400:
            print(f"{name} : échec {r.status_code} {r.text[:200]}")
            failed.append(name)
            continue
        out.write_bytes(r.content)
        print(f"{name} : OK ({len(r.content)} octets)")
    sys.exit(1 if len(failed) == len(SFX) else 0)


if __name__ == "__main__":
    main()
