"""Écrit chN/montage.json et affiche le contenu de .github/blender_scene.json (images à rendre par décor), pour les chapitres 2 à 5.
python montage_chap.py ch4 [secousses.json]   (secousses.json facultatif : {"plan": [t0, t1, pixels]} en plus de celles d'ici)
À lancer APRÈS les vraies voix : les plans sont calés sur les mots, donc les images changent avec elles."""
import importlib.util, json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent
# petites secousses sur les chocs : plan → [début, fin (dans le plan), pixels]
SECOUSSE = {'ch2': {}, 'ch3': {}, 'ch4': {'aa3': [0, .3, 6], 'bb2': [0, .3, 6], 'jj3': [.05, .3, 6]}, 'ch5': {'l2': [0, .35, 16], 'k2': [0, .25, 6], 'zz2': [.1, .3, 6]}}


def ecrire(ch, plus=None):
    d = ICI / ch; sys.path.insert(0, str(ICI.parents[1])); sys.path.insert(0, str(d))
    sp = importlib.util.spec_from_file_location('temps', d / 'temps.py'); t = importlib.util.module_from_spec(sp); sp.loader.exec_module(t)
    noms = {p[2] for p in t.PLANS}; sec = {**SECOUSSE[ch], **(plus or {})}; assert set(sec) <= noms, set(sec) - noms
    plans = []
    for t0, s, n in t.PLANS:
        p = {'src': 'rendus/' + s, 'de': round(t0, 5), 'duree': round(t.FIN[n] - t0, 5)}
        if n in sec: p['secousse'] = sec[n]
        plans.append(p)
    rendus = {}
    for t0, s, n in t.PLANS:   # mêmes arrondis que montage_toi
        a, b = int(t0 * 24 + 1e-6) + 1, int((t.FIN[n] - 1e-4) * 24) + 1; v = rendus.setdefault(s, [])
        if v and a <= v[-1][1] + 1: v[-1][1] = max(b, v[-1][1])
        else: v.append([a, b])
    json.dump({'fps': 24, 'taille': [1920, 1080], 'finition': {'halo': .05, 'sat': 1.08, 'contraste': .12, 'net': .4}, 'plans': plans, 'habillage': getattr(t, 'HABILLAGE', [])}, open(d / 'montage.json', 'w'), ensure_ascii=False, indent=1)
    return {'name': f'dernier_humain_{ch}_images', 'dossier': f'scripts/blender/exemples/dernier_humain/{ch}', 'prep': ['python 2_persos.py'], 'rendus': rendus, 'chunks': 20, 'montage': 'montage.json'}


if __name__ == '__main__': print(json.dumps(ecrire(sys.argv[1], json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None)))
