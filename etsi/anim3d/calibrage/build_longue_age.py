"""13/12 Longue test « Et si tu pouvais choisir ton ÂGE chaque matin ? » : script texte (script_v2.md) → script longue_auto.

    python3 etsi/anim3d/calibrage/build_longue_age.py script_v2.md etsi/anim3d/calibrage/longue_age.json

Chaque section du script est découpée en scènes (lieu + distribution) par des phrases repères ; chaque réplique
devient une ligne (who, text, on, expr, do, show). Le badge au-dessus du héros = son âge du jour.
"""
import json
import re
import sys

ROLES = {
    "hero":   {"top": "hoodie", "color": "#2f5fe0", "pants": "#2a2f45", "hair": "bald", "strings": "#7fd0ff"},
    "hero7":  {"top": "hoodie", "color": "#2f5fe0", "pants": "#2a2f45", "hair": "bald", "strings": "#7fd0ff", "kid": True, "tall": 0.82},
    "hero30": {"top": "hoodie", "color": "#2f5fe0", "pants": "#2a2f45", "hair": "bald", "strings": "#7fd0ff", "tall": 1.32, "beard": True},
    "hero80": {"top": "hoodie", "color": "#2f5fe0", "pants": "#2a2f45", "hair": "bald", "tall": 1.18, "wrinkles": True,
               "oldHair": "#e8e8ee", "stoop": 14, "mustache": "#e8e8ee"},
    "lou":    {"top": "hoodie", "color": "#f07aa8", "pants": "#e87aa8", "hair": "pigtails", "hairColor": "#6a3a22", "girl": True, "kid": True,
               "tall": 0.86, "clip": "#f2c12e"},
    "papi":   {"top": "cardigan", "color": "#8a6a4a", "inner": "#e8dcc4", "pants": "#4a4a52", "hair": "short", "hairColor": "#d8d8de",
               "tall": 1.22, "wrinkles": True, "mustache": "#d8d8de", "stoop": 8, "acc": ["glasses"]},
    "papi20": {"top": "shirt", "color": "#9a3a3a", "pants": "#3a3a4a", "hair": "short", "hairColor": "#3a2416", "tall": 1.3},
    "maman":  {"top": "cardigan", "color": "#5aa0a8", "inner": "#f4f4f4", "pants": "#3a4a6a", "hair": "bun", "hairColor": "#5a3420",
               "girl": True, "tall": 1.25, "earrings": True},
    "enzo":   {"top": "hoodie", "color": "#c8402e", "pants": "#2a2f45", "hair": "spiky", "hairColor": "#2a1a12", "tall": 1.12, "strings": "#f4f4f4"},
    "noah":   {"top": "hoodie", "color": "#f2a72e", "pants": "#3a5a9a", "hair": "spiky", "hairColor": "#2a1a12", "kid": True, "tall": 0.72},
    "bonnaud": {"top": "dress", "color": "#6a3a8a", "pants": "#6a3a8a", "hair": "bob", "hairColor": "#141018", "girl": True,
                "bigGlasses": "#1a1a22", "longDress": True, "tall": 1.27},
    "kader":  {"top": "shirt", "color": "#f4f4f4", "pants": "#3a3a4a", "hair": "short", "hairColor": "#1a1410", "tall": 1.28, "beard": "rgba(40,30,30,0.7)",
               "acc": ["stubble"]},
    "ferrand": {"top": "hoodie", "color": "#1f6a3a", "pants": "#1a1a22", "hair": "short", "hairColor": "#6a4a2a", "tall": 1.3, "acc": ["cap"],
                "accColor": "#1f6a3a"},
    "rene":   {"top": "jacket", "color": "#3a4a7a", "pants": "#4a4a52", "hair": "short", "hairColor": "#c8c8ce", "tall": 1.2, "wrinkles": True,
               "acc": ["cap"], "accColor": "#1a1a22", "stoop": 10},
    "orga":   {"top": "jacket", "color": "#e0a020", "pants": "#3a3a4a", "hair": "ponytail", "hairColor": "#8a4a20", "girl": True, "tall": 1.26},
}
VOICES = {"lou": "F", "papi": "V", "papi20": "H", "maman": "FA", "enzo": "G", "bonnaud": "FA", "kader": "H", "ferrand": "H",
          "rene": "t4fHUMAMZxaaV2inHOnb", "orga": "FA",
          "hero30": "main", "hero80": "c21jLBggoCD9R3AJ2nTU", "hero7": "main"}
WHO = {"TOI": "hero", "LOU": "lou", "PAPI": "papi", "MAMAN": "maman", "ENZO": "enzo", "MME BONNAUD": "bonnaud", "M. KADER": "kader",
       "M. FERRAND": "ferrand", "MONSIEUR RENÉ": "rene", "L'ORGANISATRICE": "orga", "NARR": "narr"}
AGE_ROLE = {"7": "hero7", "13": "hero", "30": "hero30", "80": "hero80", "20": "papi20"}

# (repère : début de phrase qui ouvre la scène, lieu, distribution {rôle: place}, héros du moment)
H = "hero"
SCENES = [
    ("Et si tu pouvais choisir", "stadium_real", {"hero30": "a", "enzo": "b"}, "hero30"),
    ("Profite.", "park_night_real", {"hero30": "tower_gate"}, "hero30"),
    ("Dimanche, tu as eu 13 ans", "kitchen_real", {H: "a", "lou": "b", "maman": "door_k", "papi": "chair"}, H),
    ("Papi Jo est horloger", "workshop_real", {H: "a", "papi": "bench_w"}, H),
    ("Lou te tend son cadeau", "kitchen_real", {H: "a", "lou": "b"}, H),
    ("Le soir, tu remontes la clé. La molette", "teen_bedroom_real", {H: "room_mid"}, H),
    ("Lundi, 7 h. Dring", "teen_bedroom_real", {"hero7": "room_mid"}, "hero7"),
    ("Dans le couloir, Lou", "kitchen_real", {"hero7": "a", "lou": "b", "papi": "door_k"}, "hero7"),
    ("Et toi, tu choisirais", "teen_bedroom_real", {H: "room_mid"}, H),
    ("À 7 ans, impossible", "kitchen_real", {"hero7": "a", "papi": "b"}, "hero7"),
    ("Au parc, il y a le grand toboggan", "park_real", {"hero7": "slide", "papi": "bench_p"}, "hero7"),
    ("À la boulangerie, M. Kader se penche", "bakery_real", {"hero7": "a", "papi": "b", "kader": "counter_b"}, "hero7"),
    ("@BONNAUD_TEL", "hallway_real", {"bonnaud": "hall_a"}, "hero7"),
    ("@PAPI_TEL", "bakery_real", {"papi": "b", "hero7": "a", "kader": "counter_b"}, "hero7"),
    ("Sur le chemin du retour", "park_real", {"hero7": "a", "papi": "b"}, "hero7"),
    ("À minuit pile, dans ton lit", "teen_bedroom_real", {H: "room_mid"}, H),
    ("Mardi, tu mets 13", "schoolyard_real", {H: "yard_a"}, H),
    ("À 16 h, Mme Bonnaud", "hallway_real", {H: "hall_a", "bonnaud": "hall_b"}, H),
    ("Le soir, Lou s'assoit", "teen_bedroom_real", {H: "room_mid", "lou": "bed"}, H),
    ("Mercredi, 7 h. Dring", "teen_bedroom_real", {"hero80": "room_mid"}, "hero80"),
    ("Dans le bus", "bus_real", {"hero80": "aisle_b", "enzo": "seat_l"}, "hero80"),
    ("Au collège, tu montes", "hallway_real", {"hero80": "hall_a", "bonnaud": "hall_b"}, "hero80"),
    ("L'après-midi, Lou veut voir", "petanque_real", {"hero80": "a", "lou": "d", "rene": "b"}, "hero80"),
    ("En rentrant, M. Kader", "bakery_real", {"hero80": "a", "kader": "counter_b"}, "hero80"),
    ("Jeudi, 13 ans", "stadium_real", {H: "a", "enzo": "b", "ferrand": "bench"}, H),
    ("À la boulangerie, Enzo", "bakery_real", {H: "a", "enzo": "b", "noah": "c", "kader": "counter_b"}, H),
    ("Vendredi soir. Lou", "kitchen_real", {H: "a", "lou": "b"}, H),
    ("Tu montes. Lou est assise", "teen_bedroom_real", {H: "room_mid", "lou": "bed"}, H),
    ("Samedi, 7 h. Dring. 30 ans", "kitchen_real", {"hero30": "a", "papi": "chair"}, "hero30"),
    ("9 h 14, au stade", "stadium_real", {"hero30": "a", "enzo": "b"}, "hero30"),
    ("11 heures. Lou t'emmène", "fair_real", {"hero30": "a", "lou": "b"}, "hero30"),
    ("L'après-midi, tu fabriques", "kitchen_real", {"hero30": "a", "lou": "b"}, "hero30"),
    ("À 21 heures, tu vas quand même", "gym_real", {"hero30": "stand", "ferrand": "court"}, "hero30"),
    ("Sur le terrain, Enzo", "gym_real", {"hero30": "stand", "enzo": "b"}, "hero30"),
    ("23 heures, au parc", "park_night_real", {"hero30": "a", "lou": "b", "enzo": "c", "noah": "d", "orga": "path_n"}, "hero30"),
    ("Avant que tu dises un mot", "park_night_real", {"hero30": "tower_gate", "lou": "tower_top"}, "hero30"),
    ("Enzo arrive en courant", "park_night_real", {"hero30": "tower_gate", "enzo": "c", "noah": "d"}, "hero30"),
    ("Toi, tu te mets de profil", "park_night_real", {H: "tower_top", "lou": "tower_top"}, H),
    ("Vous arrivez sur la place", "plaza_night_real", {H: "a", "lou": "b", "enzo": "c", "noah": "d", "orga": "stage_p"}, H),
    ("Lundi, le coach", "stadium_real", {H: "a", "enzo": "b", "ferrand": "bench"}, H),
    ("Dimanche matin, le réveil", "kitchen_real", {H: "a", "papi20": "stove"}, H),
]
NAME_ON = [("Lou", "lou"), ("Papi", "papi"), ("Enzo", "enzo"), ("Mme Bonnaud", "bonnaud"), ("M. Kader", "kader"), ("Le coach", "ferrand"),
           ("M. Ferrand", "ferrand"), ("Monsieur René", "rene"), ("Un monsieur à béret", "rene"), ("Maman", "maman"), ("Noah", "noah"),
           ("L'organisatrice", "orga"), ("Elle ", "lou"), ("Il te regarde", "enzo"), ("Il retourne", "papi")]
EXPR = [(r"rit|applaudit|content|coucou|saute au cou", "laugh"), (r"pâle|tout blanc|recule|panique|hurle", "shock"),
        (r"pleure|triste|regarde ses chaussures|C'est pas grave", "sad"), (r"honte|grimpe|glisse|glacé", "nervous"),
        (r"Profite|Titulaire|tu as attendu ça", "smug")]


def tagged(who, text):
    """Balises d'émotion v4 (anglais minuscule) sur quelques répliques."""
    if who == "narr":
        if text.startswith(("Et si tu pouvais", "Profite", "Revenons")):
            return "[mysterious] " + text
        return text
    if "!" in text:
        return "[shouting] " + text
    if who in ("papi", "bonnaud"):
        return "[deadpan] " + text
    return text


def main(src, dst):
    lines = []
    for raw in open(src, encoding="utf-8"):
        m = re.match(r"^([A-ZÉ][A-ZÉ .']+?)(?: \((\d+)\))?(?: \(tél\.\))? : (.+)$", raw.strip())
        if m:
            lines.append((m.group(1).strip(), m.group(2), m.group(3).strip(), "(tél.)" in raw))
    out_scenes, cur = [], None
    for who_raw, age, text, tel in lines:
        key = None
        if tel and who_raw == "MME BONNAUD":
            key = "@BONNAUD_TEL"
        elif tel is False and who_raw == "PAPI" and cur and cur["_key"] == "@BONNAUD_TEL":
            key = "@PAPI_TEL"
        else:
            for mark, *_ in SCENES:
                if not mark.startswith("@") and text.startswith(mark):
                    key = mark
        if key:
            mark, setk, cast, hero = next(s for s in SCENES if s[0] == key)
            cur = {"_key": key, "set": setk, "cast": dict(cast), "lines": [], "_hero": hero}
            out_scenes.append(cur)
        who = WHO[who_raw]
        if who == "hero":
            who = AGE_ROLE.get(age or "", cur["_hero"])
        if who == "papi" and age:
            who = AGE_ROLE[age]
        if who not in cur["cast"] and who != "narr":
            free = [p for p in ("a", "b", "c", "d") if p not in cur["cast"].values()]
            cur["cast"][who] = free[0] if free else "far"
        ln = {"who": who, "text": tagged(who, text)}
        if who == "narr":
            on = cur["_hero"]
            for nm, r in NAME_ON:
                if text.startswith(nm) and r in cur["cast"]:
                    on = r
            ln["on"] = on if on in cur["cast"] else next(iter(cur["cast"]))
        for pat, e in EXPR:
            if re.search(pat, text):
                ln["expr"] = e
        if re.search(r"réveil|la clé|cadenas|molette", text) and who == "narr":
            ln["show"] = "alarm_clock"
        if re.search(r"tires? deux fois sur ton oreille", text):
            ln["do"] = "ear_tug"
        lines_ = cur["lines"]
        lines_.append(ln)
        if tel and who == "bonnaud":
            ln["do"] = "phone"
    # transformation de minuit : le héros de 30 ans rétrécit (plan dédié), puis le héros de 13 ans
    for sc in out_scenes:
        for ln in sc["lines"]:
            if ln["text"].startswith("Minuit. Sur la place"):
                ln["do"] = "transform:hero"; ln["expr"] = "shock"
    # 13/12 tour en fer : Lou grimpe et reste accrochée en haut ; le héros (13 ans) passe la grille de profil, grimpe, puis ils redescendent
    for sc in out_scenes:
        L = sc["lines"]
        if sc["_key"] == "Avant que tu dises un mot":
            sc["cast"]["lou"] = [-0.12, -4.0]
            L[0]["climb"] = {"lou": [0, 8.4]}; sc["extras"] = 0
            L[3]["on"] = "lou"; L[3]["expr"] = "scared"
        if sc["_key"] == "Enzo arrive en courant":
            sc["extras"] = 0; sc["heights"] = {"lou": 8.4}; sc["cast"]["lou"] = [-0.12, -4.0]
        if sc["_key"] == "Toi, tu te mets de profil":
            sc["cast"] = {"hero": "tower_gate", "lou": [-0.12, -4.0], "enzo": "c", "noah": "d"}
            sc["heights"] = {"lou": 8.4}; sc["extras"] = 0
            L[0]["do"] = "walk_to:ladder"
            L[1]["climb"] = {"hero": [0, 7.0]}
            L[8]["climb"] = {"hero": [7.0, 0], "lou": [8.4, 0]}
            L[9]["on"] = "enzo"
            for ln in L:
                if ln["who"] == "lou":
                    ln.setdefault("expr", "scared")
    script = {
        "spec": {"real": True, "exposure": 1.1, "extras_badges": False, "badge_icon": "clock", "skin": "beige", "roles": ROLES,
                 "grade": {"tintH": [0.035, 0.015, -0.03], "sat": [1.0, 1.12, 1.04]}, "fireworks_from": 726.9},
        "voices": VOICES,
        "badges": {"hero": 13, "hero7": 7, "hero30": 30, "hero80": 80},
        "scenes": [{k: v for k, v in sc.items() if not k.startswith("_")} for sc in out_scenes],
    }
    json.dump(script, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n = sum(len(s["lines"]) for s in script["scenes"])
    print(f"{len(script['scenes'])} scènes, {n} répliques, {sum(len(l['text']) for s in script['scenes'] for l in s['lines'])} caractères")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
