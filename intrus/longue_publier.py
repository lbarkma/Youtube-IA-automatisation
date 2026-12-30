"""Odd Hunt — rendre, vérifier et publier la LONGUE du jour : le type de quiz change chaque jour (intrus/formats).

Usage (GitHub Actions, workflow oddhunt-longue.yml) :
  python -m intrus.longue_publier --seed 1 --dry-run              # rendre + vérifier, sans publier
  python -m intrus.longue_publier --seed 1                        # publier tout de suite (public)
  python -m intrus.longue_publier --seed 1 --publish-at 2026-12-13T16:00:00Z   # programmée
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import re
import os
import subprocess
import time
import sys
from pathlib import Path

from intrus import doublons, formats, longue, rythme, themes_longue
from intrus.formats import commun
from intrus.quotidien import CHANNEL_ID, summary

HISTORY = Path(__file__).with_name("historique_longues.json")
TAGS = ["find the odd one out", "odd one out", "find the odd emoji out", "emoji quiz", "spot the odd one out",
        "easy medium hard impossible", "find the difference", "spot the difference",
        "eye test", "brain test", "puzzle", "quiz", "odd hunt", "shell game", "memory game"]
# 14/12 Bryan : une longue PAR JOUR, nouvelle édition (thème) à chaque fois (--auto, cron du workflow).
PUBLISH_PARIS_HOUR, PUBLISH_PARIS_MIN = 19, 30  # 17/12 : sortie 19h30 Paris (Animals, sortie le soir, démarre mieux)


def edition(seed: int) -> tuple[str, str]:
    if formats.module(seed):
        return formats.nom_de(seed), ""
    th = themes_longue.for_seed(seed)
    r = themes_longue.round_of(seed)
    return th["name"] + (f" #{r}" if r > 1 else ""), th["icon"]


def paris_now() -> dt.datetime:
    from zoneinfo import ZoneInfo
    return dt.datetime.now(ZoneInfo("Europe/Paris"))


def auto_slot(hist: dict) -> tuple[int | None, str]:
    """Graine suivante et heure de sortie du jour (19h30 Paris ; trop tard → 1 h 05 la nuit suivante, jamais dans les 4 h après un Short)."""
    now = paris_now()
    today = now.date().isoformat()
    if any(v.get("day", v.get("date")) == today for v in hist["videos"]):
        return None, ""
    seed = max((v["seed"] for v in hist["videos"]), default=0) + 1
    at = now.replace(hour=PUBLISH_PARIS_HOUR, minute=PUBLISH_PARIS_MIN, second=0, microsecond=0)
    if at - now < dt.timedelta(minutes=45):
        # 19/12 : un Short bloque si une autre vidéo sort dans les ~4 h après lui (Shorts à 12 h et 21 h Paris).
        # Trop tard pour 19h30 → jamais entre 12 h et 19h30 ni dans les 4 h après 21 h : sortie à 1 h 05 la nuit suivante.
        night = (now + dt.timedelta(days=1)).replace(hour=1, minute=5, second=0, microsecond=0)
        if now.hour < 1:
            night = now.replace(hour=1, minute=5, second=0, microsecond=0)
        if now.hour < 1 or now.hour >= 19:
            return seed, night.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        return seed, ""
    return seed, at.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fmt(t: float) -> str:
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


# 22/12 : une description différente d'une longue à l'autre (les 9 premières avaient toutes le texte n° 0)
DESCS = [
    "Can you find the odd one out? {icon} In every grid, ONE emoji is different. Spot it before the timer runs out!\n"
    "{n} {theme} levels from Easy to Impossible, with mini-games in between: shell game, memory, "
    "correct shadow, find the pair, spot 3 differences, guess the zoomed emoji and count the emojis.\n\n"
    "Count your points and tell us your score out of {n} in the comments! 👇\n\n{chaps}\n\n"
    "Subscribe to Odd Hunt for a new puzzle every day.\n\n#findtheoddoneout #emojiquiz #oddoneout #quiz #puzzle",
    "{icon} One of these is not like the others... This time the hidden objects are {names} and more.\n"
    "Every picture gets smaller, every difference gets harder to see. Pause if you must, but the clock keeps going!\n\n"
    "{chaps}\n\nWhich level beat you? Write it below 👇\n\n#oddoneout #emojichallenge #findthedifference #braintest",
    "Sharp eyes only {icon} {n} rounds with {names}.\n\n"
    "How to play: scan the grid, point at the one that does not match, then check your answer. One point per find. "
    "Between rounds you get a short bonus game to rest your eyes.\n\n{chaps}\n\n"
    "Play it with your family and compare your totals!\n\n#findtheoddoneout #familyquiz #eyetest #emojiquiz",
    "Is your brain faster than the timer? {icon} We hid {n} intruders among {names}.\n"
    "The first ones are a warm-up. The last ones are a tiny tilt, a slightly wrong colour or a flipped picture.\n\n"
    "{chaps}\n\nMore than 25 correct answers? You are officially an eagle 🦅 Tell us in the comments.\n\n"
    "#puzzle #oddoneout #visualpuzzle #concentration",
    "Welcome to the {theme} round of Odd Hunt {icon} On screen today: {names}.\n\n"
    "✔ {n} grids to search\n✔ 4 difficulty steps\n✔ bonus games: cups, memory, shadows, pairs and counting\n\n"
    "{chaps}\n\nNew video tomorrow, with a completely different theme.\n\n#oddhunt #findtheoddoneout #quiztime #spotthedifference",
    "Look closely at {names}: in each grid, exactly one is wrong {icon}\n\n"
    "Train your attention for ten minutes. Kids usually win the first half, but almost nobody clears the final part "
    "without a mistake. Will you?\n\n{chaps}\n\nShare this with someone who says they notice everything 👀\n\n"
    "#eyetest #emojipuzzle #oddoneout #attention",
    "Ten minutes, {n} questions, zero second chances {icon}\n"
    "Find what does not belong among {names}. Keep track of your points on your fingers or on paper, and be honest!\n\n"
    "{chaps}\n\nWhich theme should come back next? Tell us in the comments.\n\n"
    "#findtheoddoneout #braingames #quiz #puzzlevideo",
]


TAGS_CHIFFRES = ["find the odd one out", "odd one out", "numbers and letters", "find the odd number", "find the odd letter",
                 "spot the odd one out", "easy medium hard impossible", "eye test", "brain test", "observation test", "math quiz",
                 "puzzle", "quiz", "odd hunt"]
DESCS_CHIFFRES = [
    "{icon} One number or letter is hiding in every grid. It starts with {names}, and it ends with codes that look exactly the same.\n\n"
    "{n} levels, plus quick breaks: mental math, number sequences, the missing number and a cup game.\n\n{chaps}\n\n"
    "How many did you find out of {n}? Tell us below 👇\n\n#findtheoddoneout #numbers #letters #eyetest",
    "Test your eyes with {names} {icon}\n\nOne character is wrong in each picture: swapped, flipped or replaced by its lookalike. "
    "Score 1 point each time you beat the clock.\n\n{chaps}\n\nBelow 12: warm up again. Above 28: your eyes are razor sharp.\n\n"
    "#oddoneout #observationtest #brainteaser #quiz",
    "Think you can read fast? {icon} Tonight's lookalikes: {names}.\nThe last nine grids only use codes of 3 or 4 characters, "
    "so take a deep breath before you start them.\n\n{chaps}\n\nPlay against a friend: first to point at the screen wins the round.\n\n"
    "#numbersandletters #puzzle #focus #oddoneout",
    "{icon} From single digits to tricky codes: {n} grids, one mistake in each of them.\nWatch out for {names}.\n\n"
    "Bonus rounds: solve the sum, continue the sequence, find what is missing.\n\n{chaps}\n\n"
    "Which one took you the longest? Write the level number in the comments.\n\n#eyetest #mathquiz #findtheoddoneout #braintraining",
]


def used_names(hist: dict | None, seed: int) -> set[str]:
    """Objets déjà cités dans le titre d'une longue précédente (21/12 : « Deer » du 16/12 repris le 21/12)."""
    out = set()
    for v in (hist or {}).get("videos", []):
        if v["seed"] < seed:
            m = re.search(r"[^\x00-\x7f]+\s*(.+?) & More", v.get("title", ""))
            if m:
                out.update(w.strip() for w in m.group(1).split(","))
    return out


def metadata(seed: int, segs, hist: dict | None = None) -> tuple[str, str]:
    mod = formats.module(seed)
    if mod:  # 27/12 : chaque type de quiz a son propre moule de titre et ses descriptions
        return mod.metadata(seed, segs, "\n".join(f"{fmt(t)} {c}" for t, c in commun.chapitres(segs)))
    ed, icon = edition(seed)
    n = max(s.data["n"] for s in segs if s.kind == "level")
    # 17/12 : le titre « défi » (« Can You Reach Level N? », 15-16/12) a coupé les longues des suggestions (96 % des vues) :
    # Christmas #2 162 vues/25 h contre 881 pour Christmas. Les gagnants (Alien Quiz 50 k, 926 k) s'appellent tous
    # « Find the ODD One Out - Christmas Edition 🎄 <3-4 objets> & More | 50 Levels » → on reprend EXACTEMENT ce moule.
    name = themes_longue.for_seed(seed)["name"]
    stars = []
    for sg in segs:
        if sg.kind == "level":
            w = longue.ename(sg.data["normal"]).title()
            if w not in stars:
                stars.append(w)
    used = used_names(hist, seed) | {longue.ename(e).title() for e in themes_longue.for_seed(seed).get("hors_titre", ())}
    glyphes = bool(themes_longue.for_seed(seed).get("glyphes"))
    if glyphes:  # « 6 or 9, B or 8 » : de vraies paires de la vidéo, les sosies d'abord
        stars = [f"{longue.ename(d['normal'])} or {longue.ename(d['odd'])}" for d in (s.data for s in segs if s.kind == "level")
                 if d["normal"] != d["odd"] and d["diff"] in ("MEDIUM", "HARD") and len(longue.ename(d["odd"])) < 3]
    fresh = [w for w in stars if w not in used]
    if seed < longue.NEUF:
        fresh = fresh[:12]
    rng = random.Random(seed)
    title = ""
    for k in (2, 2, 2, 1, 1) if glyphes else (3, 3, 3, 3, 3, 3, 2, 2, 2, 2, 1, 1):  # jamais d'objet déjà cité ; 2 ou 1 objets si le titre dépasse 100 caractères
        courts = [w for w in fresh if len(w) < 8] if glyphes else fresh  # « 6 or 9 » plutôt que « 82 or 62 » tant qu'il en reste
        pick = rng.sample(fresh, min(k, len(fresh))) if len(courts) == len(fresh) else rng.sample(courts, min(k, len(courts)))
        pick += [w for w in fresh if w not in pick][:k - len(pick)]
        t = f"Find the ODD One Out - {name} Edition {icon} {', '.join(pick)} & More | {n} Levels"
        if pick and len(t) <= 100:
            title = t
            break
    if not title:
        title = f"Find the ODD One Out - {name} Edition {icon} #{themes_longue.round_of(seed)} | {n} Levels | Easy to Impossible"
    chaps = "\n".join(f"{fmt(t)} {c}" for t, c in longue.chapters(segs))
    names = ", ".join([w for w in stars if len(w) < 8][:5] if glyphes else [w.lower() for w in stars[:8]])
    modele = DESCS_CHIFFRES[(themes_longue.round_of(seed) - 1) % len(DESCS_CHIFFRES)] if glyphes else DESCS[
        0 if seed < longue.NEUF else 1 + seed % (len(DESCS) - 1)]
    desc = modele.format(
        icon=icon, n=n, theme=name.lower(), names=names, chaps=chaps)
    return title[:100], desc


def check(path: Path, expected: float) -> list[str]:
    pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
                         "-of", "json", str(path)], capture_output=True, text=True, check=True)
    info = json.loads(pr.stdout)
    probs = []
    dur = float(info["format"]["duration"])
    if abs(dur - expected) > 3 or dur < 8 * 60:
        probs.append(f"durée {dur:.0f} s (attendu {expected:.0f} s)")
    v = [s for s in info["streams"] if s["codec_type"] == "video"]
    if not v or (v[0]["width"], v[0]["height"]) != (1920, 1080):
        probs.append("pas en 1920x1080")
    if not any(s["codec_type"] == "audio" for s in info["streams"]):
        probs.append("pas de son")
    vol = subprocess.run(["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    mean = next((float(l.split("mean_volume:")[1].split()[0]) for l in vol.splitlines() if "mean_volume" in l), -99)
    if not -30 <= mean <= -8:
        probs.append(f"volume moyen {mean} dB anormal")
    return probs


def yt_client():
    os.environ["YOUTUBE_REFRESH_TOKEN"] = os.environ.get("INTRUS_YOUTUBE_REFRESH_TOKEN", "")
    from etsi.youtube import _client
    return _client()


def longues_en_ligne(yt) -> list[dict]:
    """Longues présentes sur la chaîne (programmées comprises), parmi les 30 derniers envois."""
    items = yt.playlistItems().list(part="contentDetails", playlistId="UU" + CHANNEL_ID[2:], maxResults=30).execute().get("items", [])
    ids = [i["contentDetails"]["videoId"] for i in items]
    if not ids:
        return []
    out = []
    for v in yt.videos().list(part="snippet,status,contentDetails", id=",".join(ids)).execute().get("items", []):
        m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", v["contentDetails"].get("duration", ""))
        dur = sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
        # un Short dure au plus 3 min ; durée encore inconnue (envoi en cours) → on reconnaît la longue à ses chapitres
        est_longue = dur > 480 or (not dur and re.search(r"^0:00 ", v["snippet"].get("description", ""), re.M))
        if est_longue and v["status"].get("uploadStatus") not in ("failed", "rejected", "deleted"):
            out.append({"id": v["id"], "title": v["snippet"]["title"], "at": v["snippet"]["publishedAt"],
                        "publish_at": v["status"].get("publishAt", ""), "duration": dur})
    return sorted(out, key=lambda v: v["at"])


def meme_edition(seed: int, titre: str, hist: dict) -> bool:
    """Ce titre, lu sur la chaîne, est-il celui de la graine `seed` ?"""
    if formats.module(seed):
        return metadata(seed, construire(seed), hist)[0] == titre
    m = re.search(r" - (.+?) Edition", titre)
    return bool(m) and m[1] == themes_longue.for_seed(seed)["name"]


def construire(seed: int, salt: int = 0):
    mod = formats.module(seed)
    return mod.build(seed, salt=salt) if mod else longue.build(seed, salt=salt)


def rattraper(hist: dict, online: list[dict], out: Path) -> list[str]:
    """22/12 : longue envoyée mais absente de l'historique (enregistrement raté) → on l'ajoute, sinon le passage suivant
    referait la même graine, donc exactement la même vidéo. Lève une erreur si on ne sait pas quelle graine c'était."""
    from zoneinfo import ZoneInfo
    connus, ajoutees = {v.get("video_id") for v in hist["videos"]}, []
    for v in online:
        if v["id"] in connus:
            continue
        seed = max((x["seed"] for x in hist["videos"]), default=0) + 1
        if not meme_edition(seed, v["title"], hist):
            raise SystemExit(f"⛔ {v['id']} « {v['title']} » est sur la chaîne mais pas dans l'historique : rien n'est publié, "
                             "à ajouter à la main dans intrus/historique_longues.json")
        png, salt_mini = doublons.miniature(out / f"miniature_{seed}.png", seed)
        fiches = []
        for salt in range(25):
            segs = construire(seed, salt)
            title, desc = metadata(seed, segs, hist)
            fiches.append(doublons.fiche(seed, segs, title, desc, png, salt, salt_mini))
            if title == v["title"]:
                break
        doublons.enregistrer(fiches[-1] if fiches[-1]["titre"] == v["title"] else {**fiches[0], "titre": v["title"]})
        at = dt.datetime.fromisoformat(v["at"].replace("Z", "+00:00")).astimezone(ZoneInfo("Europe/Paris"))
        hist["videos"].append({"seed": seed, "video_id": v["id"], "title": v["title"], "date": at.date().isoformat(),
                               "publish_at": v["publish_at"], "duration": v["duration"], "day": at.date().isoformat(),
                               "edition": edition(seed)[0]})
        ajoutees.append(v["id"])
    return ajoutees


def upload(path: Path, thumb: Path, title: str, desc: str, publish_at: str | None) -> str:
    os.environ["YOUTUBE_REFRESH_TOKEN"] = os.environ.get("INTRUS_YOUTUBE_REFRESH_TOKEN", "")
    from googleapiclient.http import MediaFileUpload
    from etsi.youtube import _client
    yt = _client()
    chans = [c["id"] for c in yt.channels().list(part="id", mine=True).execute().get("items", [])]
    if CHANNEL_ID not in chans:
        raise RuntimeError(f"le jeton n'est pas celui d'Odd Hunt ({chans})")
    status = {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False, "embeddable": True}
    if publish_at:
        status.update(privacyStatus="private", publishAt=publish_at)
    body = {"snippet": {"title": title, "description": desc, "tags": TAGS, "categoryId": "24",
                        "defaultLanguage": "en", "defaultAudioLanguage": "en"}, "status": status}
    media = MediaFileUpload(str(path), mimetype="video/mp4", chunksize=16 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media, notifySubscribers=True)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    try:
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb), mimetype="image/jpeg")).execute()
        summary("🖼️ Miniature envoyée")
    except Exception as e:  # chaîne non vérifiée : la miniature perso est refusée
        summary(f"⚠️ Miniature refusée par YouTube : {e}")
    return vid


def wait_processed(vid: str, minutes: int = 15) -> str:
    """Attend la fin du traitement YouTube ; échoue si la vidéo est refusée (ex. trop longue)."""
    yt = yt_client()
    st = "?"
    for _ in range(minutes * 4):
        it = yt.videos().list(part="status,processingDetails", id=vid).execute().get("items", [])
        if not it:
            st = "introuvable"
        else:
            u = it[0]["status"].get("uploadStatus")
            st = f"{u} {it[0]['status'].get('failureReason') or it[0]['status'].get('rejectionReason') or ''}".strip()
            if u in ("processed", "failed", "rejected", "deleted"):
                break
        time.sleep(15)
    if st.split()[0] in ("failed", "rejected", "deleted", "introuvable"):
        raise SystemExit(f"❌ YouTube a refusé la vidéo : {st}")
    return st


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--publish-at", default="")
    ap.add_argument("--out", type=Path, default=Path("out/longue"))
    ap.add_argument("--auto", action="store_true", help="longue du jour : graine suivante, sortie 16 h Paris")
    ap.add_argument("--retitle", action="store_true", help="remet titre, description et miniature des longues publiées")
    ap.add_argument("--replace", default="", help="id d'une mise en ligne ratée à supprimer puis refaire")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    hist = json.loads(HISTORY.read_text()) if HISTORY.exists() else {"videos": []}
    if a.retitle:
        from googleapiclient.http import MediaFileUpload
        yt = yt_client()
        for v in hist["videos"]:
            if formats.module(v["seed"]) or v["seed"] < 3 or (a.seed >= 3 and v["seed"] != a.seed):
                continue  # Winter et Christmas ont déjà l'ancien titre qui marche
            f = next((f for f in doublons.charger() if f["seed"] == v["seed"]), {})
            segs = longue.build(v["seed"], salt=f.get("salt", 0))
            title, desc = metadata(v["seed"], segs, hist)
            it = yt.videos().list(part="snippet", id=v["video_id"]).execute()["items"][0]
            sn = it["snippet"]
            sn.update(title=title, description=desc)
            yt.videos().update(part="snippet", body={"id": v["video_id"], "snippet": sn}).execute()
            png = longue.thumbnail(a.out / f"miniature_{v['seed']}.png", v["seed"], salt=f.get("salt_mini", 0))
            jpg = png.with_suffix(".jpg")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(png), "-q:v", "2", str(jpg)], check=True)
            yt.thumbnails().set(videoId=v["video_id"], media_body=MediaFileUpload(str(jpg), mimetype="image/jpeg")).execute()
            v["title"] = title
            summary(f"✏️ {v['video_id']} → {title}")
        HISTORY.write_text(json.dumps(hist, indent=1, ensure_ascii=False) + "\n")
        return 0
    if a.dry_run and os.environ.get("INTRUS_YOUTUBE_REFRESH_TOKEN"):  # essai : on lit la chaîne sans rien modifier
        connus = {v.get("video_id") for v in hist["videos"]}
        online = longues_en_ligne(yt_client())
        summary(f"Chaîne relue : {len(online)} longues, hors historique : {[v['id'] for v in online if v['id'] not in connus] or 'aucune'}")
    if not a.dry_run and not a.replace:
        ajoutees = rattraper(hist, longues_en_ligne(yt_client()), a.out)
        if ajoutees:
            HISTORY.write_text(json.dumps(hist, indent=1, ensure_ascii=False) + "\n")
            summary("🔁 Retrouvée(s) sur la chaîne et ajoutée(s) à l'historique : " + ", ".join(ajoutees))
    if a.auto:
        seed, at = auto_slot(hist)
        if seed is None:
            summary("Longue du jour déjà publiée : rien à faire.")
            return 0
        now = dt.datetime.now(dt.timezone.utc)
        if not a.dry_run and (why := rythme.blocked("longue", now, yt_client(), CHANNEL_ID)):
            summary(why)
            return 0
        a.seed, a.publish_at = seed, at
    if a.replace and not a.dry_run:
        hist["videos"] = [v for v in hist["videos"] if v.get("video_id") != a.replace]
    if not a.dry_run and any(v["seed"] == a.seed for v in hist["videos"]):
        summary(f"Longue graine {a.seed} déjà publiée : rien à faire.")
        return 0
    mod = formats.module(a.seed)
    if mod:
        TAGS[:] = mod.TAGS
    else:
        if themes_longue.for_seed(a.seed).get("glyphes"):
            TAGS[:] = TAGS_CHIFFRES
        TAGS.append(f"{themes_longue.for_seed(a.seed)['name'].lower()} quiz")
    png, salt_mini = doublons.miniature(a.out / f"miniature_{a.seed}.png", a.seed)
    # 22/12 : contrôle anti-doublon AVANT le rendu ; on retire au sort jusqu'à 25 fois, sinon on ne publie pas
    for salt in range(25):
        segs = construire(a.seed, salt)
        title, desc = metadata(a.seed, segs, hist)
        fiche = doublons.fiche(a.seed, segs, title, desc, png, salt, salt_mini)
        probs = doublons.problemes(fiche)
        if not probs:
            break
    if probs:
        summary("⛔ Doublon : longue NON publiée.\n\n- " + "\n- ".join(probs))
        return 1
    summary("✅ Anti-doublon : " + doublons.resume(fiche))
    total = segs[-1].t0 + segs[-1].dur
    video = a.out / f"longue_{a.seed}.mp4"
    (mod or longue).produce(segs, video, a.seed)
    thumb = png.with_suffix(".jpg")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(png), "-q:v", "2", str(thumb)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-vf", "fps=1/25,scale=320:-1,tile=8x6",
                    "-frames:v", "1", str(a.out / f"planche_{a.seed}.jpg")], check=False)
    summary(f"## Longue Odd Hunt (graine {a.seed}) : {fmt(total)}\n\nTitre : {title}\n\n```\n{desc}\n```")
    probs = check(video, total)
    if probs:
        summary("❌ Vérification échouée : " + " ; ".join(probs))
        return 1
    summary("✅ Vérifications OK (durée, 1920x1080, son)")
    if a.dry_run:
        return 0
    if a.replace:
        yt = yt_client()
        try:
            yt.videos().delete(id=a.replace).execute()
            summary(f"🗑️ Ancienne mise en ligne {a.replace} supprimée")
        except Exception as e:  # déjà supprimée
            summary(f"Suppression de {a.replace} impossible : {e}")
    vid = upload(video, thumb, title, desc, a.publish_at or None)
    etat = wait_processed(vid)
    summary(f"État YouTube après traitement : {etat}")
    summary(f"🚀 Envoyée : https://youtu.be/{vid}" + (f" (sortie {a.publish_at})" if a.publish_at else ""))
    hist["videos"].append({"seed": a.seed, "video_id": vid, "title": title, "date": dt.date.today().isoformat(),
                           "publish_at": a.publish_at, "duration": round(total),
                           "day": paris_now().date().isoformat(), "edition": edition(a.seed)[0]})
    HISTORY.write_text(json.dumps(hist, indent=1, ensure_ascii=False) + "\n")
    doublons.enregistrer(fiche)
    return 0


if __name__ == "__main__":
    sys.exit(main())
