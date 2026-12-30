"""Son de la longue « vendre tes défauts » : le même mélange que « peur » (../peur/2_son.py), avec les bruits et les humeurs de sons.py.

    python 2_son.py --essai        python 2_son.py <dossier voix> <sortie>
    JUSQUA=ch1 python 2_son.py …   seulement les premiers chapitres (première minute à montrer avant le reste)"""
import json, os, re, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; SRC = ICI.parent / 'peur' / '2_son.py'
CH = sorted((p.parent.name for p in ICI.glob('ch*/minutage.json')), key=lambda n: int(n[2:]))
if os.environ.get('JUSQUA'):
    CH = CH[:CH.index(os.environ['JUSQUA']) + 1]; sys.path.insert(0, str(ICI)); import sons as S
    m = json.load(open(ICI / CH[-1] / 'minutage.json')); fin = m['premiere'] + len(m['lines']); ok = lambda q: int(re.match(r'E?(\d+)', q)[1]) < fin
    S.BRUITS = '\n'.join(l for l in S.BRUITS.strip().splitlines() if not l.startswith('#') and ok(l)); S.AMBIANCES, S.HUMEURS, S.SILENCES = ([a for a in L if ok(a[0])] for L in (S.AMBIANCES, S.HUMEURS, S.SILENCES))
code = SRC.read_text().replace("CH = [f'ch{i}' for i in range(1, 8)]", f'CH = {CH!r}')
exec(compile(code, str(SRC), 'exec'), {'__file__': str(ICI / '2_son.py'), '__name__': '__main__'})
