"""Étape 1 : choix du sujet (idées perso > tendances + Claude), sans doublon."""

from __future__ import annotations

import json
import random
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import requests

from .config import Config, resolve
from .llm import ask_structured
from .models import TopicIdea, TopicIdeas
from .utils import log, strip_accents

STOPWORDS = {
    "fr": set("et si la le les un une des de du d l a au aux en sur dans que qui se sa son ses nous on tout toute toutes tous etait etaient avait avaient soudain jour demain plus pas ne".split()),
    "en": set("what if the a an of to in on and was were had all every suddenly would earth's tomorrow day no".split()),
}

# Idées de secours (utilisées en dry-run ou si Claude est indisponible)
FALLBACK_IDEAS = {
    "fr": [
        "Et si la Terre arrêtait de tourner ?",
        "Et si la Lune disparaissait ?",
        "Et si les océans s'évaporaient en une nuit ?",
        "Et si le Soleil s'éteignait pendant une semaine ?",
        "Et si l'oxygène doublait dans l'atmosphère ?",
        "Et si on creusait un tunnel à travers la Terre ?",
        "Et si les insectes disparaissaient ?",
        "Et si la gravité diminuait de moitié ?",
    ],
    "en": [
        "What if the Earth stopped spinning?",
        "What if the Moon disappeared?",
        "What if the oceans evaporated overnight?",
        "What if the Sun went dark for a week?",
        "What if the oxygen in the air doubled?",
        "What if we dug a tunnel through the Earth?",
        "What if all insects vanished?",
        "What if gravity was cut in half?",
    ],
}


# --------------------------------------------------------------------------- historique

def load_history(cfg: Config) -> list[dict]:
    path = resolve(cfg.get_path("topics.history_file", "data/history.json"))
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8") or "[]")


def save_history(cfg: Config, history: list[dict]) -> None:
    path = resolve(cfg.get_path("topics.history_file", "data/history.json"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(history, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def add_to_history(cfg: Config, entry: dict) -> None:
    history = load_history(cfg)
    history.append({"date": datetime.now(timezone.utc).isoformat(timespec="seconds"), **entry})
    save_history(cfg, history)


def mark_published(cfg: Config, video_ids: list[str]) -> None:
    history = load_history(cfg)
    for h in history:
        if h.get("video_id") in video_ids or h.get("short_id") in video_ids:
            h["status"] = "published"
    save_history(cfg, history)


# --------------------------------------------------------------------------- similarité

def keywords(text: str, lang: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", strip_accents(text.lower()))
    stop = STOPWORDS.get(lang, set()) | STOPWORDS["fr"] | STOPWORDS["en"]
    out = set()
    for w in words:
        if w in stop or len(w) < 3:
            continue
        out.add(w[:-1] if w.endswith("s") and len(w) > 4 else w)  # pluriels simples
    return out


def similarity(a: str, b: str, lang: str = "fr") -> float:
    ka, kb = keywords(a, lang), keywords(b, lang)
    if not ka or not kb:
        return 0.0
    return len(ka & kb) / len(ka | kb)


def is_duplicate(question: str, history: list[dict], lang: str, threshold: float) -> bool:
    return any(similarity(question, h.get("question", ""), lang) >= threshold for h in history)


# --------------------------------------------------------------------------- sources

def read_ideas_file(cfg: Config) -> list[str]:
    path = resolve(cfg.get_path("topics.ideas_file", "data/idees.txt"))
    if not path.exists():
        return []
    lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines()]
    return [l for l in lines if l and not l.startswith("#")]


def fetch_trends(lang: str, limit: int = 20) -> list[str]:
    """Tendances du jour via le flux RSS public de Google Trends (best effort)."""
    geo = "FR" if lang == "fr" else "US"
    url = f"https://trends.google.com/trending/rss?geo={geo}"
    try:
        resp = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0 (etsi-bot)"})
        resp.raise_for_status()
        root = ET.fromstring(resp.content)
        titles = [item.findtext("title") for item in root.iter("item")]
        return [t for t in titles if t][:limit]
    except Exception as exc:  # réseau, format…
        log.warning("Tendances indisponibles (%s), on continue sans.", exc)
        return []


# --------------------------------------------------------------------------- choix

TOPIC_SYSTEM = {
    "fr": "Tu es le directeur éditorial d'une chaîne YouTube francophone à succès intitulée « {channel} », consacrée aux scénarios « Et si… ? ».",
    "en": "You are the editorial director of a hit English-language YouTube channel called \"{channel}\", dedicated to \"What if…?\" scenarios.",
}


def _ask_claude_for_ideas(cfg: Config, history: list[dict], trends: list[str]) -> list[TopicIdea]:
    lang = cfg["channel"]["language"]
    n = int(cfg.get_path("topics.candidates", 12))
    done = "\n".join(f"- {h['question']}" for h in history[-200:]) or "(aucun)"
    trend_txt = "\n".join(f"- {t}" for t in trends) or "(aucune)"
    if lang == "fr":
        prompt = f"""Propose {n} sujets de vidéos au format « Et si… ? » vécus par le spectateur (« tu »),
qui donnent immédiatement envie de cliquer, comme les chaînes « Et si » à succès.

Règles :
- Chaque question commence par « Et si » et finit par « ? », 12 mots maximum, avec « tu », « ta », « ton ».
- Varie les familles (environ 1 sur 4 chacune) :
  1. relations : toi + ta crush / ton meilleur pote / ta famille / ton prof (« Et si ta crush entendait tes pensées ? »,
     « Et si toi et ton pote échangiez de corps pendant 24 h ? ») ;
  2. défis dans le temps, racontés en « Jour 1 » → « Jour 10 » (« Et si tu vivais 30 jours sans téléphone ? ») ;
  3. pouvoirs et scénarios fous ou scientifiques dans ta vie de tous les jours (« Et si tu pouvais arrêter le temps ? ») ;
  4. un monde avec UNE règle absurde et un enjeu concret pour toi : argent, survie, ne pas pouvoir mourir, retour à zéro
     (« Et si tu ne pouvais jamais arrêter de courir ? », « Et si chaque mensonge te coûtait 100 € ? »). Modèle :
     les Shorts « Dans cette ville… » (2,2 M de vues pour « tu reçois 1 milliard »). Évite les règles vagues ou
     sans enjeu (« tout est presque normal » y fait 44 k) et les références à un produit ou un jeu.
- Situations du quotidien d'ado/jeune adulte (lycée, maison, soirée, vacances), tous publics : jamais de nudité,
  de sous-entendu sexuel, de toilettes, de drame réel ni de personne réelle.
- N'en propose AUCUN proche de ceux déjà traités.
- Si une tendance du jour inspire un bon scénario, tu peux t'en servir (facultatif).

Sujets déjà traités :
{done}

Tendances du jour (inspiration facultative) :
{trend_txt}"""
    else:
        prompt = f"""Suggest {n} "What if…?" video topics lived by the viewer ("you"), instantly clickable,
like successful "What if" channels.

Rules:
- Each question starts with "What if" and ends with "?", 12 words max, using "you" / "your".
- Vary the families (about 1 in 4 each):
  1. relationships: you + your crush / best friend / family / teacher;
  2. time challenges told as "Day 1" → "Day 10" ("What if you lived 30 days without a phone?");
  3. powers and crazy or scientific scenarios in your everyday life ("What if you could stop time?");
  4. a world with ONE absurd rule and a concrete stake for you: money, survival, you can't die, you reset every night
     ("What if you could never stop running?", "What if every lie cost you $100?"). Model: the "In this town…"
     Shorts (2.2M views for "you get 1 billion"). Avoid vague rules with no stake ("everything is almost normal"
     got 44k there) and references to a product or a game.
- Everyday teen/young adult situations (school, home, parties, holidays), family friendly: never nudity,
  sexual innuendo, toilets, real tragedies or real people.
- Propose NONE close to topics already covered.
- If a trend of the day inspires a good scenario you may use it (optional).

Already covered:
{done}

Today's trends (optional inspiration):
{trend_txt}"""
    result = ask_structured(cfg, TOPIC_SYSTEM[lang].format(channel=cfg.get_path("channel.name", "Ifstorm")), prompt, TopicIdeas)
    return result.ideas


def choose_topic(cfg: Config, dry_run: bool = False) -> str:
    lang = cfg["channel"]["language"]
    threshold = float(cfg.get_path("topics.similarity_threshold", 0.55))
    history = load_history(cfg)

    # 1) Idées personnelles prioritaires
    for idea in read_ideas_file(cfg):
        if not is_duplicate(idea, history, lang, threshold):
            log.info("Sujet tiré de tes idées : %s", idea)
            return idea

    # 2) Claude + tendances
    if not dry_run:
        trends = fetch_trends(lang) if cfg.get_path("topics.use_trends", True) else []
        try:
            ideas = _ask_claude_for_ideas(cfg, history, trends)
            ideas.sort(key=lambda i: i.curiosity_score + i.visual_score, reverse=True)
            for idea in ideas:
                if not is_duplicate(idea.question, history, lang, threshold):
                    log.info("Sujet choisi par Claude : %s (%s)", idea.question, idea.angle)
                    return idea.question
            log.warning("Toutes les idées de Claude étaient des doublons, on passe aux idées de secours.")
        except Exception as exc:
            log.warning("Génération d'idées impossible (%s), idées de secours.", exc)

    # 3) Idées de secours
    pool = [q for q in FALLBACK_IDEAS[lang] if not is_duplicate(q, history, lang, threshold)]
    if not pool:
        raise RuntimeError("Plus aucune idée disponible : ajoute des idées dans data/idees.txt.")
    choice = pool[0] if dry_run else random.choice(pool)
    log.info("Sujet de secours : %s", choice)
    return choice
