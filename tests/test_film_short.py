

def test_power_vote_refuse_garder_le_pouvoir():
    from types import SimpleNamespace
    from etsi.film_short import power_vote
    assert not power_vote(SimpleNamespace(vote="A : tu vas au café avec Léa / B : tu rattrapes Théo"))
    assert power_vote(SimpleNamespace(vote="A : tu gardes le pouvoir / B : tu redeviens normal"))
    assert power_vote(SimpleNamespace(vote="A : une chance infinie 24 h / B : une petite chance toute ta vie"))


def test_crowd_scores_et_chiffre_qui_change():
    from types import SimpleNamespace as N
    from etsi.film_short import crowd_scores, static_score
    assert crowd_scores([{"lines": [{"label": {"text": "2/10"}}]}])[0].endswith("/10")
    assert crowd_scores([{"lines": [{"label": {"text": "75 %"}}]}])[0].endswith("%")
    assert crowd_scores([{"lines": [{"label": {"text": "Menteur"}}]}]) == []
    ln = lambda r, t: N(label_role=r, label_text=t)
    assert static_score(N(scenes=[N(lines=[ln("theo", "10/10"), ln("lea", "2/10")])]))
    assert not static_score(N(scenes=[N(lines=[ln("theo", "10/10"), ln("theo", "0/10")])]))
    assert not static_score(N(scenes=[N(lines=[ln("lea", "Menteur")])]))


def test_accroche_sur_la_personne_visee():
    """21/12 : la 1re image montre la crush avec son chiffre, pas le héros seul."""
    from etsi.film_short import FilmLine, FilmScene, FilmShort, _hook_on_target
    vide = {k: ([] if k == "keys" else "") for k in FilmLine.model_fields}
    sc = {"set": "amphi_real", "cast": ["hero=hall_a", "lea=hall_b"], "lines": [
        {"who": "narr", "text": "Et si tu voyais combien de FOIS on pense à toi ?", "on": "hero"},
        {"who": "narr", "text": "Léa, ta crush : trente-sept fois.", "on": "lea", "label_role": "lea", "label_text": "37"}]}
    sc["lines"] = [FilmLine(**{**vide, **ln}) for ln in sc["lines"]]
    fs = FilmShort.model_construct(scenes=[FilmScene(**sc)])
    _hook_on_target(fs)
    l0 = fs.scenes[0].lines[0]
    assert (l0.on, l0.label_role, l0.label_text) == ("lea", "lea", "37")
