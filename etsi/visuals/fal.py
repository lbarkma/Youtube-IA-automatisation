from __future__ import annotations

import os
from pathlib import Path

import requests

from .base import ImageProvider


class FalProvider(ImageProvider):
    """fal.ai (FLUX par défaut). Secret requis : FAL_KEY."""

    name = "fal"

    def __init__(self, cfg):
        super().__init__(cfg)
        self.key = os.environ.get("FAL_KEY")
        if not self.key:
            raise RuntimeError("FAL_KEY manquant (ou visuals.provider: replicate / --dry-run).")
        self.model = cfg.get_path("visuals.fal_model", "fal-ai/flux/schnell")

    def generate(self, prompt: str, width: int, height: int, out: Path) -> Path:
        # Les modèles FLUX acceptent une taille libre (multiple de 16 conseillé)
        w, h = (width // 16) * 16, (height // 16) * 16
        resp = requests.post(
            f"https://fal.run/{self.model}",
            headers={"Authorization": f"Key {self.key}", "Content-Type": "application/json"},
            json={
                "prompt": self.full_prompt(prompt),
                "image_size": {"width": w, "height": h},
                "num_images": 1,
                "enable_safety_checker": True,
            },
            timeout=300,
        )
        if resp.status_code >= 400:
            raise RuntimeError(f"fal.ai {resp.status_code} : {resp.text[:300]}")
        url = resp.json()["images"][0]["url"]
        return self.download(url, out)
