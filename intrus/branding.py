"""Icône (800x800) et bannière (2560x1440) de la chaîne Odd Hunt, dessinées en code."""
import math
import random
import sys
from pathlib import Path

import cairo

from intrus.objets import OBJETS, rrect
from intrus.short import text

BG = (0.55, 0.35, 0.95)


def loupe(ctx, x, y, r):
    ctx.save(); ctx.translate(x, y)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(r * 0.7, r * 0.7); ctx.line_to(r * 1.55, r * 1.55)
    ctx.set_source_rgb(0.13, 0.12, 0.18); ctx.set_line_width(r * 0.42); ctx.stroke()
    ctx.move_to(r * 0.75, r * 0.75); ctx.line_to(r * 1.5, r * 1.5)
    ctx.set_source_rgb(0.95, 0.35, 0.3); ctx.set_line_width(r * 0.26); ctx.stroke()
    ctx.new_sub_path(); ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.set_source_rgba(0.8, 0.95, 1, 0.35); ctx.fill_preserve()
    ctx.set_source_rgb(0.13, 0.12, 0.18); ctx.set_line_width(r * 0.16); ctx.stroke()
    ctx.restore()


def tile(ctx, name, p, x, y, s):
    _, draw, _ = OBJETS[name]
    ctx.save(); ctx.translate(x, y)
    rrect(ctx, -s * 0.46, -s * 0.46, s * 0.92, s * 0.92, s * 0.14)
    ctx.set_source_rgb(1, 1, 1); ctx.fill()
    draw(ctx, s * 0.8, p)
    ctx.restore()


def icon(out: Path):
    S = 800
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, S, S); ctx = cairo.Context(surf)
    ctx.set_source_rgb(*BG); ctx.paint()
    base, _, muts = OBJETS["smiley"]
    p = base(random.Random(3)); p["col"] = (1, 0.82, 0.2)
    odd = dict(p, wink=True)
    s = 230
    for r in range(3):
        for c in range(3):
            tile(ctx, "smiley", odd if (r, c) == (1, 1) else p, 170 + c * s, 170 + r * s, s)
    loupe(ctx, 400, 400, 150)
    surf.write_to_png(str(out))


def banner(out: Path):
    Wb, Hb = 2560, 1440
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, Wb, Hb); ctx = cairo.Context(surf)
    ctx.set_source_rgb(*BG); ctx.paint()
    rng = random.Random(5)
    names = list(OBJETS)
    s = 150
    for r in range(Hb // s + 1):
        for c in range(Wb // s + 1):
            name = names[(r * 3 + c) % len(names)]
            base, _, _ = OBJETS[name]
            ctx.push_group()
            tile(ctx, name, base(rng), c * s + s / 2, r * s + s / 2, s)
            ctx.pop_group_to_source(); ctx.paint_with_alpha(0.28)
    # zone visible sur tous les écrans : 1546x423 au centre
    rrect(ctx, Wb / 2 - 800, Hb / 2 - 230, 1600, 460, 60)
    ctx.set_source_rgba(0.12, 0.08, 0.25, 0.85); ctx.fill()
    loupe(ctx, Wb / 2 - 690, Hb / 2 - 70, 85)
    text(ctx, "ODD HUNT", Wb / 2 + 110, Hb / 2 + 20, 190, (1, 0.85, 0.2), outline=18)
    text(ctx, "Find the odd one out · New puzzle every day", Wb / 2 + 110, Hb / 2 + 130, 58, (1, 1, 1))
    surf.write_to_png(str(out))


if __name__ == "__main__":
    d = Path(sys.argv[1] if len(sys.argv) > 1 else "out/branding")
    d.mkdir(parents=True, exist_ok=True)
    icon(d / "oddhunt-icone.png")
    banner(d / "oddhunt-banniere.png")
    print(d)
