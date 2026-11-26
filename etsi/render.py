"""Étape 5 : montage FFmpeg (Ken Burns, fondus, sous-titres animés, musique avec ducking)."""

from __future__ import annotations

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


def _make_clip(image: Path, frames: int, idx: int, width: int, height: int, fps: int, zoom: float, out: Path) -> Path:
    big_w, big_h = int(width * 1.25) // 2 * 2, int(height * 1.25) // 2 * 2
    z, x, y = _motion(idx, zoom, frames)
    fade = min(0.3, frames / fps / 4)
    vf = (
        f"scale={big_w}:{big_h}:force_original_aspect_ratio=increase,crop={big_w}:{big_h},"
        f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={width}x{height}:fps={fps},"
        f"fade=t=in:st=0:d={fade:.2f},format=yuv420p"
    )
    run(["ffmpeg", "-y", "-i", image, "-vf", vf, "-frames:v", str(frames), "-r", str(fps),
         "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16", out])
    return out


def _clip_from_video(video: Path, frames: int, width: int, height: int, fps: int, out: Path) -> Path:
    """Plan animé (image→vidéo) recadré au format, bouclé si trop court."""
    fade = min(0.3, frames / fps / 4)
    vf = (f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},fps={fps},"
          f"fade=t=in:st=0:d={fade:.2f},format=yuv420p")
    run(["ffmpeg", "-y", "-stream_loop", "-1", "-i", video, "-vf", vf, "-frames:v", str(frames), "-an",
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
            if animated and Path(img) in animated:
                clips.append(_clip_from_video(animated[Path(img)], max(1, f1 - f0), width, height, fps, clip))
            else:
                clips.append(_make_clip(Path(img), max(1, f1 - f0), clip_idx, width, height, fps, zoom, clip))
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

    # --- musique + mixage
    music = pick_music(cfg, total, workdir / f"{name}_music.wav")
    font_dir = Path(find_font() or "/usr/share/fonts").parent
    inputs = ["-i", silent.name, "-i", voice.name]
    vol = float(cfg.get_path("video.music.volume", 0.18))
    if music:
        inputs += ["-i", music.name]
        if cfg.get_path("video.music.ducking", True):
            amix = (f"[1:a]aformat=channel_layouts=stereo,asplit=2[vo1][vo2];[2:a]volume={vol}[m];"
                    f"[m][vo1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=600[md];"
                    f"[vo2][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
        else:
            amix = (f"[1:a]aformat=channel_layouts=stereo[vo];[2:a]volume={vol}[m];"
                    f"[vo][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    else:
        amix = "[1:a]aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    filt = f"[0:v]ass={ass.name}:fontsdir={font_dir}[v];{amix}"
    out = out.resolve()
    run(["ffmpeg", "-y", *inputs, "-filter_complex", filt, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", str(vcfg.get("preset", "veryfast")), "-crf", str(vcfg.get("crf", 21)),
         "-pix_fmt", "yuv420p", "-r", str(fps), "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
         "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)], cwd=workdir)
    log.info("Vidéo %s prête : %s (%.1f s)", name, out, total)
    return {"path": str(out), "duration": total, "scene_starts": starts}
