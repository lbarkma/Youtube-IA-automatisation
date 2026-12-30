"""Lance un outil des skills Blender (.claude/skills/blender-*/scripts) avec notre bpy installé par pip, sans programme Blender.

  python scripts/blender/outil_skill.py scene.blend blender-lighting-lookdev/scripts/NOM.py [options de l'outil]
Une scène .blend s'obtient avec SAUVE=/tmp/scene.blend devant un rendu 3_scene.py. L'outil travaille sur une copie en mémoire :
rien n'est écrit dans scene.blend, sauf si ses options demandent un fichier de sortie.
"""
import runpy
import sys
from pathlib import Path

import bpy

SKILLS = Path(__file__).resolve().parents[2] / '.claude/skills'

if __name__ == '__main__':
    blend, outil, *options = sys.argv[1:]
    chemin = (SKILLS / outil).resolve()
    assert chemin.is_relative_to(SKILLS.resolve()) and chemin.is_file(), f'outil inconnu : {outil}'
    bpy.ops.wm.open_mainfile(filepath=str(Path(blend).resolve()))
    sys.argv = ['blender', '--', *options]
    sys.path.insert(0, str(chemin.parent))
    runpy.run_path(str(chemin), run_name='__main__')
