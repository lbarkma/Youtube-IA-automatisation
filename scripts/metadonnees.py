"""Descriptions et tags YouTube : relever ceux d'une chaîne modèle, corriger ceux d'une vidéo Ifstorm déjà envoyée.

    python scripts/metadonnees.py .github/metadonnees.json

{"releve": [{"chaine": "@TOI-Histoire", "nombre": 30}],
 "maj": [{"video_id": "…", "title": "… (facultatif)", "description": "…", "tags": ["…"], "localizations": {"en": {"title", "description"}}}]}

Le relevé est en lecture seule (sortie : lignes « RELEVE {json} » du journal). La mise à jour ne touche qu'à la description, aux tags, aux
textes traduits et, seulement si « title » est donné, au titre : miniature, heure de sortie, visibilité et pistes audio restent tels quels.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from etsi.youtube import _client  # noqa: E402

IFSTORM_ID = "UCc55yM4YpiYJ27maslVofgA"
MODIFIABLES = ("title", "description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage")


def relever(yt, chaine: str, nombre: int) -> list[dict]:
    c = yt.channels().list(part="snippet,contentDetails,brandingSettings", forHandle=chaine).execute()["items"][0]
    print(f"{chaine} : mots-clés de la chaîne = {c['brandingSettings']['channel'].get('keywords', '(aucun)')}")
    ids, page = [], None
    while len(ids) < nombre:
        r = yt.playlistItems().list(part="contentDetails", playlistId=c["contentDetails"]["relatedPlaylists"]["uploads"],
                                    maxResults=50, pageToken=page).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        page = r.get("nextPageToken")
        if not page:
            break
    videos = []
    for k in range(0, min(nombre, len(ids)), 50):
        videos += yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids[k:min(k + 50, nombre)])).execute()["items"]
    return [dict(chaine=chaine, id=v["id"], date=v["snippet"]["publishedAt"], titre=v["snippet"]["title"],
                 vues=int(v["statistics"].get("viewCount", 0)), duree=v["contentDetails"]["duration"],
                 description=v["snippet"]["description"], tags=v["snippet"].get("tags", []),
                 categorie=v["snippet"].get("categoryId"), langue=v["snippet"].get("defaultLanguage")) for v in videos]


def nouveau_corps(video: dict, maj: dict) -> dict:
    """Corps complet de videos.update : l'API efface tout champ absent, donc on repart de ce qui est en ligne."""
    snippet = {k: video["snippet"][k] for k in MODIFIABLES if k in video["snippet"]}
    snippet.update({k: maj[k] for k in ("title", "description", "tags") if k in maj})
    if not 0 < len(snippet["title"]) <= 100:
        raise SystemExit("Titre vide ou trop long : 100 caractères au plus.")
    if sum(len(t) + (2 if " " in t else 0) + 1 for t in snippet.get("tags", [])) > 500:
        raise SystemExit("Tags trop longs : 500 caractères au plus.")
    corps = {"id": video["id"], "snippet": snippet}
    if maj.get("localizations"):
        en_ligne, neuf = video.get("localizations", {}), dict(maj["localizations"])
        if "en" in neuf and "en-US" in en_ligne:   # copie ajoutée par YouTube avec le doublage auto : elle garderait l'ancien titre (31/12)
            neuf.setdefault("en-US", neuf["en"])
        corps["localizations"] = {**en_ligne, **neuf}
    return corps


def mettre_a_jour(yt, maj: dict) -> None:
    lire = lambda: yt.videos().list(part="snippet,status,localizations", id=maj["video_id"]).execute().get("items", [])
    avant = lire()
    if not avant or avant[0]["snippet"]["channelId"] != IFSTORM_ID:
        raise SystemExit(f"{maj['video_id']} introuvable sur Ifstorm")
    corps = nouveau_corps(avant[0], maj)
    yt.videos().update(part=",".join(k for k in corps if k != "id"), body=corps).execute()
    for _ in range(12):   # juste après l'envoi, l'API rend encore l'ancienne version (28/12)
        v = lire()[0]
        if all(v["snippet"][k].strip() == corps["snippet"][k].strip() for k in ("title", "description")):
            break
        time.sleep(10)
    else:
        print("ATTENTION : l'API montre encore l'ancienne version, vérifier dans Studio.")
    print(f"{v['id']} : titre = « {v['snippet']['title']} » (avant : « {avant[0]['snippet']['title']} »), sortie = "
          f"{v['status'].get('publishAt')} ({v['status']['privacyStatus']}), langues = {sorted(v.get('localizations', {}))}")
    print("tags :", v["snippet"].get("tags"))
    print(v["snippet"]["description"])


def main(chemin: Path) -> None:
    demande = json.loads(chemin.read_text(encoding="utf-8"))
    yt = _client()
    releve = [v for r in demande.get("releve", []) for v in relever(yt, r["chaine"], int(r.get("nombre", 30)))]
    if releve:
        for v in releve:   # une vidéo par ligne, à relire dans le journal du job
            print("RELEVE", json.dumps(v, ensure_ascii=False))
    for m in demande.get("maj", []):
        mettre_a_jour(yt, m)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
