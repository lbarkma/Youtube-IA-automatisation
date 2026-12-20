from etsi import localize
from etsi.config import load_config


def test_auto_localizations_garde_les_existantes(monkeypatch):
    cfg = load_config()
    vus = {}

    def faux(cfg_, system, prompt, schema):
        vus["prompt"] = prompt
        return schema(items=[{"lang": "en", "title": "What if YOU saw everyone's THOUGHTS? #Shorts",
                              "description": "d"},
                             {"lang": "es", "title": "¿Y si vieras los PENSAMIENTOS de todos? #Shorts",
                              "description": "d"},
                             {"lang": "zz", "title": "ignoré", "description": ""}])

    monkeypatch.setattr("etsi.llm.ask_structured", faux)
    loc = localize.auto_localizations(cfg, "Et si tu voyais les PENSÉES ? #Shorts", "desc",
                                      {"de": {"title": "fourni", "description": "x"}})
    assert loc["de"]["title"] == "fourni"          # traduction fournie prioritaire
    assert loc["en"]["title"].startswith("What if")
    assert "zz" not in loc and "fr" not in loc
    assert "(de" not in vus["prompt"]              # pas redemandée


def test_echec_traduction_video_publiee_quand_meme(monkeypatch):
    def plante(*a, **k):
        raise RuntimeError("API down")

    monkeypatch.setattr("etsi.llm.ask_structured", plante)
    assert localize.auto_localizations(load_config(), "t", "d") is None
