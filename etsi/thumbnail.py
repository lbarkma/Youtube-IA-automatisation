"""Étape 6a : miniature (plan animé + 1 à 3 mots très gros + bulle de pensée facultative).

Règles retenues (études vidIQ 2026 sur les miniatures qui percent, guide YouTube) :
personnage expressif bien visible, 1 à 3 mots lisibles sur téléphone, fond saturé et contrasté,
texte jamais sur le visage, un élément de curiosité (bulle « ??? », pensée censurée…).
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from .utils import find_font


def make_thumbnail(background: Path, text: str, out: Path, width: int = 1280, height: int = 720,
                   font_size: int = 150, side: str = "bottom", bubble: str = "",
                   crop: tuple[float, float, float] | None = None) -> Path:
    """side="left" : texte sur la moitié gauche (le personnage est à droite), sinon en bas, centré.
    bubble : texte court affiché dans une bulle de pensée en haut à droite, au-dessus du personnage.
    crop : (x, y, largeur) en fractions de l'image source, pour recadrer un plan large et grossir les personnages."""
    img = Image.open(background).convert("RGB")
    if crop:
        cx0, cy0, cw = crop
        w0, h0 = int(img.width * cw), int(img.width * cw * height / width)
        x0, y0 = int(img.width * cx0), min(int(img.height * cy0), img.height - h0)
        img = img.crop((x0, y0, x0 + w0, y0 + h0))
    ratio = max(width / img.width, height / img.height)
    img = img.resize((int(img.width * ratio) + 1, int(img.height * ratio) + 1), Image.LANCZOS)
    left, top = (img.width - width) // 2, (img.height - height) // 2
    img = img.crop((left, top, left + width, top + height))
    img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.45)).enhance(1.15)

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
        box_w, box_h = (width * 0.37, height * 0.85) if side == "left" else (width * 0.9, height * 0.55)
        lines = _wrap(draw, text, font, box_w)[:4]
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
    if bubble.strip():
        img = _thought_bubble(img, bubble.strip().upper(), font_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out, "JPEG", quality=92)
    return out


def _thought_bubble(img: Image.Image, text: str, font_path: str | None) -> Image.Image:
    """Bulle de pensée blanche cernée de noir, en haut à droite, avec deux petites bulles vers le personnage."""
    W, H = img.size
    img = img.convert("RGBA")
    draw = ImageDraw.Draw(img)
    size = int(H * 0.15)
    while True:
        font = ImageFont.truetype(font_path, size) if font_path else ImageFont.load_default()
        tw = draw.textlength(text, font=font)
        if tw <= W * 0.24 or size <= 30 or not font_path:
            break
        size -= 4
    bw, bh = max(W * 0.2, tw + W * 0.09), size * 1.75
    cx, cy = W * 0.8, H * 0.03 + bh / 2
    cx = min(cx, W - bw / 2 - W * 0.02)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((cx - bw / 2 + 8, cy - bh / 2 + 10, cx + bw / 2 + 8, cy + bh / 2 + 10),
                                    fill=(0, 0, 0, 110))
    img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(8)))
    draw = ImageDraw.Draw(img)
    lw = max(5, W // 180)
    draw.ellipse((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), fill="white", outline="black", width=lw)
    for dx, dy, r in ((-0.03, 0.62, 0.016), (-0.05, 0.85, 0.01)):
        x, y, rr = cx + W * dx, cy + bh * dy, W * r
        draw.ellipse((x - rr, y - rr, x + rr, y + rr), fill="white", outline="black", width=lw - 1)
    draw.text((cx, cy), text, font=font, fill=(25, 25, 25), anchor="mm")
    return img


def _wrap(draw: ImageDraw.ImageDraw, text: str, font, max_w: float) -> list[str]:
    """Coupe le texte en lignes d'au plus max_w pixels (un mot trop long reste seul sur sa ligne)."""
    lines: list[str] = []
    for word in text.split():
        if lines and draw.textlength(f"{lines[-1]} {word}", font=font) <= max_w:
            lines[-1] += f" {word}"
        else:
            lines.append(word)
    return lines or [""]
