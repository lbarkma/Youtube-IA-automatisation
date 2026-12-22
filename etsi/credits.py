"""Garde-fou crédits ElevenLabs : vérifie qu'une vidéo longue tient dans le forfait SANS priver les Shorts du mois.

    python -m etsi.credits --minutes 14        → écrit le bilan (et dans le résumé GitHub), code 1 si ça ne tient pas

Estimation : ~1 crédit par caractère (multilingual v2) ; ~1 650 caractères par minute de narration rapide ;
réserve = 1 Short par jour (~1 400 caractères) jusqu'au renouvellement des crédits.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import requests

CHARS_PER_MIN = 1650
SHORT_CHARS = 1400


def subscription(key: str) -> dict:
    r = requests.get("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": key}, timeout=30)
    r.raise_for_status()
    return r.json()


def check(minutes: float, sub: dict, now: float | None = None) -> tuple[bool, str]:
    now = now or time.time()
    used, limit = int(sub.get("character_count", 0)), int(sub.get("character_limit", 0))
    left = max(0, limit - used)
    reset = sub.get("next_character_count_reset_unix") or now
    days = max(0, int((reset - now) // 86400) + 1)
    need = int(minutes * CHARS_PER_MIN) + SHORT_CHARS          # vidéo longue + son Short
    reserve = days * SHORT_CHARS
    ok = left >= need + reserve
    reset_txt = time.strftime("%d/%m/%Y", time.localtime(reset))
    msg = (f"Crédits ElevenLabs : {left:,} restants sur {limit:,} (renouvellement le {reset_txt}, dans {days} j).\n"
           f"Vidéo longue de {minutes:g} min ≈ {need:,} crédits ; réserve Shorts ({days} × {SHORT_CHARS:,}) = {reserve:,}.\n"
           + ("OK : la vidéo tient sans bloquer les Shorts." if ok else
              f"STOP : il manque ~{need + reserve - left:,} crédits. La voix n'est pas générée (rien n'est dépensé)."))
    return ok, msg.replace(",", " ")


def check_lignes(path: str, reserve: int, sub: dict) -> tuple[bool, str]:
    """Coût exact d'un Short écrit dans un lignes.json (lignes pas encore générées), en gardant « reserve » crédits."""
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    faites = Path(spec["dossier"]) / "voix"
    need = sum(len(l[2]) for l in spec["lignes"] if not (faites / f"{l[0]}.mp3").exists())
    left = max(0, int(sub.get("character_limit", 0)) - int(sub.get("character_count", 0)))
    ok = left - need >= reserve
    return ok, (f"Crédits ElevenLabs : {left} restants. {path} = {need} crédits ; à garder pour les autres chaînes = {reserve}.\n"
                + (f"OK : il restera {left - need} crédits." if ok else
                   f"STOP : il manque {need + reserve - left} crédits. La voix n'est pas générée (rien n'est dépensé)."))


def main() -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--minutes", type=float)
    g.add_argument("--lignes", help="lignes.json d'un Short : compte ses vrais caractères")
    ap.add_argument("--reserve", type=int, default=2000, help="avec --lignes : crédits à laisser aux autres chaînes")
    ap.add_argument("--force", action="store_true", help="continuer même si la réserve des Shorts est entamée")
    a = ap.parse_args()
    key = os.environ.get("ELEVENLABS_API_KEY", "")
    if not key:
        print("Pas de clé ElevenLabs : vérification ignorée.")
        return 0
    sub = subscription(key)
    ok, msg = check_lignes(a.lignes, a.reserve, sub) if a.lignes else check(a.minutes, sub)
    print(msg)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("### Crédits ElevenLabs\n" + msg.replace("\n", "  \n") + "\n")
    return 0 if ok or a.force else 1


if __name__ == "__main__":
    sys.exit(main())
