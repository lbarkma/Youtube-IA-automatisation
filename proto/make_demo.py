"""Démo « animation 2D par code » : voix ElevenLabs (avec horodatage des mots) + rendu de proto/scene.html."""
import base64, json, os, subprocess, sys
import requests

TEXT = ("Et si la Terre arrêtait de tourner ? Tu marches tranquille dans ta rue. Et d'un coup... tout s'arrête ! "
        "Sauf toi. Tu pars à mille kilomètres heure. Même ton chat te dépasse.")
VOICE = os.environ.get("DEMO_VOICE", "3Tp5mYhT9wrfnry9pzvV")  # Hugo
KEYS = {"terre", "tourner", "arrête", "mille", "kilomètres", "chat", "dépasse", "toi"}
OUT = "proto/out"
os.makedirs(OUT, exist_ok=True)

r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
                  headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}, timeout=120,
                  json={"text": TEXT, "model_id": "eleven_multilingual_v2",
                        "voice_settings": {"stability": 0.3, "similarity_boost": 0.8, "style": 0.55,
                                           "use_speaker_boost": True, "speed": 1.1}})
r.raise_for_status()
d = r.json()
open(f"{OUT}/voix.mp3", "wb").write(base64.b64decode(d["audio_base64"]))
al = d["alignment"]
words, cur, start = [], "", None
for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
    if ch.isspace():
        if cur: words.append([cur, start, last_e]); cur = ""
        continue
    if not cur: start = s
    cur += ch; last_e = e
if cur: words.append([cur, start, last_e])
# 1 ou 2 mots par sous-titre (les mots courts sont collés au suivant)
groups, i = [], 0
while i < len(words):
    w, s, e = words[i]
    if len(w.strip(".,!?")) <= 3 and i + 1 < len(words) and not w.endswith((".", "!", "?", ",")):
        w2, _, e = words[i + 1]; w = f"{w} {w2}"; i += 1
    groups.append({"w": w.replace("...", "…"), "s": s, "e": e,
                   "k": int(any(k in w.lower() for k in KEYS))})
    i += 1
for a, b in zip(groups, groups[1:]):
    a["e"] = b["s"]
json.dump(groups, open(f"{OUT}/words.json", "w"), ensure_ascii=False)
def find(word):
    return next(g["s"] for g in groups if word in g["w"].lower())
shots = {"s2": round(find("coup") - 0.35, 2), "s3": round(find("sauf") - 0.05, 2), "cat": round(find("même") - 0.1, 2)}
dur = groups[-1]["e"] + 0.6
print("mots :", groups); print("plans :", shots, "durée :", dur)
subprocess.run(["node", "proto/render.js", f"{dur:.2f}", f"{OUT}/words.json", f"{OUT}/demo_anime.mp4", f"{OUT}/voix.mp3"],
               check=True, env={**os.environ, "SHOTS": json.dumps(shots)})
