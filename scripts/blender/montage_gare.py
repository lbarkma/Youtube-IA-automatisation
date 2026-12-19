"""Montage de la scène Blender « piano de la gare » : étiquette de talent, notes de musique 2D, voix + son.

Usage : python scripts/blender/montage_gare.py <dossier images 0001.jpg…> <audio.m4a> <sortie.mp4> [--plans plans.json]
"""
import argparse, glob, math, os, subprocess, json
from PIL import Image, ImageDraw, ImageFont

FPS = 30
ap = argparse.ArgumentParser()
ap.add_argument('frames'); ap.add_argument('audio'); ap.add_argument('out')
ap.add_argument('--size', default='1920x1080')
A = ap.parse_args()
W, H = [int(x) for x in A.size.split('x')]

def font(sz):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf']:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default(sz)

# étiquette « Pianiste de gare » (même habillage que le moteur : cadre sombre, bord jaune, barre verte, heures)
def badge(hours):
    s = H / 1080
    w, h = int(480 * s), int(92 * s)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=int(20 * s), fill=(22, 24, 40, 235), outline=(246, 205, 60, 255), width=int(5 * s))
    d.text((int(22 * s), int(10 * s)), '♫ Pianiste de gare', font=font(int(38 * s)), fill=(255, 255, 255, 255))
    d.rounded_rectangle([int(22 * s), int(62 * s), int(350 * s), int(76 * s)], radius=int(7 * s), fill=(60, 64, 80, 255))
    d.rounded_rectangle([int(22 * s), int(62 * s), int(22 * s + 328 * s * hours / 24), int(76 * s)], radius=int(7 * s), fill=(70, 200, 90, 255))
    d.text((int(380 * s), int(52 * s)), f'{hours} h', font=font(int(28 * s)), fill=(246, 205, 60, 255))
    return im

NOTE_F = font(int(110 * H / 1080))
def note(ch):
    im = Image.new('RGBA', (int(150 * H / 1080), int(170 * H / 1080)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for dx in (-5, 0, 5):
        for dy in (-5, 0, 5):
            d.text((14 + dx, 6 + dy), ch, font=NOTE_F, fill=(255, 255, 255, 255))
    d.text((14, 6), ch, font=NOTE_F, fill=(52, 30, 130, 255))
    return im
NOTES = [note('♪'), note('♫')]

# fenêtres (s) : étiquette sur les plans où le héros joue ; notes quand quelqu'un fredonne
BADGE = [(12.7, 16.1), (17.4, 21.6)]
SING = [(2.3, 6.0, (0.62, 0.12)), (12.7, 16.1, (0.6, 0.12)), (17.4, 21.6, (0.5, 0.2))]

def overlay(img, t):
    img = img.convert('RGBA')
    for a, b in BADGE:
        if a <= t < b:
            hrs = 24 - int((t - 12.7) / 3.0)
            bd = badge(max(20, hrs))
            img.alpha_composite(bd, (int(40 * H / 1080), H - bd.height - int(40 * H / 1080)))
    for a, b, (cx, cy) in SING:
        if a <= t < b:
            for k in range(4):
                ph = ((t - a) * 0.8 + k * 0.25) % 1.0
                x = int(W * (cx + 0.07 * k + 0.03 * math.sin((t + k) * 3)))
                y = int(H * (cy + 0.25 - 0.3 * ph))
                n = NOTES[k % 2].copy()
                al = int(255 * min(1.0, 4 * ph, 4 * (1 - ph)))
                n.putalpha(n.getchannel('A').point(lambda v: v * al // 255))
                img.alpha_composite(n, (x, y))
    return img.convert('RGB')

frames = sorted(glob.glob(os.path.join(A.frames, '*.jpg')))
print('images', len(frames))
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', A.audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', A.out], stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i / FPS
    im = Image.open(f).convert('RGB')
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    p.stdin.write(overlay(im, t).tobytes())
p.stdin.close(); p.wait()
print('ok', A.out)
