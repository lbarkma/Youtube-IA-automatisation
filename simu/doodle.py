"""Dessins « au feutre » façon Paint pour RuleBall : bonhomme bâton animé + petite bibliothèque d'objets.

Tout est dessiné au trait (cairo), traits épais à bouts ronds, fond clair. Utilisé par simu.stickman
(explications) et simu.survive (quiz de survie).
"""

from __future__ import annotations

import math

INK = (0.08, 0.08, 0.1)
LW = 9  # épaisseur de trait par défaut (à l'échelle 1)

# angles en degrés, 0 = vers le bas ; bras (épaule→coude, coude→main), jambes (hanche→genou, genou→pied)
POSES = {
    "stand": dict(la=(25, 10), ra=(-25, -10), ll=(12, 4), rl=(-12, -4)),
    "wave": dict(la=(25, 10), ra=(-140, -170), ll=(12, 4), rl=(-12, -4)),
    "point": dict(la=(25, 10), ra=(-90, -95), ll=(12, 4), rl=(-12, -4)),
    "cheer": dict(la=(150, 170), ra=(-150, -170), ll=(18, 8), rl=(-18, -8)),
    "shock": dict(la=(120, 160), ra=(-120, -160), ll=(20, 15), rl=(-20, -15)),
    "think": dict(la=(25, 10), ra=(-60, -170), ll=(12, 4), rl=(-12, -4)),
    "tired": dict(la=(10, 5), ra=(-10, -5), ll=(10, 2), rl=(-10, -2)),
    "run": dict(la=(60, 120), ra=(-50, 10), ll=(45, -10), rl=(-35, -60)),
    "swim": dict(la=(150, 165), ra=(-100, -95), ll=(20, 30), rl=(-10, 10)),
    "crouch": dict(la=(60, 160), ra=(-60, -160), ll=(110, -40), rl=(-110, 40)),
    "lie": dict(la=(80, 90), ra=(-80, -90), ll=(90, 90), rl=(-90, -90)),
    "fall": dict(la=(140, 120), ra=(-130, -100), ll=(40, 70), rl=(-30, -50)),
    "fight": dict(la=(100, 160), ra=(-100, -60), ll=(25, 10), rl=(-25, -10)),
}


def _wob(k: float, i: int) -> float:
    """Petit tremblement fixe (pas d'animation) pour l'effet dessiné à la main."""
    return math.sin(k * 12.9898 + i * 78.233) * 1.6


def line(ctx, pts, w=LW, col=INK, close=False):
    ctx.new_path()
    for i, (x, y) in enumerate(pts):
        (ctx.move_to if i == 0 else ctx.line_to)(x + _wob(x, i), y + _wob(y, i + 7))
    if close:
        ctx.close_path()
    ctx.set_source_rgb(*col)
    ctx.set_line_width(w)
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.stroke()


def blob(ctx, pts, fill, w=LW, col=INK):
    ctx.new_path()
    for i, (x, y) in enumerate(pts):
        (ctx.move_to if i == 0 else ctx.line_to)(x, y)
    ctx.close_path()
    ctx.set_source_rgb(*fill)
    ctx.fill_preserve()
    ctx.set_source_rgb(*col)
    ctx.set_line_width(w)
    ctx.set_line_join(1)
    ctx.stroke()


def circle(ctx, x, y, r, fill=None, w=LW, col=INK):
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    if fill is not None:
        ctx.set_source_rgb(*fill)
        ctx.fill_preserve()
    if w:
        ctx.set_source_rgb(*col)
        ctx.set_line_width(w)
        ctx.stroke()
    else:
        ctx.new_path()


def lerp_pose(a: str, b: str, u: float) -> dict:
    pa, pb = POSES[a], POSES[b]
    return {k: tuple(x + (y - x) * u for x, y in zip(pa[k], pb[k])) for k in pa}


def _limb(x, y, ang1, ang2, l1, l2):
    a1, a2 = math.radians(ang1), math.radians(ang2)
    x1, y1 = x + math.sin(a1) * l1, y + math.cos(a1) * l1
    return [(x, y), (x1, y1), (x1 + math.sin(a2) * l2, y1 + math.cos(a2) * l2)]


def face(ctx, x, y, r, mood, t=0.0):
    ex = r * 0.36
    ey = y - r * 0.12
    if mood == "dead":
        for sx in (-1, 1):
            cx = x + sx * ex
            line(ctx, [(cx - 9, ey - 9), (cx + 9, ey + 9)], 6)
            line(ctx, [(cx - 9, ey + 9), (cx + 9, ey - 9)], 6)
    elif mood == "tired":
        for sx in (-1, 1):
            line(ctx, [(x + sx * ex - 10, ey), (x + sx * ex + 10, ey)], 6)
    else:
        blink = (t % 3.1) < 0.12
        for sx in (-1, 1):
            if blink:
                line(ctx, [(x + sx * ex - 8, ey), (x + sx * ex + 8, ey)], 5)
            else:
                rr = 9 if mood == "shock" else 7
                circle(ctx, x + sx * ex, ey, rr, fill=INK, w=0)
    my = y + r * 0.42
    if mood in ("happy", "cheer"):
        ctx.new_path()
        ctx.arc(x, my - r * 0.18, r * 0.36, 0.2 * math.pi, 0.8 * math.pi)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(6)
        ctx.stroke()
    elif mood in ("sad", "tired", "dead"):
        ctx.new_path()
        ctx.arc(x, my + r * 0.22, r * 0.3, 1.2 * math.pi, 1.8 * math.pi)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(6)
        ctx.stroke()
    elif mood == "shock":
        circle(ctx, x, my, r * 0.17, fill=INK, w=0)
    else:
        line(ctx, [(x - r * 0.22, my), (x + r * 0.22, my)], 6)


def stickman(ctx, x, y, s=1.0, pose="stand", mood="neutral", t=0.0, pose_b=None, u=0.0, col=INK,
             skin=(1, 1, 1), lie=False):
    """(x, y) = position des pieds. s = échelle (1 → ~420 px de haut). pose_b/u : transition entre 2 poses."""
    p = lerp_pose(pose, pose_b, u) if pose_b else dict(POSES[pose])
    bob = math.sin(t * 2 * math.pi * 0.9) * 4 * s
    if pose == "run" and not pose_b:  # cycle de course
        ph = math.sin(t * 2 * math.pi * 2.2)
        p = dict(p, la=(60 * ph, 90 * ph + 40), ra=(-60 * ph, -90 * ph + 40),
                 ll=(40 * ph, 40 * ph - 20), rl=(-40 * ph, -40 * ph - 20))
    if pose == "swim" and not pose_b:
        ph = math.sin(t * 2 * math.pi * 1.4)
        p = dict(p, la=(150 + 25 * ph, 165), ra=(-150 + 25 * ph, -165), ll=(15 * ph, 10), rl=(-15 * ph, -10))
    ctx.save()
    ctx.translate(x, y)
    if lie:
        ctx.rotate(-math.pi / 2)
    leg, arm, body, head = 125 * s, 105 * s, 150 * s, 52 * s
    hip = (0, -leg * 1.0 + bob)
    neck = (0, hip[1] - body)
    w = LW * max(0.6, s)
    for k in ("ll", "rl"):
        line(ctx, _limb(hip[0], hip[1], p[k][0], p[k][1], leg * 0.52, leg * 0.52), w, col)
    line(ctx, [hip, neck], w, col)
    sh = (0, neck[1] + body * 0.12)
    for k in ("la", "ra"):
        line(ctx, _limb(sh[0], sh[1], p[k][0], p[k][1], arm * 0.52, arm * 0.52), w, col)
    hx, hy = 0, neck[1] - head
    circle(ctx, hx, hy, head, fill=skin, w=w, col=col)
    face(ctx, hx, hy, head, mood, t)
    ctx.restore()
    return (x, y - leg - body - 2 * head)  # haut de la tête (pour placer bulles/étoiles)


# ------------------------------------------------------------------ objets (centrés en (x, y), taille ~2r)

def p_bed(ctx, x, y, r):
    blob(ctx, [(x - r, y), (x + r, y), (x + r, y - r * 0.35), (x - r, y - r * 0.35)], (0.55, 0.7, 1))
    blob(ctx, [(x - r, y - r * 0.35), (x - r * 0.55, y - r * 0.35), (x - r * 0.55, y - r * 0.6), (x - r, y - r * 0.6)],
         (1, 1, 1))
    line(ctx, [(x - r, y - r * 0.9), (x - r, y + r * 0.25)])
    line(ctx, [(x + r, y - r * 0.5), (x + r, y + r * 0.25)])


def p_clock(ctx, x, y, r, t=0.0):
    circle(ctx, x, y, r, fill=(1, 0.95, 0.6))
    a = t * 2 * math.pi * 0.5
    line(ctx, [(x, y), (x + math.sin(a) * r * 0.75, y - math.cos(a) * r * 0.75)], 7)
    line(ctx, [(x, y), (x + r * 0.45, y)], 7)


def p_coffee(ctx, x, y, r):
    blob(ctx, [(x - r * 0.6, y - r * 0.6), (x + r * 0.6, y - r * 0.6), (x + r * 0.45, y + r * 0.7),
               (x - r * 0.45, y + r * 0.7)], (0.55, 0.35, 0.2))
    ctx.new_path()
    ctx.arc(x + r * 0.65, y, r * 0.3, -math.pi / 2, math.pi / 2)
    ctx.set_line_width(LW)
    ctx.set_source_rgb(*INK)
    ctx.stroke()
    for k in (-1, 0, 1):
        line(ctx, [(x + k * r * 0.3, y - r * 0.8), (x + k * r * 0.3 + 8, y - r * 1.05), (x + k * r * 0.3, y - r * 1.3)], 5)


def p_brain(ctx, x, y, r):
    ctx.new_path()
    for k in range(9):  # contour en nuage
        a = k * 2 * math.pi / 9
        ctx.arc(x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.45, r * 0.34, a - 1.3, a + 1.3)
    ctx.close_path()
    ctx.set_source_rgb(1, 0.62, 0.72)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(LW)
    ctx.stroke()
    line(ctx, [(x, y - r * 0.55), (x + r * 0.08, y), (x, y + r * 0.5)], 6)
    ctx.new_path()
    ctx.arc(x - r * 0.42, y - r * 0.05, r * 0.2, 0.3, 2.8)
    ctx.new_sub_path()
    ctx.arc(x + r * 0.45, y + r * 0.05, r * 0.2, 3.4, 6.0)
    ctx.set_line_width(5)
    ctx.stroke()


def p_heart(ctx, x, y, r, col=(0.95, 0.2, 0.3)):
    ctx.new_path()
    ctx.move_to(x, y + r * 0.9)
    ctx.curve_to(x - r * 1.4, y - r * 0.1, x - r * 0.7, y - r * 1.2, x, y - r * 0.4)
    ctx.curve_to(x + r * 0.7, y - r * 1.2, x + r * 1.4, y - r * 0.1, x, y + r * 0.9)
    ctx.close_path()
    ctx.set_source_rgb(*col)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(LW)
    ctx.stroke()


def p_skull(ctx, x, y, r):
    circle(ctx, x, y - r * 0.15, r * 0.8, fill=(1, 1, 1))
    blob(ctx, [(x - r * 0.45, y + r * 0.4), (x + r * 0.45, y + r * 0.4), (x + r * 0.4, y + r * 0.85),
               (x - r * 0.4, y + r * 0.85)], (1, 1, 1))
    circle(ctx, x - r * 0.3, y - r * 0.15, r * 0.2, fill=INK, w=0)
    circle(ctx, x + r * 0.3, y - r * 0.15, r * 0.2, fill=INK, w=0)


def p_zzz(ctx, x, y, r, t=0.0):
    from simu.balle_chrono import text
    for k in range(3):
        u = (t * 0.8 + k / 3) % 1
        text(ctx, "Z", x + u * r, y - u * r * 1.5, r * (0.4 + 0.5 * u), INK, alpha=1 - u)


def p_water(ctx, x, y, r):
    ctx.new_path()
    ctx.move_to(x, y - r)
    ctx.curve_to(x + r * 0.9, y, x + r * 0.7, y + r * 0.9, x, y + r * 0.9)
    ctx.curve_to(x - r * 0.7, y + r * 0.9, x - r * 0.9, y, x, y - r)
    ctx.set_source_rgb(0.35, 0.7, 1)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(LW)
    ctx.stroke()


def p_sun(ctx, x, y, r, t=0.0):
    for k in range(10):
        a = k * math.pi / 5 + t * 0.6
        line(ctx, [(x + math.cos(a) * r * 1.2, y + math.sin(a) * r * 1.2),
                   (x + math.cos(a) * r * 1.6, y + math.sin(a) * r * 1.6)], 7, (1, 0.6, 0))
    circle(ctx, x, y, r, fill=(1, 0.85, 0.2))


def p_bolt(ctx, x, y, r):
    blob(ctx, [(x + r * 0.2, y - r), (x - r * 0.5, y + r * 0.1), (x - r * 0.05, y + r * 0.1),
               (x - r * 0.25, y + r), (x + r * 0.55, y - r * 0.15), (x + r * 0.05, y - r * 0.15)], (1, 0.9, 0.2))


def p_fire(ctx, x, y, r, t=0.0):
    f = 1 + 0.08 * math.sin(t * 20)
    for sc, colr in ((1.0, (1, 0.45, 0.1)), (0.55, (1, 0.85, 0.2))):
        rr = r * sc
        ctx.new_path()
        ctx.move_to(x, y - rr * 1.3 * f)
        ctx.curve_to(x + rr, y - rr * 0.3, x + rr * 0.8, y + rr * 0.8, x, y + rr * 0.8)
        ctx.curve_to(x - rr * 0.8, y + rr * 0.8, x - rr, y - rr * 0.3, x, y - rr * 1.3 * f)
        ctx.set_source_rgb(*colr)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(6)
        ctx.stroke()


def p_snow(ctx, x, y, r):
    for k in range(3):
        a = k * math.pi / 3
        line(ctx, [(x - math.cos(a) * r, y - math.sin(a) * r), (x + math.cos(a) * r, y + math.sin(a) * r)], 7,
             (0.3, 0.6, 1))


def p_tree(ctx, x, y, r):
    blob(ctx, [(x - r * 0.15, y + r), (x + r * 0.15, y + r), (x + r * 0.15, y), (x - r * 0.15, y)], (0.55, 0.35, 0.2))
    circle(ctx, x, y - r * 0.35, r * 0.75, fill=(0.3, 0.75, 0.35))


def p_money(ctx, x, y, r):
    from simu.balle_chrono import text
    blob(ctx, [(x - r, y - r * 0.5), (x + r, y - r * 0.5), (x + r, y + r * 0.5), (x - r, y + r * 0.5)], (0.5, 0.85, 0.45))
    text(ctx, "$", x, y + r * 0.3, r * 0.9, INK)


def p_rocket(ctx, x, y, r):
    blob(ctx, [(x, y - r), (x + r * 0.35, y - r * 0.4), (x + r * 0.35, y + r * 0.6), (x - r * 0.35, y + r * 0.6),
               (x - r * 0.35, y - r * 0.4)], (0.92, 0.92, 0.95))
    circle(ctx, x, y - r * 0.2, r * 0.16, fill=(0.4, 0.75, 1), w=6)
    blob(ctx, [(x - r * 0.35, y + r * 0.2), (x - r * 0.65, y + r * 0.7), (x - r * 0.35, y + r * 0.6)], (0.95, 0.3, 0.3))
    blob(ctx, [(x + r * 0.35, y + r * 0.2), (x + r * 0.65, y + r * 0.7), (x + r * 0.35, y + r * 0.6)], (0.95, 0.3, 0.3))


def p_planet(ctx, x, y, r, col=(0.35, 0.65, 1)):
    circle(ctx, x, y, r, fill=col)
    blob(ctx, [(x - r * 0.5, y - r * 0.3), (x - r * 0.1, y - r * 0.5), (x + r * 0.1, y), (x - r * 0.4, y + r * 0.2)],
         (0.35, 0.8, 0.4), 6)


def p_blackhole(ctx, x, y, r, t=0.0):
    for k in range(6):
        a = t * 1.5 + k * math.pi / 3
        ctx.new_path()
        ctx.arc(x, y, r * (1.25 + 0.12 * k), a, a + 1.3)
        ctx.set_source_rgb(1, 0.55 + 0.07 * k, 0.15)
        ctx.set_line_width(10)
        ctx.stroke()
    circle(ctx, x, y, r, fill=(0, 0, 0))


def p_bear(ctx, x, y, r, col=(0.5, 0.32, 0.18)):
    circle(ctx, x - r * 0.55, y - r * 0.75, r * 0.25, fill=col)
    circle(ctx, x + r * 0.55, y - r * 0.75, r * 0.25, fill=col)
    circle(ctx, x, y - r * 0.2, r * 0.75, fill=col)
    circle(ctx, x, y + r * 0.15, r * 0.3, fill=(0.85, 0.7, 0.55))
    circle(ctx, x, y + r * 0.05, r * 0.09, fill=INK, w=0)
    circle(ctx, x - r * 0.3, y - r * 0.35, r * 0.08, fill=INK, w=0)
    circle(ctx, x + r * 0.3, y - r * 0.35, r * 0.08, fill=INK, w=0)
    line(ctx, [(x - r * 0.15, y + r * 0.3), (x, y + r * 0.22), (x + r * 0.15, y + r * 0.3)], 5)


def p_shark(ctx, x, y, r):
    blob(ctx, [(x - r, y), (x - r * 0.2, y - r * 0.45), (x + r * 0.7, y - r * 0.15), (x + r, y - r * 0.5),
               (x + r * 0.9, y), (x + r, y + r * 0.45), (x + r * 0.7, y + r * 0.15), (x - r * 0.2, y + r * 0.35)],
         (0.6, 0.68, 0.78))
    blob(ctx, [(x - r * 0.1, y - r * 0.38), (x + r * 0.1, y - r * 0.95), (x + r * 0.3, y - r * 0.3)], (0.6, 0.68, 0.78))
    circle(ctx, x - r * 0.65, y - r * 0.08, r * 0.06, fill=INK, w=0)
    for k in range(4):
        line(ctx, [(x - r * 0.85 + k * 0.1 * r, y + r * 0.12), (x - r * 0.8 + k * 0.1 * r, y + r * 0.2)], 4)


def p_snake(ctx, x, y, r):
    ctx.new_path()
    ctx.move_to(x - r, y + r * 0.4)
    ctx.curve_to(x - r * 0.5, y - r * 0.4, x, y + r * 0.8, x + r * 0.5, y)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(r * 0.32)
    ctx.set_line_cap(1)
    ctx.stroke_preserve()
    ctx.set_source_rgb(0.45, 0.75, 0.3)
    ctx.set_line_width(r * 0.32 - 12)
    ctx.stroke()
    circle(ctx, x + r * 0.6, y - r * 0.08, r * 0.22, fill=(0.45, 0.75, 0.3))
    circle(ctx, x + r * 0.66, y - r * 0.14, r * 0.05, fill=INK, w=0)
    line(ctx, [(x + r * 0.8, y - r * 0.05), (x + r * 1.0, y), (x + r * 1.08, y - r * 0.06)], 4, (0.9, 0.1, 0.2))


def p_wave(ctx, x, y, r, t=0.0):
    ctx.new_path()
    for k in range(41):
        xx = x - r * 1.6 + k * r * 3.2 / 40
        yy = y + math.sin(k / 3 + t * 4) * r * 0.15
        (ctx.move_to if k == 0 else ctx.line_to)(xx, yy)
    ctx.line_to(x + r * 1.6, y + r)
    ctx.line_to(x - r * 1.6, y + r)
    ctx.close_path()
    ctx.set_source_rgba(0.3, 0.6, 1, 0.85)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(7)
    ctx.stroke()


def p_house(ctx, x, y, r):
    blob(ctx, [(x - r * 0.8, y + r), (x + r * 0.8, y + r), (x + r * 0.8, y), (x - r * 0.8, y)], (1, 0.9, 0.7))
    blob(ctx, [(x - r, y), (x, y - r * 0.8), (x + r, y)], (0.9, 0.35, 0.3))
    blob(ctx, [(x - r * 0.2, y + r), (x + r * 0.2, y + r), (x + r * 0.2, y + r * 0.45), (x - r * 0.2, y + r * 0.45)],
         (0.6, 0.4, 0.25), 6)


def p_car(ctx, x, y, r):
    blob(ctx, [(x - r, y + r * 0.3), (x + r, y + r * 0.3), (x + r, y - r * 0.1), (x + r * 0.5, y - r * 0.15),
               (x + r * 0.3, y - r * 0.55), (x - r * 0.4, y - r * 0.55), (x - r * 0.6, y - r * 0.1), (x - r, y - r * 0.1)],
         (0.95, 0.35, 0.3))
    circle(ctx, x - r * 0.55, y + r * 0.35, r * 0.22, fill=(0.2, 0.2, 0.22))
    circle(ctx, x + r * 0.55, y + r * 0.35, r * 0.22, fill=(0.2, 0.2, 0.22))


def p_mountain(ctx, x, y, r):
    blob(ctx, [(x - r * 1.3, y + r), (x - r * 0.2, y - r), (x + r * 1.3, y + r)], (0.6, 0.6, 0.68))
    blob(ctx, [(x - r * 0.55, y - r * 0.35), (x - r * 0.2, y - r), (x + r * 0.15, y - r * 0.35), (x - r * 0.2, y - r * 0.2)],
         (1, 1, 1), 6)


def p_cactus(ctx, x, y, r):
    col = (0.35, 0.7, 0.35)
    blob(ctx, [(x - r * 0.2, y + r), (x + r * 0.2, y + r), (x + r * 0.2, y - r), (x - r * 0.2, y - r)], col)
    blob(ctx, [(x - r * 0.2, y), (x - r * 0.6, y), (x - r * 0.6, y - r * 0.5), (x - r * 0.45, y - r * 0.5),
               (x - r * 0.45, y - r * 0.15), (x - r * 0.2, y - r * 0.15)], col, 6)


def p_croc(ctx, x, y, r):
    col = (0.35, 0.6, 0.3)
    blob(ctx, [(x - r * 1.2, y), (x + r * 0.4, y - r * 0.25), (x + r * 1.2, y - r * 0.05), (x + r * 1.2, y + r * 0.15),
               (x + r * 0.4, y + r * 0.25), (x - r * 1.2, y + r * 0.1)], col)
    circle(ctx, x + r * 0.35, y - r * 0.3, r * 0.12, fill=(1, 1, 0.6), w=5)
    for k in range(5):
        xx = x + r * 0.5 + k * r * 0.14
        line(ctx, [(xx, y + r * 0.02), (xx + r * 0.05, y + r * 0.12)], 4, (1, 1, 1))


def p_phone(ctx, x, y, r):
    blob(ctx, [(x - r * 0.5, y - r), (x + r * 0.5, y - r), (x + r * 0.5, y + r), (x - r * 0.5, y + r)], (0.2, 0.2, 0.25))
    blob(ctx, [(x - r * 0.38, y - r * 0.8), (x + r * 0.38, y - r * 0.8), (x + r * 0.38, y + r * 0.7), (x - r * 0.38, y + r * 0.7)],
         (0.55, 0.8, 1), 4)


def p_question(ctx, x, y, r):
    from simu.balle_chrono import text
    text(ctx, "?", x, y + r * 0.6, r * 2, (1, 0.3, 0.3), outline=8)


def p_exclaim(ctx, x, y, r):
    from simu.balle_chrono import text
    text(ctx, "!", x, y + r * 0.6, r * 2, (1, 0.3, 0.3), outline=8)


def p_sweat(ctx, x, y, r):
    p_water(ctx, x, y, r * 0.5)
    p_water(ctx, x + r * 0.7, y + r * 0.4, r * 0.35)


def p_window(ctx, x, y, r):
    blob(ctx, [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)], (0.7, 0.88, 1))
    line(ctx, [(x, y - r), (x, y + r)], 6)
    line(ctx, [(x - r, y), (x + r, y)], 6)


def p_chair(ctx, x, y, r):
    line(ctx, [(x - r * 0.5, y - r), (x - r * 0.5, y + r)])
    line(ctx, [(x - r * 0.5, y), (x + r * 0.5, y), (x + r * 0.5, y + r)])


def p_bottle(ctx, x, y, r):
    blob(ctx, [(x - r * 0.35, y + r), (x + r * 0.35, y + r), (x + r * 0.35, y - r * 0.3), (x + r * 0.12, y - r * 0.6),
               (x + r * 0.12, y - r), (x - r * 0.12, y - r), (x - r * 0.12, y - r * 0.6), (x - r * 0.35, y - r * 0.3)],
         (0.55, 0.35, 0.15))


def p_tent(ctx, x, y, r):
    blob(ctx, [(x - r * 1.1, y + r * 0.7), (x, y - r * 0.8), (x + r * 1.1, y + r * 0.7)], (1, 0.6, 0.2))
    blob(ctx, [(x - r * 0.3, y + r * 0.7), (x, y - r * 0.1), (x + r * 0.3, y + r * 0.7)], (0.3, 0.2, 0.15), 6)


def p_arrow_down(ctx, x, y, r):
    line(ctx, [(x, y - r), (x, y + r)], 10, (1, 0.3, 0.3))
    line(ctx, [(x - r * 0.45, y + r * 0.5), (x, y + r), (x + r * 0.45, y + r * 0.5)], 10, (1, 0.3, 0.3))


def p_check(ctx, x, y, r):
    line(ctx, [(x - r * 0.7, y), (x - r * 0.15, y + r * 0.55), (x + r * 0.8, y - r * 0.6)], 16, (0.15, 0.75, 0.3))


def p_cross(ctx, x, y, r):
    line(ctx, [(x - r * 0.65, y - r * 0.65), (x + r * 0.65, y + r * 0.65)], 16, (0.9, 0.15, 0.15))
    line(ctx, [(x - r * 0.65, y + r * 0.65), (x + r * 0.65, y - r * 0.65)], 16, (0.9, 0.15, 0.15))


def p_thermo(ctx, x, y, r, hot=True):
    blob(ctx, [(x - r * 0.18, y + r * 0.5), (x - r * 0.18, y - r), (x + r * 0.18, y - r), (x + r * 0.18, y + r * 0.5)],
         (1, 1, 1))
    col = (0.95, 0.25, 0.2) if hot else (0.3, 0.6, 1)
    circle(ctx, x, y + r * 0.65, r * 0.32, fill=col)
    lvl = -0.8 if hot else 0.2
    ctx.rectangle(x - r * 0.08, y + r * lvl, r * 0.16, r * (0.6 - lvl))
    ctx.set_source_rgb(*col)
    ctx.fill()


def p_hole(ctx, x, y, r):
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, 0.35)
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(0.15, 0.1, 0.08)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(LW)
    ctx.stroke()


def p_ufo(ctx, x, y, r):
    circle(ctx, x, y - r * 0.2, r * 0.45, fill=(0.6, 0.9, 1))
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, 0.3)
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(0.7, 0.7, 0.78)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(LW)
    ctx.stroke()


def p_meteor(ctx, x, y, r, t=0.0):
    for k in range(3):
        line(ctx, [(x + r * 0.3, y - r * 0.3 + k * r * 0.3 - r * 0.3), (x + r * 1.6, y - r * 1.4 + k * r * 0.3)], 8,
             (1, 0.6, 0.15))
    circle(ctx, x, y, r * 0.55, fill=(0.55, 0.45, 0.4))


def p_plane(ctx, x, y, r):
    blob(ctx, [(x - r, y), (x + r * 0.9, y - r * 0.12), (x + r, y), (x + r * 0.9, y + r * 0.12)], (1, 1, 1))
    blob(ctx, [(x - r * 0.1, y), (x + r * 0.25, y - r * 0.7), (x + r * 0.4, y)], (0.85, 0.85, 0.9), 6)
    blob(ctx, [(x - r * 0.1, y), (x + r * 0.25, y + r * 0.7), (x + r * 0.4, y)], (0.85, 0.85, 0.9), 6)
    blob(ctx, [(x - r * 0.9, y), (x - r * 1.05, y - r * 0.4), (x - r * 0.75, y)], (0.85, 0.85, 0.9), 5)


def p_station(ctx, x, y, r):
    for sx in (-1, 1):
        blob(ctx, [(x + sx * r * 0.3, y - r * 0.4), (x + sx * r * 1.2, y - r * 0.4), (x + sx * r * 1.2, y + r * 0.4),
                   (x + sx * r * 0.3, y + r * 0.4)], (0.3, 0.45, 0.85), 6)
    blob(ctx, [(x - r * 0.3, y - r * 0.2), (x + r * 0.3, y - r * 0.2), (x + r * 0.3, y + r * 0.2), (x - r * 0.3, y + r * 0.2)],
         (0.85, 0.85, 0.9))


def p_fish(ctx, x, y, r, col=(1, 0.6, 0.2)):
    blob(ctx, [(x - r, y), (x - r * 0.2, y - r * 0.45), (x + r * 0.5, y), (x - r * 0.2, y + r * 0.45)], col)
    blob(ctx, [(x + r * 0.45, y), (x + r, y - r * 0.4), (x + r, y + r * 0.4)], col, 6)
    circle(ctx, x - r * 0.55, y - r * 0.08, r * 0.08, fill=INK, w=0)


def p_anglerfish(ctx, x, y, r, t=0.0):
    circle(ctx, x, y, r * 0.7, fill=(0.3, 0.25, 0.35))
    for k in range(5):
        xx = x - r * 0.5 + k * r * 0.22
        line(ctx, [(xx, y + r * 0.1), (xx + r * 0.08, y + r * 0.3)], 4, (1, 1, 1))
    line(ctx, [(x, y - r * 0.65), (x + r * 0.2, y - r * 1.2), (x + r * 0.55, y - r * 1.1)], 5)
    glow = 0.6 + 0.4 * math.sin(t * 5)
    circle(ctx, x + r * 0.6, y - r * 1.05, r * 0.16, fill=(1, 1, 0.5 * glow), w=4)
    circle(ctx, x - r * 0.25, y - r * 0.2, r * 0.1, fill=(1, 1, 1), w=4)


def p_sub(ctx, x, y, r):
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, 0.45)
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(1, 0.85, 0.2)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(LW)
    ctx.stroke()
    blob(ctx, [(x - r * 0.2, y - r * 0.4), (x + r * 0.2, y - r * 0.4), (x + r * 0.15, y - r * 0.75), (x - r * 0.15, y - r * 0.75)],
         (1, 0.85, 0.2), 6)
    for k in (-1, 0, 1):
        circle(ctx, x + k * r * 0.4, y, r * 0.12, fill=(0.55, 0.85, 1), w=5)


def p_drill(ctx, x, y, r):
    blob(ctx, [(x - r * 0.4, y - r), (x + r * 0.4, y - r), (x + r * 0.4, y), (x, y + r), (x - r * 0.4, y)], (0.7, 0.7, 0.75))
    for k in range(3):
        line(ctx, [(x - r * 0.4, y - r * 0.6 + k * r * 0.35), (x + r * 0.4, y - r * 0.4 + k * r * 0.35)], 5)


def p_tornado(ctx, x, y, r, t=0.0):
    for k in range(6):
        yy = y - r + k * r * 0.38
        ww = r * (1.1 - k * 0.17)
        off = math.sin(t * 6 + k) * r * 0.12
        ctx.new_path()
        ctx.save()
        ctx.translate(x + off, yy)
        ctx.scale(1, 0.25)
        ctx.arc(0, 0, ww, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgb(0.55, 0.58, 0.62)
        ctx.set_line_width(9)
        ctx.stroke()


def p_quicksand(ctx, x, y, r):
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, 0.3)
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(0.85, 0.7, 0.45)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(LW)
    ctx.stroke()
    for k in range(3):
        ctx.new_path()
        ctx.arc(x - r * 0.4 + k * r * 0.4, y + r * 0.05, r * 0.08, 0, 2 * math.pi)
        ctx.set_line_width(4)
        ctx.stroke()


def p_smoke(ctx, x, y, r, t=0.0):
    for k in range(5):
        u = (t * 0.5 + k / 5) % 1
        circle(ctx, x - r + k * r * 0.5, y - u * r * 0.4, r * (0.35 + 0.2 * u), fill=(0.45, 0.45, 0.48), w=5)


PROPS = {n[2:]: f for n, f in globals().items() if n.startswith("p_") and callable(f)}
ANIMATED = {"clock", "zzz", "sun", "fire", "blackhole", "wave", "anglerfish", "meteor", "tornado", "smoke"}


def prop(ctx, name, x, y, r, t=0.0):
    f = PROPS[name]
    if name in ANIMATED:
        f(ctx, x, y, r, t=t)
    else:
        f(ctx, x, y, r)
