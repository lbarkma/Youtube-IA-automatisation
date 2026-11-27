"""Miniatures illustrées par IA (Runware) pour la vidéo longue, façon chaînes « Et si » à succès.

Usage : RUNWARE_API_KEY=... python scripts/thumb_ai.py
Sortie : assets/thumb_ai/<variante>_<n>.png  (le texte et les étiquettes sont ajoutés ensuite, en retouche).
Chaque modèle de la liste est essayé ; un modèle refusé par Runware est simplement ignoré.
"""
from __future__ import annotations

import os
import uuid
from pathlib import Path

import requests

API = "https://api.runware.ai/v1"
OUT = Path("assets/thumb_ai")
MODELS = ["bytedance:seedream@5.5", "google:4@3", "openai:4@1"]

STYLE = ("vibrant cartoon anime illustration in the style of a viral YouTube thumbnail, thick clean black outlines, "
         "glossy cel shading, very saturated colors, dramatic rim lighting, exaggerated facial expressions, "
         "sharp focus, high detail, no text, no letters, no watermark")
HERO = ("a teenage boy cartoon character with a perfectly round glossy solid black head with no hair, no mouth lines "
        "except when expressive, two huge round white eyes with small black pupils and thick white eyebrows, "
        "wearing a turquoise hoodie")
CRUSH = ("a cute teenage girl cartoon character with long red hair in a high ponytail with a pink bow, "
         "big shiny eyes, wearing a loose pink school hoodie and jeans, fully clothed, wholesome")

VARIANTS = {
    "A_crush": (f"Split-screen composition divided by a glowing diagonal light streak. Left half: {HERO}, extreme "
                "close-up, shocked and blushing, sweat drops, hand on cheek, a soft glowing purple aura around his "
                "head as if hearing thoughts, blue school corridor background. Right half: {CRUSH}, close-up, "
                "sitting by a sunny classroom window, blushing and smiling shyly, small pink hearts floating, "
                "a big empty white thought bubble above her head. Lots of empty space at the top left and "
                "bottom right for labels").replace("{CRUSH}", CRUSH),
    "B_foule": (f"{HERO}, close-up in the center, eyes glowing bright purple, both hands on his head, overwhelmed, "
                "dozens of floating empty white thought bubbles coming from classmates in a crowded school hallway "
                "around him, purple and pink energy waves around his head, dynamic perspective"),
    "C_inconnu": (f"Over-the-shoulder suspense shot at night in front of a high school: in the foreground {HERO}, "
                  "close-up, terrified, sweat drops, purple glowing aura around his head; in the background a tall "
                  "mysterious man in a grey suit with dark sunglasses smiling coldly, above the man a thought "
                  "bubble filled only with TV static noise; dramatic blue night light and warm street lamp"),
}


def post(key: str, tasks: list[dict]) -> dict:
    r = requests.post(API, json=tasks, timeout=240,
                      headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    data = r.json() if r.content else {}
    if r.status_code >= 400 or data.get("errors"):
        raise RuntimeError(f"{r.status_code} {data.get('errors') or r.text[:300]}")
    return data


def main() -> None:
    key = os.environ["RUNWARE_API_KEY"]
    OUT.mkdir(parents=True, exist_ok=True)
    report = []
    for model in MODELS:
        tag = model.split(":")[0]
        for name, prompt in VARIANTS.items():
            task = {"taskType": "imageInference", "taskUUID": str(uuid.uuid4()), "model": model,
                    "positivePrompt": f"{prompt}. {STYLE}", "width": 2048, "height": 1152,
                    "numberResults": 2, "outputType": "URL", "outputFormat": "PNG"}
            try:
                items = post(key, [task])["data"]
            except Exception as exc:  # modèle indisponible ou taille refusée : on essaie en 1344x768
                try:
                    task.update(width=1344, height=768, taskUUID=str(uuid.uuid4()))
                    items = post(key, [task])["data"]
                except Exception as exc2:
                    report.append(f"{model} {name} : ÉCHEC {exc2}")
                    print(report[-1])
                    continue
            for i, it in enumerate(items):
                out = OUT / f"{name}_{tag}_{i}.png"
                out.write_bytes(requests.get(it["imageURL"], timeout=120).content)
                report.append(f"{model} {name} -> {out.name} (coût {it.get('cost', '?')})")
                print(report[-1])
    (OUT / "rapport.txt").write_text("\n".join(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
