from __future__ import annotations

import hashlib
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from ..utils import find_font, run
from .base import ImageProvider


class PlaceholderProvider(ImageProvider):
    """Images de test générées localement (dégradé + prompt) : aucun coût, aucune clé."""

    name = "placeholder"

    def generate(self, prompt: str, width: int, height: int, out: Path) -> Path:
        seed = hashlib.md5(prompt.encode()).digest()
        c1 = tuple(40 + b % 120 for b in seed[:3])
        c2 = tuple(10 + b % 60 for b in seed[3:6])
        img = Image.new("RGB", (width, height), c2)
        draw = ImageDraw.Draw(img)
        for y in range(height):
            t = y / height
            draw.line([(0, y), (width, y)], fill=tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3)))
        for i in range(12):
            r = (seed[i] % 40 + 10) * min(width, height) / 400
            x, y = seed[i] * width / 255, seed[(i + 5) % 16] * height / 255
            draw.ellipse([x - r, y - r, x + r, y + r], fill=tuple(min(255, c + 70) for c in c1))
        img = img.filter(ImageFilter.GaussianBlur(min(width, height) / 60))
        draw = ImageDraw.Draw(img)
        font_path = find_font()
        size = max(24, min(width, height) // 22)
        font = ImageFont.truetype(font_path, size) if font_path else ImageFont.load_default()
        text = "\n".join(textwrap.wrap(f"[aperçu] {prompt}", width=max(20, width // (size // 2 + 1)))[:5])
        draw.multiline_text((width * 0.06, height * 0.08), text, font=font, fill=(255, 255, 255),
                            stroke_width=3, stroke_fill=(0, 0, 0), spacing=8)
        img.save(out)
        return out

    def animate(self, image: Path, prompt: str, duration: int, out: Path) -> Path:
        """Simule une animation image→vidéo (dry-run) : léger zoom continu."""
        run(["ffmpeg", "-y", "-loop", "1", "-i", image, "-t", str(max(2, duration)),
             "-vf", "scale=iw*1.1:ih*1.1,crop=iw/1.1:ih/1.1:(iw-iw/1.1)*t/10:0,format=yuv420p",
             "-r", "24", "-c:v", "libx264", "-preset", "ultrafast", out])
        return out
