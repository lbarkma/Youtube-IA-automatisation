"""Obtenir le refresh token YouTube SANS rien installer, via GitHub Actions.

Utilisé par le workflow « Obtenir le refresh token YouTube » (.github/workflows/youtube-token.yml) :

1. Lancer le workflow sans rien remplir → le résumé du run affiche un lien d'autorisation Google.
2. Ouvrir ce lien, choisir le compte de la chaîne, accepter. Le navigateur arrive sur une page
   « localhost » qui ne se charge pas : c'est normal. Copier l'adresse complète de cette page.
3. Relancer le workflow en collant cette adresse dans le champ « code ».
   Le résumé du run affiche le refresh token, à copier dans le secret YOUTUBE_REFRESH_TOKEN.
   (Supprime ensuite ce run : Actions > le run > « … » > Delete workflow run.)

Le secret YOUTUBE_CLIENT_SECRET_JSON doit contenir le JSON du client OAuth « Application de bureau ».
"""

from __future__ import annotations

import json
import os
import sys
from urllib.parse import parse_qs, unquote, urlencode, urlparse

import requests

REDIRECT_URI = "http://localhost:8765"
SCOPES = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube"


def client_from_env() -> dict:
    raw = os.environ.get("YOUTUBE_CLIENT_SECRET_JSON", "").strip()
    if not raw:
        sys.exit("Secret YOUTUBE_CLIENT_SECRET_JSON absent.")
    data = json.loads(raw)
    return data.get("installed") or data.get("web") or data


def auth_url(client_id: str) -> str:
    return "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode({
        "client_id": client_id,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": SCOPES,
        "access_type": "offline",
        "prompt": "consent",
    })


def extract_code(value: str) -> str:
    value = value.strip()
    if value.startswith("http"):
        params = parse_qs(urlparse(value).query)
        if "error" in params:
            sys.exit(f"Google a renvoyé une erreur : {params['error'][0]}")
        if "code" not in params:
            sys.exit("Pas de paramètre « code » dans l'adresse collée.")
        return params["code"][0]
    return unquote(value)


def summary(text: str) -> None:
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)


def main() -> int:
    client = client_from_env()
    value = os.environ.get("AUTH_CODE", "").strip()
    if not value:
        summary("## Étape 1 : autoriser la chaîne\n\n"
                f"[👉 Ouvrir l'autorisation Google]({auth_url(client['client_id'])})\n\n"
                "Choisis le compte de la chaîne et accepte (si Google affiche « application non validée » : "
                "*Paramètres avancés* > *Accéder à…*). Tu arrives sur une page **localhost** qui ne se charge pas : "
                "copie son adresse complète, puis relance ce workflow en la collant dans le champ **code** "
                "(dans les 10 minutes).")
        return 0

    resp = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "code": extract_code(value),
        "client_id": client["client_id"],
        "client_secret": client["client_secret"],
        "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code",
    })
    data = resp.json()
    if resp.status_code != 200 or "refresh_token" not in data:
        summary(f"## ❌ Échec\n\n`{data.get('error')}` : {data.get('error_description', '')}\n\n"
                "Le code n'est valable que 10 minutes et une seule fois : relance l'étape 1.")
        return 1
    token = data["refresh_token"]
    # Pas de ::add-mask:: : GitHub masquerait aussi la valeur dans le résumé.
    # Le token n'est jamais imprimé dans les logs, seulement dans le résumé du run.
    summary("## ✅ Refresh token obtenu\n\n"
            "Copie la valeur ci-dessous dans le secret **YOUTUBE_REFRESH_TOKEN** "
            "(Settings > Secrets and variables > Actions), puis **supprime ce run** "
            "(bouton « … » en haut à droite > Delete workflow run).\n\n"
            f"```\n{token}\n```\n\n"
            "Tant que l'application OAuth est en mode « Test », ce token expire au bout de 7 jours : "
            "il suffira de refaire ces deux étapes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
