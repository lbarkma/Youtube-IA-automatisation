"""Test d'envoi automatique sur la chaîne RuleBall via l'API YouTube.

Vérifie : 1) que le jeton RULEBALL_YOUTUBE_REFRESH_TOKEN pointe bien sur RuleBall,
2) qu'un envoi passe, 3) si YouTube verrouille la vidéo en privé (projet API non audité).
La vidéo de test est envoyée en « non répertoriée » puis repassée en privée : elle n'apparaît
jamais publiquement (on ne republie pas l'épisode 1 en double).
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

RULEBALL_ID = "UCi-BVy11hPCs3LP7rciG7wQ"


def summary(text: str) -> None:
    print(text)
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")


def main() -> int:
    os.environ["YOUTUBE_REFRESH_TOKEN"] = os.environ.get("RULEBALL_YOUTUBE_REFRESH_TOKEN", "")
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    from etsi.youtube import _client

    yt = _client()
    chans = yt.channels().list(part="snippet", mine=True).execute().get("items", [])
    names = [f"{c['snippet']['title']} ({c['id']})" for c in chans]
    summary(f"## Test API RuleBall\n\nChaîne du jeton : {', '.join(names) or 'aucune'}")
    if not any(c["id"] == RULEBALL_ID for c in chans):
        summary("❌ Ce jeton n'est pas celui de RuleBall : rien n'est envoyé.")
        return 1

    video = Path(sys.argv[1])
    body = {
        "snippet": {"title": "RuleBall API test", "description": "Test technique.",
                    "categoryId": "20", "defaultLanguage": "en"},
        "status": {"privacyStatus": "unlisted", "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": False},
    }
    media = MediaFileUpload(str(video), mimetype="video/mp4", resumable=True)
    try:
        resp = yt.videos().insert(part="snippet,status", body=body, media_body=media,
                                  notifySubscribers=False).execute()
    except HttpError as exc:
        summary(f"❌ Envoi refusé : {exc}")
        return 1
    vid = resp["id"]
    summary(f"✅ Envoi réussi : https://youtu.be/{vid} (demandé : non répertoriée, "
            f"réponse : {resp['status'].get('privacyStatus')})")
    time.sleep(90)
    st = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    summary(f"Statut après 90 s : {st}")
    locked = st.get("privacyStatus") == "private" or st.get("rejectionReason") or st.get("failureReason")
    if locked:
        summary("🔒 VERROUILLÉE EN PRIVÉ : le projet API doit encore passer l'audit pour publier en public.")
    else:
        summary("🟢 PAS DE VERROU : l'envoi automatique public fonctionne.")
        st["privacyStatus"] = "private"
        for k in ("uploadStatus", "failureReason", "rejectionReason", "license", "publicStatsViewable"):
            st.pop(k, None)
        yt.videos().update(part="status", body={"id": vid, "status": st}).execute()
        summary("Vidéo de test repassée en privée (Bryan peut la supprimer dans Studio).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
