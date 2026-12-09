"""Miniatures « style TOI » (09/12, modèle de Bryan : longue TOI « Tu as dormi pendant tous les cours… »).

Recette de la référence : illustration manga très colorée, salle de classe lumineuse, DEUX persos en gros plan qui
s'opposent (un calme / un choqué), DEUX objets qui racontent l'histoire, émotions énormes (sueur, rougeur, zZZ).
Le texte (2 mots jaunes + flèche) est ajouté ensuite en retouche (scripts/thumb_toi_texte.py).
Usage : RUNWARE_API_KEY=... python scripts/thumb_toi.py   → assets/thumb_toi/<variante>_<modèle>_<n>.png
"""
from __future__ import annotations

import os
import uuid
from pathlib import Path

import requests

API = "https://api.runware.ai/v1"
OUT = Path("assets/thumb_toi")
MODELS = [("bytedance:seedream@5.5", 2048, 1152), ("google:4@3", 2752, 1536), ("openai:4@1", 1536, 1024)]

STYLE = ("bright colorful anime-style YouTube thumbnail illustration, clean thick dark outlines, soft cel shading, "
         "very saturated warm colors, sunny classroom light, big exaggerated cartoon expressions, sharp focus, "
         "high detail, no text, no letters, no numbers except those described, no watermark")
LUCAS = ("a skinny 12-year-old cartoon schoolboy with a big round head, messy brown hair, a band-aid on his forehead, "
         "a purple black eye, wearing a grey-blue hoodie")
DYLAN = ("a smug teenage bully cartoon boy with a black baseball cap and a red hoodie, cracking his knuckles, "
         "evil confident grin")

VARIANTS = {
    "A_telephone": (f"Two characters side by side at school desks in a bright sunny classroom full of blurred students. "
                    f"Left, close-up: {LUCAS}, terrified, sweat drops, staring at a smartphone in his shaking hands "
                    "whose screen shows a big red notification badge. Right, close-up: " + DYLAN + ", leaning over "
                    "and looking at him. Empty space at the top for a title"),
    "B_toilettes": (f"Close-up of {LUCAS} in the foreground at his desk, eyes wide with fear, sweat, hand clutching a "
                    "small handwritten note. Behind him in the classroom, " + DYLAN + " and two laughing friends point "
                    "at him; a wall clock shows 9:54. Empty space at the top left for a title"),
}


def post(key: str, tasks: list[dict]) -> dict:
    r = requests.post(API, json=tasks, timeout=240, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    data = r.json() if r.content else {}
    if r.status_code >= 400 or data.get("errors"):
        raise RuntimeError(f"{r.status_code} {data.get('errors') or r.text[:300]}")
    return data


def main() -> None:
    key = os.environ["RUNWARE_API_KEY"]
    OUT.mkdir(parents=True, exist_ok=True)
    report = []
    for model, w, h in MODELS:
        tag = model.split(":")[0]
        for name, prompt in VARIANTS.items():
            task = {"taskType": "imageInference", "taskUUID": str(uuid.uuid4()), "model": model, "positivePrompt": f"{prompt}. {STYLE}",
                    "width": w, "height": h, "numberResults": 1, "outputType": "URL", "outputFormat": "PNG"}
            try:
                items = post(key, [task])["data"]
            except Exception as exc:
                report.append(f"{model} {name} : ÉCHEC {exc}"); print(report[-1]); continue
            for i, it in enumerate(items):
                out = OUT / f"{name}_{tag}_{i}.png"
                out.write_bytes(requests.get(it["imageURL"], timeout=120).content)
                report.append(f"{model} {name} -> {out.name} (coût {it.get('cost', '?')})"); print(report[-1])
    (OUT / "rapport.txt").write_text("\n".join(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
