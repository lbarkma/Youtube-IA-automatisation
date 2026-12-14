"""1re minute de TOI « Toutes les langues » refaite avec notre moteur, plan pour plan (coupes relevées sur la vraie vidéo)."""
import json, sys

CUTS = [0, 2.96, 4.48, 5.48, 7.52, 9.04, 10.0, 10.76, 11.44, 12.84, 13.64, 15.36, 16.52, 19.12, 22.24, 24.2, 26.56, 27.32,
        28.72, 29.44, 30.92, 33.08, 34.2, 36.68, 37.88, 39.36, 40.32, 41.2, 42.96, 45.6, 48.24, 49.28, 50.6, 52.08, 56.0, 61.4, 63.08, 64.9]

ROLES = {
    'hero': {'top': 'hoodie', 'color': '#2f5fe0', 'pants': '#2a3a6a', 'hair': 'bald', 'strings': '#7fd0ff', 'cheekRing': -1},
    'mom': {'top': 'puffer', 'color': '#e8762e', 'pants': '#3a3a4a', 'hair': 'long', 'hairColor': '#9a4e22', 'girl': True, 'earrings': True},
    'hostess': {'top': 'uniform', 'color': '#1e2a4a', 'tie2': '#1e2a4a', 'pants': '#1e2a4a', 'hair': 'bun', 'hairColor': '#141018', 'girl': True, 'neckScarf': '#d8282a', 'tall': 1.12},
    'hostess2': {'top': 'uniform', 'color': '#1e2a4a', 'tie2': '#1e2a4a', 'pants': '#1e2a4a', 'hair': 'bob', 'hairColor': '#141018', 'girl': True, 'neckScarf': '#f2c12e', 'tall': 1.1, 'earrings': True},
    'chef': {'top': 'shirt', 'color': '#2a2a30', 'pants': '#2a2a30', 'hair': 'spiky', 'hairColor': '#141018', 'headband': '#f4f4f4', 'tall': 1.1},
    'oma': {'top': 'cardigan', 'color': '#e8dcc0', 'inner': '#2a6a5a', 'pants': '#4a4a5a', 'hair': 'bob', 'hairColor': '#f2d27a', 'girl': True, 'acc': ['pearls']},
    'opa': {'top': 'shirt', 'color': '#d8c49a', 'pants': '#4a4a5a', 'hair': 'curly', 'hairColor': '#8a7a6a', 'glassesUp': True},
}
SPEC = {'empty_seats': [[0.46, 0], [0.46, 1.72], [0.46, 2.58], [0.94, 2.58], [1.42, 2.58], [0.46, 3.44], [0.94, 3.44], [1.42, 3.44]], 'real': True, 'exposure': 1.1, 'skin': 'beige', 'roles': ROLES, 'film': True, 'W': 1920, 'H': 1080, 'engine': '3d', 'look': 'toi',
        'captions': False, 'hide_title': True, 'lang': 'fr', 'grade': {'tintH': [0.02, 0.01, -0.02], 'sat': [1.0, 1.08, 1.04]}}

HERO = lambda act='clasp', expr='smug', **k: {'role': 'hero', 'pos': 'hero_seat', 'xz': [1.47, 0.05], 'action': act, 'expr': expr, **k}   # 14/12 Bryan : « collés serrés » → un peu plus d'écart
MOM = lambda act='clasp', expr='calm', **k: {'role': 'mom', 'pos': 'mom_seat', 'xz': [0.86, 0.05], 'action': act, 'expr': expr, **k}
HOST = lambda act='idle', expr='smile', **k: {'role': 'hostess', 'pos': 'hostess', 'xz': [0.12, -0.2], 'action': act, 'expr': expr, 'face_to': 'mom', **k}
HOST2 = lambda act='idle', expr='sly', **k: {'role': 'hostess2', 'pos': 'aisle_far', 'xz': [0.0, -1.05], 'action': act, 'expr': expr, 'yaw_deg': 20, **k}
CUP = [1.3, 0.755, 0.42]
JA1 = {'lang': 'ja', 'vo': 'あの青いパーカーの子、かわいいね。', 'vf': 'Il est mignon, le garçon au sweat bleu.', 'at': 0.1}


# 14/12 Bryan : persos trop figés vs TOI -> chaque perso assis change de geste pendant le plan (main au menton, cordons, bras croisés…)
POOLS = {'hero': ['fid_chin', 'fid_strings', 'chin', 'fid_rub', 'clasp'], 'mom': ['fid_cross', 'chin', 'fid_tap', 'hair', 'sit_talk'],
         'oma': ['fid_cross', 'sit_talk', 'chin'], 'opa': ['think', 'fid_rub', 'chin']}
KEEP = {'shock', 'reach', 'think', 'palms_low', 'wave', 'point'}


def act_seq(c, i, d):
    pool = POOLS.get(c.get('role'))
    if not pool or 'seq' in c or c.get('action') in KEEP or d < 1.3:
        return
    a0 = c.get('action', 'clasp'); n = 2 if d < 2.6 else 3
    picks = [p for p in pool[(i * 2 + len(c['role'])) % len(pool):] + pool if p != a0][:n - 1]
    c['seq'] = [[0, a0]] + [[round(d * (j + 1) / n, 2), p] for j, p in enumerate(picks)]


def shot(i, **k):
    s = {'start': CUTS[i], 'end': CUTS[i + 1], 'bg': 'airplane_real', 'framing': 'medium', 'focus': 0, 'camera': 'dolly', 'continuity': False}
    s.update(k)
    for c in s.get('chars', []):
        act_seq(c, i, s['end'] - s['start'])
    return s


S = [
    # 0  grue : vue en coupe au-dessus des nuages → descente jusqu'au héros et sa mère
    shot(0, framing='wide', camera='path', roof_until=1.35, set_cull=0, chars=[HERO(), MOM(), HOST(), HOST2()],
         cam_path=[{'t': 0, 'pos': [-1.3, 4.6, 4.6], 'look': [0.5, 0.5, -2.8], 'fov': 52}, {'t': 1, 'pos': [0.2, 1.3, 1.55], 'look': [1.15, 1.0, 0.0], 'fov': 46}]),
    # 1  gros plan héros contre le hublot (marque sur la joue)
    shot(1, chars=[HERO('clasp', 'smug'), MOM('fid_cross', 'calm'), HOST('talk', 'sly', xz=[0.22, -1.25], face_to='hostess2'), HOST2('idle', 'sly', xz=[-0.32, -1.25], face_to='hostess')], focus=0,
         cam_pos=[1.75, 1.22, 0.75], cam_look=[0.3, 1.3, -1.2], cam_fov=46, camera='push_far', set_cull=0.9),
    # 2  les deux de face
    shot(2, chars=[HERO(), MOM()], cam_pos=[1.12, 1.22, 1.05], cam_look=[1.2, 1.16, 0.05], cam_fov=40),
    # 3  par-dessus l'épaule de la mère : les deux hôtesses dans l'allée
    shot(3, chars=[MOM(), HOST('talk', 'sly', xz=[0.2, 1.5], face_to='hostess2'), HOST2('idle', 'sly', xz=[-0.36, 1.5], face_to='hostess')], focus=1,
         cam_pos=[0.62, 1.4, -1.75], cam_look=[0.0, 1.3, 1.6], cam_fov=42, camera='truck_left', truck=0.3, set_cull=1.7),
    # 4  gros plan hôtesse qui chuchote + bulle
    shot(4, chars=[HOST('talk', 'sly', xz=[0.1, 1.35], face_to=None, yaw_deg=150), HOST2('idle', 'sly', xz=[-0.08, 2.05], face_to='hostess')], cam_pos=[0.55, 1.5, 0.45], cam_look=[0.1, 1.55, 1.35], cam_fov=40, bubble=JA1, set_cull=0.9),
    # 5  bouteilles du chariot au premier plan, le héros derrière + même bulle
    shot(5, chars=[HERO('clasp', 'smug'), MOM(), HOST('talk', 'sly', xz=[0.05, 0.45], face_to='hero')], focus=2, cam_pos=[0.25, 1.32, 1.6], cam_look=[1.0, 1.25, 0.0], cam_fov=50, set_cull=1.25, bubble={**JA1, 'at': 0.0}),   # 14/12 Bryan : la bulle visait le vide → l'hôtesse qui parle est dans le plan, au premier plan comme chez TOI
    # 6-7  il baisse les yeux sur son sweat bleu
    shot(6, chars=[HERO('fid_strings', 'smug', flush=[[0.0, 'blush', 0.6], [0.3, 'blush', 1.0]]), MOM()], cam_pos=[1.25, 1.15, 0.95], cam_look=[1.35, 1.05, 0.05], cam_fov=40),
    shot(7, chars=[HERO('fid_strings', 'smile', flush=[[0.0, 'blush', 0.6], [0.3, 'blush', 1.0]]), MOM()], cam_pos=[1.32, 1.15, 0.85], cam_look=[1.42, 1.1, 0.05], cam_fov=40, camera='zoom_in'),
    # 8  plan large de face : la rangée de passagers, l'hôtesse dans l'allée
    shot(8, framing='wide', chars=[HOST('idle', 'smile', xz=[0.0, 1.6], yaw_deg=-15)], cam_pos=[0.2, 1.15, 3.6], cam_look=[0.0, 0.95, -0.6], cam_fov=55, set_cull=1.7),
    # 9  les deux de face, il sourit en coin
    shot(9, chars=[HERO('clasp', 'sly', flush=[[0.0, 'blush', 0.6], [0.3, 'blush', 1.0]]), MOM()], cam_pos=[1.12, 1.22, 1.05], cam_look=[1.2, 1.16, 0.05], cam_fov=40, camera='zoom_in'),
    # 10 l'hôtesse arrive à leur rangée avec le chariot
    shot(10, chars=[HOST('idle', 'smile', xz=[0.3, 0.35], face_to='hero'), MOM(), HERO()], focus=2, cam_pos=[1.75, 1.35, 1.25], cam_look=[0.8, 1.1, 0.1], cam_fov=50, set_cull=1.2),
    # 11 les deux, dossier au premier plan
    shot(11, chars=[HERO('clasp', 'smug', flush=[[0.0, 'blush', 0.6], [0.3, 'blush', 1.0]]), MOM()], cam_pos=[1.52, 1.2, 0.78], cam_look=[1.12, 1.1, 0.0], cam_fov=46, set_cull=1.0),
    # 12 il répond en japonais (bulle)
    shot(12, chars=[HERO('sit_talk', 'smug'), MOM(), HOST('idle', 'shock', xz=[0.0, 0.5], face_to='hero')], focus=0, cam_pos=[0.3, 1.38, 1.7], cam_look=[1.12, 1.22, 0.0], cam_fov=46, set_cull=1.6,
         bubble={'lang': 'ja', 'vo': 'ありがとう。お二人ともかわいいです。', 'vf': 'Merci. Vous aussi, toutes les deux.', 'at': 0.3}),
    # 13 la collègue passe du rose au rouge tomate
    shot(13, chars=[HOST2('idle', 'nervous', face_to=None, yaw_deg=-25, flush=[[0.2, 'red', 0.45], [1.4, 'red', 1.0]])], cam_pos=[0.4, 1.58, 0.3], cam_look=[0.0, 1.62, -1.05], cam_fov=40, camera='zoom_in'),
    # 14 la première devient écarlate, bouteille en main
    shot(14, chars=[HOST('idle', 'nervous', face_to='hero', holding='juice_bottle', turn=[[0, -0.8], [1.3, 0.15]], flush=[[0.0, 'red', 0.0], [1.6, 'red', 0.55], [2.6, 'red', 1.0]])], cam_pos=[0.8, 1.45, 1.15], cam_look=[0.1, 1.38, -0.2], cam_fov=44, set_cull=1.2, camera='orbit_left', orbit=0.5),   # TOI : elle tourne la tête vers lui, la caméra tourne autour, elle rougit peu à peu
    # 15 la mère verse le jus (comme TOI ; son bras dessiné est caché, c'est le bras 3D qui verse)
    shot(15, framing='insert', chars=[HERO('clasp', 'smug'), MOM()], focus=0, cam_pos=[1.32, 1.1, 1.2], cam_look=[1.25, 0.95, 0.3], cam_fov=44, set_cull=1.1,
         props3d=[{'kind': 'act_pour', 'pos': CUP, 'color': '#f2c230', 'sleeve': '#e8762e', 'owner': 'mom', 'at': 0.1, 'speed': 0.8}]),
    # 16 visage rouge qui continue de verser
    shot(16, chars=[HOST('idle', 'nervous', face_to='hero', flush=[[0.0, 'red', 1.0]])], cam_pos=[0.75, 1.45, 1.05], cam_look=[0.1, 1.42, -0.2], cam_fov=38, set_cull=1.2),
    # 17 ça déborde, il lève les mains
    shot(17, framing='insert', chars=[HERO('shock', 'shock'), MOM('clasp', 'shock')], focus=0, cam_pos=[1.32, 1.1, 1.2], cam_look=[1.25, 0.95, 0.3], cam_fov=44, set_cull=1.1,
         props3d=[{'kind': 'act_pour', 'pos': CUP, 'color': '#f2c230', 'sleeve': '#e8762e', 'owner': 'mom', 'at': -0.9, 'overflow': True, 'speed': 1.0}]),
    # 18 le pantalon trempé (vue d'en haut) ; la bouteille verse encore
    shot(18, framing='insert', chars=[HERO('shock', 'shock'), MOM('clasp', 'shock')], focus=0, cam_pos=[1.36, 1.08, 0.95], cam_look=[1.42, 0.72, 0.05], cam_fov=44, set_cull=1.1,
         props3d=[{'kind': 'act_pour', 'pos': CUP, 'color': '#f2c230', 'sleeve': '#e8762e', 'owner': 'mom', 'at': -3.0, 'overflow': True, 'speed': 1.0}]),
    # 19 la mère le dévisage, elle a repris la bouteille (TOI 0:29) et la garde ensuite (objets en continuité)
    shot(19, chars=[MOM('clasp', 'stern', face_to='hero', holding='juice_bottle'), HERO('clasp', 'nervous')], cam_pos=[1.05, 1.18, 1.25], cam_look=[1.15, 1.0, 0.05], cam_fov=48),
    # 20 « Depuis quand tu parles japonais, toi ? »
    shot(20, chars=[MOM('sit_talk', 'stern', face_to='hero'), HERO()], cam_pos=[0.85, 1.25, 0.85], cam_look=[0.98, 1.2, 0.05], cam_fov=38, camera='zoom_in'),
    # 21 l'hôtesse rouge s'enfuit dans l'allée, sa collègue entre au premier plan (TOI)
    shot(21, chars=[HOST('idle', 'nervous', face_to='hero', flush=[[0.0, 'red', 0.9]], path=[[0.35, [0.12, -0.2]], [1.12, [0.08, -1.25]]]), HOST2('idle', 'sly', xz=[0.95, -0.05], path=[[0.45, [0.95, -0.05]], [1.12, [0.62, -0.15]]], face_to='hostess')], cam_pos=[0.55, 1.4, 1.0], cam_look=[0.12, 1.45, -0.2], cam_fov=44),
    # 22 il regarde sa mère : « Depuis le jus de pomme, je crois. »
    shot(22, chars=[HERO('sit_talk', 'smug', face_to='mom'), MOM('clasp', 'stern')], cam_pos=[1.15, 1.22, 1.2], cam_look=[1.2, 1.12, 0.05], cam_fov=44),
    # 23 souvenir : la veille à Tokyo, restaurant
    shot(23, bg='izakaya_real', framing='wide', chars=[{'role': 'hero', 'pos': 'stool_a', 'action': 'clasp', 'expr': 'nervous'}, {'role': 'chef', 'pos': 'chef', 'action': 'idle', 'expr': 'stern'}], focus=0,
         cam_pos=[-2.6, 1.55, 0.9], cam_look=[0.6, 1.1, 0.4], cam_fov=50, camera='truck_right', truck=0.5),
    # 24 il montre son téléphone au serveur
    shot(24, bg='izakaya_real', chars=[{'role': 'hero', 'pos': 'stool_a', 'action': 'phone', 'expr': 'nervous'}, {'role': 'mom', 'pos': 'stool_b', 'action': 'clasp', 'expr': 'calm'}], focus=0,
         cam_pos=[0.25, 1.25, 1.15], cam_look=[0.2, 1.15, -0.1], cam_fov=42),
    # 25 la photo de poule
    shot(25, framing='insert', insert2d='phone_photo', insert_opts={'title': 'Photos'}, sleeve='#2f5fe0', chars=[]),
    # 26 le chef perplexe sous les menus
    shot(26, bg='izakaya_real', chars=[{'role': 'chef', 'pos': 'chef', 'action': 'think', 'expr': 'think'}], cam_pos=[0.1, 1.45, 0.3], cam_look=[0.2, 1.6, 1.3], cam_fov=46),
    # 27 dans l'avion, il prend la bouteille
    shot(27, chars=[HERO('clasp', 'smug', holding='juice_bottle'), MOM()], cam_pos=[1.12, 1.22, 1.05], cam_look=[1.2, 1.1, 0.05], cam_fov=42),
    # 28-29 gros plan bouteille : il lit les petits caractères
    shot(28, framing='insert', insert2d='bottle_label', chars=[], insert_opts={'side': 'front', 'sleeve': '#2f5fe0', 'txt': 'りんごジュース果汁100%'},
         bubble={'lang': 'ja', 'vo': 'りんごジュース 果汁100%', 'vf': 'Jus de pomme 100 %', 'at': 0.3, 'anchor': [0.36, 0.4, 0.02], 'pos': [0.58, 0.2]}),
    shot(29, framing='insert', insert2d='bottle_label', chars=[], insert_opts={'side': 'front', 'spin': [0.1, 0.9], 'sleeve': '#2f5fe0', 'txt': 'キャップ・ラベルはプラスチックボトルはペットボトル'},
         bubble={'lang': 'ja', 'vo': 'キャップはプラスチックごみへ', 'vf': 'Bouchon : poubelle du plastique', 'at': 0.95, 'anchor': [0.38, 0.6, 0.02], 'pos': [0.58, 0.3]}),
    # 30 il tend l'oreille
    shot(30, chars=[HERO('ear_tug', 'think'), MOM()], cam_pos=[1.2, 1.2, 0.9], cam_look=[1.35, 1.18, 0.05], cam_fov=38),
    # 31 deux rangs devant : le couple allemand de dos parmi les sièges
    shot(31, framing='wide', chars=[{'role': 'opa', 'pos': 'window', 'xz': [1.42, 1.77], 'action': 'fidget', 'expr': 'think'}, {'role': 'oma', 'pos': 'middle', 'xz': [0.94, 1.77], 'action': 'sit_talk', 'expr': 'tired'}], focus=0,
         cam_pos=[0.1, 1.42, 3.75], cam_look=[0.95, 1.1, 1.6], cam_fov=46, set_cull=0.3),
    # 32 gros plan : il cherche ses lunettes (sur sa tête), sa femme soupire
    shot(32, chars=[{'role': 'opa', 'pos': 'window', 'xz': [1.42, 1.77], 'action': 'think', 'expr': 'nervous'}, {'role': 'oma', 'pos': 'middle', 'xz': [0.94, 1.77], 'action': 'clasp', 'expr': 'tired', 'face_to': 'opa'}, HOST2('idle', 'smile', xz=[0.2, 1.3])], focus=0,
         cam_pos=[1.0, 1.22, 2.6], cam_look=[1.08, 1.17, 1.77], cam_fov=46, set_cull=0.8),
    # 33 sa femme lui explique (bulle allemand)
    shot(33, chars=[{'role': 'oma', 'pos': 'middle', 'xz': [0.94, 1.77], 'action': 'palms_low', 'expr': 'stern', 'face_to': 'opa'}, {'role': 'opa', 'pos': 'window', 'xz': [1.42, 1.77], 'action': 'think', 'expr': 'dazed', 'seq': [[0, 'think'], [1.3, 'ear_tug'], [2.7, 'wave']], 'faces': [[0, 'dazed'], [2.7, 'shock']]}], focus=0,
         cam_pos=[0.5, 1.3, 2.8], cam_look=[1.15, 1.16, 1.77], cam_fov=44, set_cull=1.25, camera='truck_right', truck=0.25,   # 14/12 TOI : plan moyen sur le couple, il porte la main à sa tête
         bubble={'lang': 'de', 'vo': 'Sie sind auf deinem Kopf!', 'vf': 'Elles sont sur ta tête !', 'at': 0.4, 'who': 'oma', 'pos': [0.03, 0.04]}),
    # 34 schéma : l'allemand, il comprend comme en français, il choisit la langue de sa réponse
    shot(34, framing='insert', insert2d='plane_side', chars=[], insert_opts={}, bubble={'lang': 'de', 'vo': 'Sie sind auf deinem Kopf!', 'vf': 'Elles sont sur ta tête !', 'at': 0.3, 'anchor': [0.3, 0.36, 0.03], 'pos': [0.33, 0.06]}),
    # 35 sa mère lui tend une serviette
    shot(35, chars=[MOM('reach', 'smug', face_to='hero'), HERO('clasp', 'nervous')], cam_pos=[1.12, 1.22, 1.05], cam_look=[1.2, 1.12, 0.05], cam_fov=42),
    # 36 « Commence par essuyer ton pantalon, monsieur. »
    shot(36, framing='insert', chars=[HERO('clasp', 'nervous', holding=None), MOM('clasp', 'smug')], focus=0, cam_pos=[1.36, 1.08, 0.95], cam_look=[1.38, 0.72, 0.1], cam_fov=46, set_cull=1.1, camera='zoom_out',
         props3d=[{'kind': 'act_pour', 'pos': CUP, 'color': '#f2c230', 'at': -6.0, 'overflow': True, 'done': True, 'puddle': 0.16}]),   # TOI : on finit sur la tablette trempée
]
for s in S:
    for c in s.get('chars', []):
        if c.get('face_to') is None: c.pop('face_to', None)
SPEC['shots'] = S
SPEC['duration'] = CUTS[-1]
json.dump(SPEC, open(sys.argv[1] if len(sys.argv) > 1 else '/tmp/avion/minute.json', 'w'), ensure_ascii=False, indent=1)
print(len(S), 'plans')
