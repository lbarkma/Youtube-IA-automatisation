"""Moteur des scripts de longues (scripts/longue_script.py) : le contrôle style TOI et la conversion longue_auto."""
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("longue_script", ROOT / "scripts" / "longue_script.py")
ls = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ls)


def test_script_talent_passe_le_controle():
    doc = ls.parse(str(ROOT / "data" / "longues" / "talent_script_v3.md"))
    err, _warn, m = ls.check(doc)
    assert not err, err
    assert 65 <= m["narrateur %"] <= 92 and m["scènes"] >= 22 and m["phrases d'explication"] <= 2


def test_flashback_dialogues_et_age_refuses(tmp_path):
    p = tmp_path / "s.md"
    p.write_text('```json\n{"cast": {"TOI": {"role": "hero", "age": 13}}, "power": ["montre"]}\n```\n---\n'
                 "## Début\n@ kitchen_real | hero=a\nNARR : Aujourd'hui tu as une montre. Revenons à hier matin, très tôt.\n"
                 "TOI : Salut, je parle beaucoup trop longtemps dans cette scène, bien plus que le narrateur, et ça ne va pas du tout.\n", encoding="utf-8")
    err, _w, _m = ls.check(ls.parse(str(p)))
    txt = " ".join(err)
    assert "titre" in txt and "flash-back" in txt and "18 ans" in txt and "Narrateur" in txt


def test_build_poignee_de_main_et_etiquette():
    doc = ls.parse(str(ROOT / "data" / "longues" / "talent_script_v3.md"))
    js = ls.build(doc)
    lines = [l for s in js["scenes"] for l in s["lines"]]
    assert any(l.get("do", "").startswith("handshake:") for l in lines)
    assert any(l.get("label", {}).get("text") == "Pianiste de gare" for l in lines)
    assert js["spec"]["roles"]["hero"]["color"] == "#2f9a4a"   # le sweat vert
