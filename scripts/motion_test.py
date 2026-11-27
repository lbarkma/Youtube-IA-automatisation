"""Test d'animation : anime les images de assets/style_test avec plusieurs modèles image→vidéo Runware.

Usage : RUNWARE_API_KEY=... python scripts/motion_test.py
Sortie : assets/motion_test/<modele>_<image>.mp4 + <modele>_montage.mp4 (les 4 plans à la suite).
"""
from __future__ import annotations

import base64
import json
import os
import subprocess
import time
import uuid
from pathlib import Path

import requests

API = "https://api.runware.ai/v1"
KEY = os.environ["RUNWARE_API_KEY"]
SRC = Path("assets/style_test")
OUT = Path("assets/motion_test")

# nom court -> (recherche Runware si l'identifiant exact est inconnu, identifiant connu ou "")
MODELS = {
    "minimax": ("MiniMax H3 Lite", "minimax:h3@lite"),
    "seedance": ("Seedance 2.5 Flash", ""),
    "kling": ("Kling VIDEO 4.0 Flash", ""),
}

MOTION = {
    "1_lit": "The hero suddenly sits up in bed with a shocked face, waving his arms, the glass of water and the alarm "
             "clock slide off the nightstand and fall, the blanket slips away",
    "2_cuisine": "The whole family jumps in surprise, the cereal bowls and the glasses of orange juice fly sideways off "
                 "the table, cereal and juice splash through the air, everyone waves their arms",
    "3_rue": "The hero clings to the street lamp, his body flaps wildly in the strong wind, leaves and the bicycle "
             "fly quickly across the frame, the lamp post shakes",
    "4_amis": "The friend with the red cap bursts out laughing and slaps his knee, the hero turns to him and laughs too, "
              "both bounce on the sofa",
}
STYLE = (". Smooth flat 2D cartoon character animation, lively expressive movement, the characters keep the exact same "
         "flat vector look, no 3D, no realism, static camera")


def post(tasks, timeout=120):
    r = requests.post(API, json=tasks, timeout=timeout,
                      headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    data = r.json() if r.content else {}
    if r.status_code >= 400 or data.get("errors"):
        raise RuntimeError(f"{r.status_code} {json.dumps(data.get('errors') or r.text)[:600]}")
    return data


def find_model(search: str) -> str:
    data = post([{"taskType": "modelSearch", "taskUUID": str(uuid.uuid4()), "search": search, "limit": 10}])
    results = []
    for item in data.get("data", []):
        results.extend(item.get("results", []) if "results" in item else [item])
    print(f"Recherche « {search} » :", [(m.get("air"), m.get("name"), m.get("category")) for m in results][:10])
    for m in results:
        if m.get("air") and "video" in json.dumps(m).lower():
            return m["air"]
    return results[0]["air"] if results else ""


def upload(path: Path) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode()
    data = post([{"taskType": "imageUpload", "taskUUID": str(uuid.uuid4()), "image": f"data:image/png;base64,{b64}"}],
                timeout=300)
    return data["data"][0]["imageUUID"]


def animate(model: str, image_id: str, prompt: str, out: Path):
    task_id = str(uuid.uuid4())
    base = {"taskType": "videoInference", "taskUUID": task_id, "model": model, "positivePrompt": prompt,
            "duration": 5, "deliveryMethod": "async", "outputType": "URL", "includeCost": True}
    variants = [
        {**base, "frameImages": [{"inputImage": image_id, "frame": "first"}], "width": 720, "height": 1280},
        {**base, "frameImages": [{"inputImage": image_id, "frame": "first"}]},
        {**base, "inputs": {"frameImages": [{"image": image_id, "frame": "first"}]}, "resolution": "768p"},
        {**base, "inputs": {"frameImages": [{"image": image_id, "frame": "first"}]}},
    ]
    last = None
    for v in variants:
        v["taskUUID"] = task_id = str(uuid.uuid4())
        try:
            post([v])
            break
        except Exception as exc:
            print(f"  variante refusée : {exc}")
            last = exc
    else:
        raise last
    deadline = time.time() + 900
    while time.time() < deadline:
        time.sleep(8)
        data = post([{"taskType": "getResponse", "taskUUID": task_id}], timeout=60)
        for item in data.get("data", []):
            if item.get("status") == "success" and item.get("videoURL"):
                out.write_bytes(requests.get(item["videoURL"], timeout=300).content)
                print(f"  OK {out.name} coût={item.get('cost')}")
                return
            if item.get("status") == "error":
                raise RuntimeError(f"échec : {item}")
    raise RuntimeError("délai dépassé")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    images = {p.stem: upload(p) for p in sorted(SRC.glob("*.png"))}
    for short, (search, air) in MODELS.items():
        try:
            air = air or find_model(search)
        except Exception as exc:
            print(f"{short} : recherche impossible : {exc}")
            continue
        print(f"== {short} : {air}")
        done = []
        for name, image_id in images.items():
            out = OUT / f"{short}_{name}.mp4"
            try:
                animate(air, image_id, MOTION[name] + STYLE, out)
                done.append(out)
            except Exception as exc:
                print(f"  {name} en échec : {exc}")
        if done:
            lst = OUT / f"{short}_liste.txt"
            lst.write_text("".join(f"file '{p.name}'\n" for p in done))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                            "-vf", "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,fps=30",
                            "-an", "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p",
                            str(OUT / f"{short}_montage.mp4")], check=False)
            lst.unlink()


if __name__ == "__main__":
    main()
