"""Montage d'un Short Blender fait main : images Cycles (9:16) → 1080x1920 + sous-titres mot à mot + choix A/B + son.

  python scripts/blender/montage_short.py <images> <captions.json> <minutage.json> <son> <sortie.mp4> [fps]
Sous-titres = groupes de mots minutés du CI (comme les Shorts Ifstorm) ; chiffres et mots en MAJUSCULES en jaune.
Choix final : à partir du « A » de la dernière réplique, deux cartouches A / B en haut de l'image.
"""
import json, os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

frames, caps_p, min_p, audio, out = sys.argv[1:6]
fps = int(sys.argv[6]) if len(sys.argv) > 6 else 30
W, H = 1080, 1920
caps = json.load(open(caps_p)); M = json.load(open(min_p))
def font(sz):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf']:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default(sz)
F1 = font(92); F2 = font(64)
NUM = re.compile(r"^(\d+|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|zéro|moins)[!?.…,]*$", re.I)
CAPS = re.compile(r"^[A-ZÉÈÀÊ]{2,}[!?.…,]*$")

last = M['lines'][-1]
tA = tB = None
for w in last['words']:
    if w['word'].strip(':') == 'A' and tA is None:
        tA = w['start']
    if w['word'].strip(':') == 'B' and tB is None:
        tB = w['start']
seg = re.split(r'\bA\s*:|\bB\s*:', last['text'])
optA = 'A : ' + (seg[1].strip(' .') if len(seg) > 1 else '')
optB = 'B : ' + (re.split(r'[.!]', seg[2])[0].strip() if len(seg) > 2 else '')

def draw_caption(d, text, y):
    words = text.replace('…', '…').split()
    lines, cur = [], ''
    for w in words:
        if d.textlength((cur + ' ' + w).strip(), font=F1) > W - 120:
            lines.append(cur); cur = w
        else:
            cur = (cur + ' ' + w).strip()
    lines.append(cur)
    for k, ln in enumerate(lines):
        x = (W - d.textlength(ln, font=F1)) / 2; yy = y + k * 110
        for w in ln.split(' '):
            col = (255, 220, 40) if (NUM.match(w) or CAPS.match(w)) else (255, 255, 255)
            d.text((x, yy), w, font=F1, fill=col, stroke_width=9, stroke_fill=(12, 8, 30))
            x += d.textlength(w + ' ', font=F1)

def draw_choice(d, text, y, col, t_in, t):
    if t_in is None or t < t_in:
        return
    k = min(1.0, (t - t_in) / 0.2)
    lines = [text]
    if d.textlength(text, font=F2) + 80 > W - 60:       # trop long pour l'écran : sur deux lignes
        ws = text.split(); best = None
        for i in range(2, len(ws)):
            a, b = ' '.join(ws[:i]), ' '.join(ws[i:])
            m = max(d.textlength(a, font=F2), d.textlength(b, font=F2))
            if best is None or m < best[0]:
                best = (m, [a, b])
        lines = best[1]
    w = max(d.textlength(l, font=F2) for l in lines) + 80
    x0 = (W - w) / 2; hh = 110 + 78 * (len(lines) - 1)
    d.rounded_rectangle([x0, y, x0 + w, y + hh], radius=40, fill=col + (int(240 * k),), outline=(12, 8, 30, 255), width=8)
    for j, l in enumerate(lines):
        d.text((x0 + 40, y + 18 + 78 * j), l, font=F2, fill=(255, 255, 255, int(255 * k)), stroke_width=4, stroke_fill=(12, 8, 30))
    return hh

names = sorted((f for f in os.listdir(frames) if f.endswith('.jpg')), key=lambda f: int(f[:-4]))
tmp = tempfile.mkdtemp()
for i, f in enumerate(names):
    t = (int(f[:-4]) - 1 + 0.5) / fps
    im = Image.open(os.path.join(frames, f)).convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    cur = [c for c in caps if c['s'] - 0.02 <= t < c['e'] + 0.08]
    if cur:
        draw_caption(d, cur[-1]['w'], int(H * 0.80))   # sous les visages des gros plans
    ha = draw_choice(d, optA, int(H * 0.12), (220, 70, 60), tA, t) or 110
    draw_choice(d, optB, int(H * 0.12) + ha + 30, (50, 110, 220), tB, t)
    im.alpha_composite(ov)
    im.convert('RGB').save(os.path.join(tmp, f'{i + 1:05d}.jpg'), quality=93)
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', os.path.join(tmp, '%05d.jpg')]
if audio and os.path.exists(audio):
    cmd += ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-shortest']
cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
subprocess.run(cmd, check=True)
print('OK', out, len(names), 'images', optA, '|', optB)
