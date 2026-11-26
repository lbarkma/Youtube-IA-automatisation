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


def test_default_is_french_and_manual():
    cfg = load_config(environ={})
    assert cfg["channel"]["language"] == "fr"
    assert cfg["publish"]["mode"] == "manual"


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


def test_description_chapters_and_ai_note():
    cfg = load_config(environ={})
    script = demo_script(cfg, "Et si la Terre arrêtait de tourner ?")
    desc = build_description(script, [0, 15, 40, 70], "fr")
    assert "0:00 Introduction" in desc and "1:10 La suite" in desc
    assert "IA" in desc


def test_youtube_body_flags_synthetic_media():
    cfg = load_config(environ={})
    body = build_body(cfg, "x" * 150, "desc", ["a"] * 300, "private")
    assert body["status"]["containsSyntheticMedia"] is True
    assert body["status"]["privacyStatus"] == "private"
    assert len(body["snippet"]["title"]) == 100
    assert sum(len(t) + 1 for t in body["snippet"]["tags"]) <= 480


def test_oauth_from_client_secret_json():
    raw = '{"installed": {"client_id": "abc.apps.googleusercontent.com", "client_secret": "s3cr3t"}}'
    assert oauth_client_info({"YOUTUBE_CLIENT_SECRET_JSON": raw}) == ("abc.apps.googleusercontent.com", "s3cr3t")
    assert not youtube_configured({"YOUTUBE_CLIENT_SECRET_JSON": raw})
    assert youtube_configured({"YOUTUBE_CLIENT_SECRET_JSON": raw, "YOUTUBE_REFRESH_TOKEN": "r"})
    assert youtube_configured({"YOUTUBE_CLIENT_ID": "a", "YOUTUBE_CLIENT_SECRET": "b", "YOUTUBE_REFRESH_TOKEN": "r"})


def test_select_shots_hook_then_highlights(tmp_path):
    from pathlib import Path

    from etsi.models import AudioSegment, Scene
    from etsi.pipeline import select_shots_to_animate

    cfg = load_config(environ={})
    script = demo_script(cfg, "Et si ?")
    script.scenes = [Scene(time_label=str(i), narration="x", visual_prompts=[f"p{i}a", f"p{i}b"],
                           highlight=i in (5, 7)) for i in range(10)]
    audio = [AudioSegment(path="a", duration=10, words=[]) for _ in range(10)]
    images = [[Path(f"{i}a.png"), Path(f"{i}b.png")] for i in range(10)]
    shots = select_shots_to_animate(script, audio, images, 0.0, 4)
    names = [s[0].name for s in shots]
    assert names[:3] == ["0a.png", "5a.png", "7a.png"] and len(names) == 4 and len(set(names)) == 4
    assert shots[0][2] == 5.0  # durée du plan = durée de scène / nb de plans
    assert select_shots_to_animate(script, audio, images, 0.0, 0) == []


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
