"""RuleBall concept 3 (test 11-13/12) — histoires en SMS (fausse conversation), sans voix.

Écran façon messagerie en mode sombre : bulles qui arrivent une par une, « … » quand l'autre écrit, sons
de notification calculés, chute à la fin + « WHAT WOULD YOU REPLY? ». Histoires originales écrites ici.
"""

from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

from simu.balle_chrono import H, W, text
from simu.quiz_common import FPS, Encoder, ease, finish, rounded

ME, THEM = "me", "them"
BLUE, GREY, BG = (0.04, 0.52, 1.0), (0.17, 0.17, 0.18), (0, 0, 0)
FONT_SIZE, LINE_H, MAXC = 62, 76, 19


def M(*pairs):
    return [(ME if who == "m" else THEM, txt) for who, txt in pairs]


STORIES = [
    dict(key="wrongnumber", contact="Unknown", mood="creepy", titles=[
        "Wrong Number... Or Is It? 😳", "He Texted The Wrong Number (Wait For It)", "Never Reply To This Text 😨"],
         msgs=M(("t", "Hey it's Mike. Is the money ready?"), ("m", "Wrong number bro"),
                ("t", "Stop playing Jake. 500 by tonight."), ("m", "I'm not Jake lol"),
                ("t", "Then why is Jake's phone at YOUR address?"), ("m", "what are you talking about"),
                ("t", "Blue door. Red car. Kitchen light on."), ("m", "how do you know that"),
                ("t", "Look outside."), ("m", "there's nobody out there"), ("t", "Wrong window."))),
    dict(key="boss", contact="Boss", mood="revenge", titles=[
        "Boss Tried To Make Me Skip My Sister's Wedding 😤", "My Boss Messed With The Wrong Employee",
        "He Thought He Could Fire Me... 😂"],
         msgs=M(("t", "I need you in on Saturday."), ("m", "Sorry, I have plans"), ("t", "Cancel them."),
                ("m", "It's my sister's wedding"), ("t", "Is a wedding more important than your job?"),
                ("m", "Yes."), ("t", "Then don't bother coming in Monday."),
                ("m", "Ok. By the way, check your email"), ("t", "Why?"),
                ("m", "I sent HR every message you sent me this year"), ("t", "..."), ("t", "Let's talk Monday."),
                ("m", "Can't. I'll be at a wedding :)"))),
    dict(key="brother", contact="Mom", mood="creepy", titles=[
        "Mom Asked Who Picked Up My Little Brother... 😨", "This Text From My Mom Still Scares Me",
        "Who Picked Up My Brother? (Wait For It)"],
         msgs=M(("t", "Why did you leave school at 10am??"), ("m", "I didn't, I'm in class"),
                ("t", "The school just called. They said you signed out."), ("m", "Mom I'm literally in math right now"),
                ("t", "Then who picked up your little brother?"), ("m", "what"),
                ("t", "They said his older brother took him home."), ("m", "I'm calling the school"),
                ("t", "Wait. He's home now. He says you're acting weird."), ("m", "MOM. I'M STILL IN CLASS."))),
    dict(key="car", contact="Emma", mood="funny", titles=[
        "I Let My Best Friend Borrow My Car... 💀", "Never Lend Your Car To Your Best Friend 😂",
        "Where Is My Car, Emma?? 😭"],
         msgs=M(("t", "can I borrow your car tonight?"), ("m", "for what?"),
                ("t", "quick drive, back by 11 I promise"), ("m", "fine. keys are under the mat"),
                ("m", "it's 2am. where is my car"), ("t", "ok so about that"), ("m", "EMMA"),
                ("t", "it's not crashed!!"), ("m", "then where is it"), ("t", "...in a different country"),
                ("m", "HOW"), ("t", "long story. do you have your passport?"))),
    dict(key="babysit", contact="Mrs. Parker", mood="creepy", titles=[
        "Babysitting Text That Made Me Run 😱", "The Parents Asked About Their Other Kid...",
        "Worst Babysitting Night Ever 😨"],
         msgs=M(("t", "How are the kids?"), ("m", "Both asleep! All good"), ("t", "Both??"),
                ("m", "Max and the little girl"), ("t", "We only have Max."), ("m", "very funny"),
                ("t", "I'm not joking. What does she look like?"), ("m", "pink pajamas. she said her name is Lily"),
                ("t", "Get Max and leave the house."), ("t", "Now."), ("m", "she's standing at the top of the stairs"))),
    dict(key="lottery", contact="Dad", mood="funny", titles=[
        "My Dad Won The Lottery 😂", "Dad Won $2 Million... Then This Happened",
        "Never Forget To Pay Your Dad Back 💀"],
         msgs=M(("t", "I won the lottery"), ("m", "lol sure"), ("t", "2 million dollars. I'm serious."),
                ("m", "dad stop"), ("t", "Check the news. 'Local man wins 2 million'"), ("m", "OMG DAD"),
                ("t", "I'm buying you a car"), ("m", "I LOVE YOU SO MUCH"),
                ("t", "Do you remember the $50 you never paid back in 2019?"), ("m", "...yes"),
                ("t", "Enjoy the bus."))),
    dict(key="teacher", contact="Mr. Davis (teacher)", mood="creepy", titles=[
        "My Son's Teacher Sent Me This Text... 😨", "He Wrote About A Secret Room In Our House",
        "The Teacher Told Me Not To Look Alone 😱"],
         msgs=M(("t", "Hi, this is Mr. Davis, Leo's teacher."), ("m", "Hi! Is everything ok?"),
                ("t", "Leo wrote an essay about the man in your basement."), ("m", "we don't have a basement"),
                ("t", "He drew a map. The door is under your kitchen."), ("m", "that's just a rug"),
                ("t", "He says the man moves the rug back every morning."), ("m", "I'm checking right now"),
                ("t", "Please don't go alone."), ("m", "the rug is already moved"))),
    dict(key="pizza", contact="Pizza Driver", mood="creepy", titles=[
        "The Pizza Guy Sent Me This... 🍕😨", "I Never Ordered This Pizza", "Check Your Closet. Now. 😱"],
         msgs=M(("t", "I'm outside with your pizza"), ("m", "I didn't order pizza?"),
                ("t", "Name on the order is 'the guy in the closet'"), ("m", "very funny"),
                ("t", "It was paid with YOUR card."), ("m", "ok this isn't funny anymore"),
                ("t", "I'm leaving it at the door. Please check your closet."), ("m", "I live alone"),
                ("m", "the closet door was closed when I left"), ("m", "it's open now"))),
]


def wrap(s: str) -> list[str]:
    lines, cur = [], ""
    for w in s.split():
        if len(cur) + len(w) + 1 > MAXC and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur]


def layout(ctx, msgs):
    ctx.select_font_face("Inter", 0, 0)
    ctx.set_font_size(FONT_SIZE)
    out, y = [], 0
    prev = None
    for who, txt in msgs:
        lines = wrap(txt)
        w = max(ctx.text_extents(l).x_advance for l in lines) + 70
        h = len(lines) * LINE_H + 40
        y += 14 if who == prev else 34
        out.append(dict(who=who, lines=lines, w=w, h=h, y=y))
        y += h
        prev = who
    return out


def bubble(ctx, b, y, s=1.0, alpha=1.0):
    x = W - 50 - b["w"] if b["who"] == ME else 50
    col = BLUE if b["who"] == ME else GREY
    ctx.save()
    ax = x + b["w"] if b["who"] == ME else x
    ctx.translate(ax, y + b["h"])
    ctx.scale(s, s)
    ctx.translate(-ax, -(y + b["h"]))
    rounded(ctx, x, y, b["w"], b["h"], 40)
    ctx.set_source_rgba(*col, alpha)
    ctx.fill()
    for i, l in enumerate(b["lines"]):
        ctx.select_font_face("Inter", 0, 0)
        ctx.set_font_size(FONT_SIZE)
        ctx.move_to(x + 35, y + 20 + (i + 1) * LINE_H - 16)
        ctx.set_source_rgba(1, 1, 1, alpha)
        ctx.show_text(l)
    ctx.restore()


def typing(ctx, y, t):
    rounded(ctx, 50, y, 170, 90, 45)
    ctx.set_source_rgb(*GREY)
    ctx.fill()
    for k in range(3):
        a = 0.4 + 0.6 * max(0, math.sin(t * 7 - k * 0.8))
        ctx.new_path()
        ctx.arc(95 + k * 40, y + 45, 11, 0, 2 * math.pi)
        ctx.set_source_rgba(0.75, 0.75, 0.78, a)
        ctx.fill()


def header(ctx, contact):
    ctx.rectangle(0, 0, W, 330)
    ctx.set_source_rgb(0.09, 0.09, 0.1)
    ctx.fill()
    ctx.new_path()
    ctx.arc(W / 2, 150, 70, 0, 2 * math.pi)
    ctx.set_source_rgb(0.45, 0.47, 0.52)
    ctx.fill()
    ini = "".join(w[0] for w in contact.replace("(", "").split()[:2]).upper() if contact != "Unknown" else "?"
    text(ctx, ini, W / 2, 175, 64, (1, 1, 1))
    text(ctx, contact, W / 2, 285, 44, (1, 1, 1), weight=False)
    text(ctx, "<", 70, 170, 80, BLUE, weight=False)


def make(episode: int, out: Path, bg=None) -> dict:
    story = STORIES[(episode - 1) % len(STORIES)]
    tmp = out.with_suffix(".video.mp4")
    enc = Encoder(tmp)
    ctx = enc.ctx
    bubbles = layout(ctx, story["msgs"])
    # minutage : (début saisie, apparition) par bulle
    times, t = [], 0.5
    for i, b in enumerate(bubbles):
        chars = sum(len(l) for l in b["lines"])
        typ = 0.0 if b["who"] == ME else 0.8
        if i == 0:
            typ = 0.4 if b["who"] == THEM else 0.0
        times.append((t, t + typ))
        t += typ + min(2.6, 0.75 + chars * 0.045) + (1.6 if i == len(bubbles) - 1 else 0)
    end = t + 3.2
    ev = []
    top, bottom = 360, 1700
    scroll = 0.0
    for b, (ts, ta) in zip(bubbles, times):
        ev.append((ta, "pop_me" if b["who"] == ME else "pop_them"))
    n = int(end * FPS)
    for f in range(n):
        t = f / FPS
        ctx.set_source_rgb(*BG)
        ctx.paint()
        shown = [i for i, (_, ta) in enumerate(times) if t >= ta]
        typing_i = next((i for i, (ts, ta) in enumerate(times) if ts <= t < ta), None)
        last_bottom = 0
        if shown:
            lb = bubbles[shown[-1]]
            last_bottom = lb["y"] + lb["h"]
        if typing_i is not None:
            last_bottom = bubbles[typing_i]["y"] + 90
        target = max(0.0, last_bottom - (bottom - top))
        scroll += (target - scroll) * 0.25
        for i in shown:
            b = bubbles[i]
            s = 0.6 + 0.4 * ease((t - times[i][1]) / 0.18)
            y = top + b["y"] - scroll
            if y + b["h"] > 330:
                bubble(ctx, b, y, s)
        if typing_i is not None:
            typing(ctx, top + bubbles[typing_i]["y"] - scroll, t)
        header(ctx, story["contact"])
        # barre de saisie
        rounded(ctx, 40, 1790, W - 80, 90, 45)
        ctx.set_source_rgb(0.12, 0.12, 0.13)
        ctx.fill()
        text(ctx, "Message", 90, 1850, 40, (0.45, 0.45, 0.48), align="left", weight=False)
        if t < 2.6:
            a = min(1, (2.6 - t) / 0.4)
            rounded(ctx, 140, 1630, W - 280, 120, 60)
            ctx.set_source_rgba(1, 0.85, 0.2, a)
            ctx.fill()
            text(ctx, "WAIT FOR THE END...", W / 2, 1712, 60, (0.08, 0.08, 0.1), alpha=a)
        if t > end - 3.2:
            u = ease((t - (end - 3.2)) / 0.4)
            rounded(ctx, 60, 30, W - 120, 280, 50)
            ctx.set_source_rgba(1, 0.85, 0.2, u)
            ctx.fill()
            q = "WHAT WOULD YOU DO?" if story["mood"] == "creepy" else "WHAT WOULD YOU REPLY?"
            text(ctx, q, W / 2, 150, 72 * (0.6 + 0.4 * u), (0.08, 0.08, 0.1), alpha=u)
            text(ctx, "Comment below!", W / 2, 250, 58, (0.08, 0.08, 0.1), weight=False, alpha=u)
        enc.push()
    enc.close()
    ev.append((end - 3.2, "win" if story["mood"] != "creepy" else "wrong"))
    finish_sms(tmp, ev, out, end, story["mood"])
    return {"story": story["key"], "seed": episode}


def finish_sms(tmp, ev, out, total, mood):
    """Sons de messagerie + nappe discrète (grave si histoire qui fait peur)."""
    import wave

    import numpy as np

    from simu.balle_chrono import SR
    buf = np.zeros(int(SR * (total + 0.5)))

    def add(sig, t0):
        i = int(t0 * SR)
        j = min(len(buf), i + len(sig))
        if 0 <= i < len(buf):
            buf[i:j] += sig[: j - i]

    def blip(f1, f2, dur=0.12, amp=0.35):
        tt = np.arange(int(SR * dur)) / SR
        f = np.linspace(f1, f2, len(tt))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 25) * amp

    for t0, kind in ev:
        if kind == "pop_me":
            add(blip(900, 1500), t0)
        elif kind == "pop_them":
            add(blip(1400, 1000, 0.18) + 0.5 * np.pad(blip(1900, 1900, 0.15), (int(SR * 0.07), 0))[:int(SR * 0.18)],
                t0)
        elif kind == "win":
            tt = np.arange(int(SR * 1.5)) / SR
            add(sum(np.sin(2 * np.pi * fq * tt) for fq in (523.25, 659.25, 783.99)) * np.exp(-tt * 2) * 0.15, t0)
        elif kind == "wrong":
            tt = np.arange(int(SR * 2.5)) / SR
            add((np.sin(2 * np.pi * 55 * tt) + 0.6 * np.sin(2 * np.pi * 58.3 * tt)) * np.exp(-tt * 0.9) * 0.45, t0)
    # nappe
    tt = np.arange(len(buf)) / SR
    if mood == "creepy":
        pad = (np.sin(2 * np.pi * 110 * tt) + np.sin(2 * np.pi * 116.5 * tt) + 0.5 * np.sin(2 * np.pi * 164.8 * tt))
        pad *= 0.035 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * tt))
        beat = 60 / 70
        k = 0
        while k * beat < total:  # battement de cœur
            for off, a in ((0, 0.5), (0.18, 0.35)):
                t2 = np.arange(int(SR * 0.15)) / SR
                add(np.sin(2 * np.pi * 50 * t2) * np.exp(-t2 * 30) * a, k * beat + off)
            k += 1
    else:
        pad = np.zeros_like(tt)
        beat = 60 / 108
        k = 0
        while k * beat < total:
            t2 = np.arange(int(SR * 0.3)) / SR
            fq = [196, 196, 220, 174.6][(k // 4) % 4]
            add(np.sin(2 * np.pi * fq * t2) * np.exp(-t2 * 9) * 0.12, k * beat)
            t3 = np.arange(int(SR * 0.04)) / SR
            add(np.random.default_rng(k).uniform(-1, 1, len(t3)) * np.exp(-t3 * 90) * 0.04, k * beat + beat / 2)
            k += 1
    buf += pad
    buf /= max(1.0, np.abs(buf).max() / 0.9)
    wav = out.with_suffix(".wav")
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((buf * 32767).astype(np.int16).tobytes())
    import subprocess
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(tmp), "-i", str(wav), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5", "-shortest", str(out)], check=True)
    tmp.unlink(missing_ok=True)
    wav.unlink(missing_ok=True)


def metadata(info: dict, episode: int, used_titles: set[str]) -> tuple[str, str, list[str]]:
    story = next(s for s in STORIES if s["key"] == info["story"])
    titles = list(story["titles"])
    random.Random(episode).shuffle(titles)
    title = next((t for t in titles if t not in used_titles), f"{titles[0]} | Part {episode}")
    desc = ("Wait for the end... What would you reply? Comment below! 👇\n\n"
            "#shorts #textstory #textmessages #storytime #plottwist")
    tags = ["text story", "text messages", "fake texts", "story time", "plot twist", "shorts"]
    return title[:100], desc, tags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--out", type=Path, default=Path("out/sms.mp4"))
    a = ap.parse_args()
    print(make(a.episode, a.out))


if __name__ == "__main__":
    main()
