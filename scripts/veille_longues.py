"""Veille hebdo des longues du réseau MrCoolBoy + TOI (YouTube Data API, lecture seule).

Sortie : data/veille-longues/AAAA-MM-JJ.json et .md (vidéos longues des N derniers jours,
classées par vues/jour et par « surperformance » = vues / médiane de la chaîne).
Usage : python scripts/veille_longues.py [--jours 30]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from etsi.youtube import _client  # noqa: E402

CHAINES = ["@TOI-Histoire", "@Ton_Histoire99", "@MrGoldRush4", "@MrCrazyAce2", "@MrLuckyGuy3"]
OUT = Path(__file__).resolve().parents[1] / "data" / "veille-longues"


def duree_s(iso: str) -> int:
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jours", type=int, default=30)
    args = ap.parse_args()
    yt = _client()
    now = dt.datetime.now(dt.timezone.utc)
    limite = now - dt.timedelta(days=args.jours)
    videos, chaines = [], {}
    for handle in CHAINES:
        r = yt.channels().list(part="snippet,statistics,contentDetails", forHandle=handle).execute()
        if not r.get("items"):
            print("chaîne introuvable", handle)
            continue
        ch = r["items"][0]
        uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
        chaines[handle] = {"nom": ch["snippet"]["title"], "abonnes": int(ch["statistics"].get("subscriberCount", 0))}
        ids, token = [], None
        for _ in range(4):  # 200 dernières vidéos max
            p = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50,
                                        pageToken=token).execute()
            ids += [i["contentDetails"]["videoId"] for i in p["items"]]
            token = p.get("nextPageToken")
            if not token:
                break
        toutes = []
        for k in range(0, len(ids), 50):
            v = yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids[k:k + 50])).execute()
            for it in v["items"]:
                d = duree_s(it["contentDetails"]["duration"])
                if d < 180:  # on ne garde que les longues
                    continue
                pub = dt.datetime.fromisoformat(it["snippet"]["publishedAt"].replace("Z", "+00:00"))
                vues = int(it["statistics"].get("viewCount", 0))
                age = max((now - pub).total_seconds() / 86400, 0.5)
                toutes.append({
                    "chaine": handle, "id": it["id"], "titre": it["snippet"]["title"],
                    "publie": pub.date().isoformat(), "duree_min": round(d / 60, 1), "vues": vues,
                    "vues_jour": round(vues / age), "likes": int(it["statistics"].get("likeCount", 0)),
                    "commentaires": int(it["statistics"].get("commentCount", 0)),
                    "tags": it["snippet"].get("tags", []), "_pub": pub,
                })
        med = statistics.median([x["vues"] for x in toutes if x["_pub"] < now - dt.timedelta(days=3)] or [1]) or 1
        chaines[handle]["mediane_vues"] = med
        chaines[handle]["longues_total"] = len(toutes)
        for x in toutes:
            x["x_mediane"] = round(x["vues"] / med, 2)
            if x.pop("_pub") >= limite:
                videos.append(x)
    videos.sort(key=lambda x: x["vues_jour"], reverse=True)
    OUT.mkdir(parents=True, exist_ok=True)
    jour = now.date().isoformat()
    # Comparaison avec le relevé précédent : nouvelles vidéos et vues gagnées depuis
    precedents = sorted(p for p in OUT.glob("20??-??-??.json") if p.stem < jour)
    avant = {}
    if precedents:
        avant = {v["id"]: v["vues"] for v in json.loads(precedents[-1].read_text())["videos"]}
    for x in videos:
        x["nouveau"] = x["id"] not in avant
        x["vues_gagnees"] = x["vues"] - avant.get(x["id"], 0)
    (OUT / f"{jour}.json").write_text(json.dumps({"date": jour, "jours": args.jours, "chaines": chaines,
                                                   "videos": videos}, ensure_ascii=False, indent=1))
    lignes = [f"# Veille longues {jour} ({args.jours} derniers jours)", "",
              "| # | Chaîne | Titre | Publié | Vues | Vues/jour | x médiane | Durée | Nouveau | Vues gagnées |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for i, x in enumerate(videos, 1):
        lignes.append(f"| {i} | {x['chaine']} | [{x['titre']}](https://youtu.be/{x['id']}) | {x['publie']} | "
                      f"{x['vues']:,} | {x['vues_jour']:,} | {x['x_mediane']} | {x['duree_min']} | "
                      f"{'oui' if x['nouveau'] else ''} | {x['vues_gagnees']:,} |".replace(",", " "))
    (OUT / f"{jour}.md").write_text("\n".join(lignes) + "\n")
    (OUT / "derniere.txt").write_text(jour + "\n")
    print("\n".join(lignes[:40]))


if __name__ == "__main__":
    main()
