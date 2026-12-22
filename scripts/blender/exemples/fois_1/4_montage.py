# Écrit montage.json, son.json, inserts/*.json et l'écran du message à partir de temps.py. À relancer si minutage.json change.
import json, os
from PIL import Image, ImageDraw, ImageFont
from temps import APPEL, D, DEB, E, FIN, ICI, PLANS, T, w
os.makedirs(ICI + '/inserts', exist_ok=True); os.makedirs(ICI + '/ecran_msg', exist_ok=True)
REL = 'scripts/blender/exemples/fois_1'; EC = [215, 300, 865, 1456]; RECT = [EC[0] / 1080, EC[1] / 1920, EC[2] / 1080, EC[3] / 1920]
# écran verrouillé : 17:50, message de Léa
im = Image.new('RGB', (720, 1280)); d = ImageDraw.Draw(im); f = lambda n: ImageFont.truetype(ICI + '/../../../../assets/fonts/Fredoka-Bold.ttf', n)
for y in range(1280):
    k = y / 1280; d.line([0, y, 720, y], fill=(int(70 + 185 * k), int(60 + 80 * k), int(170 - 40 * k)))
d.text((360, 330), '17:50', font=f(230), fill='#ffffff', anchor='mm', stroke_width=6, stroke_fill='#2b2470')
d.rounded_rectangle([30, 560, 690, 860], 44, fill='#ffffff', outline='#2b2470', width=7); d.ellipse([60, 590, 150, 680], fill='#ff5f8f', outline='#2b2470', width=6); d.text((105, 636), 'L', font=f(60), fill='#ffffff', anchor='mm')
d.text((175, 604), 'Léa', font=f(58), fill='#2b2470'); d.text((60, 700), 'Ta surprise : 1 billet', font=f(58), fill='#2b2470'); d.text((60, 772), 'Pars vivre avec moi !', font=f(58), fill='#e8203a'); im.save(ICI + '/ecran_msg/0001.png')
plans = []
for i, (t, s, n) in enumerate(PLANS):
    p = {'src': 'rendus/' + s, 'de': t, 'duree': round(FIN[n] - t, 5)}
    if n[:2] == 'ph':
        k = int(n[2]); ins = {'type': 'telephone', 'fps': 24, 'duree': p['duree'], 'manche': '#2f9a4a', 'largeur': 1080, 'hauteur': 1920, 'ecran': EC}
        if k < 4: ins.update(appel='Mamie', chrono=[0, 2, 6][k - 1]); p.update(ecran='rendus/M', ecran_de=t)
        else: p.update(ecran=REL + '/ecran_msg', ecran_de=0)
        json.dump(ins, open(f'{ICI}/inserts/{n}.json', 'w')); p.update(insert='rendus/inserts/' + n, flou=22, ecran_rect=RECT)
    if n in ('a3', 'g10'): p['secousse'] = [0, .3, 14]
    plans.append(p)
json.dump({'fps': 24, 'taille': [1080, 1920], 'finition': {'halo': .05, 'sat': 1.05, 'contraste': .05, 'net': .4}, 'plans': plans}, open(ICI + '/montage.json', 'w'), indent=1)
print(len(plans), 'plans', D)
