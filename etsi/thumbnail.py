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


# --- Miniature « concept » : se comprend sans le titre -------------------------------------------
# Le premier contact est la miniature (le titre est lu après) : le pouvoir ou la situation doit se voir
# en une seconde. Les pensées des personnages sont affichées dans des bulles, reliées au héros par des
# rayons quand il les capte, et 1 à 3 mots nomment le concept en bas de l'image.

# Positions horizontales (fraction de la largeur) des personnages dans un plan large du moteur.
POS_X = {"far_left": 0.093, "left": 0.278, "center": 0.495, "right": 0.728, "far_right": 0.908}
HEAD_Y = 0.49  # hauteur des têtes (fraction de la hauteur) dans un plan large


def _font(path: str | None, size: int):
    return ImageFont.truetype(path, size) if path else ImageFont.load_default()


def _cloud(img: Image.Image, cx: float, cy: float, text: str, size: int, target: tuple[float, float],
           font_path: str | None, max_w: float, color=(20, 20, 20)) -> Image.Image:
    """Bulle de pensée (ovale + deux petites bulles orientées vers target)."""
    probe = ImageDraw.Draw(img)
    while probe.textlength(text, font=_font(font_path, size)) > max_w - size and size > 18:
        size -= 2
    font = _font(font_path, size)
    bw, bh = probe.textlength(text, font=font) + size * 1.4, size * 1.9
    cx = min(max(cx, bw / 2 + 8), img.width - bw / 2 - 8)
    box = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((box[0] + 7, box[1] + 9, box[2] + 7, box[3] + 9), fill=(0, 0, 0, 120))
    img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(img)
    d.ellipse(box, fill="white", outline="black", width=6)
    tx, ty = target
    for f, r in ((0.45, size * 0.2), (0.75, size * 0.12)):
        x, y = cx + (tx - cx) * f, cy + bh / 2 + (ty - cy - bh / 2) * f
        d.ellipse((x - r, y - r, x + r, y + r), fill="white", outline="black", width=5)
    d.text((cx, cy), text, font=font, fill=color, anchor="mm")
    return img


def make_concept_thumbnail(background: Path, text: str, out: Path, positions: list[str], thoughts: list[str],
                           width: int = 1280, height: int = 720, font_size: int = 120) -> Path:
    """positions : position de chaque personnage du plan large (le héros en premier).
    thoughts : textes courts ; avec d'autres personnages, une bulle au-dessus de chacun (rayons vers le héros) ;
    héros seul, les bulles l'entourent (submergé de pensées)."""
    src = Image.open(background).convert("RGB")
    solo = len(positions) <= 1
    hx_src = POS_X.get(positions[0] if positions else "center", 0.5)
    # Recadrage : héros seul → serré autour de lui ; groupe → presque tout le plan
    xs = [POS_X.get(p, 0.5) for p in positions] or [0.5]
    if solo:
        cw, cx0, cy0 = 0.625, hx_src - 0.31, 0.30
    else:  # le plus serré possible autour du groupe, en gardant la place des bulles au-dessus
        cw = min(0.97, max(0.72, max(xs) - min(xs) + 0.3))
        cx0, cy0 = (min(xs) + max(xs)) / 2 - cw / 2, max(0.0, 0.47 - cw * 0.5)
    cx0 = min(max(cx0, 0), 1 - cw)
    w0 = int(src.width * cw)
    h0 = int(w0 * height / width)
    x0, y0 = int(src.width * cx0), min(int(src.height * cy0), src.height - h0)
    img = src.crop((x0, y0, x0 + w0, y0 + h0)).resize((width, height), Image.LANCZOS)
    img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.4)).enhance(1.12).convert("RGBA")

    def to_crop(fx: float, fy: float) -> tuple[float, float]:
        return ((fx * src.width - x0) / w0 * width, (fy * src.height - y0) / h0 * height)

    heads = [to_crop(POS_X.get(p, 0.5), HEAD_Y) for p in positions] or [(width / 2, height * 0.4)]
    font_path = find_font()
    thoughts = [t.strip().upper() for t in thoughts if t.strip()][:8]
    hero = heads[0]
    if solo:
        slots = [(0.13, 0.12), (0.37, 0.08), (0.65, 0.1), (0.85, 0.24), (0.12, 0.42), (0.87, 0.46),
                 (0.14, 0.66), (0.86, 0.68)]
        for t, (sx, sy) in zip(thoughts, slots):
            bx, by = sx * width, sy * height
            img = _cloud(img, bx, by, t, int(height * 0.067), (hero[0] + (-60 if bx < hero[0] else 60), hero[1] - 60),
                         font_path, width * 0.3)
    else:
        others = heads[1:]
        spots = [(hx, (0.3 if i % 2 else 0.14) * height if len(others) > 2 else 0.16 * height, hx, hy)
                 for i, (hx, hy) in enumerate(others)]
        d = ImageDraw.Draw(img)
        for t, (bx, by, _, _) in zip(thoughts, spots):  # rayons du héros vers chaque pensée captée
            d.line([(hero[0], hero[1] - 40), (bx, by)], fill=(0, 0, 0), width=13)
            d.line([(hero[0], hero[1] - 40), (bx, by)], fill=(255, 235, 60), width=7)
        for t, (bx, by, hx, hy) in zip(thoughts, spots):
            img = _cloud(img, bx, by, t, int(height * 0.08), (hx, hy - 60), font_path,
                         width / max(2, len(others)) + 40)

    # 1 à 3 mots en bas, centrés, très gros
    d = ImageDraw.Draw(img)
    text = text.upper().strip()
    size = font_size
    while d.textlength(text, font=_font(font_path, size)) > width * 0.92 and size > 50:
        size -= 6
    d.text((width / 2, height * 0.89), text, font=_font(font_path, size), fill=(255, 225, 0),
           stroke_width=max(6, size // 10), stroke_fill=(0, 0, 0), anchor="mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out, "JPEG", quality=92)
    return out
