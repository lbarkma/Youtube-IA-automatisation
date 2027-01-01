"""Longue finale sur GitHub : chapitres muets de la release rendus-3d mis bout à bout + son final, couleurs mises au format HD standard.

    python scripts/monter_longue.py .github/monter_longue.json     (voir .github/workflows/monter-longue.yml)
Refuse de déposer la vidéo si le son et l'image n'ont pas la même durée."""
import json, shutil, subprocess, sys
from pathlib import Path


def cmd(*a): return subprocess.run([str(x) for x in a], check=True, capture_output=True, text=True).stdout.strip()


def duree(f, piste):
    n, d = cmd('ffprobe', '-v', 'error', '-select_streams', piste, '-show_entries', 'stream=duration,nb_frames', '-of', 'csv=p=0', f).split(',')[:2]
    return float(n), d


def couleurs(f):
    """Couleurs au format HD standard (bt709, plage limitée), celui que YouTube attend. Les images Blender sortent en bt601 pleine plage :
    laissées telles quelles, un lecteur qui ignore l'étiquette décale les teintes et le contraste."""
    e = cmd('ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_range,color_space', '-of', 'default=nw=1', f)
    if 'color_range=tv' in e and 'color_space=bt709' in e: return ['-c:v', 'copy']
    plage, mat = 'pc' if 'color_range=pc' in e else 'tv', 'bt709' if 'color_space=bt709' in e else 'bt601'
    return ['-vf', f'scale=in_color_matrix={mat}:in_range={plage}:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,'
            'setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709', '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-r', '24']


if __name__ == '__main__':
    c = json.load(open(sys.argv[1])); t = Path('montage'); t.mkdir(exist_ok=True)
    for nom, src in c.get('joindre', {}).items(): shutil.copy(src, t / nom); cmd('gh', 'release', 'upload', 'rendus-3d', t / nom, '--clobber'); print('déposé', nom)
    if not c.get('images'): sys.exit()
    for n in c['images']: cmd('gh', 'release', 'download', 'rendus-3d', '-p', n, '-O', t / n, '--clobber'); print(n, *duree(t / n, 'v:0'))
    (t / 'liste.txt').write_text(''.join(f"file '{n}'\n" for n in c['images'])); out = t / c['nom']
    cmd('ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', t / 'liste.txt', '-i', c['son'], '-map', '0:v', '-map', '1:a', *couleurs(t / c['images'][0]), '-c:a', 'copy', '-map_metadata', '-1', '-movflags', '+faststart', out)
    v, a = duree(out, 'v:0'), duree(out, 'a:0'); print('image', v, 'son', a)
    assert abs(v[0] - a[0]) < .15, 'le son et les images ne durent pas pareil'
    cmd('ffmpeg', '-v', 'error', '-xerror', '-i', out, '-f', 'null', '-')   # relecture complète : aucune image abîmée
    cmd('gh', 'release', 'upload', 'rendus-3d', out, '--clobber'); print('déposé', c['nom'], out.stat().st_size // 1000000, 'Mo')
    if c.get('legere'):   # copie 720p pour téléphone : celle qu'on regarde en entier et qu'on envoie avant la sortie
        leg = t / c['legere']
        cmd('ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-vf', 'scale=-2:720:flags=lanczos', '-c:v', 'libx264', '-preset', 'medium', '-crf', '25', '-maxrate', '1800k', '-bufsize', '3600k', '-c:a', 'aac', '-b:a', '128k', '-map_metadata', '-1', '-movflags', '+faststart', leg)
        cmd('gh', 'release', 'upload', 'rendus-3d', leg, '--clobber'); print('déposé', c['legere'], leg.stat().st_size // 1000000, 'Mo')
