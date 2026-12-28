"""Étape 7 : upload YouTube Data API v3 (OAuth + refresh token), flag contenu synthétique."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

from .config import Config
from .utils import log

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
]


def oauth_client_info(environ: dict | None = None) -> tuple[str | None, str | None]:
    """Identifiants du client OAuth : JSON complet (YOUTUBE_CLIENT_SECRET_JSON) ou deux secrets séparés."""
    env = os.environ if environ is None else environ
    raw = (env.get("YOUTUBE_CLIENT_SECRET_JSON") or "").strip()
    if raw:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise RuntimeError("YOUTUBE_CLIENT_SECRET_JSON n'est pas un JSON valide (colle le fichier entier).") from exc
        client = data.get("installed") or data.get("web") or data
        return client.get("client_id"), client.get("client_secret")
    return env.get("YOUTUBE_CLIENT_ID"), env.get("YOUTUBE_CLIENT_SECRET")


def youtube_configured(environ: dict | None = None) -> bool:
    env = os.environ if environ is None else environ
    cid, secret = oauth_client_info(env)
    return bool(cid and secret and env.get("YOUTUBE_REFRESH_TOKEN"))


def _client():
    client_id, client_secret = oauth_client_info()
    if not (client_id and client_secret and os.environ.get("YOUTUBE_REFRESH_TOKEN")):
        raise RuntimeError("Secrets YouTube manquants : YOUTUBE_CLIENT_SECRET_JSON et YOUTUBE_REFRESH_TOKEN "
                           "(voir scripts/get_youtube_token.py).")
    from google.auth.exceptions import RefreshError
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    creds = Credentials(
        token=None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
        client_id=client_id,
        client_secret=client_secret,
        token_uri="https://oauth2.googleapis.com/token",
        scopes=SCOPES,
    )
    try:
        creds.refresh(Request())
    except RefreshError as exc:
        raise RuntimeError(
            "Refresh token YouTube refusé (invalid_grant). Si l'application OAuth est en mode « Test », "
            "Google l'invalide au bout de 7 jours : relance scripts/get_youtube_token.py et mets à jour le secret "
            "YOUTUBE_REFRESH_TOKEN (ou passe l'application « En production » pour ne plus avoir à le faire)."
        ) from exc
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


AUTRES_CHAINES = ("mrcoolboy", "toi", "histoire toi", "mrluckyguy", "mrgoldrush", "mrcrazyace")


def tags_longue(cfg: Config, tags: list[str]) -> list[str]:
    """Tags d'une longue : ceux du sujet, puis les tags fixes de la chaîne (publish.tags_longues), sans doublon ni nom d'une autre chaîne."""
    vus: dict[str, str] = {}
    for t in [*tags, *cfg.section("publish").get("tags_longues", [])]:
        cle = t.strip().lower()
        if cle and cle.rstrip("0123456789") not in AUTRES_CHAINES:
            vus.setdefault(cle, t.strip())
    return list(vus.values())


def build_body(cfg: Config, title: str, description: str, tags: list[str], privacy: str,
               short: bool = False) -> dict:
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
            # Déclaration « contenu altéré ou synthétique » : exigée pour l'IA réaliste seulement.
            # Nos vidéos = animation non réaliste -> pas de déclaration (choix de Bryan, 29/11).
            "containsSyntheticMedia": bool(pub.get("contains_synthetic_media_short", False) if short
                                           else pub.get("contains_synthetic_media", False)),
            "embeddable": True,
        },
    }


def upload_video(cfg: Config, video: Path, title: str, description: str, tags: list[str],
                 privacy: str, thumbnail: Path | None = None, short: bool = False,
                 localizations: dict[str, dict[str, str]] | None = None, publish_at: str | None = None) -> str:
    """localizations : {"fr": {"title": …, "description": …}} = titre/description traduits (2e langue).
    publish_at (ISO UTC) : vidéo privée que YouTube rend publique à cette heure (Short vérifié d'avance, 16/12)."""
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    yt = _client()
    body = build_body(cfg, title, description, tags, privacy, short=short)
    parts = "snippet,status"
    from .localize import auto_localizations

    localizations = auto_localizations(cfg, title, description, localizations)
    if publish_at:
        body["status"]["privacyStatus"] = "private"
        body["status"]["publishAt"] = publish_at
    if localizations:
        body["localizations"] = {k: {"title": v["title"][:100], "description": v["description"][:4900]}
                                 for k, v in localizations.items()}
        parts += ",localizations"
    media = MediaFileUpload(str(video), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    request = yt.videos().insert(part=parts, body=body, media_body=media, notifySubscribers=True)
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
    if privacy == "public":
        final = (response.get("status") or {}).get("privacyStatus")
        if final and final != "public":
            log.warning("YouTube a forcé la vidéo en « %s » : le projet API n'est probablement pas encore audité "
                        "(voir README, étape 4).", final)
    if thumbnail and thumbnail.exists():
        try:
            yt.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(str(thumbnail), mimetype="image/jpeg")).execute()
        except HttpError as exc:
            log.warning("Miniature refusée (chaîne non vérifiée ?) : %s", exc)
    return video_id


def set_public(video_ids: list[str]) -> None:
    from googleapiclient.errors import HttpError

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
        try:
            yt.videos().update(part="status", body={"id": vid, "status": status}).execute()
        except HttpError as exc:
            raise RuntimeError(
                f"Impossible de passer {vid} en public : tant que le projet API n'est pas audité, YouTube verrouille "
                "les vidéos envoyées par l'API en privé (voir README, étape 4)."
            ) from exc
        log.info("Publiée : https://youtu.be/%s", vid)
