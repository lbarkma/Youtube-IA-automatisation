"""Shorts « maths anticipées » (épreuve anticipée de maths de Première 2027) publiés sur la chaîne RuleBall.

RuleBall (UCi-BVy11hPCs3LP7rciG7wQ) est réutilisée pour ce projet : elle sera renommée et passée en français
dans YouTube Studio par Bryan. Les Shorts sont produits ailleurs puis déposés sur la branche « maths-file » :
    episodes/<NN>_<slug>/short.mp4   (1080x1920, H.264 + AAC, < 100 Mo)
    episodes/<NN>_<slug>/meta.json   ({"titre", "description", "tags"?, "publish_at"?, "playlist_id"?})
Une fois publié, le dossier reçoit video_id.txt (« <id> <date> »), qui empêche tout renvoi.

Usage (depuis la racine, branche maths-file extraite dans ./mf) :
    python -m maths.publier --racine mf --check      # vérifie le jeton (bonne chaîne ?) et la file
    python -m maths.publier --racine mf --due        # yes/no : faut-il publier maintenant ?
    python -m maths.publier --racine mf [--force]    # publie le plus ancien épisode non publié
Garde-fous : jeton vérifié sur l'ID de RuleBall ; au plus un Short par jour (sauf --force) ;
public (ou privé programmé si publish_at), pas pour enfants, « contenu modifié ou synthétique » = Non
(choix de Bryan), catégorie 27 Éducation, langue fr.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

CHANNEL_ID = "UCi-BVy11hPCs3LP7rciG7wQ"  # ex-@RuleBall
HOUR_UTC = 17  # 18 h à Paris en hiver
TAGS_BASE = ["maths", "première", "épreuve anticipée", "bac 2027", "révisions"]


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


def load_meta(ep: Path) -> dict:
    meta = json.loads((ep / "meta.json").read_text(encoding="utf-8"))
    for k in ("titre", "description"):
        if not str(meta.get(k, "")).strip():
            raise ValueError(f"{ep.name} : champ « {k} » manquant dans meta.json")
    if len(meta["titre"]) > 100:
        raise ValueError(f"{ep.name} : titre de plus de 100 caractères")
    if len(meta["description"]) > 5000:
        raise ValueError(f"{ep.name} : description de plus de 5 000 caractères")
    if meta.get("publish_at"):
        t = dt.datetime.fromisoformat(meta["publish_at"].replace("Z", "+00:00"))
        if t.tzinfo is None:
            raise ValueError(f"{ep.name} : publish_at doit être en UTC (finir par Z)")
    return meta


def build_body(meta: dict) -> dict:
    tags = list(dict.fromkeys(TAGS_BASE + list(meta.get("tags", []))))
    status = {"privacyStatus": "public", "selfDeclaredMadeForKids": False,
              "containsSyntheticMedia": False, "embeddable": True}
    if meta.get("publish_at"):
        status["privacyStatus"] = "private"
        status["publishAt"] = meta["publish_at"]
    return {
        "snippet": {"title": meta["titre"], "description": meta["description"], "tags": tags,
                    "categoryId": "27", "defaultLanguage": "fr", "defaultAudioLanguage": "fr"},
        "status": status,
    }


def client():
    os.environ["YOUTUBE_REFRESH_TOKEN"] = os.environ.get("RULEBALL_YOUTUBE_REFRESH_TOKEN", "")
    from etsi.youtube import _client
    yt = _client()
    chans = [c["id"] for c in yt.channels().list(part="id", mine=True).execute().get("items", [])]
    if CHANNEL_ID not in chans:
        raise RuntimeError(f"le jeton RULEBALL_YOUTUBE_REFRESH_TOKEN n'est pas celui de la chaîne maths ({chans})")
    return yt


def upload(yt, ep: Path) -> str:
    from googleapiclient.http import MediaFileUpload
    meta = load_meta(ep)
    media = MediaFileUpload(str(ep / "short.mp4"), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=build_body(meta), media_body=media, notifySubscribers=True)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    st = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    summary(f"Statut relu : {st.get('privacyStatus')}, publication : {st.get('publishAt', 'immédiate')}")
    if meta.get("playlist_id"):
        yt.playlistItems().insert(part="snippet", body={"snippet": {
            "playlistId": meta["playlist_id"], "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
    return vid


def summary(text: str) -> None:
    print(text)
    p = os.environ.get("GITHUB_STEP_SUMMARY")
    if p:
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--racine", type=Path, default=Path("mf"))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--due", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    now = dt.datetime.now(dt.timezone.utc)
    if a.due:
        print("yes" if is_due(a.racine, now) else "no")
        return 0
    if a.check:
        for ep in episodes(a.racine):
            load_meta(ep)
        client()
        n = next_episode(a.racine)
        summary(f"✅ Jeton OK (chaîne maths, ex-RuleBall). Prochain épisode en file : {n.name if n else 'aucun'}")
        return 0
    if not a.force and not is_due(a.racine, now):
        summary("Rien à publier maintenant (déjà publié aujourd'hui, trop tôt, ou file vide).")
        return 0
    ep = next_episode(a.racine)
    if ep is None:
        summary("⚠️ File vide : aucun Short maths à publier.")
        return 0
    vid = upload(client(), ep)
    (ep / "video_id.txt").write_text(f"{vid} {now.date().isoformat()}\n", encoding="utf-8")
    summary(f"🚀 Short maths publié : https://youtube.com/shorts/{vid} ({ep.name})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
