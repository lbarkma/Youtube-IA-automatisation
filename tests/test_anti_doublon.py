"""Odd Hunt : un Short trop proche d'un ancien est refusé (demande de Bryan du 22/12)."""
import copy

import pytest

pytest.importorskip("cairo")

from intrus import anti_doublon as A
from intrus import quotidien as Q


def _run(n, past, games=None):
    used = {A.base_title(e["title"]) for e in past}
    for _ in range(n):
        num = max(e["ep"] for e in past) + 1
        _, _, _, fiche = Q.plan_short(num, past, used, games=games)
        past.append({"ep": num, **fiche})
        used.add(A.base_title(fiche["title"]))
    return past


def test_prochains_shorts_sans_doublon():
    past = _run(4, copy.deepcopy(Q.load_history()["episodes"]))
    assert A.problems(past[-1], past[:-1]) == []


def test_copie_refusee():
    autres = [{"ep": 9000 + i, "game": g, "title": f"x{i}"} for i, g in enumerate(("path", "diff", "count"))]
    past = _run(1, copy.deepcopy(Q.load_history()["episodes"]) + autres, games=["odd"])
    pbs = " ".join(A.problems(copy.deepcopy(past[-1]), past))
    for mot in ("graine", "jeu", "titre", "emoji", "description", "présentation", "musique", "1re image"):
        assert mot in pbs


def test_bloque_si_rien_de_neuf(monkeypatch):
    monkeypatch.setattr(A, "MIN_SIG_DIFF", 1000)
    with pytest.raises(RuntimeError, match="bloqué"):
        Q.plan_short(10_000, copy.deepcopy(Q.load_history()["episodes"]), set(), attempts=2)


def test_short_en_ligne_absent_de_l_historique():
    h = copy.deepcopy(Q.load_history())
    n = max(e["ep"] for e in h["episodes"]) + 1
    online = [{"id": "abc", "title": f"Find The Odd One Out! Don't Blink #{n}", "at": "2026-12-30T20:03:00Z"},
              {"id": "def", "title": "Find the ODD One Out | 36 Levels", "at": "2026-12-30T18:30:00Z"}]
    assert Q.sync_history(h, online) == [n]
    assert h["episodes"][-1]["video_id"] == "abc" and h["episodes"][-1]["slot"] == 20
    assert Q.sync_history(h, online) == []


def test_jeux_tous_differents():
    """27/12, Bryan : Shorts trop similaires → 7 jeux à tour de rôle, jamais le même deux fois de suite."""
    from intrus import jeux
    past = [{"ep": 1, "title": "Find The Odd One Out! #1", "objects": []}]
    vus = []
    for num in range(2, 9):
        game = jeux.game_order(past)[0]
        vus.append(game)
        past.append({"ep": num, "game": game, "title": "", "objects": []})
    assert sorted(vus) == sorted(jeux.GAMES) and vus[-1] == "odd"
    new = {"seed": 1, "title": "a", "game": "odd", "objects": ["b"], "desc_id": 0, "look": {}}
    assert "même jeu" in " ".join(A.problems(new, past))


@pytest.mark.parametrize("kind", ["shell", "crowd", "path", "memory", "diff", "count"])
def test_jeu_dessine_du_debut_a_la_fin(kind):
    import cairo
    from intrus import jeux
    g = jeux.build(kind, 60, 60_007)
    assert 10 <= g.total <= 30 and g.objects and len(set(g.objects)) == len(g.objects)
    title, desc = jeux.metadata(g, set())
    assert title.endswith("#60") and len(title) <= 100 and "{" not in title + desc
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, jeux.W, jeux.H)
    for t in [k / 2 for k in range(int(g.total * 2))] + [t0 + 0.004 for t0, _ in g.events]:  # + juste après chaque évènement
        g.draw(cairo.Context(surf), max(0, t))
