"""14/12 Géographie des lieux de la longue « copier n'importe quel TALENT » (lib/sets_real5.js) pour mise_en_scene.

Même helper que les lieux de sets_real3 : persos autour de l'origine, décor riche derrière (-z) ET devant (+z),
deux plans larges de référence (face / contrechamp). Chargé par mise_en_scene.py (SETS.update(SETS5)).
"""


def _gen(bounds, slots, front, back, fov=52, **k):
    return {"near_wide": True, "bounds": bounds, "slots": {"a": (-0.6, 0.6), "b": (0.6, 0.3), "c": (1.4, 1.2), "d": (-1.4, 1.3), "far": (0.0, -3.0), **slots},
            "seated": set(k.pop("seated", ())), "aisles": [-1.5, 0.0, 1.5], "front_z": 99, "desk_zone": (99, 99), "board_z": 99,
            "wide_front": {"cam_pos": front[0], "cam_look": front[1], "cam_fov": fov}, "wide_back": {"cam_pos": back[0], "cam_look": back[1], "cam_fov": fov}, **k}


SETS5 = {
    "crepe_real": _gen((-2.9, 2.9, -2.6, 2.6), {"far": (0.0, -1.6), "counter": (0.3, -1.1), "table": (1.7, 0.9), "door_c": (-2.0, 2.0)},
                       ([1.6, 1.7, 2.5], [-0.3, 1.2, -1.6]), ([-1.7, 1.75, -1.4], [0.5, 1.0, 1.8]), fov=60, wide_dist=2.4,
                       features={"photo": (2.55, 1.15, -2.66, 0.0, 1.0)}),   # 16/12 objets DU DÉCOR qu'on peut montrer (« au mur, une vieille photo ») : position + normale
    "resto_kitchen_real": _gen((-3.1, 3.1, -2.7, 2.7), {"far": (0.0, -1.7), "pass": (0.6, 1.8), "sink": (-2.2, -0.4), "stove": (-0.4, -1.8)},
                               ([1.7, 1.7, 2.5], [-0.4, 1.2, -1.8]), ([-1.8, 1.75, -1.6], [0.5, 1.1, 1.8]), fov=62, wide_dist=2.4),
    "amphi_real": _gen((-5.0, 5.0, -2.4, 7.0), {"a": (-0.6, 1.25), "b": (0.6, 0.9), "c": (1.4, 0.6), "d": (-1.4, 0.9), "far": (0.0, -1.6),
                                                  "board": (-0.8, -1.7), "desk_p": (1.6, -1.2)},
                       ([2.2, 2.6, 5.2], [-0.4, 1.4, -2.0]), ([-1.2, 1.7, -1.9], [0.4, 1.6, 3.5]), fov=58),
    "station_real": _gen((-7.5, 7.5, -4.0, 4.4), {"far": (0.0, -3.0), "piano": (-1.0, -1.2), "bench_s": (2.4, -0.9)},
                         ([2.4, 1.8, 4.8], [-0.6, 1.8, -3.0]), ([-2.0, 1.9, -3.4], [0.4, 1.4, 3.0]), fov=58),
    "tv_stage_real": _gen((-8.5, 8.5, -3.8, 9.0), {"a": (-0.6, 0.4), "b": (0.6, 0.2), "c": (1.4, 1.0), "d": (-1.4, 1.0), "far": (0.0, -2.5),
                                                     "host": (2.3, 0.6), "jury": (0.0, 4.0), "center": (0.0, 0.0)},
                          ([2.6, 2.2, 5.0], [-0.4, 1.8, -3.0]), ([-1.6, 1.9, -3.2], [0.3, 1.4, 4.0]), fov=58),
    "tv_backstage_real": _gen((-2.5, 2.5, -2.8, 3.4), {"c": (1.2, 1.2), "d": (-1.2, 1.3), "far": (0.0, -2.0), "mirror": (-1.1, -2.2), "door_l": (1.3, -2.2)},
                              ([1.5, 1.7, 2.8], [-0.3, 1.2, -2.6]), ([-1.5, 1.75, -1.9], [0.4, 1.0, 2.6]), fov=62, wide_dist=2.4),
}
