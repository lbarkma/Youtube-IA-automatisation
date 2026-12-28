"""Une image du décor qui s'efface peu à peu (photo dont quelqu'un disparaît, encre qui pâlit), Shorts ET longues :

    from fondu_toi import fondu
    fondu(objet, 'photo_sans_toi.png', FPS, [(0, 0), (2.0, .8), (3.0, 1)])   # objet = un panneau fait par image() / papier() ; 0 = image d'origine, 1 = l'autre image
    fondu(objet, '#fff3a0', FPS, [(5, 0), (6, 1)])                            # vers une couleur unie : l'encre disparaît, le papier reste
"""
import bpy
from nature_toi import lin


def fondu(o, vers, fps, cles):
    m = o.data.materials[0].copy(); o.data.materials[0] = m; nt = m.node_tree; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); sorties = [l.to_socket for l in t.outputs['Color'].links]
    x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; fac, a, b, res = x.inputs[0], x.inputs[6], x.inputs[7], x.outputs[2]
    if vers.startswith('#'): b.default_value = (*lin(vers)[:3], 1)
    else: t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = bpy.data.images.load(vers); nt.links.new(t2.outputs['Color'], b)
    nt.links.new(t.outputs['Color'], a); [nt.links.new(res, s) for s in sorties]
    for q, v in cles: fac.default_value = v; fac.keyframe_insert('default_value', frame=1 + q * fps)
    return x
