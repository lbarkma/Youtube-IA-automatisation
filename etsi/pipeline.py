"""Orchestration complète : sujet → script → voix → animation 2D → miniature → upload."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from . import topics
from .config import Config, resolve
from .models import AudioSegment, VideoScript
from .render import render_animated
from .scriptwriter import demo_script, write_script
from .thumbnail import make_concept_thumbnail
from .utils import log, slugify, write_json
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
    note = ("\n\nVidéo réalisée avec l'aide de l'IA (script et voix générés, animation créée par programme)."
            if lang == "fr" else "\n\nThis video was made with AI (script and voice generated, programmatic animation).")
    return desc + note


def copy_sheet(m: dict) -> str:
    """Fiche texte à copier-coller dans YouTube Studio pour une mise en ligne à la main."""
    sep = "\n" + "-" * 60 + "\n"
    short = ("SHORT (fichier short.mp4)" + sep +
             f"TITRE :\n{m['short_title']}\n\nDESCRIPTION :\n{m['short_description']}\n\n"
             f"TAGS (séparés par des virgules) :\n{', '.join(m['tags'])}\n")
    if not m.get("files", {}).get("long"):
        return short
    return (
        "VIDÉO LONGUE (fichier video_longue.mp4, miniature miniature.jpg)" + sep +
        f"TITRE :\n{m['title']}\n\nDESCRIPTION :\n{m['description']}\n\n"
        f"TAGS (séparés par des virgules) :\n{', '.join(m['tags'])}\n\n"
        "Dans YouTube Studio : coche « Contenu modifié ou synthétique : Oui » "
        "(voix générée par IA).\n\n\n"
        "SHORT (fichier short.mp4)" + sep +
        f"TITRE :\n{m['short_title']}\n\nDESCRIPTION :\n{m['short_description']}\n\n"
        "Short : « Contenu modifié ou synthétique » = Non.\n"
    )


def run_pipeline(cfg: Config, dry_run: bool = False, upload: bool = True, question: str | None = None,
                 output_root: str = "output", resume: str | None = None) -> dict:
    """resume : dossier d'un run déjà préparé (script, voix, SPEC, rendus) à terminer sans rien repayer."""
    lang = cfg["channel"]["language"]
    started = datetime.now(timezone.utc)
    prepare = os.environ.get("ETSI_STAGE") == "prepare"

    # 1. Sujet
    if resume:
        run_dir = Path(resume).resolve()
        question = json.loads((run_dir / "script.json").read_text(encoding="utf-8"))["question"]
    else:
        question = question or topics.choose_topic(cfg, dry_run=dry_run)
        run_dir = resolve(output_root) / f"{started:%Y%m%d-%H%M%S}-{slugify(question, 40)}"
    work = run_dir / "work"
    work.mkdir(parents=True, exist_ok=True)
    log.info("=== %s === (%s)", question, "DRY-RUN" if dry_run else "réel")

    # 2. Script
    if resume:
        script = VideoScript.model_validate_json((run_dir / "script.json").read_text(encoding="utf-8"))
        if os.environ.get("ETSI_REVOIR_PLANS") and script.scenes and not dry_run:
            # mêmes narration et voix (déjà payées), plans réécrits pour montrer ce que dit la voix
            from .scriptwriter import build_system, revise_shots

            (run_dir / "script_avant_plans.json").write_text(script.model_dump_json(indent=1), encoding="utf-8")
            revise_shots(cfg, script, build_system(cfg, long3d=True))
            write_json(run_dir / "script.json", script.model_dump())
    else:
        script = demo_script(cfg, question) if dry_run else write_script(cfg, question)
        write_json(run_dir / "script.json", script.model_dump())

    # 3. Voix off
    voice = get_voice(cfg, dry_run)
    shorts_only = bool(cfg.get_path("script.shorts_only", False)) or not script.scenes
    long_audio: list[AudioSegment] = ([] if shorts_only else
                                      narrate(voice, [s.narration for s in script.scenes], work / "audio", "long",
                                             cfg.get_path("voice.character_voices", {})))
    short_audio: list[AudioSegment] = narrate(voice, [s.narration for s in script.short_scenes], work / "audio", "short",
                                                 cfg.get_path("voice.character_voices", {}))

    # 4. Animation 2D par code (moteur etsi/anim) + mixage voix/musique
    long_res = None if shorts_only else render_animated(
        cfg, long_audio, [sc.shots for sc in script.scenes], [sc.keywords for sc in script.scenes],
        script.question, run_dir / "video_longue.mp4", work, vertical=False)
    short_res = render_animated(cfg, short_audio, [sc.shots for sc in script.short_scenes],
                                [sc.keywords for sc in script.short_scenes], script.question,
                                run_dir / "short.mp4", work, vertical=True)
    if prepare:
        write_json(resolve(output_root) / "latest.json", {"run_dir": str(run_dir)})
        log.info("Préparation terminée (script, voix, SPEC) : %s", run_dir)
        return {"run_dir": str(run_dir), "title": script.youtube_title, "video_id": None, "short_id": None,
                "status": "prepared"}
    if short_res["duration"] > 180:
        log.warning("La vidéo verticale dure %.0f s (> 3 min, limite des Shorts) : réduis script.short_max_seconds.",
                    short_res["duration"])

    # 6. Miniature + métadonnées
    from .anim import render_still

    tcfg = cfg.section("thumbnail")
    shot = script.thumbnail_shot.model_copy(deep=True)
    # Miniature « concept » qui se comprend sans le titre : plan large rendu en haute définition,
    # héros au centre, autres personnages autour avec leurs pensées dans des bulles, 1 à 3 mots en bas.
    shot.framing, shot.camera, shot.focus = "wide", "static", 0
    hero = [c for c in shot.chars if c.role == "hero"][:1]
    shot.chars = (hero + [c for c in shot.chars if c.role != "hero"])[:5]
    layout = {1: ["center"], 2: ["left", "right"], 3: ["center", "left", "right"],
              4: ["center", "far_left", "left", "right"], 5: ["center", "far_left", "left", "right", "far_right"]}
    positions = layout.get(len(shot.chars), ["center"])
    for c, pos in zip(shot.chars, positions):
        c.pos = pos
    shot.label = shot.big = shot.tag = shot.thought = ""
    thumb_bg = render_still(shot, work / "thumb_bg.jpg", 2560, 1440)
    thoughts = list(getattr(script, "thumbnail_thoughts", []) or [])
    thumb = make_concept_thumbnail(thumb_bg, script.thumbnail_text, run_dir / "miniature.jpg",
                                   positions[:len(shot.chars)], thoughts,
                                   tcfg.get("width", 1280), tcfg.get("height", 720), tcfg.get("font_size", 120))
    if tcfg.get("mode", "ai") == "ai" and getattr(script, "thumbnail_prompt", "") and os.environ.get("RUNWARE_API_KEY"):
        try:  # miniature illustrée par IA, la miniature dessinée reste en secours (miniature_moteur.jpg)
            from .thumbnail_ai import make_ai_thumbnail
            thumb.replace(run_dir / "miniature_moteur.jpg")
            thumb = make_ai_thumbnail(script.thumbnail_prompt, thoughts, script.thumbnail_other_label, work,
                                      run_dir / "miniature.jpg", tcfg.get("width", 1280), tcfg.get("height", 720))
        except Exception as exc:
            log.warning("Miniature IA impossible (%s) : on garde la miniature dessinée", exc)
            if not thumb.exists():
                (run_dir / "miniature_moteur.jpg").replace(thumb)
    description = build_description(script, long_res["scene_starts"] if long_res else [], lang)
    short_desc = (f"{script.question}\n\n" +
                  ("" if not long_res else
                   ("La version longue est sur la chaîne Ifstorm !\n\n" if lang == "fr" else "Long version on the channel!\n\n")) +
                  "#Shorts")
    short_title = script.short_title if "#shorts" in script.short_title.lower() else f"{script.short_title} #Shorts"
    metadata = {
        "question": script.question,
        "title": script.youtube_title,
        "description": description,
        "tags": script.tags,
        "short_title": short_title[:100],
        "short_description": short_desc,
        "next_episode": script.next_episode_teaser,
        "durations": {"long": round(long_res["duration"], 1) if long_res else 0, "short": round(short_res["duration"], 1)},
        "files": {"long": long_res["path"] if long_res else None, "short": short_res["path"], "thumbnail": str(thumb)},
        "dry_run": dry_run,
        "mode": cfg["publish"]["mode"],
    }

    # 7. Upload
    result = {"video_id": None, "short_id": None, "status": "generated"}
    manual = cfg["publish"]["mode"] == "manual"
    if manual and not dry_run:
        result["status"] = "manual_upload"
        log.info("Mode manual : pas d'upload API, tout est prêt pour une mise en ligne à la main dans %s", run_dir)
    elif upload and not dry_run:
        from .youtube import upload_video

        privacy = "public" if cfg["publish"]["mode"] == "auto" else "private"
        if long_res:
            result["video_id"] = upload_video(cfg, Path(long_res["path"]), script.youtube_title, description,
                                              script.tags, privacy, thumb)
        if cfg.get_path("publish.upload_short", True):
            result["short_id"] = upload_video(cfg, Path(short_res["path"]), metadata["short_title"], short_desc,
                                              script.tags, privacy, short=True)
        result["status"] = "published" if privacy == "public" else "pending_review"
    elif dry_run:
        log.info("Dry-run : aucun upload. Fichiers dans %s", run_dir)
    metadata.update(result)
    write_json(run_dir / "metadata.json", metadata)
    (run_dir / "a_copier.txt").write_text(copy_sheet(metadata), encoding="utf-8")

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
