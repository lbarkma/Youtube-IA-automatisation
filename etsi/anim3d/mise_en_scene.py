"""Mise en scène automatique (12/12) : d'un script découpé en « temps » (qui parle, à qui, ce qu'il fait)
à une spec complète pour le moteur 3D (plans, caméras, places, trajets, gestes, objets passés de main en main).

But (Bryan) : rendre des longues AUTOMATIQUEMENT avec la qualité de la chaîne TOI, sans caler chaque plan à la main.
Grammaire tirée du calibrage sur TOI (« payer pour respirer », 2:14-2:30) :
  - ~27 coupes/min : un plan dure 1,2 à 3 s, jamais plus de 3,2 s ;
  - plan d'ensemble au début d'une scène, puis alternance orateur / réaction (champ-contrechamp, amorce d'épaule) ;
  - un objet donné : plan à deux (les mains se touchent), gros plan des mains, réaction ;
  - qui se déplace MARCHE par les allées (jamais à travers les tables) puis se tourne vers son interlocuteur ;
  - qui écrit au tableau est filmé de dos, il avance avec le texte.

Entrée (dict ou JSON) :
{
  "set": "classroom_real",
  "cast": {"hero": "center", "prof": "board", "lea": "left"},          # place de départ (nom de place du décor) ou [x, z]
  "beats": [
    {"start": 0.0, "end": 3.1, "who": "prof", "to": "class", "do": "talk", "expr": "sly", "react": "smug"},
    {"start": 3.1, "end": 5.0, "who": "hero", "do": "walk_to:prof"},
    {"start": 5.0, "end": 7.5, "who": "hero", "to": "prof", "do": "give:coin", "expr": "nervous", "react": "content"},
    {"start": 7.5, "end": 10.0, "who": "prof", "do": "write", "board": "INVENTEZ UNE PUB"}
  ]
}
Sortie : la liste des plans (spec["shots"]) + champs globaux (board).
"""
from __future__ import annotations

import json
import re
import math
import random
import sys

# ------------------------------------------------------------------ géographie des décors (mêmes repères que lib/sets_real.js)
SETS = {
    "classroom_real": {
        "bounds": (-4.5, 4.5, -4.0, 4.1),
        "slots": {"far_left": (-2.2, 1.65), "left": (-1.2, 1.65), "center": (-0.4, 1.65), "right": (0.4, 1.65), "far_right": (2.2, 1.65),
                  "board": (0.5, 3.75), "board_write": (0.3, 3.95), "board_right": (-1.75, 2.9), "board_mid": (0.9, 3.85),
                  "teacher_desk": (-2.2, 3.85), "at_desk": (-2.25, 2.5)},
        "seated": {"far_left", "left", "center", "right", "far_right"},
        "aisles": [-3.6, -1.7, 0.0, 1.7, 3.6],     # allées entre les tables (tables par deux)
        "front_z": 3.0,                             # couloir devant le tableau
        "desk_zone": (-3.3, 2.4),                   # z des rangées de tables (min, max)
        "board_z": 4.3,
        "wide_front": {"cam_pos": [3.0, 2.0, 3.7], "cam_look": [-0.8, 0.95, 0.6], "cam_fov": 55},   # depuis le tableau, toute la classe face caméra
        "wide_back": {"cam_pos": [0.7, 2.55, -2.9], "cam_look": [0.3, 1.25, 3.9], "cam_fov": 46},    # du fond, élèves de dos, prof au tableau
    },
    # 12/12 autres lieux réalistes (lib/sets_real2.js). Pas de tables à contourner : desk_zone vide, allées = libre.
    "hallway_real": {
        "near_wide": True,
        "bounds": (-1.05, 1.05, -8.7, 8.7),   # caméra jamais dans les casiers
        "slots": {"hall_a": (-0.5, 2.0), "hall_b": (0.5, 1.6), "locker": (-0.95, 0.4), "door": (1.25, -0.8), "hall_far": (0.0, -4.5), "hall_near": (0.2, 4.2)},
        "seated": set(), "aisles": [-1.2, -0.4, 0.4, 1.2], "front_z": 99, "desk_zone": (99, 99), "board_z": 99,
        "wide_front": {"cam_pos": [0.9, 1.75, 6.5], "cam_look": [-0.2, 1.1, -2.0], "cam_fov": 50},
        "wide_back": {"cam_pos": [-0.9, 1.8, -7.5], "cam_look": [0.2, 1.1, 2.5], "cam_fov": 50},
    },
    "schoolyard_real": {
        "near_wide": True,
        "bounds": (-11, 11, -12, 12),
        "slots": {"yard_a": (-0.6, 0.6), "yard_b": (0.6, 0.3), "bench": (-3.5, 1.9), "yard_far": (0.0, -3.8), "entrance": (0.0, -12.5), "yard_c": (1.4, 1.6)},
        "seated": set(), "aisles": [-3, -1.5, 0, 1.5, 3], "front_z": 99, "desk_zone": (99, 99), "board_z": 99,
        "wide_front": {"cam_pos": [1.8, 1.9, 5.2], "cam_look": [-0.3, 1.1, -1.0], "cam_fov": 50},
        "wide_back": {"cam_pos": [-1.3, 2.0, -6.2], "cam_look": [0.3, 1.0, 1.0], "cam_fov": 48},
    },
    "cafeteria_real": {
        "bounds": (-6.7, 6.7, -5.7, 5.7),
        "slots": {"caf_a": (0.0, 2.72), "caf_b": (-0.8, 2.72), "caf_c": (0.8, 2.72), "caf_d": (0.0, 4.08), "counter": (5.6, -1.0), "caf_aisle": (2.1, 1.8)},
        "seated": {"caf_a", "caf_b", "caf_c", "caf_d"}, "stand_dz": 1.6, "aisles": [-2.1, 2.1, 6.0], "front_z": 5.0, "desk_zone": (-4.0, 4.3), "board_z": 6.0,
        "wide_front": {"cam_pos": [3.2, 2.0, 5.6], "cam_look": [-0.8, 0.9, 0.0], "cam_fov": 55},
        "wide_back": {"cam_pos": [-3.5, 2.3, -5.4], "cam_look": [0.6, 1.0, 3.0], "cam_fov": 50},
    },
    "pool_real": {   # 13/12 piscine couverte (lib/sets_real2.js) : persos sur la plage à droite du bassin
        "near_wide": True,
        "bounds": (-7.6, 7.6, -11.6, 11.6),
        "slots": {"pool_a": (3.6, 4.2), "pool_b": (4.6, 3.6), "pool_edge": (3.1, 2.2), "pool_front": (-1.5, 6.4), "pool_block": (-2.0, -10.9), "pool_bench": (4.4, 7.5)},
        "seated": set(), "aisles": [3.2, 4.4, 5.6], "front_z": 99, "desk_zone": (99, 99), "board_z": 99,
        "wide_front": {"cam_pos": [6.6, 2.3, 10.8], "cam_look": [-1.0, 0.4, -2.0], "cam_fov": 55},
        "wide_back": {"cam_pos": [-5.8, 2.6, -11.2], "cam_look": [2.0, 0.6, 4.0], "cam_fov": 50},
    },
    "teen_bedroom_real": {
        "bounds": (-2.1, 2.1, -1.95, 1.95), "near_wide": True, "wide_dist": 2.3,   # 12/12 chambre : perso seul → ensemble serré, pas une pièce vide
        "slots": {"bed": (-0.95, -0.1), "desk_chair": (1.0, -1.0), "room_mid": (0.0, 0.6), "door_room": (1.6, 1.6), "window": (1.0, -1.5)},
        "seated": {"desk_chair"}, "aisles": [0.0], "front_z": 99, "desk_zone": (99, 99), "board_z": 99,
        "wide_front": {"cam_pos": [1.9, 1.7, 1.95], "cam_look": [-0.3, 1.0, -1.0], "cam_fov": 66},
        "wide_back": {"cam_pos": [-1.95, 1.75, 1.9], "cam_look": [0.6, 1.0, -1.2], "cam_fov": 66},
    },
}
# 13/12 lieux de la longue « choisir ton âge » (lib/sets_real3.js) : persos autour de l'origine, décor riche derrière (-z) ET devant (+z, contrechamps)
def _inside(bounds, slots, m=0.45):
    """15/12 banc d'essai : la place « far » (z = -3) tombait DERRIÈRE le mur de la cuisine → une place HORS de la pièce y est ramenée."""
    x0, x1, z0, z1 = bounds
    return {n: p if x0 <= p[0] <= x1 and z0 <= p[1] <= z1 else (round(min(max(p[0], x0 + m), x1 - m), 3), round(min(max(p[1], z0 + m), z1 - m), 3)) for n, p in slots.items()}


def _gen(bounds, slots, front, back, fov=52, **k):
    return {"near_wide": True, "bounds": bounds, "slots": {"a": (-0.6, 0.6), "b": (0.6, 0.3), "c": (1.4, 1.2), "d": (-1.4, 1.3), "far": (0.0, -3.0), **slots},
            "seated": set(k.pop("seated", ())), "aisles": [-1.5, 0.0, 1.5], "front_z": 99, "desk_zone": (99, 99), "board_z": 99,
            "wide_front": {"cam_pos": front[0], "cam_look": front[1], "cam_fov": fov}, "wide_back": {"cam_pos": back[0], "cam_look": back[1], "cam_fov": fov}, **k}
SETS.update({
    "stadium_real": _gen((-14, 14, -14, 14), {"hoop": (-0.3, -0.9), "fence_in": (0.0, -3.2), "fence_out": (0.0, -4.6), "bench": (2.2, 0.6)},
                         ([2.2, 1.8, 5.4], [-0.4, 1.4, -2.0]), ([-1.8, 1.9, -6.5], [0.3, 1.0, 1.0])),
    "kitchen_real": _gen((-2.6, 2.6, -2.3, 2.6), {"table": (0.2, 0.2), "stove": (-1.2, -1.4), "door_k": (1.9, 1.2), "chair": (-0.7, 0.4)},
                         ([1.7, 1.7, 2.5], [-0.4, 1.1, -1.0]), ([-1.9, 1.75, -1.6], [0.6, 1.0, 1.2]), fov=62, wide_dist=2.4),
    "workshop_real": _gen((-2.6, 2.6, -2.4, 2.6), {"bench_w": (-0.2, -0.9), "door_w": (1.7, 1.4)},
                          ([1.7, 1.7, 2.4], [-0.4, 1.1, -1.2]), ([-1.8, 1.75, -1.8], [0.5, 1.0, 1.2]), fov=62, wide_dist=2.4),
    "park_real": _gen((-14, 14, -14, 14), {"slide": (-0.8, -1.4), "bench_p": (2.0, 0.4), "path": (0.6, 1.8)},
                      ([2.4, 1.8, 5.6], [-0.5, 1.4, -2.0]), ([-2.0, 1.9, -6.0], [0.3, 1.0, 1.0])),
    "petanque_real": _gen((-12, 12, -12, 12), {"pitch": (0.0, -1.2), "wall_p": (-1.6, -2.6)},
                          ([2.2, 1.8, 5.0], [-0.4, 1.1, -2.0]), ([-1.8, 1.9, -5.4], [0.3, 1.0, 1.0])),
    "fair_real": _gen((-14, 14, -14, 14), {"queue": (-0.8, -1.2), "booth": (1.8, -0.8)},
                      ([2.4, 1.8, 5.6], [-0.5, 1.8, -3.0]), ([-2.0, 1.9, -6.0], [0.3, 1.2, 1.0])),
    "bakery_real": _gen((-2.8, 2.8, -2.0, 2.8), {"counter_b": (-0.2, -0.7), "door_b": (1.7, 1.6)},
                        ([1.6, 1.7, 2.6], [-0.4, 1.2, -1.4]), ([-1.8, 1.75, -1.2], [0.5, 1.0, 1.6]), fov=60, wide_dist=2.4),
    "bus_real": _gen((-0.9, 0.9, -5.5, 5.5), {"seat_l": (-0.55, 0.2), "aisle_b": (0.15, 0.6), "seat_r": (0.55, -0.6)},
                     ([0.6, 1.75, 3.6], [-0.2, 1.1, -2.0]), ([-0.6, 1.75, -3.6], [0.2, 1.1, 2.0]), fov=64, wide_dist=2.2),
    "gym_real": _gen((-12, 12, -10, 10), {"stand": (0.0, 1.2), "court": (0.0, -3.5)},
                     ([2.0, 2.2, 4.6], [-0.4, 1.3, -3.0]), ([-1.8, 1.9, -5.0], [0.3, 1.4, 1.5])),
    "park_night_real": _gen((-14, 14, -14, 14), {"tower_gate": (0.0, -2.4), "tower_top": (0.0, -3.6), "ladder": (0.12, -3.98), "path_n": (0.6, 1.4), "lake_n": (-2.2, 0.8)},
                            ([2.4, 1.8, 5.4], [-0.3, 2.0, -3.0]), ([-2.0, 1.9, -6.5], [0.3, 1.0, 1.0])),
    "plaza_night_real": _gen((-14, 14, -14, 14), {"stage_p": (0.0, -1.5)},
                             ([2.2, 1.7, 5.2], [-0.4, 1.9, -3.0]), ([-2.0, 1.9, -6.0], [0.3, 1.0, 1.0])),
})
try:   # 14/12 lieux de la longue « copier un talent » (fichier tenu par ce fil-là)
    try:
        from .sets5 import SETS5
    except ImportError:
        from sets5 import SETS5
    SETS.update(SETS5)
except ImportError:
    pass
for _g in SETS.values():   # toutes les places de tous les lieux (même ceux ajoutés plus tard) dans la pièce
    if _g.get("bounds"):
        _g["slots"] = _inside(_g["bounds"], _g["slots"])

SET_ALIASES = {"classe_real": "classroom_real", "couloir_real": "hallway_real", "cour_real": "schoolyard_real",
               "cantine_real": "cafeteria_real", "chambre_real": "teen_bedroom_real", "piscine_real": "pool_real"}

FACE_NEXT = {"sly": "smug", "smug": "sly", "stern": "think", "angry": "stern", "nervous": "scared", "scared": "nervous", "sad": "tired",
             "content": "smile", "smile": "grin", "think": "calm", "neutral": "think", "shock": "dazed", "laugh": "grin", "calm": "content",
             "pained": "sad", "tired": "sad", "grin": "smile"}
WALK_SPEED = 1.15   # m/s (marche posée, comme TOI)
MIN_SHOT, MAX_SHOT = 1.2, 3.0

# gestes : ce que fait l'orateur selon son état (assis / debout)
TALK_STAND = ["talk", "present", "palms_low", "point", "shrug", "hold_pen", "pen_hip"]
LISTEN_STAND = ["idle", "hips", "arms_crossed", "clasp", "hold_pen", "fid_phone", "fid_strings", "fid_rub", "fid_pen", "fid_phone"]   # 12/12 TOI : les ados qui écoutent s'occupent les mains (téléphone, cordons, stylo)   # celui qui écoute debout ne reste pas les bras ballants
TALK_SIT = ["sit_talk", "talk", "fid_tap", "shrug", "fid_pen", "fid_chin"]
REACT_SIT = {"shock": "shock", "laugh": "laugh", "sad": "sad", "angry": "angry", "scared": "scared", "smug": "fidget", "content": "fidget", "nervous": "nervous"}
NARR_STAND = ["idle", "hips", "arms_crossed", "clasp", "fid_phone", "fid_strings", "fid_rub", "look_around", "think", "palms_low", "idle"]
PEN_ACTS = {"hold_pen": "palms_low", "pen_hip": "hips", "fid_pen": "fid_rub", "pen_coin": "hips", "pen_chest": "arms_crossed", "pen_l": "idle"}   # 13/12 hors de la classe
ARMS_UP = {"celebrate", "cheer", "dance", "jump", "strong", "throw_up", "raise_hand"}   # gestes qui sortent du cadre serré
EMOTION_ACTIONS = {"shock", "laugh", "cry", "angry", "scared", "think", "facepalm", "celebrate", "nervous", "sad", "tremble", "panic", "cower", "shrug", "point", "wave", "phone", "read", "doze", "clap", "climb", "ear_tug", "shrink",
                   "scratch_head", "thumbs_up", "raise_hand", "hand_out", "look_hand", "piano", "guitar", "chop", "throw_up", "wipe_apron", "film", "hum", "bise", "elbow", "head_down", "hand_mouth", "point_self", "rub_hands", "cheeks", "peace", "fan", "stretch", "salute", "hands_up", "count", "beckon",
                   "facepalm", "cheer", "jump", "hug", "eat", "drink", "devour", "fist", "arms_crossed", "back_away", "hips", "dance"}


DUO = {   # 14/12 gestes à deux : écart (m), geste de celui qui fait, de l'autre, expressions
    "bise": (0.64, "bise", "bise", "smile_closed", "smile_closed"),
    "hug": (0.58, "hug", "hug", "smile_closed", "relief"),
    "elbow": (0.9, "elbow", "elbow", "grin", "grin"),
    "highfive": (0.9, "cheer", "cheer", "laugh", "laugh"),
}


REACT_TO = {   # 14/12 réaction par défaut de celui qui écoute, selon l'émotion de celui qui parle
    "shock": "shock", "angry": "scared", "stern": "nervous", "laugh": "laugh", "grin": "smile", "sad": "sad", "cry": "sad",
    "sly": "think", "smug": "stern", "nervous": "think", "scared": "shock", "think": "think", "suspicious": "nervous",
    "smile": "smile", "content": "smile", "tired": "tired", "dazed": "dazed",
}


def _d(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _path_from(keys, off):
    """Clés [t, [x, z]] décalées de off s : la position à l'instant off devient la 1re clé (jamais deux clés à t=0)."""
    if off <= 0:
        return keys
    out = []
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t0 <= off < t1:
            u = (off - t0) / ((t1 - t0) or 1)
            out.append([0.0, [round(p0[0] + (p1[0] - p0[0]) * u, 3), round(p0[1] + (p1[1] - p0[1]) * u, 3)]])
        if t1 > off:
            out.append([round(t1 - off, 2), p1])
    return out or [[0.0, keys[-1][1]]]


class Stage:
    def __init__(self, scene: dict, seed: int = 7):
        self.set_key = SET_ALIASES.get(scene.get("set", "classroom_real"), scene.get("set", "classroom_real"))
        self.G = SETS[self.set_key]
        self.rng = random.Random(seed)
        self.spec = scene.get("spec") or {}
        self.pos: dict[str, tuple[float, float]] = {}
        self.seated: dict[str, bool] = {}
        self.slot: dict[str, str | None] = {}
        for role, at in scene.get("cast", {}).items():
            if isinstance(at, (list, tuple)):
                self.pos[role] = (float(at[0]), float(at[1])); self.slot[role] = None; self.seated[role] = False
            else:
                self.pos[role] = self.G["slots"][at]; self.slot[role] = at; self.seated[role] = at in self.G["seated"]
        self.holding: dict[str, str | None] = {r: None for r in self.pos}
        self.shots: list[dict] = []
        self.board = None
        self.n_tight = 0
        self.n_extras = scene.get("extras")   # 13/12 nombre de figurants voulu dans cette scène (0 = personne autour)
        self.extras_at = scene.get("extras_at")   # 16/12 foule demandée par la scène (« 600 personnes devant la crêperie ») : places des figurants
        self.y: dict[str, float] = {r: float(v) for r, v in (scene.get("heights") or {}).items()}   # 13/12 persos en hauteur (tour, échelle)
        self.climb: dict[str, tuple] = {}   # rôle -> (t0, t1, y0, y1) pendant le temps en cours

    def yat(self, role, t):
        c = self.climb.get(role)
        if c:
            t0, t1, y0, y1 = c; k = min(1.0, max(0.0, (t - t0) / ((t1 - t0) or 1)))
            return y0 + (y1 - y0) * k
        return self.y.get(role, 0.0)

    # -------------------------------------------------------------- déplacements (par les allées)
    def aisle_of(self, x: float) -> float:
        return min(self.G["aisles"], key=lambda a: abs(a - x))

    def route(self, a, b):
        """Trajet A → B sans traverser les tables : allée de A, couloir devant le tableau, allée de B."""
        z0, z1 = self.G["desk_zone"]; fz = self.G["front_z"]
        pts = [a]
        in_desks = lambda p: z0 <= p[1] <= z1
        if in_desks(a):
            pts.append((self.aisle_of(a[0]), a[1]))
            if not (in_desks(b) and self.aisle_of(b[0]) == self.aisle_of(a[0])):
                pts.append((self.aisle_of(a[0]), fz))
        if in_desks(b):
            ab = self.aisle_of(b[0])
            if pts[-1][0] != ab or not in_desks(pts[-1]):
                if not in_desks(pts[-1]):
                    pts.append((ab, fz))
            pts.append((ab, b[1]))
        pts.append(b)
        out = [pts[0]]
        for p in pts[1:]:
            if _d(p, out[-1]) > 0.05:
                out.append(p)
        return out

    def stand_near(self, role_target: str, mover: str):
        """Où se tenir pour parler / donner quelque chose à role_target."""
        tx, tz = self.pos[role_target]
        if self.seated.get(role_target):   # à côté de la table, dans l'allée
            return (tx, tz + self.G.get("stand_dz", 0.95))   # devant sa table, face à lui (comme TOI : la prof devant le bureau de l'élève)
        mx, mz = self.pos[mover]
        d = _d((mx, mz), (tx, tz)) or 1.0
        k = 0.95 * max(1.0, (self.tall(role_target) + self.tall(mover)) / 2) / d   # 14/12 0,75 m : les deux persos se chevauchaient à l'écran   # 16/12 adultes « tall » = têtes dessinées plus grosses : l'écart grandit d'autant (Gus et toi tête contre tête)
        return (tx + (mx - tx) * k, tz + (mz - tz) * k)

    def walk(self, role: str, dest, t0: float):
        pts = self.route(self.pos[role], dest)
        keys, t = [[0.0, list(pts[0])]], 0.0
        for a, b in zip(pts, pts[1:]):
            t += _d(a, b) / WALK_SPEED
            keys.append([round(t, 2), [round(b[0], 3), round(b[1], 3)]])
        return keys, t

    # -------------------------------------------------------------- plans
    def char(self, role, action, expr=None, **k):
        c = {"role": role, "action": action, "xz": [round(self.pos[role][0], 3), round(self.pos[role][1], 3)]}
        if action == "read" and "hold" not in k and "holding" not in k and not self.holding.get(role) and getattr(self, "_read_obj", None):
            c["holding"] = self._read_obj   # 15/12 il lit CE dont on parle (la lettre), pas un livre sorti de nulle part
        if self.slot.get(role) and self.seated.get(role):
            c["pos"] = self.slot[role]; c.pop("xz")
        if expr:
            c["expr"] = expr
        if self.holding.get(role) and "hold" not in k:
            c["hold"] = {"right": self.holding[role]}
        c.update(k)
        if not self.seated.get(role) and "face_to" not in c and "path" not in c and "yaw_deg" not in c and not c.get("back") \
                and self.pos[role][1] > self.G["front_z"] + 0.3:
            c["yaw_deg"] = 180   # devant le tableau : face à la classe
        return c

    def pool(self, lst):
        """Gestes d'attente permis dans cette scène (sans objet sorti de nulle part)."""
        co = getattr(self, "can_obj", {"phone": True, "pen": True})
        out = [a for a in lst if not (a == "fid_phone" and not co["phone"]) and not (a in ("hold_pen", "fid_pen") and not co["pen"])]
        return out or ["idle"]

    def speaker_action(self, role, do):
        if do == "narr":   # 13/12 voix off : le héros vit la phrase (mains occupées, regard), pas toujours la main au menton
            return self.rng.choice(["fidget", "fid_rub", "desk_hands"] if self.seated.get(role) else self.pool(NARR_STAND))
        if do in EMOTION_ACTIONS:
            return do
        return self.rng.choice(TALK_SIT if self.seated.get(role) else TALK_STAND)

    def add(self, start, end, framing, chars, focus=0, **k):
        self._t = (start, end)
        if framing == "extreme" and (self.spec or {}).get("short"):   # 14/12 en 9:16 le très gros plan coupe le visage : gros plan
            framing = "closeup"
        have = {c["role"] for c in chars}   # tout le monde reste à sa place dans chaque plan (aucun faux raccord : une place vide se verrait)
        main = chars[focus]["role"] if chars else None
        for r in self.pos:
            if r not in have and len(chars) < 5:
                chars = chars + [self.char(r, "fidget" if self.seated.get(r) else "idle", _cast=True, **({"face_to": main} if main and not self.seated.get(r) else {}))]
        if self.set_key != "classroom_real" and chars and "cam_pos" not in k and framing in ("medium", "closeup", "extreme", "over_shoulder"):
            k.pop("angle", None); k.update(self.cam_for(chars[focus], framing, chars))   # 12/12 lieux étroits : caméra calculée ici (celle du moteur est faite pour la classe)
        if framing == "over_shoulder" and chars:   # 14/12 TOI : celui qui écoute au premier plan est vu de DOS (jamais son visage flou face à nous)
            lst = chars[focus].get("face_to")
            for c in chars:
                if c["role"] == lst and not self.seated.get(lst) and "back" not in c:
                    c["back"] = True
        for c in chars:   # 13/12 hauteur du perso (et montée / descente pendant le plan)
            r = c["role"]; y0, y1 = self.yat(r, start), self.yat(r, end)
            if abs(y0) > 0.01 or abs(y1) > 0.01:
                c["y"] = round(y0, 3)
                if abs(y1 - y0) > 0.01:
                    c["y_path"] = [[0, round(y0, 3)], [round(end - start, 3), round(y1, 3)]]
            if r in self.climb and "action" in c and c["action"] not in ("ear_tug",):
                c["action"] = "climb"; c.pop("seq", None); c["yaw_deg"] = 180; c.pop("face_to", None)   # face à l'échelle
            elif max(y0, y1) > 0.3 and c.get("action") not in ("ear_tug", "climb"):
                c["action"] = "cling"; c.pop("seq", None); c.pop("face_to", None)
                if c.get("expr") in (None, "neutral", "think", "calm", "smug", "sly", "content"):
                    c["expr"] = "scared"; c.pop("faces", None)   # accroché à 8 m du sol : jamais l'air serein   # en hauteur : accroché à l'échelle, jamais un geste de la vie courante
            if self.set_key != "classroom_real" and c.get("action") in PEN_ACTS:   # un stylo n'a rien à faire au parc ou au stade
                c["action"] = PEN_ACTS[c["action"]]
            if self.set_key != "classroom_real" and c.get("seq"):
                c["seq"] = [[tt, PEN_ACTS.get(aa, aa)] for tt, aa in c["seq"]]
        bd = self.G.get("bounds")   # 12/12 caméra posée : jamais dans un mur (couloir étroit, chambre)
        if bd and k.get("cam_pos"):
            cp = k["cam_pos"]; k["cam_pos"] = [round(min(max(cp[0], bd[0]), bd[1]), 3), cp[1], round(min(max(cp[2], bd[2]), bd[3]), 3)]
        if chars and k.get("cam_pos") and framing in ("closeup", "extreme", "medium"):   # 13/12 aucune tête collée à celle du sujet (devant ou derrière) dans un plan serré
            cp = k["cam_pos"]; fr0 = chars[focus]["role"]
            fx_, fz_ = (chars[focus].get("xz") or self.pos.get(fr0, (0, 0)))[:2] if chars[focus].get("xz") else self.pos.get(fr0, (0, 0))
            a0 = math.atan2(fx_ - cp[0], fz_ - cp[2]); d0 = _d((fx_, fz_), (cp[0], cp[2])) or 1
            lim = math.atan2({"closeup": 0.55, "extreme": 0.6, "medium": 0.36}[framing], d0)
            hide = list(k.get("hide") or [])
            for c in chars:
                r = c["role"]
                if r == fr0 or not c.get("_cast") or r in hide: continue
                qx, qz = (c.get("xz") or self.pos.get(r, (99, 99)))[:2]
                da = abs((math.atan2(qx - cp[0], qz - cp[2]) - a0 + math.pi) % (2 * math.pi) - math.pi)
                if da < lim:
                    hide.append(r)
            if hide:
                k["hide"] = hide
        if self.n_extras is not None:
            k.setdefault("extras", self.n_extras)
        if self.extras_at:
            k.setdefault("extras_at", self.extras_at)
        s = {"start": round(start, 3), "end": round(end, 3), "bg": self.set_key, "framing": framing, "chars": chars, "focus": focus,
             "camera": k.pop("camera", None) or ("auto" if (self.spec or {}).get("film") else self.rng.choice(["dolly", "static", "pan_left", "pan_right", "zoom_in"]))}
        s.update(k)
        if not self.shots:   # 13/12 état du lieu au 1er plan (la grue « film » est calculée après coup, quand les persos ont bougé)
            self._open_state = (dict(self.pos), dict(self.seated), dict(self.y))
        self.shots.append(s)

    DESK = {"classroom_real": (0.52, 0.765), "cafeteria_real": (0.42, 0.765)}
    PIANO_KEYS = {"station_real": (-1.0, 0.805, -1.64)}   # 16/12 clavier du vrai piano du décor (lib/sets_real5.js) : le gros plan des mains se pose dessus   # table devant un perso assis : (décalage vers l'avant, hauteur du plateau)

    def act_insert(self, s0, s1, who, show):
        on = show.get("on") or who
        x, z = self.pos.get(on, (0, 0)); dz, ty = self.DESK.get(self.set_key, (0.45, 0.76))
        if self.set_key == "cafeteria_real" and z > 3.4:
            dz = -dz   # en face, de l'autre côté de la table
        if not self.seated.get(on):
            ty = 0.76 if self.set_key in self.DESK else 0.01   # 14/12 debout sans table dans ce lieu : l'objet tombe / se renverse PAR TERRE (il flottait à 76 cm)
            if show["act"] in ("flip", "burn", "chop"):
                ty = 0.9   # 14/12 poêle / casserole : à hauteur du plan de travail ou du feu, jamais par terre
        px, pz = round(x + (0.08 if dz > 0 else -0.08) + (0.2 if show["act"] == "spill" else 0), 3), round(z + dz, 3)
        if self.set_key == "cafeteria_real":
            # plateaux tous les 0,7 m (larges de 0,42) : on pose l'objet dans l'espace libre le plus proche, sinon il est caché par l'assiette
            tx = min((-4.2, 0.0, 4.2), key=lambda c: abs(c - x))
            px = round(tx + min((-1.4, -0.7, 0.0, 0.7, 1.4), key=lambda g: abs(tx + g - (x + 0.2))), 3)
        sg = 1 if dz > 0 else -1
        role = (self.spec.get("roles") or {}).get(show.get("by") or who) or {}
        pr = {"kind": "act_" + show["act"], "pos": [px, ty, pz], "color": show.get("color"), "overflow": show.get("overflow", True),
              "sleeve": show.get("sleeve") or role.get("color") or "#2f5fe0", "name": show.get("name"), "at": show.get("at", 0.15)}
        if show.get("n"):
            pr["n"] = int(show["n"])
        pr = {k: v for k, v in pr.items() if v is not None}
        if show["act"] == "piano":   # 16/12 clavier en gros plan + mains du perso (jamais un perso qui joue dans le vide, piano dans le dos)
            kp = self.PIANO_KEYS.get(self.set_key)
            if kp:
                px, ty, pz = kp
            else:   # lieu sans piano : clavier sur pieds devant lui
                px, ty, pz = round(x, 3), 0.82, round(z + 0.45, 3); pr["stand"] = True
            pr["pos"] = [px, ty, pz]; pr["float"] = True   # posé sur le clavier du décor ou sur ses pieds : jamais « rangé » sur une autre surface (settle l'avait mis par terre)
            self.add(s0, s1, "insert", [], camera="dolly", props3d=[pr], cam_shake=0.15, hide=list(self.pos),
                     cam_pos=[round(px + 0.14, 3), round(ty + 0.55, 3), round(pz + 0.62, 3)], cam_look=[round(px - 0.02, 3), round(ty + 0.02, 3), round(pz - 0.06, 3)], cam_fov=52, near_cull=0.25)   # vue des yeux du pianiste : clavier, mains, manches qui sortent par le bas
            return
        if show["act"] == "juggle":   # 16/12 massues qui tournent en l'air au-dessus des deux mains (bras qui sortent par le bas)
            px, ty, pz = round(x, 3), 1.15, round(z + 0.35, 3); nj = int(show.get("n") or 3)
            pr["pos"] = [px, ty, pz]; pr["float"] = True   # les massues sont EN L'AIR : pas de surface à chercher
            self.add(s0, s1, "insert", [], camera="dolly", props3d=[pr], cam_shake=0.2, hide=list(self.pos),
                     cam_pos=[round(px + 0.15, 3), round(ty + 0.12, 3), round(pz + 1.25 + 0.12 * nj, 3)], cam_look=[px, round(ty + 0.25 + 0.035 * nj, 3), pz], cam_fov=50, near_cull=0.25)   # recul et visée selon le nombre de massues (arcs plus hauts)
            return
        if show["act"] in ("flip", "burn", "chop"):   # 14/12 crêpe qui saute (monte de 55 cm) / casserole qui fume : vue de 3/4 assez large pour TOUT voir
            sl = self.G.get("slots") or {}
            spot = next(((k, sl[k]) for k in ("stove", "counter", "counter_b", "pass", "table") if k in sl), None)
            if spot:   # posé SUR le feu / le comptoir / la table du décor (jamais en l'air à côté d'une table)
                px, pz = round(spot[1][0], 3), round(spot[1][1], 3); ty = 0.76 if spot[0] == "table" else 1.0
                pr["pos"] = [px, ty, pz]
                cx, cz = 0.0, 0.8   # caméra du côté de la pièce (jamais dans le mur derrière le feu)
                L = math.hypot(cx - px, cz - pz) or 1.0; ux, uz = (cx - px) / L, (cz - pz) / L
            else:
                ux, uz = 0.3, sg * 0.95; L = math.hypot(ux, uz); ux, uz = ux / L, uz / L
            up = {"flip": 0.24, "chop": 0.12}.get(show["act"], 0.3)
            dd = {"flip": 1.2, "chop": 0.72}.get(show["act"], 1.05)
            if show["act"] == "chop":   # le bras qui coupe arrive de CÔTÉ (jamais vers l'objectif : la manche cachait tout)
                pr["rotY"] = round(math.atan2(ux, uz) + math.pi * 1.22, 3)   # 3/4 : bras vers le fond sur le côté, oignon vu de biais
            self.add(s0, s1, "insert", [], camera="dolly", props3d=[pr], cam_shake=0.2, hide=list(self.pos),   # les persos ne bouchent JAMAIS l'objet (corps sans tête derrière la poêle)
                     cam_pos=[round(px + ux * dd + uz * 0.25, 3), round(ty + up + 0.2, 3), round(pz + uz * dd - ux * 0.25, 3)],
                     cam_look=[px, round(ty + up, 3), pz], cam_fov=48, near_cull=0.25)
            return
        pour = show["act"] == "pour"
        far = 0.5 if pour else 0.38   # renversé : vue plongeante, la flaque remplit l'image
        self.add(s0, s1, "insert", [], camera="dolly", props3d=[pr], cam_shake=0.3,
                 cam_pos=[round(px + (0.22 if pour else 0.2), 3), round(ty + (0.2 if pour else 0.4), 3), round(pz + sg * far, 3)],
                 cam_look=[round(px - 0.03 if pour else px - 0.02, 3), round(ty + (0.17 if pour else 0.005), 3), round(pz if pour else pz - sg * 0.02, 3)],
                 cam_fov=46 if pour else 42, near_cull=0.25)

    SET_TINT = {"crepe_real": "#c8804a", "resto_kitchen_real": "#b8a888", "classroom_real": "#a8b8c8", "kitchen_real": "#c8b090"}   # fond flou des inserts dessinés
    SMALL = {"ring", "coin", "key", "pill", "earring", "watch", "badge", "usb", "student_card", "glove", "onion"}

    def obj_insert(self, s0, s1, who, name):
        ft = (self.G.get("features") or {}).get(name)
        if ft:   # 16/12 l'objet fait partie du décor (la photo au mur de la crêperie) : la caméra va LE voir, personne ne le tient
            fx, fy, fz, nx, nz = ft
            self.add(s0, s1, "insert", [], camera="dolly", hide=list(self.pos),
                     cam_pos=[round(fx + nx * 0.95 - nz * 0.18, 3), round(fy + 0.05, 3), round(fz + nz * 0.95 + nx * 0.18, 3)],
                     cam_look=[fx, fy, fz], cam_fov=40, near_cull=0.3)
            return
        x, z = self.pos.get(who, (0, 0)); dz, ty = self.DESK.get(self.set_key, (0.45, 0.76))
        if name in self.SMALL and name != "onion":   # 15/12 RÈGLE GÉNÉRALE : petit objet = gros plan DESSINÉ de la main qui le tient (tenu à bout de bras, une bague faisait 5 pixels)
            role = (self.spec.get("roles") or {}).get(who) or {}
            self.add(s0, s1, "insert", [], camera="static", insert2d="hand_obj", sleeve=role.get("color") or "#2f5fe0",
                     insert_opts={"name": name, "glow": name in ("ring", "key", "badge", "earring", "watch")}, insert_color=self.SET_TINT.get(self.set_key, "#c8804a"))
            return
        if not self.seated.get(who):   # debout (pas de table) : il le TEND vers nous, gros plan visage + main (jamais un objet qui flotte)
            self.add(s0, s1, "medium", [self.char(who, "show_obj", None, hold={"right": name})], focus=0, camera="zoom_in")   # recadré plus bas (show_obj)
            return
        sg = 1 if dz > 0 else -1
        px, pz = round(x + 0.05, 3), round(z + sg * 0.35, 3)
        d = 0.16 if name in self.SMALL else 0.42
        self.add(s0, s1, "insert", [], camera="push_far" if (self.spec or {}).get("film") else "dolly",
                 props3d=[{"kind": name, "pos": [px, ty, pz], "rotY": 0.4}],
                 cam_pos=[round(px + d * 0.35, 3), round(ty + d * 0.55, 3), round(pz + sg * d, 3)],
                 cam_look=[px, round(ty + (0.01 if name in self.SMALL else 0.06), 3), pz], cam_fov=40, near_cull=0.2, **({"fx": ["sparkle"]} if name in self.SMALL else {}))

    FILM_MOVES = ["orbit_left", "truck_right", "dolly", "push_far", "orbit_right", "truck_left", "dolly", "orbit_left", "push_far", "truck_right"]

    def film_cameras(self):
        """13/12 caméra « film » (relevé TOI « toutes les langues ») : la caméra raconte.
        - 1er plan de chaque lieu = grue : vue d'en haut sur tout le lieu, descente jusqu'au visage de celui qui parle ;
        - ensuite les mouvements tournent (arc, travelling latéral avec parallaxe, avancée franche, glissé), jamais deux fois le même de suite ;
        - les plans posés exprès (static, locked, path, zoom sur un objet) restent tels quels."""
        if not self.shots:
            return
        s = self.shots[0]
        if s.get("framing") == "wide" and s.get("chars") and s["end"] - s["start"] >= 1.4:
            ch = s["chars"][s.get("focus", 0)]
            self._t = (s["start"], s["end"])
            now = (self.pos, self.seated, self.y)
            self.pos, self.seated, self.y = (dict(d) for d in self._open_state)
            for k in ("cam_pos", "cam_look", "cam_fov", "angle"):
                s.pop(k, None)
            s["framing"] = "closeup"
            if self.set_key != "classroom_real":
                s.update(self.cam_for(ch, "closeup", s["chars"]))
            elif self.seated.get(ch["role"]):
                s.update(self.seat_cam(ch["role"], "group"))
            s["camera"] = "crane_down"; s["crane_h"] = 1.5; s["crane_back"] = 2.3
            self.pos, self.seated, self.y = now
        last = s.get("camera"); j = 0
        for s in self.shots[1:]:
            cam = s.get("camera")
            if cam not in ("auto", "dolly", "pan_left", "pan_right") or s.get("framing") in ("insert", "pov", "wide", "extreme", "over_shoulder") or s.get("paper") or s["end"] - s["start"] < 1.0:
                if cam == "auto":
                    s["camera"] = "dolly"
                last = s["camera"]; continue
            while True:
                m = self.FILM_MOVES[j % len(self.FILM_MOVES)]; j += 1
                if m == "push_far" and s.get("framing") != "medium":
                    continue
                if s.get("framing") == "over_shoulder" and not m.startswith("orbit"):
                    continue
                if m != last:
                    break
            s["camera"] = m; last = m
            if m.startswith("truck"):
                s["truck"] = 0.7 if s.get("framing") == "closeup" else 0.9
            if m.startswith("orbit"):
                s["orbit"] = 0.4 if s.get("framing") == "over_shoulder" else 0.8   # amorce : petit arc, l'épaule reste au bord du cadre
        # 13/12 la tête change de couleur avec l'émotion (TOI : l'hôtesse devient rouge tomate pendant la phrase)
        FL = {"angry": ("red", 0.55), "shy": ("blush", 1.0), "love": ("blush", 1.0), "flattered": ("blush", 1.0),   # 14/12 Bryan : chez TOI il rougit (ombre rose sous les yeux)
               "embarrassed": ("red", 0.7), "scared": ("pale", 0.5), "shock": ("pale", 0.4), "sick": ("green", 0.6)}
        for s in self.shots:
            d = s["end"] - s["start"]
            for (fa, fb, fw, fc) in getattr(self, "_flushes", []):
                for c in s.get("chars", []):
                    if c["role"] == fw and s["start"] < fb and s["end"] > fa:
                        c["flush"] = [[round(max(0.0, fa - s["start"]) + 0.25, 2), fc, 0.85]] if fa > s["start"] - 0.5 else [[0, fc, 0.85]]
            for c in s.get("chars", []):
                if c.get("_cast") or c.get("flush"):
                    continue
                e = c.get("expr") if c.get("expr") in FL else next((e for _, e in (c.get("faces") or [])[::-1] if e in FL), None)
                if e:
                    col, k = FL[e]
                    c["flush"] = [[round(min(0.35, d * 0.25), 2), col, k]]

    def split(self, a, b):
        """Coupe [a, b] en plans de 1,2-3 s (rythme TOI ~27 coupes/min)."""
        if (self.spec or {}).get("short"):   # 14/12 Short : plans de 0,6-1 s pendant les 3 premières s (règle 20 k n°4), puis 2 s max
            mx = 1.0 if a < 3.0 else 2.0
            n = max(1, math.ceil((b - a) / mx))
            cuts = [a + (b - a) * i / n for i in range(n + 1)]
            return list(zip(cuts, cuts[1:]))
        n = max(1, math.ceil((b - a) / MAX_SHOT))
        if (b - a) / n > 2.4 and (b - a) / (n + 1) >= MIN_SHOT:
            n += 1
        cuts = [a + (b - a) * i / n for i in range(n + 1)]
        return list(zip(cuts, cuts[1:]))

    def seat_cam(self, role, kind, to=None):
        """12/12 TOI : angles variés sur un élève assis (caméra posée, dans la même salle).
        desk = au ras de la table devant lui (table et affaires au premier plan) ; profile = de côté depuis l'allée ;
        high_back = plongée par-dessus l'épaule (on voit ses mains et sa table) ; low = contre-plongée sur un adulte debout."""
        x, z = self.pos[role]
        if kind == "desk":
            sg = 1 if self.rng.random() < 0.5 else -1
            return {"cam_pos": [round(x + sg * 0.3, 3), 0.95, round(z + 1.35, 3)], "cam_look": [x, 1.0, z], "cam_fov": 46, "near_cull": 0.9}
        if kind == "group":   # TOI : 2 élèves côte à côte (sa table), cadrés à la poitrine, au niveau des tables
            ais = sorted(self.G.get("aisles") or [x - 0.8, x + 0.8])
            lo = max([a for a in ais if a <= x] or [x - 0.8]); hi = min([a for a in ais if a > x] or [x + 0.8])
            pc = (lo + hi) / 2 if hi - lo < 2.5 else x
            sg = 1 if self.rng.random() < 0.5 else -1
            return {"cam_pos": [round(pc + sg * 0.3, 3), 1.12, round(z + 1.7, 3)], "cam_look": [round(pc, 3), 0.98, z], "cam_fov": 44, "near_cull": 1.1}
        if kind == "profile":
            ax = self.aisle_of(x); sg = 1 if ax >= x else -1
            return {"cam_pos": [round(x + sg * 1.5, 3), 1.2, round(z + 0.2, 3)], "cam_look": [x, 1.08, z], "cam_fov": 40, "near_cull": 1.2}
        if kind == "high_back":
            sg = 1 if self.aisle_of(x) >= x else -1
            return {"cam_pos": [round(x + sg * 0.55, 3), 1.95, round(z - 0.75, 3)], "cam_look": [x, 0.85, round(z + 0.25, 3)], "cam_fov": 46, "near_cull": 0.9}
        if kind == "low":
            t = self.tall(role); dz = -1 if z > 2.5 else 1
            if to and to in self.pos:   # 15/12 : la contre-plongée se place DEVANT son visage (il regarde son interlocuteur), jamais dans son dos
                tx, tz = self.pos[to]; vx, vz = tx - x, tz - z; n = math.hypot(vx, vz) or 1.0; vx, vz = vx / n, vz / n
                a = math.radians(38) * (1 if self.rng.random() < 0.5 else -1); ca, sa = math.cos(a), math.sin(a)
                ux, uz = vx * ca - vz * sa, vx * sa + vz * ca; d = min(1.9, max(1.3, n * 0.7))
                return {"cam_pos": [round(x + ux * d, 3), 0.75, round(z + uz * d, 3)], "cam_look": [x, round(1.45 * t, 3), z], "cam_fov": 44, "near_cull": 1.0}
            return {"cam_pos": [round(x + 0.5, 3), 0.75, round(z + dz * 1.9, 3)], "cam_look": [x, round(1.45 * t, 3), z], "cam_fov": 44, "near_cull": 1.0}
        return {"angle": kind}

    def cam_for(self, ch, framing, chars):
        """Caméra posée pour un perso dans n'importe quel lieu : devant son visage, de 3/4, côté où il y a de la place."""
        role = ch["role"]; x, z = self.pos[role]; tall = self.tall(role)
        t0, t1 = getattr(self, "_t", (0, 0))
        hy = (1.08 if self.seated.get(role) else round((1.19 if self.kid(role) else 1.6) * tall, 3)) + self.yat(role, (t0 + t1) / 2)   # 13/12 un enfant a la tête plus bas   # 13/12 + hauteur (tour)   # 12/12 22h : centre réel de la tête debout (1.42 coupait le haut du crâne)
        other = ch.get("face_to")
        if other in self.pos and _d(self.pos[other], (x, z)) > 0.05 and not self.seated.get(role):   # assis : il regarde toujours devant lui (+z)
            ox, oz = self.pos[other]; L = _d((ox, oz), (x, z)); dx, dz = (ox - x) / L, (oz - z) / L
        else:
            dx, dz = 0.0, 1.0
        bd = self.G.get("bounds") or (-99, 99, -99, 99)
        if framing == "over_shoulder" and other in self.pos:   # derrière l'épaule de celui qui écoute
            ox, oz = self.pos[other]; px, pz = -dz, dx
            cands = []
            for sd in (1, -1):   # 13/12 lieu étroit (couloir) : les murs rognent le recul → on cherche une place à au moins 1,1 m de celui qui écoute, tête hors de l'axe
                for back in (2.4, 2.0, 1.6, 1.2, 0.8):
                    for side in (1.0, 1.4, 1.8, 2.2):
                        cx = min(max(ox + dx * back + px * sd * side, bd[0]), bd[1]); cz = min(max(oz + dz * back + pz * sd * side, bd[2]), bd[3])
                        ux, uz = x - cx, z - cz; L = math.hypot(ux, uz) or 1; ux, uz = ux / L, uz / L
                        wx, wz = ox - cx, oz - cz; along = wx * ux + wz * uz; perp = abs(wx * uz - wz * ux)
                        lat = perp / max(0.3, along); dl = math.hypot(wx, wz)
                        if along <= 0.2:   # celui qui écoute doit être ENTRE la caméra et le sujet
                            continue
                        cands.append((lat >= 0.6 and dl >= 1.9, lat >= 0.5 and dl >= 1.6, min(dl, 2.4) - abs(lat - 0.8), lat, dl, cx, cz))   # 14/12 TOI : l'épaule de celui qui écoute reste PETITE au bord du cadre (plus loin, plus décalée)
            if not cands or max(cands)[-3] < 1.85 or max(cands)[-4] < 0.5:   # 14/12 Bryan (planche v2) : tête floue géante sur la moitié de l'image → sans recul suffisant, pas d'amorce
                return self.cam_for(ch, "medium", [c for c in chars if c.get("role") != other] or chars)
            *_, cx, cz = max(cands)   # assez loin et décalé : l'épaule au bord du cadre, pas une tête géante qui cache l'autre
            # 14/12 l'amorce est POUSSÉE au bord : on vise un peu à côté du sujet, du côté opposé à l'épaule (TOI : épaule = 1/6 de l'image)
            vx, vz = x - cx, z - cz; Lv = math.hypot(vx, vz) or 1; nx, nz = -vz / Lv, vx / Lv
            sgn = 1 if (ox - cx) * nx + (oz - cz) * nz < 0 else -1
            lk = [round(x + sgn * nx * 0.6, 3), hy - 0.1, round(z + sgn * nz * 0.6, 3)]
            return {"cam_pos": [round(cx, 3), round(max(hy, 1.6 * self.tall(other)) + 0.22, 3), round(cz, 3)], "cam_look": lk, "cam_fov": 40, "near_cull": 0.4}   # 14/12 un peu au-dessus de l'épaule : la tête de l'amorce descend au bord bas du cadre
        dist = {"medium": 1.6, "closeup": 1.3, "extreme": 0.95, "wide": self.G.get("wide_dist", 3.6)}.get(framing, 1.5)   # 12/12 plus serré, comme TOI (persos qui remplissent l'image)
        high = role in self.climb or self.y.get(role, 0) > 0.3
        if high and framing != "wide":   # 13/12 sur l'échelle : caméra plus loin, de face (hors de la tour et de ses entretoises)
            dist *= 1.7
        if framing in ("medium", "closeup", "extreme"):   # 13/12 un adulte « tall » a une tête plus grande : on recule d'autant (sinon tête coupée, badge dessus)
            dist *= max(0.85, tall)
        best = None
        def hidden(cx, cz):   # un autre perso de la scène entre la caméra et le sujet ?
            sx, sz = x - cx, z - cz; L2 = sx * sx + sz * sz or 1
            for r2, (qx, qz) in self.pos.items():
                if r2 == role: continue
                u = ((qx - cx) * sx + (qz - cz) * sz) / L2
                if 0.05 < u < 0.92 and _d((cx + sx * u, cz + sz * u), (qx, qz)) < 0.45: return True
                if 1.0 <= u < 2.6 and _d((cx + sx * u, cz + sz * u), (qx, qz)) < 0.32 * u: return True   # 13/12 juste DERRIÈRE le sujet : les deux têtes se chevaucheraient
                dq, ds = _d((qx, qz), (cx, cz)), math.sqrt(L2)   # 14/12 test d'ANGLE : un perso plus près de la caméra paraît plus large (dos qui cache l'autre en plan large)
                if 0.3 < dq < ds:
                    sep = abs(math.atan2(math.sin(math.atan2(qz - cz, qx - cx) - math.atan2(sz, sx)), math.cos(math.atan2(qz - cz, qx - cx) - math.atan2(sz, sx))))
                    if sep < math.atan(0.5 * self.tall(r2) / dq) + math.atan(0.35 / ds): return True
            return False
        for ang in ((15, -15, 30, -30, 45, -45) if high else (35, -35, 50, -50, 20, -20, 70, -70, 90, -90, 110, -110)):
            r = math.radians(ang); vx, vz = dx * math.cos(r) - dz * math.sin(r), dx * math.sin(r) + dz * math.cos(r)
            cx = min(max(x + vx * dist, bd[0]), bd[1]); cz = min(max(z + vz * dist, bd[2]), bd[3])
            got = _d((cx, cz), (x, z)) - (5 if hidden(cx, cz) else 0)
            if best is None or got > best[0] + 0.15:
                best = (got, cx, cz)
        _, cx, cz = best
        ly = hy - {"medium": 0.14, "wide": 0.55}.get(framing, 0.0) + (0.1 if framing == "extreme" else 0) + (0.06 if framing == "closeup" else 0)   # 13/12 place pour le badge au-dessus de la tête   # 12/12 22h : tête jamais coupée en haut
        d_real = _d((cx, cz), (x, z))
        if framing in ("medium", "closeup") and d_real < dist * 0.8:   # caméra bloquée par un mur : on recule le regard vers le haut de la tête
            ly += 0.08
        return {"cam_pos": [round(cx, 3), round(hy + (0.25 if framing == "wide" else 0.04), 3), round(cz, 3)], "cam_look": [x, round(ly, 3), z], **({"cam_head": round(hy, 3)} if framing in ("medium", "closeup", "extreme") else {}),
                "cam_fov": {"medium": 42, "closeup": 36, "extreme": 30, "wide": 48}.get(framing, 42), "near_cull": 0.8}

    def duo_cam(self, a, b):
        """18/12 plan à deux serré (TOI) : caméra sur la perpendiculaire de la ligne a-b, du côté le plus dégagé, assez près pour que
        les deux têtes remplissent l'image ; visée entre les deux têtes."""
        (ax, az), (bx, bz) = self.pos[a][:2], self.pos[b][:2]
        mx, mz = (ax + bx) / 2, (az + bz) / 2; L = _d((ax, az), (bx, bz)) or 1
        px, pz = -(bz - az) / L, (bx - ax) / L
        tall = max(self.tall(a), self.tall(b)); dd = max(1.75 * L, 1.6) * (1 + 0.5 * (tall - 1))   # les deux têtes à moins de 0,45 du centre (sinon le moteur écarte celle du bord)
        bd = self.G.get("bounds")
        def room(sg):
            cx, cz = mx + sg * px * dd, mz + sg * pz * dd
            if bd: cx, cz = min(max(cx, bd[0]), bd[1]), min(max(cz, bd[2]), bd[3])
            return _d((cx, cz), (mx, mz)) + (0.4 if sg * pz > 0 else 0)   # à place égale : du côté de la caméra par défaut (+z)
        sg = 1 if room(1) >= room(-1) else -1
        cx, cz = mx + sg * px * dd, mz + sg * pz * dd
        if bd: cx, cz = min(max(cx, bd[0]), bd[1]), min(max(cz, bd[2]), bd[3])
        hy = 1.45 * (1 + 0.45 * (tall - 1)); ly = max(hy - 0.12, 1.85 * tall + 0.18 - 0.8 * 0.404 * _d((cx, cz), (mx, mz)))   # haut du plus grand crâne dans l'image
        return {"cam_pos": [round(cx, 3), round(hy + 0.05, 3), round(cz, 3)], "cam_look": [round(mx, 3), round(ly, 3), round(mz, 3)], "cam_fov": 44, "near_cull": 0.8, "duo": True}

    def kid(self, role):
        return bool(((self.spec.get("roles") or {}).get(role) or {}).get("kid"))

    def tall(self, role):
        return float(((self.spec.get("roles") or {}).get(role) or {}).get("tall") or 1.0)

    def others_present(self, *exclude):
        return [r for r in self.pos if r not in exclude]

    # -------------------------------------------------------------- un « temps » du script
    def beat(self, bt: dict, first: bool):
        a, b = float(bt["start"]), float(bt["end"])
        sh0, tx0 = bt.get("show"), (bt.get("_txt") or bt.get("text") or "")
        ro = sh0 if isinstance(sh0, str) and sh0 in ("red_letter", "paper", "book") else \
            "red_letter" if re.search(r"lettre|facture|courrier|paperasse|papier", tx0, re.I) else None
        if ro or not hasattr(self, "_read_obj"):
            self._read_obj = ro   # reste le papier dont la scène parle (une phrase suivante sans le mot « lettre » ne sort pas un livre)
        who, to = bt["who"], bt.get("to")
        if bt.get("flush"):   # 13/12 la tête de celui qui parle change de couleur pendant la réplique (« rouge tomate »)
            self.__dict__.setdefault("_flushes", []).append((a, b, bt.get("flush_who") or who, bt["flush"]))
        if bt.get("translate"):   # 13/12 bulle de traduction (drapeau + VO petite + VF grosse) sur les plans où celui qui parle est le sujet
            self.__dict__.setdefault("_trans", []).append((a, b, bt.get("translate_who") or who, dict(bt["translate"])))
        if bt.get("live"):   # 13/12 la scène est filmée EN DIRECT : interface de live par-dessus (spectateurs qui montent, commentaires, cœurs)
            self.__dict__.setdefault("_lives", []).append((a, b, dict(bt["live"])))
        for L in ([bt["label"]] if isinstance(bt.get("label"), dict) else bt.get("label") or []):   # 14/12 étiquette de pouvoir (« TALENT COPIÉ ») : posée sur le perso jusqu'à {"off": true}
            self.__dict__.setdefault("_labels", []).append((a + float(L.get("at", 0.4)), L.get("role") or who, dict(L)))
        for r, v in (bt.get("heights") or {}).items():
            self.y[r] = float(v)
        for r, (y0, y1) in (bt.get("climb") or {}).items():
            self.climb[r] = (a, b, float(y0), float(y1))
        try:
            self._beat(bt, first, a, b, who, to)
        finally:
            for r, c in list(self.climb.items()):
                self.y[r] = c[3]
            self.climb = {}

    def _beat(self, bt, first, a, b, who, to):
        if bt.get("do") in ("piano", "guitar"):   # 16/12 RÈGLE : jouer d'un instrument = gros plan des MAINS sur l'instrument (piano dans le dos, mains dans le vide sinon) ; le perso, lui, fredonne
            if bt["do"] == "piano" and not bt.get("show"):
                bt["show"] = {"act": "piano"}
            bt["do"] = "hum"
        do = bt.get("do", "talk"); expr = bt.get("expr"); react = bt.get("react")
        to_role = to if to in self.pos else None
        if bt.get("wide") and b - a >= 1.2 and self.set_key != "classroom_real":   # 16/12 RÈGLE : la voix parle d'une FOULE (« 600 personnes devant la crêperie ») → plan large d'abord, on la voit
            m = b if b - a < 2.6 else a + min(2.0, (b - a) / 2)
            cs = [self.char(who, "idle", expr)] + [self.char(r, "idle", _cast=True) for r in self.pos if r != who]
            self._t = (a, m)
            self.add(a, m, "wide", cs, focus=0, camera="dolly", **self.cam_for(cs[0], "wide", cs))
            if m >= b - 0.05:
                return
            a = m

        if do.startswith("walk_to:"):
            target = do.split(":", 1)[1]
            dest = self.stand_near(target, who) if target in self.pos else self.G["slots"][target]
            if target not in self.pos:   # 16/12 RÈGLE : la place visée est occupée (« tu t'assois » au piano de Gus) → l'occupant se décale d'un pas vers le centre, jamais deux persos l'un dans l'autre
                for r_, p_ in list(self.pos.items()):
                    if r_ != who and _d(p_, dest) < 0.45:
                        sx = 0.9 if p_[0] <= 0 else -0.9
                        self.pos[r_] = (round(p_[0] + sx, 3), round(p_[1] + 0.25, 3)); self.slot[r_] = None; self.seated[r_] = False
            keys, dur = self.walk(who, dest, a)
            self.seated[who] = False; self.slot[who] = None
            face = target if target in self.pos else None
            for i, (s0, s1) in enumerate(self.split(a, b)):
                self._t = (s0, s1)
                off = s0 - a
                path = _path_from(keys, off)   # trajet vu depuis le début du plan (déjà arrivé = immobile à l'arrivée)
                ch = {"role": who, "action": "idle", "path": path, "expr": expr or "neutral"}
                if face:
                    ch["face_to"] = face
                cs = [ch] + ([self.char(face, "idle" if not self.seated.get(face) else "fidget", _cast=True)] if face else [])
                if off >= dur - 0.1 and i > 0 and self.set_key != "classroom_real":   # déjà arrivé : plan à deux serré (pas un 2e plan large où on le perd)
                    self.pos[who] = tuple(keys[-1][1])
                    ch.pop("path", None); ch["xz"] = [round(v, 3) for v in keys[-1][1]]   # immobile à l'arrivée : position fixe (sinon mise au point perdue)
                    self.add(s0, s1, "closeup", cs, focus=0)
                    continue
                # caméra FIXE qui voit tout le trajet (une caméra qui suit le marcheur peut traverser un meuble) : depuis le tableau, puis du fond
                if self.G.get("near_wide"):   # couloir / cour : ensemble rapproché sur celui qui marche (on ne le perd pas dans le décor)
                    self.add(s0, s1, "wide", cs, focus=0, camera="static", **self.cam_for({"role": who, **({"face_to": face} if face else {})}, "wide", cs))
                else:
                    self.add(s0, s1, "wide", cs, focus=0, camera="static", **self.G["wide_front" if i % 2 == 0 else "wide_back"])
            self.pos[who] = tuple(keys[-1][1])
            if target in self.G["seated"]:   # retour à sa place : il se rassoit
                self.seated[who] = True; self.slot[who] = target
            return

        if do.startswith("give:") and to_role:
            obj = do.split(":", 1)[1] or "coin"
            # le donneur vient à portée si besoin
            if _d(self.pos[who], self.pos[to_role]) > 1.0:
                self.pos[who] = self.stand_near(to_role, who); self.seated[who] = False; self.slot[who] = None
            gx, gz = self.pos[who]; rx, rz = self.pos[to_role]
            mid = [round((gx + rx) / 2, 3), 0.95 if not self.seated.get(to_role) else 0.86, round((gz + rz) / 2, 3)]
            segs = self.split(a, b)
            if len(segs) < 3 and b - a >= 3 * MIN_SHOT:
                segs = [(a, a + (b - a) * 0.45), (a + (b - a) * 0.45, a + (b - a) * 0.75), (a + (b - a) * 0.75, b)]
            s0, s1 = segs[0]; d0 = s1 - s0
            th = round(d0 * 0.6, 2)   # instant de l'échange (main à main)
            giver = self.char(who, "give_far", expr or "neutral", face_to=to_role, hold={"right": obj} if True else None,
                              reach={"arm": "right", "at": mid, "w": [[0, 0.3], [th * 0.6, 1], [th + 0.25, 1], [th + 0.6, 0]]},
                              hold_seq=[[0, {"right": obj}], [th, {"right": None}]])
            recv = self.char(to_role, "idle", react or "neutral", face_to=who,
                             reach={"arm": "right", "at": mid, "w": [[0, 0], [th * 0.6, 0.6], [th, 1], [th + 0.25, 1], [th + 0.6, 0]]},
                             hold_seq=[[0, {"right": None}], [th, {"right": obj}]])
            # plan à deux DE PROFIL (perpendiculaire à l'axe des deux persos) : on voit les deux mains se rejoindre
            ax, az = gx - rx, gz - rz; L = math.hypot(ax, az) or 1.0; px, pz = -az / L, ax / L
            if pz < 0 or (abs(pz) < 0.2 and self.rng.random() < 0.5):   # côté tableau (allée dégagée), jamais au milieu des rangées
                px, pz = -px, -pz
            sit = bool(self.seated.get(to_role) or self.seated.get(who))
            if sit:   # élève assis : on filme depuis le tableau, face à lui ; celui qui est debout est dans l'allée à côté
                sx, sz = self.pos[to_role] if self.seated.get(to_role) else self.pos[who]
                sg = 1 if self.aisle_of(sx) >= sx else -1   # du côté de l'allée la plus proche : profil des deux
                cpos = [round(mid[0] + sg * 1.9, 3), 1.5, round(mid[2] + 0.35, 3)]
            else:   # un adulte (rôle "tall") est plus grand : on recule et on relève la visée, sinon sa tête sort du cadre
                tall = max(self.tall(who), self.tall(to_role)); dd = 2.1 * (1 + 0.9 * (tall - 1))
                bd = self.G.get("bounds")
                if bd:   # lieu étroit : le côté où il y a le plus de place
                    room = lambda sg: _d((min(max(mid[0] + sg * px * dd, bd[0]), bd[1]), min(max(mid[2] + sg * pz * dd, bd[2]), bd[3])), (mid[0], mid[2]))
                    if room(-1) > room(1) + 0.1:
                        px, pz = -px, -pz
                cpos = [round(mid[0] + px * dd, 3), round(1.7 * (1 + 0.5 * (tall - 1)), 3), round(min(mid[2] + pz * dd, 4.05), 3)]   # jamais dans le mur du tableau (z 4.3)
            look_y = 1.1 if sit else round(1.3 * (1 + 0.45 * (max(self.tall(who), self.tall(to_role)) - 1)), 3)
            self.add(s0, s1, "medium", [recv, giver], focus=1, camera="static",
                     cam_pos=cpos,
                     cam_look=[mid[0], look_y, mid[2]], cam_fov=46, near_cull=1.0)
            self.holding[who] = None; self.holding[to_role] = obj
            rest = segs[1:]
            if rest:   # gros plan de l'objet dans la main qui l'a reçu, puis réaction
                r0, r1 = rest[0]
                self.add(r0, r1, "closeup", [self.char(to_role, "coin_look" if obj == "coin" else "phone", react or "content", face_to=who)], focus=0, camera="zoom_in")
                for j, (q0, q1) in enumerate(rest[1:]):   # puis la réaction de celui qui a donné (jamais deux fois le même cadrage de suite)
                    self.add(q0, q1, "closeup" if j % 2 == 0 else "medium", [self.char(who, "sad" if (expr in ("sad", "nervous")) else "idle", expr, face_to=to_role)], focus=0, camera="dolly")
            return

        if do.startswith("handshake:") and do.split(":", 1)[1] in self.pos:   # 14/12 poignée de main : plan à deux, puis GROS PLAN des deux mains (la bague brille), puis réactions
            o = do.split(":", 1)[1]
            if _d(self.pos[who], self.pos[o]) > 1.0:
                self.pos[who] = self.stand_near(o, who); self.seated[who] = False; self.slot[who] = None
            self.seated[o] = False if not self.seated.get(o) else self.seated[o]
            if not self.seated.get(o) and not self.seated.get(who):   # 16/12 têtes dessinées de ~0,4 m de rayon : à moins d'1 m l'une passait DEVANT l'autre (Gus et toi) → écart fixe de 1,05 m, bras tendus
                (mx, mz), (ox, oz) = self.pos[who], self.pos[o]; L = _d((mx, mz), (ox, oz)) or 1.0
                self.pos[who] = (round(ox + (mx - ox) * 1.05 / L, 3), round(oz + (mz - oz) * 1.05 / L, 3)); self.slot[who] = None
            gx, gz = self.pos[who]; rx, rz = self.pos[o]
            mid = [round((gx + rx) / 2, 3), 0.98, round((gz + rz) / 2, 3)]
            segs = self.split(a, b)
            if len(segs) < 3 and b - a >= 3 * MIN_SHOT:
                segs = [(a, a + (b - a) * 0.35), (a + (b - a) * 0.35, a + (b - a) * 0.72), (a + (b - a) * 0.72, b)]
            elif len(segs) < 2 and b - a >= 2 * MIN_SHOT:
                segs = [(a, (a + b) / 2), ((a + b) / 2, b)]
            ax, az = gx - rx, gz - rz; L = math.hypot(ax, az) or 1.0; px, pz = -az / L, ax / L
            bd = self.G.get("bounds")
            if bd:
                room = lambda sg: _d((min(max(mid[0] + sg * px * 2, bd[0]), bd[1]), min(max(mid[2] + sg * pz * 2, bd[2]), bd[3])), (mid[0], mid[2]))
                if room(-1) > room(1) + 0.1:
                    px, pz = -px, -pz
            def pair(t_meet, w_end):
                W = [[0, 0.2], [t_meet, 1], [w_end, 1]]
                return [self.char(o, "idle", bt.get("react") or "neutral", face_to=who, reach={"arm": "right", "at": mid, "w": W}),
                        self.char(who, "idle", expr or "content", face_to=o, reach={"arm": "right", "at": mid, "w": W})]
            tall = max(self.tall(who), self.tall(o))
            for i, (s0, s1) in enumerate(segs):
                self._t = (s0, s1); d = s1 - s0
                if i == 0:   # plan à deux de profil : les mains se tendent et se rejoignent
                    dd = 2.0 * (1 + 0.9 * (tall - 1))
                    self.add(s0, s1, "medium", pair(round(d * 0.7, 2), d + 5), focus=1, camera="static",
                             cam_pos=[round(mid[0] + px * dd, 3), round(1.55 * (1 + 0.4 * (tall - 1)), 3), round(mid[2] + pz * dd, 3)],
                             cam_look=[mid[0], round(1.25 * (1 + 0.4 * (tall - 1)), 3), mid[2]], cam_fov=46, near_cull=1.0)
                elif i == 1:   # gros plan des deux mains serrées (fond = vrai décor 3D) : éclair de la bague
                    self.add(s0, s1, "closeup", pair(0.0, d + 5), focus=1, camera="zoom_in",
                             cam_pos=[round(mid[0] + px * 0.75, 3), round(mid[1] + 0.22, 3), round(mid[2] + pz * 0.75, 3)],
                             cam_look=mid, cam_fov=38, near_cull=0.3, fx=["sparkle", "flash"])
                else:   # réactions en alternance
                    r = o if i % 2 == 0 else who
                    self.add(s0, s1, ["closeup", "medium"][i % 2], [self.char(r, "shock" if r == who else "idle", (expr or "shock") if r == who else (bt.get("react") or "neutral"), face_to=o if r == who else who)], focus=0)
            return

        inter = do.split(":", 1)[0]
        if inter in DUO and ":" in do and do.split(":", 1)[1] in self.pos and do.split(":", 1)[1] != who:   # 14/12 geste À DEUX (bise, check, câlin, tope-là) : ils se rapprochent, plan à deux de profil, puis réactions
            o = do.split(":", 1)[1]; gap, act_a, act_b, ex_a, ex_b = DUO[inter]
            if self.seated.get(o):
                self.seated[o] = False
            ox, oz = self.pos[o]; mx, mz = self.pos[who]; L = _d((mx, mz), (ox, oz)) or 1.0
            if abs(L - gap) > 0.05:
                self.pos[who] = (ox + (mx - ox) * gap / L, oz + (mz - oz) * gap / L); self.seated[who] = False; self.slot[who] = None
            gx, gz = self.pos[who]; mid = [(gx + ox) / 2, (gz + oz) / 2]
            ax, az = gx - ox, gz - oz; L = math.hypot(ax, az) or 1.0; px, pz = -az / L, ax / L
            bd = self.G.get("bounds")
            if bd:
                room = lambda sg: _d((min(max(mid[0] + sg * px * 2.2, bd[0]), bd[1]), min(max(mid[1] + sg * pz * 2.2, bd[2]), bd[3])), tuple(mid))
                if room(-1) > room(1) + 0.1:
                    px, pz = -px, -pz
            tall = max(self.tall(who), self.tall(o)); segs = self.split(a, b)
            if len(segs) < 2 and b - a >= (1.6 if inter == "highfive" else 2 * MIN_SHOT):
                segs = [(a, a + (b - a) * 0.55), (a + (b - a) * 0.55, b)]
            for i, (s0, s1) in enumerate(segs):
                self._t = (s0, s1)
                if i == 0:   # plan à deux de profil, caméra qui se rapproche
                    dd = 2.1 * (1 + 0.9 * (tall - 1)); hy = 1.5 * (1 + 0.4 * (tall - 1))
                    rk = {}
                    if inter in ("bise", "hug", "elbow", "highfive"):
                        rk = {"step": False}
                    self.add(s0, s1, "medium", [self.char(who, act_a, expr or ex_a, face_to=o, **rk), self.char(o, act_b, bt.get("react") or ex_b, face_to=who, **rk)], focus=0, camera="static",
                             cam_pos=[round(mid[0] + px * dd, 3), round(hy, 3), round(mid[1] + pz * dd, 3)], cam_look=[round(mid[0], 3), round(hy - 0.3, 3), round(mid[1], 3)], cam_fov=44, near_cull=1.0,
                             **({"fx": ["hearts"]} if inter in ("bise", "hug") else {"fx": ["sparkle"]} if inter == "highfive" else {}))
                elif i == 1 and inter == "highfive":   # 14/12 gros plan des deux mains qui claquent (comme la poignée de main : fond = vrai décor)
                    hm = [round(mid[0], 3), 1.05, round(mid[1], 3)]; W = [[0, 0.3], [round((s1 - s0) * 0.3, 2), 1], [s1 - s0 + 5, 1]]
                    self.add(s0, s1, "closeup", [self.char(o, "idle", bt.get("react") or ex_b, face_to=who, reach={"arm": "right", "at": hm, "w": W}),
                                                 self.char(who, "idle", expr or ex_a, face_to=o, reach={"arm": "right", "at": hm, "w": W})], focus=1, camera="zoom_in",
                             cam_pos=[round(hm[0] + px * 0.75, 3), round(hm[1] + 0.22, 3), round(hm[2] + pz * 0.75, 3)], cam_look=hm, cam_fov=38, near_cull=0.3, fx=["flash", "sparkle"])
                else:   # réactions, chacun son tour
                    r = o if i % 2 == 1 else who
                    self.add(s0, s1, "closeup" if i % 2 else "medium", [self.char(r, "smile" if r == o else "idle", (bt.get("react") or ex_b) if r == o else (expr or ex_a), face_to=who if r == o else o)], focus=0)
            return

        if do.startswith("transform:"):   # 13/12 le perso se transforme en un autre rôle (âge qui change à minuit) : il rétrécit dans un éclair, puis l'autre est à sa place
            new = do.split(":", 1)[1]; segs = self.split(a, b)
            if len(segs) == 1 and b - a >= 2 * MIN_SHOT:
                segs = [(a, (a + b) / 2), ((a + b) / 2, b)]
            k = round(self.tall(new) / max(0.3, self.tall(who)), 3)
            for i, (s0, s1) in enumerate(segs):
                self._t = (s0, s1)
                if i == 0:
                    c = self.char(who, "shrink", expr or "shock", shrink_to=k)
                    self.add(s0, s1, "medium", [c], focus=0, camera="static", fx=["sparkle", "flash"])
                    self.pos[new] = self.pos.pop(who); self.slot[new] = self.slot.pop(who, None); self.seated[new] = self.seated.pop(who, False)
                    self.holding[new] = self.holding.pop(who, None)
                    if who in self.y: self.y[new] = self.y.pop(who)
                else:
                    fr = ["closeup", "medium"][i % 2]
                    self.add(s0, s1, fr, [self.char(new, "shock" if i == 1 else "look_around", "shock" if i == 1 else "nervous")], focus=0, **({"fx": ["sparkle"]} if i == 1 else {}))
            return

        if do == "write" and "board_write" in self.G["slots"]:   # 19/12 RÈGLE : écrire AU TABLEAU seulement dans un décor qui a un tableau ; ailleurs (crêperie…) « write » = geste générique (écrit sur une feuille), jamais de plantage
            if bt.get("board"):
                self.board = {"text": bt["board"], "write_start": round(a + 0.3, 2), "write_end": round(b - 0.2, 2)}
            self.pos[who] = self.G["slots"]["board_write"]; self.seated[who] = False; self.slot[who] = None
            prof = {"role": who, "action": "write_back", "back": True, "write_follow": True, "write_dx": 0.3, "write_out": 0.3, "xz": list(self.G["slots"]["board_write"])}
            segs = self.split(a, b)
            for i, (s0, s1) in enumerate(segs):
                if i % 2 == 0:
                    self.add(s0, s1, "medium", [prof], focus=0, camera="locked",
                             cam_pos=[-0.35, 1.6, 0.2], cam_look=[-0.1, 1.45, 4.24], cam_fov=40, hide=[r for r in self.pos if r != who], near_cull=9)
                else:
                    obs = to_role or next((r for r in self.others_present(who) if self.seated.get(r)), None)
                    if obs:
                        self.add(s0, s1, "closeup", [self.char(obs, REACT_SIT.get(react or "", "fidget"), react or "neutral")], focus=0, angle="three_left")
            return

        # ---- parole / émotion : champ, réaction, contrechamp
        segs = self.split(a, b)
        show = bt.get("show")   # 12/12 gros plan d'objet (TOI : feuille manuscrite plein cadre, téléphone, objet dans la main)
        if show and len(segs) == 1 and b - a >= 2 * MIN_SHOT:
            segs = [(a, (a + b) / 2), ((a + b) / 2, b)]
        listeners = [to_role] if to_role else [r for r in self.others_present(who)][:2]
        if bt.get("_narr"):   # 15/12 voix off : l'image illustre la phrase ; pas de plan « réaction » d'un perso que la phrase ne nomme pas
            listeners = [r for r in listeners if self.named(r, bt.get("_txt") or bt.get("text") or "")]
        ins_i = 0 if len(segs) == 1 or bt.get("_narr") else 1   # 14/12 voix off : l'image de ce qui est dit TOMBE sur la phrase (plan court = l'objet seul)
        for i, (s0, s1) in enumerate(segs):
            self._t = (s0, s1)
            if show and i == ins_i:
                if isinstance(show, dict) and show.get("paper"):
                    self.add(s0, s1, "insert", [], paper=show["paper"], camera="zoom_in")
                elif isinstance(show, dict) and show.get("chat"):   # 13/12 l'ÉCRAN du téléphone en plein cadre (conversation qui s'écrit)
                    c = show["chat"]; role = (self.spec.get("roles") or {}).get(who) or {}
                    self.add(s0, s1, "insert", [], camera="static", insert2d="phone_chat", sleeve=role.get("color") or "#2f5fe0",
                             insert_opts={"name": c.get("name", "Maman"), "msgs": c.get("msgs", []), "avatar": c.get("avatar")}, insert_color=c.get("bg", "#6a4a8a"))
                elif isinstance(show, dict) and show.get("schema"):   # 13/12 schéma dessiné plein cadre (étapes + flèches)
                    c = show["schema"]
                    self.add(s0, s1, "insert", [], camera="static", insert2d="schema", insert_opts={"title": c.get("title"), "steps": c.get("steps", []), "color": c.get("color")})
                elif isinstance(show, dict) and show.get("act"):   # 13/12 objet qui JOUE en gros plan sur la table (verser / déborder, renverser, tomber, vibrer)
                    self.act_insert(s0, s1, who, show)
                elif isinstance(show, str) and show not in ("phone", "coin"):   # 14/12 objet montré : GROS PLAN de l'objet posé dans le vrai décor (un objet levé près du visage était invisible)
                    self.obj_insert(s0, s1, bt.get("show_on") if bt.get("show_on") in self.pos else who, show)
                else:   # objet tenu, levé près du visage
                    obj = show if isinstance(show, str) else show.get("hold", "phone")
                    self.add(s0, s1, "closeup", [self.char(who, "phone" if obj == "phone" else "coin_look", expr, hold={"right": obj} if obj in ("phone", "coin") else {"left": None, "right": obj})], focus=0, camera="zoom_in")
                continue
            if first and i == 0 and not (self.spec or {}).get("short"):   # plan d'ensemble d'ouverture (pas sur la 1re image d'un Short : on ouvre sur le visage + la bulle)
                if self.set_key == "classroom_real":
                    wide = "wide_back" if not self.seated.get(who) else "wide_front"
                elif self.G.get("near_wide"):   # couloir / cour : plan d'ensemble RAPPROCHÉ (le groupe + les élèves autour), pas un décor vide
                    cs = [self.char(who, self.speaker_action(who, do), expr)] + [self.char(r, "idle") for r in self.others_present(who)][:3]
                    self.add(s0, s1, "wide", cs, focus=0, camera="dolly", **self.cam_for(cs[0], "wide", cs))
                    continue
                elif abs(self.yat(who, s0)) > 0.3:   # 13/12 perso en hauteur : ensemble calculé à sa hauteur
                    cs = [self.char(who, self.speaker_action(who, do), expr)]
                    self._t = (s0, s1)
                    self.add(s0, s1, "wide", cs, focus=0, camera="dolly", **self.cam_for(cs[0], "wide", cs))
                    continue
                else:   # autres lieux : la caméra d'ensemble la plus proche de celui qui parle (on le voit)
                    wide = min(("wide_front", "wide_back"), key=lambda k: _d(self.pos[who], (self.G[k]["cam_pos"][0], self.G[k]["cam_pos"][2])))
                cs = [self.char(who, self.speaker_action(who, do), expr)] + [self.char(r, "fidget" if self.seated.get(r) else "idle") for r in self.others_present(who)][:3]
                self.add(s0, s1, "wide", cs, focus=0, camera="dolly", **self.G[wide])
                continue
            if i % 2 == 1 and listeners:   # réaction de celui qui écoute
                L = listeners[(i // 2) % len(listeners)]
                react = react or REACT_TO.get(expr or "", None)   # 14/12 sans consigne : il réagit à l'émotion de celui qui parle (pas un visage neutre)
                ract = REACT_SIT.get(react or "", "fidget") if self.seated.get(L) else (react if react in EMOTION_ACTIONS else self.rng.choice(self.pool(LISTEN_STAND[:5] if self.tall(L) > 1.05 else LISTEN_STAND)))
                cs = [self.char(L, ract, react or "neutral", face_to=who)]
                if react and s1 - s0 >= 1.2:   # 14/12 TOI : la réaction ARRIVE pendant le plan (visage calme, puis il encaisse)
                    cs[0]["faces"] = [[0, "neutral" if react not in ("neutral", "calm") else "think"], [round((s1 - s0) * 0.35, 2), react]]
                if self.seated.get(L):   # 4 angles qui tournent : 3/4, ras de la table, 3/4 opposé, profil depuis l'allée
                    kind = ["group", "desk", "three_left", "group", "profile"][self.n_tight % 5]   # (plongée de dos essayée : carte vue de dos, mains cachées → écartée)
                    if kind == "profile":
                        cs[0].pop("face_to", None)   # vu de côté : s'il se tournait vers l'autre, on verrait son dos
                    self.add(s0, s1, "closeup" if self.n_tight % 2 else "medium", cs, focus=0, camera="static" if kind in ("desk", "profile") else None, **self.seat_cam(L, kind))
                else:
                    self.add(s0, s1, "closeup" if self.n_tight % 2 else "medium", cs, focus=0)
                self.n_tight += 1
                continue
            a1 = self.speaker_action(who, do); a2 = self.speaker_action(who, do)
            seq = [[0, a1], [round((s1 - s0) * 0.5, 2), a2]] if a2 != a1 and do not in EMOTION_ACTIONS and s1 - s0 >= 2.6 else None   # 14/12 TOI : un geste par ~3 s   # TOI : le geste change pendant la réplique
            sp = self.char(who, a1, expr, **({"face_to": to_role} if to_role and not self.seated.get(who) else {}), **({"seq": seq} if seq else {}))
            if to_role and not (self.seated.get(who) or self.seated.get(to_role)) and _d(self.pos[who], self.pos[to_role]) < 1.7 and self.rng.random() < 0.6:   # deux élèves assis : pas d'amorce (caméra coincée entre les tables)   # amorce : on voit l'épaule de celui qui écoute
                self.add(s0, s1, "over_shoulder", [sp, self.char(to_role, "idle" if not self.seated.get(to_role) else "fidget", face_to=who)], focus=0, camera="dolly")
            else:
                fr = ["medium", "closeup"][self.n_tight % 2] if do not in ("shock",) or i > 0 else "extreme"   # TOI : très gros plan seulement sur un choc
                if self.seated.get(who) and fr != "extreme":
                    kind = ["group", "three_left", "desk", "group", "profile"][self.n_tight % 5]
                    self.add(s0, s1, fr, [sp], focus=0, camera="static" if kind in ("desk", "profile") else None, **self.seat_cam(who, kind))
                elif fr == "closeup" and to_role in self.pos and not self.seated.get(who) and not self.seated.get(to_role) and 0.5 < _d(self.pos[who], self.pos[to_role]) < 1.35 and self.n_tight % 4 == 1 and (self.spec or {}).get("duo", True) is not False:
                    # 18/12 TOI (« comme TOI », Bryan) : un gros plan sur deux devient un PLAN À DEUX serré : celui qui parle ET celui qui écoute,
                    # caméra sur le côté de leur ligne, les deux têtes remplissent l'image (au lieu d'une tête devant un mur nu)
                    self.add(s0, s1, "medium", [sp, self.char(to_role, "idle", REACT_TO.get(expr or "", None) or "neutral", face_to=who)], focus=0, camera="dolly", **self.duo_cam(who, to_role))
                elif not self.seated.get(who) and self.tall(who) > 1.05 and self.n_tight % 3 == 2 and fr != "extreme":   # adulte : contre-plongée de temps en temps
                    self.add(s0, s1, "medium", [sp], focus=0, camera="static", **self.seat_cam(who, "low", to_role))
                else:
                    self.add(s0, s1, fr, [sp], focus=0)
            self.n_tight += 1

    LEAVE = re.compile(r"\b(part|partent|sort|sortent|s'[ée]loigne|s'en va|quitte|file|repart|dispara[iî]t)\b", re.I)

    def named(self, role, txt):
        """La phrase nomme-t-elle ce perso (clé du rôle ou son nom affiché) ?"""
        names = {role.lower()}
        r = (self.spec or {}).get("roles", {}).get(role) or {}
        for k in ("name", "label"):
            if isinstance(r.get(k), str) and r[k]:
                names.add(r[k].lower())
        t = (txt or "").lower()
        return any(re.search(r"(?<![\w])" + re.escape(n) + r"(?![\w])", t) for n in names)

    def exits(self, beats: list[dict]) -> None:
        """15/12 RÈGLE GÉNÉRALE (test talent : le facteur restait planté derrière Mamie toute la scène, Marco « part chercher une caisse »
        mais restait à l'image) : 1) un perso qui n'a PLUS de rôle dans la scène (ne parle plus, personne ne lui parle, on ne le nomme
        plus, aucun geste avec lui) quitte le plan 1,5 s après sa dernière intervention ; 2) une phrase qui dit qu'il part le retire de
        l'image jusqu'à ce qu'il reparle. Jamais le héros, jamais le sujet d'un plan."""
        if not self.shots or not beats:
            return
        roles = [r for r in self.pos if r != "hero"]
        def involved(bt, r):
            txt = (bt.get("_txt") or "").lower()
            return (bt.get("who") == r and not bt.get("_narr")) or bt.get("to") == r or bt.get("show_on") == r or str(bt.get("do", "")).endswith(":" + r) \
                or re.search(r"(?<!\bdu )(?<!\bde )\b" + re.escape(r.lower()) + r"\b", txt) is not None or (bt.get("_narr") and bt.get("who") == r)   # « la lettre DU facteur » ne le fait pas rester
        gone: dict[str, list[tuple[float, float]]] = {}
        for r in roles:
            inv = [bt for bt in beats if involved(bt, r)]
            last = max((float(bt["end"]) for bt in inv), default=None)
            if last is not None and last + 1.5 < self.shots[-1]["end"]:
                gone.setdefault(r, []).append((last + 1.5, 1e9))
            for bt in beats:   # « Marco part chercher une caisse » : hors de l'image jusqu'à ce qu'il reparle
                txt = bt.get("_txt") or ""
                m = re.search(r"\b" + re.escape(r) + r"\b[^.!?]{0,40}" + self.LEAVE.pattern, txt, re.I)
                if m:
                    back = min((float(b["start"]) for b in beats if b.get("who") == r and not b.get("_narr") and float(b["start"]) > float(bt["start"])), default=1e9)
                    gone.setdefault(r, []).append((float(bt["start"]) + 0.3, back))
        for sh in self.shots:
            cs = sh.get("chars") or []
            foc = cs[sh.get("focus", 0)]["role"] if cs else None
            for r, spans in gone.items():
                if not any(a <= sh["start"] + 0.05 and sh["start"] < b for a, b in spans):
                    continue
                if r == foc:   # plan de réaction sur quelqu'un qui est parti : on cadre le héros à la place (jamais un absent à l'image)
                    hi = next((i for i, c in enumerate(cs) if c["role"] == "hero"), None)
                    if hi is None or any(b.get("who") == r and not b.get("_narr") and float(b["start"]) < sh["end"] and float(b["end"]) > sh["start"] for b in beats):
                        continue
                    sh["focus"] = hi
                    for kk in ("cam_pos", "cam_look", "cam_head"):
                        sh.pop(kk, None)
                    cs[hi]["action"] = cs[hi].get("action") if cs[hi].get("action") not in (None, "idle") else "think"
                sh["hide"] = sorted(set((sh.get("hide") or []) + [r]))

    def run(self, scene: dict) -> list[dict]:
        txt = " ".join(str(b.get("_txt") or b.get("text") or "") for b in scene["beats"])
        # 15/12 RÈGLE GÉNÉRALE : un geste « mains occupées » ne fait JAMAIS apparaître un objet dont l'histoire ne parle pas
        # (Mamie sortait un téléphone en écoutant parler de la lettre). Téléphone / stylo seulement si la scène en parle.
        self.can_obj = {"phone": bool(re.search(r"t[ée]l[ée]phone|portable|smartphone|\bsms\b|message|appel|vid[ée]o|insta|tiktok", txt, re.I)) or "phone" in self.holding.values(),
                        "pen": bool(re.search(r"stylo|crayon|cahier|copie|devoir|cours|classe|prof", txt, re.I)) or self.set_key == "classroom_real"}
        for i, bt in enumerate(sorted(scene["beats"], key=lambda x: x["start"])):
            self.beat(bt, i == 0 and not scene.get("suite"))   # 14/12 suite d'une scène coupée par un plan de coupe : pas de 2e plan d'ensemble
        if not scene.get("cutaway"):
            self.exits(sorted(scene["beats"], key=lambda x: x["start"]))
        for s in self.shots:   # 12/12 TOI : le visage change pendant le plan (l'expression évolue : malin → sûr de lui, inquiet → peur…)
            d = s["end"] - s["start"]
            for c in s.get("chars", []):
                e = c.get("expr")
                if c.get("_cast") or not e or c.get("faces") or d < 1.3 or e not in FACE_NEXT:
                    continue
                c["faces"] = [[0, e], [round(d * self.rng.uniform(0.45, 0.65), 2), FACE_NEXT[e]]]
        for s in self.shots:   # 13/12 TOI : celui qui parle change de geste PENDANT sa phrase (jamais une pose tenue 2 s)
            d = s["end"] - s["start"]; cs = s.get("chars") or []
            if d < 2.6 or not cs or s.get("framing") in ("insert", "wide"):
                continue
            c = cs[s.get("focus", 0)]; act = c.get("action")
            pool = TALK_SIT if act in TALK_SIT and self.seated.get(c["role"]) else TALK_STAND if act in TALK_STAND else None
            if c.get("_cast") or c.get("seq") or not pool:
                continue
            nxt = self.rng.choice([x for x in pool if x != act])
            c["seq"] = [[0, act], [round(d * self.rng.uniform(0.42, 0.58), 2), nxt]]
        for i in range(1, len(self.shots)):   # 14/12 jamais deux plans de suite du même perso avec le même cadrage et la même caméra (TOI change d'axe à chaque coupe)
            a, b = self.shots[i - 1], self.shots[i]; ca, cb = a.get("chars") or [], b.get("chars") or []
            if not ca or not cb or b.get("framing") not in ("closeup", "medium", "extreme") or a.get("framing") != b.get("framing") or a.get("cam_pos") != b.get("cam_pos"):
                continue
            fa, fb = ca[a.get("focus", 0)], cb[b.get("focus", 0)]
            if fa["role"] != fb["role"] or fb["role"] not in self.pos or self.set_key == "classroom_real":
                continue
            nf = "over_shoulder" if fb.get("face_to") in self.pos and not self.seated.get(fb["role"]) else ("medium" if b["framing"] != "medium" else "closeup")
            self._t = (b["start"], b["end"]); b["framing"] = nf
            for k in ("cam_pos", "cam_look", "cam_fov", "cam_head", "near_cull"):
                b.pop(k, None)
            keep = dict(self.pos)   # 16/12 v2 380 s : cette passe tourne APRÈS la scène → les places du PLAN (pas celles de la fin de scène : le héros était parti au fond)
            self.pos.update({c["role"]: tuple(c["xz"]) for c in cb if c.get("xz")})
            try:
                b.update(self.cam_for(fb, nf, cb))
            finally:
                self.pos = keep
            if nf == "over_shoulder":
                for c in cb:
                    if c["role"] == fb.get("face_to") and not self.seated.get(c["role"]):
                        c["back"] = True
        for b in self.shots:   # 14/12 Bryan : « on voit le haut d'une mamie qui saute » → bras levés / saut : jamais en gros plan (tête et mains coupées)
            cb = b.get("chars") or []
            if b.get("framing") not in ("closeup", "extreme") or not cb:
                continue
            fc = cb[b.get("focus", 0)]
            acts = {fc.get("action")} | {a for _, a in (fc.get("seq") or [])}
            if not acts & ARMS_UP or fc["role"] not in self.pos:
                continue
            b["framing"] = "medium"   # même angle (on voit toujours son visage), caméra reculée et objectif plus large : bras et tête dans l'image
            if b.get("cam_pos") and b.get("cam_look"):
                (px, py, pz), (lx, ly, lz) = b["cam_pos"], b["cam_look"]
                b["cam_pos"] = [round(lx + (px - lx) * 1.5, 3), round(py + 0.1, 3), round(lz + (pz - lz) * 1.5, 3)]
                b["cam_fov"] = max(b.get("cam_fov", 42), 48)
        if (self.spec or {}).get("film"):
            self.film_cameras()
        for b in self.shots:   # 14/12 objet tendu (show_obj) : caméra reculée, regard à hauteur de main, sans avancée → l'objet reste DANS l'image
            if any(c.get("action") == "show_obj" for c in b.get("chars") or []) and b.get("cam_pos") and b.get("cam_look"):
                (px, py, pz), (lx, ly, lz) = b["cam_pos"], b["cam_look"]
                b["cam_pos"] = [round(lx + (px - lx) * 1.55, 3), round(py - 0.1, 3), round(lz + (pz - lz) * 1.55, 3)]
                b["cam_look"] = [lx, round(ly - 0.2, 3), lz]
                b["cam_fov"] = max(b.get("cam_fov", 42), 46)
                b["camera"] = "static"
                b.pop("cam_head", None)
        for (ta, tb, tw, to) in getattr(self, "_trans", []):
            for s in self.shots:
                cs = s.get("chars") or []
                if s["start"] < tb and s["end"] > ta and any(c["role"] == tw and not c.get("_cast") for c in cs) and s.get("framing") != "insert":
                    s["bubble"] = {**to, "who": tw, "at": -0.3 if s["start"] < 0.3 else round(max(0.0, ta - s["start"]) + 0.15, 2)}   # 1re image d'un Short : bulle déjà là   # 14/12 la bulle vise celui qui parle, où qu'il soit dans le plan
        for (la, lb, lo) in getattr(self, "_lives", []):   # compteur continu d'un plan à l'autre : chaque plan reçoit sa part de la montée
            v0, v1 = lo.get("viewers", [150, 20000]); cm = lo.get("comments") or []
            for s in self.shots:
                if s["start"] < lb and s["end"] > la and not s.get("insert2d") and not s.get("paper") and s.get("framing") != "insert":
                    f0, f1 = max(0.0, (s["start"] - la) / (lb - la)), min(1.0, (s["end"] - la) / (lb - la))
                    n0, n1 = int(f0 * len(cm)), max(int(f0 * len(cm)) + 1, int(round(f1 * len(cm))))
                    s["insert2d"] = "live"
                    s["insert_opts"] = {**{k: v for k, v in lo.items() if k not in ("viewers", "comments")}, "bg3d": True,
                                        "viewers": [round(v0 + (v1 - v0) * f0), round(v0 + (v1 - v0) * f1)], "comments": cm[max(0, n0 - 3):n1] or cm[-4:], "shown0": n0 - max(0, n0 - 3)}
        for s in self.shots:   # angle None = laisser le moteur choisir
            if s.get("angle") is None:
                s.pop("angle", None)
        return self.shots


def stage(scene: dict, base: dict | None = None, seed: int = 7) -> dict:
    """Renvoie une spec complète (base = champs globaux : real, exposure, badges…)."""
    # 12/12 une longue = plusieurs SCÈNES (lieux) à la suite : {"scenes": [{set, cast, beats}, …]} (temps absolus)
    shots, board, stages = [], None, []
    for k, sc in enumerate(scene.get("scenes") or [scene]):
        st = Stage(sc, seed + k); st.spec = base or scene.get("spec") or {}
        shots += st.run(sc); stages.append(st)
        board = board or st.board
    shots.sort(key=lambda x: x["start"])
    labs = sorted(sum((getattr(st, "_labels", []) for st in stages), []), key=lambda x: x[0])   # 14/12 étiquettes de pouvoir, d'une scène à l'autre
    if labs:
        end_all = max(s["end"] for s in shots)
        for s in shots:
            for c in s.get("chars") or []:
                ev = [e for e in labs if e[1] == c["role"] and e[0] < s["end"] - 0.05 and not e[2].get("off")]
                if not ev:
                    continue
                t0, _, L = ev[-1]
                t1 = next((e[0] for e in labs if e[1] == c["role"] and e[0] > t0 and e[2].get("off")), end_all)
                if t1 <= s["start"] + 0.05:   # déjà effacé avant ce plan
                    continue
                lab = {k: L[k] for k in ("icon", "text", "hours", "scale") if k in L}
                if len(ev) > 1 and ev[-2][2].get("text") != L.get("text"):   # 21/12 valeur précédente : le chiffre défile (10 → 0)
                    lab["prev"] = ev[-2][2].get("text")
                lab.update(t0=round(t0, 3), t1=round(t1, 3))
                # 22/12 : déjà là dès la 1re image du Short (sinon on ouvre sur un perso sans chiffre), et pas de
                # nouvelle apparition quand la même valeur est redite (le « 12 % » s'effaçait puis revenait)
                same = (len(ev) > 1 and ev[-2][2].get("text") == L.get("text")
                        and not any(e[1] == c["role"] and e[2].get("off") and ev[-2][0] < e[0] <= t0 for e in labs))
                first = s["start"] < 0.3
                if t0 >= s["start"] - 0.01 and not same and not first:
                    lab["at"] = round(t0 - s["start"], 2)
                if t1 < s["end"] - 0.05 and t1 < end_all:   # 14/12 le talent S'EFFACE pendant ce plan (l'étiquette se désagrège)
                    lab["off_at"] = round(max(0.0, t1 - s["start"]), 2)
                c["label"] = lab
    for sc in scene.get("scenes") or [scene]:   # 14/12 (Shorts) ambiance / effets demandés par une réplique : appliqués aux plans qu'elle couvre
        for bt in sc.get("beats") or []:
            if not (bt.get("mood") or bt.get("fx")):
                continue
            for s in shots:
                if s["start"] < float(bt["end"]) - 0.02 and s["end"] > float(bt["start"]) + 0.02:
                    if bt.get("mood"):
                        s["mood"] = bt["mood"]
                    if bt.get("fx"):
                        s["fx"] = list(dict.fromkeys((s.get("fx") or []) + list(bt["fx"])))
    for s in shots:   # 13/12 la distribution de chaque plan est déjà complète ici : le moteur ne doit pas y ajouter les persos d'autres scènes du même décor (fantômes)
        s["continuity"] = False
    spec = dict(base or {})
    spec.setdefault("W", 1920); spec.setdefault("H", 1080); spec.setdefault("engine", "3d"); spec.setdefault("look", "toi")
    spec.setdefault("real", True); spec.setdefault("captions", False); spec.setdefault("hide_title", True); spec.setdefault("lang", "fr")
    spec["shots"] = shots
    spec["duration"] = max(s["end"] for s in shots)
    if board:
        spec["board"] = board
    return spec


if __name__ == "__main__":
    scene = json.load(open(sys.argv[1]))
    base = scene.pop("spec", {})
    json.dump(stage(scene, base), open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
    print("ok", len(json.load(open(sys.argv[2]))["shots"]), "plans")
