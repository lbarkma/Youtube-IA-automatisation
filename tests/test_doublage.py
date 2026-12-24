import json

from etsi import doublage as D
from etsi.utils import media_duration, run


def _demande(tmp_path, duree=9.0):
    fond = tmp_path / "fond.wav"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=f=220", "-t", str(duree), "-af", "volume=0.05", fond])
    m = tmp_path / "minutage.json"
    m.write_text(json.dumps({"duree": duree, "lignes": [
        {"qui": "narr", "texte": "Dans cette ville, tout s'inverse à minuit.", "t0": 0.4, "t1": 3.0},
        {"qui": "lila", "texte": "Mon ballon !", "t0": 3.4, "t1": 4.2},
        {"qui": "narr", "texte": "Trois. Deux. Un.", "t0": 6.0, "t1": 8.0}]}))
    p = tmp_path / "demande.json"
    p.write_text(json.dumps({"nom": "essai", "lang": "es", "minutage": str(m), "fond": str(fond), "voix": {"lila": "F"}}))
    return p


def test_formats_de_minutage_et_creneaux():
    a, _ = D.lire_minutage([{"t": 1, "dur": 2, "who": "narr", "text": "a"}])
    b, duree = D.lire_minutage({"duration": 5, "lines": [{"start": 1, "end": 3, "who": "narr", "text": "a"}]})
    assert a == b and duree == 5
    assert D.creneaux(a, 5)[0] == 5 - 1 - 0.06


def test_credits_gardent_les_shorts_des_deux_chaines():
    sub = {"character_limit": 131000, "character_count": 0, "next_character_count_reset_unix": 30 * 86400}
    assert D.credits_ok(17000, sub, now=1)[0]
    assert not D.credits_ok(17000, {**sub, "character_count": 30000}, now=1)[0]


def test_piste_a_la_duree_exacte_de_la_video(tmp_path, monkeypatch):
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    assert D.main([str(_demande(tmp_path)), str(tmp_path / "out"), "--dry-run"]) == 0
    assert abs(media_duration(tmp_path / "out/essai_es.m4a") - 9.0) < 0.05
    assert "-->" in (tmp_path / "out/essai_es.srt").read_text()


def test_credits_insuffisants_aucune_voix(tmp_path, monkeypatch):
    monkeypatch.setenv("ELEVENLABS_API_KEY", "x")
    monkeypatch.setattr(D, "traduire", lambda *a: ["Hola.", "¡Mi globo!", "Tres."])
    monkeypatch.setattr("etsi.credits.subscription", lambda k: {"character_limit": 131000, "character_count": 128033})
    monkeypatch.setattr(D, "get_voice", lambda *a: (_ for _ in ()).throw(AssertionError("voix lancée")))
    assert D.main([str(_demande(tmp_path)), str(tmp_path / "o"), "--voix"]) == 1
