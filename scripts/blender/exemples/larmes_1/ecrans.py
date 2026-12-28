"""Écran du téléphone : l'offre du soir (« MAMIE, ce soir : 50 larmes »), le montant grimpe jusqu'à 50 000 € → ecran_offre/. python ecrans.py"""
import importlib, json, math, os, subprocess, sys
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, ICI + '/../..']
from ecrans_tel import ENCRE, H, W, avatar, degrade, f
from temps import DEB as R, FIN, w
p = importlib.import_module('2_persos').mamie(geste=[[0, 'repos']], expr=[[0, 'content']], jambes=False); p['x'] = {**p['x'], 'chapeauFete': None}; json.dump({'fps': 24, 'duree': .05, 'echelle': 2, 'marge': 330, 'persos': [p]}, open('/tmp/lar/avatar.json', 'w'))
subprocess.run(['node', ICI + '/../../cartes_toi.js', '/tmp/lar/avatar.json', '/tmp/lar/avatars'], check=True, stdout=subprocess.DEVNULL); TETE = '/tmp/lar/avatars/mamie/0001.png'
VERT = '#17a64a'; fond = degrade((50, 40, 110), (110, 60, 170)); fond.alpha_composite(avatar(TETE, 300, '#ffe7a8'), (210, 60)); d = ImageDraw.Draw(fond); d.text((W / 2, 432), 'MAMIE', font=f(130), fill='#ffffff', stroke_width=10, stroke_fill=ENCRE, anchor='mm'); d.text((W / 2, 540), 'ce soir', font=f(74), fill='#ffd23a', anchor='mm')
def goutte(d, x, y, r, c='#5fd0ff'): d.polygon([(x, y - 2.1 * r), (x - .86 * r, y - .45 * r), (x + .86 * r, y - .45 * r)], fill=c); d.ellipse([x - r, y - r, x + r, y + r], fill=c); d.ellipse([x - .55 * r, y - .1 * r, x - .15 * r, y + .45 * r], fill='#e6f8ff')
n = math.ceil((FIN['i_t'] - R['i_t']) * 24) + 2; os.makedirs(ICI + '/ecran_offre', exist_ok=True); [os.remove(f'{ICI}/ecran_offre/{x}') for x in os.listdir(ICI + '/ecran_offre')]; t0 = (w(9, 'cinquante') - .10 - R['i_t']) * 24
for i in range(n):
    u = max(0, min(1, (i - t0) / 16)); u = u * u * (3 - 2 * u); k = round(50 * u); im = fond.copy(); d = ImageDraw.Draw(im); b = 1 + .05 * max(0, math.sin((i - t0 - 16) * .55)) if u == 1 else 1
    d.rounded_rectangle([30, 610, W - 30, 1030], 56, fill='#ffffff', outline=ENCRE, width=10); goutte(d, 112, 730, 38); d.text((W / 2 + 48, 712), f'{k} larmes' if k > 1 else f'{k} larme', font=f(94), fill=ENCRE, anchor='mm')
    d.text((W / 2, 890), (f'{k} 000 €' if k else '0 €'), font=f(int(142 * b)), fill=VERT, stroke_width=4, stroke_fill='#0c6a2c', anchor='mm')
    if i > t0 + 24: d.rounded_rectangle([60, 1080, W - 60, 1210], 50, fill='#e8203a', outline='#ffffff', width=8); d.text((W / 2, 1143), 'si tu ne viens pas', font=f(66), fill='#ffffff', anchor='mm')
    im.convert('RGB').quantize(128).save(f'{ICI}/ecran_offre/{i + 1:04d}.png')
im.convert('RGB').resize((360, 640)).save('/tmp/lar/offre.jpg'); print(n)
