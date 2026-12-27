"""Écrans fixes des téléphones (contacts de « toi », appel vers Papa, téléphone de Papa) → ecran_*/0001.png, gardés dans le dépôt.
  python 2_persos.py, puis python ecrans.py (les visages sont dessinés exprès : souriants, bras le long du corps)"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI + '/../..')
from ecrans_tel import ENCRE, H, ROUGE, VERT, W, avatar, degrade, f

def garder(im, nom):
    os.makedirs(f'{ICI}/ecran_{nom}', exist_ok=True); im.convert('RGB').save(f'{ICI}/ecran_{nom}/0001.png')

def visages(dossier='/tmp/app/avatars'):
    """Une carte souriante par perso, pour les pastilles de contact."""
    vus = {}
    for c in 'PUSG':
        for p in json.load(open(f'/tmp/app/p_{c}.json'))['persos']: vus.setdefault(p['nom'], p)
    P = [{**{k: v for k, v in vus[n].items() if k in ('nom', 'o', 'x', 'opts', 'graine')}, 'tient': [None, None], 'geste': [[0, 'repos']], 'expr': [[0, 'smile']], 'jambes': False} for n in ('hero', 'theo', 'lea', 'pere')]
    json.dump({'fps': 24, 'duree': .05, 'echelle': 2, 'marge': 330, 'persos': P}, open('/tmp/app/avatars.json', 'w')); subprocess.run(['node', ICI + '/../../cartes_toi.js', '/tmp/app/avatars.json', dossier], check=True, stdout=subprocess.DEVNULL)
    return lambda n: f'{dossier}/{n}/0001.png'

V = visages(); THEO, LEA, PAPA, HERO = avatar(V('theo'), 150, '#ffe0b8'), avatar(V('lea'), 150, '#ffd0e2'), V('pere'), V('hero')

def contacts(papa=False):
    im = Image.new('RGBA', (W, H), '#f4f6ff'); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 250], fill='#4a6cf0'); d.text((W / 2, 175), 'Contacts', font=f(92), fill='#ffffff', anchor='mm')
    for i, (nom, jours, av) in enumerate((('Théo', '0 jour', THEO), ('Léa', '0 jour', LEA), ('Papa', '212 jours', avatar(PAPA, 150, '#ffe7a8')))):
        y = 290 + i * 235
        d.rounded_rectangle([24, y, W - 24, y + 205], 44, fill='#ffffff', outline='#c4cbec', width=5); im.alpha_composite(av, (48, y + 27))
        d.text((226, y + 66), nom, font=f(78), fill=ENCRE, anchor='lm'); d.text((226, y + 148), jours, font=f(66), fill=ROUGE if nom == 'Papa' else VERT, anchor='lm')
    if papa:   # la ligne de Papa sort de la liste
        im.alpha_composite(Image.new('RGBA', (W, H), (30, 22, 80, 150))); d = ImageDraw.Draw(im); y = 640
        d.rounded_rectangle([10, y, W - 10, y + 400], 60, fill='#fff6d6', outline=ROUGE, width=14); im.alpha_composite(avatar(PAPA, 250, '#ffe7a8'), (40, y + 75))
        d.text((316, y + 120), 'Papa', font=f(120), fill=ENCRE, anchor='lm'); d.text((316, y + 262), '212', font=f(150), fill=ROUGE, anchor='lm'); d.text((566, y + 282), 'jours', font=f(48), fill=ROUGE, anchor='lm')
    return im

garder(contacts(), 'liste'); garder(contacts(True), 'papa')
im = degrade((90, 120, 240), (120, 70, 190)); im.alpha_composite(avatar(PAPA, 460, '#ffe7a8'), (130, 300)); garder(im, 'sonne')
im = degrade((255, 214, 150), (255, 160, 120)); d = ImageDraw.Draw(im); im.alpha_composite(avatar(HERO, 380, '#c8f0d2'), (170, 110))
d.text((W / 2, 570), 'Mon grand', font=f(118), fill=ENCRE, anchor='mm'); d.text((W / 2, 675), 'Dernier appel :', font=f(56), fill=ENCRE, anchor='mm'); d.text((W / 2, 752), 'il y a 212 jours', font=f(74), fill=ROUGE, anchor='mm')
d.rounded_rectangle([90, 850, W - 90, 1020], 85, fill='#25b85a', outline=ENCRE, width=10); d.text((W / 2, 935), 'Appeler', font=f(92), fill='#ffffff', anchor='mm'); garder(im, 'grand')
