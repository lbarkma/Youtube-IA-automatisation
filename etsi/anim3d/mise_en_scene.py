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
import math
import random
import sys

# ------------------------------------------------------------------ géographie des décors (mêmes repères que lib/sets_real.js)
SETS = {
    "classroom_real": {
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
}
SET_ALIASES = {"classe_real": "classroom_real"}

WALK_SPEED = 1.15   # m/s (marche posée, comme TOI)
MIN_SHOT, MAX_SHOT = 1.2, 3.0

# gestes : ce que fait l'orateur selon son état (assis / debout)
TALK_STAND = ["talk", "present", "palms_low", "point", "shrug", "hold_pen", "pen_hip"]
LISTEN_STAND = ["idle", "hips", "arms_crossed", "clasp", "hold_pen"]   # celui qui écoute debout ne reste pas les bras ballants
TALK_SIT = ["sit_talk", "talk", "fid_tap", "shrug", "fid_pen", "fid_chin"]
REACT_SIT = {"shock": "shock", "laugh": "laugh", "sad": "sad", "angry": "angry", "scared": "scared", "smug": "fidget", "content": "fidget", "nervous": "nervous"}
EMOTION_ACTIONS = {"shock", "laugh", "cry", "angry", "scared", "think", "facepalm", "celebrate", "nervous", "sad", "tremble", "panic", "cower", "shrug", "point", "wave", "phone", "read", "doze", "clap"}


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
            return (tx, tz + 0.95)   # devant sa table, face à lui (comme TOI : la prof devant le bureau de l'élève)
        mx, mz = self.pos[mover]
        d = _d((mx, mz), (tx, tz)) or 1.0
        k = 0.75 / d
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

    def speaker_action(self, role, do):
        if do in EMOTION_ACTIONS:
            return do
        return self.rng.choice(TALK_SIT if self.seated.get(role) else TALK_STAND)

    def add(self, start, end, framing, chars, focus=0, **k):
        have = {c["role"] for c in chars}   # tout le monde reste à sa place dans chaque plan (aucun faux raccord : une place vide se verrait)
        main = chars[focus]["role"] if chars else None
        for r in self.pos:
            if r not in have and len(chars) < 5:
                chars = chars + [self.char(r, "fidget" if self.seated.get(r) else "idle", _cast=True, **({"face_to": main} if main and not self.seated.get(r) else {}))]
        s = {"start": round(start, 3), "end": round(end, 3), "bg": self.set_key, "framing": framing, "chars": chars, "focus": focus,
             "camera": k.pop("camera", None) or self.rng.choice(["dolly", "static", "pan_left", "pan_right", "zoom_in"])}
        s.update(k)
        self.shots.append(s)

    def split(self, a, b):
        """Coupe [a, b] en plans de 1,2-3 s (rythme TOI ~27 coupes/min)."""
        n = max(1, math.ceil((b - a) / MAX_SHOT))
        if (b - a) / n > 2.4 and (b - a) / (n + 1) >= MIN_SHOT:
            n += 1
        cuts = [a + (b - a) * i / n for i in range(n + 1)]
        return list(zip(cuts, cuts[1:]))

    def seat_cam(self, role, kind):
        """12/12 TOI : angles variés sur un élève assis (caméra posée, dans la même salle).
        desk = au ras de la table devant lui (table et affaires au premier plan) ; profile = de côté depuis l'allée ;
        high_back = plongée par-dessus l'épaule (on voit ses mains et sa table) ; low = contre-plongée sur un adulte debout."""
        x, z = self.pos[role]
        if kind == "desk":
            sg = 1 if self.rng.random() < 0.5 else -1
            return {"cam_pos": [round(x + sg * 0.3, 3), 0.95, round(z + 1.35, 3)], "cam_look": [x, 1.0, z], "cam_fov": 46, "near_cull": 0.9}
        if kind == "profile":
            ax = self.aisle_of(x); sg = 1 if ax >= x else -1
            return {"cam_pos": [round(x + sg * 1.5, 3), 1.2, round(z + 0.2, 3)], "cam_look": [x, 1.08, z], "cam_fov": 40, "near_cull": 1.2}
        if kind == "high_back":
            sg = 1 if self.aisle_of(x) >= x else -1
            return {"cam_pos": [round(x + sg * 0.55, 3), 1.95, round(z - 0.75, 3)], "cam_look": [x, 0.85, round(z + 0.25, 3)], "cam_fov": 46, "near_cull": 0.9}
        if kind == "low":
            t = self.tall(role); dz = -1 if z > 2.5 else 1
            return {"cam_pos": [round(x + 0.5, 3), 0.75, round(z + dz * 1.9, 3)], "cam_look": [x, round(1.45 * t, 3), z], "cam_fov": 44, "near_cull": 1.0}
        return {"angle": kind}

    def tall(self, role):
        return float(((self.spec.get("roles") or {}).get(role) or {}).get("tall") or 1.0)

    def others_present(self, *exclude):
        return [r for r in self.pos if r not in exclude]

    # -------------------------------------------------------------- un « temps » du script
    def beat(self, bt: dict, first: bool):
        a, b = float(bt["start"]), float(bt["end"])
        who, to = bt["who"], bt.get("to")
        do = bt.get("do", "talk"); expr = bt.get("expr"); react = bt.get("react")
        to_role = to if to in self.pos else None

        if do.startswith("walk_to:"):
            target = do.split(":", 1)[1]
            dest = self.stand_near(target, who) if target in self.pos else self.G["slots"][target]
            keys, dur = self.walk(who, dest, a)
            self.seated[who] = False; self.slot[who] = None
            face = target if target in self.pos else None
            for i, (s0, s1) in enumerate(self.split(a, b)):
                off = s0 - a
                path = _path_from(keys, off)   # trajet vu depuis le début du plan (déjà arrivé = immobile à l'arrivée)
                ch = {"role": who, "action": "idle", "path": path, "expr": expr or "neutral"}
                if face:
                    ch["face_to"] = face
                cs = [ch] + ([self.char(face, "idle" if not self.seated.get(face) else "fidget", _cast=True)] if face else [])
                # caméra FIXE qui voit tout le trajet (une caméra qui suit le marcheur peut traverser un meuble) : depuis le tableau, puis du fond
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

        if do == "write":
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
        for i, (s0, s1) in enumerate(segs):
            if show and i == 1:
                if isinstance(show, dict) and show.get("paper"):
                    self.add(s0, s1, "insert", [], paper=show["paper"], camera="zoom_in")
                else:   # objet tenu, levé près du visage
                    obj = show if isinstance(show, str) else show.get("hold", "phone")
                    self.add(s0, s1, "closeup", [self.char(who, "phone" if obj == "phone" else "coin_look", expr, hold={"right": obj})], focus=0, camera="zoom_in")
                continue
            if first and i == 0:   # plan d'ensemble d'ouverture
                wide = "wide_back" if not self.seated.get(who) else "wide_front"
                cs = [self.char(who, self.speaker_action(who, do), expr)] + [self.char(r, "fidget" if self.seated.get(r) else "idle") for r in self.others_present(who)][:3]
                self.add(s0, s1, "wide", cs, focus=0, camera="dolly", **self.G[wide])
                continue
            if i % 2 == 1 and listeners:   # réaction de celui qui écoute
                L = listeners[(i // 2) % len(listeners)]
                ract = REACT_SIT.get(react or "", "fidget") if self.seated.get(L) else (react if react in EMOTION_ACTIONS else self.rng.choice(LISTEN_STAND))
                cs = [self.char(L, ract, react or "neutral", face_to=who)]
                if self.seated.get(L):   # 4 angles qui tournent : 3/4, ras de la table, 3/4 opposé, profil depuis l'allée
                    kind = ["three_right", "desk", "three_left", "profile"][self.n_tight % 4]   # (plongée de dos essayée : carte vue de dos, mains cachées → écartée)
                    self.add(s0, s1, "closeup" if self.n_tight % 2 else "medium", cs, focus=0, camera="static" if kind in ("desk", "profile") else None, **self.seat_cam(L, kind))
                else:
                    self.add(s0, s1, "closeup" if self.n_tight % 2 else "medium", cs, focus=0)
                self.n_tight += 1
                continue
            a1 = self.speaker_action(who, do); a2 = self.speaker_action(who, do)
            seq = [[0, a1], [round((s1 - s0) * 0.5, 2), a2]] if a2 != a1 and do not in EMOTION_ACTIONS else None   # TOI : le geste change pendant la réplique
            sp = self.char(who, a1, expr, **({"face_to": to_role} if to_role else {}), **({"seq": seq} if seq else {}))
            if to_role and not (self.seated.get(who) or self.seated.get(to_role)) and _d(self.pos[who], self.pos[to_role]) < 1.7 and self.rng.random() < 0.6:   # deux élèves assis : pas d'amorce (caméra coincée entre les tables)   # amorce : on voit l'épaule de celui qui écoute
                self.add(s0, s1, "over_shoulder", [sp, self.char(to_role, "idle" if not self.seated.get(to_role) else "fidget", face_to=who)], focus=0, camera="dolly")
            else:
                fr = ["medium", "closeup"][self.n_tight % 2] if do not in ("shock",) else "extreme"   # TOI : très gros plan seulement sur un choc
                if self.seated.get(who) and fr != "extreme":
                    kind = ["three_left", "desk", "three_right", "profile"][self.n_tight % 4]
                    self.add(s0, s1, fr, [sp], focus=0, camera="static" if kind in ("desk", "profile") else None, **self.seat_cam(who, kind))
                elif not self.seated.get(who) and self.tall(who) > 1.05 and self.n_tight % 3 == 2 and fr != "extreme":   # adulte : contre-plongée de temps en temps
                    self.add(s0, s1, "medium", [sp], focus=0, camera="static", **self.seat_cam(who, "low"))
                else:
                    self.add(s0, s1, fr, [sp], focus=0)
            self.n_tight += 1

    def run(self, scene: dict) -> list[dict]:
        for i, bt in enumerate(sorted(scene["beats"], key=lambda x: x["start"])):
            self.beat(bt, i == 0)
        for s in self.shots:   # angle None = laisser le moteur choisir
            if s.get("angle") is None:
                s.pop("angle", None)
        return self.shots


def stage(scene: dict, base: dict | None = None, seed: int = 7) -> dict:
    """Renvoie une spec complète (base = champs globaux : real, exposure, badges…)."""
    st = Stage(scene, seed); st.spec = base or scene.get("spec") or {}
    shots = st.run(scene)
    spec = dict(base or {})
    spec.setdefault("W", 1920); spec.setdefault("H", 1080); spec.setdefault("engine", "3d"); spec.setdefault("look", "toi")
    spec.setdefault("real", True); spec.setdefault("captions", False); spec.setdefault("hide_title", True); spec.setdefault("lang", "fr")
    spec["shots"] = shots
    spec["duration"] = max(s["end"] for s in shots)
    if st.board:
        spec["board"] = st.board
    return spec


if __name__ == "__main__":
    scene = json.load(open(sys.argv[1]))
    base = scene.pop("spec", {})
    json.dump(stage(scene, base), open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
    print("ok", len(json.load(open(sys.argv[2]))["shots"]), "plans")
