"""Longues françaises récentes qui marchent sur de PETITES chaînes (YouTube Data API, lecture seule).

Cherche des vidéos de plus de 4 min publiées récemment, garde les chaînes francophones sous un plafond
d'abonnés et compare chaque vidéo à la médiane de sa chaîne. Le tableau sort dans le journal du job et dans
data/veille-longues/petites-AAAA-MM-JJ.json.
Coût : 100 unités de quota par recherche (une par requête et par durée), le reste est négligeable.
Usage : python scripts/veille_petites_chaines.py [--jours 60] [--max-abonnes 30000] [--min-vues 10000]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from etsi.youtube import _client  # noqa: E402
from scripts.veille_longues import duree_s  # noqa: E402

REQUETES = [
    "et si tu voyais combien chacun", "et si tu voyais au-dessus de chaque tête", "et si ta mère histoire animée",
    "et si ton père histoire animée", "et si ta grand-mère", "et si tu savais quand tes proches vont mourir",
    "et si tu renaissais histoire animée",
]
OUT = Path(__file__).resolve().parents[1] / "data" / "veille-longues"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jours", type=int, default=60)
    ap.add_argument("--max-abonnes", type=int, default=30000)
    ap.add_argument("--min-vues", type=int, default=10000)
    args = ap.parse_args()
    yt = _client()
    now = dt.datetime.now(dt.timezone.utc)
    apres = (now - dt.timedelta(days=args.jours)).strftime("%Y-%m-%dT%H:%M:%SZ")
    trouvees: dict[str, str] = {}
    for q in REQUETES:
        for duree in ("medium", "long"):
            try:
                r = yt.search().list(part="snippet", q=q, type="video", order="viewCount", videoDuration=duree,
                                     publishedAfter=apres, regionCode="FR", relevanceLanguage="fr",
                                     maxResults=50).execute()
            except Exception as e:  # quota atteint : on garde ce qu'on a déjà
                print("recherche arrêtée :", q, duree, str(e)[:200])
                break
            for it in r["items"]:
                trouvees.setdefault(it["id"]["videoId"], q)
    for f in OUT.glob("petites-*.json"):  # relire aussi les vidéos déjà repérées (sans nouvelle recherche)
        for x in json.loads(f.read_text()):
            trouvees.setdefault(x["id"], x.get("requete", ""))
    ids = list(trouvees)
    videos = []
    for k in range(0, len(ids), 50):
        videos += yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids[k:k + 50])).execute()["items"]
    chaines = {}
    cids = sorted({v["snippet"]["channelId"] for v in videos})
    for k in range(0, len(cids), 50):
        for c in yt.channels().list(part="snippet,statistics", id=",".join(cids[k:k + 50])).execute()["items"]:
            chaines[c["id"]] = c
    lignes = []
    for v in videos:
        s, c = v["snippet"], chaines.get(v["snippet"]["channelId"])
        langue = (s.get("defaultAudioLanguage") or s.get("defaultLanguage") or "").lower()
        if not c or (langue and not langue.startswith("fr")):
            continue
        ab = int(c["statistics"].get("subscriberCount", 0))
        vues = int(v["statistics"].get("viewCount", 0))
        if ab > args.max_abonnes or vues < args.min_vues:
            continue
        lignes.append({
            "id": v["id"], "titre": s["title"], "chaine": s["channelTitle"], "chaine_id": s["channelId"], "abonnes": ab, "vues": vues,
            "vues_par_abonne": round(vues / max(ab, 100), 1), "publie": s["publishedAt"][:10],
            "duree_min": round(duree_s(v["contentDetails"]["duration"]) / 60, 1),
            "chaine_creee": c["snippet"]["publishedAt"][:10], "videos_chaine": int(c["statistics"].get("videoCount", 0)),
            "likes": int(v["statistics"].get("likeCount", 0)), "langue": langue, "requete": trouvees[v["id"]],
        })
    # Médiane des longues de chaque chaîne gardée (2 unités de quota par chaîne) : la vraie mesure d'un « outlier ».
    medianes = {}
    for cid in {x["chaine_id"] for x in lignes}:
        try:
            uploads = "UU" + cid[2:]
            p = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=50).execute()
            vs = yt.videos().list(part="statistics,contentDetails",
                                  id=",".join(i["contentDetails"]["videoId"] for i in p["items"])).execute()["items"]
            vues = [int(v["statistics"].get("viewCount", 0)) for v in vs if duree_s(v["contentDetails"]["duration"]) >= 240]
            medianes[cid] = statistics.median(vues) if vues else 0
        except Exception as e:
            print("médiane illisible :", cid, str(e)[:100])
    for x in lignes:
        m = medianes.get(x["chaine_id"], 0)
        x["mediane_chaine"], x["x_mediane"] = round(m), round(x["vues"] / m, 1) if m else None
    lignes.sort(key=lambda x: -x["vues"])
    print(f"{len(ids)} vidéos trouvées, {len(lignes)} gardées")
    for x in lignes:
        print(f"{x['vues']:>9} | {x['abonnes']:>6} ab | x{x['x_mediane']} méd. {x['mediane_chaine']} | {x['duree_min']:>5} min | {x['publie']} | "
              f"née {x['chaine_creee']} ({x['videos_chaine']} v) | {x['langue'] or '?':<5} | {x['chaine']} | {x['titre']} | {x['id']}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"petites-{now.date().isoformat()}.json").write_text(json.dumps(lignes, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
