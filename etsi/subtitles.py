"""Sous-titres animés au format ASS : le mot prononcé s'allume et « pop »."""

from __future__ import annotations

import re
from pathlib import Path

from .models import WordTiming


def _ts(t: float) -> str:
    t = max(0.0, t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _escape(text: str) -> str:
    return text.replace("\\", "").replace("{", "(").replace("}", ")")


def group_words(words: list[WordTiming], per_line: int) -> list[list[WordTiming]]:
    groups, cur = [], []
    for w in words:
        cur.append(w)
        ends_sentence = w.word.endswith((".", "!", "?", "…", ":", ";"))
        if len(cur) >= per_line or ends_sentence:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return groups


def build_ass(words: list[WordTiming], out: Path, width: int, height: int, style: dict, vertical: bool) -> Path:
    font = style.get("font", "DejaVu Sans")
    size = int(style.get("short_size" if vertical else "long_size", 72))
    per_line = int(style.get("words_per_line_short" if vertical else "words_per_line_long", 5))
    color = style.get("color", "&H00FFFFFF")
    highlight = style.get("highlight", "&H0000E1FF")
    outline = int(style.get("outline", 5))
    margin_v = int(height * (0.30 if vertical else 0.08))
    uppercase = vertical

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,{font},{size},{color},{highlight},&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,{outline},2,2,{int(width*0.06)},{int(width*0.06)},{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    # Fin d'affichage de chaque mot = début du mot suivant (jamais de chevauchement entre lignes)
    next_start = {id(w): (words[i + 1].start if i + 1 < len(words) else w.end + 0.6) for i, w in enumerate(words)}
    for group in group_words(words, per_line):
        tokens = [_escape(w.word.upper() if uppercase else w.word) for w in group]
        for i, w in enumerate(group):
            start = w.start
            end = next_start[id(w)] if i + 1 < len(group) else min(w.end + 0.25, next_start[id(w)])
            if end <= start:
                end = start + 0.05
            parts = []
            for j, tok in enumerate(tokens):
                if j == i:
                    parts.append(r"{\c" + highlight + r"\fscx112\fscy112\t(0,90,\fscx100\fscy100)}" + tok + r"{\c" + color + r"\fscx100\fscy100}")
                else:
                    parts.append(tok)
            intro = r"{\fad(60,0)}" if i == 0 else ""
            lines.append(f"Dialogue: 0,{_ts(start)},{_ts(end)},Main,,0,0,0,,{intro}{' '.join(parts)}")
    out.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")
    return out


def _srt_ts(t: float) -> str:
    ms = int(round(max(0.0, t) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt(words: list[WordTiming], out: Path, per_line: int = 7) -> Path:
    """Sous-titres .srt (à importer dans YouTube Studio > Sous-titres, « avec minutage »)."""
    merged: list[WordTiming] = []  # guillemets isolés collés au mot voisin (sinon « » seuls sur une ligne)
    pending = ""
    for w in words:
        tok = w.word.strip()
        if tok == "«":
            pending += '"'
            continue
        if tok == "»" and merged:
            merged[-1] = merged[-1].model_copy(update={"word": merged[-1].word + '"'})
            continue
        merged.append(w.model_copy(update={"word": pending + tok}))
        pending = ""
    blocks = []
    for i, group in enumerate(group_words(merged, per_line), 1):
        text = " ".join(w.word for w in group)
        text = re.sub(r"\s*»", '"', re.sub(r"«\s*", '"', text)).strip()
        blocks.append(f"{i}\n{_srt_ts(group[0].start)} --> {_srt_ts(max(group[-1].end, group[0].start + 0.3))}\n{text}\n")
    out.write_text("\n".join(blocks), encoding="utf-8")
    return out
