"""Écrans fixes des téléphones (contrat de l'appartement, message de l'agence à 17:55) → ecran_*/0001.png, gardés dans le dépôt.
  Rendre d'abord une image de E (le visage de Léa vient des cartes /tmp/chi/cartes_E), puis python ecrans.py"""
import os, sys
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI + '/../..')
from ecrans_tel import ENCRE, H, ROUGE, W, f

def garder(im, nom):
    os.makedirs(f'{ICI}/ecran_{nom}', exist_ok=True); im.convert('RGB').save(f'{ICI}/ecran_{nom}/0001.png')

def patte(d, x, y, r, col):
    d.ellipse([x - r, y - r * .55, x + r, y + r * 1.0], fill=col)
    for dx, dy in ((-1.15, -.75), (-.42, -1.35), (.42, -1.35), (1.15, -.75)): d.ellipse([x + dx * r - r * .36, y + dy * r - r * .46, x + dx * r + r * .36, y + dy * r + r * .46], fill=col)

# le contrat : des lignes grises, et une seule phrase en rouge
im = Image.new('RGBA', (W, H), '#dfe4fa'); d = ImageDraw.Draw(im)
d.rounded_rectangle([34, 60, W - 34, H - 40], 40, fill='#ffffff', outline='#b9c2ea', width=6)
d.text((W / 2, 160), 'CONTRAT', font=f(112), fill=ENCRE, anchor='mm'); d.text((W / 2, 254), 'Appartement', font=f(58), fill='#6a6f9c', anchor='mm')
for i, l in enumerate((540, 470, 520)): d.rounded_rectangle([90, 320 + i * 44, 90 + l, 340 + i * 44], 10, fill='#cfd5ee')
d.rounded_rectangle([54, 480, W - 54, 960], 46, fill='#ffe6e9', outline=ROUGE, width=12)
patte(d, W / 2, 610, 44, ENCRE); d.ellipse([W / 2 - 92, 510, W / 2 + 92, 694], outline=ROUGE, width=18); d.line([W / 2 - 62, 540, W / 2 + 62, 664], fill=ROUGE, width=18)
d.text((W / 2, 772), 'ANIMAUX', font=f(118), fill=ROUGE, anchor='mm'); d.text((W / 2, 888), 'INTERDITS', font=f(108), fill=ROUGE, anchor='mm')
for i, l in enumerate((500, 540, 380)): d.rounded_rectangle([90, 1010 + i * 44, 90 + l, 1030 + i * 44], 10, fill='#cfd5ee')
garder(im, 'contrat')

# l'agence attend la réponse
im = Image.new('RGBA', (W, H), '#3b2f7d'); d = ImageDraw.Draw(im)
d.text((W / 2, 250), '17:55', font=f(236), fill='#ffffff', anchor='mm')
d.rounded_rectangle([30, 440, W - 30, 960], 56, fill='#ffffff', outline=ENCRE, width=8)
d.rounded_rectangle([70, 486, 190, 606], 30, fill='#ff8a2a'); d.polygon([(88, 548), (130, 506), (172, 548)], fill='#ffffff'); d.rectangle([102, 546, 158, 588], fill='#ffffff')
d.text((220, 546), 'Agence', font=f(78), fill=ENCRE, anchor='lm')
d.text((W / 2, 700), 'Réponse avant', font=f(82), fill=ENCRE, anchor='mm'); d.text((W / 2, 842), '18:00', font=f(180), fill=ROUGE, anchor='mm')
garder(im, 'heure')
