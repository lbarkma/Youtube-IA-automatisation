"""RuleBall concept 1 (test 11-13/12) — bonhomme bâton qui explique (« What happens if… », « Every layer of… »).

Style Paint : fond crème, bonhomme bâton au feutre, objets dessinés, gros titre d'étape en haut, sous-titres
karaoké en bas. Voix gratuite edge-tts (simu.tts), petit fond rythmé + bruitages calculés.
Scripts écrits à la main ci-dessous (faits vérifiés), un par épisode, dans l'ordre.
"""

from __future__ import annotations

import argparse
import math
import random
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

from simu import doodle as d
from simu.balle_chrono import SR, H, W, text
from simu.quiz_common import FPS, Encoder, build_audio, ease, rounded

CREAM = (1, 0.98, 0.93)
SLOTS = {"L": (200, 1060), "R": (880, 1060), "TL": (210, 760), "TR": (870, 760), "TOP": (540, 660),
         "C": (540, 1000), "LL": (200, 1300), "RR": (880, 1300)}


def B(cap, say, pose="stand", mood="neutral", props=(), counter=None, bg=None, fx=None):
    return dict(cap=cap, say=say, pose=pose, mood=mood, props=list(props), counter=counter, bg=bg, fx=fx)


SCRIPTS = [
    dict(key="sleep", top="NO SLEEP FOR 11 DAYS", titles=[
        "What Happens If You Don't Sleep For 11 Days 😵", "Day 4 Without Sleep Is Terrifying",
        "This Is Your Brain After 11 Days Without Sleep"], beats=[
        B("HOUR 0", "This is what happens to your body if you stop sleeping for eleven days.", "wave", "happy",
          [("clock", "TR", 95)]),
        B("DAY 1", "After one night without sleep, your brain works like it's slightly drunk. You're slow and cranky.",
          "tired", "tired", [("coffee", "L", 85), ("brain", "TR", 85)]),
        B("DAY 2", "On day two, your memory starts failing. You forget words in the middle of a sentence.",
          "think", "neutral", [("question", "TR", 80), ("brain", "L", 80)]),
        B("DAY 3", "By day three, your brain starts taking micro sleeps. You black out for a few seconds without even noticing.",
          "tired", "tired", [("zzz", "TR", 110)]),
        B("DAY 4", "Day four. You start seeing things that aren't there. Shapes move. Walls breathe.",
          "shock", "shock", [("ufo", "TL", 100), ("exclaim", "TR", 70)], fx="shake"),
        B("DAY 6", "Your body temperature drops, your hands shake, and you can barely focus on anything.",
          "tired", "sad", [("snow", "TL", 70), ("sweat", "TR", 70)]),
        B("DAY 11", "In 1964, a seventeen year old student named Randy Gardner stayed awake for 264 hours. That's eleven days.",
          "shock", "shock", [("clock", "TR", 95)], counter="264 HOURS"),
        B("THE END", "Then he slept for fourteen hours, and woke up mostly fine. But please, don't try this.",
          "lie", "happy", [("bed", "C", 230), ("zzz", "TL", 110)]),
    ]),
    dict(key="blackhole", top="FALLING INTO A BLACK HOLE", titles=[
        "What Happens If You Fall Into A Black Hole 🕳️", "This Is What A Black Hole Does To Your Body",
        "Falling Into A Black Hole, Explained"], beats=[
        B("YOU", "Let's say you fall into a black hole. Here's exactly what happens.", "wave", "happy",
          [("blackhole", "TR", 90)], bg=(0.85, 0.85, 1)),
        B("FAR AWAY", "From far away, nothing feels strange. You're just floating towards it.", "swim", "neutral",
          [("blackhole", "TR", 110)], bg=(0.75, 0.75, 0.95)),
        B("CLOSER", "But as you get closer, gravity pulls your feet way harder than your head.", "fall", "shock",
          [("blackhole", "TR", 130), ("arrow_down", "L", 90)], bg=(0.6, 0.6, 0.85)),
        B("SPAGHETTI", "Your body gets stretched like a noodle. Scientists literally call this spaghettification.",
          "fall", "shock", [("blackhole", "TR", 150), ("exclaim", "L", 80)], bg=(0.5, 0.5, 0.78), fx="stretch"),
        B("TIME SLOWS", "And for your friend watching from far away, you seem to move slower, and slower.",
          "stand", "neutral", [("clock", "TR", 95)], bg=(0.85, 0.85, 1)),
        B("FROZEN", "Until you look frozen at the edge. Forever.", "stand", "shock", [("clock", "TR", 95)],
          bg=(0.85, 0.85, 1), fx="freeze"),
        B("INSIDE?", "What's inside? Nobody knows. Not even the smartest scientists on Earth.", "think", "neutral",
          [("question", "TR", 90), ("blackhole", "L", 80)], bg=(0.75, 0.75, 0.95)),
        B("WOULD YOU?", "Would you jump in to find out? Comment yes or no.", "point", "happy", [("blackhole", "R", 100)]),
    ]),
    dict(key="ocean", top="EVERY OCEAN LAYER", titles=[
        "Every Layer Of The Ocean Explained 🌊", "How Deep Can You Go? Every Ocean Zone Explained",
        "The Ocean Gets Scarier The Deeper You Go"], beats=[
        B("0 m", "This is every layer of the ocean, explained. Let's dive.", "wave", "happy", [("wave", "TOP", 150)],
          bg=(0.75, 0.9, 1)),
        B("SUNLIGHT ZONE", "The sunlight zone. Light reaches here, so ninety percent of ocean life lives in this layer.",
          "swim", "happy", [("fish", "L", 70), ("sun", "TR", 70)], counter="0 - 200 m", bg=(0.45, 0.75, 1)),
        B("TWILIGHT ZONE", "The twilight zone. It's almost dark, and many animals here make their own light.",
          "swim", "neutral", [("fish", "TR", 60)], counter="200 - 1,000 m", bg=(0.25, 0.45, 0.8)),
        B("MIDNIGHT ZONE", "The midnight zone. Total darkness. This is where the anglerfish hunts.", "swim", "shock",
          [("anglerfish", "TR", 110)], counter="1,000 - 4,000 m", bg=(0.1, 0.2, 0.45), fx="shake"),
        B("THE ABYSS", "The abyss. The water is almost freezing, and the pressure is like an elephant standing on your thumb.",
          "swim", "sad", [("thermo_cold", "TL", 80)], counter="4,000 - 6,000 m", bg=(0.06, 0.1, 0.3)),
        B("HADAL ZONE", "The hadal zone. The deepest trenches on Earth.", "swim", "shock", [("sub", "TR", 95)],
          counter="6,000 - 11,000 m", bg=(0.03, 0.05, 0.18)),
        B("MARIANA TRENCH", "The bottom of the Mariana Trench is almost eleven kilometers down. If you dropped Mount Everest in there, its peak would still be underwater.",
          "shock", "shock", [("mountain", "TL", 110)], counter="10,935 m", bg=(0.02, 0.03, 0.1)),
        B("YOUR TURN", "Which zone would you visit? Comment below.", "point", "happy", [("sub", "R", 95)],
          bg=(0.75, 0.9, 1)),
    ]),
    dict(key="space", top="SPACE WITHOUT A SUIT", titles=[
        "What Happens To Your Body In Space Without A Suit 🚀", "You Have 15 Seconds In Space Without A Suit",
        "Space Without A Suit, Explained Second By Second"], beats=[
        B("0 SEC", "You just got thrown out of a spaceship, with no space suit. Here's what happens.", "fall", "shock",
          [("rocket", "TR", 100)], bg=(0.12, 0.12, 0.25)),
        B("DON'T!", "First, do not hold your breath. The air in your lungs would expand and tear them.", "shock", "shock",
          [("exclaim", "TR", 80)], bg=(0.12, 0.12, 0.25), fx="shake"),
        B("5 SEC", "The water on your tongue and in your eyes starts to boil, even though space is freezing.", "fall",
          "shock", [("sweat", "TR", 80), ("snow", "TL", 60)], bg=(0.12, 0.12, 0.25)),
        B("10 SEC", "Your skin swells up. But no, you don't explode like in the movies.", "shock", "shock",
          [("cross", "TR", 70)], bg=(0.12, 0.12, 0.25)),
        B("15 SEC", "After about fifteen seconds, there's no oxygen left in your blood. You pass out.", "fall", "tired",
          [("zzz", "TR", 100)], bg=(0.1, 0.1, 0.2)),
        B("90 SEC", "If someone pulls you back inside within about ninety seconds, you could actually survive.", "lie",
          "tired", [("rocket", "TR", 100), ("clock", "TL", 70)], bg=(0.1, 0.1, 0.2)),
        B("2 MIN", "After two minutes, it's too late.", "lie", "dead", [("skull", "TR", 80)], bg=(0.06, 0.06, 0.14)),
        B("STILL GOING?", "Would you still go to space? Comment below.", "point", "happy", [("planet", "R", 90)],
          bg=(0.85, 0.85, 1)),
    ]),
    dict(key="dig", top="DIGGING THROUGH EARTH", titles=[
        "What If You Dug A Hole Through The Earth? 🌍", "Every Layer Of The Earth Explained",
        "How Deep Can Humans Actually Dig?"], beats=[
        B("0 km", "What if you dug a hole straight through the Earth? Let's go.", "wave", "happy", [("hole", "L", 110),
          ("drill", "TR", 80)], bg=(0.85, 0.95, 1)),
        B("12 km", "The deepest hole humans ever dug, the Kola Superdeep Borehole, stopped at just twelve kilometers.",
          "think", "neutral", [("drill", "TR", 90)], counter="DEEPEST HOLE EVER", bg=(0.75, 0.6, 0.45)),
        B("THE MANTLE", "Below the crust is the mantle. Hot rock that slowly flows, like super thick honey.", "tired",
          "sad", [("thermo", "TL", 80), ("sweat", "TR", 70)], counter="35 - 2,900 km", bg=(0.9, 0.45, 0.25)),
        B("OUTER CORE", "Then the outer core. An ocean of liquid iron. It creates the magnetic field that protects us.",
          "shock", "shock", [("fire", "TR", 80)], counter="2,900 - 5,150 km", bg=(1, 0.6, 0.15)),
        B("INNER CORE", "The inner core is a solid ball of iron, over five thousand degrees Celsius. About as hot as the surface of the Sun.",
          "shock", "shock", [("sun", "TR", 75)], counter="5,150 - 6,371 km", bg=(1, 0.85, 0.3), fx="shake"),
        B("JUMP IN", "And if you jumped into a hole through the whole planet, you would fall for about forty two minutes to reach the other side.",
          "fall", "happy", [("clock", "TR", 90)], counter="42 MINUTES", bg=(0.85, 0.95, 1)),
        B("WHERE?", "Where would you end up? Comment your country.", "point", "happy", [("planet", "R", 95)],
          bg=(0.85, 0.95, 1)),
    ]),
    dict(key="water", top="NO WATER FOR 3 DAYS", titles=[
        "What Happens If You Stop Drinking Water 💧", "Your Body After 3 Days Without Water",
        "This Is Why You Need Water, Explained"], beats=[
        B("HOUR 0", "This is what happens if you stop drinking water completely.", "wave", "happy", [("water", "TR", 75)]),
        B("HOUR 6", "After just a few hours, your mouth dries out and your brain starts begging for water.", "think",
          "neutral", [("brain", "TR", 80), ("water", "L", 60)]),
        B("DAY 1", "After one day, you get a headache and feel exhausted, because your blood gets thicker.", "tired",
          "tired", [("heart", "TR", 70), ("sweat", "TL", 60)]),
        B("DAY 2", "On day two, you barely sweat anymore, and your body starts overheating.", "tired", "sad",
          [("thermo", "TR", 85), ("sun", "TL", 60)], bg=(1, 0.92, 0.8)),
        B("DAY 3", "By day three, your kidneys start shutting down and your heart is working overtime.", "tired", "sad",
          [("heart", "TR", 75)], bg=(1, 0.85, 0.75), fx="shake"),
        B("RULE OF 3", "That's why survival experts say you can only last about three days without water.", "shock",
          "shock", [("clock", "TR", 85)], counter="~3 DAYS"),
        B("NOW", "So go drink a glass of water right now. Seriously.", "point", "happy", [("water", "R", 80)]),
    ]),
    dict(key="sky", top="EVERY LAYER OF THE SKY", titles=[
        "Every Layer Of The Sky Explained ☁️", "How High Does The Sky Go?",
        "Every Layer Of The Atmosphere, Explained"], beats=[
        B("0 km", "This is every layer of the sky, explained. Let's fly up.", "wave", "happy", [("rocket", "TR", 90)],
          bg=(0.8, 0.92, 1)),
        B("TROPOSPHERE", "The troposphere. All the weather happens here, and planes fly near the top.", "stand",
          "happy", [("plane", "TL", 95), ("sun", "TR", 60)], counter="0 - 12 km", bg=(0.6, 0.82, 1)),
        B("STRATOSPHERE", "The stratosphere. The ozone layer here blocks the Sun's dangerous rays. Felix Baumgartner skydived from thirty nine kilometers up.",
          "fall", "happy", [("sun", "TR", 60)], counter="12 - 50 km", bg=(0.4, 0.6, 0.95)),
        B("MESOSPHERE", "The mesosphere. Most meteors burn up here, as shooting stars.", "shock", "shock",
          [("meteor", "TR", 80)], counter="50 - 85 km", bg=(0.25, 0.35, 0.75), fx="shake"),
        B("THERMOSPHERE", "The thermosphere. The northern lights happen here, and the space station orbits at about four hundred kilometers.",
          "swim", "happy", [("station", "TR", 80)], counter="85 - 600 km", bg=(0.15, 0.2, 0.5)),
        B("EXOSPHERE", "The exosphere. The air is so thin, it slowly fades into space.", "swim", "neutral",
          [("planet", "TL", 80)], counter="600 - 10,000 km", bg=(0.07, 0.08, 0.2)),
        B("YOUR TURN", "Which layer would you visit? Comment below.", "point", "happy", [("rocket", "R", 90)],
          bg=(0.8, 0.92, 1)),
    ]),
]


def _lum(c):
    return 0.3 * c[0] + 0.55 * c[1] + 0.15 * c[2]


def draw_prop(ctx, name, x, y, r, t):
    if name == "thermo_cold":
        d.p_thermo(ctx, x, y, r, hot=False)
    else:
        d.prop(ctx, name, x, y, r, t)


def wrap_words(words, maxc=18):
    """Regroupe les mots en morceaux de sous-titre (≤ maxc caractères)."""
    chunks, cur = [], []
    for w in words:
        if cur and (sum(len(x[2]) + 1 for x in cur) + len(w[2]) > maxc or cur[-1][2][-1:] in ".!?,"):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    return chunks


def render(script: dict, out: Path, work: Path) -> dict:
    from simu.tts import synth
    for rate in ("+6%", "+14%", "+22%", "+30%"):  # un Short doit rester sous 59 s
        beats, voice_parts, t0 = [], [], 0.0
        for i, b in enumerate(script["beats"]):
            wav = work / f"v{i}.wav"
            dur, words = synth(b["say"], wav, rate=rate)
            gap = 0.25
            beats.append(dict(b, t0=t0, dur=dur + gap, words=[(t0 + o, dd, w) for o, dd, w in words]))
            voice_parts.append((t0, wav))
            t0 += dur + gap
        total = t0 + 0.4
        if total <= 55:
            break
    tmp = out.with_suffix(".video.mp4")
    enc = Encoder(tmp)
    ctx = enc.ctx
    ev = []
    for b in beats:
        ev.append((b["t0"], "whoosh"))
        for k, _ in enumerate(b["props"]):
            ev.append((b["t0"] + 0.15 + k * 0.18, "pluck" + str(12 + 4 * k)))
    n = int(total * FPS)
    bi = 0
    prev_pose = "stand"
    for f in range(n):
        t = f / FPS
        while bi + 1 < len(beats) and t >= beats[bi + 1]["t0"]:
            prev_pose = beats[bi]["pose"]
            bi += 1
        b = beats[bi]
        lt = t - b["t0"]
        bg = b["bg"] or CREAM
        dark = _lum(bg) < 0.45
        ink = (1, 1, 1) if dark else d.INK
        ctx.set_source_rgb(*bg)
        ctx.paint()
        ctx.save()
        if b["fx"] == "shake" and lt < 0.8:
            ctx.translate(math.sin(lt * 70) * 10 * (1 - lt / 0.8), math.cos(lt * 55) * 8 * (1 - lt / 0.8))
        # bandeau du sujet
        rounded(ctx, 70, 110, W - 140, 120, 30)
        ctx.set_source_rgb(0.1, 0.1, 0.12)
        ctx.fill()
        text(ctx, script["top"], W / 2, 192, 60 if len(script["top"]) <= 22 else 52, (1, 0.85, 0.2))
        # étape
        s = 0.55 + 0.45 * ease(lt / 0.25)
        cap = b["cap"]
        size = 130 if len(cap) <= 8 else (104 if len(cap) <= 12 else 86)
        if dark:
            text(ctx, cap, W / 2, 400, size * s, (1, 0.85, 0.2), outline=14)
        else:
            text(ctx, cap, W / 2, 400, size * s, d.INK)
        if b["counter"]:
            text(ctx, b["counter"], W / 2, 500, 62 * s, (1, 1, 1) if dark else (0.9, 0.2, 0.25),
                 outline=9 if dark else 0)
        # bonhomme
        u = ease(lt / 0.35)
        col = (1, 1, 1) if dark else d.INK
        y = 1380
        if b["pose"] == "fall":
            y = 1330 + math.sin(t * 2.2) * 18
        if b["fx"] == "stretch":
            ctx.save()
            ctx.translate(W / 2, y)
            ctx.scale(1 - 0.25 * ease(lt / 1.5), 1 + 0.45 * ease(lt / 1.5))
            ctx.translate(-W / 2, -y)
        tt = t if b["fx"] != "freeze" or lt < 1.0 else beats[bi]["t0"] + 1.0
        if b["pose"] == "swim":  # nage : corps penché, tête vers la droite
            ctx.save()
            ctx.translate(W / 2, 1150 + math.sin(t * 2) * 15)
            ctx.rotate(-1.15)
            ctx.translate(-W / 2, -1350)
            y = 1350
        lying = b["pose"] == "lie"
        if lying:  # allongé (lit, évanoui) : les objets du fond passent dessous
            for k, (name, slot, r) in enumerate(b["props"]):
                if name == "bed":
                    draw_prop(ctx, "bed", 540, 1330, 330, t)
            d.stickman(ctx, 830, 1150, 1.25, "stand", b["mood"], t=tt, col=col, skin=(1, 1, 1), lie=True)
        else:
            d.stickman(ctx, W / 2, y, 1.45, prev_pose if u < 1 or prev_pose == "lie" else b["pose"], b["mood"],
                       t=tt, pose_b=b["pose"] if u < 1 and prev_pose != "lie" else None, u=u, col=col,
                       skin=(1, 1, 1))
        if b["pose"] == "swim":
            ctx.restore()
        if b["fx"] == "stretch":
            ctx.restore()
        # objets
        for k, (name, slot, r) in enumerate(b["props"]):
            if name == "bed":
                continue
            pu = ease((lt - 0.15 - k * 0.18) / 0.25)
            if pu <= 0:
                continue
            x, yy = SLOTS[slot]
            yy += math.sin(t * 2 + k) * 8
            ctx.save()
            ctx.translate(x, yy)
            ctx.scale(pu, pu)
            draw_prop(ctx, name, 0, 0, r * 1.3, t)
            ctx.restore()
        ctx.restore()
        # sous-titres karaoké
        chunks = wrap_words(b["words"])
        cur = None
        for ch in chunks:
            if ch[0][0] - 0.05 <= t:
                cur = ch
        if cur is None and chunks:
            cur = chunks[0]
        if cur and t <= cur[-1][0] + cur[-1][1] + 0.6:
            line_txt = [w[2].upper() for w in cur]
            full = " ".join(line_txt)
            ctx.select_font_face("Inter", 0, 1)
            ctx.set_font_size(78)
            wid = ctx.text_extents(full).x_advance
            x = W / 2 - wid / 2
            for (st, dd, _), wtxt in zip(cur, line_txt):
                active = st <= t < st + max(dd, 0.12) + 0.08
                text(ctx, wtxt, x, 1640, 78, (1, 0.85, 0.15) if active else (1, 1, 1), align="left", outline=12)
                x += ctx.text_extents(wtxt + " ").x_advance
        enc.push()
    enc.close()
    # son : voix + fond
    bed = work / "bed.wav"
    build_audio(ev, total, bed, bpm=100)
    voice = np.zeros(int(SR * (total + 0.5)))
    for st, wav in voice_parts:
        with wave.open(str(wav)) as wf:
            sig = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(float) / 32767
        i = int(st * SR)
        voice[i:i + len(sig)] += sig[: len(voice) - i]
    vw = work / "voice.wav"
    with wave.open(str(vw), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((np.clip(voice, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(tmp), "-i", str(vw), "-i", str(bed),
                    "-filter_complex", "[2:a]volume=0.28[b];[1:a][b]amix=inputs=2:duration=first:normalize=0,"
                    "loudnorm=I=-14:TP=-1.5[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "160k", "-shortest", str(out)], check=True)
    tmp.unlink(missing_ok=True)
    return {"script": script["key"], "duration": round(total, 1)}


def make(episode: int, out: Path, bg=None) -> dict:
    script = SCRIPTS[(episode - 1) % len(SCRIPTS)]
    with tempfile.TemporaryDirectory() as td:
        info = render(script, out, Path(td))
    return dict(info, seed=episode)


def metadata(info: dict, episode: int, used_titles: set[str]) -> tuple[str, str, list[str]]:
    script = next(s for s in SCRIPTS if s["key"] == info["script"])
    titles = list(script["titles"])
    random.Random(episode).shuffle(titles)
    title = next((t for t in titles if t not in used_titles), f"{titles[0]} | Part {episode}")
    desc = (f"{script['beats'][0]['say']}\n\nComment below! 👇 Follow for more explained in 1 minute.\n\n"
            "#shorts #explained #science #facts #didyouknow")
    tags = ["explained", "what happens if", "science", "facts", "stickman", "education", "shorts"]
    return title[:100], desc, tags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--out", type=Path, default=Path("out/stick.mp4"))
    a = ap.parse_args()
    print(make(a.episode, a.out))


if __name__ == "__main__":
    main()
