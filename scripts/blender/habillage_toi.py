"""Habillage 2D des longues, façon TOI (relevé de « Et si ta GRAND-MÈRE t'entraînait en secret… », 20/12).

Ce que TOI ajoute par-dessus ses images 3D, et que nos scènes Blender n'avaient pas :
- « cartouche » : le nom de l'étape en haut à gauche (« 5 ans », « Lundi, 7 h »), lettres rondes blanches cernées, trait bleu dessous ;
- « lecture » : l'image devient une vidéo regardée plus tard (icône pause + barre de lecture jaune) ;
- « filme »   : l'image est l'écran d'un téléphone qui filme (téléphone tenu par deux gants, cadre de visée, point REC) ;
- « abonnement » : mini-héros + pouce levé qui sautent dans le coin pendant l'appel à s'abonner (glissé DANS l'histoire) ;
- « pensee »  : bulle de pensée en nuage, avec une image dedans.

Utilisation (après le rendu Blender, avant les sous-titres) :
  python scripts/blender/habillage_toi.py <images_in> <habillage.json> <images_out> [fps]
habillage.json = [{"type": "cartouche", "t0": 68.4, "t1": 71.5, "texte": "5 ans"},
                  {"type": "lecture", "t0": 45.1, "t1": 52.0, "p0": 0.35, "p1": 0.62},
                  {"type": "filme", "t0": 13.4, "t1": 15.0},
                  {"type": "abonnement", "t0": 92.0, "t1": 100.0, "sprite": "assets/mini_heros.png"},
                  {"type": "pensee", "t0": 120.1, "t1": 124.0, "image": "pensee_carpe.png", "pos": [0.33, 0.22]}]
Les temps sont en secondes de la vidéo ; les images d'entrée sont NNNN.jpg/png numérotées à partir de 1.
"""
import json, math, os, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

INK = (28, 20, 70, 255)          # contour violet très foncé de TOI
BLUE = (58, 143, 224, 255)
YELLOW = (255, 204, 40, 255)
WHITE = (250, 248, 255, 255)
FONT = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "Fredoka-Bold.ttf"


def _font(sz):
    try:
        return ImageFont.truetype(str(FONT), sz)
    except OSError:
        return ImageFont.truetype("DejaVuSans-Bold.ttf", sz)


def _ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def _env(t, t0, t1, a=0.25, b=0.2):
    """0 → 1 à l'entrée (a s), 1 → 0 à la sortie (b s)."""
    return _ease((t - t0) / a) * _ease((t1 - t) / b)


def _fade(ov, k):
    if k < 1:
        ov.putalpha(ov.getchannel("A").point(lambda a: int(a * k)))
    return ov


def cartouche(im, t, c):
    W, H = im.size; k = _env(t, c["t0"], c["t1"])
    if k <= 0:
        return im
    u = H / 1080; f = _font(int(76 * u)); txt = c["texte"]
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    x = int(60 * u - (1 - k) * 260 * u); y = int(40 * u)
    d.text((x, y), txt, font=f, fill=WHITE, stroke_width=int(8 * u), stroke_fill=INK)
    w = d.textlength(txt, font=f) * _ease((t - c["t0"] - 0.1) / 0.3)
    yb = y + int(104 * u)
    if w > 4:
        d.rounded_rectangle([x, yb, x + w, yb + 13 * u], radius=6 * u, fill=BLUE, outline=INK, width=max(2, int(3 * u)))
    im.alpha_composite(_fade(ov, k))
    return im


def lecture(im, t, c):
    """Vidéo regardée plus tard : dégradé bas, icône pause, barre jaune qui avance."""
    W, H = im.size; u = H / 1080
    p0, p1 = c.get("p0", 0.3), c.get("p1", 0.6)
    p = p0 + (p1 - p0) * max(0.0, min(1.0, (t - c["t0"]) / max(0.1, c["t1"] - c["t0"])))
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    hh = int(200 * u)
    for i in range(hh):
        d.line([(0, H - i), (W, H - i)], fill=(0, 0, 0, int(110 * (1 - i / hh))))
    y = H - int(80 * u); x0, x1 = int(150 * u), W - int(110 * u)
    for dx in (0, 26):   # pause
        d.rounded_rectangle([int((70 + dx) * u), y - int(24 * u), int((84 + dx) * u), y + int(24 * u)], radius=3 * u, fill=(255, 255, 255, 240))
    d.rounded_rectangle([x0, y - 5 * u, x1, y + 5 * u], radius=5 * u, fill=(255, 255, 255, 120))
    xp = x0 + (x1 - x0) * p
    d.rounded_rectangle([x0, y - 5 * u, xp, y + 5 * u], radius=5 * u, fill=YELLOW)
    d.ellipse([xp - 16 * u, y - 16 * u, xp + 16 * u, y + 16 * u], fill=(255, 255, 255, 255))
    im.alpha_composite(ov)
    return im


def _gant(d, cx, cy, s, side):
    """Gant blanc qui tient le bord du téléphone : paume + 3 doigts ronds qui passent devant le bord, cernés."""
    lw = max(3, int(6 * s))
    d.rounded_rectangle([cx - 75 * s, cy - 20 * s, cx + 75 * s, cy + 220 * s], radius=65 * s, fill=WHITE, outline=INK, width=lw)
    for k in range(3):
        fy = cy - 95 * s + k * 56 * s
        fx = cx - side * 55 * s
        d.rounded_rectangle([fx - 50 * s, fy, fx + 50 * s, fy + 52 * s], radius=26 * s, fill=WHITE, outline=INK, width=lw)


def filme(im, t, c):
    """L'image devient l'écran d'un téléphone qui filme, tenu à deux mains, sur un fond flou chaud."""
    W, H = im.size; u = H / 1080; k = _ease((t - c["t0"]) / 0.2)
    bg = im.convert("RGB").resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
    bg = Image.blend(bg, Image.new("RGB", (W, H), (250, 215, 190)), 0.35).convert("RGBA")
    sh = int(H * (1.10 - 0.06 * k)); sw = int(sh * 0.56)
    ph = Image.new("RGBA", (sw, sh), (0, 0, 0, 0)); d = ImageDraw.Draw(ph)
    d.rounded_rectangle([0, 0, sw - 1, sh - 1], radius=int(70 * u), fill=(22, 22, 30, 255), outline=INK, width=int(7 * u))
    m = int(22 * u); scr = (m, int(70 * u), sw - m, sh - int(70 * u))
    sc_w, sc_h = scr[2] - scr[0], scr[3] - scr[1]
    s = max(sc_w / W, sc_h / H); crop = im.resize((int(W * s) + 1, int(H * s) + 1))
    cx0 = (crop.width - sc_w) // 2; crop = crop.crop((cx0, 0, cx0 + sc_w, sc_h))
    ph.paste(crop, scr[:2])
    L = int(60 * u); col = (255, 255, 255, 230); lw = int(5 * u)
    for (x, y, dx, dy) in [(scr[0] + 30 * u, scr[1] + 30 * u, 1, 1), (scr[2] - 30 * u, scr[1] + 30 * u, -1, 1),
                           (scr[0] + 30 * u, scr[3] - 30 * u, 1, -1), (scr[2] - 30 * u, scr[3] - 30 * u, -1, -1)]:
        d.line([(x, y), (x + dx * L, y)], fill=col, width=lw); d.line([(x, y), (x, y + dy * L)], fill=col, width=lw)
    if int(t * 2) % 2 == 0:   # REC qui clignote
        d.ellipse([scr[0] + 40 * u, scr[1] + 110 * u, scr[0] + 64 * u, scr[1] + 134 * u], fill=(235, 50, 50, 255))
    x = (W - sw) // 2; y = (H - sh) // 2 + int(H * 0.08)
    bg.alpha_composite(ph, (x, y))
    d2 = ImageDraw.Draw(bg)
    _gant(d2, x - 30 * u, y + sh * 0.55, u, -1); _gant(d2, x + sw + 30 * u, y + sh * 0.55, u, 1)
    return bg


def _pouce(d, x, y, s):
    lw = max(3, int(6 * s)); B = (40, 110, 230)
    d.rounded_rectangle([x, y + 40 * s, x + 26 * s, y + 130 * s], radius=8 * s, fill=B, outline=INK, width=lw)
    d.rounded_rectangle([x + 52 * s, y - 14 * s, x + 92 * s, y + 70 * s], radius=20 * s, fill=B, outline=INK, width=lw)
    d.rounded_rectangle([x + 34 * s, y + 46 * s, x + 130 * s, y + 130 * s], radius=22 * s, fill=B, outline=INK, width=lw)


def _mini_heros(d, x, y, s):
    lw = max(3, int(6 * s))
    d.rounded_rectangle([x - 46 * s, y + 70 * s, x + 46 * s, y + 160 * s], radius=26 * s, fill=(40, 90, 220), outline=INK, width=lw)
    d.ellipse([x - 62 * s, y - 40 * s, x + 62 * s, y + 84 * s], fill=WHITE, outline=INK, width=lw)
    for ex in (-22, 22):
        d.ellipse([x + (ex - 9) * s, y + 4 * s, x + (ex + 9) * s, y + 26 * s], fill=INK)
    d.arc([x - 22 * s, y + 22 * s, x + 22 * s, y + 52 * s], 20, 160, fill=INK, width=lw)


def abonnement(im, t, c):
    W, H = im.size; u = H / 1080; k = _env(t, c["t0"], c["t1"], 0.3, 0.25)
    if k <= 0:
        return im
    hop = abs(math.sin((t - c["t0"]) * 5.0)) * 18 * u   # petit saut
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    x = int(120 * u); y = int(H - 230 * u + (1 - k) * 300 * u - hop)
    sp = c.get("sprite")
    if sp and os.path.exists(sp):   # idéalement : le vrai héros rendu par Blender sur fond transparent
        s_im = Image.open(sp).convert("RGBA"); r = 220 * u / s_im.height
        s_im = s_im.resize((int(s_im.width * r), int(220 * u))); ov.alpha_composite(s_im, (x - s_im.width // 2, y - int(40 * u)))
    else:
        _mini_heros(d, x, y, u)
    _pouce(d, x + int(110 * u), y + int(20 * u) + int(hop * 0.5), u)
    im.alpha_composite(ov)
    return im


def pensee(im, t, c):
    W, H = im.size; u = H / 1080; k = _env(t, c["t0"], c["t1"], 0.25, 0.2)
    if k <= 0:
        return im
    cx, cy = c.get("pos", [0.35, 0.25]); cx, cy = cx * W, cy * H
    sc = 0.6 + 0.4 * k; rw, rh = 360 * u * sc, 210 * u * sc
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    blobs = [(-0.62, 0.05, 0.42), (-0.3, -0.32, 0.45), (0.12, -0.38, 0.5), (0.5, -0.18, 0.45), (0.62, 0.18, 0.38), (0.25, 0.4, 0.45), (-0.25, 0.38, 0.45)]
    lw = max(3, int(7 * u))
    for pass_ in (0, 1):   # contour (plus gros) puis blanc = nuage d'un seul trait
        e = lw if pass_ == 0 else 0; col = INK if pass_ == 0 else (255, 255, 255, 255)
        for bx, by, br in blobs:
            r = br * rw
            d.ellipse([cx + bx * rw - r - e, cy + by * rh - r * 0.8 - e, cx + bx * rw + r + e, cy + by * rh + r * 0.8 + e], fill=col)
        d.ellipse([cx - rw * 0.75 - e, cy - rh * 0.6 - e, cx + rw * 0.75 + e, cy + rh * 0.6 + e], fill=col)
    for i, rr in enumerate((26, 17, 10)):   # petites bulles qui descendent vers la tête
        bx, by = cx + rw * (0.35 + 0.18 * i), cy + rh * (0.95 + 0.35 * i); rr *= u * sc
        d.ellipse([bx - rr, by - rr, bx + rr, by + rr], fill=(255, 255, 255, 255), outline=INK, width=lw)
    if c.get("image") and os.path.exists(c["image"]):
        pic = Image.open(c["image"]).convert("RGBA"); r = min(1.1 * rw / pic.width, 0.9 * rh / pic.height)
        pic = pic.resize((max(1, int(pic.width * r)), max(1, int(pic.height * r)))); ov.alpha_composite(pic, (int(cx - pic.width / 2), int(cy - pic.height / 2)))
    im.alpha_composite(_fade(ov, k))
    return im


ORDRE = {"filme": 0, "lecture": 1, "pensee": 2, "cartouche": 3, "abonnement": 4, "sous_titre": 5}   # le téléphone remplace l'image : d'abord
def sous_titre(im, t, c):
    """Sous-titre provisoire (épreuve SANS voix, 21/12) : le texte de la réplique en bas, blanc cerné, pour suivre
    l'histoire avant l'enregistrement des voix. Jamais dans une vidéo publiée (la voix le remplace)."""
    W, H = im.size; u = H / 1080; f = _font(int(46 * u)); txt = c["texte"]
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    mots, lignes, cur = txt.split(), [], ""
    for m in mots:   # coupe en lignes de 70 % de la largeur
        e = (cur + " " + m).strip()
        if d.textlength(e, font=f) > W * 0.7 and cur:
            lignes.append(cur); cur = m
        else:
            cur = e
    lignes.append(cur)
    y = H - int(60 * u) - len(lignes) * int(58 * u)
    for l in lignes:
        w = d.textlength(l, font=f); d.text(((W - w) / 2, y), l, font=f, fill=WHITE if c.get("qui", "narr") == "narr" else YELLOW,
                                            stroke_width=int(6 * u), stroke_fill=INK); y += int(58 * u)
    im.alpha_composite(ov)
    return im


FX = {"sous_titre": sous_titre, "cartouche": cartouche, "lecture": lecture, "filme": filme, "abonnement": abonnement, "pensee": pensee}


def habiller(im, t, plan):
    im = im.convert("RGBA")
    for c in sorted(plan, key=lambda c: ORDRE[c["type"]]):
        if c["t0"] <= t < c["t1"]:
            im = FX[c["type"]](im, t, c)
    return im.convert("RGB")


if __name__ == "__main__":
    src, plan_p, dst = sys.argv[1:4]
    fps = float(sys.argv[4]) if len(sys.argv) > 4 else 30
    plan = json.load(open(plan_p, encoding="utf-8")); os.makedirs(dst, exist_ok=True)
    names = sorted((f for f in os.listdir(src) if f[:-4].isdigit()), key=lambda f: int(f[:-4]))
    for f in names:
        t = (int(f[:-4]) - 1 + 0.5) / fps
        im = Image.open(os.path.join(src, f))
        if any(c["t0"] <= t < c["t1"] for c in plan):
            im = habiller(im, t, plan)
        im.convert("RGB").save(os.path.join(dst, f[:-4] + ".jpg"), quality=93)
    print("OK", len(names), "images habillées →", dst)
