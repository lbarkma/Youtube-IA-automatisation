"""La photo de Didier (images/photo_didier.png) : le visage du héros, à l'identique, il y a vingt ans, avec l'écharpe orange à pompons.   python3 photo.py"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI)); import roles as RO
T = Path('/tmp/photo_didier'); T.mkdir(exist_ok=True); p = RO.papa('papa_j', jeune=True); p.update(geste=[[0, 'repos']], expr=[[0, 'smile']], regard=[[0, 0, 0]])
json.dump(dict(fps=24, duree=1 / 24, echelle=2, marge=330, persos=[p]), open(T / 'p.json', 'w')); subprocess.run(['node', str(ICI.parents[1] / 'cartes_toi.js'), str(T / 'p.json'), str(T / 'c')], check=True)
im = Image.open(sorted((T / 'c').rglob('*.png'))[0]).convert('RGBA'); b = im.getbbox(); w = b[2] - b[0]; print(im.size, b)
W, H = 820, 1032; f = Image.new('RGB', (W, H), '#8fd0f4'); d = ImageDraw.Draw(f); d.rectangle([0, 700, W, H], fill='#8cc860'); d.ellipse([-120, 560, 420, 900], fill='#6fb050'); d.ellipse([430, 590, 980, 930], fill='#7dbc58'); [d.ellipse([x, y, x + 190, y + 70], fill='#ffffff') for x, y in ((60, 90), (560, 170))]; f = f.filter(ImageFilter.GaussianBlur(5))
t = im.crop((b[0] - 10, b[1] - 10, b[2] + 10, b[1] - 10 + int((w + 20) * 1.46))); k = .84 * W / t.width; t = t.resize((int(t.width * k), int(t.height * k)), Image.LANCZOS); f.paste(t, ((W - t.width) // 2, H - t.height + 6), t)
f = Image.blend(f, Image.new('RGB', (W, H), '#ffca80'), .13); g = Image.new('RGB', (W, H), '#fff6e2'); m = 34; g.paste(f.crop((m, m, W - m, H - m)), (m, m)); g.save(ICI / 'images/photo_didier.png')
