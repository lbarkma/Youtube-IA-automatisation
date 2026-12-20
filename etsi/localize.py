"""Titres et descriptions traduits (localizations YouTube) pour toucher les spectateurs étrangers, comme TOI.

20/12 (Bryan) : la longue « monstre » de TOI a 13 pistes audio doublées (doublage automatique YouTube) et des
commentaires anglais, espagnols, allemands… Le doublage automatique est activé sur Ifstorm (Studio > Paramètres >
Chaîne > Paramètres avancés) : YouTube double lui-même l'audio de chaque nouvelle vidéo. Ce module ajoute à chaque
mise en ligne le titre et la description dans les mêmes langues, pour qu'un étranger voie un titre dans sa langue
dans ses recommandations (sinon il ne clique pas, même si l'audio doublé existe).

Liste des langues : config.yaml publish.localize_langs. Échec de traduction = vidéo publiée quand même.
"""

from __future__ import annotations

import logging

from pydantic import BaseModel

from .config import Config

log = logging.getLogger(__name__)

# Langues du doublage automatique YouTube (celles de la longue TOI « père violent », 20/12).
LANG_NAMES = {
    "en": "anglais", "es": "espagnol", "pt": "portugais (Brésil)", "de": "allemand", "it": "italien",
    "ar": "arabe", "hi": "hindi", "id": "indonésien", "tr": "turc", "ko": "coréen", "th": "thaï",
    "ro": "roumain", "fil": "filipino", "ja": "japonais", "pl": "polonais", "nl": "néerlandais",
}

SYSTEM = (
    "Tu traduis les titres et descriptions de vidéos YouTube d'une chaîne française d'histoires animées "
    "« Et si tu… ? » (le spectateur est le héros). Pour chaque langue : un titre NATUREL et accrocheur comme un "
    "créateur natif l'écrirait (garde les MAJUSCULES d'insistance, les emojis et #Shorts s'il y est), jamais une "
    "traduction mot à mot ; 100 caractères maximum. Description : même sens, mêmes hashtags traduits quand c'est "
    "naturel (#Shorts reste #Shorts). Ne mentionne jamais l'IA ni le doublage."
)


class Localization(BaseModel):
    lang: str
    title: str
    description: str


class Localizations(BaseModel):
    items: list[Localization]


def langs_for(cfg: Config, source: str) -> list[str]:
    langs = cfg.get_path("publish.localize_langs", []) or []
    return [lang for lang in langs if lang != source]


def translate(cfg: Config, title: str, description: str, langs: list[str]) -> dict[str, dict[str, str]]:
    """{"en": {"title": …, "description": …}, …} pour les langues demandées (celles qui manquent sont ignorées)."""
    if not langs:
        return {}
    from .llm import ask_structured

    wanted = ", ".join(f"{code} ({LANG_NAMES.get(code, code)})" for code in langs)
    prompt = (f"Langues (code entre parenthèses à recopier dans « lang ») : {wanted}\n\n"
              f"TITRE :\n{title}\n\nDESCRIPTION :\n{description[:3000]}")
    # Petite tâche : effort bas, réponse courte (quelques centimes par vidéo).
    small = Config({**cfg, "llm": {**cfg.section("llm"), "effort": "low", "max_tokens": 16000,
                                   "timeout_seconds": 300}})
    res = ask_structured(small, SYSTEM, prompt, Localizations)
    out = {}
    for it in res.items:
        code = it.lang.strip().lower()
        if code in langs and it.title.strip():
            out[code] = {"title": it.title.strip()[:100], "description": it.description.strip()[:4900]}
    return out


def auto_localizations(cfg: Config, title: str, description: str,
                       existing: dict[str, dict[str, str]] | None = None) -> dict[str, dict[str, str]] | None:
    """Fusionne les traductions automatiques avec celles déjà fournies (qui restent prioritaires)."""
    existing = dict(existing or {})
    source = cfg["channel"]["language"]
    langs = [lang for lang in langs_for(cfg, source) if lang not in existing]
    if langs:
        try:
            auto = translate(cfg, title, description, langs)
            log.info("Titres traduits : %s", ", ".join(sorted(auto)) or "aucun")
            for code, loc in auto.items():
                existing.setdefault(code, loc)
        except Exception as exc:  # noqa: BLE001 — la vidéo part quand même, en français seul
            log.warning("Traduction des titres impossible (%s) : vidéo envoyée sans titres traduits", exc)
    return existing or None
