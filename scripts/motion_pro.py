"""Mouvement « pro » (09/12, modèle Ricks Clips) : ajoute à un SPEC du moteur 3D ce qu'il faut pour que
la caméra ne s'arrête jamais et que les persos jouent à chaque mot :
  motion = 'pro', beats = [[début du mot (s), mot-clé 0/1], …], env = volume de la voix à 30 images/s (0-1).
Usage : python scripts/motion_pro.py spec.json voix.wav sortie.json
Les débuts de mots viennent des groupes de sous-titres (SPEC.words), répartis au prorata des lettres."""
import json
import subprocess
import sys

import numpy as np


def beats_from_words(words):
    out = []
    for g in words:
        toks = g["w"].split()
        if not toks:
            continue
        span = max(0.05, g["e"] - g["s"])
        tot = sum(len(t) for t in toks) or 1
        t = g["s"]
        for i, tk in enumerate(toks):
            kw = 1 if i in (g.get("k") or []) else 0
            if len(tk.strip(".,:;!?«»…")) >= 2 or not out:   # petits mots (« à », « y ») collés au suivant
                out.append([round(t, 3), kw])
            t += span * len(tk) / tot
    return out


def envelope(wav, fps=30):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // fps
    n = len(a) // hop
    rms = np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(axis=1))
    ref = np.percentile(rms[rms > 1e-4], 95) if (rms > 1e-4).any() else 1
    return [round(float(x), 3) for x in np.clip(rms / ref, 0, 1)]


if __name__ == "__main__":
    spec_f, wav, out = sys.argv[1:4]
    spec = json.load(open(spec_f))
    spec["motion"] = "pro"
    spec["beats"] = beats_from_words(spec.get("words", []))
    spec["env"], spec["env_fps"] = envelope(wav), 30
    json.dump(spec, open(out, "w"), ensure_ascii=False)
    print(f"{out} : {len(spec['beats'])} mots, {len(spec['env'])} échantillons de voix")
