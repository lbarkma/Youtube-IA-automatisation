"""Finition « image TOI » appliquée au montage (21/12, Bryan : « ses décors sont plus beaux, même pour les couleurs,
on a plus envie de regarder TOI »).

Mesures (8 images de TOI « grand-mère » contre 10 images de notre minute « gravité », 640 × 360) :
  luminance médiane  TOI 167  / nous 135   → nos images sont plus sombres au milieu des tons
  dominante R − B    TOI +36  / nous +66   → nous : tout tire vers l'orange (lumières de fenêtres, murs ocre)
  noirs / blancs     p2 ≈ 41, p98 ≈ 250 des deux côtés
  TOI : les lumières « bavent » doucement (halo), l'image est douce, jamais dure ni plastique.

Réglages calculés UNE fois par plan (sur son image du milieu) : pas de pompage d'une image à l'autre dans un plan.
  - expo : courbe gamma qui amène la médiane vers 160 (bornée, n'écrase jamais les blancs) ;
  - balance des blancs : rapproche R − B de +36 (moitié de l'écart, bornée : une nuit reste une nuit) ;
  - halo : copie floue des hautes lumières ajoutée (bloom) + voile doux (effet Orton) en écran.
Les sous-titres / cartouches sont posés APRÈS (habillage), donc jamais floutés ni teintés.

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


def reglages(im, halo=0.22, voile=0.10):
    med, rb = _stats(im)
    # gamma : (med/255) ** g = cible/255 → g ; borné pour ne jamais délaver une scène sombre voulue
    g = np.log(CIBLE_MED / 255.0) / np.log(max(1.0, min(254.0, med)) / 255.0)
    g = float(min(1.0, max(0.7, g)))
    d = (rb - CIBLE_RB) * 0.5                                  # moitié de l'écart de dominante
    d = float(max(-25.0, min(25.0, d)))
    return {"gamma": round(g, 3), "rb": round(d, 1), "halo": halo, "voile": voile}


def finir(im, r):
    a = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0
    if r.get("gamma", 1.0) != 1.0:
        a = a ** r["gamma"]
    d = r.get("rb", 0.0) / 255.0
    if d:
        a[..., 0] -= d * 0.5; a[..., 2] += d * 0.5
    a = np.clip(a, 0, 1)
    h, w = a.shape[:2]
    petit = Image.fromarray((a * 255).astype(np.uint8)).resize((w // 4, h // 4), Image.BILINEAR)
    if r.get("halo"):
        p = np.asarray(petit, dtype=np.float32) / 255.0
        hl = np.clip((p.max(2, keepdims=True) - 0.72) / 0.28, 0, 1) * p          # hautes lumières seules
        hl = Image.fromarray((hl * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 160))
        hl = np.asarray(hl.resize((w, h), Image.BILINEAR), dtype=np.float32) / 255.0
        a = 1 - (1 - a) * (1 - hl * r["halo"])                                   # écran
    if r.get("voile"):
        v = np.asarray(petit.filter(ImageFilter.GaussianBlur(w / 220)).resize((w, h), Image.BILINEAR), dtype=np.float32) / 255.0
        a = a * (1 - r["voile"]) + (1 - (1 - a) * (1 - v)) * r["voile"]          # Orton : voile doux, éclaircit sans délaver
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
