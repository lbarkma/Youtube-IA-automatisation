"""Met en ligne un Short Ifstorm déjà vérifié (dossier du jour de la branche shorts) par l'API YouTube.

    python scripts/publier_short.py shorts/2026-11-30

Public, langue anglaise, « contenu modifié ou synthétique » = Non, titre/description français (localizations),
sous-titres anglais et français. La piste audio française ne passe pas par l'API : à ajouter dans Studio.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from etsi.config import load_config  # noqa: E402
from etsi.youtube import _client, upload_video  # noqa: E402

IFSTORM_ID = "UCc55yM4YpiYJ27maslVofgA"


def summary(text: str) -> None:
    print(text)
    p = os.environ.get("GITHUB_STEP_SUMMARY")
    if p:
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")


def main(folder: Path, publish_at: str = "") -> None:
    m = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
    yt = _client()
    chans = [c["id"] for c in yt.channels().list(part="id", mine=True).execute().get("items", [])]
    if IFSTORM_ID not in chans:
        raise SystemExit(f"Le jeton YOUTUBE_REFRESH_TOKEN n'est pas celui d'Ifstorm (chaînes : {chans}) : rien envoyé.")
    cfg = load_config()
    dub = m.get("dub") or {}
    loc = ({dub["language"]: {"title": dub["short_title"], "description": dub.get("short_description") or dub["description"]}}
           if dub.get("short_title") else None)
    tags = m.get("tags") or []
    vid = upload_video(cfg, folder / "short.mp4", m["short_title"], m["short_description"], tags, "public",
                       short=True, localizations=loc, publish_at=publish_at or None)
    from googleapiclient.http import MediaFileUpload

    for lang, name in (("en", "Anglais"), ("fr", "Français")):
        srt = folder / f"sous-titres_{lang}_short.srt"
        if srt.exists():
            try:
                yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": lang, "name": name}},
                                     media_body=MediaFileUpload(str(srt), mimetype="application/octet-stream")).execute()
            except Exception as exc:  # les sous-titres sont un plus : la vidéo reste en ligne
                summary(f"Sous-titres {lang} refusés : {exc}")
    st = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    when = f", mise en ligne programmée : {st['publishAt']}" if st.get("publishAt") else ""
    summary(f"Short Ifstorm en ligne : https://youtube.com/shorts/{vid} (statut : {st.get('privacyStatus')}{when})")
    (folder / "video_id.txt").write_text(vid + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else os.environ.get("PUBLISH_AT", ""))
