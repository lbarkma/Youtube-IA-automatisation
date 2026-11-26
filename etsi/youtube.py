"""Étape 7 : upload YouTube Data API v3 (OAuth + refresh token), flag contenu synthétique."""

from __future__ import annotations

import os
import time
from pathlib import Path

from .config import Config
from .utils import log

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
]


def _client():
    missing = [k for k in ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN") if not os.environ.get(k)]
    if missing:
        raise RuntimeError(f"Secrets YouTube manquants : {', '.join(missing)} (voir scripts/get_youtube_token.py).")
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    creds = Credentials(
        token=None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
        client_id=os.environ["YOUTUBE_CLIENT_ID"],
        client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=SCOPES,
    )
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def build_body(cfg: Config, title: str, description: str, tags: list[str], privacy: str) -> dict:
    lang = cfg["channel"]["language"]
    pub = cfg.section("publish")
    # YouTube : titre ≤ 100 caractères, tags ≤ 500 caractères au total
    clean_tags, total = [], 0
    for t in tags:
        t = t.replace("<", "").replace(">", "").strip()
        if t and total + len(t) + 1 <= 480:
            clean_tags.append(t)
            total += len(t) + 1
    return {
        "snippet": {
            "title": title[:100],
            "description": description[:4900],
            "tags": clean_tags,
            "categoryId": str(pub.get("category_id", "28")),
            "defaultLanguage": lang,
            "defaultAudioLanguage": lang,
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": bool(pub.get("made_for_kids", False)),
            # Déclaration « contenu altéré ou synthétique » exigée par YouTube pour l'IA réaliste
            "containsSyntheticMedia": bool(pub.get("contains_synthetic_media", True)),
            "embeddable": True,
        },
    }


def upload_video(cfg: Config, video: Path, title: str, description: str, tags: list[str],
                 privacy: str, thumbnail: Path | None = None) -> str:
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    yt = _client()
    body = build_body(cfg, title, description, tags, privacy)
    media = MediaFileUpload(str(video), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    request = yt.videos().insert(part="snippet,status", body=body, media_body=media, notifySubscribers=True)
    response, retries = None, 0
    while response is None:
        try:
            status, response = request.next_chunk()
            if status:
                log.info("Upload %s : %d%%", video.name, int(status.progress() * 100))
        except HttpError as exc:
            if exc.resp.status in (500, 502, 503, 504) and retries < 6:
                retries += 1
                time.sleep(2 ** retries)
                continue
            raise
    video_id = response["id"]
    log.info("Vidéo envoyée : https://youtu.be/%s (%s)", video_id, privacy)
    if thumbnail and thumbnail.exists():
        try:
            yt.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(str(thumbnail), mimetype="image/jpeg")).execute()
        except HttpError as exc:
            log.warning("Miniature refusée (chaîne non vérifiée ?) : %s", exc)
    return video_id


def set_public(video_ids: list[str]) -> None:
    yt = _client()
    for vid in video_ids:
        current = yt.videos().list(part="status", id=vid).execute().get("items", [])
        if not current:
            raise RuntimeError(f"Vidéo introuvable : {vid}")
        status = current[0]["status"]
        status["privacyStatus"] = "public"
        status.pop("uploadStatus", None)
        status.pop("failureReason", None)
        status.pop("rejectionReason", None)
        yt.videos().update(part="status", body={"id": vid, "status": status}).execute()
        log.info("Publiée : https://youtu.be/%s", vid)
