"""Met en ligne une vidéo LONGUE Ifstorm déjà vérifiée par l'API YouTube.

    python scripts/publier_longue.py .github/publier_longue.json video.mp4

Le JSON donne : title, description, tags, thumbnail (chemin dans le dépôt), category_id (24 = Divertissement),
publish_at (ISO UTC, optionnel : vidéo privée programmée à cette heure ; sinon publique tout de suite).
« Contenu modifié ou synthétique » = Non (animation non réaliste, choix de Bryan).
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from etsi.config import load_config  # noqa: E402
from etsi.localize import auto_localizations  # noqa: E402
from etsi.youtube import _client, build_body, tags_longue  # noqa: E402

IFSTORM_ID = "UCc55yM4YpiYJ27maslVofgA"


def summary(text: str) -> None:
    print(text)
    p = os.environ.get("GITHUB_STEP_SUMMARY")
    if p:
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")


def main(meta_path: Path, video: Path) -> None:
    from googleapiclient.http import MediaFileUpload

    m = json.loads(meta_path.read_text(encoding="utf-8"))
    yt = _client()
    chans = [c["id"] for c in yt.channels().list(part="id", mine=True).execute().get("items", [])]
    if IFSTORM_ID not in chans:
        raise SystemExit(f"Le jeton n'est pas celui d'Ifstorm (chaînes : {chans}) : rien envoyé.")
    cfg = load_config()
    body = build_body(cfg, m["title"], m["description"], tags_longue(cfg, m.get("tags") or []), "public", short=False)
    body["snippet"]["categoryId"] = str(m.get("category_id", "24"))
    body["status"]["containsSyntheticMedia"] = False
    if m.get("publish_at"):
        body["status"]["privacyStatus"] = "private"
        body["status"]["publishAt"] = m["publish_at"]
    parts = "snippet,status"
    # Titres/descriptions traduits (20/12, comme TOI) : l'audio est doublé par le doublage automatique YouTube.
    loc = auto_localizations(cfg, m["title"], m["description"], m.get("localizations"))
    if loc:
        body["localizations"] = loc
        parts += ",localizations"
        summary(f"Titres traduits : {', '.join(sorted(loc))}")
    media = MediaFileUpload(str(video), mimetype="video/mp4", chunksize=16 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part=parts, body=body, media_body=media, notifySubscribers=True)
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"envoi {int(status.progress() * 100)} %", flush=True)
    vid = resp["id"]
    thumb = Path(m["thumbnail"]) if m.get("thumbnail") else None
    if thumb and thumb.exists():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb), mimetype="image/jpeg")).execute()
            summary("Miniature posée.")
        except Exception as exc:  # la vidéo reste en ligne
            summary(f"Miniature refusée : {exc}")
    st = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    summary(f"Longue Ifstorm envoyée : https://youtu.be/{vid} (statut : {st.get('privacyStatus')}, "
            f"publication : {st.get('publishAt', 'immédiate')}, synthétique : {st.get('containsSyntheticMedia')})")
    Path("video_id.txt").write_text(vid + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
