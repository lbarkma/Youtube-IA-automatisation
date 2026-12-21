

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
