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


def test_noel_neuve(tmp_path):
    f = _fiche(13, tmp_path)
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


def test_debut_direct():
    # 23/12 : niveau 1 jouable à 0 s, 3 niveaux courts, mini-jeu après le niveau 2 ; les longues publiées ne changent pas
    segs = longue.build(11)
    assert [s.kind for s in segs[:2]] == ["level", "level"] and segs[2].kind in longue.DRAW
    assert segs[0].t0 == 0 and [round(s.dur, 1) for s in segs if s.kind == "level"][:4] == [7.6, 7.6, 7.6, 9.6]
    chaps = longue.chapters(segs)
    assert chaps[0] == (0.0, "Easy (Levels 1-9)") and all(b[0] - a[0] >= 10 for a, b in zip(chaps, chaps[1:]))
    assert longue.build(10)[0].kind == "intro"


def test_chiffres_un_jour_sur_deux(tmp_path):
    # 23/12 : jamais deux fois de suite le même jeu ; la réponse des questions est toujours proposée, une seule fois
    from intrus import themes_longue
    jeux = [bool(themes_longue.for_seed(s).get("glyphes")) for s in range(11, 60)]
    assert all(a != b for a, b in zip(jeux, jeux[1:]))
    f = _fiche(12, tmp_path)
    assert doublons.problemes(f) == []
    for seed in (12, 14, 16, 18):
        for s in longue.build(seed):
            d = s.data
            if s.kind in ("math", "next"):
                assert d["opts"].count(d["rep"]) == 1 and len(set(d["opts"])) == 3
            if s.kind == "missing":
                assert len(d["items"]) == (25 if d["mot"] == "LETTER" else 23)
                assert d["manque"].split(":")[1] not in {i[0].split(":")[1] for i in d["items"]}


def test_legumes_apres_noel(tmp_path):
    # 24/12 : édition légumes (graine 15), tous les emojis existent et les pluriels sont justes
    from intrus import themes_longue
    th = themes_longue.for_seed(15)
    assert th["name"] == "Vegetables" and all((longue.EMO_DIR / f"{e}.png").exists() for e in th["pool"])
    assert [longue.plural(w) for w in ("TOMATO", "BEANS", "CARROT")] == ["TOMATOES", "BEANS", "CARROTS"]
    assert doublons.problemes(_fiche(15, tmp_path)) == []


def test_premier_mini_jeu_apres_le_niveau_4():
    # 25/12 : dès la graine 15, 4 niveaux d'affilée puis un mini-jeu court ; les longues d'avant ne changent pas
    for seed in range(15, 25):
        segs = longue.build(seed)
        assert [s.kind for s in segs[:4]] == ["level"] * 4 and segs[4].kind in longue.MINIS_COURTS and segs[4].dur <= 14
    assert longue.build(13)[2].kind == "pair" and longue.build(14)[2].kind in longue.DRAW
