"""Montage d'un passage de longue rendu par Blender (rejouer.py) : images Cycles + calque 2D du moteur + voix.

  python scripts/blender/montage_longue.py <images> <export (calque/)> <son> <début_s> <fps> <sortie.mp4>

Le calque 2D du moteur (étiquettes de talent, compteurs, effets dessinés) a été pris à la même caméra : on le recolle tel quel.
Le son est le mixage final de la longue, coupé au même passage.
"""
import os, subprocess, sys, tempfile
from PIL import Image

frames, export, audio, t0, fps, out = sys.argv[1:7]
t0 = float(t0); fps = int(fps)
names = sorted((f for f in os.listdir(frames) if f.endswith('.jpg')), key=lambda f: int(f[:-4]))
cal = os.path.join(export, 'calque')
tmp = tempfile.mkdtemp()
n_cal = 0
for i, f in enumerate(names):
    im = Image.open(os.path.join(frames, f)).convert('RGB')
    c = os.path.join(cal, f'{int(f[:-4]):05d}.png')
    if os.path.exists(c):
        ov = Image.open(c).convert('RGBA')
        if ov.size != im.size:
            ov = ov.resize(im.size, Image.LANCZOS)
        im = im.convert('RGBA'); im.alpha_composite(ov); im = im.convert('RGB'); n_cal += 1
    im.save(os.path.join(tmp, f'{i + 1:05d}.jpg'), quality=94)
print(f'{len(names)} images, calque sur {n_cal}')
dur = len(names) / fps
cmd = ['ffmpeg', '-y', '-v', 'error', '-framerate', str(fps), '-i', os.path.join(tmp, '%05d.jpg')]
if audio and os.path.exists(audio):
    cmd += ['-ss', f'{t0:.3f}', '-t', f'{dur:.3f}', '-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k']
cmd += ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'medium', '-movflags', '+faststart', '-t', f'{dur:.3f}', out]
subprocess.run(cmd, check=True)
print('OK', out)
