"""Obtenir le refresh token YouTube (à lancer UNE fois, sur ton ordinateur).

Prérequis : avoir téléchargé le fichier OAuth « Application de bureau » depuis Google Cloud
(voir README, étape 4) et l'avoir enregistré sous le nom client_secret.json à la racine du dépôt.

    pip install google-auth-oauthlib
    python scripts/get_youtube_token.py                # ou : --client-secret chemin/vers/fichier.json

Un navigateur s'ouvre : connecte-toi avec le compte Google propriétaire de la chaîne,
choisis la chaîne si on te le demande, accepte. Le script affiche ensuite les 3 valeurs
à copier dans les secrets GitHub.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--client-secret", default="client_secret.json")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()

    path = Path(args.client_secret)
    if not path.exists():
        print(f"Fichier introuvable : {path}. Télécharge-le depuis Google Cloud (Identifiants > ID client OAuth).")
        return 1
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError:
        print("Installe d'abord la dépendance : pip install google-auth-oauthlib")
        return 1

    flow = InstalledAppFlow.from_client_secrets_file(str(path), SCOPES)
    # access_type=offline + prompt=consent garantissent qu'un refresh token est renvoyé
    creds = flow.run_local_server(port=args.port, access_type="offline", prompt="consent",
                                  open_browser=True)
    if not creds.refresh_token:
        print("Aucun refresh token reçu. Révoque l'accès sur https://myaccount.google.com/permissions et relance.")
        return 1

    info = json.loads(path.read_text())
    client = info.get("installed") or info.get("web") or {}
    print("\n✅ Autorisation réussie. Ajoute ces 3 secrets dans GitHub (Settings > Secrets and variables > Actions) :\n")
    print(f"YOUTUBE_CLIENT_ID      = {client.get('client_id')}")
    print(f"YOUTUBE_CLIENT_SECRET  = {client.get('client_secret')}")
    print(f"YOUTUBE_REFRESH_TOKEN  = {creds.refresh_token}")
    print("\n⚠️  Ne commite jamais ces valeurs ni client_secret.json (déjà dans .gitignore).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
