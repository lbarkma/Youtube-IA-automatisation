"""4e chaîne « Absurville » (@Absurville) : publication automatique des Shorts tournés dans Roblox Studio.

Les épisodes sont produits et vérifiés sur le PC de Bryan, puis déposés sur la branche « absurville » :
    episodes/<NN>_<slug>/short.mp4   (vidéo finale, < 100 Mo)
    episodes/<NN>_<slug>/meta.json   ({"titre": ..., "description": ..., "tags": [...]})
Une fois publié, le dossier reçoit video_id.txt (« <id> <date> »), qui empêche tout renvoi.

Usage (depuis la racine, branche absurville extraite dans ./ab) :
    python -m absurville.publier --racine ab --check      # vérifie seulement le jeton (bonne chaîne ?)
    python -m absurville.publier --racine ab --due        # affiche yes/no : faut-il publier maintenant ?
    python -m absurville.publier --racine ab [--force]    # publie le plus ancien épisode non publié
Garde-fous : jeton vérifié sur l'ID de la chaîne Absurville ; au plus un Short par jour (sauf --force) ;
public, pas pour enfants, « contenu modifié ou synthétique » = Non (choix de Bryan).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

CHANNEL_ID = "UC9_g6FI9cNb3v2TDpHfBm-A"  # @Absurville
HOUR_UTC = 17  # 18 h à Paris en hiver
TAGS_BASE = ["histoire", "storytime", "roblox", "dans cette ville", "absurville"]


def episodes(racine: Path) -> list[Path]:
    d = racine / "episodes"
    return sorted(p for p in d.iterdir() if p.is_dir() and (p / "short.mp4").exists()) if d.exists() else []


def published_dates(racine: Path) -> list[str]:
    out = []
    for p in episodes(racine):
        f = p / "video_id.txt"
        if f.exists():
            parts = f.read_text(encoding="utf-8").split()
            if len(parts) > 1:
                out.append(parts[1])
    return out


def next_episode(racine: Path) -> Path | None:
    return next((p for p in episodes(racine) if not (p / "video_id.txt").exists()), None)


def is_due(racine: Path, now: dt.datetime) -> bool:
    if now.hour < HOUR_UTC:
        return False
    return now.date().isoformat() not in published_dates(racine) and next_episode(racine) is not None


def client():
    os.environ["YOUTUBE_REFRESH_TOKEN"] = os.environ.get("ABSURVILLE_YOUTUBE_REFRESH_TOKEN", "")
    from etsi.youtube import _client
    yt = _client()
    chans = [c["id"] for c in yt.channels().list(part="id", mine=True).execute().get("items", [])]
    if CHANNEL_ID not in chans:
        raise RuntimeError(f"le jeton ABSURVILLE_YOUTUBE_REFRESH_TOKEN n'est pas celui d'Absurville ({chans})")
    return yt


def upload(yt, ep: Path) -> str:
    from googleapiclient.http import MediaFileUpload
    meta = json.loads((ep / "meta.json").read_text(encoding="utf-8"))
    tags = list(dict.fromkeys(TAGS_BASE + meta.get("tags", [])))
    body = {
        "snippet": {"title": meta["titre"][:100], "description": meta["description"], "tags": tags,
                    "categoryId": "24", "defaultLanguage": "fr", "defaultAudioLanguage": "fr"},
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": False, "embeddable": True},
    }
    media = MediaFileUpload(str(ep / "short.mp4"), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media, notifySubscribers=True)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    return resp["id"]


def summary(text: str) -> None:
    print(text)
    p = os.environ.get("GITHUB_STEP_SUMMARY")
    if p:
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--racine", type=Path, default=Path("ab"))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--due", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    now = dt.datetime.now(dt.timezone.utc)
    if a.due:
        print("yes" if is_due(a.racine, now) else "no")
        return 0
    if a.check:
        client()
        n = next_episode(a.racine)
        summary(f"✅ Jeton OK (chaîne Absurville). Prochain épisode en file : {n.name if n else 'aucun'}")
        return 0
    if not a.force and not is_due(a.racine, now):
        summary("Rien à publier maintenant (déjà publié aujourd'hui, trop tôt, ou file vide).")
        return 0
    ep = next_episode(a.racine)
    if ep is None:
        summary("⚠️ File vide : aucun épisode Absurville à publier.")
        return 0
    if not (ep / "meta.json").exists():
        raise SystemExit(f"meta.json manquant dans {ep}")
    vid = upload(client(), ep)
    (ep / "video_id.txt").write_text(f"{vid} {now.date().isoformat()}\n", encoding="utf-8")
    summary(f"🚀 Absurville publié : https://youtube.com/shorts/{vid} ({ep.name})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
