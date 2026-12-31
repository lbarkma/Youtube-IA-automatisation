"""Objets 3D de la longue « MAMIE » : les outils (montrer, bouger, saute, decalque) viennent de exemples/peur/objets.py."""
import importlib.util, os
_s = importlib.util.spec_from_file_location('objets_peur', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'peur', 'objets.py')); OP = importlib.util.module_from_spec(_s); _s.loader.exec_module(OP)
montrer, bouger, saute, decalque = OP.montrer, OP.bouger, OP.saute, OP.decalque
