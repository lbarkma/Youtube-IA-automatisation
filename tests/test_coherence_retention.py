"""17/12 : contrôle de rythme des longues (ouverture forte, pas de longue scène calme au début)."""
from etsi.anim3d.coherence import controle_retention


def _sc(n_mots, **kw):
    return dict(set="x", cast={"hero": "a"}, lines=[dict(who="narr", text=" ".join(["mot"] * n_mots))], **kw)


def test_ouverture_calme_refusee():
    pb = controle_retention(dict(scenes=[_sc(270), _sc(100)]))
    assert any("cold_open" in p["probleme"] for p in pb)
    assert any("79 s" in p["probleme"] for p in pb)


def test_teaser_puis_retour_accepte():
    s1 = _sc(100)
    s1["lines"][0]["text"] = "Trois jours plus tôt. " + s1["lines"][0]["text"]
    assert controle_retention(dict(scenes=[_sc(70, cold_open=True), s1, _sc(120)])) == []


def test_short_ignore():
    assert controle_retention(dict(short=True, scenes=[_sc(300)])) == []
