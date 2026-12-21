from etsi.config import load_config
from etsi.models import WordTiming
from etsi.pipeline import build_description
from etsi.scriptwriter import demo_script
from etsi.subtitles import build_ass, group_words
from etsi.topics import is_duplicate, similarity
from etsi.voice import _words_from_alignment, estimate_word_timings
from etsi.youtube import build_body, oauth_client_info, youtube_configured


def test_config_env_override():
    cfg = load_config(environ={"ETSI__CHANNEL__LANGUAGE": "en", "ETSI__PUBLISH__MODE": "auto",
                               "ETSI__SCRIPT__TARGET_MINUTES": "9"})
    assert cfg["channel"]["language"] == "en"
    assert cfg["publish"]["mode"] == "auto"
    assert cfg.get_path("script.target_minutes") == 9


def test_default_is_french_hugo_without_dub_and_manual():
    cfg = load_config(environ={})
    assert cfg["channel"]["language"] == "fr"  # retour au français (Bryan, 30/11)
    assert cfg.get_path("voice.voice_id") == "3Tp5mYhT9wrfnry9pzvV"  # Hugo
    assert cfg.get_path("voice.dub.enabled") is False
    assert cfg.get_path("video.short.engine") == "film"  # moteur des longues (Bryan, 14/12)
    assert cfg.get_path("voice.dub.language") == "fr"
    assert cfg.get_path("voice.dub.voice_id") == "3Tp5mYhT9wrfnry9pzvV"  # Hugo sur la piste française
    assert cfg["publish"]["mode"] == "manual"
    assert cfg.get_path("publish.contains_synthetic_media") is False


def test_character_voices_follow_track_language():
    from etsi.voice import CHARACTER_VOICES_BY_LANG

    assert set(CHARACTER_VOICES_BY_LANG["en"]) == set(CHARACTER_VOICES_BY_LANG["fr"])
    assert CHARACTER_VOICES_BY_LANG["en"]["FA"] != CHARACTER_VOICES_BY_LANG["fr"]["FA"]


def test_srt_format(tmp_path):
    from etsi.subtitles import build_srt

    words = [WordTiming(word=w, start=i * 0.5, end=i * 0.5 + 0.4) for i, w in enumerate("Your mom says: « Hi! » Wow.".split())]
    txt = build_srt(words, tmp_path / "s.srt", per_line=4).read_text(encoding="utf-8")
    assert txt.startswith("1\n00:00:00,000 --> ")
    assert '"Hi!"' in txt and "«" not in txt


def test_duplicates():
    history = [{"question": "Et si la Terre arrêtait de tourner ?"}]
    assert is_duplicate("Et si la Terre s'arrêtait de tourner ?", history, "fr", 0.55)
    assert not is_duplicate("Et si la Lune disparaissait ?", history, "fr", 0.55)
    assert similarity("What if the Moon disappeared?", "What if the Moon vanished?", "en") > 0.3


def test_alignment_to_words():
    text = "Et si ?"
    align = {"characters": list(text), "character_start_times_seconds": [0, .1, .2, .3, .4, .5, .6],
             "character_end_times_seconds": [.1, .2, .3, .4, .5, .6, .7]}
    words = _words_from_alignment(align)
    assert [w.word for w in words] == ["Et", "si", "?"]
    assert words[1].start == .3 and words[1].end == .5


def test_estimated_timings_cover_duration():
    words = estimate_word_timings("Un deux trois quatre.", 4.0)
    assert len(words) == 4 and words[-1].end <= 4.0 and words[0].start == 0


def test_ass_no_overlap(tmp_path):
    words = [WordTiming(word=f"mot{i}.", start=i * 0.5, end=i * 0.5 + 0.4) for i in range(6)]
    out = build_ass(words, tmp_path / "s.ass", 1080, 1920, {}, vertical=True)
    content = out.read_text()
    assert content.count("Dialogue:") == 6
    assert len(group_words(words, 3)) == 6  # chaque mot finit une phrase


def test_description_chapters_without_ai_note():
    cfg = load_config(environ={})
    cfg["channel"]["language"] = "fr"
    script = demo_script(cfg, "Et si la Terre arrêtait de tourner ?")
    desc = build_description(script, [0, 15, 40, 70], "fr")
    assert "0:00 Introduction" in desc and "1:10 La suite" in desc
    assert "IA" not in desc  # Bryan : aucune mention IA
    fr = build_description(script, [0, 15, 40, 70], "fr", "Texte traduit.\n\n0:00 Intro\n\n#etsi")
    assert fr.startswith("Texte traduit.") and "0:15" in fr


def test_youtube_body_no_synthetic_media_flag():
    cfg = load_config(environ={})
    body = build_body(cfg, "x" * 150, "desc", ["a"] * 300, "private")
    assert body["status"]["containsSyntheticMedia"] is False  # « Contenu modifié ou synthétique » = Non
    assert body["status"]["privacyStatus"] == "private"
    assert len(body["snippet"]["title"]) == 100
    short = build_body(cfg, "x", "desc", ["a"], "private", short=True)
    assert short["status"]["containsSyntheticMedia"] is False
    assert sum(len(t) + 1 for t in body["snippet"]["tags"]) <= 480


def test_oauth_from_client_secret_json():
    raw = '{"installed": {"client_id": "abc.apps.googleusercontent.com", "client_secret": "s3cr3t"}}'
    assert oauth_client_info({"YOUTUBE_CLIENT_SECRET_JSON": raw}) == ("abc.apps.googleusercontent.com", "s3cr3t")
    assert not youtube_configured({"YOUTUBE_CLIENT_SECRET_JSON": raw})
    assert youtube_configured({"YOUTUBE_CLIENT_SECRET_JSON": raw, "YOUTUBE_REFRESH_TOKEN": "r"})
    assert youtube_configured({"YOUTUBE_CLIENT_ID": "a", "YOUTUBE_CLIENT_SECRET": "b", "YOUTUBE_REFRESH_TOKEN": "r"})


def test_anim_spec_splits_shots_on_words():
    from etsi.anim import build_spec, caption_groups
    from etsi.models import AudioSegment, WordTiming

    cfg = load_config(environ={})
    script = demo_script(cfg, "Et si ?")
    words = [WordTiming(word=w, start=i * 0.4, end=i * 0.4 + 0.35) for i, w in enumerate("Tu es projeté à 1600 km/h, toi.".split())]
    segs = [AudioSegment(path="a", duration=3.0, words=words) for _ in range(2)]
    spec = build_spec("Et si ?", segs, [0.0, 3.35], 6.7, [script.scenes[0].shots, script.scenes[1].shots],
                      [["projeté"], []], 1080, 1920)
    shots = spec["shots"]
    assert len(shots) == 4 and shots[0]["start"] == 0 and shots[-1]["end"] == 6.7
    assert all(a["end"] == b["start"] for a, b in zip(shots, shots[1:]))
    assert shots[2]["start"] == 3.35 and shots[0]["bg"] == "bedroom_night"
    caps = caption_groups(words, {"projete"})
    assert caps[0]["w"] == "Tu es projeté" and caps[0]["k"] == [2]  # phrase de 3 mots + mot-clé sans accent
    assert caps[1]["w"] == "à 1600 km/h," and caps[2]["w"] == "toi."  # coupe sur la ponctuation
    assert any(c["k"] for c in caps if "1600" in c["w"])  # les chiffres sont toujours surlignés


def test_token_helper_parses_localhost_url():
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location("tok", Path(__file__).parent.parent / "scripts" / "youtube_token_ci.py")
    tok = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tok)
    assert tok.extract_code("http://localhost:8765/?code=4%2F0Abc&scope=x") == "4/0Abc"
    assert tok.extract_code("4%2F0Abc") == "4/0Abc"
    url = tok.auth_url("id.apps.googleusercontent.com")
    assert "access_type=offline" in url and "prompt=consent" in url and "localhost%3A8765" in url


def test_dub_fit_track_matches_original_timing(tmp_path):
    import shutil

    import pytest

    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg requis")
    from etsi.dub import fit_track
    from etsi.models import AudioSegment
    from etsi.utils import media_duration, run

    segs = []
    for i, d in enumerate((3.0, 1.0)):  # scène 1 trop longue (accélérée), scène 2 trop courte (silence ajouté)
        p = tmp_path / f"s{i}.mp3"
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=f=440:d={d}", p])
        segs.append(AudioSegment(path=str(p), duration=media_duration(p),
                                 words=[WordTiming(word="mot", start=0.0, end=d - 0.1)]))
    track, words = fit_track(segs, [0.0, 2.5], 4.0, tmp_path, "t")
    assert abs(media_duration(track) - 4.0) < 0.05
    assert words[0].end <= 2.5 and words[1].start == 2.5


def test_regle_20000_vues_dans_le_prompt_du_short():
    """Règle de Bryan du 11/12 : le Short auto suit les règles des Shorts à plus de 20 000 vues."""
    from etsi.scriptwriter import PROMPT

    assert "RÈGLE DES 20 000 VUES" in PROMPT["fr"]
    assert "CHOC DÈS LA 1re SECONDE" in PROMPT["fr"]
    assert "20,000-VIEW RULE" in PROMPT["en"]
