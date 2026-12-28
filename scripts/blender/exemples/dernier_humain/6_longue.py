"""La longue entière : 5 chapitres d'images + son de chaque chapitre → une vidéo, un seul réglage de volume (−14 LUFS, crêtes ≤ −1,5 dB).

    python 6_longue.py <images> <voix> <sortie>
images : min1.mp4, ch2.mp4 … (montages muets) ; voix : min1/voix.wav, ch2/voix.wav … (1_assembler.py)
→ sortie/longue.mp4, fond.m4a (même durée, sans aucune voix) et repliques.json (début, fin, personnage, texte), pour les autres langues.
Chaque chapitre est d'abord ramené au même volume : le spectateur n'entend pas de marche entre deux chapitres."""
import json, re, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
ICI = Path(__file__).resolve().parent; CH = ('min1', 'ch2', 'ch3', 'ch4', 'ch5'); FPS = 24
ff = lambda *a: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *map(str, a)], check=True)
lufs = lambda f: float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-i', str(f), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])


def lire(f):
    with wave.open(str(f)) as w: return np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).astype(np.float32) / 32768, w.getframerate()


def images(f):
    return int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout.strip().strip(','))


if __name__ == '__main__':
    im, voix, out = map(Path, sys.argv[1:4]); out.mkdir(parents=True, exist_ok=True); tmp = Path(tempfile.mkdtemp()); P = [subprocess.Popen([sys.executable, str(ICI / 'son_chap.py'), c, '--pistes', str(voix / c / 'voix.wav'), str(tmp)]) for c in CH]
    assert not any([p.wait() for p in P]); mix, fond, rep, t = [], [], [], 0.
    for c in CH:
        n = images(im / f'{c}.mp4'); g = 10 ** ((-17 - lufs(tmp / f'{c}.mix.wav')) / 20); d = json.load(open(ICI / c / 'minutage.json'))
        assert abs(n / FPS - d['duration']) < .1, (c, n / FPS, d['duration'], 'les images ne correspondent pas au minutage')
        for L, k in ((mix, 'mix'), (fond, 'fond')):
            x, sr = lire(tmp / f'{c}.{k}.wav'); N = round(n / FPS * sr); L.append(np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N] * g)   # le son dure exactement comme les images
        rep += [dict(chapitre=c, qui=l['who'], texte=l['text'], debut=round(t + l['start'], 3), fin=round(t + l['end'], 3)) for l in d['lines']]; t += n / FPS
    for k, L in (('mix', mix), ('fond', fond)): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', str(tmp / f'{k}.wav')], input=np.concatenate(L).tobytes(), check=True)
    lim = lambda g: f'volume={g:.2f}dB,aresample=192000,alimiter=limit=.78:level=false:attack=2:release=60,aresample=48000'; g = 3.
    for _ in range(3): ff('-i', tmp / 'mix.wav', '-af', lim(g), tmp / 'm.wav'); g += -14 - lufs(tmp / 'm.wav')   # même gain pour le fond : il reste juste sous les voix des autres langues
    ff('-i', tmp / 'mix.wav', '-af', lim(g), tmp / 'm.wav'); ff('-i', tmp / 'fond.wav', '-af', lim(g), '-c:a', 'aac', '-b:a', '256k', out / 'fond.m4a')
    (tmp / 'l.txt').write_text(''.join(f"file '{(im / f'{c}.mp4').resolve()}'\n" for c in CH))
    ff('-f', 'concat', '-safe', '0', '-i', tmp / 'l.txt', '-i', tmp / 'm.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-map_metadata', '-1', '-movflags', '+faststart', out / 'longue.mp4')
    json.dump(rep, open(out / 'repliques.json', 'w'), ensure_ascii=False, indent=1); print(round(t, 2), 's', len(rep), 'répliques', lufs(out / 'longue.mp4'), 'LUFS, gain', round(g, 2))
