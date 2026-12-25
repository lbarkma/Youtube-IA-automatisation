"""Écrans du téléphone (notification, liste des messages qui défile, dernier message) → ecran_*/0001.png… gardés dans le dépôt. À lancer après 2_persos.py."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, ICI + '/../..']
from ecrans_tel import ENCRE, H, ROUGE, W, avatar, degrade, f
from temps import DEB as R, FIN
def garder(im, nom, n=1):
    os.makedirs(f'{ICI}/ecran_{nom}', exist_ok=True); im.convert('RGB').quantize(128).save(f'{ICI}/ecran_{nom}/{n:04d}.png')
p = next(p for p in json.load(open('/tmp/app/p_P.json'))['persos'] if p['nom'] == 'pere')
json.dump({'fps': 24, 'duree': .05, 'echelle': 2, 'marge': 330, 'persos': [{**{k: p[k] for k in ('nom', 'o', 'x', 'opts', 'graine')}, 'tient': [None, None], 'geste': [[0, 'repos']], 'expr': [[0, 'smile']], 'jambes': False}]}, open('/tmp/app/avatars.json', 'w'))
subprocess.run(['node', ICI + '/../../cartes_toi.js', '/tmp/app/avatars.json', '/tmp/app/avatars'], check=True, stdout=subprocess.DEVNULL); PAPA = '/tmp/app/avatars/pere/0001.png'
# notification : Papa, 212 nouveaux messages
im = degrade((90, 120, 240), (120, 70, 190)); d = ImageDraw.Draw(im); d.rounded_rectangle([20, 300, W - 20, 960], 60, fill='#fff6d6', outline=ROUGE, width=14); im.alpha_composite(avatar(PAPA, 250, '#ffe7a8'), (50, 340))
d.text((330, 465), 'Papa', font=f(130), fill=ENCRE, anchor='lm'); d.text((W / 2, 715), '212', font=f(230), fill=ROUGE, anchor='mm'); d.text((W / 2, 880), 'nouveaux messages', font=f(66), fill=ENCRE, anchor='mm'); garder(im, 'notif')
# la conversation : une bulle par soir, elle défile de plus en plus vite
TXT = {1: 'Bien rentré ?', 2: 'Il fait beau, ici.', 3: 'Tu dors assez ?', 12: 'Tu manges bien ?', 13: 'J’ai réparé ton vélo.', 40: 'Il pleut, ici.', 41: 'Et chez toi ?', 100: 'Je t’ai gardé du gâteau.', 101: 'Il était bon.', 180: 'Il neige !', 181: 'Mets ton écharpe.', 211: 'Tu me manques.', 212: 'Bonne année, mon grand.'}
J = list(TXT); HB = 236
def conversation(pos, titre=True):
    im = Image.new('RGBA', (W, H), '#eef1ff'); d = ImageDraw.Draw(im)
    for i, j in enumerate(J):
        y = 300 + (i - pos) * HB
        if -HB < y < H: d.text((40, y + 24), f'Jour {j}', font=f(46), fill=ROUGE, anchor='lm'); t = f(58); b = d.textlength(TXT[j], font=t); d.rounded_rectangle([30, y + 56, 30 + min(b + 70, W - 50), y + 186], 52, fill='#ffffff', outline=ENCRE, width=6); d.text((64, y + 120), TXT[j], font=t if b < W - 120 else f(50), fill=ENCRE, anchor='lm')
    d.rectangle([0, 0, W, 250], fill='#4a6cf0'); im.alpha_composite(avatar(PAPA, 130, '#ffe7a8'), (36, 96)); d.text((196, 162), 'Papa', font=f(92), fill='#ffffff', anchor='lm'); n = min(212, J[max(0, min(len(J) - 1, round(pos + 3)))]); d.text((W - 40, 162), str(n), font=f(110), fill='#ffdc28', anchor='rm'); return im
n = round((FIN['i_liste'] - R['i_liste']) * 24) + 2
for q in range(n): k = min(1, q / (n * .85)); garder(conversation((k * k * (3 - 2 * k)) * (len(J) - 4)), 'liste', q + 1)
# le dernier message, en grand
im = Image.new('RGBA', (W, H), '#eef1ff'); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 250], fill='#4a6cf0'); d.text((W / 2, 165), 'Mon grand', font=f(100), fill='#ffffff', anchor='mm'); d.text((W / 2, 400), 'Jour 211', font=f(90), fill=ROUGE, anchor='mm')
d.rounded_rectangle([24, 480, W - 24, 830], 70, fill='#ffffff', outline=ENCRE, width=9); d.text((W / 2, 580), 'Tu me manques,', font=f(84), fill=ENCRE, anchor='mm'); d.text((W / 2, 710), 'mon grand.', font=f(84), fill=ENCRE, anchor='mm')
d.rounded_rectangle([130, 930, W - 130, 1070], 70, fill='#c9cde6', outline=ENCRE, width=8); d.text((W / 2, 1000), 'Non envoyé', font=f(68), fill='#ffffff', anchor='mm', stroke_width=5, stroke_fill=ENCRE); garder(im, 'mot')
