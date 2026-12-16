import datetime as dt
import json

import pytest

from maths.publier import build_body, is_due, load_meta, next_episode


def _ep(racine, nom, meta, publie=None):
    d = racine / "episodes" / nom
    d.mkdir(parents=True)
    (d / "short.mp4").write_bytes(b"x")
    (d / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    if publie:
        (d / "video_id.txt").write_text(f"abc {publie}\n", encoding="utf-8")
    return d


def test_file_un_par_jour(tmp_path):
    _ep(tmp_path, "01_a", {"titre": "t", "description": "d"}, publie="2027-01-05")
    _ep(tmp_path, "02_b", {"titre": "t", "description": "d"})
    assert next_episode(tmp_path).name == "02_b"
    jour = dt.datetime(2027, 1, 5, 18, tzinfo=dt.timezone.utc)
    assert not is_due(tmp_path, jour)
    assert not is_due(tmp_path, jour.replace(day=6, hour=10))
    assert is_due(tmp_path, jour.replace(day=6))


def test_corps_programme_et_francais(tmp_path):
    ep = _ep(tmp_path, "01_a", {"titre": "Dérivée #Shorts", "description": "d", "tags": ["dérivée", "maths"],
                                "publish_at": "2027-01-10T17:00:00Z"})
    body = build_body(load_meta(ep))
    assert body["status"]["privacyStatus"] == "private"
    assert body["status"]["publishAt"] == "2027-01-10T17:00:00Z"
    assert body["status"]["containsSyntheticMedia"] is False
    assert body["snippet"]["categoryId"] == "27" and body["snippet"]["defaultLanguage"] == "fr"
    assert body["snippet"]["tags"].count("maths") == 1


def test_meta_invalide(tmp_path):
    ep = _ep(tmp_path, "01_a", {"titre": "x" * 101, "description": "d"})
    with pytest.raises(ValueError):
        load_meta(ep)
