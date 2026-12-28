"""Prépare le minutage d'un Short Blender fait main à partir de la préparation du CI (rendu-3d-parallele, audio_only).

  python scripts/blender/prep_short.py NAME.minutage.json NAME.plan.spec.json sortie_dir
→ sortie_dir/minutage.json : {duration, lines: [{who, text, start, end, words: [{word, start, end}]}]}
  sortie_dir/env.json      : enveloppe de toutes les voix (0-1, 30 valeurs/s) pour les bouches et sourcils
  sortie_dir/captions.json : sous-titres du CI (groupes de mots minutés)
"""
import json, os, re, sys

mn, spec_p, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
M = json.load(open(mn)); S = json.load(open(spec_p))
caps = S.get('words', [])
lines = []
for l in M:
    a, b = float(l['t']), float(l['t']) + float(l['dur'])
    ws = []
    for c in caps:
        if c['s'] >= a - 0.05 and c['s'] < b - 0.02:
            toks = c['w'].split()
            tot = sum(len(t) for t in toks) or 1
            t = c['s']
            for tk in toks:
                d = (c['e'] - c['s']) * len(tk) / tot
                ws.append({'word': tk, 'start': round(t, 3), 'end': round(t + d, 3)}); t += d
    lines.append({'who': l['who'], 'text': re.sub(r'\[[^\]]*\]\s*', '', l['text']), 'start': a, 'end': b, 'words': ws})
dur = float(S.get('duration') or (lines[-1]['end'] + 1.0))
json.dump({'duration': dur, 'lines': lines}, open(os.path.join(out, 'minutage.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(caps, open(os.path.join(out, 'captions.json'), 'w'), ensure_ascii=False)
env = [0.0] * int(dur * 30 + 2)
for who, sp in (S.get('speech') or {}).items():
    e = sp.get('env', ''); fps = float(sp.get('fps', 25)); t0 = float(sp.get('t0', 0))
    for i in range(len(env)):
        k = int((i / 30 - t0) * fps)
        if 0 <= k < len(e) and e[k].isdigit():
            env[i] = max(env[i], int(e[k]) / 9)
json.dump(env, open(os.path.join(out, 'env.json'), 'w'))
print(f'{len(lines)} répliques, {sum(len(l["words"]) for l in lines)} mots, {dur:.2f} s, voix active {sum(v > 0.5 for v in env) / 30:.1f} s')
