from __future__ import annotations

import os
import time
from pathlib import Path

import requests

from .base import ImageProvider


def _aspect_ratio(width: int, height: int) -> str:
    ratio = width / height
    options = {"16:9": 16 / 9, "9:16": 9 / 16, "1:1": 1.0, "4:3": 4 / 3, "3:4": 3 / 4}
    return min(options, key=lambda k: abs(options[k] - ratio))


class ReplicateProvider(ImageProvider):
    """Replicate (FLUX schnell par défaut). Secret requis : REPLICATE_API_TOKEN."""

    name = "replicate"

    def __init__(self, cfg):
        super().__init__(cfg)
        self.token = os.environ.get("REPLICATE_API_TOKEN")
        if not self.token:
            raise RuntimeError("REPLICATE_API_TOKEN manquant (ou visuals.provider: fal / --dry-run).")
        self.model = cfg.get_path("visuals.replicate_model", "black-forest-labs/flux-schnell")

    def generate(self, prompt: str, width: int, height: int, out: Path) -> Path:
        headers = {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json", "Prefer": "wait"}
        resp = requests.post(
            f"https://api.replicate.com/v1/models/{self.model}/predictions",
            headers=headers,
            json={"input": {"prompt": self.full_prompt(prompt), "aspect_ratio": _aspect_ratio(width, height),
                            "output_format": "png", "num_outputs": 1}},
            timeout=300,
        )
        if resp.status_code >= 400:
            raise RuntimeError(f"Replicate {resp.status_code} : {resp.text[:300]}")
        pred = resp.json()
        deadline = time.time() + 300
        while pred.get("status") not in ("succeeded", "failed", "canceled"):
            if time.time() > deadline:
                raise RuntimeError("Replicate : délai dépassé")
            time.sleep(2)
            pred = requests.get(pred["urls"]["get"], headers=headers, timeout=60).json()
        if pred["status"] != "succeeded":
            raise RuntimeError(f"Replicate : {pred.get('error')}")
        output = pred["output"]
        url = output[0] if isinstance(output, list) else output
        return self.download(url, out)
