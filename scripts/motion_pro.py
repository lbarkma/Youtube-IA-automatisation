"""Applique le mouvement « pro » à un SPEC déjà écrit (re-rendu d'un ancien Short sans repayer la voix).
Usage : python scripts/motion_pro.py spec.json voix.wav sortie.json   (cf. etsi/motion.py)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.motion import apply_pro  # noqa: E402

if __name__ == "__main__":
    spec_f, wav, out = sys.argv[1:4]
    spec = apply_pro(json.load(open(spec_f)), wav)
    json.dump(spec, open(out, "w"), ensure_ascii=False)
    print(f"{out} : {len(spec['beats'])} mots, {len(spec['env'])} échantillons de voix")
