"""Écrans du téléphone : le message à Papa qu'on écrit puis qu'on efface (91 tremble : même écrits, les mots comptent) → ecran_msg/, l'appel → ecran_papa/. python ecrans.py"""
import importlib, json, math, os, subprocess, sys
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, ICI + '/../..']
from ecrans_tel import ENCRE, H, ROUGE, W, avatar, degrade, f
from temps import DEB as R, FIN
papa = importlib.import_module('2_persos').papa
p = papa(geste=[[0, 'repos']], expr=[[0, 'grin']], jambes=False); p['o'].update(jacket='#3f6fb8', topStyle='shirt'); json.dump({'fps': 24, 'duree': .05, 'echelle': 2, 'marge': 330, 'persos': [p]}, open('/tmp/mot/avatar.json', 'w'))
subprocess.run(['node', ICI + '/../../cartes_toi.js', '/tmp/mot/avatar.json', '/tmp/mot/avatars'], check=True, stdout=subprocess.DEVNULL); TETE = '/tmp/mot/avatars/papa/0001.png'
im = degrade((90, 120, 240), (120, 70, 190)); im.alpha_composite(avatar(TETE, 430, '#ffe7a8'), (145, 330)); ImageDraw.Draw(im).text((W / 2, 205), 'PAPA', font=f(190), fill='#ffffff', stroke_width=12, stroke_fill=ENCRE, anchor='mm')
os.makedirs(ICI + '/ecran_papa', exist_ok=True); im.convert('RGB').save(ICI + '/ecran_papa/0001.png')

fond = Image.new('RGBA', (W, H), '#dfe6fb'); d = ImageDraw.Draw(fond); d.rectangle([0, 0, W, 210], fill='#3f6ad0'); fond.alpha_composite(avatar(TETE, 150, '#ffe7a8'), (40, 34)); d.text((225, 112), 'Papa', font=f(96), fill='#ffffff', anchor='lm')
d.rounded_rectangle([34, 250, W - 34, 480], 44, fill='#fff3c8', outline='#ffc62e', width=8); d.text((W / 2, 318), 'OPÉRATION DE PAPA', font=f(60), fill=ENCRE, anchor='mm'); d.text((W / 2, 412), 'ce soir, 20 h', font=f(78), fill=ROUGE, anchor='mm')
TXT = 'Bon courage Papa'; n = math.ceil((FIN['i_m'] - R['i_m']) * 24) + 2; os.makedirs(ICI + '/ecran_msg', exist_ok=True); [os.remove(f'{ICI}/ecran_msg/{x}') for x in os.listdir(ICI + '/ecran_msg')]; ecrit, garde = int(n * .46), int(n * .66)
for i in range(n):
    k = len(TXT) if ecrit <= i < garde else round(len(TXT) * (i / ecrit if i < ecrit else max(0, 1 - (i - garde) / (n * .20)))); t = TXT[:k]; im = fond.copy(); d = ImageDraw.Draw(im)
    danger = k > 0; dx, dy = (9 * math.sin(i * 2.4), 7 * math.cos(i * 3.1)) if danger else (0, 0); d.text((W / 2 + dx, 690 + dy), '91', font=f(300), fill=ROUGE, stroke_width=26, stroke_fill='#ffffff', anchor='mm'); d.text((W / 2 + dx, 880 + dy), 'mots', font=f(96), fill=ENCRE, anchor='mm')
    d.rounded_rectangle([30, 1010, W - 30, 1160], 60, fill='#ffffff', outline='#9fb0e8', width=7); d.text((74, 1085), t, font=f(66), fill=ENCRE, anchor='lm'); x = 80 + d.textlength(t, font=f(66)); d.rectangle([x, 1045, x + 6, 1125], fill='#3f6ad0')
    im.convert('RGB').quantize(96).save(f'{ICI}/ecran_msg/{i + 1:04d}.png')
