"""Écran du téléphone : « PAPA » (sa photo, en chemise) → ecran_papa/0001.png, gardé dans le dépôt. python ecrans.py"""
import importlib, json, os, subprocess, sys
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, ICI + '/../..']
from ecrans_tel import W, avatar, degrade, f
papa = importlib.import_module('2_persos').papa
p = papa(c='#3f6fb8', st='shirt', geste=[[0, 'repos']], expr=[[0, 'grin']], jambes=False); json.dump({'fps': 24, 'duree': .05, 'echelle': 2, 'marge': 330, 'persos': [p]}, open('/tmp/ouv/avatar.json', 'w'))
subprocess.run(['node', ICI + '/../../cartes_toi.js', '/tmp/ouv/avatar.json', '/tmp/ouv/avatars'], check=True, stdout=subprocess.DEVNULL)
im = degrade((90, 120, 240), (120, 70, 190)); im.alpha_composite(avatar('/tmp/ouv/avatars/papa/0001.png', 430, '#ffe7a8'), (145, 330)); ImageDraw.Draw(im).text((W / 2, 205), 'PAPA', font=f(190), fill='#ffffff', stroke_width=12, stroke_fill='#2b2470', anchor='mm')
os.makedirs(ICI + '/ecran_papa', exist_ok=True); im.convert('RGB').save(ICI + '/ecran_papa/0001.png')
