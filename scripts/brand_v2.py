"""Nouvelle icône + fond de bannière Ifstorm (Runware), 13/12/2026.

Demande de Bryan : un personnage qui nous ressemble, dans l'esprit des icônes de chaînes « Et si » FR
(mascotte cartoon en sweat), mais avec un sweat VERT (ou une couleur qui attire l'œil) et des couleurs claires.
Personnage original : pas de copie d'une autre chaîne.

Usage : RUNWARE_API_KEY=... python scripts/brand_v2.py
Sortie : assets/branding_v2/<variante>_<modele>_<n>.png (texte de la bannière ajouté ensuite en retouche).
"""
from __future__ import annotations

import os
import uuid
from pathlib import Path

import requests

API = "https://api.runware.ai/v1"
OUT = Path("assets/branding_v2")
MODELS = ["bytedance:seedream@5.5", "google:4@3"]

STYLE = ("clean modern 2D cartoon mascot illustration, YouTube channel profile picture, thick smooth dark navy "
         "outlines, flat cel shading with soft highlights, very bright cheerful saturated colors, high contrast, "
         "sharp, simple readable shapes even at tiny size, no text, no letters, no watermark")
HERO = ("an original cartoon teenage boy mascot with a big perfectly round smooth head, light warm skin, "
        "short messy dark brown hair with one spiky tuft, big expressive eyes with round dark irises and a white "
        "shine, thick confident eyebrows, a wide cheeky grin, wearing a bright lime green oversized hoodie with "
        "white drawstrings and a small white lightning-bolt question mark logo on the chest")

VARIANTS = {
    # Icônes carrées : perso centré, buste, fond uni vif.
    "icone_A_pointe": (f"{HERO}, chest-up portrait centered, pointing straight at the viewer with one finger, "
                       "winking, playful. Plain sunny yellow background with a soft radial glow behind the head", 1024, 1024),
    "icone_B_pouce": (f"{HERO}, chest-up portrait centered, giving a big thumbs up, excited sparkling eyes. "
                      "Plain bright orange background with a soft radial glow behind the head", 1024, 1024),
    "icone_C_choc": (f"{HERO}, chest-up portrait centered, both hands on his cheeks, amazed open mouth, "
                     "small star sparkles around the head. Plain light sky blue background with a soft glow", 1024, 1024),
    # Fond de bannière 16:9 : perso à droite, beaucoup de place libre au centre pour le titre.
    "banniere": (f"Wide banner composition. On the right third: {HERO}, waist-up, waving happily at the viewer. "
                 "The center and left two thirds are an empty bright cartoon sky gradient from sunny yellow to "
                 "light orange with a few soft white clouds and small floating question marks drawn as simple "
                 "shapes, large empty space in the middle for a title", 2048, 1152),
    # Bandeau 4:1 = zone visible de la bannière sur téléphone : perso entier (tête + buste) avec de la marge.
    "bandeau41": (f"Very wide 4:1 panoramic banner. {HERO}, waist-up, waving happily at the viewer, placed at about "
                  "72 percent from the left edge, his whole head and shoulders clearly inside the frame with generous "
                  "empty margin above his hair and on his right side. Background: bright cartoon sky gradient from "
                  "sunny yellow to light orange, a few soft white clouds, gentle orange hills at the very bottom, "
                  "a few small white floating question marks. The left 55 percent is empty sky for a big title", 4096, 1024),
}
ONLY = [v for v in os.environ.get("ONLY", "").split(",") if v]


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
        for name, (prompt, w, h) in VARIANTS.items():
            if ONLY and name not in ONLY:
                continue
            task = {"taskType": "imageInference", "taskUUID": str(uuid.uuid4()), "model": model,
                    "positivePrompt": f"{prompt}. {STYLE}", "width": w, "height": h,
                    "numberResults": 2, "outputType": "URL", "outputFormat": "PNG"}
            try:
                items = post(key, [task])["data"]
            except Exception:
                try:
                    small = (1024, 1024) if w == h else ((2048, 512) if w == 4 * h else (1344, 768))
                    task.update(width=small[0], height=small[1], taskUUID=str(uuid.uuid4()))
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
    (OUT / f"rapport{'_' + '_'.join(ONLY) if ONLY else ''}.txt").write_text("\n".join(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
