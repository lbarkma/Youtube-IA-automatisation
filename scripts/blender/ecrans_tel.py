"""Outils des écrans de téléphone dessinés à plat (720x1280) : police, pastille avec la tête d'une carte, dégradé."""
import os
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); W, H = 720, 1280
ENCRE, ROUGE, VERT = '#2b2470', '#e8203a', '#1f9d4d'
f = lambda n: ImageFont.truetype(ICI + '/../../assets/fonts/Fredoka-Bold.ttf', n)

def avatar(carte, d, fond):
    """Tête de la carte dans une pastille ronde de diamètre d."""
    c = Image.open(carte).convert('RGBA'); cx = c.width // 2; k = 2
    haut = next(y for y in range(c.height) if c.getpixel((cx, y))[3] > 128)
    t = c.crop((cx - 330, haut - 70, cx + 330, haut + 590)).resize((d * k, d * k), Image.LANCZOS)
    p = Image.new('RGBA', (d * k, d * k), fond); p.alpha_composite(t)
    m = Image.new('L', p.size, 0); ImageDraw.Draw(m).ellipse([0, 0, d * k - 1, d * k - 1], fill=255); p.putalpha(m)
    ImageDraw.Draw(p).ellipse([5, 5, d * k - 6, d * k - 6], outline=ENCRE, width=6 * k)
    return p.resize((d, d), Image.LANCZOS)

def degrade(a, b):
    g = Image.new('RGB', (1, 2)); g.putpixel((0, 0), a); g.putpixel((0, 1), b); return g.resize((W, H), Image.BICUBIC).convert('RGBA')
