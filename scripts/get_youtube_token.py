"""Obtenir le refresh token YouTube (à lancer sur ton ordinateur).

Prérequis : le JSON du client OAuth « Application de bureau » téléchargé depuis Google Cloud
(c'est le même contenu que le secret GitHub YOUTUBE_CLIENT_SECRET_JSON).

    pip install google-auth-oauthlib
    python scripts/get_youtube_token.py                         # lit ./client_secret.json
    python scripts/get_youtube_token.py --client-secret ~/Téléchargements/client_secret_xxx.json
    YOUTUBE_CLIENT_SECRET_JSON='{"installed": …}' python scripts/get_youtube_token.py

Un navigateur s'ouvre : connecte-toi avec le compte Google propriétaire de la chaîne
(il doit figurer dans les « utilisateurs test » tant que l'appli est en mode Test),
choisis la chaîne, accepte. Le script affiche le refresh token à mettre dans le secret
GitHub YOUTUBE_REFRESH_TOKEN.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
]


def load_client_config(path: str) -> dict | None:
    raw = os.environ.get("YOUTUBE_CLIENT_SECRET_JSON", "").strip()
    if raw:
        return json.loads(raw)
    p = Path(path).expanduser()
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--client-secret", default="client_secret.json", help="chemin du JSON OAuth (Application de bureau)")
    parser.add_argument("--port", type=int, default=0, help="port local pour le retour OAuth (0 = automatique)")
    args = parser.parse_args()

    config = load_client_config(args.client_secret)
    if not config:
        print(f"JSON OAuth introuvable ({args.client_secret}). Télécharge-le depuis Google Cloud > Identifiants,\n"
              "ou passe-le via la variable d'environnement YOUTUBE_CLIENT_SECRET_JSON.")
        return 1
    if "installed" not in config:
        print("⚠️  Ce JSON n'est pas un client « Application de bureau » (clé 'installed' absente).\n"
              "   Crée un ID client OAuth de type « Application de bureau » : c'est celui qui fonctionne ici.")
        return 1
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError:
        print("Installe d'abord la dépendance : pip install google-auth-oauthlib")
        return 1

    flow = InstalledAppFlow.from_client_config(config, SCOPES)
    # access_type=offline + prompt=consent garantissent qu'un refresh token est renvoyé
    creds = flow.run_local_server(port=args.port, access_type="offline", prompt="consent", open_browser=True)
    if not creds.refresh_token:
        print("Aucun refresh token reçu. Révoque l'accès sur https://myaccount.google.com/permissions et relance.")
        return 1

    print("\n✅ Autorisation réussie.\n")
    print("Secret GitHub à créer ou mettre à jour (Settings > Secrets and variables > Actions) :\n")
    print(f"YOUTUBE_REFRESH_TOKEN = {creds.refresh_token}\n")
    print("Le secret YOUTUBE_CLIENT_SECRET_JSON doit contenir le JSON complet du client (déjà fait si tu l'as créé).\n")
    print("ℹ️  À savoir tant que l'application OAuth est en mode « Test » et non auditée :")
    print("   • Google invalide ce refresh token au bout de 7 jours : relance ce script chaque semaine")
    print("     et mets à jour YOUTUBE_REFRESH_TOKEN (ou passe l'appli « En production » pour en finir).")
    print("   • YouTube verrouille en PRIVÉ les vidéos envoyées par l'API tant que le projet n'a pas")
    print("     passé l'audit « YouTube API Services » (voir README, étape 4).")
    print("\n⚠️  Ne commite jamais le JSON OAuth ni ce token (client_secret*.json est dans .gitignore).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
