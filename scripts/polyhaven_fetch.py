"""Télécharge des modèles 3D, textures PBR et ciels HDRI libres (CC0, polyhaven.com) pour le moteur des longues
(décors réalistes comme la chaîne TOI). Lancé par .github/workflows/polyhaven.yml (polyhaven est bloqué dans le
conteneur de Claude) ; le résultat est publié en « release » GitHub (polyhaven-assets) que le rendu télécharge.

Liste : etsi/anim3d/polyhaven.json  {"models": [...], "textures": [...], "hdris": [...], "texture_keywords": {...}}
Sortie : out/ph/models/<id>/<id>.gltf (+ .bin + textures 1k), out/ph/textures/<id>/{diff,nor,rough}.jpg,
         out/ph/hdri/<id>.hdr (2k), out/ph/catalog.json (tous les assets disponibles, pour en choisir d'autres).
"""
import json, os, sys, time, concurrent.futures as cf
import requests

API = 'https://api.polyhaven.com'
H = {'User-Agent': 'etsi-anim3d/1.0'}
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/ph'
CFG = json.load(open('etsi/anim3d/polyhaven.json'))

def get(url, tries=4):
    for i in range(tries):
        try:
            r = requests.get(url, headers=H, timeout=60)
            if r.status_code == 200: return r
        except Exception as e:
            print('retry', url, e)
        time.sleep(2 + i * 3)
    raise RuntimeError('échec ' + url)

def save(url, path):
    if os.path.exists(path): return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(get(url).content)

def model(mid, res='1k'):
    f = get(f'{API}/files/{mid}').json()
    g = f.get('gltf', {}).get(res) or f.get('gltf', {}).get('2k')
    if not g: print('pas de gltf', mid); return
    g = g['gltf']; d = f'{OUT}/models/{mid}'
    save(g['url'], f'{d}/{mid}.gltf')
    for rel, inc in g.get('include', {}).items(): save(inc['url'], f'{d}/{rel}')
    print('modèle', mid)

def texture(tid, res='1k'):
    f = get(f'{API}/files/{tid}').json(); d = f'{OUT}/textures/{tid}'
    want = {'Diffuse': 'diff', 'nor_gl': 'nor', 'Rough': 'rough', 'AO': 'ao'}
    for k, name in want.items():
        m = f.get(k, {}).get(res, {}).get('jpg') or f.get(k, {}).get(res, {}).get('png')
        if m: save(m['url'], f'{d}/{name}.' + m['url'].rsplit('.', 1)[1])
    print('texture', tid)

def hdri(hid, res='2k'):
    f = get(f'{API}/files/{hid}').json()
    h = f['hdri'].get(res) or f['hdri']['1k']
    save(h['hdr']['url'], f'{OUT}/hdri/{hid}.hdr')
    # aperçu tonemappé (jpg) pour choisir les ciels sans ouvrir de .hdr
    try: save(f'https://cdn.polyhaven.com/asset_img/thumbs/{hid}.png?width=512', f'{OUT}/hdri/{hid}_thumb.png')
    except Exception: pass
    print('hdri', hid)

os.makedirs(OUT, exist_ok=True)
cat = {t: get(f'{API}/assets?t={t}').json() for t in ('models', 'textures', 'hdris')}
json.dump({t: {k: {'name': v.get('name'), 'categories': v.get('categories'), 'tags': v.get('tags')} for k, v in d.items()} for t, d in cat.items()},
          open(f'{OUT}/catalog.json', 'w'), ensure_ascii=False)

textures = list(CFG.get('textures', []))
for kw, n in CFG.get('texture_keywords', {}).items():   # ex. {"plaster": 3} : les 3 premières textures dont le nom/les catégories contiennent « plaster »
    hits = [k for k, v in cat['textures'].items() if kw in k or kw in ' '.join(v.get('categories', []) + v.get('tags', []))]
    textures += hits[:n]
hdris = list(CFG.get('hdris', []))
for kw, n in CFG.get('hdri_keywords', {}).items():
    hits = [k for k, v in cat['hdris'].items() if kw in ' '.join(v.get('categories', []) + v.get('tags', []) + [k])]
    hdris += hits[:n]

jobs = [(model, m) for m in CFG.get('models', []) if m in cat['models']] + [(texture, t) for t in dict.fromkeys(textures) if t in cat['textures']] + [(hdri, h) for h in dict.fromkeys(hdris) if h in cat['hdris']]
missing = [m for m in CFG.get('models', []) if m not in cat['models']]
if missing: print('inconnus :', missing)
with cf.ThreadPoolExecutor(6) as ex:
    for fut in cf.as_completed([ex.submit(fn, a) for fn, a in jobs]):
        try: fut.result()
        except Exception as e: print('ERREUR', e)
json.dump({'models': sorted(os.listdir(f'{OUT}/models')) if os.path.isdir(f'{OUT}/models') else [],
           'textures': sorted(os.listdir(f'{OUT}/textures')) if os.path.isdir(f'{OUT}/textures') else [],
           'hdris': sorted(x[:-4] for x in os.listdir(f'{OUT}/hdri') if x.endswith('.hdr')) if os.path.isdir(f'{OUT}/hdri') else []},
          open(f'{OUT}/index.json', 'w'), indent=1)
print('fini')
