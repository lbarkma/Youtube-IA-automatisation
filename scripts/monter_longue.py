"""Longue finale sur GitHub : chapitres muets de la release rendus-3d mis bout à bout + son final, image copiée sans perte.

    python scripts/monter_longue.py .github/monter_longue.json     (voir .github/workflows/monter-longue.yml)
Refuse de déposer la vidéo si le son et l'image n'ont pas la même durée."""
import json, shutil, subprocess, sys
from pathlib import Path


def cmd(*a): return subprocess.run([str(x) for x in a], check=True, capture_output=True, text=True).stdout.strip()


def duree(f, piste):
    n, d = cmd('ffprobe', '-v', 'error', '-select_streams', piste, '-show_entries', 'stream=duration,nb_frames', '-of', 'csv=p=0', f).split(',')[:2]
    return float(n), d


if __name__ == '__main__':
    c = json.load(open(sys.argv[1])); t = Path('montage'); t.mkdir(exist_ok=True)
    for nom, src in c.get('joindre', {}).items(): shutil.copy(src, t / nom); cmd('gh', 'release', 'upload', 'rendus-3d', t / nom, '--clobber'); print('déposé', nom)
    if not c.get('images'): sys.exit()
    for n in c['images']: cmd('gh', 'release', 'download', 'rendus-3d', '-p', n, '-O', t / n, '--clobber'); print(n, *duree(t / n, 'v:0'))
    (t / 'liste.txt').write_text(''.join(f"file '{n}'\n" for n in c['images'])); out = t / c['nom']
    cmd('ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', t / 'liste.txt', '-i', c['son'], '-map', '0:v', '-map', '1:a', '-c', 'copy', '-map_metadata', '-1', '-movflags', '+faststart', out)
    v, a = duree(out, 'v:0'), duree(out, 'a:0'); print('image', v, 'son', a)
    assert abs(v[0] - a[0]) < .15, 'le son et les images ne durent pas pareil'
    cmd('ffmpeg', '-v', 'error', '-xerror', '-i', out, '-f', 'null', '-')   # relecture complète : aucune image abîmée
    cmd('gh', 'release', 'upload', 'rendus-3d', out, '--clobber'); print('déposé', c['nom'], out.stat().st_size // 1000000, 'Mo')
