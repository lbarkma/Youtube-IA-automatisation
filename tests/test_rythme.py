import datetime as dt

from intrus import rythme

UTC = dt.timezone.utc


def at(day, hour, month=1, year=2027):
    return dt.datetime(year, month, day, hour, 2, tzinfo=UTC)


class YT:
    """Faux client : playlistItems puis videos."""
    def __init__(self, shorts):
        self.items = [{"id": str(i), "snippet": {"publishedAt": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "title": f"Jeu #{65 + i}"},
                       "statistics": {"viewCount": str(v)}} for i, (t, v) in enumerate(shorts)]

    def playlistItems(self):
        return self._r([{"contentDetails": {"videoId": v["id"]}} for v in self.items])

    def videos(self):
        return self._r(self.items)

    def _r(self, items):
        class R:
            def list(self, **k):
                return self

            def execute(self):
                return {"items": items}
        return R()


def ok(kind, now, shorts=()):
    return rythme.blocked(kind, now, YT(list(shorts)), "UCx") == ""


def test_pause():
    for kind in ("short", "longue"):
        assert not ok(kind, at(30, 11, 12, 2026)) and not ok(kind, at(1, 20))


def test_sonde_un_short_a_midi():
    vieux = [(at(24, 20, 12, 2026), 2400)]  # un ancien succès ne compte pas
    assert ok("short", at(2, 11), vieux)
    assert not ok("longue", at(2, 11), vieux)
    assert not ok("short", at(2, 20), vieux + [(at(2, 11), 4)])
    assert ok("short", at(3, 11), vieux + [(at(2, 11), 4)])


def test_retour_normal_puis_repli():
    revenu = [(at(2, 11), 1100)]
    assert ok("short", at(2, 20), revenu) and ok("longue", at(3, 11), revenu)
    rebloque = revenu + [(at(2, 20), 5), (at(3, 11), 3)]
    assert not ok("short", at(3, 20), rebloque) and not ok("longue", at(4, 11), rebloque)


def test_vues_illisibles():
    assert rythme.blocked("short", at(3, 11), None, "UCx") == ""
    assert rythme.blocked("longue", at(3, 11), None, "UCx")
