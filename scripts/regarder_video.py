"""Fait regarder des vidéos à Gemini avec le skill Watch (voir .github/workflows/regarder-video.yml).

Usage : python scripts/regarder_video.py .github/regarder.json DOSSIER   → DOSSIER/NOM.regard.md par vidéo
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

WATCH = Path(__file__).resolve().parents[1] / '.claude/skills/watch/scripts/watch.py'
YOUTUBE = re.compile(r'^https://(www\.youtube\.com/(watch\?v=|shorts/)|youtu\.be/)[\w-]{11}$')


def commande(v, source):
    c = [sys.executable, str(WATCH), source, '--engine', 'gemini', '--question', v['question']]
    for cle, option in (('debut', '--start'), ('fin', '--end')):
        if v.get(cle):
            c += [option, str(v[cle])]
    return c


def source_locale(source):
    """Une adresse YouTube part telle quelle ; un nom de fichier est pris dans la release rendus-3d."""
    if YOUTUBE.match(source):
        return source
    if not re.fullmatch(r'[\w.-]+\.(mp4|webm|mov)', source):
        raise SystemExit(f'source refusée : {source} (adresse YouTube simple, ou fichier vidéo de la release rendus-3d)')
    subprocess.run(['gh', 'release', 'download', 'rendus-3d', '-p', source, '--clobber'], check=True)
    return source


def main(config, dossier):
    out = Path(dossier); out.mkdir(parents=True, exist_ok=True)
    rates = []
    for v in json.loads(Path(config).read_text(encoding='utf-8'))['videos']:
        assert re.fullmatch(r'[\w-]+', v['nom']), v['nom']
        r = subprocess.run(commande(v, source_locale(v['source'])), capture_output=True, text=True, env=os.environ)
        (out / f"{v['nom']}.regard.md").write_text(r.stdout + ('' if r.returncode == 0 else '\n' + r.stderr[-2000:]), encoding='utf-8')
        print('==', v['nom'], 'code', r.returncode); print(r.stdout[-6000:] or r.stderr[-1500:])
        if r.returncode or '(from Gemini)' not in r.stdout:
            rates.append(v['nom'])
    if rates:
        raise SystemExit('Pas de réponse de Gemini pour : ' + ', '.join(rates))


if __name__ == '__main__':
    main(*sys.argv[1:3])
