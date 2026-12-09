"""Met en ligne une vidéo longue Ifstorm déjà vérifiée (rendu enregistré dans assets/video_longue_rendu) par l'API YouTube.

    python scripts/publier_longue.py assets/video_longue_rendu 2026-12-04T16:00:00Z

Envoyée en privé avec une date de publication programmée (publishAt, en UTC) : YouTube la passe en public tout seul.
« Contenu modifié ou synthétique » = Non (choix de Bryan), miniature + sous-titres français si présents.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from etsi.config import load_config  # noqa: E402
from etsi.youtube import _client, build_body  # noqa: E402

IFSTORM_ID = "UCc55yM4YpiYJ27maslVofgA"


def summary(text: str) -> None:
    print(text)
    p = os.environ.get("GITHUB_STEP_SUMMARY")
    if p:
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")


def main(folder: Path, publish_at: str) -> None:
    from googleapiclient.http import MediaFileUpload

    m = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
    video = folder / "video_longue.mp4"
    if not video.exists():   # rendu découpé en morceaux de 45 Mo (limite GitHub)
        with open(video, "wb") as out:
            for part in sorted(folder.glob("video_longue.mp4.part*")):
                out.write(part.read_bytes())
    yt = _client()
    chans = [c["id"] for c in yt.channels().list(part="id", mine=True).execute().get("items", [])]
    if IFSTORM_ID not in chans:
        raise SystemExit(f"Le jeton YOUTUBE_REFRESH_TOKEN n'est pas celui d'Ifstorm (chaînes : {chans}) : rien envoyé.")
    old_id = (folder / "video_id.txt").read_text(encoding="utf-8").strip() if (folder / "video_id.txt").exists() else ""
    if old_id:   # nouvelle version d'une vidéo déjà envoyée : l'ancienne reste privée, sans date de sortie
        items = yt.videos().list(part="snippet,status", id=old_id).execute().get("items", [])
        if items and items[0]["status"].get("privacyStatus") == "private":
            old = items[0]
            sn = {k: old["snippet"][k] for k in ("title", "description", "categoryId") if k in old["snippet"]}
            sn["title"] = ("[ANCIENNE VERSION] " + sn["title"])[:100]
            yt.videos().update(part="snippet,status", body={"id": old_id, "snippet": sn, "status": {
                "privacyStatus": "private", "selfDeclaredMadeForKids": old["status"].get("selfDeclaredMadeForKids", False)}}).execute()
            st = yt.videos().list(part="status", id=old_id).execute()["items"][0]["status"]
            summary(f"Ancienne version {old_id} déprogrammée (statut : {st.get('privacyStatus')}, publishAt : {st.get('publishAt')})")
        elif items:
            raise SystemExit(f"L'ancienne version {old_id} est déjà {items[0]['status'].get('privacyStatus')} : rien envoyé.")
    cfg = load_config()
    body = build_body(cfg, m["title"], m["description"], m.get("tags") or [], "private")
    body["status"]["publishAt"] = publish_at
    body["status"]["containsSyntheticMedia"] = False
    media = MediaFileUpload(str(video), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media, notifySubscribers=True)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    thumbs = [p for p in (folder / "miniature.jpg", *sorted(folder.glob("miniature*.jpg"))) if p.exists()]
    if thumbs:
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumbs[0]), mimetype="image/jpeg")).execute()
        except Exception as exc:
            summary(f"Miniature refusée : {exc}")
    for srt in sorted(folder.glob("sous-titres_fr*.srt")):
        if "short" in srt.name:
            continue
        try:
            yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": "fr", "name": "Français"}},
                                 media_body=MediaFileUpload(str(srt), mimetype="application/octet-stream")).execute()
        except Exception as exc:
            summary(f"Sous-titres refusés : {exc}")
        break
    st = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    summary(f"Vidéo longue envoyée : https://youtu.be/{vid} (statut : {st.get('privacyStatus')}, "
            f"publication programmée : {st.get('publishAt')})")
    (folder / "video_id.txt").write_text(vid + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
