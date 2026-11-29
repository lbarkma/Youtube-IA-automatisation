"""Moteur 3D : bibliothèque à jour et détection de ce qui manque."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from etsi.anim import build_spec
from etsi.anim3d import library, missing_elements
from etsi.models import AnimShot, AudioSegment, WordTiming

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(not shutil.which("node"), reason="node absent")
def test_library_json_a_jour(tmp_path):
    """library.json doit refléter les fichiers lib/*.js (relancer node etsi/anim3d/catalog.mjs après un ajout)."""
    before = (ROOT / "etsi/anim3d/library.json").read_text(encoding="utf-8")
    try:
        subprocess.run(["node", "etsi/anim3d/catalog.mjs"], cwd=ROOT, check=True, capture_output=True)
        after = (ROOT / "etsi/anim3d/library.json").read_text(encoding="utf-8")
    finally:
        (ROOT / "etsi/anim3d/library.json").write_text(before, encoding="utf-8")
    assert json.loads(before) == json.loads(after), "library.json pas à jour : lancer node etsi/anim3d/catalog.mjs"


def test_bibliotheque_de_base():
    lib = library()
    for s in ("car", "elevator", "bedroom", "school", "cafeteria", "street"):
        assert s in lib["sets"]
    for r in ("hero", "girl", "friend", "mom", "teacher"):
        assert r in lib["roles"]


def test_elements_manquants_et_spec_3d():
    seg = AudioSegment(path="x.wav", duration=4.0, words=[WordTiming(word="Salut", start=0, end=0.5)])
    shots = [[AnimShot(bg="car", chars=[{"role": "hero", "action": "drive"}, {"role": "girl", "action": "talk"}]),
              AnimShot(bg="piscine", chars=[{"role": "maitre_nageur", "action": "wave", "holding": "skateboard"}])]]
    spec = build_spec("Test", [seg], [0.0], 4.0, shots, [[]], 1920, 1080, engine="3d")
    assert spec["engine"] == "3d"
    assert missing_elements(spec) == ["décor : piscine", "personnage : maitre_nageur", "objet : skateboard"]


def test_garde_fou_credits():
    from etsi.credits import check
    now = 1_000_000.0
    ok, msg = check(14, {"character_count": 90_000, "character_limit": 100_000, "next_character_count_reset_unix": now + 5 * 86400}, now)
    assert not ok and "STOP" in msg
    ok, _ = check(14, {"character_count": 0, "character_limit": 100_000, "next_character_count_reset_unix": now + 5 * 86400}, now)
    assert ok


def test_plans_cales_sur_les_mots():
    """Chaque plan apparaît quand la voix dit les mots qu'il illustre (champ says)."""
    from etsi.anim import align_shots
    from etsi.models import AnimShot, WordTiming

    txt = "Malik se lève de son lit. Il pose sa manette. Ta mère l'appelle. « Malik, il est chez toi ? »"
    ws = [WordTiming(word=w, start=i * 0.4, end=i * 0.4 + 0.3) for i, w in enumerate(txt.split())]
    plan = [AnimShot(bg="bedroom", says="Malik se lève de"), AnimShot(bg="bedroom", says="Il pose sa manette"),
            AnimShot(bg="kitchen", says=""), AnimShot(bg="kitchen", says="Ta mère l'appelle."),
            AnimShot(bg="kitchen", says="« Malik, il est")]
    spans, found = align_shots(plan, ws, 0.0, len(ws) * 0.4)
    assert found == 4
    assert abs(spans[1][0] - (6 * 0.4 - 0.12)) < 1e-6          # « Il pose » = 7e mot
    assert abs(spans[3][0] - (10 * 0.4 - 0.12)) < 1e-6         # « Ta mère »
    assert spans[1][1] <= spans[3][0] and spans[2][0] < spans[2][1]
    assert all(b - a >= 0.69 for a, b in spans)
    # sans says : découpage régulier comme avant
    spans2, found2 = align_shots([AnimShot(bg="x"), AnimShot(bg="x")], ws, 0.0, 8.0)
    assert found2 == 0 and len(spans2) == 2
