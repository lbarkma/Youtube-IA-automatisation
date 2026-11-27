"""Miniature illustrée par IA (Runware), façon chaînes « Et si » à succès, puis retouchée en code.

1. Runware génère une illustration cartoon/anime très colorée (héros à gauche, 2e personnage à droite,
   bulles de pensée VIDES) à partir de script.thumbnail_prompt.
2. Retouche : les bulles blanches détectées sont agrandies et remplies avec script.thumbnail_thoughts,
   puis étiquettes « TOI » / script.thumbnail_other_label avec flèches courbes, contraste renforcé.
Si Runware n'est pas disponible ou échoue, l'appelant garde la miniature dessinée par le moteur.
"""
from __future__ import annotations

import math
import os
import uuid
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

from .utils import find_font, log

API = "https://api.runware.ai/v1"
HERO = ("a teenage boy cartoon character with a perfectly round glossy solid black head with no hair, two huge round "
        "white eyes with small black pupils and thick white eyebrows, wearing a turquoise hoodie")
STYLE = ("vibrant cartoon anime illustration in the style of a viral YouTube thumbnail, thick clean black outlines, "
         "glossy cel shading, very saturated colors, dramatic rim lighting, exaggerated facial expressions, "
         "sharp focus, high detail, wholesome, all characters fully clothed, no text, no letters, no watermark")


def generate(prompt: str, out: Path, model: str = "bytedance:seedream@5.5", n: int = 2) -> list[Path]:
    key = os.environ.get("RUNWARE_API_KEY")
    if not key:
        raise RuntimeError("RUNWARE_API_KEY manquant")
    prompt = prompt.replace("the hero", HERO, 1) if "the hero" in prompt else f"{HERO}. {prompt}"
    task = {"taskType": "imageInference", "taskUUID": str(uuid.uuid4()), "model": model,
            "positivePrompt": f"{prompt}. {STYLE}", "width": 2048, "height": 1152, "numberResults": n,
            "outputType": "URL", "outputFormat": "PNG"}
    r = requests.post(API, json=[task], timeout=240,
                      headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    data = r.json() if r.content else {}
    if r.status_code >= 400 or data.get("errors"):
        raise RuntimeError(f"Runware {r.status_code} : {data.get('errors') or r.text[:300]}")
    paths = []
    for i, item in enumerate(data["data"]):
        p = out.with_name(f"{out.stem}_{i}.png")
        p.write_bytes(requests.get(item["imageURL"], timeout=120).content)
        paths.append(p)
    return paths


def find_bubbles(img: Image.Image, min_area: int = 9000) -> list[tuple[float, float, float, float]]:
    """Grandes zones blanches (bulles vides) : renvoie (cx, cy, largeur, hauteur), les plus grandes d'abord.
    Les zones hautes et larges (bulles) sont gardées, les petits blancs d'yeux ignorés."""
    a = np.asarray(img.convert("RGB"))[::4, ::4].astype(int)
    mask = a.min(-1) > 238
    h, w = mask.shape
    lab = -np.ones((h, w), int)
    found = []
    for y in range(h):
        for x in range(w):
            if mask[y, x] and lab[y, x] < 0:
                stack, pts = [(y, x)], []
                lab[y, x] = 1
                while stack:
                    cy, cx = stack.pop()
                    pts.append((cy, cx))
                    for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                        if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and lab[ny, nx] < 0:
                            lab[ny, nx] = 1
                            stack.append((ny, nx))
                if len(pts) * 16 >= min_area:
                    ys, xs = [p[0] * 4 for p in pts], [p[1] * 4 for p in pts]
                    bw, bh = max(xs) - min(xs), max(ys) - min(ys)
                    fill = len(pts) * 16 / max(1, bw * bh)
                    if 0.45 < fill and 0.35 < bw / max(1, bh) < 4 and bh < img.height * 0.45:
                        found.append((len(pts), (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, bw, bh))
    found.sort(reverse=True)
    return [f[1:] for f in found]


def _font(size: int):
    path = find_font()
    return ImageFont.truetype(path, size) if path else ImageFont.load_default()


def _cloud(d: ImageDraw.ImageDraw, cx, cy, w, h, text: str, color):
    d.ellipse((cx - w / 2 + 8, cy - h / 2 + 10, cx + w / 2 + 8, cy + h / 2 + 10), fill=(0, 0, 0))
    d.ellipse((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill="white", outline="black", width=9)
    words = text.split()
    lines = [text] if len(text) <= 10 or len(words) == 1 else [" ".join(words[:len(words) // 2]),
                                                                " ".join(words[len(words) // 2:])]
    size = 100
    while max(d.textlength(l, font=_font(size)) for l in lines) > w * 0.74 and size > 24:
        size -= 3
    lh = size * 1.08
    y = cy - lh * (len(lines) - 1) / 2
    for line in lines:
        d.text((cx, y), line, font=_font(size), fill=color, anchor="mm")
        y += lh


def _pill(d, x, y, text, size, bg, right=False):
    f = _font(size)
    w, h = d.textlength(text, font=f) + size * 0.9, size * 1.3
    if right:
        x -= w
    d.rounded_rectangle((x + 7, y + 9, x + w + 7, y + h + 9), radius=h / 2, fill=(0, 0, 0))
    d.rounded_rectangle((x, y, x + w, y + h), radius=h / 2, fill=bg, outline="black", width=9)
    d.text((x + w / 2, y + h / 2), text, font=f, fill="white", anchor="mm", stroke_width=7, stroke_fill="black")
    return x, y, x + w, y + h


def _arrow(d, p0, p1, bend):
    mx, my = (p0[0] + p1[0]) / 2 + bend[0], (p0[1] + p1[1]) / 2 + bend[1]
    pts = [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * mx + t * t * p1[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * my + t * t * p1[1]) for t in [i / 30 for i in range(31)]]
    d.line(pts, fill="black", width=34, joint="curve")
    d.line(pts, fill="white", width=20, joint="curve")
    a = math.atan2(pts[-1][1] - pts[-4][1], pts[-1][0] - pts[-4][0])
    L = 62
    d.polygon([(p1[0] + 14 * math.cos(a), p1[1] + 14 * math.sin(a)),
               (p1[0] - L * math.cos(a - 0.6), p1[1] - L * math.sin(a - 0.6)),
               (p1[0] - L * math.cos(a + 0.6), p1[1] - L * math.sin(a + 0.6))], fill="white", outline="black", width=7)


def retouch(src: Path, out: Path, thoughts: list[str], other_label: str = "", hero_label: str = "TOI",
            width: int = 1280, height: int = 720) -> Path:
    img = Image.open(src).convert("RGB")
    W, H = img.size
    d = ImageDraw.Draw(img)
    for (cx, cy, bw, bh), text in zip(find_bubbles(img), [t.strip().upper() for t in thoughts if t.strip()]):
        cw = max(bw * 1.8, W * 0.23)
        ch = max(bh * 1.35, H * 0.2)
        cx = min(max(cx, cw / 2 + 10), W - cw / 2 - 10)
        cy = min(max(cy, ch / 2 + 10), H - ch / 2 - 10)
        _cloud(d, cx, cy, cw, ch, text, (215, 20, 90))
    s = W / 2048
    x0, y0, x1, y1 = _pill(d, 40 * s, H * 0.52, hero_label, int(120 * s), (30, 110, 255))
    _arrow(d, ((x0 + x1) / 2, y0), (W * 0.17, H * 0.3), (-W * 0.07, 0))
    if other_label:
        x0, y0, x1, y1 = _pill(d, W - 38 * s, H * 0.76, other_label.upper(), int(104 * s), (255, 50, 150), right=True)
        _arrow(d, (x0 + 20 * s, y0 + 10 * s), (W * 0.72, H * 0.6), (W * 0.04, -H * 0.05))
    img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.12)).enhance(1.05)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.resize((width, height), Image.LANCZOS).save(out, "JPEG", quality=93)
    return out


def make_ai_thumbnail(prompt: str, thoughts: list[str], other_label: str, work: Path, out: Path,
                      width: int = 1280, height: int = 720) -> Path:
    """Génère 2 illustrations ; la 1re devient la miniature, la 2e est gardée comme alternative (miniature_b.jpg)."""
    images = generate(prompt, work / "thumb_ai.png")
    log.info("Miniature IA : %d illustrations générées", len(images))
    retouch(images[0], out, thoughts, other_label, width=width, height=height)
    for i, extra in enumerate(images[1:], start=1):
        retouch(extra, out.with_name(f"{out.stem}_{chr(97 + i)}{out.suffix}"), thoughts, other_label,
                width=width, height=height)
    return out
