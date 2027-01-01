import json

import pytest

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
    assert not D.credits_ok(17000, {**sub, "character_count": 90000}, now=1)[0]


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


def test_repliques_par_chapitre_robots_et_voix_seules(tmp_path, monkeypatch):
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    m, trad, p = tmp_path / "repliques.json", tmp_path / "trad.json", tmp_path / "d.json"
    m.write_text(json.dumps([{"chapitre": "min1", "qui": "narr", "texte": "Quatre cents robots.", "debut": 0.0, "fin": 1.5},
                             {"chapitre": "ch2", "qui": "puce", "texte": "Ça fait poum poum.", "debut": 2.0, "fin": 3.5}]))
    trad.write_text(json.dumps(["Cuatrocientos robots.", "Hace pum pum."]))
    p.write_text(json.dumps({"nom": "r", "lang": "es", "minutage": str(m), "lignes": str(trad), "voix": {"puce": "F"},
                             "robots": {"puce": 0.9}}))
    poses = []
    monkeypatch.setattr(D, "en_robot", lambda w, dose: poses.append(dose))
    assert D.main([str(p), str(tmp_path / "o"), "--dry-run"]) == 0
    assert poses == [0.9]
    assert "VOIX SEULES" in (tmp_path / "o/r_es.bilan.md").read_text()
    assert [x["trad"] for x in json.loads((tmp_path / "o/r_es.lignes.json").read_text())] == ["Cuatrocientos robots.", "Hace pum pum."]


def test_effet_robot_garde_la_duree(tmp_path):
    w = tmp_path / "v.wav"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=f=220:r=48000", "-t", "1", "-ac", "1", w])
    D.en_robot(w, 1.0)
    assert abs(media_duration(w) - 1.0) < 0.01


def test_essai_ne_paie_que_les_repliques_choisies(tmp_path, monkeypatch):
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    p = _demande(tmp_path)
    p.write_text(json.dumps({**json.loads(p.read_text()), "essai": [1]}))
    assert D.main([str(p), str(tmp_path / "o"), "--dry-run"]) == 0
    assert (tmp_path / "o/essai_es_essai.bilan.md").read_text().startswith("1 répliques")


def test_fond_pret_ne_touche_pas_au_fond(tmp_path):
    voix, fond = tmp_path / "v.wav", tmp_path / "f.m4a"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=f=300:r=48000", "-t", "2", "-ac", "1", voix])
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=f=900:r=48000", "-t", "8", "-af", "volume=-12dB", "-ac", "2", fond])
    final, _, _ = D.piste([D.AudioSegment(path=str(voix), duration=2, words=[])], [{"n": 0, "t": 1.0, "fin": 3.0, "who": "narr"}], [6.9],
                          fond, 8.0, tmp_path, "x", fond_pret=True)
    fin = tmp_path / "fin.wav"
    avant = tmp_path / "avant.wav"
    for src, w in ((final, fin), (fond, avant)):
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "4", "-i", src, "-t", "3", w])
    assert abs(D.lufs(fin) - D.lufs(avant)) < 0.5
    assert abs(D.lufs(final) + 14) < 1.5


def test_anglais_pret_et_traduction_perimee_bloque_les_voix(tmp_path, monkeypatch):
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    monkeypatch.setenv("ELEVENLABS_API_KEY", "x")
    monkeypatch.setattr(D, "get_voice", lambda *a: (_ for _ in ()).throw(AssertionError("voix lancée")))
    p, trad = _demande(tmp_path), tmp_path / "trad.json"
    trad.write_text(json.dumps([{"fr": "Dans cette ville, tout s'inverse à minuit !", "trad": "In this town, midnight flips everything."},
                                {"fr": "Mon ancien ballon !", "trad": "My balloon!"}, {"trad": "Three."}]))
    p.write_text(json.dumps({**json.loads(p.read_text()), "lang": "en", "lignes": str(trad)}))
    assert D.main([str(p), str(tmp_path / "o"), "--voix"]) == 1
    assert "à retraduire : [1]" in (tmp_path / "o/essai_en.bilan.md").read_text()
    assert set(D.VOIX["en"]) == set(D.VOIX["es"])


def test_balise_avec_tirets_retiree():
    assert D.strip_emotion_tags("[matter-of-fact] No, never.") == "No, never."


def test_short_tire_d_une_longue(tmp_path, monkeypatch):
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    p = _demande(tmp_path)
    p.write_text(json.dumps({**json.loads(p.read_text()), "segments": [[5.5, 8.5], [3.2, 4.5]], "court": "Portique 1"}))
    assert D.main([str(p), str(tmp_path / "o"), "--dry-run"]) == 0
    assert abs(media_duration(tmp_path / "o/essai_es_portique-1.m4a") - 4.3) < 0.05
    lignes, _ = D.lire_minutage(json.loads((tmp_path / "minutage.json").read_text()))
    pos, gardees, duree = D.garder(lignes, [[5.5, 8.5], [3.2, 4.5]])
    assert pos == [2, 1] and [round(x["t"], 2) for x in gardees] == [0.5, 3.2] and duree == 4.3
    with pytest.raises(SystemExit):
        D.garder(lignes, [[1.0, 5.0]])
    pos, gardees, _ = D.garder(lignes, [[1.0, 5.0]], {0})
    assert pos == [0, 1] and gardees[0]["t"] == 0.0 and round(gardees[0]["fin"], 2) == 2.0


def test_voix_d_enfant_plus_haute_sans_changer_la_duree(tmp_path):
    from etsi.models import AudioSegment

    son = tmp_path / "v.wav"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=f=300:r=44100", "-t", "1.5", son])
    for ton, hz in ((0, 300), (4.5, 389)):
        out = tmp_path / str(ton)
        out.mkdir()
        D.piste([AudioSegment(path=str(son), duration=1.5, words=[])], [{"n": 0, "t": 0.0}], [2.0], None, 2.0, out, "x", tons={0: ton})
        w = out / "calees/000.wav"
        assert abs(media_duration(w) - 1.5) < 0.08
        import subprocess

        import numpy as np
        x = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", w, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"],
                                         capture_output=True, check=True).stdout, np.float32)
        assert abs(np.abs(np.fft.rfft(x)).argmax() * 48000 / len(x) - hz) < 6
