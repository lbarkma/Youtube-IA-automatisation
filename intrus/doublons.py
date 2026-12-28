"""Contrôle anti-doublon des longues Odd Hunt (22/12, Bryan : « fais vraiment attention aux doublons »).

Constat : les 9 premières longues avaient la même musique, le même fond et la même description, et deux éditions de
Noël partageaient jusqu'à 46 % de grilles strictement identiques. Chaque longue publiée laisse ici sa « fiche »
(intrus/longues_contenu.json : grilles, emojis, titre, description, miniature réduite, musique, décor) et la suivante
n'est publiée que si `problemes()` ne trouve rien de trop proche.
"""
from __future__ import annotations

import difflib
import json
import re
from pathlib import Path

REGISTRE = Path(__file__).with_name("longues_contenu.json")

RECENTES = 11            # « récentes » : les 11 dernières (12 thèmes tournent, un thème revient au plus tôt 12 longues après)
FENETRE_GRILLES = 24     # aucune grille des 24 dernières longues...
MAX_GRILLES = 0.05       # ... (à 5 % près)
MAX_GRILLES_VIEILLES = 0.20  # et au plus 20 % de grilles plus anciennes
MAX_EMOJIS = 0.60        # emojis de grille en commun avec UNE longue récente
MAX_MINIJEUX = 0.35      # mini-jeux identiques (même jeu, même objet) à ceux d'UNE longue récente
MAX_DESC = 0.80          # ressemblance du texte de description (sans les chapitres) avec les 5 dernières
MIN_MINIATURE = 18.0     # écart moyen (0-255) avec les miniatures récentes
REPOS_FORMAT = 3         # 27/12 : un même type de quiz ne revient pas avant 3 autres longues...
MAX_TITRE = 0.62         # ... et le moule du titre (sans chiffres ni émojis) ne ressemble pas à celui des 3 dernières
FORMAT_DEPUIS = 15       # première longue concernée (avant, toutes étaient « trouve l'intrus »)
MIN_MINIATURE_VIEILLE = 8.0  # ... et avec toutes les autres


def charger() -> list[dict]:
    return json.loads(REGISTRE.read_text())["longues"] if REGISTRE.exists() else []


def enregistrer(fiche: dict) -> None:
    fiches = [f for f in charger() if f["seed"] != fiche["seed"]] + [fiche]
    fiches.sort(key=lambda f: f["seed"])
    REGISTRE.write_text('{"longues": [\n' + ",\n".join(json.dumps(f, ensure_ascii=False) for f in fiches) + "\n]}\n")


def grilles_vues(avant: int, recentes: bool = False) -> set[str]:
    fiches = [f for f in charger() if f["seed"] < avant]
    return {g for f in (fiches[-FENETRE_GRILLES:] if recentes else fiches) for g in f["grilles"]}


def texte_desc(desc: str) -> str:
    """Description sans les lignes de chapitres ni les hashtags."""
    return "\n".join(l for l in desc.splitlines() if l.strip() and not re.match(r"\d+:\d\d ", l) and not l.startswith("#"))


def mini_image(png) -> str:
    from PIL import Image
    return Image.open(png).convert("RGB").resize((32, 18), Image.BOX).tobytes().hex()


def ecart_image(a: str, b: str) -> float:
    x, y = bytes.fromhex(a), bytes.fromhex(b)
    return sum(abs(i - j) for i, j in zip(x, y)) / len(x)


def moule_titre(titre: str) -> str:
    return " ".join(re.findall(r"[a-z]+", titre.lower()))


def _dessine_miniature(out, seed: int, salt: int):
    from intrus import formats, longue
    return (formats.module(seed) or longue).thumbnail(Path(out), seed, salt=salt)


def miniature(out, seed: int) -> tuple[Path, int]:
    """Miniature assez différente des précédentes : on change la couleur et les places jusqu'à passer le contrôle."""
    essais = []
    for salt in range(12):
        png = _dessine_miniature(out, seed, salt)
        img = mini_image(png)
        pire = min((ecart_image(img, p["miniature"]) for p in charger()[-RECENTES:] if p["seed"] < seed), default=99)
        if pire >= MIN_MINIATURE:
            return png, salt
        essais.append((pire, salt))
    salt = max(essais)[1]
    return _dessine_miniature(out, seed, salt), salt


def fiche(seed: int, segs, titre: str, desc: str, png, salt: int = 0, salt_mini: int = 0) -> dict:
    from intrus import formats, longue, themes_longue
    mod = formats.module(seed)
    if mod:
        contenu = mod.contenu(segs)
        return {"seed": seed, "format": mod.NOM, "salt": salt, "salt_mini": salt_mini, "theme": mod.TYPE, "titre": titre,
                "desc": texte_desc(desc), "grilles": contenu, "invisibles": 0, "emojis": sorted(mod.emojis(segs)), "minijeux": [],
                "musique": mod.reglage_musique(seed), "decor": {"bg": mod.NOM, "hue": None}, "mot": mod.cle_miniature(seed),
                "miniature": mini_image(png)}
    niveaux = [s.data for s in segs if s.kind == "level"]
    minis = []
    for s in segs:
        if s.kind in longue.DRAW:
            d = s.data
            minis.append(s.kind + ":" + str(d.get("prize") or d.get("target") or d.get("dup")
                                            or (d["items"][d["ask"]] if s.kind == "memory" else "")))
    return {"seed": seed, "format": formats.INTRUS, "salt": salt, "salt_mini": salt_mini, "theme": themes_longue.for_seed(seed)["name"], "titre": titre,
            "desc": texte_desc(desc), "grilles": [longue.grid_key(d["normal"], d["odd"], d["mut"]) for d in niveaux],
            "invisibles": sum(longue.img_diff(d["normal"], None, d["odd"], d["mut"]) < longue.MIN_DIFF[d["diff"]] for d in niveaux),
            "emojis": sorted({longue.chiffres.base(d["normal"]) for d in niveaux}), "minijeux": minis,
            "musique": longue.music_params(seed), "decor": {k: longue.style_for(seed)[k] for k in ("bg", "hue")},
            "mot": longue.thumb_choice(seed)[0], "miniature": mini_image(png)}


def _part(a, b) -> float:
    a, b = set(a), set(b)
    return len(a & b) / max(1, len(a))


def objets_titre(titre: str) -> set[str]:
    m = re.search(r"[^\x00-\x7f]+\s*(.+?) & More", titre)
    return {w.strip() for w in m.group(1).split(",")} if m else set()


def problemes(f: dict, publiees: list[dict] | None = None) -> list[str]:
    """Tout ce qui est trop proche d'une longue déjà publiée. Liste vide = on peut publier."""
    avant = [p for p in (charger() if publiees is None else publiees) if p["seed"] < f["seed"]]
    out = []
    nb = len(f["grilles"])
    if f.get("invisibles"):  # à force d'éviter les grilles déjà vues, il ne doit pas rester que des intrus indiscernables
        out.append(f"{f['invisibles']} grille(s) où l'intrus ne se voit pas assez")
    if len(set(f["grilles"])) < nb:
        out.append(f"{nb - len(set(f['grilles']))} grille(s) répétée(s) dans la vidéo elle-même")
    if f["seed"] >= FORMAT_DEPUIS:
        for p in avant[-REPOS_FORMAT:]:
            if p.get("format", "intrus") == f.get("format", "intrus"):
                out.append(f"même type de quiz ({f.get('format', 'intrus')}) que la longue {p['seed']}, trop récente")
            r = difflib.SequenceMatcher(None, moule_titre(p["titre"]), moule_titre(f["titre"]), autojunk=False).ratio()
            if r > MAX_TITRE:
                out.append(f"titre bâti comme celui de la longue {p['seed']} ({r:.0%})")
    for lot, limite in ((avant[-FENETRE_GRILLES:], MAX_GRILLES), (avant, MAX_GRILLES_VIEILLES)):
        vues = {g: p["seed"] for p in lot for g in p["grilles"]}
        deja = [g for g in f["grilles"] if g in vues]
        if len(deja) > limite * nb:
            out.append(f"{len(deja)}/{nb} grilles déjà montrées (ex. {deja[0]}, longue {vues[deja[0]]})")
    for p in avant:
        if p["titre"] == f["titre"]:
            out.append(f"titre identique à la longue {p['seed']}")
        commun = objets_titre(p["titre"]) & objets_titre(f["titre"])
        if commun:
            out.append(f"titre : {', '.join(sorted(commun))} déjà cité dans la longue {p['seed']}")
        e = ecart_image(p["miniature"], f["miniature"])
        mini = MIN_MINIATURE if p in avant[-RECENTES:] else MIN_MINIATURE_VIEILLE
        if e < mini:
            out.append(f"miniature trop proche de la longue {p['seed']} (écart {e:.0f} < {mini:.0f})")
        if p["mot"] == f["mot"]:
            out.append(f"miniature : mot {f['mot']} déjà utilisé par la longue {p['seed']}")
    for p in avant[-RECENTES:]:
        # émojis et thème ne se comparent qu'entre deux « trouve l'intrus » : dans les autres quiz, c'est la question qui compte
        # (contrôlée plus haut avec « grilles ») et deux types différents n'ont rien en commun
        intrus = p.get("format", "intrus") == f.get("format", "intrus") == "intrus"
        e = _part(f["emojis"], p["emojis"]) if intrus else 0
        if e > MAX_EMOJIS:
            out.append(f"{e:.0%} des emojis déjà dans la longue {p['seed']} ({p['theme']})")
        m = _part(f["minijeux"], p["minijeux"])
        if m > MAX_MINIJEUX:
            out.append(f"{m:.0%} des mini-jeux déjà dans la longue {p['seed']}")
        if p["musique"] == f["musique"]:
            out.append(f"même musique que la longue {p['seed']}")
        if intrus and p["theme"] == f["theme"] and _part(f["emojis"], p["emojis"]) > 0.3:
            out.append(f"même thème que la longue {p['seed']}, trop récente")
    for p in avant[-5:]:
        r = difflib.SequenceMatcher(None, p["desc"], f["desc"], autojunk=False).ratio()
        if r > MAX_DESC:
            out.append(f"description à {r:.0%} identique à la longue {p['seed']}")
    if avant and avant[-1]["decor"] == f["decor"]:
        out.append(f"même décor que la longue {avant[-1]['seed']}")
    return out


def resume(f: dict, publiees: list[dict] | None = None) -> str:
    avant = [p for p in (charger() if publiees is None else publiees) if p["seed"] < f["seed"]]
    if not avant:
        return "aucune longue à comparer"
    vues = {g for p in avant for g in p["grilles"]}
    if f.get("format", "intrus") != "intrus":
        types = [p.get("format", "intrus") for p in avant[-REPOS_FORMAT:]]
        m, qm = min((ecart_image(f["miniature"], p["miniature"]), p["seed"]) for p in avant)
        return (f"type « {f['format']} » ({len(f['grilles'])} questions, {sum(g in vues for g in f['grilles'])} déjà vues) ; "
                f"3 dernières longues : {', '.join(types)} ; miniature la plus proche : longue {qm} (écart {m:.0f})")
    e, qui = max((_part(f["emojis"], p["emojis"]), p["seed"]) for p in avant)
    m, qm = min((ecart_image(f["miniature"], p["miniature"]), p["seed"]) for p in avant)
    return (f"comparée à {len(avant)} longues : {sum(g in vues for g in f['grilles'])}/{len(f['grilles'])} grilles déjà vues, "
            f"au plus {e:.0%} d'emojis communs (longue {qui}), miniature la plus proche : longue {qm} (écart {m:.0f})")
