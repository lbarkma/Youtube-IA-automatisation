"""Longues françaises récentes qui marchent sur de PETITES chaînes (YouTube Data API, lecture seule).

Cherche des vidéos de plus de 4 min publiées récemment, garde les chaînes francophones sous un plafond
d'abonnés et classe par « vues / abonnés ». Le tableau sort dans le journal du job et dans
data/veille-longues/petites-AAAA-MM-JJ.json.
Coût : 100 unités de quota par recherche (une par requête et par durée), le reste est négligeable.
Usage : python scripts/veille_petites_chaines.py [--jours 60] [--max-abonnes 30000] [--min-vues 10000]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from etsi.youtube import _client  # noqa: E402
from scripts.veille_longues import duree_s  # noqa: E402

REQUETES = [
    "et si tu histoire animée", "et si tu pouvais voir au-dessus de la tête", "dessin animé histoire française et si",
    "combien de temps il te reste histoire animée", "histoire animée famille grand-mère", "tu te réveilles histoire animée",
    "histoire animée émouvante", "imagine si tu histoire dessin animé",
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
            "id": v["id"], "titre": s["title"], "chaine": s["channelTitle"], "abonnes": ab, "vues": vues,
            "vues_par_abonne": round(vues / max(ab, 100), 1), "publie": s["publishedAt"][:10],
            "duree_min": round(duree_s(v["contentDetails"]["duration"]) / 60, 1),
            "chaine_creee": c["snippet"]["publishedAt"][:10], "videos_chaine": int(c["statistics"].get("videoCount", 0)),
            "likes": int(v["statistics"].get("likeCount", 0)), "langue": langue, "requete": trouvees[v["id"]],
        })
    lignes.sort(key=lambda x: -x["vues"])
    print(f"{len(ids)} vidéos trouvées, {len(lignes)} gardées")
    for x in lignes:
        print(f"{x['vues']:>9} | {x['abonnes']:>6} ab | x{x['vues_par_abonne']:<6} | {x['duree_min']:>5} min | {x['publie']} | "
              f"née {x['chaine_creee']} ({x['videos_chaine']} v) | {x['langue'] or '?':<5} | {x['chaine']} | {x['titre']} | {x['id']}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"petites-{now.date().isoformat()}.json").write_text(json.dumps(lignes, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
