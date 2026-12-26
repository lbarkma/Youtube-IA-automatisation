"""Outils communs aux longues Odd Hunt qui ne sont PAS « trouve l'intrus » (27/12, Bryan : « tu fais des vidéos beaucoup
trop similaires »). Chaque type de quiz a son propre module : police, décor, déroulé, musique, titre et miniature.
Ici : uniquement la mécanique (polices, texte, rendu image par image, instruments, mixage)."""
from __future__ import annotations

import math
import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np

from intrus import longue
from intrus.longue import FPS, H, SR, W, Seg, back, ease, rrect  # noqa: F401 (réexportés pour les formats)

POLICES = Path(__file__).parents[1] / "polices"


def installer_polices() -> None:
    """Cairo ne lit que les polices installées : on copie les nôtres (licence OFL) une fois pour toutes."""
    dest = Path.home() / ".local/share/fonts/oddhunt"
    dest.mkdir(parents=True, exist_ok=True)
    neuves = [p for p in POLICES.glob("*.ttf") if not (dest / p.name).exists()]
    for p in neuves:
        shutil.copy(p, dest / p.name)
    if neuves:
        subprocess.run(["fc-cache", "-f", str(dest)], check=True)


installer_polices()


# ------------------------------------------------------------------ dessin
def police(ctx, nom: str, taille: float) -> None:
    import cairo
    ctx.select_font_face(nom, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(taille)


def largeur(ctx, nom: str, s: str, taille: float) -> float:
    police(ctx, nom, taille)
    return ctx.text_extents(s).x_advance


def ecrire(ctx, nom: str, s: str, x: float, y: float, taille: float, rgb, contour: float = 0, encre=(0.1, 0.08, 0.16),
           a: float = 1.0, align: str = "c", larg_max: float = 0) -> float:
    """Texte centré en hauteur sur la ligne (capitales) ; `larg_max` réduit la taille si besoin. Renvoie la taille utilisée."""
    police(ctx, nom, taille)
    e = ctx.text_extents(s)
    if larg_max and e.width > larg_max:
        taille *= larg_max / e.width
        ctx.set_font_size(taille)
        e = ctx.text_extents(s)
    cap = ctx.text_extents("H")
    px = {"c": x - e.width / 2 - e.x_bearing, "l": x - e.x_bearing, "r": x - e.width - e.x_bearing}[align]
    py = y - cap.height / 2 - cap.y_bearing
    if contour:
        ctx.move_to(px, py); ctx.text_path(s); ctx.set_line_join(1)
        ctx.set_source_rgba(*encre, a); ctx.set_line_width(contour); ctx.stroke()
    ctx.move_to(px, py); ctx.set_source_rgba(*rgb, a); ctx.show_text(s)
    return taille


def lignes(ctx, nom: str, s: str, taille: float, larg: float) -> list[str]:
    """Coupe une phrase en aussi peu de lignes que possible dans `larg`, la plus longue étant la plus courte possible."""
    from itertools import combinations
    mots = s.split()
    for n in range(1, len(mots) + 1):
        essais = []
        for c in combinations(range(1, len(mots)), n - 1):
            b = (0, *c, len(mots))
            out = [" ".join(mots[u:v]) for u, v in zip(b, b[1:])]
            essais.append((max(largeur(ctx, nom, l, taille) for l in out), out))
        l_max, out = min(essais)
        if l_max <= larg or n == len(mots):
            return out
    return [s]


def carte(ctx, x, y, w, h, r, fond, encre=(0.1, 0.08, 0.16), trait=8, ombre=12):
    """Carte plate à contour épais et ombre décalée (style affiche)."""
    if ombre:
        rrect(ctx, x + ombre, y + ombre, w, h, r); ctx.set_source_rgb(*encre); ctx.fill()
    rrect(ctx, x, y, w, h, r); ctx.set_source_rgb(*fond)
    if trait:
        ctx.fill_preserve(); ctx.set_source_rgb(*encre); ctx.set_line_width(trait); ctx.stroke()
    else:
        ctx.fill()


_CENTRES: dict = {}


def objet(ctx, nom: str, cx: float, cy: float, taille: float, a: float = 1.0):
    """Émoji recadré sur son dessin puis centré (beaucoup sont décalés dans leur image d'origine)."""
    from PIL import Image
    taille = int(round(taille))
    cle = (nom, taille)
    if cle not in _CENTRES:
        img = longue.pil(nom)
        img = img.crop(img.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox())
        k = taille / max(img.size)
        _CENTRES[cle] = longue.surf_of(img.resize((max(1, round(img.width * k)), max(1, round(img.height * k))), Image.LANCZOS))
    s = _CENTRES[cle]
    ctx.set_source_surface(s, cx - s.get_width() / 2, cy - s.get_height() / 2)
    ctx.paint_with_alpha(a)


def confettis(ctx, tl: float, graine: int, cx=W / 2, cy=H / 2, n=46, couleurs=None):
    """Petite explosion de confettis pendant 1,4 s après `tl` = 0."""
    if not 0 <= tl < 1.4:
        return
    rng = np.random.default_rng(graine)
    ang, v, tr = rng.uniform(0, 2 * math.pi, n), rng.uniform(500, 1300, n), rng.uniform(0, 6, n)
    couleurs = couleurs or [(1, 0.8, 0.1), (0.95, 0.3, 0.4), (0.2, 0.7, 0.95), (0.3, 0.8, 0.4), (0.6, 0.4, 0.9)]
    for k in range(n):
        d = v[k] * (1 - math.exp(-2.6 * tl)) / 2.6
        x, y = cx + math.cos(ang[k]) * d * 1.5, cy + math.sin(ang[k]) * d + 420 * tl * tl
        ctx.save(); ctx.translate(x, y); ctx.rotate(tr[k] + tl * 7)
        ctx.rectangle(-11, -6, 22, 12); ctx.set_source_rgba(*couleurs[k % len(couleurs)], min(1, (1.4 - tl) * 3)); ctx.fill()
        ctx.restore()


# ------------------------------------------------------------------ rendu
def rendre(dessiner, segs, out: Path, t_from=0.0, t_to=None) -> Path:
    """`dessiner(ctx, segs, t)` → vidéo muette."""
    import cairo
    fin = segs[-1].t0 + segs[-1].dur
    t_to = min(fin, t_to or fin)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    tmp = out.with_suffix(".video.mp4")
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(tmp)],
        stdin=subprocess.PIPE)
    for fi in range(int(t_from * FPS), int(t_to * FPS)):
        dessiner(ctx, segs, fi / FPS)
        surf.flush()
        proc.stdin.write(surf.get_data())
    proc.stdin.close(); proc.wait()
    return tmp


def image(dessiner, segs, t: float, out: Path) -> Path:
    import cairo
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    dessiner(cairo.Context(surf), segs, t)
    surf.write_to_png(str(out))
    return out


def seg_a(segs, t: float) -> Seg:
    for s in segs:
        if s.t0 <= t < s.t0 + s.dur:
            return s
    return segs[-1]


def placer(segs) -> list[Seg]:
    t = 0.0
    for s in segs:
        s.t0 = t
        t += s.dur
    return segs


def chapitres(segs) -> list[tuple[float, str]]:
    return [(s.t0, s.chapter) for s in segs if s.chapter]


# ------------------------------------------------------------------ son
class Piste:
    def __init__(self, duree: float):
        self.b = np.zeros(int(SR * duree) + SR, np.float32)

    def add(self, sig, t: float, vol: float = 1.0):
        i = int(t * SR)
        if 0 <= i < len(self.b):
            j = min(len(self.b), i + len(sig))
            self.b[i:j] += sig[: j - i] * vol


def hz(demi_tons: float, base: float = 261.63) -> float:
    return base * 2 ** (demi_tons / 12)


_CORDES: dict = {}


def corde(f: float, dur=0.9, amort=0.996, graine=1) -> np.ndarray:
    """Corde pincée (Karplus-Strong), son de ukulélé."""
    cle = (round(f, 1), dur, amort)
    if cle not in _CORDES:
        n = int(SR * dur); p = max(2, int(SR / f))
        y = np.zeros(n + p + 1, np.float32)
        b = np.random.default_rng(graine).uniform(-1, 1, p + 1)
        y[: p + 1] = np.convolve(np.r_[b[-3:], b], np.ones(4) / 4, "valid")
        i = p + 1
        while i < len(y):
            j = min(len(y), i + p)
            y[i:j] = amort * 0.5 * (y[i - p:j - p] + y[i - p - 1:j - p - 1])
            i = j
        y = y[:n]; y[-400:] *= np.linspace(1, 0, 400)
        _CORDES[cle] = (y / max(1e-6, np.abs(y).max())).astype(np.float32)
    return _CORDES[cle]


def bruit(dur, decr, lisse=1, graine=2) -> np.ndarray:
    n = int(SR * dur)
    x = np.random.default_rng(graine).uniform(-1, 1, n)
    if lisse > 1:
        x = np.convolve(x, np.ones(lisse) / lisse, "same")
    elif lisse == 0:  # aigu seulement (shaker, charleston)
        x = np.diff(x, prepend=0)
    return (x * np.exp(-np.arange(n) / SR / decr)).astype(np.float32)


def claquement(amp=0.3) -> np.ndarray:  # claquement de doigts
    return (longue.tone(1900, 0.09, 1, 0.014, (1, 0.4)) + bruit(0.09, 0.012, 2) * 0.8) * amp


def bois(f, amp=0.3, d=0.12) -> np.ndarray:  # marimba / bloc de bois
    return longue.tone(f, d * 5, amp, d, (1, 0, 0, 0.25))


def basse(f, dur, amp=0.3) -> np.ndarray:
    t = np.arange(int(SR * dur)) / SR
    w = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    return (w * np.minimum(1, t / 0.008) * np.minimum(1, (dur - t) / 0.03) * np.exp(-t * 2.2) * amp).astype(np.float32)


def caisse(amp=0.5) -> np.ndarray:
    t = np.arange(int(SR * 0.22)) / SR
    return (np.sin(2 * np.pi * (45 * t + 110 * 0.035 * (1 - np.exp(-t / 0.035)))) * np.exp(-t * 16) * amp).astype(np.float32)


def assembler(video: Path, piste: Piste, segs, out: Path, t_from=0.0, t_to=None) -> Path:
    fin = segs[-1].t0 + segs[-1].dur
    t_to = min(fin, t_to or fin)
    b = piste.b[int(t_from * SR):int(t_to * SR)]
    b = b / max(1.0, np.abs(b).max() / 0.9)
    wav = out.with_suffix(".wav")
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((b * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav), "-c:v", "copy",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", str(out)], check=True)
    video.unlink(); wav.unlink()
    return out
