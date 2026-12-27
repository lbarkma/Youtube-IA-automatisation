"""Réécoute une bande voix réplique par réplique avec Whisper : ce qui est vraiment dit, et l'instant de chaque mot.

    python scripts/ecouter_voix.py voix.m4a minutage.json sortie.json [ancienne_ecoute.json]     (minutage.json du CI : [{t, who, text, dur}])

Affiche les répliques dont le texte entendu s'éloigne du script (balise de jeu lue à voix haute, mot avalé, nombre mal dit)."""
import difflib, json, os, re, subprocess, sys, unicodedata

import numpy as np
from faster_whisper import WhisperModel

SR = 16000
norme = lambda s: re.sub(r"[^a-z0-9 ]", " ", unicodedata.normalize("NFD", s.lower().replace("œ", "oe")).encode("ascii", "ignore").decode()).split()

if __name__ == "__main__":
    voix, minutage, sortie = sys.argv[1:4]
    # répliques déjà réécoutées (même texte, même durée) : reprises, instants décalés
    vieux = {(r["who"], r["brut"], r["dur"]): r for r in json.load(open(sys.argv[4])) if "brut" in r} if len(sys.argv) > 4 and os.path.exists(sys.argv[4]) else {}
    x = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", voix, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    modele = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
    res = []
    for i, l in enumerate(json.load(open(minutage))):
        r = vieux.get((l["who"], l["text"], l["dur"]))
        if r:
            d = float(l["t"]) - r["t"]
            res.append(dict(r, i=i, t=float(l["t"]), mots=[[w, round(a + d, 3), round(b + d, 3)] for w, a, b in r["mots"]]))
            continue
        t0, texte = float(l["t"]), re.sub(r"\[[^\]]*\]\s*", "", l["text"])
        bout = np.concatenate([np.zeros(SR // 4, np.float32), x[int(t0 * SR):int((t0 + l["dur"] + .05) * SR)], np.zeros(SR // 2, np.float32)])
        seg = list(modele.transcribe(bout, language="fr", beam_size=5, word_timestamps=True, condition_on_previous_text=False)[0])
        mots = [[w.word.strip(), round(w.start - .25 + t0, 3), round(w.end - .25 + t0, 3)] for s in seg for w in s.words or []]
        entendu = " ".join(m[0] for m in mots)
        score = round(difflib.SequenceMatcher(None, "".join(norme(texte)), "".join(norme(entendu))).ratio(), 2)
        res.append(dict(i=i, who=l["who"], texte=texte, entendu=entendu, score=score, mots=mots, brut=l["text"], t=t0, dur=l["dur"]))
        if score < .9:
            print(f"{i:3d} {l['who']:10s} {score:.2f}  SCRIPT {texte}\n{'':20s}ENTENDU {entendu}", flush=True)
    json.dump(res, open(sortie, "w"), ensure_ascii=False, indent=1)
    print(len(res), "répliques,", sum(r["score"] < .9 for r in res), "à vérifier")
