"""Les photos de famille, avec toi et sans toi (ton visage n'est plus qu'une ombre pâle) → photos/<nom>.png et <nom>_sans.png, et la main de Maman qui réécrit. À lancer une fois : python photos.py"""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
W_ = {'white': True, 'hairOnWhite': True}; ENCRE = '#2b2470'; TMP = '/tmp/min/tetes'
def P(nom, jacket, hair, x, geste, expr, **k): return {'nom': nom, 'o': {'jacket': jacket, 'pants': '#3a5088', 'hair': hair}, 'x': x, 'opts': W_, 'graine': 3, 'tient': [None, None], 'geste': [[0, geste]], 'expr': [[0, expr]], 'jambes': False, **k}
H = lambda n, g, e, **k: P(n, '#2f9e4a', '#3a2416', {'strings': '#eafff0'}, g, e, **k)
L = [H('h1', 'repos', 'laugh'), H('h2', 'victoire', 'laugh'), H('h3', ['repos', 'v'], 'grin'), H('h4', 'joues', 'shock'), P('m1', '#e08a3a', '#5a3a26', {'longHair': True, 'lashes': True, 'cardigan': True}, 'repos', 'laugh'),
     P('t1', '#7a3fb8', '#d8a03a', {'strings': '#efe0ff'}, ['repos', 'pouce'], 'grin'), P('l1', '#ff5a9a', '#7a3c1c', {'longHair': True, 'lashes': True, 'barrette': '#ffd23a', 'strings': '#ffe6f0'}, ['repos', 'salut'], 'laugh')]
os.makedirs('/tmp/min', exist_ok=True); json.dump({'fps': 24, 'duree': .05, 'echelle': 2, 'marge': 330, 'persos': L}, open('/tmp/min/tetes.json', 'w')); subprocess.run(['node', str(ICI.parents[1] / 'cartes_toi.js'), '/tmp/min/tetes.json', TMP], check=True, stdout=subprocess.DEVNULL)
def perso(n, h): im = Image.open(f'{TMP}/{n}/0001.png').convert('RGBA'); im = im.crop(im.getbbox()); return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
def pose(fond, im, cx, bas, k=1.0): im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * k))); fond.alpha_composite(im, (round(cx - im.width / 2), round(bas - im.height)))
def photo(nom, fond, autres, toi, taille=(900, 700), devant=None):
    for sans in (0, 1):
        im = Image.new('RGBA', taille, '#ffffff'); fond(ImageDraw.Draw(im))
        for n, h, x, b in autres: pose(im, perso(n, h), x, b)
        q = perso(*toi[:2])
        if sans: a = q.getchannel('A'); q = Image.new('RGBA', q.size, '#f4f0ff'); q.putalpha(a.point(lambda v: int(v * .80)))
        pose(im, q, *toi[2:])
        if devant: devant(ImageDraw.Draw(im))
        c = Image.new('RGB', (taille[0] + 80, taille[1] + 80), '#ffffff'); c.paste(im.convert('RGB'), (40, 40)); c.save(ICI / f"photos/{nom}{'_sans' if sans else ''}.png")
def salon(d): d.rectangle([0, 0, 900, 700], fill='#ffd98a'); d.rectangle([0, 520, 900, 700], fill='#e0a060'); [d.ellipse([x, 60 + 22 * (i % 2), x + 60, 130 + 22 * (i % 2)], fill=c) for i, (x, c) in enumerate(((40, '#ff6f8a'), (180, '#6fc4f0'), (660, '#8fd87a'), (800, '#ff8a5a')))]
def plage(d): d.rectangle([0, 0, 900, 300], fill='#8fd8ff'); d.rectangle([0, 300, 900, 470], fill='#2f9ad8'); d.rectangle([0, 450, 900, 700], fill='#ffe09a'); d.ellipse([700, 40, 830, 170], fill='#ffd23a'); [d.arc([x, 330, x + 120, 380], 180, 360, fill='#ffffff', width=8) for x in (40, 260, 560, 740)]
def neige(d): d.rectangle([0, 0, 900, 700], fill='#a8c8f8'); d.polygon([(0, 480), (240, 160), (470, 480)], fill='#dfe8ff'); d.polygon([(380, 480), (660, 100), (900, 480)], fill='#eef3ff'); d.rectangle([0, 460, 900, 700], fill='#ffffff')
def ecole(d): d.rectangle([0, 0, 900, 700], fill='#bfe8a8'); d.rectangle([90, 90, 810, 520], fill='#ff9a7a'); [d.rectangle([150 + 160 * i, 170, 250 + 160 * i, 290], fill='#fff3c8') for i in range(4)]; d.rectangle([0, 520, 900, 700], fill='#b8b0d8')
def vague(d): d.rectangle([0, 560, 900, 700], fill='#2f9ad8'); [d.arc([x, 535, x + 110, 590], 180, 360, fill='#ffffff', width=10) for x in range(-20, 900, 110)]
photo('famille', salon, [('m1', 640, 215, 760), ('l1', 600, 690, 760)], ('h1', 640, 450, 780)); photo('plage', plage, [('l1', 560, 650, 730)], ('h2', 620, 300, 860), devant=vague)
photo('ski', neige, [('t1', 600, 640, 760)], ('h3', 610, 300, 770)); photo('ecole', ecole, [], ('h3', 640, 450, 780))
def main():
    """Main gantée de Maman qui tient un feutre, pointe en bas à gauche en (70, 640)."""
    k = 2; im = Image.new('RGBA', (900 * k, 900 * k)); d = ImageDraw.Draw(im); e = lambda b, c, w=15: d.ellipse([v * k for v in b], fill=c, outline=ENCRE, width=w * k)
    def bande(pts, l, c): d.line([(x * k, y * k) for x, y in pts], fill=ENCRE, width=(l + 30) * k, joint='curve'); [d.ellipse([(x - l / 2 - 15) * k, (y - l / 2 - 15) * k, (x + l / 2 + 15) * k, (y + l / 2 + 15) * k], fill=ENCRE) for x, y in pts]; d.line([(x * k, y * k) for x, y in pts], fill=c, width=l * k, joint='curve'); [d.ellipse([(x - l / 2) * k, (y - l / 2) * k, (x + l / 2) * k, (y + l / 2) * k], fill=c) for x, y in pts]
    bande([(560, 480), (900, 880)], 190, '#e08a3a'); bande([(500, 415), (545, 465)], 200, '#ffffff'); bande([(130, 580), (470, 235)], 74, '#e8203a'); d.polygon([(v * k) for v in (66, 644, 88, 560, 150, 622)], fill='#3a3050', outline=ENCRE); bande([(100, 610), (128, 582)], 44, '#3a3050')
    e((300, 260, 560, 510), '#ffffff'); [bande(p, 58, '#ffffff') for p in ([(330, 300), (250, 372)], [(345, 372), (258, 440)], [(380, 440), (300, 494)])]; bande([(430, 290), (330, 262), (276, 318)], 54, '#ffffff'); im.resize((900, 900), Image.LANCZOS).save(ICI / 'photos/main.png')
main(); print(sorted(p.name for p in (ICI / 'photos').iterdir()))
