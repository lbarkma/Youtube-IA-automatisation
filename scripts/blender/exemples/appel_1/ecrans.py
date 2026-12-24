"""Écrans fixes des téléphones (contacts de « toi », appel vers Papa, téléphone de Papa) → ecran_*/0001.png, gardés dans le dépôt.
  python 2_persos.py puis rendre au moins une image de P, U, S et G (les visages viennent des cartes /tmp/app/cartes_*), puis python ecrans.py"""
import glob, os
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); W, H = 720, 1280
ENCRE, ROUGE, VERT = '#2b2470', '#e8203a', '#1f9d4d'
f = lambda n: ImageFont.truetype(ICI + '/../../../../assets/fonts/Fredoka-Bold.ttf', n)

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

def garder(im, nom):
    os.makedirs(f'{ICI}/ecran_{nom}', exist_ok=True); im.convert('RGB').save(f'{ICI}/ecran_{nom}/0001.png')

T = '/tmp/app/cartes_'
THEO, LEA, PAPA, HERO = avatar(T + 'U/theo/0001.png', 150, '#ffe0b8'), avatar(T + 'G/lea/0001.png', 150, '#ffd0e2'), T + 'P/pere/1075.png', sorted(glob.glob(T + 'U/hero/*.png'))[1]   # « toi » souriant (ligne 1)

def contacts(papa=False):
    im = Image.new('RGBA', (W, H), '#f4f6ff'); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 250], fill='#4a6cf0'); d.text((W / 2, 175), 'Contacts', font=f(92), fill='#ffffff', anchor='mm')
    for i, (nom, jours, av) in enumerate((('Théo', '0 jour', THEO), ('Léa', '0 jour', LEA), ('Papa', '212 jours', avatar(PAPA, 150, '#ffe7a8')))):
        y = 290 + i * 235
        d.rounded_rectangle([24, y, W - 24, y + 205], 44, fill='#ffffff', outline='#c4cbec', width=5); im.alpha_composite(av, (48, y + 27))
        d.text((226, y + 66), nom, font=f(78), fill=ENCRE, anchor='lm'); d.text((226, y + 148), jours, font=f(66), fill=ROUGE if nom == 'Papa' else VERT, anchor='lm')
    if papa:   # la ligne de Papa sort de la liste
        im.alpha_composite(Image.new('RGBA', (W, H), (30, 22, 80, 150))); d = ImageDraw.Draw(im); y = 640
        d.rounded_rectangle([10, y, W - 10, y + 400], 60, fill='#fff6d6', outline=ROUGE, width=14); im.alpha_composite(avatar(PAPA, 250, '#ffe7a8'), (40, y + 75))
        d.text((316, y + 120), 'Papa', font=f(120), fill=ENCRE, anchor='lm'); d.text((316, y + 262), '212', font=f(150), fill=ROUGE, anchor='lm'); d.text((582, y + 282), 'jours', font=f(48), fill=ROUGE, anchor='lm')
    return im

garder(contacts(), 'liste'); garder(contacts(True), 'papa')
im = degrade((90, 120, 240), (120, 70, 190)); im.alpha_composite(avatar(PAPA, 460, '#ffe7a8'), (130, 300)); garder(im, 'sonne')
im = degrade((255, 214, 150), (255, 160, 120)); d = ImageDraw.Draw(im); im.alpha_composite(avatar(HERO, 380, '#c8f0d2'), (170, 110))
d.text((W / 2, 570), 'Mon grand', font=f(118), fill=ENCRE, anchor='mm'); d.text((W / 2, 675), 'Dernier appel :', font=f(56), fill=ENCRE, anchor='mm'); d.text((W / 2, 752), 'il y a 212 jours', font=f(74), fill=ROUGE, anchor='mm')
d.rounded_rectangle([90, 850, W - 90, 1020], 85, fill='#25b85a', outline=ENCRE, width=10); d.text((W / 2, 935), 'Appeler', font=f(92), fill='#ffffff', anchor='mm'); garder(im, 'grand')
