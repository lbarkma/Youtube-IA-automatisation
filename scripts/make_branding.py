"""Génère la photo de profil (800x800) et la bannière (2560x1440) de la chaîne via Runware.

Usage : RUNWARE_API_KEY=... python scripts/make_branding.py "If Odyssey"
Sortie : assets/branding/ (images brutes + versions finales avec le nom).
"""
from __future__ import annotations

import os
import sys
import uuid
from io import BytesIO
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont

API = "https://api.runware.ai/v1"
MODEL = os.environ.get("RUNWARE_MODEL", "bytedance:seedream@5.5")
OUT = Path("assets/branding")
FONTS = {
    "title": "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/cinzel/Cinzel%5Bwght%5D.ttf",
    "tag": "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/montserrat/Montserrat%5Bwght%5D.ttf",
}

AVATAR_PROMPT = (
    "Iconic minimalist emblem for a science documentary channel: a black hole with a luminous golden "
    "accretion ring, the ring of light gently curving into the shape of a question mark, deep space "
    "background with a few faint stars, dark midnight blue and warm amber palette, perfectly centered, "
    "bold simple silhouette readable at small size, high contrast, cinematic lighting, ultra sharp, no text"
)
BANNER_PROMPT = (
    "Ultra-wide cinematic panorama, film still: a lone astronaut standing on a rocky alien ridge, facing a "
    "colossal black hole with a glowing amber accretion disk rising over a planet's horizon, nebula clouds, "
    "a distant shattered moon, epic sense of scale, dark teal and amber color grade, volumetric light, "
    "atmospheric haze, the center of the image calm and dark enough for a title, no text, no watermark"
)


def runware(prompt: str, width: int, height: int, n: int) -> list[Image.Image]:
    key = os.environ["RUNWARE_API_KEY"]
    task = {
        "taskType": "imageInference", "taskUUID": str(uuid.uuid4()), "model": MODEL,
        "positivePrompt": prompt, "width": width, "height": height, "numberResults": n,
        "outputType": "URL", "outputFormat": "PNG",
    }
    r = requests.post(API, json=[task], timeout=300,
                      headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    data = r.json()
    if r.status_code >= 400 or data.get("errors"):
        raise RuntimeError(f"Runware {r.status_code}: {data.get('errors') or r.text[:500]}")
    imgs = []
    for item in data["data"]:
        imgs.append(Image.open(BytesIO(requests.get(item["imageURL"], timeout=120).content)).convert("RGB"))
    return imgs


def try_sizes(prompt: str, sizes: list[tuple[int, int]], n: int) -> list[Image.Image]:
    last = None
    for w, h in sizes:
        try:
            return runware(prompt, w, h, n)
        except Exception as exc:  # taille refusée par le modèle : on essaie la suivante
            print(f"Taille {w}x{h} refusée : {exc}")
            last = exc
    raise last


def font(kind: str, size: int, weight: int) -> ImageFont.FreeTypeFont:
    path = OUT / f"_{kind}.ttf"
    if not path.exists():
        path.write_bytes(requests.get(FONTS[kind], timeout=60).content)
    f = ImageFont.truetype(str(path), size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def spaced(draw, xy_center, text, f, spacing, fill, shadow=True):
    widths = [draw.textlength(c, font=f) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = xy_center[0] - total / 2
    y = xy_center[1]
    for c, w in zip(text, widths):
        if shadow:
            draw.text((x + 3, y + 3), c, font=f, fill=(0, 0, 0, 170), anchor="lm")
        draw.text((x, y), c, font=f, fill=fill, anchor="lm")
        x += w + spacing


def cover(img: Image.Image, w: int, h: int) -> Image.Image:
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    l, t = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((l, t, l + w, t + h))


def make_banner(bg: Image.Image, name: str, tagline: str) -> Image.Image:
    W, H = 2560, 1440
    bg = cover(bg, W, H).convert("RGBA")
    # voile sombre horizontal au centre (zone sûre 1546x423) pour la lisibilité
    veil = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(veil)
    d.ellipse((W / 2 - 1100, H / 2 - 330, W / 2 + 1100, H / 2 + 330), fill=150)
    veil = veil.filter(ImageFilter.GaussianBlur(120))
    bg = Image.composite(Image.new("RGBA", (W, H), (5, 8, 16, 255)), bg, veil)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    title = font("title", 190, 700)
    spaced(d, (W / 2, H / 2 - 45), name.upper(), title, 18, (247, 236, 214, 255))
    tag = font("tag", 36, 500)
    spaced(d, (W / 2, H / 2 + 95), tagline.upper(), tag, 7, (232, 178, 92, 255))
    # fines lignes dorées de part et d'autre du slogan
    tw = d.textlength(tagline.upper(), font=tag) + 7 * len(tagline)
    for side in (-1, 1):
        x0 = W / 2 + side * (tw / 2 + 30)
        d.line((x0, H / 2 + 95, x0 + side * 70, H / 2 + 95), fill=(232, 178, 92, 220), width=3)
    glow = layer.filter(ImageFilter.GaussianBlur(14))
    return Image.alpha_composite(Image.alpha_composite(bg, glow), layer).convert("RGB")


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "Ifstorm"
    tagline = sys.argv[2] if len(sys.argv) > 2 else "What if…?  Journeys through the possible"
    OUT.mkdir(parents=True, exist_ok=True)
    raw = os.environ.get("BANNER_RAW")
    if raw:  # on réutilise une image déjà générée, on ne refait que le texte
        make_banner(Image.open(OUT / raw).convert("RGB"), name, tagline).save(OUT / "banner_final.jpg", quality=90)
        for f in OUT.glob("_*.ttf"):
            f.unlink()
        print("OK banner_final.jpg")
        return

    avatars = try_sizes(AVATAR_PROMPT, [(2048, 2048), (1024, 1024)], 3)
    for i, img in enumerate(avatars, 1):
        img.save(OUT / f"avatar_raw_{i}.png")
        cover(img, 800, 800).save(OUT / f"avatar_{i}.jpg", quality=92)

    banners = try_sizes(BANNER_PROMPT, [(2560, 1440), (2048, 1152), (1920, 1088)], 3)
    for i, img in enumerate(banners, 1):
        img.save(OUT / f"banner_raw_{i}.png")
        make_banner(img, name, tagline).save(OUT / f"banner_{i}.jpg", quality=90)

    for f in OUT.glob("_*.ttf"):
        f.unlink()
    print("OK", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
