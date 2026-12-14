"""Moteur des scripts de longues Ifstorm (style TOI) : CONTRÔLE automatique + CONVERSION vers le format longue_auto.

    python3 scripts/longue_script.py check  script.md            # rapport, code 1 si une règle bloquante échoue
    python3 scripts/longue_script.py build  script.md out.json   # contrôle puis écrit le script longue_auto (etsi.anim3d.longue_auto)

Format du script texte (voir docs/methode-longues-ifstorm.md §14) :

    # Titre ?
    ```json
    {"cast": {"TOI": {"role": "hero", "age": 19, "voice": "main", "look": {...}},
              "MAMIE": {"role": "mamie", "age": 84, "voice": "V", "look": {...}}},
     "power": ["serre", "main", "talent copié"],          # mots qui prouvent que le pouvoir sert dans la scène
     "show": {"poêle|crêpe": "pan"},                      # regex → objet montré en gros plan (facultatif)
     "do": {"serres? la main": "handshake"},              # regex → action (facultatif)
     "spec": {...}}                                       # champs globaux du moteur (facultatif)
    ```
    ---
    ## 0:00 · Lundi, 8 h, la crêperie
    @ crepe_real | hero=a, mamie=b
    NARR : Et si tu pouvais… ?
    MAMIE : Une crêpe, ça se mérite.
    ! label hero piano « Pianiste de gare »          # (facultatif) étiquette du pouvoir sur la réplique précédente

Les règles viennent de la comparaison TOI / nos longues du 14/12 (méthode §12-§14).
"""
from __future__ import annotations

import json
import re
import sys

LINE = re.compile(r"^([A-ZÀÂÉÈÊÎÔÛÇ][A-ZÀÂÉÈÊÎÔÛÇ0-9 .'’-]*?) : (.+)$")
SCENE = re.compile(r"^## (?:(\d+):(\d\d) · )?(.+)$")
WPM = 231                      # débit réel de nos voix v4 (longue âge : 3 056 mots, 183 répliques → 14:15)
GAP = 0.35                     # blanc entre deux répliques (s)
FLASHBACK = re.compile(r"\b(Revenons|Retour en arrière|plus tôt|Flash-?back|Il y a (?:une|deux|trois|\d+) (?:semaines?|jours?|mois|ans))\b", re.I)
FLASHFWD = re.compile(r"\b(ce soir, à minuit pile, ce pouvoir va|Profite\. Parce que|dans \d+ minutes, tu vas)\b", re.I)
EXPLAIN = re.compile(r"(pendant \d+ heures|un seul à la fois|les règles?\b|ça marche comme ça|tu as son talent|si tu serres la main de|elles s'éteignent)", re.I)
HEAVY = re.compile(r"(\bdette\b|loyer impayé|huissier|expulsé|faillite)", re.I)
AUDIENCE = re.compile(r"(\d[\d  ]*(?:,\d+)?)\s*(millions?|M)?\s*(?:de\s+)?(vues|abonnés|téléspectateurs|personnes|spectateurs|étudiants|voyageurs)", re.I)
EXPR = [(r"\brit\b|rient|applaudit|sourit|content|hurle de joie", "laugh"), (r"pâle|tout blanc|recule|sursaute|panique|lâche sa", "shock"),
        (r"pleure|triste|assis par terre|en deuil|répare avec du scotch", "sad"), (r"honte|rougit|gêné", "nervous"),
        (r"hausse les sourcils|fixe|regarde ta bague", "suspicious")]


def parse(path: str) -> dict:
    txt = open(path, encoding="utf-8").read()
    m = re.search(r"```json\n(.+?)\n```", txt, re.S)
    meta = json.loads(m.group(1)) if m else {}
    title = next((l[2:].strip() for l in txt.splitlines() if l.startswith("# ")), "")
    body = txt.split("\n---\n", 1)[1] if "\n---\n" in txt else txt
    scenes, cur = [], None
    for raw in body.splitlines():
        s = raw.strip()
        if not s:
            continue
        sm = SCENE.match(s)
        if sm:
            cur = {"title": sm.group(3), "set": None, "cast": {}, "lines": []}
            scenes.append(cur)
            continue
        if cur is None:
            continue
        if s.startswith("@ "):
            setk, _, cast = s[2:].partition("|")
            cur["set"] = setk.strip()
            for part in filter(None, (p.strip() for p in cast.split(","))):
                r, _, place = part.partition("=")
                cur["cast"][r.strip()] = json.loads(place) if place.strip().startswith("[") else place.strip()
            continue
        if s.startswith("! label") and cur["lines"]:
            lm = re.match(r"! label (\S+)(?: (\S+))? « (.+) »", s)
            if lm:
                cur["lines"][-1]["label"] = {"role": lm.group(1), "icon": lm.group(2) or "star", "text": lm.group(3), "hours": 24}
            elif re.match(r"! label (\S+) off", s):
                cur["lines"][-1]["label"] = {"role": s.split()[2], "off": True}
            continue
        lm = LINE.match(s)
        if lm:
            cur["lines"].append({"who_raw": lm.group(1).strip(), "text": lm.group(2).strip()})
    return {"title": title, "meta": meta, "scenes": scenes}


def words(t: str) -> int:
    return len(re.sub(r"\[[a-z ]+\]", "", t).split())


def check(doc: dict) -> tuple[list[str], list[str], dict]:
    """Renvoie (erreurs bloquantes, avertissements, mesures)."""
    err, warn = [], []
    meta, scenes = doc["meta"], doc["scenes"]
    cast = meta.get("cast", {})
    allw = narrw = 0
    lines = [l for s in scenes for l in s["lines"]]
    for l in lines:
        w = words(l["text"]); allw += w
        if l["who_raw"] == "NARR":
            narrw += w
    est = allw * 60 / WPM + GAP * len(lines)
    m = {"scènes": len(scenes), "mots": allw, "durée estimée": "%d:%02d" % (est // 60, est % 60),
         "narrateur %": round(100 * narrw / max(1, allw)), "répliques de persos": sum(l["who_raw"] != "NARR" for l in lines)}
    # 1. ouverture : la 1re phrase est le titre, on est DANS la situation (pas de flash-back ni flash-forward)
    first = lines[0]["text"] if lines else ""
    if not re.match(r"(Et si|Dans cette)", first):
        err.append("La 1re phrase doit être le titre (« Et si tu… ? » ou « Dans cette VILLE… »).")
    for i, s in enumerate(scenes):
        for l in s["lines"]:
            if l["who_raw"] == "NARR" and FLASHBACK.search(l["text"]):
                err.append(f"Scène {i + 1} « {s['title']} » : flash-back (« {FLASHBACK.search(l['text']).group(0)} »). TOI avance dans l'ordre.")
            if FLASHFWD.search(l["text"]):
                err.append(f"Scène {i + 1} : flash-forward (« {FLASHFWD.search(l['text']).group(0)} »). On commence dans la situation.")
    # 2. durée et nombre de scènes (TOI : ~25 scènes de ~35 s, 13 à 16 min)
    if not 810 <= est <= 960:
        (err if not 720 <= est <= 1020 else warn).append(f"Durée estimée {m['durée estimée']} (viser 13:30 à 16:00 ; TOI ~15 min).")
    if not 22 <= len(scenes) <= 40:
        err.append(f"{len(scenes)} scènes (viser 26 à 36 situations, une toutes les ~30 s comme TOI).")
    for i, s in enumerate(scenes):
        sw = sum(words(l["text"]) for l in s["lines"])
        if sw * 60 / WPM > 60:
            warn.append(f"Scène {i + 1} « {s['title']} » dure ~{sw * 60 // WPM} s (> 60 s ; TOI : une situation = 15 à 45 s).")
    # 3. le narrateur raconte (« tu »), les persos ne placent que la réplique qui fait rire
    #    (TOI « toutes les langues », relu le 14/12 : ~80 % de narration, répliques de 3 à 10 mots)
    if not 65 <= m["narrateur %"] <= 92:
        (err if not 55 <= m["narrateur %"] <= 95 else warn).append(
            f"Narrateur = {m['narrateur %']} % du texte (viser 70 à 85 % comme TOI) : le narrateur raconte en « tu », "
            "les persos ne disent que la réplique de chute.")
    longs = [l for l in lines if l["who_raw"] != "NARR" and words(l["text"]) > 16]
    if len(longs) > 3:
        warn.append(f"{len(longs)} répliques de persos de plus de 16 mots : chez TOI une réplique est courte, le narrateur fait le reste.")
    # 3b. le pouvoir n'est jamais expliqué : on le découvre en le voyant marcher
    expl = [l["text"] for l in lines if EXPLAIN.search(l["text"])]
    m["phrases d'explication"] = len(expl)
    if len(expl) > 2:
        err.append(f"{len(expl)} phrases qui expliquent les règles du pouvoir (ex. « {expl[0][:60]} ») : "
                   "TOI ne l'explique jamais, on le comprend en le voyant marcher (1 phrase max).")
    # 4. le pouvoir sert à CHAQUE scène, et chaque scène finit sur une chute
    pw = [p.lower() for p in meta.get("power", [])]
    if not pw:
        err.append("« power » manquant dans le bloc json (mots qui montrent que le pouvoir sert).")
    for i, s in enumerate(scenes):
        t = " ".join(l["text"] for l in s["lines"]).lower()
        if pw and not any(p in t for p in pw):
            warn.append(f"Scène {i + 1} « {s['title']} » : le pouvoir n'y sert pas (aucun de {pw}).")
        last = s["lines"][-1] if s["lines"] else None
        if last and last["who_raw"] == "NARR" and words(last["text"]) > 14:
            warn.append(f"Scène {i + 1} « {s['title']} » finit sur une longue phrase du narrateur : finir sur une réplique de chute.")
        if not s["set"]:
            err.append(f"Scène {i + 1} « {s['title']} » : ligne « @ lieu | rôle=place » manquante.")
    sets = {s["set"] for s in scenes if s["set"]}
    if len(sets) < 10:
        warn.append(f"{len(sets)} lieux différents (TOI : ~16 en 15 min).")
    # 5. (supprimé le 14/12) : TOI ne pose aucune question en commentaire dans « toutes les langues ».
    # 6. escalade par l'audience : au moins 3 paliers chiffrés qui montent
    vals = []
    for l in lines:
        for a in AUDIENCE.finditer(l["text"]):
            n = float(a.group(1).replace(" ", "").replace(" ", "").replace(",", "."))
            vals.append(n * (1e6 if a.group(2) else 1))
    rising = sum(1 for a, b in zip(vals, vals[1:]) if b > a)
    m["paliers d'audience"] = len(vals)
    if len(vals) < 3 or rising < 2:
        warn.append("Escalade par l'audience faible : au moins 3 chiffres qui montent (classe → vidéo virale → direct/télé).")
    # 6b. indices cachés : chaque graine (meta "seeds") apparaît tôt, sans insister, puis revient dans la révélation finale
    seeds = [x.lower() for x in meta.get("seeds", [])]
    if not seeds:
        warn.append("Pas de « seeds » dans le bloc json : prévoir 3 indices vus sans y faire attention, rappelés dans la révélation finale.")
    else:
        end = " ".join(l["text"].lower() for s in scenes[-2:] for l in s["lines"])
        early = [" ".join(l["text"].lower() for l in s["lines"]) for s in scenes[:-3]]
        bad = [x for x in seeds if not (x in end and any(x in t for t in early))]
        if bad:
            warn.append(f"Indices pas plantés tôt ou pas rappelés à la fin : {bad}.")
    # 6c. enjeux légers : ni dette ni méchant ; la chute vient du pouvoir, pas d'un drame
    heavy = [l["text"] for l in lines if HEAVY.search(l["text"])]
    if heavy:
        warn.append(f"Enjeu lourd (« {heavy[0][:50]} ») : TOI reste léger, l'escalade vient du public, pas d'une dette ou d'un méchant.")
    # 7. distribution : âges (18 ans et plus pour les persos principaux), tics qui reviennent
    for name, c in cast.items():
        if c.get("age") is not None and c["age"] < 18 and not c.get("figurant"):
            err.append(f"{name} a {c['age']} ans : persos principaux de 18 ans et plus (règle de Bryan du 13/12).")
        if name != "NARR" and name not in cast:
            pass
    unknown = sorted({l["who_raw"] for l in lines} - set(cast) - {"NARR"})
    if unknown:
        err.append(f"Persos absents du « cast » : {', '.join(unknown)}.")
    reps: dict[str, int] = {}
    for l in lines:
        if l["who_raw"] != "NARR":
            reps[l["text"]] = reps.get(l["text"], 0) + 1
    tics = [t for t, n in reps.items() if n >= 2]
    m["répliques qui reviennent"] = len(tics)
    if len(tics) < 3:
        warn.append("Moins de 3 répliques-tics qui reviennent (TOI : chaque perso a sa réplique).")
    # 8. phrases courtes
    sent = [x for l in lines for x in re.split(r"(?<=[.!?…])\s+", l["text"]) if x.strip()]
    avg = sum(words(x) for x in sent) / max(1, len(sent))
    m["mots par phrase"] = round(avg, 1)
    if avg > 12:
        warn.append(f"Phrases trop longues ({avg:.1f} mots en moyenne, viser 5 à 12).")
    # 9. boucle début/fin : un élément de la 1re scène revient dans la dernière
    if scenes and len(scenes) > 2:
        a = set(re.findall(r"\b[a-zàâéèêîôûç]{6,}\b", " ".join(l["text"].lower() for l in scenes[0]["lines"])))
        b = set(re.findall(r"\b[a-zàâéèêîôûç]{6,}\b", " ".join(l["text"].lower() for l in scenes[-1]["lines"])))
        if not (a & b) - {"talent", "toujours", "maintenant"}:
            warn.append("Pas de boucle début/fin visible (un objet ou un perso de la 1re scène qui revient dans la dernière).")
    return err, warn, m


def tagged(who: str, text: str) -> str:
    """Balises d'émotion Eleven v4 (anglais minuscule) sur quelques répliques."""
    if text.startswith("["):
        return text
    if who == "narr":
        return ("[mysterious] " + text) if text.startswith(("Et si", "Dans cette")) else text
    if text.isupper() or text.count("!") >= 2:
        return "[shouting] " + text
    if "!" in text:
        return "[excited] " + text
    if "…" in text and len(text) < 40:
        return "[hesitant] " + text
    return text


def build(doc: dict) -> dict:
    meta = doc["meta"]
    cast = meta.get("cast", {})
    role = {n: c["role"] for n, c in cast.items()}
    names = sorted(((n, c["role"]) for n, c in cast.items()), key=lambda x: -len(x[0]))
    hero = next((c["role"] for c in cast.values() if c.get("hero")), next(iter(role.values()), "hero"))
    out = []
    for s in doc["scenes"]:
        sc = {"set": s["set"], "cast": dict(s["cast"]), "lines": []}
        shown: set[str] = set()
        for l in s["lines"]:
            who = "narr" if l["who_raw"] == "NARR" else role[l["who_raw"]]
            if who != "narr" and who not in sc["cast"]:
                free = [p for p in ("a", "b", "c", "d") if p not in sc["cast"].values()]
                sc["cast"][who] = free[0] if free else "far"
            ln = {"who": who, "text": tagged(who, l["text"])}
            if who == "narr":   # voix off posée sur le perso dont on parle (sinon le héros)
                on = hero if hero in sc["cast"] else next(iter(sc["cast"]), hero)
                for n, r in names:
                    nm = n.title().replace("Toi", "Tu")
                    if r in sc["cast"] and re.search(r"\b" + re.escape(nm.split()[-1]) + r"\b", l["text"]):
                        on = r
                        break
                ln["on"] = on
            for pat, e in EXPR:
                if re.search(pat, l["text"]):
                    ln["expr"] = e
                    break
            for pat, prop in (meta.get("show") or {}).items():   # un gros plan d'objet : 1 fois par objet et par scène
                if re.search(pat, l["text"], re.I) and prop not in shown:
                    ln["show"] = prop
                    shown.add(prop)
                    break
            for pat, act in (meta.get("do") or {}).items():
                if re.search(pat, l["text"], re.I):
                    ln["do"] = act
                    if act == "handshake":   # moteur : do "handshake:<rôle>" = avec qui on se serre la main
                        other = next((r for n, r in names if r != hero and r in sc["cast"]
                                      and re.search(r"\b" + re.escape(n.title().split()[-1]) + r"\b", l["text"])), None)
                        other = other or next((r for r in sc["cast"] if r != hero and r != who), None)
                        if other:
                            ln["do"] = "handshake:" + (other if who == hero or who == "narr" else who)
                        else:
                            del ln["do"]
                    break
            if l.get("label"):
                ln["label"] = l["label"]
            sc["lines"].append(ln)
        out.append(sc)
    voices = {c["role"]: c["voice"] for c in cast.values() if c.get("voice") and c["role"] != hero}
    spec = {"real": True, "film": True, "extras_badges": False, "skin": "beige", **(meta.get("spec") or {}),
            "roles": {c["role"]: c.get("look", {}) for c in cast.values()}}
    return {"title": doc["title"], "spec": spec, "voices": voices, "music_style": meta.get("music_style", "light_toi"), "scenes": out}


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("check", "build"):
        print(__doc__)
        return 2
    doc = parse(argv[1])
    err, warn, m = check(doc)
    print(" · ".join(f"{k} : {v}" for k, v in m.items()))
    for e in err:
        print("ERREUR  " + e)
    for w in warn:
        print("à revoir " + w)
    print("OK" if not err else f"{len(err)} erreur(s) bloquante(s)")
    if argv[0] == "build":
        if err and "--force" not in argv:
            return 1
        js = build(doc)
        json.dump(js, open(argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"→ {argv[2]} : {len(js['scenes'])} scènes, {sum(len(s['lines']) for s in js['scenes'])} répliques, "
              f"{sum(len(l['text']) for s in js['scenes'] for l in s['lines'])} caractères")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
