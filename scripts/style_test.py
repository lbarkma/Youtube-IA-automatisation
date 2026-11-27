"""Test de style avant de relancer une vraie vidéo : quelques images + 10 s de voix par voix candidate.

Usage : RUNWARE_API_KEY=... ELEVENLABS_API_KEY=... python scripts/style_test.py
Sortie : assets/style_test/ (images PNG + extraits MP3).
Les prompts et la description du héros viennent de config.yaml (visuals.character / visuals.style_suffix),
pour tester exactement ce que la vraie vidéo utilisera.
"""
from __future__ import annotations

import base64
import os
import sys
import uuid
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from etsi.config import load_config  # noqa: E402

OUT = Path("assets/style_test")

SCENES = {
    "1_lit": "Vertical shot, the hero lying in bed in a cosy bedroom at night, eyes wide open in surprise, "
             "the alarm clock and a glass of water sliding off the nightstand",
    "2_cuisine": "Vertical shot, the hero sitting at a kitchen table with his mother and little sister at breakfast, "
                 "cereal bowls and orange juice flying sideways off the table, everyone surprised",
    "3_rue": "Vertical shot, the hero holding on to a street lamp with both hands, his body flapping horizontally "
             "in a very strong wind, a bicycle and leaves flying past, city street with shops",
    "4_amis": "Vertical shot, the hero and his best friend wearing a red cap sitting on a sofa in a living room, "
              "looking at a phone together, the friend laughing",
}

TEXT = ("Et si la Terre arrêtait de tourner ? Tu es dans ton lit. Et d'un coup, tout s'arrête. "
        "Pas toi. Tu continues à mille kilomètres heure, ton lit traverse le mur, et ton chat te dépasse.")

VOICES = {
    "actuelle": os.environ.get("ELEVENLABS_VOICE_ID", ""),
    "hugo": "3Tp5mYhT9wrfnry9pzvV",
    "corentin": "IHngRooVccHyPqB4uQkG",
    "kev": "jGpnMdbhtKgQbVrYezOx",
    "leo": "jsScnYkNNda9Q1NES5nn",
}


def images(cfg):
    key = os.environ["RUNWARE_API_KEY"]
    character = cfg.get_path("visuals.character", "").strip()
    style = cfg.get_path("visuals.style_suffix", "").strip()
    model = cfg.get_path("visuals.runware_model", "bytedance:seedream@5.5")
    for name, prompt in SCENES.items():
        full = f"{prompt}. {character[0].upper()}{character[1:]}, {style}"
        task = {"taskType": "imageInference", "taskUUID": str(uuid.uuid4()), "model": model,
                "positivePrompt": full, "width": 1080, "height": 1920, "numberResults": 1,
                "outputType": "URL", "outputFormat": "PNG"}
        r = requests.post("https://api.runware.ai/v1", json=[task], timeout=300,
                          headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        data = r.json()
        if r.status_code >= 400 or data.get("errors"):
            print(f"Image {name} en échec : {data.get('errors') or r.text[:300]}")
            continue
        (OUT / f"{name}.png").write_bytes(requests.get(data["data"][0]["imageURL"], timeout=120).content)
        print("OK image", name)


def voices(cfg):
    key = os.environ["ELEVENLABS_API_KEY"]
    v = cfg.section("voice")
    for name, voice_id in VOICES.items():
        if not voice_id:
            continue
        body = {"text": TEXT, "model_id": v.get("model_id", "eleven_multilingual_v2"),
                "voice_settings": {"stability": v.get("stability", 0.3), "similarity_boost": v.get("similarity_boost", 0.8),
                                   "style": v.get("style", 0.55), "use_speaker_boost": True, "speed": v.get("speed", 1.15)}}
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128",
                          json=body, headers={"xi-api-key": key, "Content-Type": "application/json"}, timeout=180)
        if r.status_code >= 400:
            print(f"Voix {name} en échec : {r.status_code} {r.text[:300]}")
            continue
        (OUT / f"voix_{name}.mp3").write_bytes(r.content)
        print("OK voix", name)


def main():
    cfg = load_config()
    OUT.mkdir(parents=True, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "tout"
    if what in ("tout", "images"):
        images(cfg)
    if what in ("tout", "voix"):
        voices(cfg)


if __name__ == "__main__":
    main()
