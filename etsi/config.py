"""Chargement de la configuration (config.yaml + surcharges par variables d'environnement)."""

from __future__ import annotations

import copy
import os
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "config.yaml"
ENV_PREFIX = "ETSI__"


class Config(dict):
    """Dictionnaire avec accès par chemin pointé : cfg.get_path("video.long.width")."""

    def get_path(self, dotted: str, default: Any = None) -> Any:
        node: Any = self
        for part in dotted.split("."):
            if not isinstance(node, dict) or part not in node:
                return default
            node = node[part]
        return node

    def section(self, name: str) -> dict:
        return self.get(name, {}) or {}


def _coerce(value: str) -> Any:
    low = value.lower()
    if low in {"true", "yes", "oui", "1"}:
        return True
    if low in {"false", "no", "non", "0"}:
        return False
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        return value


def _apply_env(data: dict, environ: dict[str, str]) -> None:
    for key, raw in environ.items():
        if not key.startswith(ENV_PREFIX) or not raw:
            continue
        parts = [p.lower() for p in key[len(ENV_PREFIX):].split("__") if p]
        node = data
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        node[parts[-1]] = _coerce(raw)


def load_config(path: str | os.PathLike | None = None, environ: dict[str, str] | None = None) -> Config:
    cfg_path = Path(path) if path else DEFAULT_CONFIG
    with open(cfg_path, encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    data = copy.deepcopy(data)
    env = dict(os.environ if environ is None else environ)
    _apply_env(data, env)

    # Raccourcis pratiques depuis les secrets GitHub
    if env.get("ELEVENLABS_VOICE_ID"):
        data.setdefault("voice", {})["voice_id"] = env["ELEVENLABS_VOICE_ID"]
    if env.get("CHANNEL_LANGUAGE"):
        data.setdefault("channel", {})["language"] = env["CHANNEL_LANGUAGE"]
    if env.get("PUBLISH_MODE"):
        data.setdefault("publish", {})["mode"] = env["PUBLISH_MODE"]
    if env.get("VISUALS_PROVIDER"):
        data.setdefault("visuals", {})["provider"] = env["VISUALS_PROVIDER"]

    lang = str(data.get("channel", {}).get("language", "fr")).lower()
    if lang not in {"fr", "en"}:
        raise ValueError(f"Langue non supportée : {lang!r} (attendu : fr ou en)")
    data["channel"]["language"] = lang

    mode = str(data.get("publish", {}).get("mode", "review")).lower()
    if mode not in {"review", "auto", "manual"}:
        raise ValueError(f"publish.mode invalide : {mode!r} (attendu : review, auto ou manual)")
    data["publish"]["mode"] = mode
    return Config(data)


def resolve(path: str) -> Path:
    """Résout un chemin relatif à la racine du dépôt."""
    p = Path(path)
    return p if p.is_absolute() else ROOT / p
