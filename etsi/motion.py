"""Mouvement « pro » du moteur 3D (09/12, modèle Ricks Clips, validé par Bryan : « tu feras les Shorts comme ça »).
Ajoute au SPEC : motion = 'pro', beats = [[début du mot (s), mot-clé 0/1], …], env = volume de la voix à 30 images/s (0-1).
Le moteur (director.js / chars2d.js) s'en sert pour la caméra toujours en mouvement, l'expression à chaque mot,
la bouche calée sur la voix et les gestes qui glissent d'une pose à l'autre."""
import subprocess

import numpy as np


def beats_from_words(words):
    """Débuts des mots, tirés des groupes de sous-titres (SPEC.words) au prorata des lettres."""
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


def envelope(audio, fps=30):
    """Volume de la voix (RMS normalisé au 95e centile), fps échantillons par seconde."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // fps
    n = len(a) // hop
    if n == 0:
        return []
    rms = np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(axis=1))
    loud = rms > 1e-4
    ref = float(np.percentile(rms[loud], 95)) if loud.any() else 1.0
    return [round(float(x), 3) for x in np.clip(rms / ref, 0, 1)]


def apply_pro(spec, voice_audio, fps=30):
    spec["motion"] = "pro"
    spec["beats"] = beats_from_words(spec.get("words", []))
    spec["env"], spec["env_fps"] = envelope(voice_audio, fps), fps
    return spec
