"""Découpe / recolle l'export du moteur (export_blender.js) pour le faire sur plusieurs machines.

  python scripts/blender/fusion_export.py parts <spec.json> <t0> <t1> <fps> <n>   → JSON [[a, b], …] coupé aux changements de plan
  python scripts/blender/fusion_export.py fusion <sortie> <part1> <part2> …        → un seul export (images à la suite)

Chaque morceau commence au début d'un plan (le moteur construit chaque plan à neuf : même résultat que d'un seul tenant).
"""
import json, os, shutil, sys


def parts(spec, t0, t1, fps, n):
    S = json.load(open(spec))
    t1 = min(t1, S['duration'])
    cuts = sorted(sh['start'] for sh in S['shots'] if t0 < sh['start'] < t1)
    total = t1 - t0
    out, a = [], t0
    for k in range(1, n):
        want = t0 + total * k / n
        c = min(cuts, key=lambda x: abs(x - want), default=None)
        if c is not None and c > a + 1.0 and c < t1 - 1.0:
            # coupe sur une image entière (même grille d'images que l'export d'un seul tenant)
            c = t0 + round((c - t0) * fps) / fps
            out.append([a, c]); a = c
    out.append([a, t1])
    return out


def fusion(dst, srcs):
    os.makedirs(os.path.join(dst, 'sets'), exist_ok=True)
    os.makedirs(os.path.join(dst, 'props'), exist_ok=True)
    os.makedirs(os.path.join(dst, 'calque'), exist_ok=True)
    scene = None
    seen_shots = set()
    for src in srcs:
        s = json.load(open(os.path.join(src, 'scene.json')))
        off = 0 if scene is None else len(scene['frames'])
        if scene is None:
            scene = dict(s, frames=[], shots=[], ghosts=[])
        scene['t1'] = s['t1']
        scene['frames'] += s['frames']
        for sh in s['shots']:
            if sh['i'] not in seen_shots:
                seen_shots.add(sh['i']); scene['shots'].append(sh)
        g0 = {tuple(g[:2]) for g in scene['ghosts']}
        scene['ghosts'] += [g for g in s.get('ghosts', []) if tuple(g[:2]) not in g0]
        for sub in ('sets', 'props'):
            for f in os.listdir(os.path.join(src, sub)):
                d = os.path.join(dst, sub, f)
                if not os.path.exists(d):
                    shutil.copy(os.path.join(src, sub, f), d)
        cd = os.path.join(src, 'calque')
        if os.path.isdir(cd):
            for f in os.listdir(cd):
                i = int(f.split('.')[0])
                shutil.copy(os.path.join(cd, f), os.path.join(dst, 'calque', f'{i + off:04d}.png'))
        print(f'{src} : {len(s["frames"])} images (à partir de {off + 1})')
    json.dump(scene, open(os.path.join(dst, 'scene.json'), 'w'))
    print(f'fusion : {len(scene["frames"])} images, {len(scene["shots"])} plans')


if __name__ == '__main__':
    if sys.argv[1] == 'parts':
        print(json.dumps(parts(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]))))
    else:
        fusion(sys.argv[2], sys.argv[3:])
