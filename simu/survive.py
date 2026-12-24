"""RuleBall concept 2 (test 11-13/12) — « Would you survive? » : quiz de survie animé, sans voix.

5 situations par Short, chacune : la scène apparaît (bonhomme bâton + danger), 2 choix A/B, chrono 3,5 s,
puis la bonne réponse s'allume en vert avec la raison en une ligne. Fin : « HOW MANY DID YOU SURVIVE? ».
Les bons gestes viennent des consignes de sécurité courantes (courants, foudre, séismes, ours…).
"""

from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

from simu import doodle as d
from simu.balle_chrono import H, W, text
from simu.quiz_common import FPS, Encoder, ease, finish, rounded, timer_ring

SKY, BEACH, NIGHT, FOREST, SNOWY, DESERT, HOME = ((0.8, 0.92, 1), (1, 0.93, 0.78), (0.18, 0.2, 0.35),
                                                  (0.78, 0.92, 0.75), (0.9, 0.95, 1), (1, 0.88, 0.65),
                                                  (1, 0.97, 0.9))


def S(key, cap, bg, props, wrong, right, why, pose="shock", mood="shock", sx=540, sy=1180, sink=0.0):
    return dict(key=key, cap=cap, bg=bg, props=props, wrong=wrong, right=right, why=why, pose=pose, mood=mood,
                sx=sx, sy=sy, sink=sink)


SCENARIOS = [
    S("grizzly", ["A GRIZZLY BEAR", "CHARGES AT YOU"], FOREST, [("tree", 170, 820, 110), ("bear", 800, 920, 170)],
      "RUN AWAY", "PLAY DEAD", "Grizzlies chase runners. Lie flat, protect your neck."),
    S("blackbear", ["A BLACK BEAR ATTACKS", "YOUR TENT AT NIGHT"], NIGHT,
      [("tent", 230, 1080, 140), ("bear", 800, 930, 160, (0.15, 0.15, 0.17))],
      "PLAY DEAD", "FIGHT BACK", "A black bear attacking at night sees you as food. Fight!"),
    S("rip", ["A RIP CURRENT PULLS", "YOU OUT TO SEA"], SKY, [("wave", 540, 1130, 340)],
      "SWIM STRAIGHT TO SHORE", "SWIM SIDEWAYS", "You can't beat the current. Swim sideways out of it.",
      pose="swim", sy=1150),
    S("quicksand", ["YOU STEP INTO", "QUICKSAND"], DESERT, [("quicksand", 540, 1180, 300)],
      "STRUGGLE HARD", "LEAN BACK AND FLOAT", "Struggling sucks you in. Spread out and float slowly out.",
      sink=0.45),
    S("lightning", ["LIGHTNING STORM,", "NOWHERE TO HIDE"], NIGHT, [("tree", 230, 880, 150), ("bolt", 820, 720, 120)],
      "HIDE UNDER THE TREE", "CROUCH LOW TO THE GROUND", "Lightning hits tall things. Never stand under a lone tree."),
    S("snake", ["A RATTLESNAKE", "BITES YOUR LEG"], DESERT, [("snake", 780, 1120, 150), ("cactus", 200, 950, 130)],
      "SUCK OUT THE VENOM", "STAY CALM, GET HELP", "Sucking venom doesn't work. Stay still, get to a hospital.",
      pose="crouch", mood="sad"),
    S("quake", ["EARTHQUAKE! YOU'RE", "INSIDE A BUILDING"], HOME, [("house", 830, 900, 140), ("window", 220, 800, 90)],
      "RUN OUTSIDE", "DROP, COVER, HOLD ON", "Most injuries happen while running. Get under a table."),
    S("tornado", ["A TORNADO IS", "COMING TO YOUR HOUSE"], (0.75, 0.78, 0.8), [("tornado", 820, 880, 170),
                                                                              ("house", 220, 1000, 120)],
      "OPEN THE WINDOWS", "GO TO THE BASEMENT", "Opening windows is a myth. Get to the lowest, inner room."),
    S("car", ["YOUR CAR FALLS", "INTO A LAKE"], SKY, [("car", 540, 1050, 220), ("wave", 540, 1180, 340)],
      "WAIT FOR IT TO FILL", "OPEN THE WINDOW NOW", "You have about a minute. Window first, then get out."),
    S("lost", ["YOU'RE LOST", "IN A HUGE FOREST"], FOREST, [("tree", 170, 850, 120), ("tree", 900, 820, 130),
                                                          ("tree", 820, 1100, 90)],
      "KEEP WALKING", "STAY WHERE YOU ARE", "Rescuers find people who stay put. Moving makes it harder.",
      pose="think", mood="sad"),
    S("shark", ["A SHARK IS CIRCLING", "AROUND YOU"], SKY, [("shark", 800, 960, 160), ("wave", 540, 1180, 340)],
      "SPLASH AND PANIC", "BACK AWAY SLOWLY", "Splashing looks like prey. Stay calm, keep eye contact.",
      pose="swim", sy=1150),
    S("cold", ["YOU'RE FREEZING,", "LOST IN THE SNOW"], SNOWY, [("mountain", 800, 900, 150), ("snow", 220, 760, 70),
                                                               ("bottle", 230, 1060, 80)],
      "DRINK ALCOHOL", "BUILD A SHELTER", "Alcohol makes you lose heat faster. Get out of the wind.",
      pose="tired", mood="sad"),
    S("fire", ["YOUR BUILDING IS", "ON FIRE"], HOME, [("fire", 820, 1000, 120), ("smoke", 540, 760, 150)],
      "STAND UP AND RUN", "CRAWL UNDER THE SMOKE", "Smoke kills first. The clean air is near the floor."),
    S("choke", ["YOU'RE CHOKING", "AND YOU'RE ALONE"], HOME, [("chair", 830, 1080, 140)],
      "LIE DOWN AND WAIT", "PUSH BELLY ON A CHAIR", "Thrust your belly against a chair to pop it out."),
    S("avalanche", ["AN AVALANCHE", "HITS YOU"], SNOWY, [("mountain", 540, 820, 260), ("snow", 230, 1040, 70),
                                                       ("snow", 850, 1060, 60)],
      "STAY STILL", "SWIM TO STAY ON TOP", "Fight to stay near the surface, then make an air pocket.",
      pose="fall"),
    S("croc", ["AN ALLIGATOR", "GRABS YOUR ARM"], SKY, [("croc", 800, 1175, 200), ("wave", 540, 1220, 340)],
      "PULL YOUR ARM AWAY", "HIT ITS EYES", "Pulling makes it spin. Its eyes are the weak spot."),
    S("desert", ["YOU'RE LOST IN", "THE DESERT, NO WATER"], DESERT, [("sun", 820, 740, 90), ("cactus", 220, 980, 120)],
      "WALK ALL DAY", "REST, WALK AT NIGHT", "Walking in the sun drains your water in hours.",
      pose="tired", mood="tired"),
]

PER = 5
SHOW_S, GUESS_S, REVEAL_S = 1.0, 3.5, 2.3
A_COL, B_COL = (0.93, 0.3, 0.32), (0.25, 0.5, 0.95)


def pick(episode: int) -> list[dict]:
    """Paquets de 5 qui parcourent toute la liste avant de revenir ; A/B mélangés."""
    n = len(SCENARIOS) // PER
    cycle, k = divmod(episode - 1, n)
    order = list(range(len(SCENARIOS)))
    random.Random(1000 + cycle).shuffle(order)
    rng = random.Random(episode * 7 + 3)
    out = []
    for i in order[k * PER:(k + 1) * PER]:
        sc = dict(SCENARIOS[i])
        sc["right_is_a"] = rng.random() < 0.5
        out.append(sc)
    return out


def draw_scene(ctx, sc, t, lt, reveal_u, survived_pose=False):
    ctx.set_source_rgb(*sc["bg"])
    ctx.paint()
    dark = sum(sc["bg"]) < 1.5
    col = (1, 1, 1) if dark else d.INK
    # sol
    if sc["key"] not in ("rip", "shark", "car", "croc"):
        d.line(ctx, [(40, 1185), (W - 40, 1185)], 8, col)
    for p in sc["props"]:
        name, x, y, r = p[:4]
        u = ease((lt - 0.1) / 0.3)
        if u <= 0:
            continue
        jig = math.sin(t * 3 + x) * 6
        ctx.save()
        ctx.translate(x, y + jig)
        ctx.scale(u, u)
        if name == "bear" and len(p) > 4:
            d.p_bear(ctx, 0, 0, r, col=p[4])
        elif name == "house" and sc["key"] == "quake":
            ctx.rotate(math.sin(t * 25) * 0.04)
            d.prop(ctx, name, 0, 0, r, t)
        else:
            d.prop(ctx, name, 0, 0, r, t)
        ctx.restore()
    pose, mood = sc["pose"], sc["mood"]
    if reveal_u > 0:
        pose, mood = ("cheer", "happy") if pose != "swim" else ("swim", "happy")
    sy = sc["sy"]
    ctx.save()
    if sc["sink"]:
        ctx.rectangle(0, 0, W, 1180)
        ctx.clip()
        sy += sc["sink"] * 430 * (1 - reveal_u)
    if pose == "swim":
        ctx.translate(sc["sx"], sy)
        ctx.rotate(-1.15)
        ctx.translate(-sc["sx"], -sy)
    d.stickman(ctx, sc["sx"], sy, 1.2, pose, mood, t=t, col=col)
    ctx.restore()
    if sc["key"] in ("rip", "shark", "car", "croc"):  # l'eau passe devant
        d.p_wave(ctx, 540, 1180, 340, t=t)


def choice(ctx, y, letter, label, col, state, pulse=0.0):
    """state: None (choix), True (bonne réponse), False (mauvaise)."""
    x0, w, h = 70, W - 140, 130
    if state is True:
        col = (0.2, 0.75, 0.35)
    elif state is False:
        col = tuple(0.45 + c * 0.2 for c in col)
    sc = 1 + 0.03 * pulse
    ctx.save()
    ctx.translate(W / 2, y + h / 2)
    ctx.scale(sc, sc)
    ctx.translate(-W / 2, -(y + h / 2))
    rounded(ctx, x0, y + 8, w, h, 36)
    ctx.set_source_rgba(0, 0, 0, 0.35)
    ctx.fill()
    rounded(ctx, x0, y, w, h, 36)
    ctx.set_source_rgb(*col)
    ctx.fill_preserve()
    ctx.set_source_rgb(0.08, 0.08, 0.1)
    ctx.set_line_width(6)
    ctx.stroke()
    ctx.new_path()
    ctx.arc(x0 + 75, y + h / 2, 44, 0, 2 * math.pi)
    ctx.set_source_rgb(1, 1, 1)
    ctx.fill()
    text(ctx, letter, x0 + 75, y + h / 2 + 20, 58, (0.1, 0.1, 0.12))
    size = 52 if len(label) <= 18 else 44
    text(ctx, label, x0 + w / 2 + 50, y + h / 2 + 17, size, (1, 1, 1), outline=6)
    if state is True:
        d.p_check(ctx, x0 + w - 60, y + h / 2, 40)
    elif state is False:
        d.p_cross(ctx, x0 + w - 60, y + h / 2, 34)
    ctx.restore()


def make(episode: int, out: Path, bg=None) -> dict:
    items = pick(episode)
    tmp = out.with_suffix(".video.mp4")
    enc = Encoder(tmp)
    ctx = enc.ctx
    ev = []
    for qi, sc in enumerate(items):
        ev.append((enc.t, "whoosh"))
        a_lab, b_lab = (sc["right"], sc["wrong"]) if sc["right_is_a"] else (sc["wrong"], sc["right"])
        n_show, n_guess, n_rev = int(SHOW_S * FPS), int(GUESS_S * FPS), int(REVEAL_S * FPS)
        if qi == 0:
            n_show = int(0.6 * FPS)
        for f in range(n_show + n_guess + n_rev):
            t = enc.t
            lt = f / FPS
            g = f - n_show
            r = f - n_show - n_guess
            ru = ease(r / 8) if r >= 0 else 0.0
            draw_scene(ctx, sc, t, lt, ru)
            # bandeau
            rounded(ctx, 60, 90, W - 120, 120, 30)
            ctx.set_source_rgb(0.08, 0.08, 0.1)
            ctx.fill()
            text(ctx, "WOULD YOU SURVIVE?", W / 2, 172, 66, (1, 0.85, 0.2))
            for k in range(PER):
                x = W / 2 + (k - 2) * 70
                ctx.new_path()
                ctx.arc(x, 260, 16, 0, 2 * math.pi)
                ctx.set_source_rgb(*((0.2, 0.75, 0.35) if k < qi or (k == qi and r >= 0) else
                                     ((1, 1, 1) if k == qi else (0.6, 0.6, 0.6))))
                ctx.fill_preserve()
                ctx.set_source_rgb(0.08, 0.08, 0.1)
                ctx.set_line_width(4)
                ctx.stroke()
            s = 0.6 + 0.4 * ease(lt / 0.25)
            dark = sum(sc["bg"]) < 1.5
            for li, l in enumerate(sc["cap"]):
                text(ctx, l, W / 2, 390 + li * 92, 80 * s, (1, 1, 1), outline=12)
            # choix
            ca = None if r < 0 else sc["right_is_a"]
            cb = None if r < 0 else (not sc["right_is_a"])
            pulse = math.sin(t * 8) if 0 <= g < n_guess else 0
            if g >= 0 or qi == 0:
                choice(ctx, 1300, "A", a_lab, A_COL, ca, pulse)
                choice(ctx, 1460, "B", b_lab, B_COL, cb, -pulse)
            if 0 <= g < n_guess:
                left = GUESS_S - g / FPS
                if g % FPS == 0:
                    ev.append((enc.t, "tick"))
                timer_ring(ctx, W / 2, 1715, 72, left / GUESS_S, str(max(1, math.ceil(left))))
                if qi == 0:
                    text(ctx, "Comment A or B!", W / 2, 1850, 50, (1, 1, 1), outline=7)
            if r == 0:
                ev.append((enc.t, "ding"))
            if r >= 0:
                words, lines, cur = sc["why"].split(), [], ""
                for wd in words:
                    if len(cur) + len(wd) > 30 and cur:
                        lines.append(cur)
                        cur = wd
                    else:
                        cur = (cur + " " + wd).strip()
                lines.append(cur)
                for li, l in enumerate(lines[:2]):
                    text(ctx, l, W / 2, 1690 + li * 64, 50 * (0.6 + 0.4 * ru), (1, 1, 1), outline=8)
            enc.push()
    ev.append((enc.t, "win"))
    last = items[-1]
    for f in range(int(3.2 * FPS)):
        ctx.set_source_rgb(0.08, 0.08, 0.1)
        ctx.paint()
        s = ease(f / 10)
        text(ctx, "HOW MANY", W / 2, 640, 130 * (0.6 + 0.4 * s), (1, 1, 1), outline=12)
        text(ctx, "DID YOU SURVIVE?", W / 2, 780, 104 * (0.6 + 0.4 * s), (1, 0.85, 0.2), outline=12)
        d.stickman(ctx, W / 2, 1380, 1.0, "cheer", "happy", t=enc.t, col=(1, 1, 1))
        text(ctx, "Comment your score: 0 to 5", W / 2, 1600, 60, (1, 1, 1), outline=8)
        enc.push()
    enc.close()
    finish(tmp, ev, out)
    return {"scenarios": [s["key"] for s in items], "seed": episode}


def metadata(info: dict, episode: int, used_titles: set[str]) -> tuple[str, str, list[str]]:
    titles = ["Would You Survive? 99% Fail #3 😱", "Would You Survive These 5 Situations?",
              "Only 1% Survive All 5 😬", "Pick The Right One To Survive...", "Would You Survive? (Be Honest)",
              "Choose Wisely... Or Don't Survive 😱"]
    rng = random.Random(episode)
    rng.shuffle(titles)
    title = next((t for t in titles if t not in used_titles), f"{titles[0]} | Ep. {episode}")
    desc = ("5 dangerous situations, A or B, 3 seconds each. How many did you survive? Comment your score! 👇\n\n"
            "#shorts #wouldyousurvive #survival #quiz #choosewisely")
    tags = ["would you survive", "survival", "survival tips", "quiz", "choose wisely", "shorts"]
    return title[:100], desc, tags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--out", type=Path, default=Path("out/survive.mp4"))
    a = ap.parse_args()
    print(make(a.episode, a.out))


if __name__ == "__main__":
    main()
