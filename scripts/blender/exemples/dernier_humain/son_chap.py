"""Son final d'un chapitre : voix + bruitages + musique + ambiances de chN/sons.py.
python son_chap.py ch3 <montage muet.mp4> <voix.wav> <sortie.mp4>
python son_chap.py ch3 --pistes <voix.wav> <dossier>      → dossier/ch3.mix.wav et ch3.fond.wav (le même sans la voix), pour 6_longue.py
python son_chap.py ch3 --essai sortie.wav      (sans voix ni image : vérifie que chaque mot cité existe et que rien ne tombe hors du chapitre)
Tout est calé sur les mots et les plans : le fichier sons.py ne change pas quand les vraies voix remplacent le minutage estimé."""
import importlib.util, subprocess, sys, tempfile
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS, son_toi as ST


def charger(ch):
    sys.path.insert(0, str(ICI / ch)); sp = importlib.util.spec_from_file_location('sons', ICI / ch / 'sons.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    D = m.D; assert all(-.2 <= b[0] < D for b in m.B), [b for b in m.B if not -.2 <= b[0] < D]; assert all(0 <= x['debut'] < x['fin'] <= D + .01 for x in m.MUS), m.MUS; assert all(0 <= a[0] < a[1] <= D + .01 for a in m.AMB), m.AMB
    m.B = [[max(0, b[0]), *b[1:]] for b in m.B]; pause = D - sum(x['fin'] - x['debut'] for x in m.MUS); return m, D, pause


if __name__ == '__main__':
    m, D, pause = charger(sys.argv[1]); sortie = sys.argv[-1]; print(f'{sys.argv[1]} : {len(m.B)} bruits, {len(m.MUS)} musiques, {pause:.0f} s sans musique sur {D:.0f}')
    if sys.argv[2] == '--essai':
        muet = tempfile.mkdtemp() + '/v.wav'; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', str(D), muet], check=True); ST.ecrire(FS.mixer(muet, D, m.B, m.AMB, m.MUS, 104), sortie); sys.exit()
    if sys.argv[2] == '--pistes':
        mix, fond = FS.mixer(sys.argv[3], D, m.B, m.AMB, m.MUS, 104, fond=True); [ST.ecrire(x, f'{sortie}/{sys.argv[1]}.{n}.wav') for n, x in (('mix', mix), ('fond', fond))]; sys.exit()
    src, voix = sys.argv[2:4]; son = tempfile.mkdtemp() + '/s.wav'; ST.ecrire(FS.mixer(voix, D, m.B, m.AMB, m.MUS, 104), son)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-i', son, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-map_metadata', '-1', '-movflags', '+faststart', '-shortest', sortie], check=True)
