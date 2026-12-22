# Persos 2D (cartes) de la 1re minute de « la gravité s'inverse à minuit ». Temps calés sur minutage.json (T[i] = début
# de la réplique i, E[i] = sa fin) : quand la vraie voix arrivera, on régénère minutage.json et tout suit.
# Un perso = plusieurs cartes quand son état change franchement (debout → tête en bas), comme hero_dos / hero_face de la gare.
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, 'minutage.json')))
T = [l['t0'] for l in M['lignes']]; E = [l['t1'] for l in M['lignes']]; D = M['duree']
MINUIT = E[5]          # fin de « Trois. Deux. Un. »
AUBE = T[12]           # 6 h : la gravité revient
os.makedirs('/tmp/grav/p', exist_ok=True)
W = {'white': True, 'hairOnWhite': True}
def P(nom, jacket, hair=None, x=None, **k):
    o = {'jacket': jacket, 'pants': k.pop('pants', '#2a2f45')}
    if hair: o.update(hair)
    d = {'nom': nom, 'o': o, 'x': x or {}, 'opts': dict(W, **k.pop('opts', {})), 'graine': k.pop('graine', len(nom) * 7 % 31 + 1)}
    d.update(k); return d
def parle(i, marge=0.05):
    return [[T[i] + marge, E[i] - marge]]
HERO = ('#2f9a4a', {'hair': '#3a2416'}, {'strings': '#e8f4e8'})
LILA = ('#f2c12e', {'hair': '#3a2416'}, {'ponytail': True, 'lashes': True, 'clip': '#e8506a'})
GARN = ('#a85aa0', {'hair': '#d8d8de'}, {'bun': True, 'glasses': True, 'wrinkles': True, 'cardigan': True, 'lashes': True})
GERA = ('#1a2a5a', {'hat': 'cap', 'cap': '#1a2a5a'}, {'mustache': '#2a2a2a', 'topStyle': 'zip'})
PAPA = ('#2a4a7a', {'hair': '#3a2416'}, {'stubble': True, 'topStyle': 'zip'})
def hero(nom, **k): return P(nom, HERO[0], HERO[1], dict(HERO[2]), graine=1, **k)
def lila(nom, **k):
    d = P(nom, LILA[0], LILA[1], dict(LILA[2]), graine=3, pants='#3a5a9a', **k); d['o']['build'] = 'kid'; return d
pres = [
  # ---------------------------------------------------------------- scène 0 : la rue, 23 h 59 → minuit
  hero('hero_court', marche=2.6, marche_t=[[T[1], E[4]]], bras_d=[[0, 'repos'], [T[5] + 0.2, 'tend']],
       expr=[[0, 'nervous'], [T[3], 'scared'], [T[5], 'shock']]),
  hero('hero_pend', bras_g=[[0, 'victoire']], bras_d=[[0, 'tend']],      # tête en bas : bras_g levé = vers la poignée
       expr=[[0, 'shock'], [T[8], 'relief_open'], [T[10], 'nervous']]),
  lila('lila_court', marche=3.0, marche_t=[[T[1], E[2] + 0.3], [T[3] + 1.6, MINUIT]], tient=['glace', None],
       bras_g=[[0, 'gobelet']], bras_d=[[0, 'repos'], [T[2] - 0.2, 'bras_haut']], parle=parle(2),
       expr=[[0, 'content'], [T[2], 'talk'], [E[2], 'nervous'], [T[4], 'think']]),
  lila('lila_vole', geste=[[0, 'victoire'], [T[10] - 0.1, 'supplie']], parle=parle(8) + parle(10),
       expr=[[0, 'shock'], [T[8] - 0.2, 'laugh'], [T[10] - 0.15, 'cry_open']]),
  P('garnier', *GARN, tient=[None, 'arrosoir'], bras_d=[[0, 'gobelet']], parle=parle(4),   # l'arrosoir reste contre elle (bras tendu = bec coupé par le bord de la carte)
    bras_g=[[0, 'repos'], [T[4], 'pointe'], [E[4] + 0.1, 'paume'], [MINUIT - 0.3, 'tend']],
    expr=[[0, 'content'], [T[4] - 0.15, 'angry'], [MINUIT, 'shock'], [T[6] + 1.6, 'pained']], graine=5),
  # ---------------------------------------------------------------- scène 1 : la nuit chez Garnier, puis 6 h
  P('garnier_tire', *GARN, bras_g=[[0, 'repos']], bras_d=[[0, 'tend']], expr=[[0, 'pained']], graine=5),
  hero('hero_dort', bras_g=[[0, 'repos']], bras_d=[[0, 'repos']], expr=[[0, 'content']]),
  lila('lila_dort', bras_g=[[0, 'repos']], bras_d=[[0, 'repos']], expr=[[0, 'content']]),
  P('garnier_dort', *GARN, geste=[[0, 'bras_croises']], expr=[[0, 'content']], graine=5),
  P('gerard', *GERA, tient=['carnet', 'pen'], bras_g=[[0, 'repos'], [T[14] + 2.0, 'lit']], bras_d=[[0, 'repos'], [T[14] + 2.0, 'lit']],
    parle=parle(15), expr=[[0, 'stern'], [T[14] + 1.3, 'dazed'], [T[15] - 0.1, 'stern']], graine=9),
  lila('lila_matin', bras_d=[[0, 'repos'], [T[16] - 0.1, 'pointe']], bras_g=[[0, 'repos'], [T[16] - 0.1, 'poing']], parle=parle(16),
       expr=[[0, 'shock'], [T[14] + 1.4, 'sad'], [T[16] - 0.1, 'angry']]),
  hero('hero_matin', geste=[[0, 'repos'], [T[15] + 0.3, 'facepalm']], expr=[[0, 'tired'], [T[14] + 1.4, 'shock'], [T[15] + 0.3, 'nervous']]),
  # ---------------------------------------------------------------- scène 2 : la cuisine, 6 h 05
  P('papa', *PAPA, tient=[None, 'harnais'], bras_d=[[0, 'sangle']], bras_g=[[0, 'repos'], [T[21], 'paume']],
    marche=1.4, marche_t=[[T[17] + 0.5, T[17] + 2.4]], parle=parle(20),
    expr=[[0, 'tired'], [T[17] + 2.4, 'smile'], [T[19] + 1.0, 'think'], [T[20] - 0.1, 'smile'], [T[22] + 1.2, 'nervous'], [T[22] + 2.6, 'shock']], graine=11),
  lila('lila_cuisine', bras_d=[[0, 'repos'], [T[19], 'tend']], bras_g=[[0, 'repos']], parle=parle(19),
       expr=[[0, 'content'], [T[19], 'talk'], [E[19], 'smile'], [T[20] + 0.6, 'laugh'], [T[22] + 1.2, 'nervous'], [T[22] + 2.6, 'shock']]),
  hero('hero_cuisine', mode='sit', bras_g=[[0, 'repos']], bras_d=[[0, 'gobelet']], tient=[None, 'cafe'],
       expr=[[0, 'tired'], [T[17] + 2.4, 'smile'], [T[20] + 0.6, 'grin'], [T[22] + 1.2, 'think'], [T[22] + 2.6, 'shock']]),
]
# voisins accrochés aux poignées : debout avant minuit (bras tendu vers la poignée), tête en bas après
VOISINS = [('v_boulanger', '#f6f2ea', {'hair': '#1a1410'}, {'topStyle': 'shirt', 'mustache': '#1a1410'}),
           ('v_dame', '#e86a9a', {'hair': '#a0522d'}, {'longHair': True, 'lashes': True}),
           ('v_papi', '#6a8a4a', {'hair': '#e8e8ee'}, {'wrinkles': True, 'glasses': True}),
           ('v_ado', '#3a7ad0', {'hat': 'cap', 'cap': '#d8402f'}, {}),
           ('v_mere', '#d8783a', {'hair': '#2a1a12'}, {'bun': True, 'lashes': True}),
           ('v_chien', '#8a4ad0', {'hair': '#e0b050'}, {'hairStyle': 'curly'})]
loin = []
GAUCHE = {'v_papi', 'v_ado', 'v_chien'}   # façade gauche : la main qui tient la poignée est côté mur = l'AUTRE bras du dessin
for k, (n, j, h, x) in enumerate(VOISINS):
    g = n in GAUCHE; tient, libre = ('bras_g', 'bras_d') if g else ('bras_d', 'bras_g')
    loin.append(P(n + '_d', j, h, dict(x), **{tient: [[0, 'tend']], libre: [[0, 'repos'], [T[4], 'bouche' if k % 2 else 'repos']]},
                  expr=[[0, 'nervous'], [T[3] + 0.3 * k, 'scared' if k % 2 else 'shock']], graine=20 + k))
    loin.append(P(n + '_p', j, h, dict(x), **{libre: [[0, 'victoire']], tient: [[0, 'repos'], [T[6], 'bras_haut' if k % 2 else 'repos']]},
                  expr=[[0, 'shock'], [T[6] + 0.4 * k, ['laugh', 'tired', 'whistle', 'grin', 'smug', 'laugh'][k]]], graine=20 + k))
json.dump({'fps': 24, 'duree': D, 'echelle': 2, 'persos': pres}, open('/tmp/grav/p/pres.json', 'w'))
json.dump({'fps': 24, 'duree': D, 'echelle': 1, 'persos': loin}, open('/tmp/grav/p/loin.json', 'w'))
print(len(pres), len(loin), 'minuit', MINUIT, 'aube', AUBE)


# objets de la pluie de 6 h dessinés en 2D (style TOI : aplats + trait encre) → /tmp/grav/spr/*.png
def sprites(dst='/tmp/grav/spr'):
    from PIL import Image, ImageDraw
    os.makedirs(dst, exist_ok=True); INK = '#2b2470'
    for k, (fond, raie) in enumerate([('#e84a5f', '#fff4ec'), ('#3f8fd0', '#f2c12e'), ('#4aaf74', '#ffffff')]):
        im = Image.new('RGBA', (400, 400)); d = ImageDraw.Draw(im)
        pied = [(150, 40), (230, 40), (230, 230), (330, 290), (330, 360), (175, 370), (150, 330)]
        d.polygon(pied, fill=fond)
        for y in range(80, 230, 36):
            d.rectangle((150, y, 230, y + 16), fill=raie)
        d.rectangle((150, 40, 230, 62), fill='#ffffff' if k != 1 else raie)
        d.line(pied + [pied[0]], fill=INK, width=12, joint='curve')
        im.save(f'{dst}/chaussette{k}.png')
    for k, (poil, ventre) in enumerate([('#f29a3a', '#ffd9a0'), ('#5a5a6e', '#dcdce6')]):
        im = Image.new('RGBA', (500, 500)); d = ImageDraw.Draw(im)
        W = 12
        import math
        q = [(330 + 75 * math.cos(a), 280 - 85 * math.sin(a)) for a in [math.radians(-110 + 20 * i) for i in range(13)]]   # queue en crochet
        for w, c in ((46, INK), (26, poil)):
            d.line(q, fill=c, width=w, joint='curve'); x, y = q[-1]; r = w // 2; d.ellipse((x - r, y - r, x + r, y + r), fill=c)
        for (x0, y0, x1, y1) in [(150, 250, 80, 330), (330, 250, 400, 330), (190, 360, 150, 450), (300, 360, 340, 450)]:   # pattes écartées
            d.line((x0, y0, x1, y1), fill=INK, width=54); d.ellipse((x0 - 27, y0 - 27, x0 + 27, y0 + 27), fill=INK)
            d.line((x0, y0, x1, y1), fill=poil, width=34); d.ellipse((x0 - 17, y0 - 17, x0 + 17, y0 + 17), fill=poil)
            d.ellipse((x1 - 26, y1 - 26, x1 + 26, y1 + 26), fill=ventre, outline=INK, width=W)
        d.ellipse((160, 200, 340, 400), fill=poil, outline=INK, width=W)          # corps
        d.ellipse((205, 250, 295, 380), fill=ventre)
        for sx in (-1, 1):                                                          # oreilles
            ox = 250 + sx * 62; d.polygon([(ox - 40, 110), (ox + sx * 10, 30), (ox + 40, 100)], fill=poil, outline=INK, width=W)
            d.polygon([(ox - 20, 100), (ox + sx * 6, 55), (ox + 20, 96)], fill='#f6a0b0')
        d.ellipse((160, 70, 340, 230), fill=poil, outline=INK, width=W)          # tête
        for sx in (-1, 1):                                                          # grands yeux choqués + moustaches
            ex = 250 + sx * 40; d.ellipse((ex - 26, 112, ex + 26, 170), fill='#ffffff', outline=INK, width=8)
            d.ellipse((ex - 9, 132, ex + 9, 152), fill=INK)
            for dy in (-8, 8):
                d.line((250 + sx * 70, 190 + dy, 250 + sx * 125, 180 + dy * 2), fill=INK, width=5)
        d.ellipse((238, 176, 262, 214), fill='#7a1f2a', outline=INK, width=6)    # bouche « o »
        d.polygon([(240, 168), (260, 168), (250, 178)], fill='#f6708a')
        im.save(f'{dst}/chat{k}.png')


sprites()
