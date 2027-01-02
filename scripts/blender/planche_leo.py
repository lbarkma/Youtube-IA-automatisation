"""Planche de référence de Léo (assets/persos/leo_reference.png), à donner au générateur de miniatures. À relancer après tout changement de leo.py.
    python3 scripts/blender/planche_leo.py [sortie.png]"""
import json, os, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import leo
from PIL import Image, ImageDraw, ImageFont

g = lambda geste, expr, o=0: dict(geste=[[0, geste]], expr=[[0, expr]], mode='stand', orient=[[0, o]] * 2)
LEOS = [('Bébé', leo.leo('bebe', 'l1', **g('repos', 'laugh'))), ('3 ans', leo.leo('petit', 'l2', **g(['repos', 'index_haut'], 'smile'))), ('8 ans', leo.leo('petit', 'l3', **g(['repos', 'salut'], 'laugh'))),
        ('Adulte', leo.leo('adulte', 'l4', **g(['repos', 'salut'], 'smile'))), ('Adulte, de dos', leo.leo('adulte', 'l5', **g('repos', 'smile', .4))), ('Adulte, choqué', leo.leo('adulte', 'l6', **g('joues', 'shock')))]
ECHELLE = {'l1': .72, 'l2': .86}   # bébé et 3 ans : plus petits que 8 ans
L, H, B = 420, 760, 70   # largeur d'une colonne, hauteur, bande des noms
sortie = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, '..', '..', 'assets', 'persos', 'leo_reference.png')
with tempfile.TemporaryDirectory() as d:
    json.dump({'fps': 24, 'duree': 1 / 24, 'echelle': 2, 'persos': [p for _, p in LEOS]}, open(d + '/p.json', 'w'))
    subprocess.run(['node', ICI + '/cartes_toi.js', d + '/p.json', d + '/o'], check=True, stdout=subprocess.DEVNULL)
    S = Image.new('RGB', (L * len(LEOS), H), '#f4ead2'); D = ImageDraw.Draw(S); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    ims = [Image.open(f"{d}/o/{p['nom']}/0001.png").convert('RGBA') for _, p in LEOS]; k = (H - B - 30) / max(im.getbbox()[3] - im.getbbox()[1] for im in ims)
    for i, ((t, p), im) in enumerate(zip(LEOS, ims)):
        im = im.crop(im.getbbox()); z = k * ECHELLE.get(p['nom'], 1); im = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS)
        S.paste(im, (i * L + (L - im.width) // 2, H - B - im.height), im); D.text((i * L + L // 2, H - B // 2), t, fill='#2b2470', font=F, anchor='mm')
S.save(sortie); print(sortie, S.size)
