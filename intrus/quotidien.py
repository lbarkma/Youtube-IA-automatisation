"""3e chaîne « Find the odd one out » : 2 Shorts par jour (12 h et 18 h Paris) publiés automatiquement.

Chaque jour : nouvel épisode (graine différente, objets différents de la veille), rendu, vérifications
automatiques (durée, format, son, mouvement), puis envoi PUBLIC par l'API YouTube sur la chaîne de
l'intrus (contenu synthétique = Non, pas de miniature). `--dry-run` rend exactement ce qui serait publié.

Usage :
  python -m intrus.quotidien --dry-run --episode 2   # rendre sans publier
  python -m intrus.quotidien --due                   # « yes » si l'épisode du jour est à publier maintenant
  python -m intrus.quotidien                         # rendre, vérifier, publier
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import random
import re
import subprocess
import sys
from pathlib import Path

from intrus import anti_doublon, rythme
from intrus.anti_doublon import base_title, title_hook

HISTORY = Path(__file__).with_name("historique.json")
# ID de la chaîne, rempli à sa création : l'envoi est refusé si le jeton n'est pas celui de cette chaîne.
CHANNEL_ID = os.environ.get("INTRUS_CHANNEL_ID") or "UCsLwrolTeVcXCyOX13AB7EQ"  # Odd Hunt (@OddHuntDaily)
# 19/12 : un Short suivi d'une autre mise en ligne (Short ou longue) dans les ~4 h n'est presque jamais montré dans le
# flux (#26, #27, #33, #36, #37, #39 : 9 à 487 vues) ; publié APRÈS la longue, il prend (#28 13 k). La longue sort à
# 19 h 30 Paris : Shorts à 12 h (7 h 30 avant la longue) et 21 h (1 h 30 après), jamais entre les deux.
SLOTS_UTC = (11, 20)  # 12 h et 21 h Paris ; 21 h = 15 h sur la côte Est des États-Unis
# Test « cahier résolu au feutre » (choix de Bryan le 09/12) : 3e Short à 15 h Paris pendant 5 jours.
CAHIER_SLOT_UTC = 14
CAHIER_DAYS = (dt.date(2026, 12, 9), dt.date(2026, 12, 10))  # inclus ; arrêté le 10/12 (262 et 926 vues vs 2,5-6,5 k en classique)
PUBLISH_HOUR_UTC = SLOTS_UTC[-1]  # créneau des épisodes enregistrés avant le passage à 2/jour
WINDOW_H = 4            # les crons GitHub de ce dépôt arrivent en retard : on accepte 4 h après l'heure

# Titres « défi ». Bilan 08/12 (11 ép.) : les titres qui disent « Find/Spot The Odd One » font le plus de vues
# (#9 31 k, #7 28 k, #4 24 k, #8 14 k) ; « I Bet You Can't… » (5 k), « Broke My Brain » (7 k) et
# « Nobody Passes… » (4 k) retirés.
# 13/12 : « Only 1% Reach Level 5! » retiré : ses 3 derniers passages s'effondrent (#14 6,7 k, #22 262, #26 3 vues)
# alors que les autres titres font 6-13 k le même jour (vidéos non restreintes : même rendu, même catégorie).
TITLES = [
    "Level 5 Is Impossible! Find The Odd One Out",
    "Find The Odd One Out! Can You Reach Level 5?",
    "Can You Beat Level 5? Find The Odd One",
    "Can You Spot The Odd One? Level 5 Is Impossible",
]
# Édition Noël : en décembre, le créneau de 18 h passe aux objets de Noël (test contre midi, objets habituels).
TITLES_NOEL = [
    "Christmas Edition! Find The Odd One Out 🎄 Level 5 Is Impossible",
    "Find The Odd One Out 🎄 Christmas Edition! Only 1% Reach Level 5",
    "Can You Spot The Odd One? 🎄 Christmas Edition",
]
NOEL_SLOT_UTC = 17
NOEL_DAYS = (dt.date(2026, 12, 8), dt.date(2026, 12, 10))  # inclus ; arrêté le 10/12 (693 vues vs 2,5-6,5 k en classique)


CAHIER_TITLES = [
    "Find The Odd One Before My Marker Does! ✏️ Only 1% Beat Page 5",
    "Solving The Hardest Odd One Out Book ✏️ Page 5 Is Impossible",
    "Can You Find It Before Me? ✏️ Odd One Out Puzzle Book",
]


def theme_for(now: dt.datetime) -> str:
    in_test = CAHIER_DAYS[0] <= now.date() <= CAHIER_DAYS[1]
    if in_test and current_slot(now) == CAHIER_SLOT_UTC:
        return "cahier"
    in_season = NOEL_DAYS[0] <= now.date() <= NOEL_DAYS[1]
    return "noel" if in_season and current_slot(now) == NOEL_SLOT_UTC else ""


TAGS_NOEL = ["christmas", "christmas puzzle", "christmas odd one out"]
TAGS = ["find the odd one out", "odd one out", "spot the difference", "puzzle", "brain teaser",
        "find the difference", "eye test", "quiz", "shorts"]


def load_history() -> dict:
    return json.loads(HISTORY.read_text()) if HISTORY.exists() else {"episodes": []}


def save_history(h: dict) -> None:
    HISTORY.write_text(json.dumps(h, indent=1, ensure_ascii=False) + "\n")


def slots_for(day: dt.date) -> tuple[int, ...]:
    if CAHIER_DAYS[0] <= day <= CAHIER_DAYS[1]:
        return tuple(sorted(set(SLOTS_UTC + (CAHIER_SLOT_UTC,))))
    return SLOTS_UTC


def current_slot(now: dt.datetime) -> int:
    """Dernier créneau commencé aujourd'hui (le premier avant son heure, pour un lancement manuel)."""
    slots = slots_for(now.date())
    started = [s for s in slots if s <= now.hour]
    return started[-1] if started else slots[0]


def already_published(history: dict, now: dt.datetime) -> bool:
    today, slot = now.date().isoformat(), current_slot(now)
    return any(e.get("date") == today and e.get("slot", PUBLISH_HOUR_UTC) == slot for e in history["episodes"])


def is_due(history: dict, now: dt.datetime) -> bool:
    if already_published(history, now):
        return False
    slot = current_slot(now)
    return slot <= now.hour < slot + WINDOW_H


def seed_for(episode: int, attempt: int = 0) -> int:
    base = 7 if episode == 1 else episode * 1000 + 7  # ép. 1 = graine validée par Bryan le 01/12
    return base + attempt * 1_000_000  # nouvel essai si le contrôle anti-doublon refuse le Short


# 15/12 : un titre déjà publié (au « #N » près) fait chuter le Short à quelques vues (#26 « Only 1% » 16 vues,
# ép. du 15/12 « Level 5 Is Impossible! Find The Odd One » 2 vues). Chaque titre est donc UNIQUE : modèle
# « défi » + objet du jour, et on saute tout titre déjà présent dans l'historique.
# 20/12 : les titres « objet du jour » (PR 107, 15/12) ont fait chuter le taux « ont continué » de 70-75 % (#25, #32)
# à 60-62 % (#41, #44) et les vues de ~5-7 k à ~1,5-2 k. Dans le flux, le titre s'affiche sur la vidéo : « Find The Odd
# One Out » dit tout de suite quoi faire. Chaque titre garde donc ce mot-clé + un défi, et reste unique.
TITLE_PREFIXES = ["Find The Odd One Out!", "Spot The Odd One Out!", "Can You Find The Odd One Out?"]
TITLE_HOOKS = [
    "Level 5 Is Impossible", "Can You Reach Level 5?", "Can You Beat Level 5?", "Only Geniuses Pass Level 5",
    "99% Fail Level 5", "How Far Can You Go?", "Test Your Eyes!", "Level 5 Is Insane", "Nobody Beats Level 5",
    "Are Your Eyes Sharp Enough?", "Beat Level 5 If You Can", "Level 5 Will Break You",
    # 22/12 : plus d'accroches, pour ne pas revoir la même avant longtemps
    "Your Brain Will Lie To You", "Level 3 Already Hurts", "Eagle Eyes Only", "Don't Blink", "Beat The Clock",
    "The Last One Is Evil", "Most People Quit At Level 4", "Trust Your Eyes", "It's Harder Than It Looks",
    "How Fast Are You?", "Which Level Stops You?", "Level 5 Took Me Forever", "Can You Get All 5?",
    "Prove You Have Sharp Eyes", "Your Friends Will Fail This", "It Was Right In Front Of You",
]


def _title_candidates() -> list[str]:
    out = []
    for h in TITLE_HOOKS:
        for p in TITLE_PREFIXES:
            if h.startswith("Can You") and p.startswith("Can You"):
                continue
            out.append(f"{p} {h}")
            hook = h if h[-1] in "?!" else h + "!"
            out.append(f"{hook} {p.rstrip('!')}" if p.endswith("!") else f"{hook} {p}")
    return out


def unique_title(episode: int, objs: list[str], used: set[str], recent_hooks: set[str] = frozenset()) -> str:
    """Titre jamais publié, toujours avec « Find/Spot The Odd One Out », accroche absente des derniers Shorts
    (objs gardé pour la compatibilité)."""
    cands = _title_candidates()
    random.Random(episode).shuffle(cands)
    for hooks in (recent_hooks, set()):
        for t in cands:
            if base_title(t) not in used and title_hook(t) not in hooks:
                return t
    return f"Find The Odd One Out! Puzzle Number {episode}"


# 21/12 : description différente d'un Short à l'autre (la même depuis le 01/12 = signal de contenu répétitif)
DESCS = [
    "5 levels, each one harder. Level 5 is impossible... can you beat it?\nToday: {names}.\n\n"
    "Comment your level!\n\n#shorts #oddoneout #puzzle #braintest",
    "Only sharp eyes reach level 5. Spot the emoji that is different before the timer ends!\nIn this one: {names}.\n\n"
    "Which level stopped you? Tell me in the comments.\n\n#shorts #findtheoddoneout #emojipuzzle #eyetest",
    "One emoji is not like the others. Can you find it in every level?\nEmojis: {names}.\n\n"
    "Follow for a new odd one out puzzle every day!\n\n#shorts #oddoneout #emojichallenge #visualpuzzle",
    "Quick eye test: find the odd emoji in 5 levels, from easy to impossible.\nToday's emojis: {names}.\n\n"
    "Comment the level you reached!\n\n#shorts #spotthedifference #oddoneout #brainteaser",
    "Level 1 is easy. Level 5 breaks almost everyone. How far can you go?\nFeaturing: {names}.\n\n"
    "Drop your level below and challenge a friend!\n\n#shorts #oddoneout #puzzlegame #iqtest",
    "Five grids, five hidden intruders. The clock is ticking!\nHidden among: {names}.\n\n"
    "What was your last level? Write it below.\n\n#shorts #findtheoddoneout #observation #eyetest",
    "Most of these look identical. One of them is lying to you.\nThis puzzle: {names}.\n\n"
    "Send this to someone with sharp eyes!\n\n#shorts #oddoneout #opticalpuzzle #challenge",
    "Can your eyes beat the timer? Find the different emoji on each screen.\nEmoji list: {names}.\n\n"
    "Tell me: too easy or too hard?\n\n#shorts #spottheoddone #emojigame #braintest",
    "Colour, angle, size or mirror: something is off in every grid.\nLook closely at: {names}.\n\n"
    "New puzzles every day on Odd Hunt.\n\n#shorts #oddoneout #findthedifference #focus",
]


def desc_id(episode: int) -> int:
    return episode % len(DESCS)


def metadata(episode: int, ep, used: set[str] | None = None, recent_hooks: set[str] = frozenset()) -> tuple[str, str]:
    used = used or set()
    if ep.theme in ("noel", "cahier"):
        pool = {"noel": TITLES_NOEL, "cahier": CAHIER_TITLES}[ep.theme]
        title = f"{pool[(episode - 1) % len(pool)]} #{episode}"
    else:
        title = f"{unique_title(episode, [lv.obj for lv in ep.levels], used, recent_hooks)} #{episode}"
    names = ", ".join(lv.obj.replace("_", " ").replace("-", " ") for lv in ep.levels)
    intro = "Christmas edition! " if ep.theme == "noel" else ""
    if ep.theme == "emoji":
        return title[:100], DESCS[desc_id(episode)].format(names=names)
    if ep.theme == "cahier":
        intro = "Try to find the odd one before my marker does! "
    desc = (intro + "5 levels, each one harder. Level 5 is impossible... can you beat it?\n"
            f"Today: {names}.\n\n"
            "Comment your level and follow for a new puzzle twice a day!\n\n"
            "#shorts #puzzle #oddoneout #braintest")
    return title[:100], desc


def check_video(path: Path, min_dur: float = 15) -> list[str]:
    from simu.ruleball import check_video as rb_check  # mêmes contrôles que RuleBall
    return rb_check(path, min_dur)


def client():
    """API YouTube, refusée si le jeton n'est pas celui d'Odd Hunt."""
    os.environ["YOUTUBE_REFRESH_TOKEN"] = os.environ.get("INTRUS_YOUTUBE_REFRESH_TOKEN", "")
    from etsi.youtube import _client
    yt = _client()
    chans = [c["id"] for c in yt.channels().list(part="id", mine=True).execute().get("items", [])]
    if not CHANNEL_ID or CHANNEL_ID not in chans:
        raise RuntimeError(f"le jeton INTRUS_YOUTUBE_REFRESH_TOKEN n'est pas celui de la chaîne attendue ({chans})")
    return yt


def online_videos(yt) -> list[dict]:
    """Les 50 dernières mises en ligne de la chaîne (id, titre, date UTC)."""
    items = yt.playlistItems().list(part="snippet", playlistId="UU" + CHANNEL_ID[2:], maxResults=50).execute()["items"]
    return [{"id": i["snippet"]["resourceId"]["videoId"], "title": i["snippet"]["title"],
             "at": i["snippet"]["publishedAt"]} for i in items]


def sync_history(history: dict, online: list[dict]) -> list[int]:
    """Ajoute à l'historique les Shorts « #N » en ligne qui y manquent (historique pas enregistré après l'envoi) :
    sans ça, le passage suivant republierait exactement la même vidéo. Renvoie les numéros ajoutés."""
    known, ids = {e["ep"] for e in history["episodes"]}, {e.get("video_id") for e in history["episodes"]}
    added = []
    for v in sorted(online, key=lambda v: v["at"]):
        m = re.search(r"#(\d+)\s*$", v["title"])
        if not m or v["id"] in ids or int(m[1]) in known or not 0 < int(m[1]) - max(known, default=0) <= 3:
            continue
        at = dt.datetime.fromisoformat(v["at"].replace("Z", "+00:00"))
        history["episodes"].append({"ep": int(m[1]), "date": at.date().isoformat(), "slot": current_slot(at),
                                    "seed": seed_for(int(m[1])), "video_id": v["id"], "title": v["title"],
                                    "theme": "", "objects": []})
        known.add(int(m[1])); added.append(int(m[1]))
    return added


def upload(path: Path, title: str, desc: str, tags: list[str] = TAGS, yt=None) -> str:
    from googleapiclient.http import MediaFileUpload
    yt = yt or client()
    body = {
        "snippet": {"title": title, "description": desc, "tags": tags, "categoryId": "24",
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


def plan_short(episode: int, past: list[dict], used: set[str], attempts: int = 60, games: list[str] | None = None):
    """Cherche une version de l'épisode qui ne répète aucun Short passé. Renvoie (ep, titre, description, fiche).

    Le jeu change à chaque Short (intrus/jeux.py) : le moins récent d'abord, le suivant s'il n'a plus rien de neuf."""
    from intrus import jeux, short
    recent_hooks = {title_hook(e.get("title", "")) for e in past[-anti_doublon.HOOK_LAST:]}
    pbs: list[str] = []
    for game in games or jeux.game_order(past)[:-anti_doublon.GAME_LAST]:
        for k in range(attempts):
            if game == "odd":
                ep = short.build(episode, seed_for(episode, k), past=past)
                title, desc = metadata(episode, ep, used, recent_hooks)
                objects, did, frame = [lv.obj for lv in ep.levels], desc_id(episode), short.first_frame
            else:
                try:
                    ep = jeux.build(game, episode, seed_for(episode, k), past)
                except RuntimeError as err:  # plus assez d'emojis neufs pour ce jeu
                    pbs = [f"{game} : {err}"]
                    break
                title, desc = jeux.metadata(ep, used)
                objects, did, frame = ep.objects, f"{game}{jeux.desc_index(ep)}", jeux.first_frame
            fiche = {"seed": ep.seed, "title": title, "game": game, "objects": objects, "look": ep.look,
                     "desc_id": did, "sig": anti_doublon.signature(frame(ep))}
            pbs = anti_doublon.problems(fiche, past)
            if not pbs:
                return ep, title, desc, fiche
    raise RuntimeError(f"Short bloqué, trop proche d'un ancien après {attempts} essais par jeu : " + " ; ".join(pbs))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--due", action="store_true")
    ap.add_argument("--force", action="store_true", help="publier même hors créneau (lancement manuel)")
    ap.add_argument("--episode", type=int)
    ap.add_argument("--out", type=Path, default=Path("out/intrus"))
    a = ap.parse_args()
    now = dt.datetime.now(dt.timezone.utc)
    history = load_history()
    if a.due:
        print("yes" if is_due(history, now) else "no")
        return 0
    today = now.date().isoformat()
    yt, online = None, []
    if not a.dry_run:
        yt = client()
        try:
            online = online_videos(yt)
        except Exception as err:  # la liste ne doit pas empêcher la publication : le contrôle sur l'historique reste
            summary(f"⚠️ Liste des vidéos en ligne illisible ({err}) : contrôle sur l'historique seulement")
        added = sync_history(history, online)
        if added:
            save_history(history)
            summary(f"⚠️ Déjà en ligne mais absents de l'historique, ajoutés : {added}")
    if not a.dry_run and already_published(history, now):
        summary("Épisode de ce créneau déjà publié : rien à faire.")
        return 0
    if not a.dry_run and not a.force and not is_due(history, now):
        summary("Hors créneau de publication : rien à faire.")
        return 0
    if not a.dry_run and (why := rythme.blocked("short", now, yt, CHANNEL_ID)):
        summary(why)
        return 0
    episode = a.episode or max((e["ep"] for e in history["episodes"]), default=0) + 1
    from intrus import short  # numpy/cairo : seulement pour le rendu
    theme = theme_for(now)
    same = [e for e in history["episodes"] if e.get("theme", "") == theme]
    # Noël : toujours les 5 mêmes objets. Sinon : jamais les objets de l'épisode précédent, et on évite aussi ceux
    # de l'avant-dernier (13/12 : on alternait 2 groupes fixes d'objets → Shorts presque identiques à 2 épisodes d'écart).
    avoid = same[-1]["objects"] if same and theme != "noel" else []
    prefer_not = same[-2]["objects"] if len(same) > 1 and theme != "noel" else []
    seed = seed_for(episode)
    a.out.mkdir(parents=True, exist_ok=True)
    video = a.out / f"ep{episode}.mp4"
    fiche: dict = {}
    tags = TAGS + TAGS_NOEL if theme else TAGS
    past = [e for e in history["episodes"] if e["ep"] < episode] if a.dry_run else history["episodes"]
    used = {base_title(t) for t in [e.get("title", "") for e in past] + [v["title"] for v in online]}
    if theme == "":
        try:
            ep, title, desc, fiche = plan_short(episode, past, used)
        except RuntimeError as err:
            summary(f"❌ {err}")
            return 1
        seed = ep.seed
        if fiche["game"] == "odd":
            short.produce(ep, video)
        else:
            from intrus import jeux
            jeux.produce(ep, video)
            tags = ep.tags + [t for t in TAGS if "odd" not in t]
    elif theme == "cahier":
        from intrus import cahier
        ep = cahier.build(episode, seed, avoid)
        cahier.produce(ep, video)
    else:
        ep = short.build(episode, seed, avoid, theme, prefer_not)
        short.produce(ep, video)
    if theme:
        title, desc = metadata(episode, ep, used)
    objects = fiche["objects"] if fiche else [lv.obj for lv in ep.levels]
    game = fiche.get("game", "odd")
    summary(f"## Short ép. {episode}, jeu « {game} » (graine {seed})\n\nTitre : {title}\n\n{json.dumps(objects, ensure_ascii=False)}")
    problems = check_video(video, 15 if game == "odd" else 10)  # « crowd » : un seul écran, ~12 s
    if fiche:  # dernier contrôle, sur le vrai fichier vidéo
        fiche["sig"] = anti_doublon.video_signature(video)
        problems += [f"doublon : {p}" for p in anti_doublon.problems(fiche, past)]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-vf", "fps=1/2,scale=216:-1,tile=10x2",
                    "-frames:v", "1", str(video.with_suffix(".jpg"))], check=False)
    if problems:
        summary("❌ Vérification échouée : " + " ; ".join(problems))
        return 1
    summary("✅ Vérifications OK (durée, 1080x1920, son, mouvement" + (", aucun doublon)" if fiche else ")"))
    if a.dry_run:
        return 0
    vid = upload(video, title, desc, tags, yt)
    summary(f"🚀 Publié : https://youtube.com/shorts/{vid}")
    history["episodes"].append({"ep": episode, "date": today, "slot": current_slot(now), "seed": seed, "video_id": vid, "title": title,
                                "theme": theme, "objects": objects,
                                **{k: fiche[k] for k in ("game", "look", "desc_id", "sig") if k in fiche}})
    save_history(history)
    return 0


if __name__ == "__main__":
    sys.exit(main())
