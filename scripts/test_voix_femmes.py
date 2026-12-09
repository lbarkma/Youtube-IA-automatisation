"""09/12 : avant / après des voix féminines (mère [FA], fille [F]) sur des répliques réelles des Shorts.
Avant = etsi/voice_old.py (copie de main : Anna/Philippine, débit 0,9) ; après = etsi/voice.py.
Montage identique à render_animated (tighten_segment 0,18 s + 0,05 s entre scènes)."""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from etsi.config import load_config  # noqa: E402
from etsi.render import build_voice_track  # noqa: E402

LINES = [
    "On frappe. « [FA:doux] Mon cœur, je t'ai fait ton petit-déj avant de partir. » Il y a un an, tu lui avais claqué la porte au nez.",
    "« Maman, demain matin, tu vas faire cette prise de sang. » « [FA:triste] Pas le temps, mon cœur. Je fais la nuit, sinon on paie pas le loyer. »",
    "« [FA] Viens, mon chéri. On rentre. » Mais ce n'est pas ta mère qui sourit.",
    "Ta petite sœur hurle derrière la porte. « [F:peur] Ouvre ! Il y a quelqu'un dans le jardin ! »",
]


def run(mod_name: str, tag: str, out_dir: Path):
    cfg = load_config()
    mod = importlib.import_module(mod_name)
    voice = mod.get_voice(cfg, dry_run=False)
    segs = mod.narrate(voice, LINES, out_dir / tag, tag)
    tight = [mod.tighten_segment(s, out_dir / tag / f"tight_{i}.mp3", 0.18) for i, s in enumerate(segs)]
    track, _ = build_voice_track(tight, 0.05, out_dir / tag, tag)
    import subprocess
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(track), "-b:a", "160k", str(out_dir / f"{tag}.mp3")], check=True)


if __name__ == "__main__":
    out = Path("voix_test")
    out.mkdir(exist_ok=True)
    run("etsi.voice_old", "avant", out)
    run("etsi.voice", "apres", out)
