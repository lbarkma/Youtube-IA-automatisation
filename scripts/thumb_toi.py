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
MODELS = [("bytedance:seedream@5.5", 2048, 1152), ("google:4@3", 2752, 1536)]   # openai:4@1 = modèle refusé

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

# 13/12 exemple demandé par Bryan : « Et si tu recommençais ta vie mais avec tous tes souvenirs ? »
HERO = ("a 6-year-old cartoon boy with a big perfectly round WHITE head (no skin color, like a white ball), small dark round eyes, "
        "thick dark purple outlines, wearing a tiny blue hoodie, calm smug confident half-smile like an adult")
VARIANTS = {
    "C_souvenirs_tableau": (f"Bright sunny kindergarten classroom with colorful drawings on the walls and blurred little kids. "
                            f"Center-left, close-up: {HERO}, standing on a small chair in front of a green chalkboard completely filled "
                            "with very advanced math equations and a stock market chart going up, chalk in hand, looking back at the viewer. "
                            "Right, close-up: a young female teacher, jaw dropped, eyes popping out, sweat drops, dropping her coffee mug. "
                            "Empty space at the top right for a title"),
    "D_souvenirs_bebe": (f"Cozy bright bedroom. Left, close-up: a baby version of the character (big perfectly round WHITE head, small dark "
                         "round eyes, thick dark purple outlines) sitting in a wooden crib, wearing a onesie, calmly holding a smartphone showing "
                         "a green stock chart going up and a lottery ticket in the other hand, smug adult smile. Right, close-up: his young "
                         "mother and father, both totally shocked, eyes huge, sweat drops, the father dropping a baby bottle. "
                         "Empty space at the top for a title"),
}


# 13/12 longue test « Et si tu pouvais choisir ton ÂGE chaque matin ? » (même recette que la B bébé que Bryan préfère)
ADULT = ("a 30-year-old cartoon man with a big perfectly round WHITE head (no skin color, like a white ball), small dark round eyes, "
         "short stubble beard drawn with dark dots, thick dark purple outlines, very tall, wearing a blue hoodie with light-blue strings")
CLOCK = "a red twin-bell alarm clock whose dial has an extra golden age wheel with the numbers 7, 13, 30, 80"
VARIANTS = {
    "E_age_classe": (f"Bright sunny middle-school classroom full of blurred 13-year-old students. Left, close-up: {ADULT}, squeezed at a tiny school desk "
                     f"that is far too small for him, knees above the desk, calm smug smile, holding {CLOCK} in one hand. Right, close-up: a cartoon "
                     "female teacher with big round glasses, jaw dropped, eyes popping out, sweat drops, dropping her chalk. Empty space at the top right for a title"),
    "F_age_reveil": (f"Cozy bright teenage bedroom in the morning, sun through the window. Center-left, close-up: a 13-year-old cartoon boy with a big perfectly "
                     f"round WHITE head, small dark round eyes, thick dark purple outlines, blue hoodie, sitting in bed and turning the golden wheel of {CLOCK} "
                     "with a mischievous grin; glowing magic sparkles come out of the clock. Behind him, three translucent glowing versions of himself: a 7-year-old kid, "
                     "a tall 30-year-old with a stubble beard, and an 80-year-old with a white mustache and a cane. Right, close-up: his little sister with pigtails "
                     "at the door, totally shocked, eyes huge, dropping her cereal bowl. Empty space at the top for a title"),
    "G_age_panier": (f"Sunny town stadium with a red running track and a basketball hoop. Left, close-up: {ADULT}, easily reaching up to grab a school "
                     "backpack hanging from the top of the basketball hoop, smug half-smile. Right, close-up: a cartoon teenage bully boy in a red hoodie "
                     "(big round white head), shocked, eyes huge, sweat drops, phone falling from his hand. Empty space at the top right for a title"),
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
