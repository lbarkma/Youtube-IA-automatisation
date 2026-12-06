"""Bruitages : banque assets/sfx/<nom>.mp3 si présente, sinon sons synthétisés par ffmpeg (aucun coût).

Les repères (quand jouer quel son) sont déduits des plans du SPEC : actions, effets, objets, chiffres chocs.
"""

from __future__ import annotations

from pathlib import Path

from .config import resolve
from .utils import log, run

# nom : (durée en s, expression aevalsrc en fonction de t)
SYNTH = { # name: (duration, expression)  t=time
 'whoosh': (0.45, "(random(0)*2-1)*sin(PI*t/0.45)^2*0.8"),
 'pop': (0.12, "sin(2*PI*(900-5000*t)*t)*exp(-t*40)"),
 'boing': (0.6, "sin(2*PI*(180+120*t)*t + 6*sin(2*PI*14*t))*exp(-t*4)*0.9"),
 'impact': (0.5, "(sin(2*PI*(90-60*t)*t)*0.9+(random(0)*2-1)*exp(-t*30)*0.6)*exp(-t*7)"),
 'thud': (0.3, "sin(2*PI*(70-40*t)*t)*exp(-t*14)"),
 'ding': (1.2, "(sin(2*PI*1318*t)*0.6+sin(2*PI*2637*t)*0.25+sin(2*PI*3951*t)*0.1)*exp(-t*4)"),
 'sparkle': (0.8, "sin(2*PI*(2000+1800*sin(2*PI*9*t))*t)*exp(-t*4)*0.5"),
 'rise': (0.7, "sin(2*PI*(200*t+900*t*t))*0.6*sin(PI*t/0.7)"),
 'fall': (0.8, "sin(2*PI*(1200*t-650*t*t))*0.6*(1-t/0.8)"),
 'scratch': (0.35, "(random(0)*2-1)*sin(2*PI*(30+80*t)*t)^2*0.9"),
 'heartbeat': (0.9, "sin(2*PI*55*t)*(exp(-((t-0.05)*30)^2)+0.8*exp(-((t-0.3)*30)^2))"),
 'tick': (0.08, "sin(2*PI*3200*t)*exp(-t*90)"),
 'alarm': (1.0, "(2*gt(sin(2*PI*880*t),0)-1)*0.35*(gt(sin(2*PI*6*t),0))"),
 'boom': (1.4, "((random(0)*2-1)*0.7+sin(2*PI*(55-25*t)*t))*exp(-t*3)"),
 'notif': (0.4, "sin(2*PI*1046*t)*exp(-t*10)*lt(t,0.15)+sin(2*PI*1568*t)*exp(-(t-0.15)*10)*gte(t,0.15)"),
 'cash': (0.6, "(sin(2*PI*2093*t)+sin(2*PI*2637*t))*0.35*exp(-t*6)+(random(0)*2-1)*exp(-t*50)*0.4"),
 'magic': (1.0, "sin(2*PI*(800+700*sin(2*PI*3*t))*t)*0.4*sin(PI*t)"),
 'gulp': (0.25, "sin(2*PI*(300-800*t)*t)*exp(-t*12)"),
 'sad': (1.2, "sin(2*PI*(392-150*t)*t)*0.4*(1-t/1.2)"),
 'bell': (1.5, "(sin(2*PI*660*t)+0.5*sin(2*PI*1320*t)+0.3*sin(2*PI*1980*t))*0.4*exp(-t*2.5)"),
 'wind': (1.5, "(random(0)*2-1)*0.5*sin(PI*t/1.5)"),
 'type': (0.5, "(random(0)*2-1)*0.7*(gt(sin(2*PI*14*t),0.9))"),
 'footsteps': (0.8, "sin(2*PI*90*t)*(exp(-(mod(t,0.4)*25)))*0.8"),
 'run': (0.8, "sin(2*PI*100*t)*(exp(-(mod(t,0.2)*30)))*0.8"),
 'drumroll': (1.2, "(random(0)*2-1)*0.5*(0.5+0.5*sin(2*PI*28*t))"),
 'siren': (3.0, "sin(2*PI*(760+200*gt(sin(2*PI*0.8*t),0))*t)*0.35*(0.6+0.4*sin(2*PI*0.4*t))"),
 'engine': (2.0, "(sin(2*PI*48*t)+0.6*sin(2*PI*96*t)+0.3*(random(0)*2-1))*0.35*(1+0.2*sin(2*PI*7*t))"),
 'glass': (0.6, "(sin(2*PI*3100*t)+sin(2*PI*4700*t))*0.3*exp(-t*8)+(random(0)*2-1)*exp(-t*25)*0.5"),
 'splash': (0.7, "(random(0)*2-1)*exp(-t*5)*0.8"),
 'door': (0.6, "sin(2*PI*(140+30*sin(2*PI*20*t))*t)*0.5*exp(-t*3)+sin(2*PI*60*t)*exp(-(t-0.45)*30)*gte(t,0.45)"),
 'horn': (0.7, "((2*gt(sin(2*PI*370*t),0)-1)*0.25+(2*gt(sin(2*PI*466*t),0)-1)*0.25)*lt(t,0.6)"),
 'game': (0.5, "(2*gt(sin(2*PI*(523*lt(t,0.12)+659*gte(t,0.12)*lt(t,0.24)+784*gte(t,0.24))*t),0)-1)*0.3*exp(-t*2)"),
 'kiss': (0.2, "sin(2*PI*(1800-6000*t)*t)*exp(-t*30)"),
 # ambiance d'histoire (01/12) : moniteur, cuisine, pluie, frigo, gestes
 'flatline': (3.0, "sin(2*PI*1000*t)*0.5*(lt(mod(t,0.75),0.12)*lt(t,1.5)+gte(t,1.5))"),
 'beep': (0.2, "sin(2*PI*1000*t)*0.5*lt(t,0.12)"),
 'sizzle': (2.5, "(random(0)*2-1)*0.6*(0.6+0.4*random(0))"),
 'rain_amb': (3.0, "(random(0)*2-1)*0.5"),
 'fridge': (2.5, "(sin(2*PI*50*t)*0.5+sin(2*PI*100*t)*0.3+sin(2*PI*150*t)*0.12)*0.7"),
 'crack': (0.25, "(random(0)*2-1)*exp(-t*35)*0.9+sin(2*PI*1800*t)*exp(-t*60)*0.4"),
 'clink': (0.5, "(sin(2*PI*2400*t)+0.6*sin(2*PI*3720*t))*0.4*exp(-t*9)"),
 'shutter': (0.35, "(random(0)*2-1)*(exp(-t*90)+0.8*exp(-abs(t-0.12)*120))*0.9"),   # déclic d'appareil photo (flash)
 'cheer_crowd': (1.6, "(random(0)*2-1)*0.5*(1-exp(-t*6))*exp(-t*1.2)*(0.7+0.3*sin(2*PI*5*t))"),   # tribune qui applaudit
 'doorbell': (1.2, "(sin(2*PI*660*t)*lt(t,0.5)+sin(2*PI*523*t)*gte(t,0.5))*exp(-mod(t,0.5)*4)*0.5"),
 'knock': (0.7, "sin(2*PI*120*t)*exp(-mod(t,0.22)*30)*lt(t,0.66)"),
 'rustle': (0.6, "(random(0)*2-1)*0.6*(0.5+0.5*sin(2*PI*9*t))"),
 'growl': (1.2, "sin(2*PI*(70+30*sin(2*PI*3*t))*t)*0.8*sin(PI*t/1.2)+(random(0)*2-1)*0.15*sin(PI*t/1.2)"),
 'shower': (2.5, "(random(0)*2-1)*0.55*(0.85+0.15*sin(2*PI*3*t))"),   # douche qui coule (01/12)
 'scrape': (0.9, "(random(0)*2-1)*0.7*gt(sin(2*PI*2.2*t),0.2)*sin(PI*t/0.9)"),   # rasoir sur la barbe
 'pound': (1.3, "(sin(2*PI*(70-30*mod(t,0.42))*t)*0.9+(random(0)*2-1)*0.5)*exp(-mod(t,0.42)*16)*lt(t,1.26)"),   # 3 gros coups dans la porte
 'vibrate': (1.0, "sin(2*PI*150*t)*0.7*(0.6+0.4*sin(2*PI*30*t))*lt(mod(t,0.5),0.38)"),   # téléphone qui vibre (02/12)
 'crunch': (0.35, "(random(0)*2-1)*(0.5+0.5*(2*gt(sin(2*PI*40*t),0)-1))*exp(-t*6)"),
}
FILTERS = {"whoosh": "highpass=f=400,lowpass=f=4000", "wind": "lowpass=f=900", "splash": "highpass=f=800",
           "boom": "lowpass=f=600", "sizzle": "highpass=f=2500,lowpass=f=9000", "rain_amb": "highpass=f=300,lowpass=f=3000", "fridge": "lowpass=f=300", "crack": "bandpass=f=2000", "rustle": "bandpass=f=3000", "growl": "lowpass=f=400", "scratch": "bandpass=f=2500", "drumroll": "lowpass=f=1500", "crunch": "bandpass=f=1800", "shutter": "highpass=f=1500", "cheer_crowd": "bandpass=f=1200", "doorbell": "lowpass=f=4000", "shower": "highpass=f=600,lowpass=f=6000", "scrape": "bandpass=f=3500", "pound": "lowpass=f=500"}

ACTION_SFX = {"shock": "pop", "surprised": "pop", "scared": "heartbeat", "laugh": "laugh", "jump": "boing",
              "celebrate": "sparkle", "cheer": "cheer_crowd", "kiss": "kiss", "give": "rustle", "give_cold": "rustle", "fall": "fall", "run": "run", "walk": "footsteps",
              "fly": "wind", "float": "magic", "phone": "notif", "type": "type", "play": "game", "eat": "crunch",
              "drink": "gulp", "cry": "sad", "sad": "sad", "angry": "impact", "love": "kiss", "facepalm": "thud",
              "push": "thud", "clap": "pop", "shrink": "fall", "grow": "rise", "sneak": "tick", "idea": "ding", "snap": "pop", "cook": "sizzle", "crack": "crack", "place": "clink", "devour": "clink", "carry": "rustle", "pack": "rustle"}
FX_SFX = {"explosion": "boom", "idea": "ding", "clock": "tick", "money": "cash", "exclamation": "pop",
          "question": "boing", "flash": "shutter", "red_alert": "alarm", "stars": "sparkle", "confetti": "sparkle",
          "hearts": "kiss", "fire": "whoosh", "rain": "rain_amb", "growl": "growl", "steam": "sizzle", "buzz": "notif", "speed_lines": "whoosh2", "freeze": "magic", "unfreeze": "whoosh", "snap": "pop"}
ITEM_SFX = {"bus": "horn", "car": "horn", "money": "cash", "coin": "cash", "phone": "notif", "phone_cracked": "glass",
            "console_broken": "glass", "door": "door", "alarm_clock": "alarm", "bell": "bell", "trophy": "sparkle",
            "gift": "sparkle", "heart_broken": "glass", "rocket": "boom", "heart_monitor": "flatline",
            "fridge_empty": "fridge", "beer_fridge": "fridge", "frying_pan": "sizzle", "plate_eggs": "clink", "egg_carton": "crack",
            "shopping_bag": "rustle", "duffel_bag": "rustle", "coins": "cash",
            "phone_notes": "notif", "phone_rec": "shutter", "torn_note": "rustle", "party_flyer": "rustle", "football": "thud",
            "drain_black": "shower", "razor_foam": "scrape", "kid_drawing": "rustle", "debt_notebook": "rustle", "mop_bucket": "splash",
            "plate_tomato": "clink", "plate_empty": "clink",
            "phone_threats": "notif", "phone_rec_toilets": "shutter", "mom_note": "rustle", "desk_carved": "scratch", "locker_dented": "thud",
            "phone_hate": "vibrate", "phone_board": "vibrate", "laptop_mail": "type", "julien_letter": "rustle", "eviction_notice": "rustle",
            "letter_stack": "rustle", "office_box": "thud", "tree_drawing": "rustle", "gold_watch": "tick", "moving_boxes": "thud", "family_photo": "rustle"}
VOL = {"whoosh": .35, "whoosh2": .3, "footsteps": .35, "run": .4, "wind": .35, "tick": .5, "heartbeat": .6,
       "type": .4, "alarm": .35, "boom": .55, "impact": .55, "horn": .4,
       "flatline": .5, "sizzle": .35, "rain_amb": .3, "fridge": .35, "growl": .7, "rustle": .35, "shower": .35, "pound": .8}


def sfx_cues(spec: dict, min_gap: float = 0.7) -> list[tuple[float, str, float]]:
    """Liste (instant, son, volume) à partir des plans : au plus un son toutes les min_gap secondes."""
    cues = []
    for i, s in enumerate(spec.get("shots", [])):
        t0 = float(s["start"])
        names = list(s.get("sfx") or [])
        if s.get("big"):
            names += ["impact"]
        elif s.get("label"):
            names += ["pop"]
        names += [FX_SFX[f] for f in s.get("fx", []) if f in FX_SFX]
        names += [ITEM_SFX[it["name"]] for it in s.get("items", []) if it.get("name") in ITEM_SFX]
        if s.get("thought"):
            names += ["pop"]
        for c in s.get("chars", []):
            if c.get("move") in ("enter_left", "enter_right", "cross", "exit_left", "exit_right"):
                names.append("whoosh")
            if c.get("move") == "drop_in":
                names.append("thud")
            if c.get("action") in ACTION_SFX:
                names.append(ACTION_SFX[c["action"]])
        if not names and i % 2 == 0 and i:
            names = ["whoosh"]
        for k, n in enumerate(dict.fromkeys(names)):
            if k >= 2:
                break
            cues.append((t0 + 0.05 + k * 0.35, n, VOL.get(n, .45)))
    out, last = [], -9.0
    for t, n, v in sorted(cues):
        if t - last >= min_gap:
            out.append((round(t, 3), n, v))
            last = t
    return out


def sfx_file(name: str, cache: Path) -> Path | None:
    for ext in ("mp3", "wav"):
        p = resolve(f"assets/sfx/{name}.{ext}")
        if p.exists():
            return p
    key = name if name in SYNTH else name.rstrip("0123456789")
    if key not in SYNTH:
        return None
    out = cache / f"{name}.wav"
    if not out.exists():
        cache.mkdir(parents=True, exist_ok=True)
        d, ex = SYNTH[key]
        if name == "whoosh2":
            d, ex = 0.3, SYNTH["whoosh"][1].replace("0.45", "0.3")
        run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='{ex}':s=44100:d={d}", "-af",
             f"{FILTERS.get(key, 'anull')},afade=t=out:st={d * .8:.3f}:d={d * .2:.3f},loudnorm=I=-16",
             "-ac", "2", "-ar", "44100", out])
    return out


def mix_sfx(voice: Path, cues: list[tuple[float, str, float]], out: Path, workdir: Path, level: float = 0.55) -> Path:
    """Ajoute les bruitages sous la voix (volume nettement inférieur)."""
    files = [(t, sfx_file(n, workdir / "sfx"), v) for t, n, v in cues]
    files = [(t, f, v) for t, f, v in files if f][:120]
    if not files:
        return voice
    inputs, chains = ["-i", str(voice)], []
    for k, (t, f, v) in enumerate(files, start=1):
        inputs += ["-i", str(f)]
        ms = int(t * 1000)
        chains.append(f"[{k}:a]aformat=channel_layouts=stereo,volume={v * level:.3f},adelay={ms}|{ms}[s{k}]")
    labels = "".join(f"[s{k}]" for k in range(1, len(files) + 1))
    filt = ";".join(chains) + f";[0:a]aformat=channel_layouts=stereo[v];[v]{labels}amix=inputs={len(files) + 1}:duration=first:normalize=0[a]"
    run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", filt, "-map", "[a]", "-ar", "44100", str(out)])
    log.info("Bruitages : %d sons ajoutés", len(files))
    return out
