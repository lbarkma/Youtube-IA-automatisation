"""Étape 5 : montage FFmpeg (Ken Burns, fondus, sous-titres animés, musique avec ducking)."""

from __future__ import annotations

import os

from pathlib import Path

from .config import Config
from .models import AudioSegment, WordTiming
from .music import pick_music
from .subtitles import build_ass
from .utils import find_font, log, media_duration, require_binary, run


def _motion(idx: int, zoom: float, frames: int) -> tuple[str, str, str]:
    """Alterne zoom avant, zoom arrière, travelling gauche→droite et droite→gauche."""
    n = max(frames, 1)
    kind = idx % 4
    center_x, center_y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if kind == 0:
        return f"1+{zoom}*on/{n}", center_x, center_y
    if kind == 1:
        return f"1+{zoom}-{zoom}*on/{n}", center_x, center_y
    if kind == 2:
        return f"{1 + zoom}", f"(iw-iw/zoom)*on/{n}", center_y
    return f"{1 + zoom}", f"(iw-iw/zoom)*(1-on/{n})", center_y


def make_particles(width: int, height: int, fps: int, count: int, out: Path, seconds: int = 20) -> Path:
    """Boucle de poussières lumineuses qui dérivent lentement (fond noir, à mélanger en mode « screen »)."""
    import math
    import random

    from PIL import Image, ImageDraw, ImageFilter

    rnd = random.Random(42)
    w, h = width // 2, height // 2  # rendu en demi-résolution puis agrandi (doux et rapide)
    dots = [(rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(0.6, 2.4), rnd.uniform(-6, 6),
             0.0, rnd.uniform(0, 6.28)) for _ in range(count)]
    frames_dir = out.parent / "particles_frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    n = seconds * fps
    for f in range(n):
        t = f / fps
        img = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(img)
        for x0, y0, r, vx, vy, ph in dots:
            # trajectoire périodique sur `seconds` pour une boucle sans saut
            x = (x0 + vx * 3 * math.sin(2 * math.pi * t / seconds + ph)) % w
            y = (y0 - h * t / seconds) % h  # remonte d'une hauteur d'écran par boucle
            a = int(120 + 110 * math.sin(2 * math.pi * t / seconds * 2 + ph))
            d.ellipse([x - r, y - r, x + r, y + r], fill=max(0, a))
        img.filter(ImageFilter.GaussianBlur(0.8)).save(frames_dir / f"p_{f:04d}.png")
    run(["ffmpeg", "-y", "-framerate", str(fps), "-i", frames_dir / "p_%04d.png",
         "-vf", f"scale={width}:{height},format=yuv420p", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", out])
    for p in frames_dir.glob("*.png"):
        p.unlink()
    frames_dir.rmdir()
    return out


def _make_clip(image: Path, frames: int, idx: int, width: int, height: int, fps: int, zoom: float, out: Path,
               particles: Path | None = None, opacity: float = 0.5, fade_in: bool = True) -> Path:
    big_w, big_h = int(width * 1.25) // 2 * 2, int(height * 1.25) // 2 * 2
    z, x, y = _motion(idx, zoom, frames)
    fade = f",fade=t=in:st=0:d={min(0.3, frames / fps / 4):.2f}" if fade_in else ""
    base = (
        f"scale={big_w}:{big_h}:force_original_aspect_ratio=increase,crop={big_w}:{big_h},"
        f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={width}x{height}:fps={fps}"
    )
    if particles:
        filt = (f"[0:v]{base},format=gbrp[bg];[1:v]fps={fps},format=gbrp[pt];"
                f"[bg][pt]blend=all_mode=screen:all_opacity={opacity}{fade},format=yuv420p[v]")
        cmd = ["ffmpeg", "-y", "-i", image, "-stream_loop", "-1", "-i", particles, "-filter_complex", filt,
               "-map", "[v]"]
    else:
        cmd = ["ffmpeg", "-y", "-i", image, "-vf", f"{base}{fade},format=yuv420p"]
    run(cmd + ["-frames:v", str(frames), "-r", str(fps), "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16", out])
    return out


def _clip_from_video(video: Path, frames: int, width: int, height: int, fps: int, out: Path) -> Path:
    """Plan animé (image→vidéo) recadré au format ; `frames` ne dépasse jamais la durée du clip."""
    fade = min(0.3, frames / fps / 4)
    vf = (f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},fps={fps},"
          f"fade=t=in:st=0:d={fade:.2f},format=yuv420p")
    run(["ffmpeg", "-y", "-i", video, "-vf", vf, "-frames:v", str(frames), "-an",
         "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16", out])
    return out


def build_voice_track(segments: list[AudioSegment], pause: float, workdir: Path, name: str) -> tuple[Path, list[float]]:
    """Concatène les voix (avec un silence entre scènes) ; renvoie la piste et le début de chaque scène."""
    padded, starts, t = [], [], 0.0
    for i, seg in enumerate(segments):
        p = workdir / f"{name}_pad_{i:02d}.wav"
        run(["ffmpeg", "-y", "-i", seg.path, "-af", f"apad=pad_dur={pause}", "-ar", "44100", "-ac", "1", p])
        starts.append(t)
        t += media_duration(p)
        padded.append(p)
    lst = workdir / f"{name}_voice.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in padded), encoding="utf-8")
    voice = workdir / f"{name}_voice.wav"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy", voice.name], cwd=workdir)
    return voice, starts


def render(cfg: Config, segments: list[AudioSegment], images: list[list[Path]], out: Path,
           workdir: Path, vertical: bool, animated: dict[Path, Path] | None = None) -> dict:
    require_binary("ffmpeg")
    require_binary("ffprobe")
    vcfg = cfg.section("video")
    fmt = vcfg.get("short" if vertical else "long", {})
    width, height = int(fmt.get("width", 1080 if vertical else 1920)), int(fmt.get("height", 1920 if vertical else 1080))
    fps = int(vcfg.get("fps", 30))
    zoom = float(vcfg.get("ken_burns_zoom", 0.12))
    pause = float(cfg.get_path("voice.pause_between_scenes", 0.35))
    name = "short" if vertical else "long"
    workdir.mkdir(parents=True, exist_ok=True)

    voice, starts = build_voice_track(segments, pause, workdir, name)
    total = media_duration(voice)
    ends = starts[1:] + [total]

    # --- poussières lumineuses (une boucle par format, réutilisée sur chaque image fixe)
    pcfg = vcfg.get("particles", {}) or {}
    particles = None
    if pcfg.get("enabled", True):
        particles = make_particles(width, height, fps, int(pcfg.get("count", 70)), workdir / f"{name}_particles.mp4")
    opacity = float(pcfg.get("opacity", 0.55))

    # --- clips vidéo (frontières calculées en images pour éviter toute dérive)
    clips, clip_idx = [], 0
    for scene_i, imgs in enumerate(images):
        s, e = starts[scene_i], ends[scene_i]
        k = max(1, len(imgs))
        for j, img in enumerate(imgs):
            f0 = round((s + (e - s) * j / k) * fps)
            f1 = round((s + (e - s) * (j + 1) / k) * fps)
            clip = workdir / f"{name}_clip_{clip_idx:03d}.mp4"
            log.info("Montage %s : plan %d (scène %d)", name, clip_idx + 1, scene_i + 1)
            frames = max(1, f1 - f0)
            if animated and Path(img) in animated:
                # Clip IA d'abord, puis (si le plan est plus long que le clip) l'image fixe en Ken Burns
                video = animated[Path(img)]
                avail = max(1, int(media_duration(video) * fps) - 1)
                clips.append(_clip_from_video(video, min(frames, avail), width, height, fps, clip))
                if frames > avail:
                    tail = workdir / f"{name}_clip_{clip_idx:03d}b.mp4"
                    clips.append(_make_clip(Path(img), frames - avail, clip_idx, width, height, fps, zoom, tail,
                                            particles, opacity, fade_in=False))
            else:
                clips.append(_make_clip(Path(img), frames, clip_idx, width, height, fps, zoom, clip,
                                        particles, opacity))
            clip_idx += 1
    lst = workdir / f"{name}_clips.txt"
    lst.write_text("".join(f"file '{c.name}'\n" for c in clips), encoding="utf-8")
    silent = workdir / f"{name}_silent.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy", silent.name], cwd=workdir)

    # --- sous-titres
    words: list[WordTiming] = []
    for seg, start in zip(segments, starts):
        words += [WordTiming(word=w.word, start=w.start + start, end=w.end + start) for w in seg.words]
    ass = build_ass(words, workdir / f"{name}.ass", width, height, vcfg.get("subtitles", {}), vertical)

    font_dir = Path(find_font() or "/usr/share/fonts").parent
    mux(cfg, silent, voice, total, out, workdir, name, f"ass={ass.name}:fontsdir={font_dir}")
    log.info("Vidéo %s prête : %s (%.1f s)", name, out, total)
    return {"path": str(out), "duration": total, "scene_starts": starts}


def _audio_graph(cfg: Config, voice_idx: int, music_idx: int | None) -> str:
    """Graphe FFmpeg voix (+ musique avec ducking) → [a], normalisé à -14 LUFS."""
    vol = float(cfg.get_path("video.music.volume", 0.18))
    v = f"[{voice_idx}:a]"
    if music_idx is None:
        return f"{v}aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    m = f"[{music_idx}:a]"
    if cfg.get_path("video.music.ducking", True):
        return (f"{v}aformat=channel_layouts=stereo,asplit=2[vo1][vo2];{m}volume={vol}[m];"
                f"[m][vo1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=600[md];"
                f"[vo2][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    return (f"{v}aformat=channel_layouts=stereo[vo];{m}volume={vol}[m];"
            f"[vo][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")


def mux(cfg: Config, silent: Path, voice: Path, total: float, out: Path, workdir: Path, name: str,
        vfilter: str = "null") -> Path:
    """Assemble l'image muette, la voix et la musique (ducking sous la voix, -14 LUFS)."""
    vcfg = cfg.section("video")
    fps = int(vcfg.get("fps", 30))
    music = pick_music(cfg, total, workdir / f"{name}_music.wav")
    inputs = ["-i", str(Path(silent).resolve()), "-i", str(Path(voice).resolve())]
    if music:
        inputs += ["-i", str(Path(music).resolve())]
    filt = f"[0:v]{vfilter}[v];{_audio_graph(cfg, 1, 2 if music else None)}"
    out = Path(out).resolve()
    run(["ffmpeg", "-y", *inputs, "-filter_complex", filt, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", str(vcfg.get("preset", "veryfast")), "-crf", str(vcfg.get("crf", 21)),
         "-pix_fmt", "yuv420p", "-r", str(fps), "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
         "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)], cwd=workdir)
    return out


def mix_audio(cfg: Config, voice: Path, total: float, out: Path, workdir: Path, name: str) -> Path:
    """Piste audio seule (voix doublée + même musique que la vidéo), exactement de la durée de la vidéo.

    Sert à la piste « audio multilingue » de YouTube : elle remplace tout le son de la vidéo,
    elle doit donc contenir aussi la musique et les bruitages."""
    music = workdir / f"{name}_music.wav"  # la musique tirée pour la vidéo (même morceau, même calage)
    if not music.exists():
        music = pick_music(cfg, total, music)
    inputs = ["-i", str(Path(voice).resolve())]
    if music:
        inputs += ["-i", str(Path(music).resolve())]
    out = Path(out).resolve()
    run(["ffmpeg", "-y", *inputs, "-filter_complex", _audio_graph(cfg, 0, 1 if music else None),
         "-map", "[a]", "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "256k", "-t", f"{total:.3f}", str(out)],
        cwd=workdir)
    return out


def render_animated(cfg: Config, segments: list[AudioSegment], scene_shots: list, scene_keywords: list[list[str]],
                    title: str, out: Path, workdir: Path, vertical: bool) -> dict:
    """Montage « animation 2D par code » : voix → SPEC du moteur → rendu image par image → mixage."""
    from .anim import build_spec, render_spec

    require_binary("ffmpeg")
    require_binary("node")
    vcfg = cfg.section("video")
    fmt = vcfg.get("short" if vertical else "long", {})
    width, height = int(fmt.get("width", 1080 if vertical else 1920)), int(fmt.get("height", 1920 if vertical else 1080))
    fps = int(fmt.get("fps", vcfg.get("fps", 30)))
    pause = float(cfg.get_path("voice.pause_between_scenes", 0.35))
    name = "short" if vertical else "long"
    workdir.mkdir(parents=True, exist_ok=True)
    gap = cfg.get_path("voice.max_pause_short" if vertical else "voice.max_pause_long", None)
    if gap is not None:  # Shorts : on coupe les blancs entre répliques / dans les répliques
        from .voice import tighten_segment

        segments = [tighten_segment(sg, workdir / f"{name}_tight_{i:02d}.mp3", float(gap))
                    for i, sg in enumerate(segments)]
        pause = min(pause, float(cfg.get_path("voice.pause_between_scenes_short", pause)))
    voice, starts = build_voice_track(segments, pause, workdir, name)
    total = media_duration(voice)
    engine = str(fmt.get("engine", "2d")).lower()
    spec = build_spec(title, segments, starts, total, scene_shots, scene_keywords, width, height, engine=engine,
                      lang=str(cfg["channel"]["language"]))
    if not fmt.get("show_title", True):   # pas de titre incrusté sur l'accroche : l'action dès l'image 1 (Shorts à succès)
        spec["hide_title"] = True
    if engine == "3d":
        spec["skin"] = str(fmt.get("skin", "black"))   # black = tête-boule noire (style d'origine) ; beige = peau claire, traits foncés
        os.environ.setdefault("RENDER3D_SCALE", str(vcfg.get("render3d_scale", 0.6667)))
        motion = os.environ.get("ETSI__VIDEO__SHORT__MOTION" if vertical else "ETSI__VIDEO__LONG__MOTION") or fmt.get("motion")
        if str(motion or "").lower() == "pro":   # 09/12 (Bryan) : animation « pro » fluide, cf. etsi/motion.py
            from .motion import apply_pro

            apply_pro(spec, voice)
    silent = render_spec(spec, workdir / f"{name}_anim.mp4", fps=fps)
    if os.environ.get("ETSI_STAGE") == "prepare":
        return {"path": None, "duration": total, "scene_starts": starts}
    if cfg.get_path("video.sfx.enabled", True):
        from .sfx import mix_sfx, sfx_cues

        voice = mix_sfx(voice, sfx_cues(spec), workdir / f"{name}_voice_sfx.wav", workdir,
                        float(cfg.get_path("video.sfx.volume", 0.55)))
    mux(cfg, silent, voice, total, out, workdir, name)
    log.info("Vidéo %s prête : %s (%.1f s)", name, out, total)
    return {"path": str(Path(out).resolve()), "duration": total, "scene_starts": starts}
