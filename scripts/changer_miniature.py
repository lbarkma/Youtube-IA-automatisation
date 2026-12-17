"""17/12 : change la miniature d'une vidéo Ifstorm déjà en ligne (API YouTube).

    python scripts/changer_miniature.py .github/miniature_longue.json

Le JSON donne : video_id, thumbnail (chemin JPEG dans le dépôt, 1280×720, < 2 Mo).
Règle (méthode longues §14.7) : la miniature montre les VRAIS persos de la vidéo, tirée d'une image rendue.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from etsi.youtube import _client  # noqa: E402

IFSTORM_ID = "UCc55yM4YpiYJ27maslVofgA"


def main(meta_path: Path) -> None:
    from googleapiclient.http import MediaFileUpload

    m = json.loads(meta_path.read_text(encoding="utf-8"))
    thumb = Path(m["thumbnail"])
    if not thumb.exists():
        raise SystemExit(f"Miniature introuvable : {thumb}")
    yt = _client()
    items = yt.videos().list(part="snippet", id=m["video_id"]).execute().get("items", [])
    if not items or items[0]["snippet"]["channelId"] != IFSTORM_ID:
        raise SystemExit("Vidéo introuvable ou pas sur Ifstorm : rien changé.")
    yt.thumbnails().set(videoId=m["video_id"], media_body=MediaFileUpload(str(thumb), mimetype="image/jpeg")).execute()
    print(f"Miniature changée : {m['video_id']} ← {thumb}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
