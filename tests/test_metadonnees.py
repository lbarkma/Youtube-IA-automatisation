import pytest

from etsi.config import load_config
from etsi.youtube import tags_longue
from scripts.metadonnees import nouveau_corps

EN_LIGNE = dict(id="x", snippet=dict(title="Titre", description="avant", tags=["a"], categoryId="24", defaultLanguage="fr",
                                     defaultAudioLanguage="fr", channelId="c", publishedAt="hier"),
                status=dict(privacyStatus="private", publishAt="demain"), localizations=dict(en=dict(title="T", description="d")))


def test_tags_du_sujet_puis_tags_fixes_sans_autre_chaine():
    t = tags_longue(load_config(), ["Dernier humain", "MrCoolBoy4", "TOI", "et si"])
    assert t[:2] == ["Dernier humain", "et si"] and "Ifstorm" in t
    assert not {"MrCoolBoy4", "TOI", "Et si"} & set(t)


def test_mise_a_jour_garde_le_reste():
    c = nouveau_corps(EN_LIGNE, dict(description="après", localizations=dict(es=dict(title="E", description="e"))))
    assert c["snippet"] == dict(title="Titre", description="après", tags=["a"], categoryId="24", defaultLanguage="fr", defaultAudioLanguage="fr")
    assert set(c["localizations"]) == {"en", "es"} and "status" not in c   # ni heure de sortie, ni visibilité


def test_tags_trop_longs_refuses():
    with pytest.raises(SystemExit):
        nouveau_corps(EN_LIGNE, dict(tags=["x" * 30] * 20))


def test_titre_change_seulement_si_demande():
    assert nouveau_corps(EN_LIGNE, dict(title="Nouveau"))["snippet"]["title"] == "Nouveau"
    with pytest.raises(SystemExit):
        nouveau_corps(EN_LIGNE, dict(title="x" * 101))


def test_anglais_des_etats_unis_suit_l_anglais():
    en_ligne = dict(EN_LIGNE, localizations={"en-US": dict(title="vieux", description="v")})
    neuf = dict(title="T2", description="d2")
    assert nouveau_corps(en_ligne, dict(localizations=dict(en=neuf)))["localizations"]["en-US"] == neuf
