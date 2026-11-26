"""Orchestration complète : sujet → script → voix → visuels → montage → miniature → upload."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from . import topics
from .config import Config, resolve
from .models import AudioSegment, VideoScript
from .render import render
from .scriptwriter import demo_script, write_script
from .thumbnail import make_thumbnail
from .utils import log, slugify, write_json
from .visuals import animate_shots, generate_all, get_provider
from .voice import get_voice, narrate


def fmt_ts(seconds: float) -> str:
    s = int(seconds)
    h, rem = divmod(s, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def build_description(script: VideoScript, scene_starts: list[float], lang: str) -> str:
    """Remplace la ligne « 0:00 … » par de vrais chapitres et ajoute la mention IA."""
    chapters = []
    for scene, start in zip(script.scenes, scene_starts):
        if chapters and start - chapters[-1][0] < 10:  # YouTube : chapitres d'au moins 10 s
            continue
        label = scene.time_label.strip() or "…"
        chapters.append((start, label))
    if len(chapters) >= 3:
        intro = "Introduction" if lang == "fr" else "Intro"
        chapters[0] = (0.0, intro)
        chapter_txt = "\n".join(f"{fmt_ts(t)} {label}" for t, label in chapters)
    else:
        chapter_txt = ""
    out_lines, replaced = [], False
    for line in script.youtube_description.splitlines():
        if line.strip().startswith("0:00"):
            if chapter_txt and not replaced:
                out_lines.append(chapter_txt)
            replaced = True
            continue
        out_lines.append(line)
    desc = "\n".join(out_lines).strip()
    if chapter_txt and not replaced:
        desc += "\n\n" + chapter_txt
    note = ("\n\nVidéo réalisée avec l'aide de l'IA (script, voix et images générés)."
            if lang == "fr" else "\n\nThis video was made with AI (script, voice and images generated).")
    return desc + note


def run_pipeline(cfg: Config, dry_run: bool = False, upload: bool = True, question: str | None = None,
                 output_root: str = "output") -> dict:
    lang = cfg["channel"]["language"]
    started = datetime.now(timezone.utc)

    # 1. Sujet
    question = question or topics.choose_topic(cfg, dry_run=dry_run)
    run_dir = resolve(output_root) / f"{started:%Y%m%d-%H%M%S}-{slugify(question, 40)}"
    work = run_dir / "work"
    work.mkdir(parents=True, exist_ok=True)
    log.info("=== %s === (%s)", question, "DRY-RUN" if dry_run else "réel")

    # 2. Script
    script = demo_script(cfg, question) if dry_run else write_script(cfg, question)
    write_json(run_dir / "script.json", script.model_dump())

    # 3. Voix off
    voice = get_voice(cfg, dry_run)
    long_audio: list[AudioSegment] = narrate(voice, [s.narration for s in script.scenes], work / "audio", "long")
    short_audio: list[AudioSegment] = narrate(voice, [s.narration for s in script.short_scenes], work / "audio", "short")

    # 4. Visuels
    provider = get_provider(cfg, dry_run)
    par = int(cfg.get_path("visuals.max_parallel", 4))
    lw, lh = cfg.get_path("video.long.width", 1920), cfg.get_path("video.long.height", 1080)
    sw, sh = cfg.get_path("video.short.width", 1080), cfg.get_path("video.short.height", 1920)
    flat = [p for s in script.scenes for p in s.visual_prompts]
    flat_imgs = generate_all(provider, flat, lw, lh, work / "images", "long", par)
    long_images, k = [], 0
    for s in script.scenes:
        long_images.append(flat_imgs[k:k + len(s.visual_prompts)])
        k += len(s.visual_prompts)
    short_imgs = generate_all(provider, [s.visual_prompt for s in script.short_scenes], sw, sh, work / "images", "short", par)
    thumb_bg = generate_all(provider, [script.thumbnail_prompt], lw, lh, work / "images", "thumb", 1)[0]

    # 4b. Animation image→vidéo optionnelle (les premiers plans, donc l'accroche, en priorité)
    acfg = cfg.get_path("visuals.animate", {}) or {}
    long_anim, short_anim = {}, {}
    if acfg.get("enabled"):
        pause = float(cfg.get_path("voice.pause_between_scenes", 0.35))
        long_shots = [(img, prompt, (seg.duration + pause) / len(imgs))
                      for s, seg, imgs in zip(script.scenes, long_audio, long_images)
                      for img, prompt in zip(imgs, s.visual_prompts)]
        short_shots = [(img, s.visual_prompt, seg.duration + pause)
                       for s, seg, img in zip(script.short_scenes, short_audio, short_imgs)]
        long_anim = animate_shots(provider, long_shots, int(acfg.get("max_clips_long", 3)), work / "images")
        short_anim = animate_shots(provider, short_shots, int(acfg.get("max_clips_short", 2)), work / "images")

    # 5. Montage
    long_res = render(cfg, long_audio, long_images, run_dir / "video_longue.mp4", work, vertical=False,
                      animated=long_anim)
    short_res = render(cfg, short_audio, [[p] for p in short_imgs], run_dir / "short.mp4", work, vertical=True,
                       animated=short_anim)
    if short_res["duration"] > 60:
        log.warning("Le Short dure %.0f s (> 60 s) : réduis script.short_max_seconds.", short_res["duration"])

    # 6. Miniature + métadonnées
    tcfg = cfg.section("thumbnail")
    thumb = make_thumbnail(thumb_bg, script.thumbnail_text, run_dir / "miniature.jpg",
                           tcfg.get("width", 1280), tcfg.get("height", 720), tcfg.get("font_size", 150))
    description = build_description(script, long_res["scene_starts"], lang)
    short_desc = (f"{script.question}\n\n" +
                  ("La vidéo complète est sur la chaîne !" if lang == "fr" else "Full video on the channel!") +
                  "\n\n#Shorts")
    short_title = script.short_title if "#shorts" in script.short_title.lower() else f"{script.short_title} #Shorts"
    metadata = {
        "question": script.question,
        "title": script.youtube_title,
        "description": description,
        "tags": script.tags,
        "short_title": short_title[:100],
        "short_description": short_desc,
        "next_episode": script.next_episode_teaser,
        "durations": {"long": round(long_res["duration"], 1), "short": round(short_res["duration"], 1)},
        "files": {"long": long_res["path"], "short": short_res["path"], "thumbnail": str(thumb)},
        "dry_run": dry_run,
        "mode": cfg["publish"]["mode"],
    }

    # 7. Upload
    result = {"video_id": None, "short_id": None, "status": "generated"}
    if upload and not dry_run:
        from .youtube import upload_video

        privacy = "public" if cfg["publish"]["mode"] == "auto" else "private"
        result["video_id"] = upload_video(cfg, Path(long_res["path"]), script.youtube_title, description,
                                          script.tags, privacy, thumb)
        if cfg.get_path("publish.upload_short", True):
            result["short_id"] = upload_video(cfg, Path(short_res["path"]), metadata["short_title"], short_desc,
                                              script.tags, privacy)
        result["status"] = "published" if privacy == "public" else "pending_review"
    elif dry_run:
        log.info("Dry-run : aucun upload. Fichiers dans %s", run_dir)
    metadata.update(result)
    write_json(run_dir / "metadata.json", metadata)

    # Historique (pas en dry-run, pour ne pas « consommer » de sujet)
    if not dry_run:
        topics.add_to_history(cfg, {"question": script.question, "title": script.youtube_title,
                                    "video_id": result["video_id"], "short_id": result["short_id"],
                                    "status": result["status"], "next_episode": script.next_episode_teaser})
        # On met en tête la suite annoncée dans la vidéo pour tenir la promesse faite au spectateur
        ideas = resolve(cfg.get_path("topics.ideas_file", "data/idees.txt"))
        existing = ideas.read_text(encoding="utf-8") if ideas.exists() else ""
        if script.next_episode_teaser and script.next_episode_teaser not in existing:
            lines = existing.splitlines()
            header = [l for l in lines if l.startswith("#")]
            body = [l for l in lines if not l.startswith("#")]
            ideas.write_text("\n".join(header + [script.next_episode_teaser] + body).strip() + "\n", encoding="utf-8")

    # Fichier de sortie lu par GitHub Actions
    (run_dir.parent / "latest.json").write_text(json.dumps({"run_dir": str(run_dir), **metadata}, ensure_ascii=False, indent=2), encoding="utf-8")
    log.info("Terminé en %.0f s", (datetime.now(timezone.utc) - started).total_seconds())
    return {"run_dir": str(run_dir), **metadata}
