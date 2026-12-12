from simu import color_wars, multiplication
from simu.balle_chrono import Rules as EscapeRules, simulate as escape_sim
from simu.ruleball import RULES, metadata, pick_rule


def test_regle_differente_de_l_episode_precedent():
    h = {"episodes": [{"format": "escape", "rule": "clock"}]}
    assert pick_rule("escape", h) != "clock"
    h["episodes"].append({"format": "escape", "rule": pick_rule("escape", h)})
    # tourne sur toutes les règles avant de revenir à une ancienne
    h["episodes"].append({"format": "escape", "rule": pick_rule("escape", h)})
    assert {e["rule"] for e in h["episodes"]} == set(RULES["escape"])


def test_modes_escape_deterministes():
    for mode in ("grow", "gap"):
        a = escape_sim(7, EscapeRules(mode=mode), record=False)
        b = escape_sim(7, EscapeRules(mode=mode), record=False)
        assert (a.outcome, round(a.end_t, 4)) == (b.outcome, round(b.end_t, 4))


def test_multiplication_deterministe():
    r = multiplication.rules_for("one", "gap")
    a = multiplication.simulate(3, r, record=False)
    b = multiplication.simulate(3, r, record=False)
    assert a.counts == b.counts


def test_color_wars_conserve_les_cases():
    res = color_wars.simulate(5, color_wars.Rules(teams=3, twist="speed", duration=5), record=False)
    assert abs(sum(res.shares) - 1) < 1e-9


def test_titres_sans_mention_ia():
    for fmt, rules in RULES.items():
        for key in rules:
            title, desc = metadata(fmt, key, 9, {"target": 120})
            assert len(title) <= 100
            assert "AI" not in title.split() and "IA" not in desc.split()


def test_due_slot_suit_l_heure_reelle():
    import datetime as dt
    from simu.ruleball import due_slot
    h = {"episodes": [{"date": "2026-12-01", "slot": 0}]}
    t = lambda hh: dt.datetime(2026, 12, 1, hh, 10, tzinfo=dt.timezone.utc)
    assert due_slot({"episodes": []}, t(8)) is None      # trop tôt : rien
    assert due_slot({"episodes": []}, t(9)) == 0
    assert due_slot(h, t(10)) is None                    # déjà publié
    assert due_slot(h, t(13)) == 1
    assert due_slot(h, t(15)) is None                     # entre deux créneaux
    assert due_slot(h, t(17)) == 2
    assert due_slot(h, t(20)) == 3
    assert due_slot(h, t(23)) is None                     # raté depuis plus de 3 h : abandonné


def test_soft_titres_uniques_et_resultats():
    from simu.ruleball import soft_metadata
    from simu.softbody import outcome, tops_of
    plan = {"episode": 11, "object": "capsule", "size": 0.5,
            "stages": [["ring", 0.82], ["plate", 0.6], ["pipe", 0.45], ["ring", 0.3]]}
    used = set()
    for ep in range(11, 21):
        title, desc = soft_metadata(dict(plan, episode=ep), used)
        assert title not in used and len(title) <= 100 and "0%" in desc
        used.add(title)
    tops, base = tops_of(plan)
    still = [[0, 0, tops[0] + 0.4, 1]] * 30                  # posé sur le 1er anneau
    assert outcome(plan, still)["passed"] == 0
    bottom = [[0, 0, base + 0.4, 1]] * 30                    # arrivé sur le socle
    assert outcome(plan, bottom)["passed"] == 4
    out = [[2.0, 0, base, 1]] * 30                           # sorti du parcours
    assert outcome(plan, out)["passed"] == -1


def test_titres_jamais_reutilises():
    from simu.ruleball import metadata
    used = set()
    for ep in range(10, 22):
        t, _ = metadata("colors", "4-split", ep, {"winner": "PINK"}, used)
        assert t.split(" | ")[0].lower() not in {u.split(" | ")[0].lower() for u in used}
        used.add(t)


def test_melodie_tournante_et_titre():
    import datetime as dt
    from simu.ruleball import metadata, pick_melody
    now = dt.datetime(2026, 12, 2, 11, tzinfo=dt.timezone.utc)
    h = {"episodes": [{"melody": "jingle_bells"}]}
    m = pick_melody(h, now)
    assert m != "jingle_bells"
    t, d = metadata("escape", "grow", 9, {"rings": 10, "melody": m}, set())
    assert "Answer:" in d and t.endswith("RuleBall Ep. 9")
    from simu.melodies import MELODIES
    assert MELODIES[m]["name"].lower() not in t.lower()  # le titre ne dévoile pas l'air


def test_country_battle_un_seul_vainqueur_et_titres():
    from simu import country_battle as cb
    from simu.ruleball import country_metadata
    c = cb.pick_countries(14, 14000)
    assert len(set(c)) == cb.N_BALLS and all(n in cb.FLAGS for n in c)
    r = cb.simulate(14000, c, record=False)
    assert r.winner >= 0 and len(r.order) == cb.N_BALLS - 1
    assert r.winner not in [i for _, i in r.order]
    info = {"countries": c}
    t1, d = country_metadata(info, 14, set())
    t2, _ = country_metadata(info, 14, {t1})
    assert t1 != t2 and len(t1) <= 100 and c[0] in d


def test_quiz_rotation_et_titres():
    import datetime as dt
    from simu.ruleball import QUIZ_CONCEPTS, QUIZ_CONCEPTS_V1, quiz_concept
    for d in range(3):
        day = dt.date(2026, 12, 7) + dt.timedelta(days=d)
        assert sorted(quiz_concept(s, day) for s in range(4)) == sorted(QUIZ_CONCEPTS_V1)
    assert sorted(quiz_concept(s, dt.date(2026, 12, 11)) for s in range(4)) == sorted(QUIZ_CONCEPTS)
    for d in range(3):
        day = dt.date(2026, 12, 12) + dt.timedelta(days=d)
        assert sorted(quiz_concept(s, day) for s in range(4)) == ["stickman", "stickman", "survive", "survive"]
    assert quiz_concept(0, dt.date(2026, 12, 7)) != quiz_concept(0, dt.date(2026, 12, 8))
    from simu import guess_country, higher_lower, would_rather, spot_diff
    from simu.quiz_common import load_world
    w = load_world()
    assert all(c in w for t in guess_country.TIERS for c in t)
    seq = higher_lower.chain(w, "pop", 4)
    assert len(seq) == higher_lower.ROUNDS + 1 and len(set(seq)) == len(seq)
    assert len({tuple(would_rather.pick(e)) for e in range(1, 11)}) == 10
    for m, info in ((guess_country, {"answers": ["Italy"]}), (higher_lower, {"stat": "pop"}),
                    (would_rather, {}), (spot_diff, {})):
        t1, d, tags = m.metadata(info, 1, set())
        t2, _, _ = m.metadata(info, 1, {t1})
        assert t1 != t2 and len(t1) <= 100 and "#shorts" in d and tags


def test_concepts_test2_contenus():
    from simu import satisfying, stickman, survive, text_story
    assert len({tuple(x["key"] for x in survive.pick(e)) for e in range(1, 4)}) == 3
    for e in range(1, 4):
        ks = [x["key"] for x in survive.pick(e)]
        assert len(set(ks)) == 5
    assert all(len(sc["right"]) <= 24 and len(sc["wrong"]) <= 24 for sc in survive.SCENARIOS)
    assert all(sum(len(b["say"].split()) for b in s["beats"]) <= 130 for s in stickman.SCRIPTS)
    for m, info in ((stickman, {"script": "ocean"}), (survive, {}), (text_story, {"story": "boss"}),
                    (satisfying, {"variant": "fit"})):
        t1, d, tags = m.metadata(info, 1, set())
        t2, _, _ = m.metadata(info, 1, {t1})
        assert t1 != t2 and len(t1) <= 100 and "#shorts" in d and tags
