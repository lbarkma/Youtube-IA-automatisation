# Assemblage final : python 5_final.py <montage.mp4> <voix.wav> <captions.json> <sortie.mp4>
import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path[:0] = [str(ICI), str(ICI.parents[1])]
import final_short as FS
from temps import D, DEB as R, E, FIN, T, w
B = [[.02, 'pop', .6]] + [[R[n] - .1, 'whoosh', .22] for n in ('a1', 'a2', 'c1', 'd1', 'd3', 'e1', 'f1', 'f2', 'g2', 'h1', 'i1', 'j1', 'k1', 'k3', 'l1', 'l4', 'l6', 'm2', 'n2', 'o1', 'o2', 'p1', 't1', 'v1')]
B += [[w(0, 'RATÉ') - .05, 'pop', .7], [R['b1'] + .08, 'sonnerie', .45, .85], [R['b2'] + .30, 'toc', .5], [R['c2'] + .02, 'boing', .30], [R['d1'] + .15, 'plop', .3], [w(3, 'Loyer') , 'tic', .5], [w(3, 'Chauffage'), 'tic', .5], [w(3, 'son'), 'pop', .5], [R['d4'], 'coeur', .5]]
B += [[R['e1'] + .1 + .33 * k, 'pas', .35] for k in range(4)] + [[R['f3'] + .02, 'boing', .22], [R['g1'] + .10, 'toc', .35], [R['g2'] + .1, 'coeur', .5], [R['g2'] + .65, 'coeur', .55], [R['i2'] + .02, 'coeur', .5], [R['j1'] + .06, 'toc', .45], [R['k1'] + .2, 'porte', .3], [R['k4'] + .02, 'plop', .5]]
B += [[R['l1'] + .05, 'porte', .5], [R['l2'] + .1, 'pas', .3], [R['l2'] + .5, 'pas', .3], [R['l3'] + .1, 'souffle', .25], [R['l6'], 'boing', .30], [R['m1'], 'bip', .14], [R['n2'] + .5, 'coeur', .45], [w(14, 'raté') - .02, 'pop', .75], [R['o3'] + .45, 'coeur', .5], [R['q2'] + .02, 'plop', .4], [w(17, 'claqué') + .15, 'porte', 1.0], [w(17, 'claqué') + .17, 'toc', .9], [R['s1'] + .3, 'coeur', .4], [R['s2'] + .05, 'tic', .4], [R['t2'] + .1, 'coeur', .4], [w(20, 'A'), 'pop', .8], [w(20, 'B'), 'pop', .8], [R['z'], 'coeur', .6]]
M = lambda k, a, b, v=.5: {'type': k, 'debut': a, 'fin': b, 'volume': v}
FS.assembler(*sys.argv[1:5], D, B, [[0, R['b1'], 'interieur', .14], [R['b1'], R['c1'], 'nuit', .16], [R['c1'], R['e1'], 'interieur', .13], [R['e1'], R['k1'], 'gare', .16], [R['k1'], R['l1'], 'aube', .14], [R['l1'], D, 'interieur', .13]],
             [M('marimba', 0, R['d4'], .44), M('marimba_mineur', R['d4'], R['k1'], .40), M('marimba', R['k1'], R['l4'], .38), M('marimba_mineur', R['l6'], R['o3'], .40), M('marimba_mineur', R['p1'], D, .46)],
             [(w(20, 'A') - .05, R['z'] + 9, 'A', 'Tu racontes ta journée', FS.ROUGE), (w(20, 'B') - .05, R['z'] + 9, 'B', "« T'as mangé ? »", FS.BLEU)],
             "père|raté|corps|trente|dos|voix|liste|loyer|chauffage|voyage|quatre|cents|tien|l'entrepôt|retard|rien|poings|répondre|problème|porte|non|dehors|pomme|vingt|miettes|canapé|toi|match|suite|jamais|crié|mangé|claqué|l'enveloppe|main|tout|t'aime|journée|maintenant",
             hauteurs=[(R[n], FIN[n], y) for n, y in json.load(open(ICI / 'hauteurs.json')).items()], y_choix=(1500, 1630))
