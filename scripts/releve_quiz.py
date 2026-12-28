"""Relevé public (lecture seule) : nos longues Odd Hunt face aux chaînes de quiz visuels du même style.

Affiche dans le journal, pour chaque chaîne, les dernières vidéos longues (date, âge, vues, durée, titre), puis les
vidéos « odd one out » récentes les plus vues, toutes chaînes confondues. Les vidéos non publiques ne sont pas affichées.
"""

from __future__ import annotations

import datetime as dt
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# une vidéo connue par chaîne suffit à retrouver la chaîne (analyse du 13/12)
REPERES = {"0MCDEq9cL1Q": "Alien Quiz", "xMRS-0j3kYM": "Quiz Dino", "d5ANmsZ_AqE": "Quiz Blitz", "b7POCFbJPgs": "Quiz Plug"}
RECHERCHES = ["find the odd one out emoji edition", "find the odd one out christmas edition", "find the odd emoji out"]
FORMATS = {"Mot par émojis": "guess the word by emoji quiz", "Tu préfères": "would you rather quiz hardest choices",
           "Vrai ou faux": "true or false quiz general knowledge", "Calcul": "math quiz challenge easy to impossible",
           "Drapeaux": "guess the country by flag quiz"}
MIN_LONGUE = 240  # secondes


def secondes(iso: str) -> int:
    h, m, s = re.fullmatch(r"P(?:\d+D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso).groups(default="0")
    return int(h) * 3600 + int(m) * 60 + int(s)


def details(yt, ids: list[str]) -> list[dict]:
    out = []
    for i in range(0, len(ids), 50):
        out += yt.videos().list(part="snippet,statistics,status,contentDetails", id=",".join(ids[i:i + 50])).execute()["items"]
    return [v for v in out if v["status"]["privacyStatus"] == "public" and v["snippet"].get("liveBroadcastContent") == "none"]


def uploads(yt, liste: str, n: int) -> list[str]:
    ids, page = [], None
    while len(ids) < n:
        r = yt.playlistItems().list(part="contentDetails", playlistId=liste, maxResults=50, pageToken=page).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        page = r.get("nextPageToken")
        if not page:
            break
    return ids[:n]


def ligne(v: dict, now: dt.datetime, chaine: str = "") -> str:
    s, st = v["snippet"], v.get("statistics", {})
    age = (now - dt.datetime.fromisoformat(s["publishedAt"].replace("Z", "+00:00"))).total_seconds() / 86400
    vues, sec = int(st.get("viewCount", 0)), secondes(v["contentDetails"]["duration"])
    return (f"{s['publishedAt'][:16]} | {age:5.1f} j | {vues:>9} vues | {vues / max(age, 0.1):>8.0f}/j | {st.get('likeCount', '?'):>6} | "
            f"{sec // 60}:{sec % 60:02d} | {v['id']} | {chaine}{s['title'][:95]}")


def main() -> int:
    from etsi.youtube import _client

    yt, now = _client(), dt.datetime.now(dt.timezone.utc)
    print(f"Relevé du {now:%d/%m/%Y %H:%M} UTC")
    chaines = {v["snippet"]["channelId"]: REPERES[v["id"]] for v in details(yt, list(REPERES))}
    nous = yt.channels().list(part="id", mine=True).execute()["items"][0]["id"]
    chaines = {nous: "Odd Hunt (nous)", **chaines}
    for c in yt.channels().list(part="statistics,contentDetails", id=",".join(chaines)).execute()["items"]:
        n = 150 if c["id"] == nous else 60
        vids = details(yt, uploads(yt, c["contentDetails"]["relatedPlaylists"]["uploads"], n))
        longues = sorted((v for v in vids if secondes(v["contentDetails"]["duration"]) >= MIN_LONGUE),
                         key=lambda v: v["snippet"]["publishedAt"], reverse=True)
        print(f"\n## {chaines[c['id']]} | {c['statistics'].get('subscriberCount')} abonnés | {c['statistics'].get('videoCount')} vidéos")
        print("\n".join(ligne(v, now) for v in longues))
    depuis = (now - dt.timedelta(days=int(os.environ.get("JOURS", "21")))).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids: list[str] = []
    for q in RECHERCHES:
        r = yt.search().list(part="id", q=q, type="video", order="viewCount", publishedAfter=depuis, maxResults=50).execute()
        ids += [i["id"]["videoId"] for i in r["items"] if i["id"]["videoId"] not in ids]
    vids = [v for v in details(yt, ids) if secondes(v["contentDetails"]["duration"]) >= MIN_LONGUE
            and re.search(r"odd|differen", v["snippet"]["title"], re.I)]
    cids = list({v["snippet"]["channelId"] for v in vids})
    abo = {}
    for i in range(0, len(cids), 50):
        abo |= {c["id"]: c["statistics"].get("subscriberCount", "?")
                for c in yt.channels().list(part="statistics", id=",".join(cids[i:i + 50])).execute()["items"]}
    print(f"\n## Longues « odd one out » publiées depuis le {depuis[:10]}, par vues")
    for v in sorted(vids, key=lambda v: -int(v.get("statistics", {}).get("viewCount", 0))):
        s = v["snippet"]
        print(ligne(v, now, f"[{s['channelTitle'][:24]}, {abo.get(s['channelId'])} ab.] "))
    # 27/12 : les autres types de quiz, pour ne plus faire que des intrus (une recherche par type, 10 meilleures longues)
    for nom, q in FORMATS.items():
        r = yt.search().list(part="id", q=q, type="video", order="viewCount", publishedAfter=depuis, maxResults=50,
                             relevanceLanguage="en").execute()
        vids = [v for v in details(yt, [i["id"]["videoId"] for i in r["items"]])
                if MIN_LONGUE <= secondes(v["contentDetails"]["duration"]) <= 3600]
        vids.sort(key=lambda v: -int(v.get("statistics", {}).get("viewCount", 0)))
        print(f"\n## {nom} : {len(vids)} longues trouvées")
        for v in vids[:10]:
            print(ligne(v, now, f"[{v['snippet']['channelTitle'][:24]}] "))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
