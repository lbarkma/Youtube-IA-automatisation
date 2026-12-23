"""Point stats de secours, sans navigateur : abonnés et dernières vidéos publiques de chaque chaîne.

Lecture seule (YouTube Data API). Ne donne pas « ont continué de regarder », la durée regardée ni les impressions :
ces chiffres ne sont que dans YouTube Studio. Les vidéos programmées ou privées ne sont jamais affichées
(les journaux du dépôt sont publics).
"""

from __future__ import annotations

import datetime as dt
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

JETONS = {
    "Ifstorm": "IFSTORM_YOUTUBE_REFRESH_TOKEN",
    "Absurville": "ABSURVILLE_YOUTUBE_REFRESH_TOKEN",
    "Odd Hunt": "INTRUS_YOUTUBE_REFRESH_TOKEN",
}
NB_VIDEOS = 25


def age(publie: str, maintenant: dt.datetime) -> str:
    minutes = int((maintenant - dt.datetime.fromisoformat(publie.replace("Z", "+00:00"))).total_seconds() // 60)
    return f"{minutes // 60}h{minutes % 60:02d}"


def ligne(video: dict, maintenant: dt.datetime) -> str:
    s, st = video["snippet"], video.get("statistics", {})
    return " | ".join([video["id"], s["publishedAt"], age(s["publishedAt"], maintenant),
                       f"{st.get('viewCount', '?')} vues", f"{st.get('likeCount', '?')} j'aime",
                       f"{st.get('commentCount', '?')} comm.", video["contentDetails"]["duration"], s["title"][:70]])


def releve(youtube, maintenant: dt.datetime) -> list[str]:
    chaine = youtube.channels().list(part="statistics,contentDetails", mine=True).execute()["items"][0]
    st = chaine["statistics"]
    liste = chaine["contentDetails"]["relatedPlaylists"]["uploads"]
    items = youtube.playlistItems().list(part="contentDetails", playlistId=liste, maxResults=NB_VIDEOS).execute()["items"]
    ids = [i["contentDetails"]["videoId"] for i in items]
    videos = youtube.videos().list(part="snippet,statistics,status,contentDetails", id=",".join(ids)).execute()["items"]
    publiques = [v for v in videos if v["status"]["privacyStatus"] == "public"]
    publiques.sort(key=lambda v: v["snippet"]["publishedAt"], reverse=True)
    return [f"{st.get('subscriberCount')} abonnés | {st.get('viewCount')} vues au total"] + [
        ligne(v, maintenant) for v in publiques]


def main() -> int:
    from etsi.youtube import _client

    maintenant = dt.datetime.now(dt.timezone.utc)
    print(f"Relevé du {maintenant:%d/%m/%Y %H:%M} UTC")
    echecs = 0
    for nom, variable in JETONS.items():
        print(f"\n## {nom}")
        jeton = os.environ.get(variable)
        if not jeton:
            print(f"jeton absent ({variable})")
            echecs += 1
            continue
        os.environ["YOUTUBE_REFRESH_TOKEN"] = jeton
        try:
            print("\n".join(releve(_client(), maintenant)))
        except Exception as exc:  # une chaîne en panne ne cache pas les autres
            print(f"lecture impossible : {type(exc).__name__}: {str(exc)[:200]}")
            echecs += 1
    return 1 if echecs == len(JETONS) else 0


if __name__ == "__main__":
    raise SystemExit(main())
