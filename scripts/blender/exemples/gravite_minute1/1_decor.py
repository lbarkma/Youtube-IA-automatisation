# Décors de la 1re minute de « la gravité s'inverse à minuit » : rue (nuit puis aube), chambre de Madame Garnier, cuisine.
# → /tmp/grav/decor.blend
import bpy, sys, os
from pathlib import Path
REPO = str(Path(__file__).resolve().parents[4])
sys.path.insert(0, REPO + '/scripts/blender')
import decor_rue_minuit as R
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
PH = REPO + '/etsi/anim3d/ph'; TMP = '/tmp/grav/decor'
os.makedirs(TMP, exist_ok=True)
R.rue(sc, PH, TMP)
R.cuisine(sc, PH, TMP)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
bpy.ops.wm.save_as_mainfile(filepath='/tmp/grav/decor.blend')
print('objets', len(bpy.data.objects))
