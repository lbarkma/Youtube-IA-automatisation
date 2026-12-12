"""RuleBall : production quotidienne automatique (3 Shorts par jour, un par format).

Créneau 0 = « Can it escape? » (simu.balle_chrono), 1 = « Every bounce = +1 ball »
(simu.multiplication), 2 = « Which color wins? » (simu.color_wars).

À chaque épisode : on choisit la règle la moins récemment utilisée du format (jamais la même que
l'épisode précédent du format), on cherche la graine qui donne la fin la plus serrée, on rend la
vidéo, on la vérifie automatiquement (durée, format, son, mouvement), puis on l'envoie en public
sur la chaîne RuleBall par l'API YouTube (contenu synthétique = Non, pas de miniature).
Tout est déterministe : `--dry-run` produit exactement la vidéo qui serait publiée.

Usage :
  python -m simu.ruleball --slot 1 --dry-run --out out/   # rend sans publier
  python -m simu.ruleball --slot auto                     # créneau selon l'heure UTC, puis publie
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import random
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

HISTORY = Path(__file__).with_name("ruleball_history.json")
RULEBALL_ID = "UCi-BVy11hPCs3LP7rciG7wQ"
FORMATS = ["escape", "multiply", "colors"]
# 03/12 : les 3 formats 2D plafonnent à ~1 200 vues. Nouveau format « 0 vs 100 Soft » (simu.softbody, 3D
# Blender) sur 2 créneaux par jour : 12 h et 20 h à Paris. Le créneau 1 (17 h) n'est plus publié.
SLOT_HOURS_UTC = {9: 0, 12: 1, 16: 2, 19: 3}  # 10 h, 13 h, 17 h, 20 h à Paris (heure d'hiver) : 4 quiz/jour
SLOT_WINDOW_H = 3  # un créneau peut encore être publié jusqu'à 3 h après son heure, jamais avant

# catalogue des règles par format (clé -> paramètres)
RULES = {
    "escape": {
        "clock": {"mode": "clock"},
        "grow": {"mode": "grow"},
        "gap": {"mode": "gap"},
    },
    "multiply": {f"{c}-{p}": {"clone": c, "pressure": p}
                 for c in ("one", "two", "half") for p in ("gap", "gravity")},
    "colors": {f"{n}-{tw}": {"teams": n, "twist": tw}
               for n in (4, 3, 2) for tw in ("split", "underdog", "speed")},
}

# teinte du fond : change à chaque épisode pour que deux Shorts ne se ressemblent jamais
BG_PALETTE = [(0.07, 0.06, 0.13), (0.02, 0.10, 0.11), (0.12, 0.04, 0.07), (0.03, 0.09, 0.05),
              (0.03, 0.05, 0.14), (0.10, 0.04, 0.12), (0.11, 0.07, 0.02), (0.06, 0.06, 0.06)]

# titres : plusieurs formulations par format ; on n'en réutilise jamais une déjà publiée
TITLES = {
    "escape": {
        "clock": ["Can It Escape Before 0?", "Every Bounce Costs 1 Second... Can It Get Out?",
                  "{rings} Rings, One Clock: Will It Escape?", "Time Is Running Out... Escape Or Not?"],
        "grow": ["Can It Escape Before It's Too Big?", "It Grows Every Bounce... Can It Still Get Out?",
                 "Too Big To Escape? {rings} Rings Left", "Every Bounce = Bigger. Will It Get Stuck?"],
        "gap": ["Can It Escape Before The Gaps Close?", "The Exits Shrink Every Bounce... Escape Or Not?",
                "{rings} Rings And The Gaps Keep Closing", "Will The Doors Close Before It Escapes?"],
    },
    "multiply": ["Every Bounce Makes A New Ball... Can It Reach {target}?", "1 Bounce = 1 New Ball. {target} Before They Escape?",
                 "Can {target} Balls Fit In This Circle?", "They Multiply Every Bounce... Will They Hit {target}?",
                 "From 3 Balls To {target}? Every Bounce Clones", "Clone Or Escape: Race To {target} Balls"],
    "colors": ["Which Color Wins? {teams} Colors Battle", "{teams} Colors, 40 Seconds: Who Takes The Board?",
               "Pick A Color Before It Starts: {teams}-Way Battle", "{winner_hint}Color War: Who Paints The Most?",
               "Only One Color Can Win This Board", "{teams} Colors Fight For Every Tile"],
}

# format « mélodie » (01/12, choix de Bryan) : titres façon nostalgie/communauté, sans dévoiler l'air
MELODY_TITLES = {
    "christmas": ["Is It Too Early For This Song? 🎄", "Only Real Ones Know This Christmas Song 🎄",
                  "Every Bounce Plays A Note... Name The Song! 🎵", "Guess The Song Before It Ends 🎄",
                  "This Sound Means Christmas Is Coming ❄️", "Comment The Song Before The Last Note 🎵",
                  "POV: December 1st Hits Different 🎄", "Your Childhood Called... Name This Song 🎵"],
    "pop": ["Only Real Ones Know This Song 🎵", "Your Childhood Called... Name This Song 🎮",
            "If You Know This Song, You're Old 💀", "Every Bounce Plays A Note... Name The Song!",
            "REAL Gamers Know This Sound 🎮", "Comment The Song Before The Last Note 🎵",
            "This Melody Lives In Your Head Rent Free", "Name It In 3 Notes Or Less 🎵"],
    "any": ["Only Real Ones Know This Song 🎵", "Every Bounce Plays A Note... Name The Song!",
            "Guess The Song Before It Ends 🎵", "You've Heard This A Million Times... Name It",
            "Comment The Song Before The Last Note 🎵", "This Melody Lives In Your Head Rent Free"],
}

TAGS = ["satisfying", "simulation", "ball", "physics", "bouncing ball", "guess the song", "christmas song",
        "melody", "ruleball", "shorts"]
SOFT_TAGS = ["soft body", "soft body simulation", "3d simulation", "satisfying", "blender", "0 vs 100",
             "softness", "oddly satisfying", "asmr", "physics", "shorts"]

OBJ_NAMES = {"sphere": "Sphere", "cylinder": "Cylinder", "capsule": "Capsule"}
STAGE_NAMES = {"ring": "Rings", "plate": "Holes", "funnel": "Funnels", "pipe": "Pipes"}
SOFT_TITLES = [
    "0 vs 100 Soft {obj} Through {n} Tight {stage}",
    "How Soft Does It Need To Be? 0% vs 100% {obj}",
    "Which Softness Makes It To The Bottom? 🫠",
    "0% vs 100% Soft {obj}... Only The Softest Gets Through",
    "Soft {obj} vs {n} Shrinking {stage} | 0 vs 100",
    "Satisfying Squeeze: 0 to 100% Soft {obj}",
    "Can A Soft {obj} Squeeze Through? 0% vs 100%",
    "{n} Holes, 5 Softness Levels... Who Reaches The Bottom?",
    "Too Hard To Fit? 0 vs 100 Soft {obj} 🫠",
    "0 vs 100 Soft {obj} Falling Into {stage}",
]


def load_history() -> dict:
    if HISTORY.exists():
        return json.loads(HISTORY.read_text())
    return {"episodes": []}


def save_history(h: dict) -> None:
    HISTORY.write_text(json.dumps(h, indent=1, ensure_ascii=False) + "\n")


def due_slot(history: dict, now: dt.datetime) -> int | None:
    """Créneau à publier maintenant : son heure est passée de moins de SLOT_WINDOW_H heures et il n'a pas
    encore été publié aujourd'hui. Les crons GitHub arrivent parfois avec des heures de retard (ou pas du
    tout) : on ne se fie donc qu'à l'heure réelle, pas à l'horaire du cron qui a lancé le run."""
    today = now.date().isoformat()
    done = {e.get("slot") for e in history["episodes"] if e.get("date") == today}
    for hour, slot in sorted(SLOT_HOURS_UTC.items()):
        if hour <= now.hour < hour + SLOT_WINDOW_H and slot not in done:
            return slot
    return None


def pick_melody(history: dict, now: dt.datetime) -> str:
    """Air le moins récemment joué (Noël en décembre, sinon classique/traditionnel), jamais le même que la veille."""
    from simu.melodies import MELODIES
    season = "christmas" if now.month == 12 else "any"
    # airs de saison + airs connus (jeux, films) en alternance, comme ZenShapes
    keys = [k for k, m in MELODIES.items() if m["season"] in (season, "pop")] or list(MELODIES)
    used = [e.get("melody") for e in history["episodes"] if e.get("melody")]

    def last_use(k):
        return max((i for i, u in enumerate(used) if u == k), default=-1)

    last_season = MELODIES[used[-1]]["season"] if used and used[-1] in MELODIES else None
    # alterne air de saison / air connu, puis le moins récemment joué
    return sorted(keys, key=lambda k: (MELODIES[k]["season"] == last_season, last_use(k), keys.index(k)))[0]


def pick_rule(fmt: str, history: dict) -> str:
    keys = list(RULES[fmt])
    used = [e["rule"] for e in history["episodes"] if e["format"] == fmt]
    last = used[-1] if used else None

    def last_use(k):
        return max((i for i, u in enumerate(used) if u == k), default=-1)

    order = sorted(keys, key=lambda k: (last_use(k), keys.index(k)))
    return next(k for k in order if k != last) if len(keys) > 1 else keys[0]


def produce(fmt: str, rule_key: str, episode: int, out: Path, melody: str | None = None) -> dict:
    """Cherche la meilleure graine et rend la vidéo. Renvoie les infos pour le titre."""
    params = RULES[fmt][rule_key]
    bg = BG_PALETTE[episode % len(BG_PALETTE)]
    import simu.balle_chrono, simu.multiplication, simu.color_wars
    for mod in (simu.balle_chrono, simu.multiplication, simu.color_wars):
        mod.BG = bg
        mod.MELODY = melody
    if melody:  # appât commentaire : deviner la chanson
        simu.balle_chrono.HOOK = simu.multiplication.HOOK = "NAME THIS SONG IN THE COMMENTS!"
        simu.color_wars.HOOK = "PICK A COLOR + NAME THE SONG!"
    start = episode * 1000  # graines différentes à chaque épisode
    if fmt == "escape":
        from simu import balle_chrono as m
        rules = m.Rules(**params)
        found = m.search(700, rules, start=start)
        if not found:
            raise RuntimeError(f"aucune graine pour {rule_key}")
        seed = found[0][1]
        res = m.simulate(seed, rules)
        video = m.render(res, rules, out, episode)
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            wav = Path(td) / "a.wav"
            m.build_audio(res, wav)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav), "-c:v", "copy",
                            "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                            "-shortest", str(out)], check=True)
        video.unlink()
        return {"seed": seed, "outcome": res.outcome, "mode": rules.mode, "rings": rules.rings}
    if fmt == "multiply":
        from simu import multiplication as m
        rules = m.rules_for(params["clone"], params["pressure"])
        want = "win" if episode % 2 == 0 else "lose"
        found = m.search(220, rules, want, start=start) or m.search(220, rules, "lose" if want == "win" else "win",
                                                                    start=start)
        if not found:
            raise RuntimeError(f"aucune graine pour {rule_key}")
        seed, rules.target = found[0][1], found[0][2]
        res = m.make(rules, seed, out, episode)
        return {"seed": seed, "outcome": res.outcome, "target": rules.target}
    from simu import color_wars as m
    rules = m.Rules(**params)
    found = m.search(400, rules, start=start)
    if not found:
        raise RuntimeError(f"aucune graine pour {rule_key}")
    seed = found[0][1]
    res = m.make(rules, seed, out, episode)
    return {"seed": seed, "winner": m.COLORS[res.winner][0]}


def metadata(fmt: str, rule_key: str, episode: int, info: dict, used: set[str] | None = None) -> tuple[str, str]:
    params = RULES[fmt][rule_key]
    used = {u.split(" | ")[0].lower() for u in (used or set())}
    if fmt == "escape":
        pool = TITLES["escape"][params["mode"]]
        rule = {
            "clock": "Every bounce costs time, every ring gives time back.",
            "grow": "Every bounce makes the ball bigger, every ring makes it smaller.",
            "gap": "Every bounce shrinks the gaps, every ring widens them.",
        }[params["mode"]]
    elif fmt == "multiply":
        from simu.multiplication import CLONES, PRESSURES
        pool = TITLES["multiply"]
        rule = f"{CLONES[params['clone']].capitalize()}. {PRESSURES[params['pressure']].capitalize()}."
    else:
        from simu.color_wars import TWISTS
        pool = TITLES["colors"]
        rule = f"Each ball paints the tiles it touches. Twist: {TWISTS[params['twist']].lower()}."
    if info.get("melody"):
        from simu.melodies import MELODIES
        season = MELODIES[info["melody"]]["season"]
        pool = MELODY_TITLES.get(season, MELODY_TITLES["any"])
        rule += " Every bounce plays the next note of a song you know."
    fields = {"rings": info.get("rings", 30), "target": info.get("target", ""), "teams": params.get("teams", ""),
              "winner_hint": ""}
    cands = [t.format(**fields) for t in pool]
    start = episode % len(cands)
    title = next((c for c in cands[start:] + cands[:start] if c.lower() not in used), None)
    if title is None:  # toutes déjà prises : on ajoute un détail unique
        title = f"{cands[start]} (Rule #{episode})"
    desc = (f"RuleBall episode {episode}. {rule}\n\n"
            "Comment the song (and your guess) BEFORE the end! A brand new rule every episode, subscribe so you "
            "don't miss tomorrow's rule!\n\n#shorts #satisfying #simulation")
    if info.get("melody"):
        from simu.melodies import MELODIES
        desc += f"\n\n(Answer: {MELODIES[info['melody']]['name']}, public domain melody)"
    return f"{title} | RuleBall Ep. {episode}"[:100], desc


def soft_metadata(plan: dict, used: set[str]) -> tuple[str, str]:
    used = {u.lower() for u in used}
    kinds = [k for k, _ in plan["stages"]]
    main_stage = max(set(kinds), key=kinds.count)
    fields = {"obj": OBJ_NAMES[plan["object"]], "n": len(kinds), "stage": STAGE_NAMES[main_stage]}
    cands = [t.format(**fields) for t in SOFT_TITLES]
    start = plan["episode"] % len(cands)
    title = next((c for c in cands[start:] + cands[:start] if c.lower() not in used), None)
    if title is None:
        title = f"{cands[start]} #{plan['episode']}"
    desc = (f"The same {fields['obj'].lower()} drops through {len(kinds)} holes that keep getting tighter. "
            "Each round it gets softer: 0%, 25%, 50%, 75%, 100%. How far does each one go?\n\n"
            "Which % would you bet on? Tell me in the comments, and subscribe for a new soft body simulation "
            "every day!\n\n#shorts #satisfying #softbody #3d #simulation")
    return title[:100], desc


def check_video(path: Path, min_dur: float = 15) -> list[str]:
    """Vérifications automatiques ; renvoie la liste des problèmes (vide = OK)."""
    problems = []
    pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
                         "-of", "json", str(path)], capture_output=True, text=True, check=True)
    info = json.loads(pr.stdout)
    dur = float(info["format"]["duration"])
    if not min_dur <= dur <= 59:
        problems.append(f"durée {dur:.1f}s hors {min_dur}-59 s")
    v = [s for s in info["streams"] if s["codec_type"] == "video"]
    if not v or (v[0]["width"], v[0]["height"]) != (1080, 1920):
        problems.append("pas en 1080x1920")
    if not any(s["codec_type"] == "audio" for s in info["streams"]):
        problems.append("pas de son")
    vol = subprocess.run(["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    mean = next((float(l.split("mean_volume:")[1].split()[0]) for l in vol.splitlines() if "mean_volume" in l), -99)
    if not -24 <= mean <= -8:
        problems.append(f"volume moyen {mean} dB anormal")
    # mouvement : les images à 25 %, 50 % et 75 % doivent différer
    import numpy as np
    frames = []
    for f in (0.25, 0.5, 0.75):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(dur * f), "-i", str(path), "-frames:v", "1",
                              "-vf", "scale=108:192", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                             capture_output=True, check=True).stdout
        frames.append(np.frombuffer(raw, np.uint8).astype(float))
    if min(np.abs(frames[0] - frames[1]).mean(), np.abs(frames[1] - frames[2]).mean()) < 0.5:
        problems.append("image figée")
    return problems


def contact_sheet(path: Path, out: Path) -> None:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-vf",
                    "fps=1/3,scale=270:-1,tile=6x3", "-frames:v", "1", str(out)], check=True)


def upload(path: Path, title: str, desc: str, tags: list[str] | None = None) -> str:
    os.environ["YOUTUBE_REFRESH_TOKEN"] = os.environ.get("RULEBALL_YOUTUBE_REFRESH_TOKEN", "")
    from googleapiclient.http import MediaFileUpload
    from etsi.youtube import _client
    yt = _client()
    chans = yt.channels().list(part="id", mine=True).execute().get("items", [])
    if not any(c["id"] == RULEBALL_ID for c in chans):
        raise RuntimeError("le jeton RULEBALL_YOUTUBE_REFRESH_TOKEN n'est pas celui de RuleBall")
    body = {
        "snippet": {"title": title, "description": desc, "tags": tags or TAGS, "categoryId": "24",
                    "defaultLanguage": "en", "defaultAudioLanguage": "en"},
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": False, "embeddable": True},
    }
    media = MediaFileUpload(str(path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media, notifySubscribers=True)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    return resp["id"]


def summary(text: str) -> None:
    print(text)
    p = os.environ.get("GITHUB_STEP_SUMMARY")
    if p:
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", default="auto", help="0, 1, 2 ou auto (selon l'heure UTC)")
    ap.add_argument("--dry-run", action="store_true", help="rendre et vérifier sans publier")
    ap.add_argument("--out", type=Path, default=Path("out/ruleball"))
    ap.add_argument("--episode", type=int, help="forcer le numéro d'épisode (vérification avec --dry-run)")
    ap.add_argument("--due", action="store_true", help="afficher le créneau à publier maintenant (ou none) et quitter")
    ap.add_argument("--soft-plan", action="store_true", help="format 0 vs 100 Soft : chercher le parcours de l'épisode")
    ap.add_argument("--soft-publish", action="store_true", help="format 0 vs 100 Soft : assembler, vérifier, publier")
    ap.add_argument("--py", default=sys.executable, help="Python qui a le module bpy")
    ap.add_argument("--country", action="store_true", help="format Only 1 Country Survives : tout en un")
    ap.add_argument("--quiz", action="store_true", help="4 formats quiz (un par créneau, rotation quotidienne)")
    ap.add_argument("--concept", help="forcer un concept quiz (essai à blanc)")
    a = ap.parse_args()
    if a.quiz:
        return quiz_main(a)
    if a.country:
        return country_main(a)
    if a.soft_plan or a.soft_publish:
        return soft_main(a)
    now = dt.datetime.now(dt.timezone.utc)
    if a.due:
        slot = due_slot(load_history(), now)
        print("none" if slot is None else slot)
        return 0
    if a.slot == "auto":
        slot = SLOT_HOURS_UTC.get(now.hour, min(SLOT_HOURS_UTC.items(), key=lambda kv: abs(kv[0] - now.hour))[1])
    else:
        slot = int(a.slot)
    fmt = FORMATS[slot]
    history = load_history()
    today = now.date().isoformat()
    if not a.dry_run and any(e.get("date") == today and e.get("slot") == slot for e in history["episodes"]):
        summary(f"Créneau {slot} déjà publié aujourd'hui : rien à faire.")
        return 0
    episode = a.episode or max((e["ep"] for e in history["episodes"]), default=0) + 1
    rule_key = pick_rule(fmt, history)
    a.out.mkdir(parents=True, exist_ok=True)
    video = a.out / f"ep{episode}_{fmt}_{rule_key}.mp4"
    summary(f"## RuleBall ép. {episode} : {fmt} / règle {rule_key}")
    melody = pick_melody(history, now)
    info = produce(fmt, rule_key, episode, video, melody)
    info["melody"] = melody
    title, desc = metadata(fmt, rule_key, episode, info, {e.get("title", "") for e in history["episodes"]})
    problems = check_video(video)
    contact_sheet(video, video.with_suffix(".jpg"))
    summary(f"Titre : {title}\n\nInfos : {info}")
    if problems:
        summary("❌ Vérification échouée : " + " ; ".join(problems))
        return 1
    summary("✅ Vérifications OK (durée, 1080x1920, son, mouvement)")
    if a.dry_run:
        return 0
    vid = upload(video, title, desc)
    summary(f"🚀 Publié : https://youtube.com/shorts/{vid}")
    history["episodes"].append({"ep": episode, "date": today, "slot": slot, "format": fmt, "rule": rule_key,
                                "seed": info["seed"], "video_id": vid, "title": title,
                                "melody": melody})
    save_history(history)
    return 0


def soft_main(a) -> int:
    from simu import softbody
    now = dt.datetime.now(dt.timezone.utc)
    history = load_history()
    today = now.date().isoformat()
    slot = int(a.slot) if a.slot != "auto" else due_slot(history, now)
    a.out.mkdir(parents=True, exist_ok=True)
    if a.soft_plan:
        episode = a.episode or max((e["ep"] for e in history["episodes"]), default=0) + 1
        plan = softbody.search(episode, a.out, a.py)
        summary(f"## RuleBall ép. {episode} : 0 vs 100 Soft\n\nParcours : {plan['stages']} ({plan['object']}), "
                f"obstacles franchis par niveau : {[plan['outcomes'][str(s)]['passed'] for s in softbody.LEVELS]}")
        return 0
    plan_path = a.out / "plan.json"
    plan = json.loads(plan_path.read_text())
    if not a.dry_run and any(e.get("date") == today and e.get("slot") == slot for e in history["episodes"]):
        summary(f"Créneau {slot} déjà publié aujourd'hui : rien à faire.")
        return 0
    video = softbody.assemble(plan_path, a.out)
    title, desc = soft_metadata(plan, {e.get("title", "") for e in history["episodes"]})
    problems = check_video(video)
    contact_sheet(video, video.with_suffix(".jpg"))
    summary(f"Titre : {title}")
    if problems:
        summary("❌ Vérification échouée : " + " ; ".join(problems))
        return 1
    summary("✅ Vérifications OK (durée, 1080x1920, son, mouvement)")
    if a.dry_run:
        return 0
    vid = upload(video, title, desc, SOFT_TAGS)
    summary(f"🚀 Publié : https://youtube.com/shorts/{vid}")
    history["episodes"].append({"ep": plan["episode"], "date": today, "slot": slot, "format": "soft",
                                "rule": "+".join(k for k, _ in plan["stages"]), "seed": plan["seed"],
                                "video_id": vid, "title": title})
    save_history(history)
    return 0


COUNTRY_TITLES = [
    "Only 1 Country Survives... Is Yours Here? 🌍",
    "Which Country Survives The Ring? 🌍",
    "10 Countries Enter, Only 1 Survives 🏆",
    "Find Your Country Before It's Eliminated! 🌍",
    "Last Country Standing Wins 🏆",
    "Is Your Country Strong Enough? 🌍",
    "Only The Strongest Country Survives 💪",
    "Will Your Country Make It To The End? 🌍",
]
COUNTRY_TAGS = ["countries", "country battle", "marble race", "countryballs", "flags", "satisfying",
                "simulation", "physics", "which country wins", "elimination", "shorts"]


def country_metadata(info: dict, episode: int, used: set[str]) -> tuple[str, str]:
    """Titre jamais réutilisé tel quel ; la description invite à commenter son pays."""
    rng = random.Random(episode)
    titles = COUNTRY_TITLES[:]
    rng.shuffle(titles)
    title = next((t for t in titles if t not in used), None)
    if title is None:
        title = f"{titles[0]} | Ep. {episode}"
    countries = ", ".join(info["countries"])
    desc = (f"10 countries, 1 ring, only 1 survives. Today: {countries}.\n\n"
            "Is your country in this one? Tell us in the comments and we'll add it to the next battle! 👇\n\n"
            "#shorts #countries #flags #satisfying #simulation")
    return title[:100], desc


def country_main(a) -> int:
    from simu import country_battle
    now = dt.datetime.now(dt.timezone.utc)
    history = load_history()
    today = now.date().isoformat()
    slot = int(a.slot) if a.slot != "auto" else due_slot(history, now)
    if slot is None:
        summary("Aucun créneau dû maintenant.")
        return 0
    if not a.dry_run and any(e.get("date") == today and e.get("slot") == slot for e in history["episodes"]):
        summary(f"Créneau {slot} déjà publié aujourd'hui : rien à faire.")
        return 0
    episode = a.episode or max((e["ep"] for e in history["episodes"]), default=0) + 1
    a.out.mkdir(parents=True, exist_ok=True)
    video = a.out / "short.mp4"
    bg = BG_PALETTE[episode % len(BG_PALETTE)]
    info = country_battle.make(episode, video, bg=bg)
    (a.out / "plan.json").write_text(json.dumps(dict(info, episode=episode), indent=1))
    title, desc = country_metadata(info, episode, {e.get("title", "") for e in history["episodes"]})
    problems = check_video(video)
    contact_sheet(video, video.with_suffix(".jpg"))
    summary(f"## RuleBall ép. {episode} : Only 1 Country Survives\n\nTitre : {title}\n\n"
            f"Pays : {info['countries']} ; vainqueur {info['winner']} en {info['end_t']} s")
    if problems:
        summary("❌ Vérification échouée : " + " ; ".join(problems))
        return 1
    summary("✅ Vérifications OK (durée, 1080x1920, son, mouvement)")
    if a.dry_run:
        return 0
    vid = upload(video, title, desc, COUNTRY_TAGS)
    summary(f"🚀 Publié : https://youtube.com/shorts/{vid}")
    history["episodes"].append({"ep": episode, "date": today, "slot": slot, "format": "country",
                                "rule": info["winner"], "seed": info["seed"], "video_id": vid, "title": title,
                                "countries": info["countries"]})
    save_history(history)
    return 0


# Test du 06/12 (demande de Bryan) : 4 concepts, un par créneau ; l'ordre tourne chaque jour pour que
# chaque concept passe à toutes les heures. Au bout de 3 jours on ne garde que ce qui marche.
# Test 1 (07-09/12) : 4 quiz, tous ~1 k vues → abandonnés. Test 2 (Bryan 09/12, à partir du 11/12, bilan le 14/12) :
# bonhomme bâton qui explique, quiz de survie, histoires en SMS, satisfying court sans balles.
QUIZ_CONCEPTS_V1 = ["guess", "higherlower", "wouldrather", "spotdiff"]
QUIZ_CONCEPTS = ["stickman", "survive", "sms", "satisfying"]
V2_START = dt.date(2026, 12, 11)
QUIZ_MODULES = {"guess": "simu.guess_country", "higherlower": "simu.higher_lower",
                "wouldrather": "simu.would_rather", "spotdiff": "simu.spot_diff",
                "stickman": "simu.stickman", "survive": "simu.survive", "sms": "simu.text_story",
                "satisfying": "simu.satisfying"}


# 12/12 (bilan à mi-test) : SMS et satisfying décrochent (24-37 % continuent) → arrêtés ; bonhomme bâton (61 %) et
# survie (59 %) gardés, 2 créneaux chacun.
QUIZ_CONCEPTS_V3 = ["stickman", "survive", "stickman", "survive"]
V3_START = dt.date(2026, 12, 12)


def quiz_concept(slot: int, day: dt.date) -> str:
    concepts = QUIZ_CONCEPTS_V3 if day >= V3_START else QUIZ_CONCEPTS if day >= V2_START else QUIZ_CONCEPTS_V1
    return concepts[(slot + day.toordinal()) % len(concepts)]


def quiz_main(a) -> int:
    import importlib
    now = dt.datetime.now(dt.timezone.utc)
    history = load_history()
    today = now.date().isoformat()
    slot = int(a.slot) if a.slot != "auto" else due_slot(history, now)
    if slot is None:
        summary("Aucun créneau dû maintenant.")
        return 0
    if not a.dry_run and any(e.get("date") == today and e.get("slot") == slot for e in history["episodes"]):
        summary(f"Créneau {slot} déjà publié aujourd'hui : rien à faire.")
        return 0
    concept = a.concept or quiz_concept(slot, now.date())
    mod = importlib.import_module(QUIZ_MODULES[concept])
    episode = a.episode or max((e["ep"] for e in history["episodes"]), default=0) + 1
    n_concept = sum(1 for e in history["episodes"] if e.get("format") == concept) + 1  # épisode du concept
    a.out.mkdir(parents=True, exist_ok=True)
    video = a.out / "short.mp4"
    bg = BG_PALETTE[episode % len(BG_PALETTE)]
    kw = {"bg": bg}
    if concept == "guess":
        kw["used"] = {c for e in history["episodes"] if e.get("format") == "guess" for c in e.get("answers", [])}
    info = mod.make(n_concept, video, **kw)
    (a.out / "plan.json").write_text(json.dumps(dict(info, episode=episode, concept=concept), indent=1, default=str))
    title, desc, tags = mod.metadata(info, n_concept, {e.get("title", "") for e in history["episodes"]})
    problems = check_video(video, min_dur=getattr(mod, "MIN_DUR", 15))
    contact_sheet(video, video.with_suffix(".jpg"))
    summary(f"## RuleBall ép. {episode} : {concept} n°{n_concept}\n\nTitre : {title}")
    if problems:
        summary("❌ Vérification échouée : " + " ; ".join(problems))
        return 1
    summary("✅ Vérifications OK (durée, 1080x1920, son, mouvement)")
    if a.dry_run:
        return 0
    vid = upload(video, title, desc, tags)
    summary(f"🚀 Publié : https://youtube.com/shorts/{vid}")
    entry = {"ep": episode, "date": today, "slot": slot, "format": concept, "rule": concept, "seed": n_concept,
             "video_id": vid, "title": title}
    if concept == "guess":
        entry["answers"] = info["answers"]
    history["episodes"].append(entry)
    save_history(history)
    return 0


if __name__ == "__main__":
    sys.exit(main())
