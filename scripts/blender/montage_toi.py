"""Montage façon TOI : assemble des plans rendus (Blender), des inserts 2D et le son, en une vidéo.

Relevé TOI (« grand-mère », 0-60 s) : ~36 coupes/min, plans de 0,7 à 6,8 s, et des sortes de plans que nos
scènes n'avaient pas : inserts de mains géantes sur fond TRÈS flou, vue à travers l'écran d'un téléphone tenu
à deux mains, recadrages serrés qui poussent vers le visage, petites secousses sur les chocs.

  python scripts/blender/montage_toi.py montage.json sortie.mp4

montage.json = {
  "fps": 24, "taille": [1280, 720], "son": "son.wav",
  "plans": [
    {"src": "rendus/A", "de": 0.0, "duree": 1.2},                                  # plan rendu tel quel
    {"src": "rendus/A", "de": 1.2, "duree": 0.8, "cadre": [0.55, 0.40, 1.0, 1.25]},  # recadrage : centre x, y (0-1), zoom début → fin
    {"src": "rendus/B", "de": 2.0, "duree": 0.7, "insert": "inserts/touches", "flou": 26},   # mains géantes sur le plan B flouté
    {"src": "rendus/B", "de": 2.7, "duree": 1.0, "insert": "inserts/tel",                    # vue téléphone : le plan C passe
     "ecran": "rendus/C", "ecran_de": 3.0, "ecran_rect": [0.12, 0.13, 0.88, 0.87]},           # dans l'écran (rect en 0-1)
    {"src": "rendus/D", "de": 3.7, "duree": 0.9, "secousse": [0.0, 0.25, 14]}               # secousse : t0, t1 (dans le plan), px
  ],
  "habillage": [{"type": "cartouche", "t0": 0.1, "t1": 1.6, "texte": "Lundi, 8 h 02"}],   # habillage_toi.py (temps de la vidéo)
  "finition": true}   # finition_toi.py (défaut) : false pour la couper, ou {"halo": 0.3, …} ; un plan peut avoir sa "finition"
- "de" = seconde de la source (image n° round(de*fps)+1 ; noms de fichiers numérotés, ex. f001.jpg ou 0001.png).
- Un insert est une suite de PNG transparents (scripts/blender/inserts_toi.js) ; s'il est plus court que le plan, il tient
  sa dernière image. Le flou du fond est fait en petit (rapide) puis agrandi.
- Garde-fous : un plan < 0,4 s ou > 7 s est signalé (TOI : 0,7-6,8 s) ; une image source manquante arrête tout.
"""
import json, math, os, subprocess, sys, tempfile
from PIL import Image, ImageFilter


def _images(d):
    fs = [f for f in os.listdir(d) if f.lower().endswith((".png", ".jpg", ".jpeg")) and any(ch.isdigit() for ch in f)]
    num = lambda f: int("".join(ch for ch in f if ch.isdigit()))
    return {num(f): os.path.join(d, f) for f in fs}


class Source:
    def __init__(self, d):
        self.d = d; self.im = _images(d)
        if not self.im:
            raise SystemExit(f"aucune image dans {d}")
        self.n0, self.n1 = min(self.im), max(self.im)

    def image(self, n, tenir=False):
        if tenir:
            n = max(self.n0, min(self.n1, n))
        if n not in self.im:
            raise SystemExit(f"image {n} manquante dans {self.d} ({self.n0}-{self.n1})")
        return Image.open(self.im[n])


def _ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def _cadre(im, W, H, c, k):
    cx, cy, z0, z1 = c; z = z0 + (z1 - z0) * _ease(k)
    w, h = im.width / z, im.height / z
    x = min(max(0, cx * im.width - w / 2), im.width - w); y = min(max(0, cy * im.height - h / 2), im.height - h)
    return im.crop((round(x), round(y), round(x + w), round(y + h))).resize((W, H), Image.LANCZOS)


def _flou(im, r):
    p = im.resize((im.width // 4, im.height // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / 4))
    return p.resize(im.size, Image.BILINEAR)


def _secousse(im, W, H, S, t, duree):
    """[t0, t1, px] : choc qui s'éteint. [[i0, i1, hz, m, 0], …] : même chose en images et en mètres (≈ 600 px par mètre) ;
    au-delà d'une seconde, c'est un tangage régulier (vertige, ronflement) qui monte et redescend en douceur."""
    if isinstance(S[0], (int, float)):
        a, b, px = S
        if not a <= t < b: return im
        k = 1 - (t - a) / (b - a); dx, dy, m = px * k * math.sin(t * 90), px * k * math.cos(t * 71), math.ceil(px)
    else:
        dx = dy = m = 0
        for i0, i1, hz, amp, *_ in S:
            a, b = i0 / 24, min(duree, max(i1, i0 + 9) / 24); px = min(44, amp * 600) * W / 1920; m += math.ceil(px) + 1
            if not a <= t < b: continue
            k = 1 - (t - a) / (b - a) if b - a < 1 else min(1, (t - a) / .4, (b - t) / .4) if a > 0 or b < duree - .01 else 1
            w = 2 * math.pi * hz * (t - a); dx += px * k * math.sin(w); dy += px * k * .6 * math.sin(w * .8 + 1)
    x, y = m + dx, m * H / W + dy * H / W   # le cadre bouge au dixième de pixel près : pas d'à-coups sur un tangage lent
    z = (W + 2 * m) / W; return im.transform((W, H), Image.AFFINE, (1 / z, 0, x / z, 0, 1 / z, y / z), Image.BICUBIC)


def image_plan(P, t, fps, W, H, cache):
    src = cache.setdefault(P["src"], Source(P["src"]))
    n = math.floor((P["de"] + (0 if P.get("fige") else t)) * fps + 1e-6) + 1   # "fige" : le fond tient son image ; image affichée à l'instant t (jamais une de trop en fin de source)
    im = src.image(n).convert("RGB")
    im = _cadre(im, W, H, P["cadre"], t / max(1e-6, P["duree"])) if "cadre" in P else im.resize((W, H), Image.LANCZOS)
    if "insert" in P:
        im = _flou(im, P.get("flou", 26))
        if "ecran" in P:   # ce que filme le téléphone, dans le rectangle de l'écran (un peu plus grand : le bord le recouvre)
            e = cache.setdefault(P["ecran"], Source(P["ecran"]))
            x0, y0, x1, y1 = P.get("ecran_rect", [0.12, 0.13, 0.88, 0.87]); m = 12
            box = (round(x0 * W) - m, round(y0 * H) - m, round(x1 * W) + m, round(y1 * H) + m)
            ec = e.image(math.floor((P.get("ecran_de", 0) + t) * fps + 1e-6) + 1, tenir=True).convert("RGB").resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS)
            im.paste(ec, box[:2])
        ins = cache.setdefault(P["insert"], Source(P["insert"]))
        cal = ins.image(math.floor(t * fps + 1e-6) + 1, tenir=True).convert("RGBA").resize((W, H), Image.LANCZOS)
        im = im.convert("RGBA"); im.alpha_composite(cal); im = im.convert("RGB")
    if "secousse" in P: im = _secousse(im, W, H, P["secousse"], t, P["duree"])
    return im


def monter(M, sortie):
    fps = M.get("fps", 24); W, H = M.get("taille", [1280, 720]); cache = {}
    avert = [f"plan {i + 1} : {P['duree']:.2f} s" for i, P in enumerate(M["plans"]) if not 0.4 <= P["duree"] <= 7.0]
    for a in avert:
        print("ATTENTION durée hors TOI (0,7-6,8 s) →", a)
    hab = M.get("habillage", [])   # cartouches, bulles… de habillage_toi.py, en temps de la VIDÉO montée
    if hab:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from habillage_toi import habiller
    fin = M.get("finition", True)   # finition_toi : expo, balance des blancs, halo doux (réglée une fois par plan)
    if fin:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from finition_toi import reglages, finir
    tmp = tempfile.mkdtemp(prefix="montage_"); k = 0
    for P in M["plans"]:
        r = None
        if fin:
            r = dict(reglages(image_plan(P, P["duree"] / 2, fps, W, H, cache)), **(fin if isinstance(fin, dict) else {}), **P.get("finition", {}))
        for i in range(round(P["duree"] * fps)):
            k += 1; im = image_plan(P, (i + 0.5) / fps, fps, W, H, cache); T = (k - 0.5) / fps
            if r:
                im = finir(im, r)
            if any(c["t0"] <= T < c["t1"] for c in hab):
                im = habiller(im, T, hab)
            im.save(os.path.join(tmp, f"{k:05d}.jpg"), quality=92)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(tmp, "%05d.jpg")]
    if M.get("son"):
        cmd += ["-i", M["son"], "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest"]   # −14 LUFS (YouTube)
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", sortie]
    subprocess.run(cmd, check=True)
    print("OK", k, "images,", len(M["plans"]), "plans,", f"{k / fps:.1f} s", "→", sortie, "| images :", tmp)
    return tmp


if __name__ == "__main__":
    monter(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2])
