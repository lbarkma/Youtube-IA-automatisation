"""Appels à l'API Anthropic (Claude) avec sortie structurée validée par Pydantic."""

from __future__ import annotations

import os
from typing import TypeVar

from pydantic import BaseModel

from .config import Config

T = TypeVar("T", bound=BaseModel)


class LLMError(RuntimeError):
    pass


def ask_structured(cfg: Config, system: str, prompt: str, schema: type[T]) -> T:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise LLMError("ANTHROPIC_API_KEY manquant (ou lance avec --dry-run).")

    import anthropic

    llm = cfg.section("llm")
    # Timeout explicite : les scripts longs (vidéo longue + histoire verticale) demandent de grosses réponses.
    client = anthropic.Anthropic(max_retries=4, timeout=float(llm.get("timeout_seconds", 1800)))
    from anthropic.lib._parse._transform import to_json_output_format

    fmt = to_json_output_format(schema)
    _all_required(fmt["schema"])  # l'API limite le nombre de champs optionnels : tout devient obligatoire
    # Streaming : obligatoire pour les grosses réponses (script de 10 min + plans animés, jusqu'à 128k jetons).
    with client.beta.messages.stream(
        model=llm.get("model", "claude-opus-5-5"),
        max_tokens=int(llm.get("max_tokens", 48000)),
        system=system,
        messages=[{"role": "user", "content": prompt}],
        output_config={"effort": llm.get("effort", "high"), "format": fmt},
        # Si un filtre de sécurité refuse la requête, l'API relance automatiquement
        # sur un modèle de repli adapté (sans liste à maintenir).
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    ) as stream:
        response = stream.get_final_message()
    if response.stop_reason == "refusal":
        raise LLMError("Claude a refusé la requête (stop_reason=refusal).")
    if response.stop_reason == "max_tokens":
        raise LLMError("Réponse tronquée (max_tokens atteint) : augmente llm.max_tokens.")
    text = "".join(getattr(b, "text", "") for b in response.content if getattr(b, "type", "") == "text")
    try:
        return schema.model_validate_json(text)
    except Exception as e:  # noqa: BLE001
        raise LLMError(f"Réponse illisible : {e}") from e


def _all_required(node) -> None:
    """Rend obligatoires toutes les propriétés des objets du schéma (sans changer les modèles Pydantic)."""
    if isinstance(node, dict):
        if node.get("type") == "object" and "properties" in node:
            node["required"] = list(node["properties"])
        for v in node.values():
            _all_required(v)
    elif isinstance(node, list):
        for v in node:
            _all_required(v)
