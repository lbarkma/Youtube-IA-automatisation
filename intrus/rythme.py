"""Rythme de publication d'Odd Hunt pendant le blocage de fin décembre 2026.

30/12 : depuis le 25-26/12, YouTube ne montre plus AUCUNE vidéo de la chaîne (anciennes comprises, Shorts et
longues), sans avertissement ; beaucoup d'autres chaînes décrivent la même chose aux mêmes dates
(support.google.com/youtube/thread/482113939). Continuer à publier brûle des vidéos à 0 vue. Donc :
  pause  : rien ne sort avant RESUME ;
  sonde  : ensuite un seul Short par jour, à midi, pas de longue ;
  normal : dès qu'un des 2 derniers Shorts sortis depuis RESUME atteint THRESHOLD vues, 2 Shorts + 1 longue par jour.
Le retour au rythme normal (et le repli si ça rebloque) est automatique. Pour tout relancer tout de suite :
ENABLED = False.
"""

from __future__ import annotations

import datetime as dt
import re

ENABLED = True
RESUME = dt.datetime(2027, 1, 2, 10, tzinfo=dt.timezone.utc)  # 11 h Paris : 1er Short d'essai le 02/01 à midi
THRESHOLD = 300  # avant le blocage : > 1 000 vues en 2-3 h ; pendant : 0 à 23 vues
PROBE_HOURS = range(9, 16)  # UTC : le créneau de midi (heure de lancement 11 h UTC, retards compris)


def recent_shorts(yt, channel_id: str) -> list[dict]:
    """Shorts « #N » en ligne parmi les derniers envois : date de sortie et vues, du plus récent au plus ancien."""
    items = yt.playlistItems().list(part="contentDetails", playlistId="UU" + channel_id[2:], maxResults=15).execute()["items"]
    ids = ",".join(i["contentDetails"]["videoId"] for i in items)
    vids = yt.videos().list(part="snippet,statistics", id=ids).execute()["items"] if ids else []
    out = [{"at": dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00")),
            "views": int(v["statistics"].get("viewCount", 0))}
           for v in vids if re.search(r"#\d+\s*$", v["snippet"]["title"])]
    return sorted(out, key=lambda v: v["at"], reverse=True)


def mode(now: dt.datetime, shorts: list[dict]) -> str:
    if not ENABLED:
        return "normal"
    if now < RESUME:
        return "pause"
    last = [s for s in shorts if s["at"] >= RESUME][:2]
    return "normal" if any(s["views"] >= THRESHOLD for s in last) else "sonde"


def blocked(kind: str, now: dt.datetime, yt, channel_id: str) -> str:
    """Raison de ne pas publier maintenant (« short » ou « longue »), ou chaîne vide si on peut."""
    try:
        shorts = [] if not ENABLED or now < RESUME else recent_shorts(yt, channel_id)
    except Exception as err:  # vues illisibles : on reste au rythme prudent
        print(f"Vues récentes illisibles ({err}) : rythme d'essai")
        shorts = []
    m = mode(now, shorts)
    if m == "pause":
        return f"Chaîne en pause jusqu'au {RESUME:%d/%m/%Y} (diffusion coupée par YouTube) : rien à publier."
    if m == "sonde" and (kind == "longue" or now.hour not in PROBE_HOURS):
        return "Diffusion pas encore revenue : un seul Short d'essai par jour, à midi."
    return ""
