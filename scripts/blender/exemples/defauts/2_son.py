"""Son de la longue « vendre tes défauts » : le même mélange que « peur » (../peur/2_son.py), avec les bruits et les humeurs de sons.py.

    python 2_son.py --essai        python 2_son.py <dossier voix> <sortie>"""
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent; SRC = ICI.parent / 'peur' / '2_son.py'
CH = sorted((p.parent.name for p in ICI.glob('ch*/minutage.json')), key=lambda n: int(n[2:]))
code = SRC.read_text().replace("CH = [f'ch{i}' for i in range(1, 8)]", f'CH = {CH!r}')
exec(compile(code, str(SRC), 'exec'), {'__file__': str(ICI / '2_son.py'), '__name__': '__main__'})
