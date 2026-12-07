"""Modifie un Short Ifstorm déjà en ligne (titre, début de description, commentaire) par l'API YouTube.

Lancé par le workflow maj-short.yml quand .github/maj_short.json change. Format : liste de
{"video_id": "...", "title": "...", "description_prefix": "...", "comment": "..."} (champs facultatifs sauf video_id).
"deprogrammer": true retire la publication programmée d'une vidéo privée (elle reste privée).
Le préfixe de description n'est ajouté qu'une fois (rien n'est fait s'il est déjà présent).
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from etsi.youtube import _client  # noqa: E402

IFSTORM_ID = "UCc55yM4YpiYJ27maslVofgA"


def summary(text: str) -> None:
    print(text)
    p = os.environ.get("GITHUB_STEP_SUMMARY")
    if p:
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(text + "\n\n")


def main(path: Path) -> None:
    todo = json.loads(path.read_text(encoding="utf-8"))
    yt = _client()
    chans = [c["id"] for c in yt.channels().list(part="id", mine=True).execute().get("items", [])]
    if IFSTORM_ID not in chans:
        raise SystemExit(f"Le jeton n'est pas celui d'Ifstorm (chaînes : {chans}) : rien modifié.")
    for t in todo:
        vid = t["video_id"]
        items = yt.videos().list(part="snippet", id=vid).execute().get("items", [])
        if not items or items[0]["snippet"]["channelId"] != IFSTORM_ID:
            raise SystemExit(f"{vid} introuvable sur Ifstorm")
        sn = items[0]["snippet"]
        if t.get("doit_etre"):
            st = yt.videos().list(part="status,statistics", id=vid).execute()["items"][0]
            summary(f"{vid} : statut {st['status'].get('privacyStatus')}, {st.get('statistics', {}).get('viewCount', '?')} vues")
            if st["status"].get("privacyStatus") != t["doit_etre"]:
                raise SystemExit(f"{vid} n'est pas {t['doit_etre']} : arrêt, rien d'autre modifié.")
        body = {k: sn[k] for k in ("title", "description", "categoryId", "tags", "defaultLanguage",
                                   "defaultAudioLanguage") if k in sn}
        changed = False
        if t.get("title") and t["title"] != sn["title"]:
            body["title"] = t["title"]
            changed = True
        pre = t.get("description_prefix")
        if pre and not sn.get("description", "").startswith(pre):
            body["description"] = pre + "\n\n" + sn.get("description", "")
            changed = True
        if changed:
            yt.videos().update(part="snippet", body={"id": vid, "snippet": body}).execute()
        new = yt.videos().list(part="snippet", id=vid).execute()["items"][0]["snippet"]
        summary(f"{vid} : titre = « {new['title']} »" + (" (modifié)" if changed else " (inchangé)"))
        if t.get("comment"):
            yt.commentThreads().insert(part="snippet", body={"snippet": {
                "videoId": vid, "topLevelComment": {"snippet": {"textOriginal": t["comment"]}}}}).execute()
            summary(f"{vid} : commentaire publié (à épingler dans Studio)")
        if t.get("miniature"):
            from googleapiclient.http import MediaFileUpload
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(t["miniature"], mimetype="image/jpeg")).execute()
            summary(f"{vid} : miniature remplacée par {t['miniature']}")
        if t.get("deprogrammer"):
            st = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
            if st.get("privacyStatus") != "private":
                raise SystemExit(f"{vid} n'est pas privée ({st.get('privacyStatus')}) : pas touchée")
            body_st = {k: st[k] for k in ("privacyStatus", "embeddable", "license", "publicStatsViewable",
                                          "selfDeclaredMadeForKids", "containsSyntheticMedia") if k in st}
            body_st["publishAt"] = None
            yt.videos().update(part="status", body={"id": vid, "status": body_st}).execute()
            st = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
            if st.get("publishAt") and t.get("supprimer_si_programmee"):
                yt.videos().delete(id=vid).execute()
                left = yt.videos().list(part="id", id=vid).execute().get("items", [])
                summary(f"{vid} : publication programmée impossible à retirer, vidéo privée SUPPRIMÉE"
                        + (" (encore listée !)" if left else ""))
                continue
            summary(f"{vid} : déprogrammée (statut {st.get('privacyStatus')}, publishAt = {st.get('publishAt', 'vide')})")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else ".github/maj_short.json"))
