"""Test 17/12 : refaire 27 s de la longue « talent » (scène du piano à la gare, 2:57-3:24) en illustrations IA, plan par plan,
dans le style de la miniature piano (scripts/thumb_talent.py), puis animer certains plans en image→vidéo (Kling 4.0 Flash).

Étapes (fichier .github/test_methode_ia.json, {"stage": ...}) :
  solde   → affiche le solde Runware (gratuit)
  images  → 1 planche de persos puis 1 image par plan (références : miniature + planche), coût affiché par image
  videos  → anime les plans listés dans "animate" (5 s, Kling 4.0 Flash, ~0,47 $ le plan)
Sorties dans assets/test_ia/ (publiées dans la release rendus-3d avec le préfixe iatest_).
"""
from __future__ import annotations

import base64
import io
import json
import os
import time
import uuid
from pathlib import Path

import requests
from PIL import Image

API = "https://api.runware.ai/v1"
OUT = Path("assets/test_ia")
CFG = json.loads(Path(".github/test_methode_ia.json").read_text(encoding="utf-8"))
IMG_MODEL = CFG.get("image_model", "google:4@3")
VID_MODEL = CFG.get("video_model", "klingai:kling-video@4.0-flash")
W, H = CFG.get("size", [2752, 1536])
THUMB = "https://github.com/lbarkma/Youtube-IA-automatisation/releases/download/rendus-3d/talent_piano_google_0.png"

STYLE = ("Copy EXACTLY the art style of the reference images: same glossy cartoon illustration, thick dark outlines, very saturated "
         "colors, bright sunny lighting, rich detailed background, same characters with the same faces and clothes. "
         "Cinematic 16:9 film still, no text, no labels, no letters, no subtitles, no watermark")
CAST = ("Characters (keep them identical in every image): HERO = young adult student with a perfectly round plain WHITE head "
        "(no hair, no nose, simple expressive eyes and mouth), bright GREEN hoodie with white strings, blue jeans, white cartoon "
        "gloved hands, a silver ring on his right hand. GUS = grumpy old street pianist, brown flat cap, white hair, big grey "
        "mustache, big red nose, worn brown patched jacket. BASTIEN = the hero's best friend, young adult, curly black hair under a "
        "black baseball cap, ORANGE-YELLOW hoodie, blue jeans, always holding his smartphone. "
        "Place: a huge sunny old train station hall with a glass and iron roof, big round clocks, trains on the side, travelers "
        "with suitcases, a black upright piano in the middle of the hall")

SHEET = ("Character turnaround sheet on a plain light background, three characters standing side by side, full body, front view, "
         "neutral happy pose: left HERO, middle GUS, right BASTIEN. " + CAST.split(". Place:")[0])

SHOTS = {
    "s01": "Very wide establishing shot of the train station hall seen from high up, the big clock shows exactly 5 o'clock, "
           "crowds of travelers walking, golden afternoon sun rays through the glass roof, the small black upright piano in the "
           "middle with GUS playing it",
    "s02": "Medium shot of GUS sitting at the black upright piano, playing with both hands, proud and absorbed, travelers walking "
           "past behind him",
    "s03": "Close-up of GUS singing very loudly and off-key while playing, eyes shut, mouth wide open, crooked and broken music "
           "notes flying out of his mouth, a woman traveler behind him wincing and covering her ears",
    "s04": "Medium shot of the HERO standing next to the piano, smiling politely and holding out his right hand towards GUS "
           "(GUS seen from behind on the left edge), BASTIEN just behind the hero, curious, holding his phone",
    "s05": "Close-up of GUS turning his head, suspicious grumpy side-eye, one eyebrow raised, frowning mustache, his hand hesitating",
    "s06": "Extreme close-up of the handshake between the HERO's white gloved hand and GUS's old wrinkled hand, the silver ring on "
           "the hero's finger glowing bright gold with magic sparks and a light burst, piano keys blurred in the background",
    "s07": "Close-up of the HERO's two white gloved hands racing over the piano keys like a virtuoso, motion lines, golden music "
           "notes bursting out of the piano",
    "s08": "Medium shot of the HERO sitting at the piano, eyes closed, mouth wide open singing off-key with crooked music notes, "
           "exactly like GUS, while GUS stands behind him with eyes popping out and jaw dropped, sweat drops",
    "s09": "Close-up of BASTIEN alone in the frame, excited big grin, holding his smartphone up horizontally to film, the phone "
           "screen shows a red REC dot and the HERO playing the piano (on the screen the hero's white round head has his eyes and a "
           "smile). The HERO himself is NOT in the frame, only on the phone screen",
    "s10": "Shot of three travelers (a businessman, a student with a backpack, a grandmother with a suitcase) stopping dead in "
           "the station hall and turning towards the piano, amazed faces",
    "s11": "Wide shot of a big crowd of about forty travelers gathered in a circle around the piano where the HERO plays, many "
           "filming with phones, golden music notes in the air, BASTIEN filming in the front",
    "s12": "Shot of a train leaving the platform completely EMPTY, empty windows, a puzzled conductor on the platform scratching "
           "his head, a station sign reading LYON. Far in the background, small, a big crowd gathered around the black upright "
           "piano. The HERO, GUS and BASTIEN are NOT in this shot",
    "s13": "Medium shot of GUS standing with arms crossed, sulking, jealous and annoyed face, while behind him (slightly blurred) "
           "the HERO keeps playing the piano for the crowd",
}

MOTION = {  # mouvement demandé à l'image→vidéo
    "s01": "Slow cinematic camera push-in towards the piano, travelers walking, sun rays shimmering",
    "s03": "The old man sings loudly with his mouth moving, his head bobbing, the crooked notes float out, the woman covers her ears",
    "s06": "The two hands shake firmly, the ring glows brighter and pulses with golden sparks",
    "s07": "The gloved hands play the piano very fast, fingers moving on the keys, golden notes fly out",
    "s11": "The crowd claps and films, people sway, slow camera orbit around the piano",
    "s12": "The empty train slowly leaves the platform to the right, the conductor scratches his head",
}
MOTION_STYLE = (". Keep exactly the same cartoon illustration style, same characters and colors, smooth expressive cartoon "
                "animation, no realism, no text")


def post(tasks: list[dict], timeout: int = 300) -> dict:
    r = requests.post(API, json=tasks, timeout=timeout,
                      headers={"Authorization": f"Bearer {os.environ['RUNWARE_API_KEY']}", "Content-Type": "application/json"})
    data = r.json() if r.content else {}
    if r.status_code >= 400 or data.get("errors"):
        raise RuntimeError(f"{r.status_code} {json.dumps(data.get('errors') or r.text, ensure_ascii=False)[:800]}")
    return data


def solde() -> None:
    try:
        d = post([{"taskType": "accountManagement", "taskUUID": str(uuid.uuid4()), "operation": "getDetails"}], timeout=60)
        print("SOLDE", json.dumps(d.get("data"), ensure_ascii=False)[:1500])
    except Exception as exc:
        print("SOLDE illisible :", exc)


def data_uri(path: Path, max_side: int = 1600) -> str:
    im = Image.open(path).convert("RGB")
    im.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def gen_image(name: str, prompt: str, refs: list[str], report: list) -> Path | None:
    task = {"taskType": "imageInference", "taskUUID": str(uuid.uuid4()), "model": IMG_MODEL, "positivePrompt": prompt,
            "width": W, "height": H, "numberResults": 1, "outputType": "URL", "outputFormat": "PNG", "includeCost": True,
            "inputs": {"referenceImages": refs}}
    for attempt in range(2):
        try:
            item = post([task])["data"][0]
            out = OUT / f"{name}.png"
            out.write_bytes(requests.get(item["imageURL"], timeout=180).content)
            report.append(f"{name} OK coût={item.get('cost')}")
            print(report[-1])
            return out
        except Exception as exc:
            report.append(f"{name} essai {attempt + 1} ÉCHEC {exc}")
            print(report[-1])
            task["taskUUID"] = str(uuid.uuid4())
    return None


def images() -> None:
    report: list[str] = []
    thumb = OUT / "miniature.png"
    thumb.write_bytes(requests.get(THUMB, timeout=180).content)
    sheet = OUT / "planche_persos.png"
    if not sheet.exists():
        r = requests.get(THUMB.replace("talent_piano_google_0", "iatest_planche_persos"), timeout=180)
        if r.ok:
            sheet.write_bytes(r.content)
    if not sheet.exists():
        gen_image("planche_persos", f"{SHEET}. {STYLE.replace('Cinematic 16:9 film still, ', '')}", [data_uri(thumb)], report)
    refs = [data_uri(thumb)] + ([data_uri(sheet)] if sheet.exists() else [])
    only = CFG.get("only") or list(SHOTS)
    for name in only:
        gen_image(name, f"{SHOTS[name]}. {CAST}. {STYLE}", refs, report)
    (OUT / "rapport_images.txt").write_text("\n".join(report) + "\n", encoding="utf-8")


def upload(path: Path) -> str:
    return post([{"taskType": "imageUpload", "taskUUID": str(uuid.uuid4()), "image": data_uri(path, 2752)}])["data"][0]["imageUUID"]


def videos() -> None:
    report: list[str] = []
    jobs = {}
    for name in CFG.get("animate", list(MOTION)):
        img = OUT / f"{name}.png"
        if not img.exists():
            r = requests.get(f"https://github.com/lbarkma/Youtube-IA-automatisation/releases/download/rendus-3d/iatest_{name}.png",
                             timeout=180)
            r.raise_for_status()
            img.write_bytes(r.content)
        tid = str(uuid.uuid4())
        post([{"taskType": "videoInference", "taskUUID": tid, "model": VID_MODEL, "duration": 5,
               "positivePrompt": MOTION[name] + MOTION_STYLE, "deliveryMethod": "async", "outputType": "URL",
               "includeCost": True, "inputs": {"frameImages": [{"image": upload(img), "frame": "first"}]}}])
        jobs[tid] = name
        print("lancé", name)
    deadline = time.time() + 1500
    while jobs and time.time() < deadline:
        time.sleep(10)
        for tid, name in list(jobs.items()):
            for item in post([{"taskType": "getResponse", "taskUUID": tid}], timeout=60).get("data", []):
                if item.get("status") == "success" and item.get("videoURL"):
                    (OUT / f"{name}_anim.mp4").write_bytes(requests.get(item["videoURL"], timeout=300).content)
                    report.append(f"{name} vidéo OK coût={item.get('cost')}")
                    print(report[-1]); jobs.pop(tid, None)
                elif item.get("status") == "error":
                    report.append(f"{name} vidéo ÉCHEC {item}")
                    print(report[-1]); jobs.pop(tid, None)
    report += [f"{n} vidéo DÉLAI DÉPASSÉ" for n in jobs.values()]
    (OUT / "rapport_videos.txt").write_text("\n".join(report) + "\n", encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    solde()
    stage = CFG.get("stage", "solde")
    if stage == "images":
        images()
    elif stage == "videos":
        videos()
    solde()


if __name__ == "__main__":
    main()
