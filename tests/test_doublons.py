"""Contrôle anti-doublon des longues Odd Hunt (rapide, sans rendu)."""
import json
from pathlib import Path

import pytest

from intrus import doublons, longue, longue_publier


def _fiche(seed, tmp_path):
    hist = json.loads(longue_publier.HISTORY.read_text())
    png, sm = doublons.miniature(tmp_path / f"{seed}.png", seed)
    segs = longue.build(seed)
    titre, desc = longue_publier.metadata(seed, segs, hist)
    return doublons.fiche(seed, segs, titre, desc, png, 0, sm)


def test_repetition_bloquee():
    # la longue de Noël du 21/12 (graine 9) reprenait celles du 14, 16, 18 et 20/12 : elle doit être refusée
    fiches = [f for f in doublons.charger() if f["seed"] <= 9]
    pb = doublons.problemes(fiches[-1], fiches[:-1])
    assert any("grilles déjà montrées" in p for p in pb)
    assert any("même musique" in p for p in pb)
    assert any("emojis déjà dans" in p for p in pb)
    assert any("description" in p for p in pb)


def test_copie_bloquee(tmp_path):
    f = _fiche(12, tmp_path)
    assert doublons.problemes({**f, "seed": 13}, [f])


def test_noel_24_neuve(tmp_path):
    f = _fiche(12, tmp_path)
    passees = [p for p in doublons.charger() if p["seed"] < 10]
    assert doublons.problemes(f, passees) == []
    assert not set(f["grilles"]) & {g for p in passees for g in p["grilles"]}


def test_zoom_reponses_distinctes():
    for seed in range(10, 22):
        for s in longue.build(seed):
            if s.kind == "zoom":
                assert len({longue.ename(c) for c in s.data["choices"]}) == 3


def test_historique_rate(tmp_path, monkeypatch):
    # longue envoyée mais historique pas enregistré : elle est rattrapée, la graine n'est pas refaite
    monkeypatch.setattr(doublons, "REGISTRE", tmp_path / "r.json")
    hist = {"videos": [{"seed": 9, "video_id": "a", "title": "x"}]}
    v = {"id": "b", "title": "Find the ODD One Out - Ocean Edition 🐠 Crab, Seal, Whale & More | 36 Levels",
         "at": "2026-12-22T11:08:00Z", "publish_at": "2026-12-22T18:30:00Z", "duration": 600}
    assert longue_publier.rattraper(hist, [v], tmp_path) == ["b"]
    assert hist["videos"][-1]["seed"] == 10 and hist["videos"][-1]["day"] == "2026-12-22"
    assert doublons.charger()[-1]["titre"] == v["title"]
    assert longue_publier.rattraper(hist, [v], tmp_path) == []
    with pytest.raises(SystemExit):
        longue_publier.rattraper(hist, [{**v, "id": "c"}], tmp_path)
