"""Écran du message à Mamie → ecran_msg/0001.png, gardé dans le dépôt (le visage vient des cartes /tmp/age/cartes_B : rendre au moins une image de B avant)."""
import glob, sys
from PIL import Image, ImageDraw
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from ecrans_tel import ENCRE, H, W, avatar, f
im = Image.new('RGBA', (W, H), '#f4f6ff'); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 330], fill='#a85aa0'); im.alpha_composite(avatar(sorted(glob.glob('/tmp/age/cartes_B/mamie/*.png'))[0], 170, '#ffe0f4'), (60, 130)); d.text((260, 215), 'Mamie', font=f(104), fill='#ffffff', anchor='lm')
def bulle(y, lignes, moi):
    w = max(d.textlength(l, font=f(62)) for l in lignes) + 76; h = 74 * len(lignes) + 50; x = W - 30 - w if moi else 30
    d.rounded_rectangle([x, y, x + w, y + h], 44, fill='#2f9e4a' if moi else '#ffffff', outline=ENCRE, width=6)
    for i, l in enumerate(lignes): d.text((x + 38, y + 62 + 74 * i), l, font=f(62), fill='#ffffff' if moi else ENCRE, anchor='lm')
bulle(375, ['Tu danses', 'avec moi, ce soir ?'], False); bulle(600, ['Promis, Mamie !'], True); bulle(775, ['Désolé…', 'Je peux plus venir.'], True)
(ICI / 'ecran_msg').mkdir(exist_ok=True); im.convert('RGB').save(ICI / 'ecran_msg/0001.png')
