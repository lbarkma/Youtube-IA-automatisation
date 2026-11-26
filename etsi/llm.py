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
    response = client.beta.messages.parse(
        model=llm.get("model", "claude-opus-5-5"),
        max_tokens=int(llm.get("max_tokens", 48000)),
        system=system,
        messages=[{"role": "user", "content": prompt}],
        output_config={"effort": llm.get("effort", "high")},
        output_format=schema,
        # Si un filtre de sécurité refuse la requête, l'API relance automatiquement
        # sur un modèle de repli adapté (sans liste à maintenir).
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason == "refusal":
        raise LLMError("Claude a refusé la requête (stop_reason=refusal).")
    if response.stop_reason == "max_tokens":
        raise LLMError("Réponse tronquée (max_tokens atteint) : augmente llm.max_tokens.")
    if response.parsed_output is None:
        raise LLMError("Réponse illisible : pas de JSON valide.")
    return response.parsed_output
