"""Finition « image TOI » appliquée au montage.

21/12 v1 (Bryan : « ses décors sont plus beaux, même pour les couleurs ») : gamma vers la médiane 160, orange réduit,
halo + voile Orton. 21/12 20h51 Bryan : « c'était mieux avant, là tout est pâle et un peu flou ». Mesuré : la v1 avait
fait PERDRE 30 % de saturation (115 → 80) et de la netteté (voile = copie floue ajoutée), alors que TOI est à la fois
clair ET saturé ET net :

                     saturation moy.   contraste (écart-type)   netteté (gradient moyen)
  TOI (scènes)         87 – 142             53 – 64                   10 – 19
  nous sans finition  107 – 134             41 – 52                    7 – 12
  nous finition v1     80 – 107             38 – 48                    6 – 11

RÈGLE : une finition ne doit JAMAIS baisser la saturation ni la netteté. v2 :
  - expo : la luminance seule est éclaircie (gamma borné 0,85 – 1), la couleur est gardée (rapport R:G:B inchangé) ;
  - saturation : + 12 % (bornée, les blancs et les gris restent neutres) ;
  - contraste : légère courbe en S autour de la médiane (vers l'écart-type de TOI) ;
  - netteté : masque flou (contours des persos et du décor plus francs, comme TOI) ;
  - dominante orange : seulement un quart de l'écart avec TOI (la chaleur des scènes reste) ;
  - halo très léger sur les hautes lumières (plus de voile).
Réglages calculés UNE fois par plan (image du milieu) : pas de pompage dans un plan. Les sous-titres et cartouches sont
posés APRÈS (habillage).

    from finition_toi import reglages, finir
    r = reglages(image_du_milieu)        # dict JSON-able
    im = finir(im, r)
"""
import numpy as np
from PIL import Image, ImageFilter

CIBLE_MED, CIBLE_RB = 160.0, 36.0


def _stats(im):
    a = np.asarray(im.convert("RGB").resize((320, 180)), dtype=np.float32)
    L = a.mean(2)
    return float(np.median(L)), float((a[..., 0] - a[..., 2]).mean())


def reglages(im, halo=0.06, sat=1.12, contraste=0.12, net=0.6):
    med, rb = _stats(im)
    g = np.log(CIBLE_MED / 255.0) / np.log(max(1.0, min(254.0, med)) / 255.0)
    g = float(min(1.0, max(0.85, g)))
    d = float(max(-10.0, min(10.0, (rb - CIBLE_RB) * 0.25)))
    return {"gamma": round(g, 3), "rb": round(d, 1), "halo": halo, "sat": sat, "contraste": contraste, "net": net,
            "pivot": round(min(0.75, max(0.3, (med / 255.0) ** g)), 3)}


def finir(im, r):
    im = im.convert("RGB")
    if r.get("net"):   # netteté d'abord, sur l'image propre (rayon ~1,2 px à 1080p)
        im = im.filter(ImageFilter.UnsharpMask(radius=max(1.0, im.width / 1600), percent=int(r["net"] * 100), threshold=2))
    a = np.asarray(im, dtype=np.float32) / 255.0
    L = a.mean(2, keepdims=True)
    L2 = L
    if r.get("gamma", 1.0) != 1.0:
        L2 = L ** r["gamma"]
    k = r.get("contraste", 0.0)
    if k:   # courbe en S douce autour du pivot (médiane après expo)
        p = r.get("pivot", 0.5)
        L2 = np.clip(L2 + k * (L2 - p) * (1 - np.abs(L2 - p) / max(p, 1 - p)), 0, 1)
    a = a * (L2 / np.maximum(L, 1e-3))   # luminance changée, couleur gardée
    s = r.get("sat", 1.0)
    if s != 1.0:
        m = a.mean(2, keepdims=True); a = m + (a - m) * s
    d = r.get("rb", 0.0) / 255.0
    if d:
        a[..., 0] -= d * 0.5; a[..., 2] += d * 0.5
    a = np.clip(a, 0, 1)
    if r.get("halo"):
        h, w = a.shape[:2]
        p = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w // 4, h // 4), Image.BILINEAR), dtype=np.float32) / 255.0
        hl = np.clip((p.max(2, keepdims=True) - 0.8) / 0.2, 0, 1) * p
        hl = Image.fromarray((hl * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 160))
        hl = np.asarray(hl.resize((w, h), Image.BILINEAR), dtype=np.float32) / 255.0
        a = 1 - (1 - a) * (1 - hl * r["halo"])
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
