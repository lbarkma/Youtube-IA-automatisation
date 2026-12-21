"""Contrôle qualité d'un LIEU (13/12, demande de Bryan : chaque lieu, même nouveau, doit être au niveau de TOI).

    python3 etsi/anim3d/qc_lieu.py <set> [dossier] [--ref video_ou_dossier_TOI]

1. Filme le lieu sous 6 angles fixes, toujours les mêmes pour tous les lieux :
   ensemble de face, ensemble de dos, deux persos en plan taille, gros plan, contrechamp, plan à deux plus large.
   Les deux persos de test sont placés sur les deux premières places du décor (SETS[set]["slots"]).
2. Mesure chaque image : lumière, chaleur (rouge - bleu), couleurs, détail (contours),
   zones VIDES (cases unies sans rien dedans), netteté.
3. Compare aux mêmes mesures sur les images de TOI (référence) : chaque mesure doit tomber
   dans la fourchette de TOI (10e-90e centile, avec une marge). Sinon le lieu est REFUSÉ, avec la raison
   (« trop vide », « terne », « froid », « flou »…), et une planche contact pour le revoir à l'œil.
Sortie : dossier/planche.png, dossier/rapport.json ; code de retour 0 = accepté, 1 = refusé.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE))
from mise_en_scene import SETS, stage  # noqa: E402

REF_DEFAULT = Path("/tmp/toiv/toi_1min_2m13.webm")
REF_FRAMES = Path("/mnt/project-files/ifstorm/style-toi/calibrage/toi_frames")
BASE_SPEC = REPO / "etsi/anim3d/calibrage/test_auto_multilieux.json"

LABELS = {"lum": "lumière", "warm": "chaleur", "sat": "couleurs", "detail": "détail", "empty": "zones vides", "sharp": "netteté"}


# ------------------------------------------------------------------ mesures
def measure(img: Image.Image) -> dict:
    im = img.convert("RGB").resize((480, 270))
    a = np.asarray(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx, mn = a.max(-1), a.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    gx, gy = np.abs(np.diff(lum, axis=1))[:-1], np.abs(np.diff(lum, axis=0))[:, :-1]
    grad = gx + gy
    cells = lum[:270 // 15 * 15, :480 // 15 * 15].reshape(18, 15, 32, 15).std(axis=(1, 3))
    lap = np.abs(lum[1:-1, 1:-1] * 4 - lum[:-2, 1:-1] - lum[2:, 1:-1] - lum[1:-1, :-2] - lum[1:-1, 2:])
    return {"lum": float(lum.mean()), "warm": float((r - b).mean()), "sat": float(sat.mean()),
            "detail": float((grad > 12).mean()), "empty": float((cells < 4.0).mean()), "sharp": float(np.percentile(lap, 99))}


def ref_stats(ref: Path, work: Path) -> dict:
    """Mesures des images de TOI (une image par seconde de la vidéo de référence, ou un dossier d'images)."""
    cache = work / "ref_stats.json"
    if cache.exists():
        return json.loads(cache.read_text())
    if not ref.exists():   # 17/12 : mesures de TOI gardées dans le dépôt (1re minute de « toutes les langues »), plus besoin des images
        return json.loads((HERE / "calibrage/toi_ref_stats.json").read_text())
    imgs = []
    if ref.is_file():
        fd = work / "ref_frames"; fd.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(ref), "-vf", "fps=1,scale=960:540", str(fd / "r_%03d.png")], check=True)
        imgs = sorted(fd.glob("*.png"))
    else:
        imgs = sorted(ref.glob("*.png")) + sorted(ref.glob("*.jpg"))
    ms = [measure(Image.open(p)) for p in imgs]
    out = {}
    for k in ms[0]:
        v = np.array([m[k] for m in ms])
        out[k] = {"p10": float(np.percentile(v, 10)), "p50": float(np.median(v)), "p90": float(np.percentile(v, 90))}
    out["_n"] = len(ms)
    cache.write_text(json.dumps(out, indent=1))
    return out


# ------------------------------------------------------------------ les 6 angles
def qc_spec(set_key: str) -> dict:
    G = SETS[set_key]
    base = json.loads(BASE_SPEC.read_text())["spec"]
    slots = list(G["slots"])
    a, b = slots[0], slots[1 if len(slots) > 1 else 0]
    scene = {"set": set_key, "cast": {"hero": a, "lea": b}, "beats": [
        {"start": 0.0, "end": 2.0, "who": "hero", "to": "lea", "do": "talk", "expr": "nervous", "react": "smile"},
        {"start": 2.0, "end": 4.0, "who": "lea", "to": "hero", "do": "talk", "expr": "smug", "react": "shock"},
        {"start": 4.0, "end": 6.0, "who": "hero", "to": "lea", "do": "talk", "expr": "sad", "react": "think"},
    ]}
    spec = stage({"scenes": [scene]}, base)
    shots = spec["shots"]
    t = shots[-1]["end"] if shots else 0.0
    for k in ("wide_front", "wide_back"):   # les deux plans d'ensemble du décor, toujours vérifiés
        if k in G:
            cast = [{"role": "hero", "action": "idle", "xz": list(G["slots"][a])}, {"role": "lea", "action": "idle", "xz": list(G["slots"][b])}]
            shots.append({"start": t, "end": t + 1.5, "bg": set_key, "framing": "wide", "chars": cast, "focus": 0, "camera": "static", **G[k]})
            t += 1.5
    spec["shots"], spec["duration"] = shots, t
    return spec


def main():
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    set_key = args[0]
    work = Path(args[1] if len(args) > 1 else f"/tmp/qc_{set_key}"); work.mkdir(parents=True, exist_ok=True)
    ref = Path(sys.argv[sys.argv.index("--ref") + 1]) if "--ref" in sys.argv else (REF_DEFAULT if REF_DEFAULT.exists() else REF_FRAMES)
    spec = qc_spec(set_key)
    (work / "spec.json").write_text(json.dumps(spec))
    times = [round((s["start"] + s["end"]) / 2, 2) for s in spec["shots"]]
    pv = work / "vues"; subprocess.run(["rm", "-rf", str(pv)])
    subprocess.run(["node", str(HERE / "preview3d.js"), str(work / "spec.json"), str(pv), ",".join(map(str, times)), "960"],
                   cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1500)
    imgs = [pv / f"t{t}.png" for t in times]
    imgs = [p for p in imgs if p.exists()] or sorted(pv.glob("*.png"))
    R = ref_stats(ref, Path("/tmp/qc_ref"))
    report, bad = {"set": set_key, "vues": []}, {}
    for p in imgs:
        m = measure(Image.open(p)); v = {"img": p.name, **{k: round(x, 4) for k, x in m.items()}}
        report["vues"].append(v)
    # verdict sur la MOYENNE des vues (un gros plan peut être plus uni qu'un plan large, comme chez TOI)
    for k in LABELS:
        x = float(np.mean([v[k] for v in report["vues"]])); lo, hi = R[k]["p10"], R[k]["p90"]; span = max(hi - lo, 1e-6)
        ok = lo - 0.25 * span <= x <= hi + 0.25 * span
        report[k] = {"nous": round(x, 4), "toi_p10": round(lo, 4), "toi_p50": round(R[k]["p50"], 4), "toi_p90": round(hi, 4), "ok": ok}
        if not ok:
            bad[k] = ("trop " if x > hi else "pas assez ") + LABELS[k] if k != "empty" else ("trop de zones vides" if x > hi else "")
    bad = {k: v for k, v in bad.items() if v}
    report["accepte"] = not bad
    report["raisons"] = list(bad.values())
    (work / "rapport.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    tiles = [Image.open(p).convert("RGB").resize((480, 270)) for p in imgs]
    cols = 4; rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (480 * cols, 270 * rows), "black")
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % cols) * 480, (i // cols) * 270))
    sheet.save(work / "planche.png")
    print(json.dumps({k: report[k] for k in LABELS} | {"accepte": report["accepte"], "raisons": report["raisons"]}, ensure_ascii=False, indent=1))
    sys.exit(0 if report["accepte"] else 1)


if __name__ == "__main__":
    main()
