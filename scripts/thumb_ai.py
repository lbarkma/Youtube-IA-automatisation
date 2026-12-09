"""Miniatures IA de la longue « Le monstre » (07/12, Bryan : « la minia est nulle, refais ») :
gros plan visage expressif, danger clair, éclairage ciné, aucune lettre (texte ajouté ensuite en code).
Lancé par thumb-ai.yml (workflow_dispatch sur la branche) → assets/thumb_ai/monstre/."""
import os
import uuid
from pathlib import Path

import requests

API = "https://api.runware.ai/v1"
STYLE = ("cinematic digital painting, high-end animated movie style, semi-realistic, dramatic night lighting with warm "
         "orange key light and cold blue shadows, extreme close-up, hyper expressive face, glossy sweat and tears, "
         "sharp focus, rich saturated colors, viral YouTube thumbnail composition, faces large and filling the right "
         "two thirds of the frame, empty dark space on the left third, no text, no letters, no words, no watermark")
PROMPTS = {
    "batte": "extreme close-up of a terrified unshaven father in his thirties with a dirty white tank top, sweating, "
             "eyes wide, a little girl with orange pigtails clinging to his arm crying; just behind them in a doorway, "
             "a huge bald man in a black leather jacket raising a baseball bat, his face lit red, menacing",
    "dessin": "extreme close-up of a scared little girl with orange pigtails and big teary eyes holding up a child's "
              "crayon drawing of a black monster with red horns and a beer bottle, behind her the dark blurred "
              "silhouette of her drunk father with glowing eyes in a doorway",
    "miroir": "a tired unshaven father with messy black hair staring at himself in a cracked bathroom mirror, shocked "
              "and crying, his reflection in the mirror is a dark menacing monster version of himself with red eyes "
              "and horns holding a beer can, single bulb light",
}


def main() -> None:
    key = os.environ["RUNWARE_API_KEY"]
    out = Path("assets/thumb_ai/monstre")
    out.mkdir(parents=True, exist_ok=True)
    for name, p in PROMPTS.items():
        task = {"taskType": "imageInference", "taskUUID": str(uuid.uuid4()), "model": "bytedance:seedream@5.5",
                "positivePrompt": f"{p}. {STYLE}", "width": 2048, "height": 1152, "numberResults": 2,
                "outputType": "URL", "outputFormat": "JPG"}
        r = requests.post(API, json=[task], timeout=300,
                          headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        data = r.json() if r.content else {}
        if r.status_code >= 400 or data.get("errors"):
            print(name, "ERREUR", r.status_code, data.get("errors") or r.text[:300])
            continue
        for i, item in enumerate(data["data"]):
            (out / f"{name}_{i}.jpg").write_bytes(requests.get(item["imageURL"], timeout=120).content)
            print(name, i, "ok", item.get("cost", ""))


if __name__ == "__main__":
    main()
