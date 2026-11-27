from __future__ import annotations

import time
from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from PIL import Image

from ..utils import log


class ImageProvider(ABC):
    """Interface commune : implémente `generate` pour ajouter un nouveau fournisseur."""

    name = "base"

    def __init__(self, cfg):
        self.cfg = cfg
        self.style = str(cfg.get_path("visuals.style_suffix", "")).strip()
        self.character = " ".join(str(cfg.get_path("visuals.character", "") or "").split())

    def full_prompt(self, prompt: str) -> str:
        """Ajoute la description fixe du héros (personnage récurrent) et le style de la chaîne."""
        prompt = prompt.strip().rstrip(".")
        if self.character and "the hero" in prompt.lower():
            prompt = f"{prompt}. {self.character[0].upper()}{self.character[1:]}"
        return f"{prompt}, {self.style}" if self.style else prompt

    @abstractmethod
    def generate(self, prompt: str, width: int, height: int, out: Path) -> Path:
        """Génère une image et l'écrit dans `out` (PNG/JPG)."""

    # utilitaires partagés -------------------------------------------------
    @staticmethod
    def download(url: str, out: Path) -> Path:
        resp = requests.get(url, timeout=120)
        resp.raise_for_status()
        tmp = out.with_suffix(".download")
        tmp.write_bytes(resp.content)
        Image.open(tmp).convert("RGB").save(out)
        tmp.unlink(missing_ok=True)
        return out

    @staticmethod
    def with_retries(fn, attempts: int = 4):
        for i in range(attempts):
            try:
                return fn()
            except Exception as exc:
                if i == attempts - 1:
                    raise
                wait = 3 * 2 ** i
                log.warning("Génération d'image en échec (%s), nouvel essai dans %ss", exc, wait)
                time.sleep(wait)


def generate_all(provider: ImageProvider, prompts: list[str], width: int, height: int,
                 folder: Path, prefix: str, max_parallel: int = 4) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)

    def job(item):
        i, prompt = item
        out = folder / f"{prefix}_{i:03d}.png"
        if out.exists():
            return out
        log.info("Image %s %d/%d (%s)", prefix, i + 1, len(prompts), provider.name)
        return provider.with_retries(lambda: provider.generate(prompt, width, height, out))

    with ThreadPoolExecutor(max_workers=max(1, max_parallel)) as pool:
        return list(pool.map(job, enumerate(prompts)))
