"""Objets 3D de la longue « vendre tes défauts » : les défauts vivants dans leur bocal. Le reste (billets, animer, montrer) vient de exemples/peur/objets.py."""
import importlib.util, math, os

import numpy as np

_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'peur', 'objets.py'); _s = importlib.util.spec_from_file_location('objets_peur', _f); OP = importlib.util.module_from_spec(_s); _s.loader.exec_module(OP)
montrer, bouger, saute, decalque, dessin, tas_billets, billet = OP.montrer, OP.bouger, OP.saute, OP.decalque, OP.dessin, OP.tas_billets, OP.billet
from decor_maison_campagne import boite, cylindre, tuyau, uni
from decor_salon_noel import boule
from decor_village import groupe, noms


def retard(pos=(0, 0, 0), ech=1.0, cap=0):
    """Ton retard : une petite boule violette essoufflée, langue pendante, une goutte de sueur et deux petites pattes. Origine = sous les pattes, ~20 cm de haut."""
    av = noms(); v = uni('#9a5ae0', .55, 0, .10); f = uni('#7a3fc4', .6); bl = uni('#ffffff', .25, 0, .15); n = uni('#22183a', .3)
    boule('re_c', (0, 0, .105), .092, v, (1.08, .92, 1.0), 32); [boule('re_o', (s * .062, .0, .188), .026, v, (.8, .6, 1.5), 16) for s in (-1, 1)]; boule('re_v', (0, -.030, .085), .066, uni('#b98af0', .6, 0, .08), (1.0, .85, .85), 24)
    for s in (-1, 1):   # yeux fatigués : la paupière tombe
        boule('re_y', (s * .036, -.072, .135), .028, bl, (1, .6, 1.1), 20); boule('re_p', (s * .034, -.089, .130), .012, n, (1, .5, 1), 14); boule('re_l', (s * .036, -.074, .147), .029, v, (1.06, .68, .75), 18); boule('re_j', (s * .062, -.074, .094), .014, uni('#ff8fc0', .7), (1, .4, .7), 12)
        boule('re_f', (s * .046, -.030, .014), .026, f, (1.1, 1.5, .55), 14); tuyau('re_b', [(s * .084, -.018, .098), (s * .098, -.050, .072), (s * .084, -.078, .050)], .013, v, 10); boule('re_q', (s * .082, -.080, .046), .019, f, seg=14)
    boule('re_m', (0, -.091, .088), .022, uni('#5a1e3a', .6), (1.1, .4, .9), 18); boule('re_t', (.004, -.103, .066), .015, uni('#ff6f8f', .4), (.95, .5, 1.6), 16); boule('re_g', (.088, -.050, .160), .011, uni('#8fd8ff', .1, 0, .25), (1, 1, 1.5), 12)
    o = groupe('retard', av, pos, cap); o.scale = (ech,) * 3; return o


def souffle_court(o, f, a, b, ech=1.0, rythme=2.6, force=.07):
    """La petite bête halète entre a et b : elle se tasse et regonfle (rythme = respirations par seconde)."""
    for i in range(int(f.t(a) * f.fps) + 1, int(f.t(b) * f.fps) + 2): u = math.sin(2 * math.pi * rythme * i / f.fps); o.scale = (ech * (1 - force * .6 * u), ech * (1 - force * .6 * u), ech * (1 + force * u)); o.keyframe_insert('scale', frame=i)


def mot_proprio():
    """Le mot du propriétaire, plein cadre : gros feutre rouge, lignes qui montent, scotch. Rend le chemin de l'image."""
    from PIL import Image, ImageDraw, ImageFilter
    from decor_hall_gare import _font
    im = Image.new('RGBA', (1400, 1050), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon([(24, 40), (1372, 22), (1380, 1022), (18, 1032)], fill='#fffdf2', outline='#2b2470', width=12); [d.line([(60, y), (1340, y - 6)], fill='#d4e4f6', width=4) for y in range(150, 1000, 82)]; R = '#e01e2e'
    for t, s, y, a in (('2 000 € DE LOYER', 138, 200, 2), ('LUNDI MIDI', 210, 440, 3), ('OU JE CHANGE', 128, 690, 2), ('LA SERRURE !', 150, 860, 1)):
        c = Image.new('RGBA', (1400, 320), (0, 0, 0, 0)); ImageDraw.Draw(c).text((700, 160), t, font=_font(s), fill=R, anchor='mm', stroke_width=3, stroke_fill=R); c = c.rotate(a, resample=Image.BICUBIC); im.alpha_composite(c, (0, y - 160))
    d = ImageDraw.Draw(im); d.line([(330, 556), (1080, 530)], fill=R, width=20); d.line([(380, 584), (1030, 562)], fill=R, width=14); d.polygon([(560, 0), (850, 0), (844, 84), (566, 88)], fill=(255, 226, 130, 235))
    p = os.path.join(OP.TMP, 'mot_proprio.png'); os.makedirs(OP.TMP, exist_ok=True); im.save(p); return p


def rangees_billets(pos, rangees=2, par=7, large=.25, cap=0):
    """Des billets bien étalés en éventail sur un comptoir, comme on compte une grosse somme devant quelqu'un."""
    g = np.random.default_rng(5); av = noms()
    for j in range(rangees):
        for i in range(par): billet('rb', ((i - (par - 1) / 2) * large * .36, (j - (rangees - 1) / 2) * large * .60, .004 + .0035 * i + .001 * j), (0, -1.2, g.uniform(-4, 4) + (i - par / 2) * 1.5), large)
    return groupe('rangees', av, pos, cap)


# ---------------------------------------------------------------- 30/12 : les quatre autres défauts, vivants (origine = sous les pattes ; même taille que « retard »)
def _oeil(x, y, z, r, regard=(0, 0), paupiere=None):
    boule('de_y', (x, y, z), r, uni('#ffffff', .22, 0, .18), (1, .6, 1.08), 24); boule('de_p', (x + regard[0] * r, y - r * .50, z + regard[1] * r), r * .48, uni('#22183a', .25), (1, .5, 1.05), 16); boule('de_r', (x + regard[0] * r - r * .16, y - r * .72, z + regard[1] * r + r * .20), r * .13, uni('#ffffff', .2, 0, .8), seg=8)
    if paupiere: boule('de_l', (x, y - r * .02, z + r * .26), r * 1.05, uni(paupiere, .6), (1.04, .66, .84), 20)


def mefiance(pos=(0, 0, 0), ech=1.0, cap=0, plisse=False):
    """Ta méfiance : verte, deux yeux immenses qui regardent de côté, deux petites mains prêtes à tout vérifier. plisse = elle ferme les yeux à moitié."""
    av = noms(); v, f = uni('#4fc05a', .55, 0, .10), uni('#36963f', .6); boule('me_c', (0, 0, .085), .080, v, (1.0, .88, 1.05), 32); boule('me_v', (0, -.028, .062), .055, uni('#a8ec9a', .6, 0, .08), (1, .85, .8), 24)
    for s in (-1, 1):
        _oeil(s * .054, -.058, .152, .050, (.34, .02), '#3aa446' if plisse else None); boule('me_s', (s * .052, -.092, .206 if not plisse else .190), .030, f, (1.25, .4, .30), 14); boule('me_f', (s * .040, -.026, .012), .024, f, (1.1, 1.5, .55), 14)
        tuyau('me_b', [(s * .074, -.020, .080), (s * .098, -.045, .096), (s * .088, -.080, .112)], .011, v, 10); boule('me_m', (s * .086, -.086, .116), .018, f, seg=14)
    boite('me_g', (-.020, -.087, .072), (.020, -.080, .079), uni('#22183a', .4), .003); tuyau('me_a', [(0, 0, .165), (.004, -.004, .225), (.022, -.008, .245)], .006, f, 8); boule('me_a2', (.026, -.008, .248), .013, uni('#ffd23a', .4), seg=12)
    o = groupe('mefiance', av, pos, cap); o.scale = (ech,) * 3; return o


def de(pos=(0, 0, 0), n=5, coul='#e8203a', ech=1.0, cap=0):
    """Un dé qui a des pattes et une bouche ravie (tes paris : il y en a deux, qui sautent partout)."""
    av = noms(); b, p = uni('#fffdf6', .3, 0, .10), uni(coul, .35); a, z0 = .058, .040; boite('dd_c', (-a, -a, z0), (a, a, z0 + 2 * a), b, .016); zc = z0 + a; F = {3: [(-1, 1), (0, 0), (1, -1)], 5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)], 2: [(-1, 1), (1, -1)], 6: [(s, t) for s in (-1, 1) for t in (-1, 0, 1)]}
    [boule('dd_h', (x * .030, y * .030, z0 + 2 * a), .011, p, (1, 1, .35), 12) for x, y in F[n]]; [boule('dd_d', (a, x * .030, zc + y * .030), .011, p, (.35, 1, 1), 12) for x, y in F[3]]; [boule('dd_g', (-a, x * .030, zc + y * .030), .011, p, (.35, 1, 1), 12) for x, y in F[2]]
    [_oeil(s * .026, -a - .002, zc + .020, .019, (.1, .1)) for s in (-1, 1)]; boule('dd_b', (0, -a - .001, zc - .024), .022, uni('#7a1e3a', .5), (1.15, .3, .75), 16); boule('dd_t', (0, -a - .005, zc - .032), .012, uni('#ff6f8f', .4), (1, .3, .6), 12)
    for s in (-1, 1): tuyau('dd_j', [(s * .030, 0, z0 + .004), (s * .036, -.004, .022), (s * .034, -.012, .010)], .009, uni('#22183a', .5), 8); boule('dd_p', (s * .036, -.020, .010), .017, p, (1, 1.45, .6), 12)
    o = groupe('de', av, pos, cap); o.scale = (ech,) * 3; return o


def chevre(pos=(0, 0, 0), ech=1.0, cap=0):
    """Ton entêtement : une minuscule chèvre rouge, tête baissée, sourcils froncés. Elle regarde vers -Y et charge tout droit."""
    av = noms(); r, f, c, m = uni('#e8452e', .6, 0, .10), uni('#b82e1c', .6), uni('#fff2d8', .5, 0, .06), uni('#ffb49a', .5, 0, .06); n = uni('#22183a', .3); boule('ch_c', (0, .030, .092), .058, r, (.88, 1.35, .92), 28)
    [boule('ch_l', (.030 * math.cos(q) * 1.1, .030 + .060 * math.sin(q), .128), .024, r, seg=14) for q in np.linspace(0, 2 * math.pi, 8)[:-1]]; boule('ch_q', (0, .112, .135), .016, c, (1, 1.2, 1.3), 12)
    for x in (-1, 1):
        for y in (-.018, .078): cylindre('ch_j', (x * .030, y, .010), .011, .013, .055, f, 12, .003); cylindre('ch_s', (x * .030, y, 0), .015, .013, .014, n, 12, .003)
    boule('ch_t', (0, -.058, .128), .046, r, (.95, .95, 1.10), 24); boule('ch_m', (0, -.092, .108), .029, m, (1.05, .95, .80), 20); [boule('ch_n', (s * .010, -.118, .113), .005, n, seg=8) for s in (-1, 1)]; cylindre('ch_ba', (0, -.090, .052), .003, .015, .040, c, 12, .002)
    for s in (-1, 1):
        _oeil(s * .021, -.092, .146, .017, (-s * .12, -.05)); tuyau('ch_so', [(s * .042, -.098, .176), (s * .008, -.108, .160)], .006, n, 8); tuyau('ch_co', [(s * .018, -.045, .166), (s * .030, -.030, .200), (s * .046, -.004, .208), (s * .052, .016, .194)], .010, c, 10); boule('ch_o', (s * .056, -.046, .134), .017, f, (1.5, .5, .75), 12)
    o = groupe('chevre', av, pos, cap); o.scale = (ech,) * 3; return o


def nuage(pos=(0, 0, 0), ech=1.0, cap=0):
    """Tes clés perdues : un petit nuage bleu qui flotte (origine = son centre), l'air d'avoir oublié ce qu'il cherchait."""
    av = noms(); b, h = uni('#5aa8f4', .75, 0, .16), uni('#8fcaff', .75, 0, .16); [boule('nu_c', p, r, b if i % 2 else h, seg=24) for i, (p, r) in enumerate((((0, 0, .020), .068), ((-.066, .004, -.008), .048), ((.066, .004, -.008), .048), ((-.032, .010, .052), .046), ((.036, .010, .048), .050), ((-.104, .006, -.020), .030), ((.104, .006, -.020), .030), ((0, .004, -.030), .056)))]
    for s in (-1, 1): _oeil(s * .030, -.062, .024, .021, (.25, .42)); boule('nu_j', (s * .062, -.050, -.004), .012, uni('#ff9ac0', .7), (1, .5, .7), 10); tuyau('nu_s', [(s * .018, -.076, .058 + (.006 if s > 0 else 0)), (s * .044, -.070, .062 + (.010 if s > 0 else 0))], .004, uni('#22406a', .5), 6)
    boule('nu_b', (.004, -.070, -.018), .009, uni('#22406a', .4), (1, .5, 1.15), 12); o = groupe('nuage', av, pos, cap); o.scale = (ech,) * 3; return o


def gratuit(pos=(0, 0, 0), ech=1.0, cap=0):
    """Le défaut gratuit dont personne ne veut : une créature grise de poussière, affalée, qui regarde une vidéo sur son téléphone."""
    av = noms(); g, f = uni('#b8b4a4', .85, 0, .06), uni('#8f8a7a', .85); boule('gr_c', (0, .010, .075), .080, g, (1.15, .92, .95), 28); boule('gr_v', (0, -.018, .055), .058, uni('#d8d4c4', .85, 0, .05), (1.05, .85, .8), 20)
    for s in (-1, 1): _oeil(s * .032, -.055, .118, .026, (.05, -.45), '#a8a494'); boule('gr_f', (s * .055, -.060, .014), .024, f, (.9, 1.5, .7), 12); tuyau('gr_b', [(s * .080, -.015, .080), (s * .078, -.070, .060), (s * .034, -.098, .070)], .012, g, 8)
    boite('gr_t', (-.036, -.120, .040), (.036, -.108, .104), uni('#2b2b40', .3), .006); boite('gr_e', (-.031, -.1075, .045), (.031, -.1065, .099), uni('#8fe0ff', .2, 0, 1.6), .001); boule('gr_m', (0, -.079, .090), .010, uni('#5a5648', .5), (1.3, .4, .6), 10)
    o = groupe('gratuit', av, pos, cap); o.scale = (ech,) * 3; return o


def fumee(pos, coul, n=7, r=.05, graine=1):
    """Une bouffée de couleur : petites boules lumineuses (le défaut qui sort du bocal ou revient dans le nez)."""
    g = np.random.default_rng(graine); av = noms(); m = uni(coul, .9, 0, .35); [boule('fu', (g.normal(0, r), g.normal(0, r), g.normal(0, r)), r * g.uniform(.45, 1.0), m, seg=14) for _ in range(n)]; return groupe('fumee', av, pos)


def feuille_img(nom, lignes, taille=(1000, 1300), fond='#fffdf2', bord='#2b2470', scotch=False):
    """Une feuille pour un très gros plan : lignes = [(texte, corps, x, y, couleur, ancre)] ; rend le chemin."""
    from PIL import Image, ImageDraw
    from decor_hall_gare import _font
    im = Image.new('RGBA', taille, (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([8, 8, taille[0] - 9, taille[1] - 9], 14, fill=fond, outline=bord, width=10)
    for t, s, x, y, c, a in lignes: d.text((x, y), t, font=_font(s), fill=c, anchor=a)
    p = os.path.join(OP.TMP, nom + '.png'); os.makedirs(OP.TMP, exist_ok=True); im.save(p); return p


def page_trois(surligne=False):
    """La page trois du contrat, plein cadre : ce que personne ne lit. surligne = la ligne que ton doigt suit."""
    from PIL import Image, ImageDraw
    v = '#5a2f6a'; n = '#3a3358'; g = '#8a84a0'; L = [('CONTRAT DE VENTE', 74, 500, 96, v, 'mm'), ('page 3 sur 3', 38, 500, 158, g, 'mm')]
    T = [('Reprise possible pendant', 240), ('30 jours.', 296), ('L’acheteur vient ici, en personne.', 392), ('L’acheteur doit SOUFFLER', 520), ('avant 20 heures.', 584), ('Le vendeur rend l’argent', 712), ('de chaque défaut repris.', 768), ('Après 30 jours : l’acheteur garde', 864), ('le défaut toute la vie.', 920)]
    for t, y in T: gr = 520 <= y <= 584; L.append((t, 62 if gr else 50, 90, y, '#c8202e' if gr and surligne else n, 'lm'))
    p = feuille_img('page3' + ('s' if surligne else ''), L + [('Signature :', 44, 90, 1130, g, 'lm')]); im = Image.open(p); d = ImageDraw.Draw(im); d.line([(90, 196), (910, 196)], fill=v, width=6); d.line([(330, 1150), (900, 1150)], fill=g, width=5)
    if surligne: q = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(q).rounded_rectangle([74, 480, 890, 626], 18, fill=(255, 226, 74, 120)); im.alpha_composite(q)
    im.save(p); return p


def plan_dessin(etape=3):
    """Ton plan au feutre rouge, au dos du dossier : 1 l'horloge à 19 h ; 2 la boutique et le bonhomme qui court ; 3 « 19 h 20 » ajouté par Jade."""
    from PIL import Image, ImageDraw
    from decor_hall_gare import _font
    im = Image.new('RGBA', (1500, 1000), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([8, 8, 1491, 991], 16, fill='#cfe4f6', outline='#2b2470', width=12); R, V = '#e0202e', '#7a3fc4'; w = 14
    def horl(x, y, r, h, m, c): d.ellipse([x - r, y - r, x + r, y + r], outline=c, width=w); a = math.radians(h * 30 + m / 2); b = math.radians(m * 6); d.line([(x, y), (x + r * .5 * math.sin(a), y - r * .5 * math.cos(a))], fill=c, width=w + 4); d.line([(x, y), (x + r * .8 * math.sin(b), y - r * .8 * math.cos(b))], fill=c, width=w); [d.line([(x + r * .86 * math.sin(k * math.pi / 2), y - r * .86 * math.cos(k * math.pi / 2)), (x + r * .97 * math.sin(k * math.pi / 2), y - r * .97 * math.cos(k * math.pi / 2))], fill=c, width=w) for k in range(4)]
    horl(260, 270, 170, 19, 0, R); d.text((260, 520), '19 h', font=_font(120), fill=R, anchor='mm')
    if etape > 1:
        d.rectangle([1010, 330, 1370, 700], outline=R, width=w); d.line([(980, 330), (1190, 170), (1400, 330)], fill=R, width=w, joint='curve'); d.rectangle([1130, 480, 1250, 700], outline=R, width=w); d.text((1190, 408), 'DÉFAUTS', font=_font(64), fill=R, anchor='mm')
        x, y = 690, 560; d.ellipse([x - 52, y - 190, x + 52, y - 86], outline=R, width=w); d.line([(x, y - 86), (x - 24, y + 60)], fill=R, width=w); [d.line(q, fill=R, width=w, joint='curve') for q in ([(x - 6, y - 50), (x + 80, y - 20), (x + 120, y - 80)], [(x - 6, y - 50), (x - 90, y - 60), (x - 130, y + 10)], [(x - 24, y + 60), (x + 60, y + 90), (x + 50, y + 190)], [(x - 24, y + 60), (x - 70, y + 140), (x - 160, y + 130)])]; [d.line([(x - 300 + 18 * i, y - 90 + 70 * i), (x - 190 + 10 * i, y - 90 + 70 * i)], fill=R, width=10) for i in range(3)]; d.line([(840, 700), (960, 700)], fill=R, width=w); d.line([(930, 672), (962, 700), (930, 728)], fill=R, width=w, joint='curve')
    if etape > 2: d.text((690, 850), '19 h 20', font=_font(170), fill=V, anchor='mm'); d.line([(420, 945), (960, 935)], fill=V, width=w)
    p = os.path.join(OP.TMP, f'plan{etape}.png'); os.makedirs(OP.TMP, exist_ok=True); im.save(p); return p


def etiquette_adrien():
    """L'étiquette écrite à la main sur tes cinq bocaux vides."""
    return feuille_img('etiq_adrien', [('ADRIEN', 190, 450, 130, '#22409a', 'mm'), ('3e étage', 104, 450, 270, '#22409a', 'mm'), ('porte gauche', 104, 450, 380, '#22409a', 'mm')], (900, 470), '#fff6e2')


def boite_camion(pos=(0, 0, 0), ech=1.0, cap=0, ouverte=False, etiq=True):
    """La boîte à chaussures « camion » : 34 cm. ouverte = billets bien alignés, couvercle posé derrière."""
    av = noms(); c, k = uni('#d8904a', .75), uni('#c87a34', .75); L, W, H = .17, .10, .12; [boite('bc_p', a, b, c, .003) for a, b in (((-L, -W, 0), (L, W, .006)), ((-L, -W, 0), (L, -W + .006, H)), ((-L, W - .006, 0), (L, W, H)), ((-L, -W, 0), (-L + .006, W, H)), ((L - .006, -W, 0), (L, W, H)))]
    if etiq: p = feuille_img('etiq_camion', [('CAMION', 210, 450, 170, '#e0202e', 'mm')], (900, 340), '#fff6e2'); decalque('bc_e', p, .20, .076, (0, -W - .010, .050), (90, 0, 0), .2)
    if ouverte:
        for j, y in enumerate((-.055, 0, .055)):
            for i, x in enumerate((-.105, 0, .105)): [billet('bc_b', (x, y, .070 + .006 * q), (0, 0, 1.5 * q), .098) for q in range(3)]
        boite('bc_c', (-L - .01, W + .02, 0), (L + .01, W + .05, .20), k, .006)
    else: boite('bc_c', (-L - .008, -W - .008, H - .022), (L + .008, W + .008, H + .012), k, .006)
    o = groupe('boite_camion', av, pos, cap); o.scale = (ech,) * 3; return o


def onze_euros(pos=(0, 0, 0), ech=1.0, cap=0):
    """Onze euros et un bouton, éparpillés : cinq pièces de deux, une de un, un bouton rouge à quatre trous."""
    av = noms(); or_, ar = uni('#e8b030', .25, .85), uni('#d8dce8', .25, .85); P = ((-.10, .03), (-.045, -.045), (.02, .055), (.075, -.03), (.13, .04), (-.15, -.05))
    for i, (x, y) in enumerate(P):
        z = .002 * (i % 2); a, b = (or_, ar) if i < 5 else (ar, or_); cylindre('oe', (x, y, z), .027, .027, .006, a if i == 5 else ar, 32, .001); cylindre('oe2', (x, y, z + .0062), .019, .019, .0012, or_ if i < 5 else or_, 28, .0004)
        decalque('oe_n', feuille_chiffre('2' if i < 5 else '1'), .026, .026, (x, y, z + .0082), (0, 0, (i * 47) % 60 - 30), .1)
    r = uni('#e0304a', .35); x, y = .185, -.045; cylindre('bt', (x, y, 0), .026, .026, .007, r, 32, .002); cylindre('bt2', (x, y, .0065), .019, .019, .0015, uni('#b81e38', .4), 28, .0004); [cylindre('bt3', (x + a, y + b, .008), .0036, .0036, .001, uni('#22183a', .6), 12) for a in (-.007, .007) for b in (-.007, .007)]
    o = groupe('onze_euros', av, pos, cap); o.scale = (ech,) * 3; return o


def feuille_chiffre(t):
    from PIL import Image, ImageDraw
    from decor_hall_gare import _font
    p = os.path.join(OP.TMP, f'chiffre{t}.png'); im = Image.new('RGBA', (200, 200), (0, 0, 0, 0)); ImageDraw.Draw(im).text((100, 100), t, font=_font(170), fill='#5a4010', anchor='mm'); os.makedirs(OP.TMP, exist_ok=True); im.save(p); return p


def bocal_plein(coul, pos, ech=1.0, cap=0, etiq=None):
    """Un grand bocal en verre FERMÉ, pour montrer une créature dedans (posée à part) ; etiq = chemin d'une étiquette."""
    import decor_defauts as DD
    av = noms(); h = .46; r = h * .34; v = DD._verre(); cylindre('bv', (0, 0, 0), r, r, h * .86, v, 48, h * .04); cylindre('bv_f', (0, 0, .002), r * .95, r * .95, h * .035, uni(coul or '#a8d4e8', .15, 0, .2 if coul else 0), 48, .004); cylindre('bv_k', (0, 0, h * .85), r * 1.0, r * .96, h * .11, uni('#e0a040', .28, .7), 32, .008); boite('bv_r', (-r * .685, -r * .78, h * .34), (-r * .645, -r * .74, h * .66), uni('#ffffff', .2, 0, .25), .004)
    if etiq: decalque('bv_e', etiq, r * 1.55, r * .81, (0, -r * 1.02, h * .22), (90, 0, 0), .2)
    o = groupe('bocal_plein', av, pos, cap); o.scale = (ech,) * 3; return o


def telephone(nom, titre, bulles, coul='#8a5ac8', heure='21:14', appel=False, cheveux='#a8743a'):
    """Un écran de téléphone plein cadre. bulles = [(texte en lignes, 'g'|'d')…] ; appel = l'écran d'un appel de « titre » avec son visage."""
    from PIL import Image, ImageDraw
    from decor_hall_gare import _font
    W, H = 900, 1500; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([6, 6, W - 7, H - 7], 110, fill='#2b2b45', outline='#17122e', width=12); d.rounded_rectangle([44, 48, W - 45, H - 49], 76, fill='#6ac0ee' if appel else '#fbf4ff'); d.rounded_rectangle([340, 66, 560, 104], 19, fill='#2b2b45')
    if appel:
        x, y, r = 450, 560, 210; d.ellipse([x - r, y - r, x + r, y + r], fill='#fff6e2', outline='#2b2470', width=14); d.ellipse([x - 120, y - 120, x + 120, y + 130], fill='#ffffff', outline='#2b2470', width=12); d.pieslice([x - 128, y - 150, x + 128, y + 70], 180, 360, fill=cheveux, outline='#2b2470', width=12); [d.ellipse([x + s * 46 - 17, y + 6, x + s * 46 + 17, y + 46], fill='#2b2470') for s in (-1, 1)]; d.arc([x - 40, y + 40, x + 40, y + 96], 20, 160, fill='#2b2470', width=11)
        d.text((450, 250), titre, font=_font(140), fill='#17325a', anchor='mm'); d.text((450, 880), 'appel entrant…' if appel is True else appel, font=_font(62), fill='#17325a', anchor='mm'); [d.ellipse([a - 92, 1130, a + 92, 1314], fill=c) for a, c in ((250, '#e8303a'), (650, '#2fae4a'))]
        for a, q in ((250, 135), (650, 0)): t = Image.new('RGBA', (200, 200), (0, 0, 0, 0)); e = ImageDraw.Draw(t); e.arc([34, 34, 230, 230], 180, 270, fill='#ffffff', width=30); e.ellipse([22, 112, 74, 164], fill='#ffffff'); e.ellipse([112, 22, 164, 74], fill='#ffffff'); t = t.rotate(q + 90, resample=Image.BICUBIC); im.alpha_composite(t, (a - 100, 1122))
    else:
        d.rounded_rectangle([44, 48, W - 45, 300], 76, fill=coul); d.rectangle([44, 200, W - 45, 300], fill=coul); d.text((450, 210), titre, font=_font(110), fill='#ffffff', anchor='mm'); y = 350
        for t, c in bulles:
            L = t.split('\n'); h = 60 + 74 * len(L); w = max(d.textlength(l, font=_font(58)) for l in L) + 80; x0 = 84 if c == 'g' else W - 84 - w; d.rounded_rectangle([x0, y, x0 + w, y + h], 44, fill='#e4d4fb' if c == 'g' else '#bfeec8'); [d.text((x0 + 40, y + 34 + 74 * i), l, font=_font(58), fill='#2b2470') for i, l in enumerate(L)]; y += h + 34
    p = os.path.join(OP.TMP, f'tel_{nom}.png'); os.makedirs(OP.TMP, exist_ok=True); im.save(p); return p


def coeur(im_chemin, x, y, r, coul='#ff4a7a'):
    """Ajoute un cœur sur une image."""
    from PIL import Image, ImageDraw
    im = Image.open(im_chemin); d = ImageDraw.Draw(im); d.polygon([(x + r * .0625 * 16 * math.sin(t) ** 3, y - r * .0625 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * math.pi, 60)], fill=coul); im.save(im_chemin); return im_chemin


def assiette(pos=(0, 0, 0), coul='#ffffff', ech=1.0, cap=0):
    av = noms(); cylindre('as_a', (0, 0, 0), .075, .135, .020, uni(coul, .25), 36, .005); cylindre('as_b', (0, 0, .020), .092, .092, .002, uni('#e4eaf6', .3), 32); o = groupe('assiette', av, pos, cap); o.scale = (ech,) * 3; return o


def assiettes_en_l_air(f, t0, centre, n=12, duree=1.25, haut=1.5, graine=2, sol=.03):
    """n assiettes lancées en l'air, qui tournent au ralenti et retombent ; rend les objets (à montrer)."""
    g = np.random.default_rng(graine); R = []; T = f.t(t0)
    for i in range(n):
        o = assiette(centre, ('#ffffff', '#ffd9a0', '#bfe4ff', '#ffffff')[i % 4], 1.15); a = 2 * math.pi * i / n + g.uniform(-.2, .2); r = g.uniform(.75, 1.7); x, y, z = centre; r0 = (g.uniform(-60, 60), g.uniform(-60, 60), 0); o.rotation_euler = tuple(math.radians(q) for q in r0)
        saute(o, f, [(T + .03 * (i % 4), (x + .1 * math.cos(a), y + .1 * math.sin(a), z)), (T + duree + g.uniform(0, .25), (x + r * math.cos(a), y + r * math.sin(a) * .7, sol))], g=2 * 4 * (haut + g.uniform(-.3, .2)) / duree ** 2 / 2, tour=(g.uniform(-240, 240), g.uniform(-240, 240), 90)); R.append(o)
    return R


def eclats(pos, n=26, r=.8, graine=4):
    """Des morceaux d'assiettes par terre."""
    g = np.random.default_rng(graine); av = noms()
    for i in range(n):
        q, d = g.uniform(0, 6.28), r * math.sqrt(g.random()); a = .03 + .05 * g.random(); me = _tri('ec', a, g); me.data.materials.append(uni(('#ffffff', '#ffd9a0', '#bfe4ff')[i % 3], .25)); me.location = (d * math.cos(q), d * math.sin(q) * .7, .004 + .02 * g.random()); me.rotation_euler = (g.uniform(-.3, .3), g.uniform(-.3, .3), g.uniform(0, 6))
    return groupe('eclats', av, pos)


def _tri(nom, a, g):
    import bpy
    k = int(g.integers(3, 6)); P = [(a * math.cos(2 * math.pi * i / k + g.uniform(-.3, .3)) * g.uniform(.6, 1.2), a * math.sin(2 * math.pi * i / k) * g.uniform(.6, 1.2)) for i in range(k)]; me = bpy.data.meshes.new(nom); V = [(x, y, 0) for x, y in P] + [(x, y, .010) for x, y in P]; me.from_pydata(V, [], [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o


def dans_bocal(f, creature, a, b, x, y, z, force=.05, rythme=.55, cote=.0):
    """La créature vit dans son bocal fermé entre a et b : petits sauts contre le verre."""
    t, fin, i = f.t(a), f.t(b), 0; K = []
    while t < fin: d = cote * (-1) ** i; K += [(t, (x + d, y, z)), (t + rythme * .62, (x - d, y, z + .001))]; t += rythme; i += 1
    saute(creature, f, K, g=8 * force / (rythme * .62) ** 2); return creature


def papier_adonner():
    return feuille_img('a_donner', [('À DONNER', 210, 600, 230, '#22409a', 'mm'), ('(très lourd)', 84, 600, 400, '#22409a', 'mm')], (1200, 520), '#fffdf2')


def veste(dos, vers, w=.78, nom='veste'):
    """La veste crème posée sur un dossier de chaise : un dessin au trait, comme les vêtements des personnages. dos = milieu du dossier (x, y, z) ; vers = d'où on la regarde (azimut en degrés, 0 = du sud, -90 = de l'ouest)."""
    from PIL import Image, ImageDraw
    p = os.path.join(OP.TMP, 'veste.png'); os.makedirs(OP.TMP, exist_ok=True); W, H = 900, 960; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); E = '#2b2470'; C, O_, D = '#f6efdf', '#dccfb4', '#c9b894'
    def courbe(P, n=14):   # Catmull-Rom fermé : contours souples
        q = []; m = len(P)
        for k in range(m):
            a, b, c, e = (np.array(P[(k + z) % m], float) for z in (-1, 0, 1, 2)); q += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3)) for t in np.linspace(0, 1, n, endpoint=False)]
        return q
    def forme(P, c, l=20): q = courbe(P); d.polygon(q, fill=c); d.line(q + q[:2], fill=E, width=l, joint='curve')
    for s_ in (-1, 1):   # les manches pendent de chaque côté
        X = lambda x: W / 2 + s_ * x
        forme([(X(250), 150), (X(345), 210), (X(385), 420), (X(398), 700), (X(300), 716), (X(270), 470), (X(236), 260)], O_); forme([(X(402), 690), (X(404), 756), (X(294), 768), (X(292), 704)], D, 16)
    forme([(180, 128), (330, 84), (450, 76), (570, 84), (720, 128), (742, 330), (736, 620), (756, 884), (600, 906), (450, 898), (300, 906), (144, 884), (164, 620), (158, 330)], C)
    d.line([(450, 330), (446, 600), (450, 892)], fill=E, width=13); [forme([(450 + s_ * a, b) for a, b in ((40, 96), (150, 86), (196, 190), (120, 250), (150, 288), (8, 440))], O_, 15) for s_ in (-1, 1)]; forme([(330, 78), (450, 50), (570, 78), (540, 132), (450, 116), (360, 132)], D, 16)
    for y in (500, 620, 740): d.ellipse([478, y - 17, 512, y + 17], fill='#8a5a34', outline=E, width=7)
    for s_ in (-1, 1): d.line([(450 + s_ * 110, 668), (450 + s_ * 232, 650)], fill=E, width=13)
    im.save(p); a = math.radians(vers); return OP.decalque(nom, p, w, w * H / W, (dos[0] + .36 * math.sin(a), dos[1] - .36 * math.cos(a), dos[2]), (90, 0, vers), .16)


def adrien_raide(expr='shock', pos=(0, 0, 0), cap=0, nom=None):
    """Adrien porté comme un meuble : à l'horizontale, raide, la tête vers la droite de qui regarde (cap 0 = vu du sud ; 90 = vu de l'est, tête au nord). Le redresser : rotation y de -90 (debout) à 0."""
    return decalque(nom or 'raide_' + expr, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'images', f'perso_raide_{expr}.png'), 2.28, .972, pos, (90, 0, cap), .22)


def raide_parle(f, a, b, mots, expr='shock', cap=0, nom='rp'):
    """Adrien porté, visible de a à b, qui parle pendant les répliques « mots » = [(a, b)…] : la bouche s'ouvre et se ferme. Rend le parent à placer et à animer."""
    import bpy
    pr = bpy.data.objects.new(nom, None); bpy.context.scene.collection.objects.link(pr); A, B = (adrien_raide(e, nom=nom + e) for e in (expr, expr + '_b')); t0, t1 = f.t(a), f.t(b); F1, F2 = [], []; t = t0; i = 0
    parle = lambda u: any(f.t(x) - .02 <= u < f.t(y) for x, y in mots)
    while t < t1 - 1e-4:
        u = min(t1, t + (.125 if parle(t) else .25)); (F2 if parle(t) and i % 2 else F1).append((t + f.av, u + f.av)); t = u; i += 1
    for o, P in ((A, F1), (B, F2)): o.parent = pr; P and montrer(o, f, *P)
    if not F2: B.hide_render = True
    pr.rotation_euler = (0, 0, math.radians(cap)); return pr


def dehors(vue='sol_jour', w=1.10, h=2.25, pos=(0, -2.985, 1.125), rot=(90, 0, 180), emit=.9, nom='dehors'):
    """Ce qu'on voit par une porte grande ouverte : la rue, recadrée à la taille du passage."""
    from PIL import Image
    import decor_village_interieurs as VI
    im = Image.open(os.path.join(VI.VUES, vue + '.jpg')).convert('RGB'); W, H = im.size; q = H * w / h; im = im.crop((int(W / 2 - q / 2), 0, int(W / 2 + q / 2), H)); p = os.path.join(OP.TMP, f'dehors_{vue}.png'); os.makedirs(OP.TMP, exist_ok=True); im.save(p); return decalque(nom, p, w, h, pos, rot, emit)


def doigt():
    """Le pouce ganté qui hésite, dessiné comme les mains des persos."""
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (400, 800), (0, 0, 0, 0)); d = ImageDraw.Draw(im); e = '#2b2470'; d.rounded_rectangle([90, 20, 310, 800], 110, fill=e); d.rounded_rectangle([112, 42, 288, 800], 88, fill='#fbf8ff'); d.rounded_rectangle([90, 330, 310, 470], 16, fill=e); d.rounded_rectangle([104, 344, 296, 456], 10, fill='#f2ac78'); d.rounded_rectangle([160, 366, 240, 434], 8, fill='#fbdcc0'); d.arc([140, 60, 260, 200], 200, 340, fill='#c8c4e0', width=8)
    p = os.path.join(OP.TMP, 'pouce.png'); os.makedirs(OP.TMP, exist_ok=True); im.save(p); return p


def paume(texte=None):
    """Ta main gantée grande ouverte, paume vers nous ; texte = ce que tu y as noté au stylo (lignes)."""
    from PIL import Image, ImageDraw
    from decor_hall_gare import _font
    S = 2; W, H = 1000 * S, 1300 * S; e, b, o = '#2b2470', '#fbf8ff', '#dcd8f0'; im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    def doigts(k, c, dx=0):
        for x, y, l, a, w in ((290, 560, 330, 12, 150), (445, 520, 400, 4, 156), (605, 520, 385, -4, 156), (755, 570, 310, -13, 146), (200, 840, 245, 50, 160)):
            t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t); w2 = (w / 2 - k) * S; d.rounded_rectangle([x * S - w2, (y - l + k) * S, x * S + w2, (y + 130 - k) * S], int(w2), fill=c); im.alpha_composite(t.rotate(a, center=(x * S, y * S), resample=Image.BICUBIC))
    d = ImageDraw.Draw(im); doigts(0, e); d.rounded_rectangle([190 * S, 470 * S, 850 * S, 1080 * S], 210 * S, fill=e); d.rounded_rectangle([300 * S, 960 * S, 740 * S, 1300 * S], 60 * S, fill=e); doigts(24, b); d = ImageDraw.Draw(im); d.rounded_rectangle([214 * S, 494 * S, 826 * S, 1056 * S], 190 * S, fill=b); d.rounded_rectangle([270 * S, 1050 * S, 770 * S, 1160 * S], 50 * S, fill=e); d.rounded_rectangle([294 * S, 1074 * S, 746 * S, 1136 * S], 30 * S, fill=o); d.rounded_rectangle([324 * S, 1160 * S, 716 * S, 1300 * S], 10 * S, fill='#2f9a4a')
    [d.arc([a * S, c * S, g * S, h * S], p, q, fill=o, width=9 * S) for a, c, g, h, p, q in ((250, 700, 560, 1080, 200, 290), (330, 500, 800, 640, 20, 160))]
    for i, l in enumerate(texte or ()): t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(t).text((520 * S, (720 + 150 * i) * S), l, font=_font(150 * S), fill='#2a48c0', anchor='mm'); im.alpha_composite(t.rotate(4, center=(W // 2, 760 * S), resample=Image.BICUBIC))
    p = os.path.join(OP.TMP, f'paume_{len(texte or ())}.png'); os.makedirs(OP.TMP, exist_ok=True); im.resize((1000, 1300), Image.LANCZOS).save(p); return p


def poubelle(pos=(0, 0, 0), coul='#e8b030', ech=1.0):
    """Une corbeille de cuisine ouverte, avec son sac blanc qui dépasse du bord (0,62 m de haut)."""
    av = noms(); c, b, n = uni(coul, .4), uni('#f4f2fb', .5), uni('#1b1638', .9); cylindre('pb', (0, 0, 0), .17, .21, .60, c, 40, .01); cylindre('pb_b', (0, 0, .565), .222, .222, .055, b, 40, .02); cylindre('pb_n', (0, 0, .616), .185, .185, .006, n, 40)
    o = groupe('poubelle', av, pos, 0); o.scale = (ech,) * 3; return o
