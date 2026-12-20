

def test_power_vote_refuse_garder_le_pouvoir():
    from types import SimpleNamespace
    from etsi.film_short import power_vote
    assert not power_vote(SimpleNamespace(vote="A : tu vas au café avec Léa / B : tu rattrapes Théo"))
    assert power_vote(SimpleNamespace(vote="A : tu gardes le pouvoir / B : tu redeviens normal"))
    assert power_vote(SimpleNamespace(vote="A : une chance infinie 24 h / B : une petite chance toute ta vie"))
