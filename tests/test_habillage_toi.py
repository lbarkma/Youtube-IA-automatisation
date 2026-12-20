"""20/12 : habillage 2D façon TOI (scripts/blender/habillage_toi.py)."""
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "blender"))
import habillage_toi as h   # noqa: E402


def test_chaque_habillage_garde_la_taille_et_change_l_image():
    im = Image.new("RGB", (960, 540), (120, 160, 90))
    for c in ({"type": "cartouche", "texte": "5 ans"}, {"type": "lecture"}, {"type": "filme"},
              {"type": "abonnement"}, {"type": "pensee"}):
        c.update(t0=0.0, t1=4.0)
        out = h.habiller(im.copy(), 1.0, [c])
        assert out.size == im.size
        assert out.tobytes() != im.tobytes(), c["type"]


def test_hors_plage_rien_ne_change():
    im = Image.new("RGB", (640, 360), (10, 20, 30))
    assert h.habiller(im.copy(), 9.0, [{"type": "cartouche", "texte": "x", "t0": 0, "t1": 4}]).tobytes() == im.tobytes()
