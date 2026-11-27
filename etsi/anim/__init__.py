"""Animation 2D par code : construit le SPEC du moteur engine.html et le rend en vidéo (Playwright + ffmpeg).

Chaque scène du script porte une liste de plans (AnimShot). Les plans d'une scène se partagent sa durée,
coupés sur des frontières de mots ; les sous-titres mot à mot et le titre fixe sont dessinés par le moteur.
"""

from __future__ import annotations

import json
import os
import re
import unicodedata
from pathlib import Path

from ..models import AnimShot, AudioSegment, WordTiming
from ..utils import log, run

HERE = Path(__file__).parent
PUNCT_END = (".", "!", "?", ",", ";", ":", "…")


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if c.isalnum())


def caption_groups(words: list[WordTiming], keywords: set[str]) -> list[dict]:
    """1 ou 2 mots par sous-titre : un mot court (≤ 3 lettres) est collé au suivant, sauf en fin de phrase."""
    groups, i = [], 0
    while i < len(words):
        w = words[i]
        text, s, e = w.word, w.start, w.end
        if len(text.strip(".,!?…;:'\"«»")) <= 3 and i + 1 < len(words) and not text.endswith(PUNCT_END):
            i += 1
            text, e = f"{text} {words[i].word}", words[i].end
        text = text.replace("...", "…")
        key = any(_norm(t) in keywords for t in text.split()) or bool(re.search(r"\d", text))
        groups.append({"w": text, "s": round(s, 3), "e": round(e, 3), "k": int(key)})
        i += 1
    for a, b in zip(groups, groups[1:]):  # pas de trou : le sous-titre reste jusqu'au suivant
        if b["s"] - a["e"] < 0.6:
            a["e"] = b["s"]
    return groups


def split_shots(n: int, words: list[WordTiming], start: float, end: float) -> list[tuple[float, float]]:
    """Découpe [start, end] en n plans de durées proches, coupés juste avant un mot."""
    n = max(1, n)
    if n == 1 or not words:
        return [(start + (end - start) * k / n, start + (end - start) * (k + 1) / n) for k in range(n)]
    cuts = [start]
    for k in range(1, n):
        target = start + (end - start) * k / n
        w = min(words, key=lambda w: abs(w.start - target))
        cut = max(cuts[-1] + 0.4, w.start - 0.05)
        cuts.append(min(cut, end - 0.4 * (n - k)))
    cuts.append(end)
    return list(zip(cuts[:-1], cuts[1:]))


def build_spec(title: str, segments: list[AudioSegment], starts: list[float], total: float,
               scene_shots: list[list[AnimShot]], scene_keywords: list[list[str]], width: int, height: int,
               hide_title: bool = False) -> dict:
    shots, words = [], []
    ends = starts[1:] + [total]
    for seg, s0, s1, plan, kws in zip(segments, starts, ends, scene_shots, scene_keywords):
        abs_words = [WordTiming(word=w.word, start=w.start + s0, end=w.end + s0) for w in seg.words]
        plan = plan or [AnimShot(bg="plain", chars=[{"role": "hero", "action": "talk"}])]
        for shot, (a, b) in zip(plan, split_shots(len(plan), abs_words, s0, s1)):
            shots.append({"start": round(a, 3), "end": round(b, 3), **shot.model_dump()})
        words += caption_groups(abs_words, {_norm(k) for kw in kws for k in kw.split()})
    if shots:
        shots[0]["start"], shots[-1]["end"] = 0.0, round(total, 3)
    return {"W": width, "H": height, "title": title, "duration": round(total, 3), "shots": shots, "words": words,
            "hide_title": hide_title}


def render_spec(spec: dict, out: Path, fps: int = 30, pages: int | None = None) -> Path:
    """Rend le SPEC en mp4 muet via node etsi/anim/render.js."""
    out.parent.mkdir(parents=True, exist_ok=True)
    spec_file = out.with_suffix(".spec.json")
    spec_file.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    pages = pages or max(1, min(8, os.cpu_count() or 2))
    log.info("Animation : %d plans, %.1f s, %d i/s, %d pages", len(spec["shots"]), spec["duration"], fps, pages)
    run(["node", HERE / "render.js", spec_file, out, str(fps), str(pages)])
    return out


def render_still(shot: AnimShot, out: Path, width: int, height: int, t: float = 1.2) -> Path:
    """Une image fixe d'un plan (pour la miniature) : rend 1,5 s puis extrait l'image à t."""
    spec = {"W": width, "H": height, "title": "", "duration": 1.5, "hide_title": True, "words": [],
            "shots": [{"start": 0, "end": 1.5, **shot.model_dump()}]}
    clip = render_spec(spec, out.with_suffix(".mp4"), fps=10, pages=1)
    run(["ffmpeg", "-y", "-ss", f"{min(t, 1.4):.2f}", "-i", clip, "-frames:v", "1", "-q:v", "2", out])
    return out
