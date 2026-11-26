from __future__ import annotations

import os
import time
import uuid
from pathlib import Path

import requests

from ..utils import log
from .base import ImageProvider

API = "https://api.runware.ai/v1"


class RunwareProvider(ImageProvider):
    """Runware (Seedream 5.5 par défaut) + animation optionnelle image→vidéo (MiniMax H3 Lite).

    Secret requis : RUNWARE_API_KEY.
    """

    name = "runware"

    def __init__(self, cfg):
        super().__init__(cfg)
        self.key = os.environ.get("RUNWARE_API_KEY")
        if not self.key:
            raise RuntimeError("RUNWARE_API_KEY manquant (ou change visuals.provider / lance avec --dry-run).")
        self.model = cfg.get_path("visuals.runware_model", "bytedance:seedream@5.5")
        self.video_model = cfg.get_path("visuals.animate.model", "minimax:h3@lite")

    # ------------------------------------------------------------------ HTTP
    def _post(self, tasks: list[dict], timeout: int = 180) -> dict:
        resp = requests.post(API, json=tasks, timeout=timeout,
                             headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"})
        data = resp.json() if resp.content else {}
        if resp.status_code >= 400 or data.get("errors"):
            raise RuntimeError(f"Runware {resp.status_code} : {data.get('errors') or resp.text[:300]}")
        return data

    # ------------------------------------------------------------------ images
    def generate(self, prompt: str, width: int, height: int, out: Path) -> Path:
        task = {
            "taskType": "imageInference",
            "taskUUID": str(uuid.uuid4()),
            "model": self.model,
            "positivePrompt": self.full_prompt(prompt),
            "width": int(width),
            "height": int(height),
            "numberResults": 1,
            "outputType": "URL",
            "outputFormat": "PNG",
        }
        item = self._post([task])["data"][0]
        url = item["imageURL"]
        self.download(url, out)
        # On garde l'URL pour pouvoir animer l'image ensuite sans la ré-uploader
        out.with_suffix(".url").write_text(url, encoding="utf-8")
        return out

    # ------------------------------------------------------------------ vidéo
    def animate(self, image: Path, prompt: str, duration: int, out: Path) -> Path:
        url_file = image.with_suffix(".url")
        if not url_file.exists():
            raise RuntimeError("Image sans URL Runware : animation impossible")
        acfg = self.cfg.get_path("visuals.animate", {}) or {}
        task_id = str(uuid.uuid4())
        self._post([{
            "taskType": "videoInference",
            "taskUUID": task_id,
            "model": self.video_model,
            "positivePrompt": f"{prompt.strip().rstrip('.')}. Slow cinematic camera motion, subtle natural movement.",
            "resolution": acfg.get("resolution", "768p"),
            "duration": int(min(15, max(4, duration))),
            "deliveryMethod": "async",
            "outputType": "URL",
            "inputs": {"frameImages": [{"image": url_file.read_text().strip(), "frame": "first"}]},
        }])
        deadline = time.time() + int(acfg.get("timeout_seconds", 900))
        while time.time() < deadline:
            time.sleep(8)
            data = self._post([{"taskType": "getResponse", "taskUUID": task_id}], timeout=60)
            for item in data.get("data", []):
                if item.get("status") == "success" and item.get("videoURL"):
                    resp = requests.get(item["videoURL"], timeout=300)
                    resp.raise_for_status()
                    out.write_bytes(resp.content)
                    return out
                if item.get("status") == "error":
                    raise RuntimeError(f"Runware vidéo en échec : {item}")
        raise RuntimeError("Runware vidéo : délai dépassé")


def animate_shots(provider, shots: list[tuple[Path, str, float]], max_clips: int, folder: Path,
                  clip_seconds: float = 6) -> dict[Path, Path]:
    """Anime les `max_clips` premiers plans de la liste (déjà triée par priorité). Renvoie {image: clip}."""
    if not hasattr(provider, "animate") or max_clips <= 0:
        return {}
    clips = {}
    for i, (image, prompt, seconds) in enumerate(shots[:max_clips]):
        out = folder / f"{image.stem}_anim.mp4"
        duration = int(min(15, max(4, round(min(seconds, clip_seconds)))))
        try:
            log.info("Animation image→vidéo %d/%d (%d s)", i + 1, min(max_clips, len(shots)), duration)
            clips[image] = out if out.exists() else provider.animate(image, prompt, duration, out)
        except Exception as exc:  # une animation ratée ne bloque pas la vidéo : on garde le Ken Burns
            log.warning("Animation ignorée pour %s : %s", image.name, exc)
    return clips
