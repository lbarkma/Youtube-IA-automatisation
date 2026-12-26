"""Types de quiz des longues Odd Hunt : contenu correct, et jamais deux longues bâties pareil de suite (sans rendu)."""
from pathlib import Path

import pytest

from intrus import doublons, formats, longue_publier
from intrus.formats.mots_banque import MOTS

EMOJIS = Path(formats.__file__).parents[1] / "emojis"
NOUVEAUX = [formats.PREMIERE + i for i, n in enumerate(formats.ROTATION) if n != formats.INTRUS]


def _fiche(seed, dossier):
    segs = longue_publier.construire(seed)
    png, sm = doublons.miniature(dossier / f"{seed}.png", seed)
    titre, desc = longue_publier.metadata(seed, segs, {"videos": []})
    return doublons.fiche(seed, segs, titre, desc, png, 0, sm), segs


@pytest.mark.parametrize("seed", NOUVEAUX)
def test_format_publiable(seed, tmp_path):
    f, segs = _fiche(seed, tmp_path)
    assert doublons.problemes(f, [p for p in doublons.charger() if p["seed"] < formats.PREMIERE]) == []
    assert len(f["titre"]) <= 100 and "<" not in f["titre"] + f["desc"]
    assert segs[-1].t0 + segs[-1].dur > 8 * 60 + 5
    chaps = longue_publier.commun.chapitres(segs)
    assert chaps[0][0] == 0 and len(chaps) >= 3
    assert all(b[0] - a[0] >= 10 for a, b in zip(chaps, chaps[1:]))  # YouTube ignore les chapitres de moins de 10 s
    assert all((EMOJIS / f"{e}.png").exists() for e in f["emojis"])


@pytest.mark.parametrize("seed", NOUVEAUX)
def test_edition_suivante_differente(seed):
    a = longue_publier.construire(seed)
    mod = formats.module(seed)
    b = mod.build(seed + len(formats.ROTATION), vus=set(mod.contenu(a)))
    assert not set(mod.contenu(a)) & set(mod.contenu(b))
    assert len(mod.contenu(b)) == len(mod.contenu(a))


def test_meme_type_trop_tot_bloque(tmp_path):
    f, _ = _fiche(formats.PREMIERE, tmp_path)
    pb = doublons.problemes({**f, "seed": f["seed"] + 1}, [f])
    assert any("même type de quiz" in p for p in pb)
    assert any("titre bâti comme" in p for p in pb)


def test_intrus_apres_intrus_bloque():
    vieux = doublons.charger()[-1]
    pb = doublons.problemes({**vieux, "seed": formats.PREMIERE}, [vieux])
    assert any("même type de quiz (intrus)" in p for p in pb)


def test_mots_bien_formes():
    for rep, parts, _ in MOTS:
        assert all((EMOJIS / f"{e}.png").exists() for e, _ in parts), rep
        assert 2 <= len(parts) <= 3
