from pathlib import Path
"""Test de bout en bout sans clé API (nécessite ffmpeg)."""

import json
import shutil

import pytest

from etsi.config import load_config
from etsi.pipeline import run_pipeline
from etsi.utils import media_duration


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg requis")
@pytest.mark.parametrize("lang,animate", [("fr", True), ("en", False)])
def test_full_dry_run(tmp_path, lang, animate):
    cfg = load_config(environ={})
    cfg["channel"]["language"] = lang
    cfg["video"]["long"] = {"width": 640, "height": 360}
    cfg["video"]["short"] = {"width": 360, "height": 640}
    cfg["video"]["fps"] = 15
    cfg["visuals"]["animate"]["enabled"] = animate
    cfg["topics"]["ideas_file"] = str(tmp_path / "idees.txt")
    cfg["topics"]["history_file"] = str(tmp_path / "history.json")

    result = run_pipeline(cfg, dry_run=True, output_root=str(tmp_path / "out"))
    meta = json.loads((tmp_path / "out" / "latest.json").read_text())
    assert meta["status"] == "generated"
    for key in ("long", "short", "thumbnail"):
        assert (tmp_path / "out").exists() and result["files"][key]
    assert abs(media_duration(result["files"]["long"]) - result["durations"]["long"]) < 1.0
    assert not (tmp_path / "history.json").exists()  # le dry-run ne consomme pas de sujet
    sheet = (Path(result["run_dir"]) / "a_copier.txt").read_text(encoding="utf-8")
    assert result["title"] in sheet and result["short_title"] in sheet
