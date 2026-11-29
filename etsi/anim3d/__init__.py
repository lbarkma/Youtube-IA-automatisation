"""Moteur d'animation 3D « toon » des vidéos longues (style des vidéos TOI) : etsi/anim3d/engine3d.html.

Il lit le même SPEC que le moteur 2D (plans AnimShot) et le rend avec three.js (render3d.js).
C'est une BIBLIOTHÈQUE qui grandit : décors (lib/sets.js), personnages (lib/chars.js), objets (lib/props.js).
Ce qu'un script demande et que la bibliothèque ne connaît pas encore est listé dans « *_a_ajouter_moteur3d.txt »
(le rendu utilise un repli en attendant) ; après un ajout, lancer `node etsi/anim3d/catalog.mjs`.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from ..utils import log

HERE = Path(__file__).parent
# actions dessinées par lib/chars.js (pose) en plus de celles du moteur 2D
ACTIONS_3D = {"drive", "nervous", "blush"}


@lru_cache(maxsize=1)
def library() -> dict:
    return json.loads((HERE / "library.json").read_text(encoding="utf-8"))


def missing_elements(spec: dict) -> list[str]:
    """Décors / personnages / objets demandés par le SPEC qui n'existent pas encore dans la bibliothèque 3D."""
    lib = library()
    sets = set(lib["sets"]) | set(lib["set_aliases"])
    roles = set(lib["roles"]) | set(lib["role_aliases"])
    props = set(lib["props"]) | set(lib["prop_aliases"])
    out: dict[str, None] = {}
    for s in spec.get("shots", []):
        if s.get("bg") and s["bg"] not in sets:
            out[f"décor : {s['bg']}"] = None
        for c in s.get("chars", []):
            if c.get("role") and c["role"] not in roles:
                out[f"personnage : {c['role']}"] = None
            if c.get("holding") and c["holding"] not in props:
                out[f"objet : {c['holding']}"] = None
        for it in s.get("items", []):
            if it.get("name") and it["name"] not in props:
                out[f"objet : {it['name']}"] = None
    return list(out)


def report_missing(spec: dict, path: Path) -> list[str]:
    miss = missing_elements(spec)
    if miss:
        path.write_text("À ajouter au moteur 3D (un repli est utilisé en attendant) :\n" + "\n".join(f"- {m}" for m in miss) + "\n",
                        encoding="utf-8")
        log.warning("Moteur 3D : %d élément(s) à ajouter à la bibliothèque : %s", len(miss), ", ".join(miss))
    return miss
