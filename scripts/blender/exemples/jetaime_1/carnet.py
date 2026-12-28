"""Les deux pages du carnet de Maman : 30 lignes, 30 cœurs (le départ de Papa en prend deux). python carnet.py → carnet_1.png, carnet_2.png"""
from pathlib import Path
import sys
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI.parents[1]))
from PIL import Image, ImageDraw, ImageFont
P = str(ICI.parents[3] / 'assets/fonts/Fredoka-Bold.ttf'); f = lambda n: ImageFont.truetype(P, n); ENCRE, ROUGE = '#2b3a9a', '#e8203a'
PEURS = ["L'orage", "L'hôpital", 'Papa part', 'Papa part', 'Le noir', 'Le dentiste', 'La rentrée', 'Le loup', 'La piscine', 'Le vaccin', 'La cave', 'Les monstres', 'Le plongeoir', 'La dictée', 'Le vélo', 'Le plâtre', 'Le chien', "L'ascenseur", 'La cantine', 'Le collège', 'La bagarre', 'Noël sans Papa', 'Le brevet', 'La panne', 'La fièvre', 'Le lycée', 'Le code', 'Le bac blanc', 'Le stage', 'Le cauchemar']
assert len(PEURS) == 30
def coeur(d, x, y, s): d.ellipse([x - s, y - s, x + s * .06, y + s * .1], fill=ROUGE); d.ellipse([x - s * .06, y - s, x + s, y + s * .1], fill=ROUGE); d.polygon([(x - s * .93, y - s * .22), (x + s * .93, y - s * .22), (x, y + s)], fill=ROUGE)
def page(pas):
    im = Image.new('RGB', (1000, 1300), '#fffaf0'); d = ImageDraw.Draw(im); [d.line([0, y, 1000, y], fill='#bcd4f0', width=4) for y in range(pas, 1300, pas)]; d.line([96, 0, 96, 1300], fill='#ff9ab0', width=5); [d.ellipse([26, y, 62, y + 36], fill='#c8b8a8') for y in range(90, 1300, 280)]; return im, d
im, d = page(230)
d.text((560, 120), 'MES « JE T\'AIME »', font=f(92), fill=ROUGE, anchor='mm')
for i, (t, n) in enumerate((("L'orage", 1), ("L'hôpital", 1), ('Papa part', 1), ('Papa part', 1))): y = 345 + 230 * i; d.text((130, y), t, font=f(130), fill=ENCRE, anchor='lm'); [coeur(d, 940 - 105 * k, y, 46) for k in range(n)]
im.save(ICI / 'carnet_1.png')
im, d = page(62)
for i, t in enumerate(PEURS): x, y = (116, 566)[i // 15], 36 + 62 * (i % 15); d.text((x, y), t, font=f(48), fill=ENCRE, anchor='lm'); coeur(d, x + 395, y, 19)
d.rounded_rectangle([110, 960, 970, 1270], 40, fill='#ffe0e6', outline=ROUGE, width=12); d.text((400, 1116), '30', font=f(290), fill=ROUGE, anchor='mm'); coeur(d, 740, 1105, 105)
im.save(ICI / 'carnet_2.png')
