"""17/12 : contrôle de rythme des longues (ouverture forte, pas de longue scène calme au début)."""
from etsi.anim3d.coherence import controle_local, controle_retention


def _sc(n_mots, **kw):
    return dict(set="x", cast={"hero": "a"}, lines=[dict(who="narr", text=" ".join(["mot"] * n_mots))], **kw)


def test_ouverture_calme_refusee():
    pb = controle_retention(dict(scenes=[_sc(270), _sc(100)]))
    assert any("cold_open" in p["probleme"] for p in pb)
    assert any("68 s" in p["probleme"] for p in pb)


def test_teaser_puis_retour_accepte():
    s1 = _sc(100)
    s1["lines"][0]["text"] = "Trois jours plus tôt. " + s1["lines"][0]["text"]
    assert controle_retention(dict(test=True, miniature={"set": "x", "persos": ["hero"]},
                                   scenes=[_sc(70, cold_open=True), s1, _sc(120)])) == []


def test_short_ignore():
    assert controle_retention(dict(short=True, scenes=[_sc(300)])) == []


# 19/12 : 1re minute (objectif 80 % à 1:00)
from etsi.anim3d.coherence import controle_premiere_minute


def _l(who, text):
    return dict(who=who, text=text)


def _script(lines0, mini=None, set0="gare"):
    s = dict(scenes=[dict(set=set0, cold_open=True, cast={"hero": "a", "gus": "b", "mamie": "c"}, lines=lines0)])
    if mini is not None:
        s["miniature"] = mini
    return s


MINI = {"set": "gare", "persos": ["hero", "gus"], "texte": "3 SECONDES"}


def test_mentor_qui_explique_refuse():
    pb = controle_premiere_minute(_script([
        _l("narr", "Tu serres la main du pianiste. Tes doigts filent sur le clavier."),
        _l("mamie", "Tu serres une main trois secondes. Tu as son talent pendant 24 heures. Un seul à la fois."),
    ], MINI))
    assert any("EXPLIQUE" in p["probleme"] for p in pb)


def test_regle_subie_en_action_acceptee():
    assert controle_premiere_minute(_script([
        _l("narr", "Tu es à dix mètres de l'arrivée. Au-dessus de ta tête, le compteur passe de 3 à 2."),
        _l("narr", "Tu fonces sur ton sac. La pièce. Clic. Tu reprends ton souffle."),
        _l("gus", "Bah alors, l'escargot ?"),
    ], MINI)) == []


def test_miniature_absente_ou_pas_montree():
    assert any("miniature" in p["probleme"] for p in controle_premiere_minute(_script([_l("narr", "Bonjour.")])))
    pb = controle_premiere_minute(_script([_l("narr", "Bonjour.")], MINI, set0="creperie"))
    assert any("1re image" in p["probleme"] or "ne le voit pas" in p["probleme"] for p in pb)


def test_premiere_image_hors_miniature_refusee():
    s = _script([_l("narr", "Bonjour.")], MINI, set0="creperie")
    s["scenes"].append(dict(set="gare", cast={"hero": "a", "gus": "b"}, lines=[_l("narr", "Gare.")]))
    assert any("1re image" in p["probleme"] for p in controle_premiere_minute(s))


# 20/12 : longues de 15-20 min (TOI grand-mère), ouverture directe sur le concept permise
def test_longue_trop_courte_signalee():
    pb = controle_retention(dict(miniature={"set": "x", "persos": ["hero"]}, scenes=[_sc(70, cold_open=True)] + [_sc(120) for _ in range(10)]))
    assert any("TOI fait 15 à 20 min" in p["probleme"] for p in pb)


def test_ouverture_directe_acceptee():
    sc = [_sc(100, ouverture_directe=True)] + [_sc(165) for _ in range(23)]   # ~16 min, scènes de 41 s
    assert controle_retention(dict(miniature={"set": "x", "persos": ["hero"]}, scenes=sc)) == []


def test_voix_au_telephone_sans_etre_dans_la_scene():
    ligne = {"who": "mamie", "text": "C'est encore moi."}
    scene = {"set": "chambre", "cast": {"hero": ""}, "lines": [ligne]}
    assert controle_local({"scenes": [scene]})
    ligne["off"] = True
    assert not controle_local({"scenes": [scene]})



def test_debut_hache_ou_trop_peuple_refuse():
    from etsi.anim3d.coherence import controle_debut
    gens = [dict(who=w, text="Il monte. Six étages. Encore.") for w in "abcde" * 6]
    pb = [p["probleme"] for p in controle_debut(dict(scenes=[dict(set=x, lines=gens[i * 6:i * 6 + 6]) for i, x in enumerate("wxyz")]))]
    assert any("hachée" in p for p in pb) and any("personnages" in p for p in pb) and any("lieux" in p for p in pb)
    calme = dict(who="narr", text="Tu arrives en avance au café, alors ton patron secoue ses deux montres.")
    assert controle_debut(dict(scenes=[dict(set="cafe", lines=[calme] * 20)])) == []


from etsi.anim3d.coherence import controle_ecriture


def _ecrit(phrase, n, **kw):
    return dict(scenes=[dict(set="x", lines=[dict(who="narr", text=phrase, **kw) for _ in range(n)])])


def test_ecriture_hachee_refusee():
    pb = [p["probleme"] for p in controle_ecriture(_ecrit("Il monte. Six étages. Une baguette. Encore.", 200))]
    assert any("haché" in p for p in pb) and any("empilées" in p for p in pb) and any("voir" in p for p in pb)


def test_ecriture_reliee_acceptee():
    s = _ecrit("Il te fait monter six étages tous les matins, parce que personne d'autre ne vient le voir.", 100, voir="tu montes l'escalier")
    assert controle_ecriture(s) == []


def test_ecriture_ignore_shorts_et_petits_essais():
    s = _ecrit("Il monte. Six étages.", 400)
    assert controle_ecriture({**s, "short": True}) == []
    assert controle_ecriture({**_ecrit("Il monte. Six étages.", 100), "test": True}) == []   # essai court
    assert controle_ecriture({**s, "test": True})   # script complet : contrôlé même marqué « test »


def _scenes(lieux, debut="Comme elle a crié, tu montes te cacher au sixième étage avec le chien.", **kw):
    ligne = dict(who="narr", text="Il te fait monter six étages tous les matins, parce que personne d'autre ne vient le voir.", voir="l'escalier")
    return dict(scenes=[dict(set=x, lines=[dict(ligne, text=debut)] + [dict(ligne) for _ in range(20)], **kw) for x in lieux])


def test_scenes_reliees_acceptees():
    assert controle_ecriture(_scenes(["cuisine", "rue", "cuisine_nuit", "rue", "cuisine"], lien="elle a crié")) == []


def test_scenes_collees_refusees():
    pb = [p["probleme"] for p in controle_ecriture(_scenes(["gare", "cantine", "garage", "place", "amphi"], debut="Mardi, tu manges à la cantine."))]
    assert sum("sans « lien »" in p for p in pb) == 4 and any("lieux nouveaux" in p for p in pb)


def test_scene_ouverte_sur_un_jour_refusee():
    pb = controle_ecriture(_scenes(["cuisine"] * 4, debut="Mardi matin, tu manges une tartine.", lien="x"))
    assert [p["scene"] for p in pb] == [1, 2, 3]
