"""Interface en ligne de commande.

    python -m etsi run --dry-run          # test complet sans aucune clé
    python -m etsi run                    # génération + upload (selon publish.mode)
    python -m etsi run --no-upload        # génération seule
    python -m etsi run --question "Et si la Lune disparaissait ?"
    python -m etsi topic                  # affiche le prochain sujet
    python -m etsi publish VIDEO_ID [SHORT_ID]   # passe des vidéos privées en public
"""

from __future__ import annotations

import argparse
import json
import sys

from .config import load_config
from .utils import setup_logging


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="etsi", description="Chaîne YouTube « Et si… ? » automatisée")
    parser.add_argument("--config", default=None, help="chemin vers config.yaml")
    parser.add_argument("-v", "--verbose", action="store_true")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run", help="générer (et publier) une vidéo")
    p_run.add_argument("--dry-run", action="store_true", help="aucun appel API : script, voix et images factices")
    p_run.add_argument("--no-upload", action="store_true", help="ne pas envoyer sur YouTube")
    p_run.add_argument("--question", help="imposer le sujet")
    p_run.add_argument("--language", choices=["fr", "en"], help="surcharger la langue")
    p_run.add_argument("--mode", choices=["review", "auto", "manual"], help="surcharger publish.mode")
    p_run.add_argument("--output", default="output")
    p_run.add_argument("--resume", help="terminer un run déjà préparé (dossier output/…)")

    p_topic = sub.add_parser("topic", help="afficher le prochain sujet")
    p_topic.add_argument("--dry-run", action="store_true")

    p_pub = sub.add_parser("publish", help="rendre publiques des vidéos validées")
    p_pub.add_argument("video_ids", nargs="+")

    args = parser.parse_args(argv)
    setup_logging(args.verbose)
    cfg = load_config(args.config)

    if args.cmd == "run":
        if args.language:
            cfg["channel"]["language"] = args.language
        if args.mode:
            cfg["publish"]["mode"] = args.mode
        from .pipeline import run_pipeline

        result = run_pipeline(cfg, dry_run=args.dry_run, upload=not args.no_upload,
                              question=args.question, output_root=args.output,
                              resume=args.resume)
        print(json.dumps({k: result[k] for k in ("run_dir", "title", "video_id", "short_id", "status")},
                         ensure_ascii=False, indent=2))
    elif args.cmd == "topic":
        from .topics import choose_topic

        print(choose_topic(cfg, dry_run=args.dry_run))
    elif args.cmd == "publish":
        from .youtube import set_public

        from .topics import mark_published

        ids = [v for v in args.video_ids if v and v != "null"]
        set_public(ids)
        mark_published(cfg, ids)
    return 0


if __name__ == "__main__":
    sys.exit(main())
