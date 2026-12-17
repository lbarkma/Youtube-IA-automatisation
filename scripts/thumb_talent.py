"""Miniature de la longue « talent » (16/12), style TOI, même méthode que scripts/thumb_toi.py.

Recette de la référence : illustration manga très colorée, salle de classe lumineuse, DEUX persos en gros plan qui
s'opposent (un calme / un choqué), DEUX objets qui racontent l'histoire, émotions énormes (sueur, rougeur, zZZ).
Le texte (2 mots jaunes + flèche) est ajouté ensuite en retouche (scripts/thumb_toi_texte.py).
Usage : RUNWARE_API_KEY=... python scripts/thumb_toi.py   → assets/thumb_toi/<variante>_<modèle>_<n>.png
"""
from __future__ import annotations

import json
import os
import uuid
from pathlib import Path

import requests

API = "https://api.runware.ai/v1"
OUT = Path("assets/thumb_talent")
MODELS = [("google:4@3", 2752, 1536)]   # 13/12 Bryan : UNE seule miniature, UN seul modèle (crédits Runware)
# 16/12 longue « Et si tu pouvais COPIER n'importe quel TALENT en serrant une main ? » : style TOI (2 vraies miniatures TOI en référence),
# contraste chiffré en étiquettes comme chez TOI (« 3 SECONDES » / « 20 ANS DE PIANO »), héros en sweat VERT comme dans la vidéo.
REFS = ["https://i.ytimg.com/vi/uwikhFykXXQ/maxresdefault.jpg", "https://i.ytimg.com/vi/J_uHAtkh_FI/maxresdefault.jpg"]
STYLE = ("Copy EXACTLY the art style of the two reference images: same drawing style, same white round-headed hero, same thick black "
         "outlines, same glossy saturated colors, same bright sunny lighting, same label font. No watermark")
VARIANTS = {
    "talent_piano": ("YouTube thumbnail, 16:9. Use the references ONLY for the art style and for the white round-headed hero; invent the scene "
                     "and the other characters. Very vivid colors, big sunny train station hall with a glass roof and a black upright piano. "
                     "Left, HUGE, mid-body: the same white round-headed hero (a young adult student), wearing a GREEN hoodie and a silver ring, "
                     "sitting at the piano, his left hand flying over the keys like a virtuoso with golden musical notes bursting out, smug "
                     "half-closed eyes and confident smirk, while his right hand is still shaking the hand of the old man, a bright magic spark "
                     "flashing where their hands meet. Right, HUGE, mid-body: a grumpy old street pianist with a brown flat cap, grey mustache "
                     "and brown jacket, eyes popping out, jaw dropped, sweat drops. In the background, a crowd of travelers staring with jaws "
                     "dropped, some filming with their phones. Big comic labels like reference 1, bold red letters with thick white outline: "
                     "\"3 SECONDES\" with a small arrow pointing at the hero, and \"20 ANS DE PIANO\" with a small arrow pointing at the old man"),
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
            if globals().get("REFS"):
                task["inputs"] = {"referenceImages": REFS}
            try:
                items = post(key, [task])["data"]
            except Exception as exc:
                report.append(f"{model} {name} : ÉCHEC {exc}"); print(report[-1]); continue
            for i, it in enumerate(items):
                if not it.get("imageURL"):
                    report.append(f"{model} {name} : PAS D'IMAGE {json.dumps(it)[:400]}"); print(report[-1]); continue
                out = OUT / f"{name}_{tag}_{i}.png"
                out.write_bytes(requests.get(it["imageURL"], timeout=120).content)
                report.append(f"{model} {name} -> {out.name} (coût {it.get('cost', '?')})"); print(report[-1])
    (OUT / "rapport.txt").write_text("\n".join(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
