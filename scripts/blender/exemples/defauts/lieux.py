"""Les lieux de la longue « vendre tes défauts » tels que les chapitres les partagent : mêmes places, mêmes hauteurs de siège, mêmes hauteurs de comptoir."""
import math

SIEGE = .52 * 1.24   # dessus des chaises
CLOU = (90, 0, 0)    # image debout, face à la caméra du sud
BOC, HB = (-.18, 1.04, .99), .46   # le bocal ouvert sur le comptoir de la boutique
BLEU, ROUGE = '#3f8cff', '#e8303a'


def _sieges(p, noms):
    """Double chaque place de chaise : « s_o » = debout devant, « a_o » = assis dessus."""
    for n in noms: x, y, z = p[n]; p['a' + n[1:] if n[0] == 's' else 'a_' + n] = (x, y, SIEGE)
    return p


def cafe(s, f, lum=None, **k):
    import decor_defauts_lieux as DL, decor_defauts as DD
    p = DL.cafe(s.sc, **k); DD.lumiere(s.sc, lum or ('soir' if k.get('heure') == 'soir' else 'jour')); return _sieges(p, ('s_o', 's_n', 's_e', 's_s', 'k_o', 'k_e', 't3_o', 't3_e'))


def rue(s, f, heure='jour', **k):
    import decor_defauts_lieux as DL
    p = DL.rue(s.sc, heure, **k); DL.lumiere(s.sc, heure); return {**p, 'camion_c': (1.8, 5.2, 2.1), 'pan': (4.10, 8.80, 1.60)}


def boutique(s, f, heure='jour', **k):
    import decor_defauts as DD
    p = DD.boutique(s.sc, **k); DD.lumiere(s.sc, heure)
    return {**p, 'boc': (BOC[0], BOC[1], BOC[2] + .22), 'client': (-.18, .28, 0), 'bas': (-.18, .34, -.62), 'derr': (.10, 1.86, 0), 'derr_g': (-.55, 1.86, 0), 'derr_d': (.85, 1.86, 0), 'cote': (.75, .20, 0), 'cote_g': (-1.05, .15, 0)}


def palier(s, f, heure='jour', **k):
    import math as M, decor_defauts as DD, decor_defauts_lieux as DL
    nuit = heure != 'jour'; p = DD.palier(s.sc, vue='haut_nuit' if nuit else 'haut_jour', **k); DD.lumiere(s.sc, 'jour')
    if nuit: DL.nuit(.55, (1.0, .84, .62))
    return {**p, 'p12': (-2.05, .0, 0), 'p13': (2.12, .0, 0), 'oeil13': (2.63, 0, 1.82), 'centre': (-.35, -.45, 0), 'esc': (-.22, 1.75, 0), 'marche_g': (.62, 1.34, .36), 'marche_d': (1.12, 1.34, .72), 'voisine_p': (-.98, -2.0, 0)}


def chez_toi(s, f, lum=None, **k):
    import decor_defauts_lieux as DL, decor_defauts as DD
    p = DL.chez_toi(s.sc, **k); DD.lumiere(s.sc, lum or ('jour' if k.get('heure', 'jour') == 'jour' else 'soir')); return {**p, 'a_o': (*p['t_o'][:2], SIEGE), 'a_e': (*p['t_e'][:2], SIEGE), 'a_n': (*p['t_n'][:2], SIEGE), 'a_s': (*p['t_s'][:2], SIEGE)}


def chez_adrien(s, f, lum=None, **k):
    import decor_defauts_lieux as DL, decor_defauts as DD
    p = DL.chez_adrien(s.sc, **k); DD.lumiere(s.sc, lum or ('jour' if k.get('heure', 'jour') == 'jour' else 'soir')); return {**p, 'a_c': (*p['assis'][:2], SIEGE)}


def angle(ob, deg):
    """Porte ouverte de « deg » degrés par rapport à sa position fermée."""
    import math as M
    return (0, 0, M.degrees(ob.rotation_euler.z) + deg)


def ecran(nom, chemin, w, h, pos, cam, emit=.45):
    """Un carton plein cadre (téléphone, contrat, dessin) : image debout en pos, tournée vers cam."""
    import mathutils, objets as O
    o = O.decalque(nom, chemin, w, h, pos, (0, 0, 0), emit); o.rotation_euler = (mathutils.Vector(cam) - mathutils.Vector(pos)).to_track_quat('Z', 'Y').to_euler(); return o
