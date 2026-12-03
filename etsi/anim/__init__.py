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


def _clean_caption(word: str) -> str:
    """Les guillemets des répliques n'apparaissent pas dans les sous-titres incrustés (ils tombaient seuls)."""
    return re.sub(r'[«»"“”]', "", word.replace("...", "…")).strip()


def caption_groups(words: list[WordTiming], keywords: set[str], max_words: int = 3, max_chars: int = 18) -> list[dict]:
    """Petites phrases de 2-3 mots (casse normale) ; k = index des mots-clés à mettre en jaune et en capitales."""
    groups, cur = [], []

    def flush():
        if not cur:
            return
        toks = [_clean_caption(w.word) for w in cur]
        keys = [i for i, t in enumerate(toks) if _norm(t) in keywords or re.search(r"\d", t)]
        groups.append({"w": " ".join(toks), "s": round(cur[0].start, 3), "e": round(cur[-1].end, 3), "k": keys})
        cur.clear()

    words = [w for w in words if _clean_caption(w.word)]  # « » seuls : rien à afficher
    for i, w in enumerate(words):
        if cur and (len(cur) >= max_words or len(" ".join(x.word for x in cur + [w])) > max_chars):
            flush()
        cur.append(w)
        if _clean_caption(w.word).endswith(PUNCT_END):
            flush()
    flush()
    for a, b in zip(groups, groups[1:]):  # pas de trou : le sous-titre reste jusqu'au suivant
        if b["s"] - a["e"] < 0.6:
            a["e"] = b["s"]
    return groups


FRAMING_CYCLE = ["medium", "closeup", "wide", "over_shoulder", "medium", "extreme", "wide"]


def vary_shots(shots: list[dict], same_set_ok: bool = False) -> list[dict]:
    """Garde-fou de variété : pas deux cadrages identiques d'affilée, pas plus de 2 fois le même décor de suite.
    same_set_ok (moteur 3D) : un plan large dans le même décor est voulu (unité de lieu), seul le cadrage identique change."""
    for i, s in enumerate(shots):
        if i == 0:
            continue
        prev = shots[i - 1]
        if s.get("big") or s.get("framing") == "insert" or prev.get("big") or prev.get("framing") == "insert":
            continue
        n = len(s.get("chars") or [])
        if s.get("framing") == prev.get("framing") or (not same_set_ok and s.get("bg") == prev.get("bg") and s.get("framing") == "wide"):
            for k in range(len(FRAMING_CYCLE)):
                f = FRAMING_CYCLE[(i + k) % len(FRAMING_CYCLE)]
                if f != prev.get("framing") and (f != "over_shoulder" or n >= 2) and (n or f == "wide"):
                    s["framing"] = f
                    break
        if i >= 2 and s.get("bg") == prev.get("bg") == shots[i - 2].get("bg") and s.get("camera") == prev.get("camera"):
            s["camera"] = ["zoom_in", "pan_left", "pan_right", "zoom_out"][i % 4]
    return shots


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


def _find_says(says: str, toks: list[str], frm: int) -> int | None:
    """Index du mot où commence la phrase `says` (3 premiers mots normalisés), à partir de frm."""
    key = [t for t in (_norm(x) for x in says.split()) if t][:3]
    if not key:
        return None
    for need in (len(key), 2, 1):  # tolère une petite différence de transcription en fin de clé
        k = key[:need]
        for i in range(frm, len(toks) - len(k) + 1):
            if toks[i:i + len(k)] == k:
                return i
        if need == 1:
            break
    return None


def align_shots(plan: list, words: list[WordTiming], start: float, end: float,
                min_len: float = 0.7, lead: float = 0.12) -> tuple[list[tuple[float, float]], int]:
    """Chaque plan commence sur les mots de la narration qu'il illustre (champ says) : on VOIT ce que la voix dit.

    Les plans sans says (ou introuvables) se répartissent le temps entre leurs voisins calés.
    Renvoie (intervalles, nombre de plans calés)."""
    n = len(plan)
    if n <= 1 or not words:
        return split_shots(n, words, start, end), 0
    toks = [_norm(w.word) for w in words]
    anchor: list[float | None] = [None] * n
    frm, found = 0, 0
    for k, shot in enumerate(plan):
        i = _find_says(getattr(shot, "says", "") or "", toks, frm)
        if i is None:
            continue
        anchor[k], frm, found = (start if k == 0 else max(start, words[i].start - lead)), i + 1, found + 1
    if not found:
        return split_shots(n, words, start, end), 0
    anchor[0] = start
    # plans non calés : interpolation entre les ancres voisines
    k = 0
    while k < n:
        if anchor[k] is not None:
            k += 1
            continue
        a = k - 1
        b = next((j for j in range(k, n) if anchor[j] is not None), None)
        t0, t1 = anchor[a], (anchor[b] if b is not None else end)
        span = (b if b is not None else n) - a
        for j in range(k, b if b is not None else n):
            anchor[j] = t0 + (t1 - t0) * (j - a) / span
        k = (b if b is not None else n)
    # durée minimale : un plan trop court est repoussé (ou raccourci en fin de scène)
    cuts = [start]
    for k in range(1, n):
        cuts.append(min(max(anchor[k], cuts[-1] + min_len), end - min_len * (n - k)))
    cuts.append(end)
    return list(zip(cuts[:-1], cuts[1:])), found


def build_spec(title: str, segments: list[AudioSegment], starts: list[float], total: float,
               scene_shots: list[list[AnimShot]], scene_keywords: list[list[str]], width: int, height: int,
               hide_title: bool = False, engine: str = "2d", lang: str = "fr") -> dict:
    shots, words, aligned = [], [], 0
    ends = starts[1:] + [total]
    for seg, s0, s1, plan, kws in zip(segments, starts, ends, scene_shots, scene_keywords):
        abs_words = [WordTiming(word=w.word, start=w.start + s0, end=w.end + s0) for w in seg.words]
        plan = plan or [AnimShot(bg="plain", chars=[{"role": "hero", "action": "talk"}])]
        spans, found = align_shots(plan, abs_words, s0, s1)
        aligned += found
        for shot, (a, b) in zip(plan, spans):
            shots.append({"start": round(a, 3), "end": round(b, 3), **shot.model_dump()})
        words += caption_groups(abs_words, {_norm(k) for kw in kws for k in kw.split()})
    if shots:
        shots[0]["start"], shots[-1]["end"] = 0.0, round(total, 3)
        log.info("Plans calés sur la phrase qu'ils illustrent : %d / %d", aligned, len(shots))
    vary_shots(shots, same_set_ok=engine == "3d")
    return {"W": width, "H": height, "title": title, "duration": round(total, 3), "shots": shots, "words": words,
            "hide_title": hide_title, "title_end": 3.2, "engine": engine, "lang": lang}


def render_spec(spec: dict, out: Path, fps: int = 30, pages: int | None = None) -> Path:
    """Rend le SPEC en mp4 muet via node etsi/anim/render.js."""
    out.parent.mkdir(parents=True, exist_ok=True)
    spec_file = out.with_suffix(".spec.json")
    data = json.dumps(spec, ensure_ascii=False)
    # Reprise : rendu déjà fait (par exemple par plusieurs machines en parallèle) pour exactement ce SPEC.
    if out.exists() and spec_file.exists() and spec_file.read_text(encoding="utf-8") == data:
        log.info("Animation déjà rendue, réutilisée : %s", out.name)
        return out
    spec_file.write_text(data, encoding="utf-8")
    if spec.get("engine") == "3d":
        from ..anim3d import report_missing

        report_missing(spec, out.with_name(out.stem + "_a_ajouter_moteur3d.txt"))
    if os.environ.get("ETSI_STAGE") == "prepare":  # étape 1 : on s'arrête au SPEC, le rendu se fait ailleurs
        log.info("SPEC prêt (rendu différé) : %s", spec_file.name)
        return out
    pages = pages or max(1, min(8, os.cpu_count() or 2))
    log.info("Animation : %d plans, %.1f s, %d i/s, %d pages", len(spec["shots"]), spec["duration"], fps, pages)
    if spec.get("engine") == "3d":
        run(["node", HERE.parent / "anim3d" / "render3d.js", spec_file, out, str(fps), str(max(1, pages // 2))])
    else:
        run(["node", HERE / "render.js", spec_file, out, str(fps), str(pages)])
    return out


def render_still(shot: AnimShot, out: Path, width: int, height: int, t: float = 1.2, lang: str = "fr") -> Path:
    """Une image fixe d'un plan (pour la miniature) : rend 1,5 s puis extrait l'image à t."""
    spec = {"W": width, "H": height, "title": "", "duration": 1.5, "hide_title": True, "words": [], "lang": lang,
            "shots": [{"start": 0, "end": 1.5, **shot.model_dump()}]}
    clip = render_spec(spec, out.with_suffix(".mp4"), fps=10, pages=1)
    run(["ffmpeg", "-y", "-ss", f"{min(t, 1.4):.2f}", "-i", clip, "-frames:v", "1", "-q:v", "2", out])
    return out
