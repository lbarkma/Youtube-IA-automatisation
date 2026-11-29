from simu.balle_chrono import Rules, score, simulate


def test_simulation_deterministe():
    a = simulate(2384, Rules(), record=False)
    b = simulate(2384, Rules(), record=False)
    assert (a.outcome, round(a.end_t, 4)) == (b.outcome, round(b.end_t, 4))


def test_episode1_fin_serree():
    r = simulate(2384, Rules(), record=False)
    assert r.outcome == "win"
    assert 0 < r.final_clock < 1
    assert score(r) > 0
