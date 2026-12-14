"""Ajoute le texte « style TOI » sur une illustration : 1-2 mots jaunes à gros contour noir + flèche courbe.
Usage : python scripts/thumb_toi_texte.py entree.png sortie.jpg "VIENS SEUL." x_fleche y_fleche [haut|bas]
(x/y de la pointe de flèche en fraction de l'image ; le texte va en haut au centre-droite par défaut).
"""
import sys, math
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"


def main():
    src, out, text, ax, ay = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
    im = Image.open(src).convert("RGB").resize((1280, 720), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    W, H = im.size
    size = 120
    f = ImageFont.truetype(FONT, size)
    while d.textlength(text, font=f) > W * 0.55:
        size -= 6; f = ImageFont.truetype(FONT, size)
    tw = d.textlength(text, font=f)
    x, y = W * 0.97 - tw, H * 0.03
    d.text((x, y), text, font=f, fill="#ffe43a", stroke_width=12, stroke_fill="#141018")
    # flèche courbe du texte vers la cible
    sx, sy = x + tw * 0.35, y + size * 1.15
    tx, ty = ax * W, ay * H
    cx, cy = (sx + tx) / 2 + 60, (sy + ty) / 2 - 20
    pts = [((1 - t) ** 2 * sx + 2 * (1 - t) * t * cx + t * t * tx, (1 - t) ** 2 * sy + 2 * (1 - t) * t * cy + t * t * ty) for t in [i / 30 for i in range(31)]]
    for w, col in ((26, "#141018"), (14, "#ffe43a")):
        d.line(pts, fill=col, width=w, joint="curve")
    a = math.atan2(ty - pts[-3][1], tx - pts[-3][0])
    for w, col, L in ((0, "#141018", 62), (0, "#ffe43a", 44)):
        tip = (tx + math.cos(a) * (8 if L == 62 else 0), ty + math.sin(a) * (8 if L == 62 else 0))
        p1 = (tip[0] - L * math.cos(a - 0.5), tip[1] - L * math.sin(a - 0.5))
        p2 = (tip[0] - L * math.cos(a + 0.5), tip[1] - L * math.sin(a + 0.5))
        d.polygon([tip, p1, p2], fill=col)
    im.save(out, quality=92)


if __name__ == "__main__":
    main()
