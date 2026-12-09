import json, sys, copy
src = json.load(open('assets/short3d_rendu/short3d_corps_1_college/work/short_anim.spec.json'))
END = 20.4
def C(role, action, pos=None, **k):
    d = {"role": role, "action": action, "facing": "auto", "move": "", "holding": "", "outfit": "", "moving": False}
    if pos: d["pos"] = pos
    d.update(k); return d
def S(a, b, framing, chars, camera="dolly", focus=0, items=None, **k):
    d = {"start": a, "end": b, "says": "", "bg": "classroom_toi", "framing": framing, "camera": camera, "mood": "", "chars": chars, "focus": focus,
         "items": items or [], "fx": [], "thought": "", "big": "", "label": "", "tag": "", "sfx": []}
    d.update(k); return d
gang = [C("dylan", "laugh", "left"), C("kevin", "point", "far_right"), C("sami", "laugh", "far_left")]
shots = [
    S(0.0, 1.0, "wide", [C("lucas", "doze", "center"), C("ines", "write", "right")], camera="zoom_in"),
    S(1.0, 1.84, "closeup", [C("lucas", "shock", "center")], camera="zoom_in"),
    S(1.84, 2.52, "extreme", [C("lucas", "scared", "center")], camera="dolly"),
    S(2.52, 3.8, "wide", gang + [C("lucas", "scared", "center")], camera="pan_left", focus=0),
    S(3.8, 4.56, "closeup", [C("dylan", "angry", "left", gesture="fist")], camera="zoom_in"),
    S(4.56, 7.6, "insert", [], items=[{"name": "desk_carved", "place": "big", "count": 1, "label": ""}], camera="zoom_in"),
    S(7.6, 9.06, "wide", gang + [C("lucas", "sad", "center")], camera="pan_right", focus=3, extras_action="laugh"),
    S(9.06, 10.1, "medium", [C("lucas", "phone", "center"), C("ines", "think", "right")], camera="dolly"),
    S(10.1, 12.4, "insert", [], items=[{"name": "phone_threats", "place": "big", "count": 1, "label": ""}], camera="zoom_in"),
    S(12.4, 13.1, "closeup", [C("lucas", "tremble", "center")], camera="shake"),
    S(13.1, 15.3, "insert", [], items=[{"name": "arm_bruises", "place": "big", "count": 1, "label": ""}], camera="zoom_in"),
    S(15.3, 16.8, "closeup", [C("lucas", "cry", "center")], camera="dolly"),
    S(16.8, 17.5, "medium", [C("lucas", "pack", "center"), C("ines", "sad", "right")], camera="pan_left"),
    S(17.5, END, "insert", [], paper="Maman, / je veux plus y aller. / Lucas", camera="static"),
]
look = sys.argv[1] == "toi"
spec = {"W": 1920, "H": 1080, "title": "", "duration": END, "shots": shots, "words": [w for w in src["words"] if w["s"] < END],
        "hide_title": True, "engine": "3d", "lang": "fr", "skin": "beige"}
if look:
    spec.update(look="toi", captions=False)
else:
    spec = copy.deepcopy(spec)
    for s in spec["shots"]:
        s["bg"] = "school"; s.pop("extras_action", None)
        if s.get("paper"): s.pop("paper"); s["items"] = [{"name": "mom_note", "place": "big", "count": 1, "label": ""}]
        s["tag"] = "09:54 · PLUS QUE 6 MIN"
json.dump(spec, open(sys.argv[2], "w"), ensure_ascii=False)
print("ok", len(shots))
