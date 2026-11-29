"""Piste audio doublée (audio multilingue YouTube) : la vidéo est en anglais, on ajoute une piste française.

Étapes : traduction/adaptation des narrations par Claude (même nombre de scènes, longueur proche),
voix ElevenLabs (Hugo pour le narrateur et le héros, voix françaises pour les autres personnages),
calage de chaque scène sur la durée de la scène anglaise (accélération légère ou silence),
mêmes bruitages et même musique que la vidéo, puis sous-titres .srt dans les deux langues.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

from pydantic import BaseModel, Field

from .config import Config
from .models import AudioSegment, VideoScript, WordTiming
from .subtitles import build_srt
from .utils import log, media_duration, run, write_json
from .voice import get_voice, narrate

LANG_NAMES = {"fr": "français", "en": "anglais"}


class DubLine(BaseModel):
    narration: str


class DubScript(BaseModel):
    short_scenes: list[DubLine] = Field(description="Une entrée par short_scene, dans le même ordre")
    scenes: list[DubLine] = Field(default_factory=list, description="Une entrée par scène longue, même ordre")
    question: str
    youtube_title: str
    youtube_description: str
    short_title: str


def dub_config(cfg: Config) -> dict:
    return cfg.get_path("voice.dub", {}) or {}


def dub_enabled(cfg: Config) -> bool:
    d = dub_config(cfg)
    return bool(d.get("enabled")) and str(d.get("language", "fr")) != cfg["channel"]["language"]


def _prompt(script: VideoScript, lang: str, src: str) -> str:
    name = LANG_NAMES.get(lang, lang)
    data = {
        "question": script.question,
        "short_scenes": [s.narration for s in script.short_scenes],
        "scenes": [s.narration for s in script.scenes],
        "youtube_title": script.youtube_title,
        "youtube_description": script.youtube_description,
        "short_title": script.short_title,
    }
    return f"""Voici le script d'une vidéo YouTube en {LANG_NAMES.get(src, src)} (JSON ci-dessous).
Écris la version {name} qui servira de PISTE AUDIO DOUBLÉE : la vidéo (images, plans, minutage) ne change pas,
seule la voix change. Règles :
- Adapte, ne traduis pas mot à mot : ton TikTok naturel, phrases courtes, tutoiement (« tu »), expressions
  d'un ado ou jeune adulte français. « What if… » devient « Et si… ».
- EXACTEMENT le même nombre d'entrées dans short_scenes et scenes, dans le même ordre : chaque entrée est dite
  pendant la même scène que l'original. Garde le même sens dans chaque entrée (ce qui est montré à l'image).
- LONGUEUR : le français est plus long à l'oral. Chaque entrée doit compter au plus le même nombre de syllabes
  que l'original (vise 5 à 10 % de moins). Raccourcis les tournures, supprime les mots inutiles.
- Garde les répliques des personnages entre « » avec leur balise de voix inchangée juste après « :
  « [F] … », « [FA] … », « [G] … », « [H] … », « [V] … ». Les répliques du héros n'ont pas de balise.
- Nombres écrits comme ils se disent, pas d'emojis, pas d'indications scéniques.
- youtube_title, youtube_description et short_title : version {name} (titre de Short avec « #Shorts » à la fin,
  description avec la même ligne « 0:00 … » si elle existe). question : la question en {name}.

{json.dumps(data, ensure_ascii=False, indent=1)}"""


def translate(cfg: Config, script: VideoScript, lang: str, dry_run: bool) -> DubScript:
    if dry_run:
        tag = f"[{lang}] "
        return DubScript(short_scenes=[DubLine(narration=s.narration) for s in script.short_scenes],
                         scenes=[DubLine(narration=s.narration) for s in script.scenes],
                         question=tag + script.question, youtube_title=tag + script.youtube_title,
                         youtube_description=script.youtube_description, short_title=tag + script.short_title)
    from .llm import ask_structured

    system = ("Tu es adaptateur-dialoguiste pour le doublage de vidéos YouTube et TikTok. "
              "Tu écris pour l'oreille, avec le rythme d'un Short viral.")
    dub = ask_structured(cfg, system, _prompt(script, lang, cfg["channel"]["language"]), DubScript)
    # Sécurité : une entrée par scène, sinon le calage est impossible (on reprend l'original pour les manquantes)
    for attr, src in (("short_scenes", script.short_scenes), ("scenes", script.scenes)):
        lines = list(getattr(dub, attr))[:len(src)]
        lines += [DubLine(narration=s.narration) for s in src[len(lines):]]
        setattr(dub, attr, lines)
    return dub


def _slots(starts: list[float], total: float) -> list[float]:
    ends = list(starts[1:]) + [total]
    return [max(0.05, e - s) for s, e in zip(starts, ends)]


def fit_track(segments: list[AudioSegment], starts: list[float], total: float, workdir: Path, name: str,
              max_stretch: float = 1.3) -> tuple[Path, list[WordTiming]]:
    """Cale chaque scène doublée dans le créneau de la scène originale (accélère si trop long, complète
    par du silence si trop court). Renvoie la piste (durée = vidéo) et les mots horodatés."""
    parts, words = [], []
    for i, (seg, start, slot) in enumerate(zip(segments, starts, _slots(starts, total))):
        dur = seg.duration or media_duration(seg.path)
        factor = max(1.0, dur / slot)
        if factor > max_stretch:
            log.warning("Doublage %s scène %d : %.2fs pour un créneau de %.2fs (x%.2f, au-delà de x%.2f)",
                        name, i + 1, dur, slot, factor, max_stretch)
        tempo = []
        f = factor
        while f > 2.0:  # atempo : un facteur ≤ 2 par filtre
            tempo.append("atempo=2.0")
            f /= 2.0
        if factor > 1.0005:
            tempo.append(f"atempo={f:.5f}")
        af = ",".join(tempo + [f"apad=whole_dur={slot:.3f}", f"atrim=0:{slot:.3f}"])
        p = workdir / f"{name}_dubfit_{i:02d}.wav"
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", seg.path, "-af", af, "-ar", "44100", "-ac", "1", p])
        parts.append(p)
        words += [WordTiming(word=w.word, start=round(start + w.start / factor, 3), end=round(start + w.end / factor, 3))
                  for w in seg.words]
    lst = workdir / f"{name}_dub.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
    track = workdir / f"{name}_dub_voice.wav"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy", track.name],
        cwd=workdir)
    return track, words


def _abs_words(segments: list[AudioSegment], starts: list[float]) -> list[WordTiming]:
    out = []
    for seg, s in zip(segments, starts):
        out += [WordTiming(word=w.word, start=round(w.start + s, 3), end=round(w.end + s, 3)) for w in seg.words]
    return out


def make_dub(cfg: Config, script: VideoScript, run_dir: Path, work: Path, dry_run: bool,
             renders: dict[str, tuple[list[AudioSegment], dict]]) -> dict:
    """renders : {"short": (segments anglais, résultat de render_animated), "long": (...)}.

    Écrit dans run_dir : audio_<lang>_short.mp3 (+ audio_<lang>_longue.mp3), sous-titres_<src>_*.srt,
    sous-titres_<lang>_*.srt et script_<lang>.json. Renvoie les métadonnées traduites et les chemins."""
    dcfg = dub_config(cfg)
    lang = str(dcfg.get("language", "fr"))
    src = cfg["channel"]["language"]
    cache = run_dir / f"script_{lang}.json"
    if cache.exists():
        dub = DubScript.model_validate_json(cache.read_text(encoding="utf-8"))
    else:
        dub = translate(cfg, script, lang, dry_run)
        write_json(cache, dub.model_dump())

    vcfg = copy.deepcopy(dict(cfg))
    vcfg["channel"]["language"] = lang
    if dcfg.get("voice_id"):
        vcfg["voice"]["voice_id"] = dcfg["voice_id"]
    voice = get_voice(Config(vcfg), dry_run)
    files: dict[str, str] = {}
    suffix = {"short": "short", "long": "longue"}
    for kind, (segments, res) in renders.items():
        lines = dub.short_scenes if kind == "short" else dub.scenes
        dsegs = narrate(voice, [l.narration for l in lines], work / "audio", f"dub_{lang}_{kind}",
                        dcfg.get("character_voices") or {}, lang=lang)
        starts, total = res["scene_starts"], res["duration"]
        track, dwords = fit_track(dsegs, starts, total, work, f"{kind}_{lang}",
                                  float(dcfg.get("max_stretch", 1.3)))
        spec = work / f"{kind}_anim.spec.json"
        if cfg.get_path("video.sfx.enabled", True) and spec.exists():
            from .sfx import mix_sfx, sfx_cues

            track = mix_sfx(track, sfx_cues(json.loads(spec.read_text(encoding="utf-8"))),
                            work / f"{kind}_{lang}_dub_sfx.wav", work, float(cfg.get_path("video.sfx.volume", 0.55)))
        from .render import mix_audio

        audio = mix_audio(cfg, track, total, run_dir / f"audio_{lang}_{suffix[kind]}.mp3", work, kind)
        files[f"audio_{kind}"] = str(audio)
        files[f"srt_{lang}_{kind}"] = str(build_srt(dwords, run_dir / f"sous-titres_{lang}_{suffix[kind]}.srt"))
        files[f"srt_{src}_{kind}"] = str(build_srt(_abs_words(segments, starts),
                                                   run_dir / f"sous-titres_{src}_{suffix[kind]}.srt"))
        log.info("Piste %s %s prête : %s (%.1f s)", lang, kind, audio.name, media_duration(audio))
    short_title = dub.short_title if "#shorts" in dub.short_title.lower() else f"{dub.short_title} #Shorts"
    return {"language": lang, "question": dub.question, "title": dub.youtube_title[:100],
            "description": dub.youtube_description, "short_title": short_title[:100], "files": files}
