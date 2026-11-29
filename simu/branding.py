"""Icône (800x800) et bannière (2560x1440) de la chaîne RuleBall, dessinées en code."""
import math
import sys
from pathlib import Path

import cairo

from simu.balle_chrono import hsv


def rings(ctx, cx, cy, r0, step, n, width, gap_deg=50, rot=0.0):
    gap = math.radians(gap_deg)
    for i in range(n):
        R = r0 + i * step
        col = hsv((0.78 - i / max(1, n - 1) * 0.78) % 1, 0.85, 1)
        a = rot + i * 0.9
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.new_sub_path()
        ctx.set_source_rgba(*col, 0.2)
        ctx.set_line_width(width * 3)
        ctx.arc(cx, cy, R, a + gap / 2, a - gap / 2 + 2 * math.pi)
        ctx.stroke()
        ctx.new_sub_path()
        ctx.set_source_rgba(*col, 1)
        ctx.set_line_width(width)
        ctx.arc(cx, cy, R, a + gap / 2, a - gap / 2 + 2 * math.pi)
        ctx.stroke()


def ball(ctx, x, y, r, trail_dx=0, trail_dy=0):
    for k in range(6, 0, -1):
        ctx.new_sub_path()
        ctx.set_source_rgba(1, 1, 1, 0.08 * (7 - k))
        ctx.arc(x - trail_dx * k, y - trail_dy * k, r * (1 - k * 0.08), 0, 2 * math.pi)
        ctx.fill()
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, 1, x, y, r)
    g.add_color_stop_rgb(0, 1, 1, 1)
    g.add_color_stop_rgb(1, 0.8, 0.85, 1)
    ctx.set_source(g)
    ctx.new_sub_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def bg(ctx, w, h, cx, cy):
    g = cairo.RadialGradient(cx, cy, 10, cx, cy, max(w, h) * 0.7)
    g.add_color_stop_rgb(0, 0.10, 0.07, 0.18)
    g.add_color_stop_rgb(1, 0.01, 0.01, 0.03)
    ctx.set_source(g)
    ctx.paint()


def text(ctx, s, x, y, size, rgb):
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    e = ctx.text_extents(s)
    ctx.move_to(x - e.width / 2 - e.x_bearing, y)
    ctx.set_source_rgb(*rgb)
    ctx.show_text(s)
    return e.width


def icon(path):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 800, 800)
    c = cairo.Context(s)
    bg(c, 800, 800, 400, 400)
    rings(c, 400, 400, 115, 48, 6, 22, rot=-0.6)
    ball(c, 470, 330, 58, 16, -12)
    s.write_to_png(str(path))


def banner(path):
    W, H = 2560, 1440
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    bg(c, W, H, W / 2, H / 2)
    # anneaux décoratifs hors zone sûre (visibles sur TV/ordinateur)
    rings(c, 140, H / 2, 90, 45, 7, 14, rot=0.4)
    rings(c, W - 140, H / 2, 90, 45, 7, 14, rot=2.2)
    # zone sûre 1546x423 centrée
    text(c, "RULEBALL", W / 2 - 40, H / 2 + 20, 190, (1, 1, 1))
    ball(c, W / 2 + 560, H / 2 - 55, 52, -14, 10)
    text(c, "ONE BALL.  A NEW RULE EVERY EPISODE.", W / 2, H / 2 + 120, 54, (1, 0.85, 0.2))
    s.write_to_png(str(path))


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
    out.mkdir(parents=True, exist_ok=True)
    icon(out / "ruleball-icone.png")
    banner(out / "ruleball-banniere.png")
    print("écrit dans", out)
