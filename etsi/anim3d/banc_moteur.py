"""Banc d'essai du moteur 3D (15/12, Bryan : « si tu mets des règles qui vont pour tout et que tu anticipes tous les problèmes,
tu montes un moteur vraiment clean, sans avoir besoin de faire un rendu, le regarder, voir le défaut, le corriger… »).

Sans voix ni vidéo : chaque DÉCOR × chaque EMPLACEMENT × chaque CADRAGE (moyen, gros plan, large, par-dessus l'épaule)
+ chaque OBJET QUI JOUE (casserole qui brûle, crêpe qui saute, verre renversé, bouteille versée) + objets montrés
(tasse, livre, téléphone, bague), mis en scène par le VRAI chemin (mise_en_scene.Stage : cam_for, act_insert, obj_insert).
Le moteur signale lui-même ses défauts (lignes « DEFAUT » de director.js : objet sans surface, insert bouché,
sujet hors cadre / caché / trop serré, perso coincé dans un meuble) ; on garde aussi une planche par décor pour l'œil.

  python3 etsi/anim3d/banc_moteur.py [--sets kitchen_real,crepe_real] [--out /tmp/banc] [--width 320] [--jobs 3]

À lancer après TOUTE modification de director.js / mise_en_scene.py / d'un décor, et avant tout rendu : 0 DEFAUT attendu.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mise_en_scene as ms  # noqa: E402

ACTS = ("burn", "flip", "spill", "pour")
OBJS = ("cup", "book", "phone", "ring")


def plans_du_decor(key: str, t0: float, max_slots: int = 8):
    """Plans de test d'un décor, par le vrai chemin de mise en scène. Renvoie (plans, étiquettes)."""
    G = ms.SETS[key]
    slots = list(G["slots"].items())[:max_slots]
    shots, labels, t = [], [], t0

    def other_of(name, xz):
        rest = [(ms._d(xz, p), n) for n, p in G["slots"].items() if n != name]
        return min(rest)[1] if rest else None

    for k, (name, xz) in enumerate(slots):
        oth = other_of(name, xz)
        cast = {"hero": name, **({"girl": oth} if oth else {})}
        st = ms.Stage({"set": key, "cast": cast}, seed=7 + k)
        st.spec = {"film": True, "real": True}
        seated = st.seated.get("hero")
        act = "fidget" if seated else "talk"
        fr_list = ["medium", "closeup", "wide"] + (["over_shoulder"] if oth and k < 3 else [])
        for fr in fr_list:
            st.add(t, t + 1, fr, [st.char("hero", act, "neutral", **({} if seated or not oth else {"face_to": "girl"}))], focus=0, camera="static")
            labels.append((t, key, f"perso {'assis' if seated else 'debout'}@{name} {fr}")); t += 1
        if k < 3:
            for a in ACTS:
                st.act_insert(t, t + 1, "hero", {"act": a})
                labels.append((t, key, f"act_{a}@{name}")); t += 1
        if k < 2:
            for o in OBJS:
                st.obj_insert(t, t + 1, "hero", o)
                labels.append((t, key, f"{o}@{name}{' (tendu)' if not seated else ''}")); t += 1
        for s in st.shots:
            s["continuity"] = False
            s["camera"] = "static" if s.get("camera") in (None, "auto") else s["camera"]
        shots += st.shots
    return shots, labels, t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sets", default="")
    ap.add_argument("--out", default="/tmp/banc")
    ap.add_argument("--width", default="320")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--max-slots", type=int, default=8)
    a = ap.parse_args()
    keys = [k for k in (a.sets.split(",") if a.sets else ms.SETS.keys()) if k]
    os.makedirs(a.out, exist_ok=True)
    shots, labels, t, per = [], [], 0.0, []
    for key in keys:
        s, l, t2 = plans_du_decor(key, t, a.max_slots)
        shots += s; labels += l; per.append((key, s, l)); t = t2
    base = {"W": 1920, "H": 1080, "engine": "3d", "look": "toi", "real": True, "film": True, "captions": False, "hide_title": True, "lang": "fr"}
    json.dump({**base, "shots": sorted(shots, key=lambda x: x["start"]), "duration": t}, open(os.path.join(a.out, "spec.json"), "w"))
    json.dump(labels, open(os.path.join(a.out, "labels.json"), "w"))
    img = os.path.join(a.out, "img")
    os.makedirs(os.path.join(a.out, "specs"), exist_ok=True)

    def run(item):   # UN navigateur par décor (tous les décors dans un même navigateur = mémoire saturée)
        key, s, l = item
        if not l:
            return ""
        sp = os.path.join(a.out, "specs", key + ".json")
        json.dump({**base, "shots": sorted(s, key=lambda x: x["start"]), "duration": max(x["end"] for x in s)}, open(sp, "w"))
        r = subprocess.run(["node", os.path.join(HERE, "preview3d.js"), sp, img, ",".join(str(round(x[0] + 0.5, 2)) for x in l), a.width],
                           capture_output=True, text=True, cwd=HERE)
        return r.stdout + r.stderr

    print(f"{len(labels)} plans, {len(keys)} décors, {a.jobs} navigateurs…", flush=True)
    with ThreadPoolExecutor(a.jobs) as ex:
        logs = list(ex.map(run, per))
    defauts = {}
    for line in "\n".join(logs).splitlines():
        m = re.search(r"DEFAUT (\S+) (.*)", line)
        if m:
            defauts.setdefault(round(float(m.group(1)), 2), set()).add(m.group(2).strip())
        elif "ERREUR" in line or "Error" in line:
            defauts.setdefault(-1, set()).add(line.strip()[:200])
    rep = []
    for t0, key, lab in labels:
        if round(t0, 2) in defauts:
            rep.append(f"- {key} | {lab} (t={t0}) : " + " ; ".join(sorted(defauts[round(t0, 2)])))
    if -1 in defauts:
        rep += ["- ERREUR : " + e for e in sorted(defauts[-1])]
    open(os.path.join(a.out, "rapport.md"), "w").write(f"# Banc moteur : {len(rep)} défaut(s) sur {len(labels)} plans\n\n" + "\n".join(rep) + "\n")
    try:
        from PIL import Image, ImageDraw
        by = {}
        for t0, key, lab in labels:
            by.setdefault(key, []).append((t0, lab))
        os.makedirs(os.path.join(a.out, "planches"), exist_ok=True)
        for key, items in by.items():
            ims = [(Image.open(os.path.join(img, f"t{round(t0 + 0.5, 2)}.png")).convert("RGB"), lab, round(t0, 2) in defauts) for t0, lab in items
                   if os.path.exists(os.path.join(img, f"t{round(t0 + 0.5, 2)}.png"))]
            if not ims:
                continue
            W, H = ims[0][0].size; cols = 6; rows = math.ceil(len(ims) / cols)
            sh = Image.new("RGB", (cols * W, rows * H)); dr = ImageDraw.Draw(sh)
            for i, (im, lab, bad) in enumerate(ims):
                x, y = (i % cols) * W, (i // cols) * H; sh.paste(im, (x, y))
                dr.rectangle([x, y, x + W - 1, y + 13], fill="black"); dr.text((x + 2, y + 1), lab, fill="red" if bad else "yellow")
                if bad:
                    dr.rectangle([x, y, x + W - 1, y + H - 1], outline="red", width=3)
            sh.save(os.path.join(a.out, "planches", f"{key}.png"))
    except ImportError:
        pass
    print(open(os.path.join(a.out, "rapport.md")).read())


if __name__ == "__main__":
    main()
