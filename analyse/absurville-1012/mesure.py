import json, os, re, subprocess, sys, glob
from faster_whisper import WhisperModel
from PIL import Image
FF = "ffmpeg"; FP = "ffprobe"
sel = json.load(open("selection.json", encoding="utf-8"))
items = [dict(x, fichier=glob.glob(f"videos/{x['id']}.*")[0], groupe="eux") for x in sel]
for n, d in (("abs05", "abs_05_dessins"), ("abs07", "abs_07_annees"), ("abs08", "abs_08_sablier")):
    m = json.load(open(f"../Roblox/Shorts/{d}/meta.json", encoding="utf-8"))
    items.append({"id": n, "chaine": "Absurville (nous)", "titre": m["titre"], "vues": None, "fichier": f"nous/{n}.mp4", "groupe": "nous"})
OUT = "sortie"; os.makedirs(OUT, exist_ok=True)
try: raise Exception()
except Exception: wm = WhisperModel("small", device="cpu", compute_type="int8")
def run(a): return subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace")
def planche(f, out, t0, t1, step, cols):
    tmp = os.path.join(OUT, "_tmp"); os.makedirs(tmp, exist_ok=True)
    for g in glob.glob(tmp + "/*"): os.remove(g)
    run([FF, "-v", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", f, "-vf", f"fps=1/{step},scale=240:-2", tmp + "/%04d.jpg"])
    ims = [Image.open(p) for p in sorted(glob.glob(tmp + "/*.jpg"))]
    if not ims: return
    w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
    sh = Image.new("RGB", (cols * w, rows * h))
    for i, im in enumerate(ims): sh.paste(im, ((i % cols) * w, (i // cols) * h))
    if sh.width > 1600: sh = sh.resize((1600, int(sh.height * 1600 / sh.width)))
    sh.save(out, quality=80)
res = []
for it in items:
    f = it["fichier"]; k = it["id"]
    dur = float(run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout.strip())
    sc = run([FF, "-i", f, "-vf", "select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-"]).stderr
    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", sc)]
    st = run([FF, "-i", f, "-vf", "fps=2,scale=270:-2,signalstats,metadata=print", "-an", "-f", "null", "-"]).stderr
    y = [float(x) for x in re.findall(r"YAVG=([\d.]+)", st)]; s = [float(x) for x in re.findall(r"SATAVG=([\d.]+)", st)]
    lo = run([FF, "-i", f, "-af", "ebur128", "-vn", "-f", "null", "-"]).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", lo); LRA = re.findall(r"LRA:\s+([\d.]+) LU", lo)
    import numpy as np
    pcm = subprocess.run([FF,"-v","error","-i",f,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
    aud = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    segs, info = wm.transcribe(aud, word_timestamps=True, vad_filter=False)
    words = [w for sg in segs for w in (sg.words or [])]
    txt = " ".join(w.word.strip() for w in words)
    open(os.path.join(OUT, f"{k}.txt"), "w", encoding="utf-8").write(
        f"{it['chaine']} | {it['titre']}\n\n" + "\n".join(f"[{w.start:6.2f}] {w.word.strip()}" for w in words))
    parl = sum(w.end - w.start for w in words)
    r = {"id": k, "groupe": it["groupe"], "chaine": it["chaine"], "titre": it["titre"], "vues": it.get("vues"), "date": it.get("date"),
         "duree_s": round(dur, 1), "coupes": len(cuts), "plans_par_min": round((len(cuts) + 1) / dur * 60, 1),
         "duree_moy_plan_s": round(dur / (len(cuts) + 1), 2),
         "luminosite_YAVG": round(sum(y) / len(y), 1), "saturation_SATAVG": round(sum(s) / len(s), 1),
         "lufs_integre": float(I[-1]) if I else None, "lra_lu": float(LRA[-1]) if LRA else None,
         "langue": info.language, "mots": len(words), "mots_par_s_video": round(len(words) / dur, 2),
         "debut_voix_s": round(words[0].start, 2) if words else None,
         "texte_10_premieres_s": " ".join(w.word.strip() for w in words if w.start < 10)}
    res.append(r); print(k, r["duree_s"], r["plans_par_min"], r["mots_par_s_video"], r["lufs_integre"], file=sys.stderr)
    planche(f, os.path.join(OUT, f"{k}_debut3s.jpg"), 0, 3, 0.25, 6)
    planche(f, os.path.join(OUT, f"{k}_entiere.jpg"), 0, dur, 2, 10)
json.dump(res, open(os.path.join(OUT, "mesures.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
