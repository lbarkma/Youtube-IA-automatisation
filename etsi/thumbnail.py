"""Étape 6a : miniature (image IA + gros titre contrasté)."""

from __future__ import annotations

import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

from .utils import find_font


def make_thumbnail(background: Path, text: str, out: Path, width: int = 1280, height: int = 720,
                   font_size: int = 150, side: str = "bottom") -> Path:
    """side="left" : texte sur la moitié gauche (le personnage est à droite), sinon en bas, centré."""
    img = Image.open(background).convert("RGB")
    ratio = max(width / img.width, height / img.height)
    img = img.resize((int(img.width * ratio) + 1, int(img.height * ratio) + 1), Image.LANCZOS)
    left, top = (img.width - width) // 2, (img.height - height) // 2
    img = img.crop((left, top, left + width, top + height))
    img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.3)).enhance(1.15)

    # Dégradé sombre en bas pour la lisibilité du texte
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    if side == "left":
        for x in range(0, int(width * 0.62)):
            a = int(170 * (1 - x / (width * 0.62)))
            od.line([(x, 0), (x, height)], fill=(0, 0, 0, a))
    else:
        for y in range(height // 3, height):
            a = int(210 * (y - height / 3) / (height * 2 / 3))
            od.line([(0, y), (width, y)], fill=(0, 0, 0, a))
    img = Image.alpha_composite(img.convert("RGBA"), overlay)

    draw = ImageDraw.Draw(img)
    font_path = find_font()
    text = text.upper().strip()
    size = font_size
    while True:
        font = ImageFont.truetype(font_path, size) if font_path else ImageFont.load_default()
        box_w, box_h = (width * 0.56, height * 0.85) if side == "left" else (width * 0.9, height * 0.55)
        chars = int((14 if side != "left" else 8) * 150 / size)
        lines = textwrap.wrap(text, width=max(5, chars), break_long_words=False)[:4]
        widths = [draw.textlength(l, font=font) for l in lines]
        if (max(widths) <= box_w and len(lines) * size * 1.1 <= box_h) or size < 50 or not font_path:
            break
        size -= 8
    if side == "left":
        y = (height - len(lines) * size * 1.08) / 2
    else:
        y = height - len(lines) * size * 1.08 - height * 0.07
    colors = [(255, 225, 0), (255, 255, 255), (255, 255, 255), (255, 255, 255)]
    for line, w, col in zip(lines, widths, colors):
        x = width * 0.05 if side == "left" else (width - w) / 2
        draw.text((x, y), line, font=font, fill=col, stroke_width=max(4, size // 14),
                  stroke_fill=(0, 0, 0))
        y += size * 1.08
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out, "JPEG", quality=92)
    return out
