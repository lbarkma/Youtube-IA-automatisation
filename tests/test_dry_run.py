from pathlib import Path
"""Test de bout en bout sans clé API (nécessite ffmpeg)."""

import json
import shutil

import pytest

from etsi.config import load_config
from etsi.pipeline import run_pipeline
from etsi.utils import media_duration


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg requis")
@pytest.mark.parametrize("lang,shorts_only", [("fr", True), ("en", False), ("en", True)])
def test_full_dry_run(tmp_path, lang, shorts_only):
    cfg = load_config(environ={})
    cfg["channel"]["language"] = lang
    cfg["voice"]["dub"]["enabled"] = True  # piste doublée testée quand la vidéo est en anglais
    cfg["video"]["long"] = {"width": 640, "height": 360}
    cfg["video"]["short"] = {"width": 360, "height": 640}
    cfg["video"]["fps"] = 15
    cfg["script"]["shorts_only"] = shorts_only
    cfg["topics"]["ideas_file"] = str(tmp_path / "idees.txt")
    cfg["topics"]["history_file"] = str(tmp_path / "history.json")

    result = run_pipeline(cfg, dry_run=True, output_root=str(tmp_path / "out"))
    meta = json.loads((tmp_path / "out" / "latest.json").read_text())
    assert meta["status"] == "generated"
    for key in ("short",) if shorts_only else ("long", "short", "thumbnail"):
        assert result["files"][key]
    if shorts_only:  # pas de miniature pour les Shorts (Bryan, 29/11)
        assert result["files"]["long"] is None and result["files"]["thumbnail"] is None
    else:
        assert abs(media_duration(result["files"]["long"]) - result["durations"]["long"]) < 1.0
    assert not (tmp_path / "history.json").exists()  # le dry-run ne consomme pas de sujet
    sheet = (Path(result["run_dir"]) / "a_copier.txt").read_text(encoding="utf-8")
    assert result["short_title"] in sheet and (shorts_only or result["title"] in sheet)
    assert "synthétique » = Non" in sheet
    if lang == "en":  # vidéo anglaise + piste française doublée, de la durée exacte de la vidéo
        dub = result["dub"]
        assert dub["language"] == "fr" and "VERSION FR" in sheet and "audio_fr_short.mp3" in sheet
        for kind in ("short",) if shorts_only else ("short", "long"):
            audio = result["files"][f"audio_{kind}"]
            assert abs(media_duration(audio) - result["durations"][kind]) < 0.15
            assert Path(result["files"][f"srt_fr_{kind}"]).read_text(encoding="utf-8").startswith("1\n")
    else:
        assert "dub" not in result
