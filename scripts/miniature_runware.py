"""Miniature illustrée d'une longue, style TOI, avec Runware (règle de Bryan : jamais une image du moteur).

    RUNWARE_API_KEY=... python scripts/miniature_runware.py .github/miniature_runware.json

{"etape": "solde"}                 lit seulement le solde (gratuit)
{"etape": "image", "nom": "...", "demande": "data/longues/miniature_xxx.json"}   une seule image, seulement si le solde suffit
Le fichier de demande donne "prompt" et "refs" (adresses ou images du dépôt : 2 vraies miniatures de TOI pour le style,
puis notre image Blender pour les personnages). Sortie : miniatures/<nom>.png (2752 × 1536) et <nom>.jpg (1280 × 720).
"""
from __future__ import annotations

import base64
import io
import json
import os
import sys
import uuid
from pathlib import Path

import requests
from PIL import Image

API = "https://api.runware.ai/v1"
MODELE, L, H, PRIX = "google:4@3", 2752, 1536, 0.103   # prix relevé le 17/12/2026


def post(tache: dict, timeout: int = 240) -> dict:
    r = requests.post(API, json=[dict(tache, taskUUID=str(uuid.uuid4()))], timeout=timeout,
                      headers={"Authorization": f"Bearer {os.environ['RUNWARE_API_KEY']}"})
    d = r.json() if r.content else {}
    if r.status_code >= 400 or d.get("errors"):
        raise SystemExit(f"Runware refuse : {r.status_code} {d.get('errors') or r.text[:300]}")
    return d["data"][0]


def solde() -> float | None:
    """Seul le montant est affiché : les journaux du dépôt sont publics."""
    def chercher(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k.lower() == "balance":
                    return float(v if not isinstance(v, dict) else v.get("amount", 0))
                r = chercher(v)
                if r is not None:
                    return r
        return None
    return chercher(post({"taskType": "accountManagement", "operation": "getDetails"}, 60))


def reference(ref: str) -> str:
    if ref.startswith("https://"):
        return ref
    im = Image.open(ref).convert("RGB")
    im.thumbnail((1600, 1600))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=92)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def main(demande: Path) -> None:
    m = json.loads(demande.read_text(encoding="utf-8"))
    s = solde()
    print("SOLDE", s, "$")
    if m["etape"] == "solde":
        return
    if s is not None and s < PRIX:
        raise SystemExit(f"Solde trop bas pour une image ({PRIX} $).")
    d = json.loads(Path(m["demande"]).read_text(encoding="utf-8"))
    it = post({"taskType": "imageInference", "model": MODELE, "positivePrompt": d["prompt"], "width": L, "height": H, "numberResults": 1,
               "outputType": "URL", "outputFormat": "PNG", "includeCost": True, "inputs": {"referenceImages": [reference(r) for r in d["refs"]]}})
    out = Path("miniatures")
    out.mkdir(exist_ok=True)
    png = out / f"{m['nom']}.png"
    png.write_bytes(requests.get(it["imageURL"], timeout=180).content)
    Image.open(png).convert("RGB").resize((1280, 720), Image.LANCZOS).save(png.with_suffix(".jpg"), quality=93)
    print("IMAGE", png, "coût", it.get("cost"), "$")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
