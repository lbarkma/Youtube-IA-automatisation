"""RuleBall « 0 vs 100 Soft » : Shorts de simulation 3D d'objets mous (Blender).

Un épisode = un parcours d'obstacles de plus en plus étroits, rejoué à 5 niveaux de mollesse
(0, 25, 50, 75, 100 %). Plus l'objet est mou, plus il va loin. On cherche la graine dont les 5 essais
donnent une progression nette (sans objet qui tombe hors du parcours), puis on rend chaque niveau,
on coupe les temps morts, on ajoute le son et on assemble.

Étapes (chacune utilisable seule, pour répartir le rendu sur plusieurs machines) :
  python -m simu.softbody search --episode 12 --out out/          # écrit out/plan.json
  python -m simu.softbody render --plan out/plan.json --soft 50 --out out/   # images d'un niveau
  python -m simu.softbody assemble --plan out/plan.json --out out/          # out/short.mp4
Le Python utilisé pour search/render doit avoir le module bpy (pip install bpy).
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

LEVELS = [0, 25, 50, 75, 100]
FPS = 30
SIM_FRAMES = 180
STAGE_H = {"ring": 0.34, "plate": 0.22, "funnel": 0.8, "pipe": 0.9, "wedges": 0.9, "cage": 0.9}
GAP = 0.45


def tops_of(plan: dict) -> tuple[list[float], float]:
    z, tops = 0.0, []
    for kind, _ in plan["stages"]:
        tops.append(z)
        z -= STAGE_H[kind] + GAP
    return tops, z - 0.1


def outcome(plan: dict, track: list) -> dict:
    """Jusqu'où l'objet est allé : nombre d'obstacles franchis (len = arrivé en bas), -1 = sorti du parcours."""
    tops, base = tops_of(plan)
    xs = [abs(t[0]) for t in track] + [abs(t[1]) for t in track]
    zf = track[-1][2]
    if max(xs) > 1.1 or zf < base - 0.6:
        return {"passed": -1, "stop": len(track)}
    passed = sum(1 for (kind, _), t in zip(plan["stages"], tops) if zf + 0.3 < t - STAGE_H[kind])
    if zf < base + plan["size"] * 1.3:  # posé sur le socle
        passed = len(plan["stages"])
    # image où l'objet s'immobilise (pour couper le reste)
    stop = len(track)
    for i in range(len(track) - 1, 0, -1):
        if abs(track[i][2] - track[-1][2]) > 0.02:
            stop = i + 1
            break
    return {"passed": passed, "stop": stop}


def _scene(args: list[str], py: str) -> None:
    env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parent.parent))
    subprocess.run([py, "-m", "simu.softbody_scene", *args], check=True, env=env,
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def simulate(seed: int, out: Path, py: str) -> dict:
    """Simule les 5 niveaux (sans rendu) et renvoie les résultats."""
    out.mkdir(parents=True, exist_ok=True)

    def one(s):
        d = out / f"sim_{seed}_{s}"
        _scene(["--seed", str(seed), "--soft", str(s), "--frames", str(SIM_FRAMES), "--out", str(d), "--no-render"], py)
        return s, json.loads((d / "track.json").read_text())

    with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as ex:
        res = dict(ex.map(one, LEVELS))
    plan = res[0]["plan"]
    outs = {s: outcome(plan, res[s]["track"]) for s in LEVELS}
    return {"plan": plan, "outcomes": outs, "hits": {s: res[s]["hits"] for s in LEVELS},
            "tracks": {s: res[s]["track"] for s in LEVELS}}


def good(r: dict) -> tuple[bool, float]:
    p = [r["outcomes"][s]["passed"] for s in LEVELS]
    n = len(r["plan"]["stages"])
    if min(p) < 0 or any(b < a for a, b in zip(p, p[1:])):
        return False, 0
    score = len(set(p)) + (2 if p[-1] == n else 0) + (1 if p[0] <= 1 else 0)
    return score >= 4 and p[-1] == n, score


def search(episode: int, out: Path, py: str, tries: int = 5) -> dict:
    best = None
    for k in range(tries):
        seed = episode * 100 + k
        r = simulate(seed, out / "sims", py)
        ok, score = good(r)
        print(f"graine {seed}: {[r['outcomes'][s]['passed'] for s in LEVELS]} score {score}", flush=True)
        if best is None or score > best[1]:
            best = (r, score)
        if ok:
            break
    r = best[0]
    plan = dict(r["plan"], outcomes=r["outcomes"], hits=r["hits"], episode=episode)
    (out / "plan.json").write_text(json.dumps(plan))
    return json.loads((out / "plan.json").read_text())  # clés en texte, comme lu plus tard par les autres étapes


RES = 540
SAMPLES = 12
TAIL = 40  # images gardées après l'arrêt de l'objet
TEASER = 36  # images de l'aperçu d'ouverture (1,2 s)


def seg_frames(plan: dict, soft: int) -> int:
    o = plan["outcomes"][str(soft)] if str(soft) in plan["outcomes"] else plan["outcomes"][soft]
    return int(min(SIM_FRAMES, max(96, o["stop"] + TAIL)))  # au moins 3,2 s par niveau = 16 s au total


def render(plan_path: Path, soft: int, out: Path, py: str) -> Path:
    plan = json.loads(plan_path.read_text())
    d = out / f"lvl{soft}"
    _scene(["--seed", str(plan["seed"]), "--soft", str(soft), "--frames", str(seg_frames(plan, soft)),
            "--out", str(d), "--res", str(RES), "--samples", str(SAMPLES)], py)
    # la simulation n'est pas tout à fait déterministe d'une machine à l'autre : on garde le résultat de CE rendu
    tr = json.loads((d / "track.json").read_text())
    (out / f"lvl{soft}.json").write_text(json.dumps({"outcome": outcome(plan, tr["track"]), "hits": tr["hits"]}))
    mp4 = out / f"lvl{soft}.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(d / "%04d.png"),
                    "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "12",
                    "-preset", "medium", str(mp4)], check=True)
    return mp4


# ---------------------------------------------------------------- son

SR = 44100


def _env(n, a=0.004, k=6.0):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t * k)


def squish(strength: float, soft: int) -> np.ndarray:
    """Écrasement mou : bruit filtré grave + petit « bloup » dont la hauteur baisse avec la mollesse."""
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    rng = np.random.default_rng(int(strength * 1000) + soft)
    noise = np.convolve(rng.standard_normal(n), np.ones(40) / 40, mode="same")
    f0 = 220 - soft * 1.2
    blop = np.sin(2 * np.pi * (f0 * t + 60 * t * t * (1 if soft < 50 else -1)))
    return (0.5 * noise * _env(n, 0.002, 18) + 0.6 * blop * _env(n, 0.003, 14)) * (0.25 + 0.75 * strength)


def bell(freqs, amp=0.25, dur=1.6):
    from simu.melodies import music_box
    out = np.zeros(int(SR * dur))
    for f in freqs:
        out += music_box(f, SR, dur=dur, amp=amp / len(freqs) * 2)
    return out


def pad(total: float) -> np.ndarray:
    """Nappe douce et lente (accords majeurs qui tournent), très en retrait."""
    n = int(SR * total)
    t = np.arange(n) / SR
    chords = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
    out = np.zeros(n)
    seg = 4.0
    for i in range(int(total / seg) + 1):
        c = chords[i % 4]
        a, b = int(i * seg * SR), min(n, int((i + 1) * seg * SR + SR))
        if a >= n:
            break
        tt = t[a:b] - i * seg
        env = np.minimum(1, tt / 0.8) * np.minimum(1, np.maximum(0, (seg + 1 - tt)) / 1.0)
        for f in c:
            out[a:b] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * env * 0.035
    return out


def build_audio(plan: dict, segs: list[tuple[int, int, int]], path: Path) -> None:
    """segs = [(niveau, image de début dans la vidéo, nombre d'images[, décalage dans le rendu])].
    Un segment avec décalage est l'aperçu d'ouverture (pas de cloche de fin)."""
    import wave
    total = sum(s[2] for s in segs) / FPS + 0.3
    buf = pad(total)

    def add(sig, t0):
        i = int(t0 * SR)
        j = min(len(buf), i + len(sig))
        if 0 <= i < len(buf):
            buf[i:j] += sig[: j - i]

    hits = plan["hits"]
    n_st = len(plan["stages"])
    for seg in segs:
        soft, start, n = seg[:3]
        off = seg[3] if len(seg) > 3 else None
        last = -1.0
        for f, st in hits.get(str(soft), hits.get(soft, [])):
            f -= off or 0
            if f < 0 or f > n or f / FPS - last < 0.12:
                continue
            add(squish(st, soft), (start + f) / FPS)
            last = f / FPS
        if off is not None:
            continue
        o = plan["outcomes"][str(soft)] if str(soft) in plan["outcomes"] else plan["outcomes"][soft]
        t_end = (start + min(n - 1, o["stop"])) / FPS
        if o["passed"] >= n_st:
            add(bell([523.25, 659.25, 783.99, 1046.5], 0.5), t_end)  # arrivé en bas
        else:
            add(bell([196.0, 233.1], 0.35, 1.0), t_end)  # bloqué
    buf /= max(1.0, np.abs(buf).max() / 0.9)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((buf * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- assemblage

def _font(px):
    from PIL import ImageFont
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(f, px)
        except OSError:
            pass
    return ImageFont.load_default()


def teaser_png(path: Path, size=(1080, 1920)) -> None:
    """Grand « 0% → 100% » de l'aperçu d'ouverture (écrasement à 100 % dès la 1re image)."""
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    font = _font(150)
    text = "0% → 100%"
    w = d.textlength(text, font=font)
    x, y = (size[0] - w) / 2, 210
    d.rounded_rectangle((x - 40, y - 20, x + w + 40, y + 190), 40, fill=(0, 0, 0, 170))
    d.text((x, y), text, font=font, fill=(255, 230, 90, 255), stroke_width=6, stroke_fill=(0, 0, 0, 255))
    im.save(path)


def overlay_png(text: str, path: Path, size=(1080, 1920)) -> None:
    """Accroche des 2,5 premières secondes, sur deux lignes, sous le parcours."""
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    font = _font(70)
    words = text.split()
    lines = [" ".join(words[: (len(words) + 1) // 2]), " ".join(words[(len(words) + 1) // 2:])]
    y = 1500
    for line in lines:
        w = d.textlength(line, font=font)
        x = (size[0] - w) / 2
        d.rounded_rectangle((x - 28, y - 14, x + w + 28, y + 88), 26, fill=(0, 0, 0, 160))
        d.text((x, y), line, font=font, fill=(255, 255, 255, 255))
        y += 110
    im.save(path)


def assemble(plan_path: Path, out: Path, hook: str = "WHICH ONE MAKES IT TO THE BOTTOM?") -> Path:
    plan = json.loads(plan_path.read_text())
    ns = {soft: seg_frames(plan, soft) for soft in LEVELS}  # longueur rendue de chaque niveau
    for soft in LEVELS:  # résultats réels des rendus (si présents) pour le son
        lj = out / f"lvl{soft}.json"
        if lj.exists():
            d = json.loads(lj.read_text())
            plan["outcomes"][str(soft)] = dict(d["outcome"], stop=min(d["outcome"]["stop"], ns[soft]))
            plan["hits"][str(soft)] = d["hits"]
    # aperçu d'ouverture : l'écrasement à 100 % dès la première image
    top = LEVELS[-1]
    h100 = [f for f, _ in plan["hits"].get(str(top), [])]
    t_off = max(0, min(h100[-1] - TEASER // 2 if h100 else 40, ns[top] - TEASER))  # dernier contact : objet déjà écrasé
    segs, start = [(top, 0, TEASER, t_off)], TEASER
    for soft in LEVELS:
        n = ns[soft]
        if not (out / f"lvl{soft}.mp4").exists():
            raise SystemExit(f"niveau {soft} manquant ({out / f'lvl{soft}.mp4'})")
        segs.append((soft, start, n))
        start += n
    wav = out / "audio.wav"
    build_audio(plan, segs, wav)
    ov, tz = out / "hook.png", out / "teaser.png"
    overlay_png(hook, ov)
    teaser_png(tz)
    video = out / "short.mp4"
    inputs, parts = [], []
    for i, seg in enumerate(segs):
        soft, _, n = seg[:3]
        off = seg[3] if len(seg) > 3 else 0
        inputs += ["-i", str(out / f"lvl{soft}.mp4")]
        parts.append(f"[{i}:v]trim=start_frame={off}:end_frame={off + n},setpts=PTS-STARTPTS,fps={FPS},format=yuv420p[s{i}]")
    k = len(segs)
    t0 = TEASER / FPS
    fc = ";".join(parts) + ";" + "".join(f"[s{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0[c];" \
        + f"[c][{k + 1}:v]overlay=enable='lt(t,{t0:.3f})'[c2];" \
        + f"[c2][{k}:v]overlay=enable='between(t,{t0:.3f},{t0 + 2.2:.3f})'[v]"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-i", str(ov), "-i", str(tz), "-i", str(wav),
                    "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 2}:a", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                    "-af", "loudnorm=I=-14:TP=-1.5", "-shortest", str(video)], check=True)
    return video


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("--episode", type=int, required=True)
    s.add_argument("--out", type=Path, required=True)
    s.add_argument("--py", default=sys.executable)
    r = sub.add_parser("render")
    r.add_argument("--plan", type=Path, required=True)
    r.add_argument("--soft", type=int, required=True)
    r.add_argument("--out", type=Path, required=True)
    r.add_argument("--py", default=sys.executable)
    m = sub.add_parser("assemble")
    m.add_argument("--plan", type=Path, required=True)
    m.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.cmd == "search":
        search(a.episode, a.out, a.py)
    elif a.cmd == "render":
        render(a.plan, a.soft, a.out, a.py)
    else:
        print(assemble(a.plan, a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
