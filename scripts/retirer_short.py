"""Passe en « privé » des Shorts Ifstorm déjà en ligne (réversible dans Studio, rien n'est supprimé).

Lancé par le workflow retirer-short.yml quand .github/retirer_short.json change.
Format : liste de {"video_id": "...", "raison": "..."}.
Avec "publish_at": "2026-12-22T11:00:00Z", le Short reste privé et sa mise en ligne est (re)programmée à cette heure.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from etsi.youtube import _client  # noqa: E402

IFSTORM_ID = "UCc55yM4YpiYJ27maslVofgA"


def _passe(iso: str) -> bool:
    return datetime.fromisoformat(iso.replace("Z", "+00:00")) <= datetime.now(timezone.utc)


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
        items = yt.videos().list(part="snippet,status", id=vid).execute().get("items", [])
        if not items or items[0]["snippet"]["channelId"] != IFSTORM_ID:
            raise SystemExit(f"{vid} introuvable sur Ifstorm")
        st = items[0]["status"]
        # Un Short programmé (publishAt) est déjà « private » : on retire aussi la programmation.
        if t.get("publish_at") and (st.get("privacyStatus") == "public" or _passe(t["publish_at"])):
            # Le workflow se relance dès qu'une branche en retard sur main est poussée : une vieille
            # reprogrammation ne doit jamais repasser en privé un Short déjà sorti (22/12).
            summary(f"{vid} : déjà sorti ou heure passée ({t['publish_at']}), rien modifié")
            continue
        if t.get("publish_at"):      # reprogrammer : privé + nouvelle heure de mise en ligne
            body = {k: st[k] for k in ("embeddable", "license", "publicStatsViewable",
                                       "selfDeclaredMadeForKids", "containsSyntheticMedia") if k in st}
            body["privacyStatus"] = "private"
            body["publishAt"] = t["publish_at"]
            yt.videos().update(part="status", body={"id": vid, "status": body}).execute()
        elif st.get("privacyStatus") != "private" or st.get("publishAt"):
            body = {k: st[k] for k in ("privacyStatus", "embeddable", "license", "publicStatsViewable",
                                       "selfDeclaredMadeForKids", "containsSyntheticMedia") if k in st}
            body["privacyStatus"] = "private"
            if st.get("publishAt"):
                body["publishAt"] = None  # annule la mise en ligne programmée
            yt.videos().update(part="status", body={"id": vid, "status": body}).execute()
        new = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
        summary(f"{vid} ({t.get('raison', '')}) : {new['privacyStatus']}, publishAt={new.get('publishAt')}")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else ".github/retirer_short.json"))
