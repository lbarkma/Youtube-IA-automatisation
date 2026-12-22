"""Odd Hunt : un Short trop proche d'un ancien est refusé (demande de Bryan du 22/12)."""
import copy

import pytest

pytest.importorskip("cairo")

from intrus import anti_doublon as A
from intrus import quotidien as Q


def _run(n, past):
    used = {A.base_title(e["title"]) for e in past}
    for _ in range(n):
        num = max(e["ep"] for e in past) + 1
        _, _, _, fiche = Q.plan_short(num, past, used)
        past.append({"ep": num, **fiche})
        used.add(A.base_title(fiche["title"]))
    return past


def test_prochains_shorts_sans_doublon():
    past = _run(4, copy.deepcopy(Q.load_history()["episodes"]))
    assert A.problems(past[-1], past[:-1]) == []


def test_copie_refusee():
    past = _run(1, copy.deepcopy(Q.load_history()["episodes"]))
    pbs = " ".join(A.problems(copy.deepcopy(past[-1]), past))
    for mot in ("graine", "titre", "emoji", "description", "présentation", "musique", "1re image"):
        assert mot in pbs


def test_bloque_si_rien_de_neuf(monkeypatch):
    monkeypatch.setattr(A, "MIN_SIG_DIFF", 1000)
    with pytest.raises(RuntimeError, match="bloqué"):
        Q.plan_short(10_000, copy.deepcopy(_run(1, copy.deepcopy(Q.load_history()["episodes"]))), set(), attempts=3)


def test_short_en_ligne_absent_de_l_historique():
    h = copy.deepcopy(Q.load_history())
    n = max(e["ep"] for e in h["episodes"]) + 1
    online = [{"id": "abc", "title": f"Find The Odd One Out! Don't Blink #{n}", "at": "2026-12-30T20:03:00Z"},
              {"id": "def", "title": "Find the ODD One Out | 36 Levels", "at": "2026-12-30T18:30:00Z"}]
    assert Q.sync_history(h, online) == [n]
    assert h["episodes"][-1]["video_id"] == "abc" and h["episodes"][-1]["slot"] == 20
    assert Q.sync_history(h, online) == []
