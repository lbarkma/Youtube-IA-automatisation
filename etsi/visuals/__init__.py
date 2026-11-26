"""Étape 4 : génération des visuels. Le fournisseur est interchangeable (config visuals.provider)."""

from __future__ import annotations

from .base import ImageProvider, generate_all
from .fal import FalProvider
from .placeholder import PlaceholderProvider
from .replicate import ReplicateProvider
from .runware import RunwareProvider, animate_shots

PROVIDERS: dict[str, type[ImageProvider]] = {
    "runware": RunwareProvider,
    "fal": FalProvider,
    "replicate": ReplicateProvider,
    "placeholder": PlaceholderProvider,
}


def get_provider(cfg, dry_run: bool = False) -> ImageProvider:
    name = "placeholder" if dry_run else str(cfg.get_path("visuals.provider", "runware")).lower()
    if name not in PROVIDERS:
        raise ValueError(f"Fournisseur de visuels inconnu : {name!r} (choix : {', '.join(PROVIDERS)})")
    return PROVIDERS[name](cfg)


__all__ = ["ImageProvider", "get_provider", "generate_all", "animate_shots", "PROVIDERS"]
